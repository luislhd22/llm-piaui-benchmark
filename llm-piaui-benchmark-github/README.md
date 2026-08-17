# Benchmark de LLMs Locais — Estado do Piauí

Aplicação Web desenvolvida em Python/Streamlit para avaliar três modelos de linguagem executados localmente com **Ollama**, utilizando um benchmark acadêmico de 10 questões de múltipla escolha sobre o Estado do Piauí.

## Objetivo

Comparar o desempenho de três LLMs pequenos em um conjunto de 10 questões, utilizando **acurácia** como métrica principal e registrando também o tempo médio de resposta.

## Modelos avaliados

| Modelo | Desenvolvedor | Identificação no Ollama |
|---|---|---|
| Llama 3.2 1B | Meta | `llama3.2:1b` |
| Qwen 3.5 2B | Alibaba / Qwen | `qwen3.5:2b` |
| Gemma 3 1B | Google DeepMind | `gemma3:1b` |

## Ambiente utilizado

- Python: **3.13.7**
- Ollama: **0.32.14**
- Processador: **13th Gen Intel Core i5-13420H (2.10 GHz)**
- Memória RAM: **16 GB DDR5 (5200 MT/s)**
- GPU: **Intel UHD Graphics (128 MB)**
- Sistema: Windows, 64 bits / x64

As inferências foram realizadas localmente por meio da API do Ollama em `http://localhost:11434`.

## Metodologia

O benchmark contém **10 questões de múltipla escolha**, cada uma com cinco alternativas (A–E) e um gabarito previamente definido.

Todos os modelos receberam:

- as mesmas 10 questões;
- as mesmas cinco alternativas;
- o mesmo prompt de instrução;
- temperatura `0`;
- geração sem saída de *thinking* (`think: false`), quando suportada pela API/modelo;
- limite de geração de 16 tokens.

A aplicação identifica a alternativa produzida pelo modelo, compara com o gabarito e registra:

- questão;
- modelo;
- resposta original;
- alternativa extraída;
- gabarito;
- resultado (correta/errada);
- tempo de resposta.

Os resultados são salvos em CSV após cada inferência, funcionando como checkpoint para evitar perda dos dados caso a aplicação seja interrompida.

## Resultados oficiais

A execução definitiva realizou **30 inferências (10 questões × 3 modelos)**.

| Modelo | Acertos | Erros | Acurácia | Tempo médio |
|---|---:|---:|---:|---:|
| **Qwen 3.5 2B** | **4** | 6 | **40%** | 4,939 s |
| **Llama 3.2 1B** | 3 | 7 | 30% | **4,527 s** |
| **Gemma 3 1B** | 2 | 8 | 20% | 4,967 s |

O arquivo `results/resultado_final.csv` contém os dados brutos da execução oficial.

### Observação sobre o benchmark

Como o conjunto possui apenas 10 questões, cada resposta correta corresponde a 10 pontos percentuais de acurácia. Portanto, os resultados devem ser interpretados como uma comparação **dentro das condições deste experimento**, e não como uma avaliação geral dos modelos.

## Como executar

### 1. Pré-requisitos

Instale:

- Python 3.13 ou compatível;
- Ollama;
- os três modelos utilizados no experimento.

### 2. Criar ambiente virtual

No terminal, dentro da pasta do projeto:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Instalar dependências

```powershell
pip install -r requirements.txt
```

### 4. Baixar os modelos no Ollama

```powershell
ollama pull llama3.2:1b
ollama pull qwen3.5:2b
ollama pull gemma3:1b
```

### 5. Executar a aplicação

```powershell
streamlit run app.py
```

A aplicação será aberta no navegador e utilizará o Ollama local para realizar as inferências.

## Estrutura do projeto

```text
llm-piaui-benchmark/
├── app.py
├── perguntas_piaui10.xlsx
├── requirements.txt
├── README.md
├── .gitignore
└── results/
    └── resultado_final.csv
```

## Dependências

As principais dependências são:

- [Streamlit](https://streamlit.io/) — interface Web;
- [Requests](https://requests.readthedocs.io/) — comunicação HTTP com a API local do Ollama;
- [Pandas](https://pandas.pydata.org/) — manipulação dos dados e resultados;
- [OpenPyXL](https://openpyxl.readthedocs.io/) — leitura do benchmark em formato XLSX.

## Referências técnicas

- [Ollama — documentação da API](https://docs.ollama.com/api)
- [Ollama — API de Chat](https://docs.ollama.com/api/chat)
- [Ollama — Llama 3.2](https://ollama.com/library/llama3.2)
- [Ollama — Qwen 3.5](https://ollama.com/library/qwen3.5)
- [Ollama — Gemma 3](https://ollama.com/library/gemma3)
- [Streamlit — documentação](https://docs.streamlit.io/)

## Contexto acadêmico

Projeto desenvolvido como parte da atividade prática da disciplina **Tópicos em Inteligência Artificial — 2026.2**, da UFPI, envolvendo execução local e avaliação de LLMs.
