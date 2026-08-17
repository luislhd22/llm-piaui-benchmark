import re
import time
from datetime import datetime
from pathlib import Path

import pandas as pd
import requests
import streamlit as st

OLLAMA_URL = "http://localhost:11434/api/chat"
BASE_DIR = Path(__file__).parent
BENCHMARK_FILE = BASE_DIR / "perguntas_piaui10.xlsx"
RESULTS_DIR = BASE_DIR / "results"
RESULTS_DIR.mkdir(exist_ok=True)

MODELS = {
    "Llama 3.2 1B": "llama3.2:1b",
    "Qwen 3.5 2B": "qwen3.5:2b",
    "Gemma 3 1B": "gemma3:1b",
}

SYSTEM_PROMPT = """Você está participando de um benchmark acadêmico de múltipla escolha.
Escolha a alternativa correta.
Responda SOMENTE com a letra da alternativa correta: A, B, C, D ou E.
Não escreva explicações, nem repita a pergunta ou o texto da alternativa."""


def load_benchmark():
    df = pd.read_excel(BENCHMARK_FILE)
    required = ["Pergunta", "A", "B", "C", "D", "E", "Gabarito"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError("Colunas ausentes: " + ", ".join(missing))
    df = df[required].dropna(subset=["Pergunta", "Gabarito"]).reset_index(drop=True)
    df["Gabarito"] = df["Gabarito"].astype(str).str.strip().str.upper()
    return df


def build_prompt(row):
    return f"""{SYSTEM_PROMPT}

PERGUNTA:
{row['Pergunta']}

ALTERNATIVAS:
A) {row['A']}
B) {row['B']}
C) {row['C']}
D) {row['D']}
E) {row['E']}

RESPOSTA:"""


def call_ollama(model, prompt):
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        "stream": False,
        # Ollama suporta o parâmetro think na API de chat.
        # Desligamos thinking para TODOS os modelos nesta execução.
        "think": False,
        "options": {
            "temperature": 0,
            "num_predict": 16,
        },
    }
    start = time.perf_counter()
    r = requests.post(OLLAMA_URL, json=payload, timeout=120)
    elapsed = time.perf_counter() - start
    r.raise_for_status()
    data = r.json()
    msg = data.get("message", {})
    return msg.get("content", "").strip(), elapsed


def extract_option(text):
    if not text:
        return None
    text = text.strip().upper()
    if text in {"A", "B", "C", "D", "E"}:
        return text
    m = re.match(r"^\s*\(?([ABCDE])\)?[\.\:\-]?\s*$", text)
    if m:
        return m.group(1)
    patterns = [
        r"(?:RESPOSTA|ALTERNATIVA|OPÇÃO|OPCAO)\s*(?:CORRETA)?\s*(?:É|E|:|-)?\s*\(?([ABCDE])\)?\b",
        r"\b([ABCDE])\s*\)",
        r"\b([ABCDE])\s*\.",
    ]
    for p in patterns:
        found = re.findall(p, text)
        if found:
            return found[-1]
    return None


def save_csv(records, path):
    pd.DataFrame(records).to_csv(path, index=False, encoding="utf-8-sig")


def run_benchmark(df, selected):
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = RESULTS_DIR / f"benchmark_{stamp}.csv"
    records = []
    total = len(df) * len(selected)
    done = 0
    progress = st.progress(0)
    status = st.empty()

    # O arquivo é atualizado após CADA pergunta.
    save_csv(records, path)

    for model_name in selected:
        model_id = MODELS[model_name]
        for i, row in df.iterrows():
            status.write(
                f"Executando **{model_name}** — questão **{i+1}/{len(df)}** "
                f"({done+1}/{total})"
            )
            try:
                raw, elapsed = call_ollama(model_id, build_prompt(row))
                predicted = extract_option(raw)
                correct = row["Gabarito"]
                result = "Correta" if predicted == correct else "Errada"
                record = {
                    "Questão": i + 1,
                    "Modelo": model_name,
                    "Resposta do modelo": raw,
                    "Alternativa extraída": predicted or "N/A",
                    "Gabarito": correct,
                    "Resultado": result,
                    "Tempo (s)": round(elapsed, 3),
                }
            except Exception as exc:
                record = {
                    "Questão": i + 1,
                    "Modelo": model_name,
                    "Resposta do modelo": f"ERRO: {exc}",
                    "Alternativa extraída": "ERRO",
                    "Gabarito": row["Gabarito"],
                    "Resultado": "Erro de execução",
                    "Tempo (s)": None,
                }

            records.append(record)
            save_csv(records, path)  # checkpoint imediato
            done += 1
            progress.progress(done / total)

    status.success(f"Concluído. Arquivo salvo em: {path.name}")
    return pd.DataFrame(records), path


def summarize(df):
    rows = []
    for model in df["Modelo"].unique():
        s = df[df["Modelo"] == model]
        valid = s[s["Resultado"].isin(["Correta", "Errada"])]
        acertos = int((valid["Resultado"] == "Correta").sum())
        total = len(valid)
        rows.append({
            "Modelo": model,
            "Acertos": acertos,
            "Erros": total - acertos,
            "Acurácia (%)": round(acertos / total * 100, 2) if total else 0,
            "Tempo médio (s)": round(valid["Tempo (s)"].mean(), 3)
            if not valid.empty else None,
        })
    return pd.DataFrame(rows)


def main():
    st.set_page_config(page_title="Benchmark de LLMs — Piauí",
                       page_icon="🤖", layout="wide")
    st.title("🤖 Benchmark de LLMs Locais — Estado do Piauí")
    st.caption("Avaliação local com Ollama em 10 questões de múltipla escolha.")

    try:
        benchmark = load_benchmark()
    except Exception as exc:
        st.error(f"Erro ao carregar o benchmark: {exc}")
        st.stop()

    selected = st.sidebar.multiselect(
        "Modelos",
        list(MODELS.keys()),
        default=list(MODELS.keys()),
    )
    st.sidebar.info(f"Benchmark carregado: {len(benchmark)} questões.")

    st.markdown("### Modelos avaliados")
    cols = st.columns(3)
    for col, (name, model_id) in zip(cols, MODELS.items()):
        col.metric(name, model_id)

    st.markdown("""
    **Configuração:** mesmas questões, alternativas e prompt para todos.
    Temperatura = 0. O modo *thinking* é desativado via API para todos os
    modelos nesta execução, quando suportado. A resposta é normalizada para
    A–E e comparada ao gabarito.

    **Persistência:** cada resposta é salva imediatamente em `results/*.csv`.
    Assim, fechar o servidor não apaga as respostas já processadas.
    """)

    if not selected:
        st.warning("Selecione pelo menos um modelo.")
        st.stop()

    if st.button("🚀 Executar Benchmark", type="primary", use_container_width=True):
        try:
            requests.get("http://localhost:11434/api/version", timeout=5).raise_for_status()
        except Exception as exc:
            st.error(f"Ollama não está acessível: {exc}")
            st.stop()

        results, path = run_benchmark(benchmark, selected)
        st.session_state["results"] = results
        st.session_state["summary"] = summarize(results)
        st.session_state["path"] = str(path)

    if "summary" in st.session_state:
        summary = st.session_state["summary"]
        results = st.session_state["results"]

        st.markdown("## Resultados")
        st.dataframe(summary, use_container_width=True, hide_index=True)

        st.markdown("### Acurácia")
        st.bar_chart(summary.set_index("Modelo")["Acurácia (%)"])

        st.markdown("### Resultados por questão")
        pivot = results.pivot(index="Questão", columns="Modelo",
                              values="Alternativa extraída")
        st.dataframe(pivot, use_container_width=True)

        st.markdown("### Respostas detalhadas")
        st.dataframe(results, use_container_width=True, hide_index=True)

        st.download_button(
            "⬇️ Baixar resultados em CSV",
            results.to_csv(index=False).encode("utf-8-sig"),
            "resultados_benchmark_piaui.csv",
            "text/csv",
            use_container_width=True,
        )
        st.info(f"Checkpoint automático: `{st.session_state['path']}`")


if __name__ == "__main__":
    main()
