<div align="center">

<img src="docs/assets/logo.svg" width="96" alt="Student Assistant LLM logo">

# Asystent studenta

**A Polish student assistant on Bielik 11B that answers from the documents of the university and says which paragraph the answer comes from**

[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-1e3a5f)](pyproject.toml)
[![Bielik 11B v3.0 on Ollama](https://img.shields.io/badge/Bielik_11B_v3.0-Ollama-1e3a5f)](docs/setup.md)
[![MIT License](https://img.shields.io/badge/license-MIT-c8902a)](LICENSE)

<img src="docs/screenshots/01_ask.png" alt="The Ask view: a conversation with numbered footnotes under each answer and the cited paragraph of the grant rules unfolded under Sources" width="88%"/>

</div>

## Contents

1. [Overview](#overview)
2. [Features by grade](#features-by-grade)
3. [Architecture](#architecture)
4. [Installation](#installation)
5. [Usage](#usage)
6. [Evaluation](#evaluation)
7. [Project layout](#project-layout)
8. [Limitations](#limitations)
9. [Team](#team)
10. [License](#license)

## Overview

Akademia Przykładowa is a fictional university with four invented documents: the study rules, the dean's office FAQ, the grant rules and the dormitory rules, 36 paragraphs numbered `§1.1` to `§8.5`. Students ask about exams, grants or the dormitory in Polish, and the assistant answers from those documents with the paragraph in brackets (`[§3.2]`). When no paragraph supports an answer, it says so and sends the student to the dean's office instead of inventing one.

Around that core the project covers the rest of a student's paperwork: a photo of a notice or a timetable is read by a vision model and answered by Bielik, a folder of notes is summarised and translated between Polish and English in one run, and a chat answers questions about uploaded text files and writes a `.txt` report and an `.svg` chart.

Everything runs locally on [Ollama](https://ollama.com) with no paid API: **Bielik 11B v3.0** (SpeakLeash) for Polish, `gemma3:4b` for images and `bge-m3` for search. It is a team project of the *Introduction to Large Language Models* course; every number in this file comes from a real run, and the course write-up in Polish is [docs/Sprawozdanie_Projekt_LLM.pdf](docs/Sprawozdanie_Projekt_LLM.pdf) (also as [.docx](docs/Sprawozdanie_Projekt_LLM.docx)).

## Features by grade

| Grade | Requirement | Where it is done |
|---|---|---|
| 3.0 | An existing tool for the basic task, setup, the parameters explained, examples | Ollama with Bielik 11B and the console chat `assistant talk`; [docs/setup.md](docs/setup.md); [docs/parameters.md](docs/parameters.md) with a [parameter experiment](examples/parameters/README.md) |
| 3.5 | Multimodal input | `assistant image` and the *Image* view: `gemma3:4b` writes out the text of a photo or scan, Bielik answers the question about it |
| 4.0 | A Python app that automates work | `assistant batch` and the *Batch* view: a summary and a PL ↔ EN translation of every file in a folder, with a progress bar and `summary.csv` |
| 4.5 | Conversation through the API with prompt engineering about uploaded text files, `.txt` and `.svg` output | `assistant chat` and the *Chat about files* view: system prompt, a few-shot example, history and follow-ups, `/report` → `.txt`, `/chart` → `.svg`, `/save` |
| 5.0 | Answers from the model's knowledge and from documents (RAG) | `assistant ask`: hybrid search finds the paragraphs, the answer cites them, an unsupported answer is withheld; `assistant evaluate` compares it with the model alone |

## Architecture

```mermaid
flowchart LR
    Q([Question]) --> R[Hybrid search<br/>BM25 + bge-m3, RRF, top 4]
    K[(36 paragraphs<br/>data/knowledge)] --> R
    R --> B[Bielik 11B<br/>persona + few-shot + paragraphs]
    B --> C{Checks in code}
    C -- "valid JSON, supported,<br/>cites only retrieved §" --> A([Answer with §X.Y])
    C -- otherwise --> N([Not in the documents])
    I([Photo or scan]) --> V[gemma3:4b reads the text] --> B2[Bielik answers from it]
    F([Folder of notes]) --> S[Summary + translation per file] --> T[(summary.csv)]
    U([Uploaded files]) --> H[Chat with history] --> O[(report.txt, chart.svg, log)]
```

1. **Retrieve.** The documents are split into paragraphs by their `§` headings. BM25 on Polish word stems and `bge-m3` embeddings each rank all 36, and Reciprocal Rank Fusion (k = 60) merges the two lists.
2. **Answer.** Bielik gets the persona, one worked example and the four best paragraphs, and replies in JSON `{answer, sources, supported}`. The schema sent as Ollama's `format` lists the retrieved ids as the only allowed sources.
3. **Check.** Invalid JSON is retried once. An answer marked unsupported, without a source or citing a paragraph that was not retrieved is replaced with "not in the documents".

The CLI (Typer + Rich) and the web app (Gradio) are thin layers over one `Assistant` class in [src/assistant/service.py](src/assistant/service.py); settings live in [config.yaml](config.yaml) and `.env`.

| Layer | Technology |
|---|---|
| Models | Bielik 11B v3.0 Instruct Q4_K_M (`hf.co/speakleash`), `gemma3:4b`, `bge-m3`, all on Ollama 0.32 |
| Retrieval | rank-bm25, NumPy, Reciprocal Rank Fusion |
| Validation | Pydantic 2 |
| Interfaces | Typer + Rich, Gradio 6.32 |
| Output | pandas, matplotlib (SVG) |
| Quality | pytest with a fake model, ruff |

## Installation

You need about 11 GB of disk for the models and 16 GB of memory (Bielik 11B alone takes about 8 GB). Docker Compose starts Ollama, pulls the three models on the first run and serves the app at **http://localhost:7880**.

### Docker on Windows

With Docker Desktop running, in PowerShell or cmd:

```powershell
git clone https://github.com/dawidolko/StudentAssistant-LLM-Python.git
cd StudentAssistant-LLM-Python
docker compose -f .tools/docker/docker-compose.yml up --build
```

`start.bat` does the same in the background and waits until the app answers.

### Docker on Linux

```bash
git clone https://github.com/dawidolko/StudentAssistant-LLM-Python.git
cd StudentAssistant-LLM-Python
docker compose -f .tools/docker/docker-compose.yml up --build    # or ./start.sh
```

Ollama in the container runs on the CPU, so an answer takes much longer than on a GPU.

### Docker on macOS

Docker on a Mac cannot use the Apple GPU, so install [Ollama](https://ollama.com/download) natively and let only the app run in a container:

```bash
git clone https://github.com/dawidolko/StudentAssistant-LLM-Python.git
cd StudentAssistant-LLM-Python
./start.sh
```

`start.sh` pulls the models into the native Ollama if needed and then runs:

```bash
OLLAMA_HOST=http://host.docker.internal:11434 \
  docker compose -f .tools/docker/docker-compose.yml up --build --no-deps app
```

### Commands for the running stack

```bash
docker compose -f .tools/docker/docker-compose.yml exec app assistant check
docker compose -f .tools/docker/docker-compose.yml exec app assistant ask "Ile kosztuje duplikat legitymacji?"
docker compose -f .tools/docker/docker-compose.yml down
```

The web app has no login, so Compose publishes it on `127.0.0.1` only (`APP_BIND`, default `127.0.0.1`; `APP_PORT`, default 7880) and does not publish Ollama at all. Set `APP_BIND=0.0.0.0` only behind a reverse proxy that asks for a login.

### On the host

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt && pip install -e .
ollama pull hf.co/speakleash/Bielik-11B-v3.0-Instruct-GGUF:Q4_K_M
ollama pull gemma3:4b && ollama pull bge-m3
assistant check
```

Every step and every setting is described in [docs/setup.md](docs/setup.md).

## Usage

### Command line

| Command | What it does |
|---|---|
| `assistant check` | Checks the connection to Ollama and that the three models are pulled |
| `assistant talk` | Console chat with Bielik that keeps the history (`/exit` to leave) |
| `assistant ask "pytanie" [--mode rag\|plain]` | One answer from the documents with its paragraphs, or from the model alone |
| `assistant image data/images/ogloszenie_egzamin.png -q "Kiedy egzamin?"` | Reads the image, then answers the question about it |
| `assistant batch data/documents -o out/batch` | Summaries and translations of every `.txt` and `.md` file |
| `assistant chat data/documents` | Chat about files with `/report`, `/chart`, `/save` and `/exit` |
| `assistant knowledge [--query "..."] [--method bm25\|dense\|hybrid]` | Lists or searches the paragraphs |
| `assistant evaluate [--rescore]` | Scores the retrievers and Bielik with and without RAG |
| `assistant web [--port 7880]` | Starts the web app |
| `python scripts/parameter_experiment.py` | The experiment behind [docs/parameters.md](docs/parameters.md) |
| `pytest` | Unit tests; no Ollama needed |

### Web app

A slim top bar names the university and shows, in one quiet line, whether Ollama answers and which models are in use. The sidebar on the left switches between six views and holds the **PL / EN** and **light / dark** switches; the choices are remembered in the browser. Only the interface changes language, never the documents or the answers.

| View | What it does |
|---|---|
| **Ask** | A conversation; each answer carries numbered footnotes, and the cited paragraphs fold out under *Sources* |
| **Image** | Upload a photo or scan, ask about it, see the text that was read |
| **Batch** | Upload text files and get summaries, translations, a table and the files to download |
| **Chat about files** | Load files, ask with follow-ups, save the report, the chart and the log |
| **Documents (RAG)** | Search with BM25, dense or hybrid retrieval and read all 36 paragraphs |
| **Evaluation** | The results of the last `assistant evaluate` |

| Image | Batch |
|---|---|
| [<img src="docs/screenshots/02_image.png" alt="Image view: the text read from a grant poster and the answer about the amount and the deadline" width="100%"/>](docs/screenshots/02_image.png) | [<img src="docs/screenshots/03_batch.png" alt="Batch view: figures of the run, the table of summaries and the files to download" width="100%"/>](docs/screenshots/03_batch.png) |
| **Chat about files** | **Documents (RAG)** |
| [<img src="docs/screenshots/04_chat.png" alt="Chat view: a question about Erasmus+ and a follow-up, both answers citing the file" width="100%"/>](docs/screenshots/04_chat.png) | [<img src="docs/screenshots/05_knowledge.png" alt="Documents view: paragraphs found for a question about the dormitory and the register of all paragraphs" width="100%"/>](docs/screenshots/05_knowledge.png) |
| **Evaluation** | **English, dark theme** |
| [<img src="docs/screenshots/06_evaluation.png" alt="Evaluation view: the chart and the tables of the last run" width="100%"/>](docs/screenshots/06_evaluation.png) | [<img src="docs/screenshots/07_dark_en.png" alt="The Ask view in English with the dark theme" width="100%"/>](docs/screenshots/07_dark_en.png) |

## Evaluation

`assistant evaluate` asks 32 labelled questions from [data/questions.csv](data/questions.csv): 28 about the documents (six worded without the words of the paragraph) and 4 that the documents cannot answer.

| Variant | Facts correct | Right paragraph | Declined out of scope | Declined in scope | s / answer |
|---|---|---|---|---|---|
| Bielik without RAG | 0.393 | – | 0.250 | 0.000 | 18.4 |
| Bielik + RAG | **1.000** | **1.000** | **1.000** | 0.000 | 19.2 |

| Retriever | Recall@1 | Recall@3 | MRR |
|---|---|---|---|
| BM25 | 0.893 | 0.964 | 0.927 |
| Dense (`bge-m3`) | **0.964** | 0.964 | **0.971** |
| Hybrid (RRF) | 0.893 | **1.000** | 0.946 |

- **Without RAG** Bielik got 39% of the facts, mostly where the invented rules match common Polish ones (two absences, seven days, quiet hours from 22:00). It never guessed the values specific to this university, and three of the four questions outside the documents got a confident invention: a rector "prof. dr hab. Jan Kowalski", a library phone number, ECTS rules for Erasmus+.
- **With RAG** every fact came with the right paragraph, all four questions outside the documents were declined and no answerable question was refused, at almost the same speed.
- **Hybrid search** is the only retriever with the right paragraph always in the top three, which is what counts with four paragraphs in the prompt; dense search puts it first most often.

Outputs of real runs:

| Folder | Content |
|---|---|
| [examples/evaluation/](examples/evaluation/) | every answer of both variants, the metrics and the chart |
| [examples/parameters/](examples/parameters/) | the parameter experiment, including `num_ctx` silently dropping the start of a long prompt |
| [examples/batch/](examples/batch/) | summaries and translations of the four sample files and `summary.csv` |
| [examples/chat/](examples/chat/) | a five-question chat about the sample files with its `report.txt` and `chart.svg` |
| [examples/talk/](examples/talk/) | a console chat whose last question only makes sense with the history |

## Project layout

```
StudentAssistant-LLM-Python/
├── src/assistant/
│   ├── config.py, llm.py      settings and the Ollama client (chat, stream, image, embeddings)
│   ├── prompts.py, schema.py  prompts with the few-shot example; the JSON schema sent as Ollama's format
│   ├── knowledge.py           documents split into §X.Y paragraphs
│   ├── retrieval.py, rag.py   BM25, bge-m3, RRF; answers that cite paragraphs, checked in code
│   ├── vision.py, batch.py    images; summaries and translations of a folder
│   ├── chat.py, report.py     chat about files with report and SVG chart
│   ├── evaluate.py            retriever and answer metrics
│   ├── service.py             Assistant, shared by the CLI and the web app
│   ├── cli/                   Typer commands and Rich views
│   └── web/                   Gradio app: top bar, sidebar, one module per view in web/views/
├── data/                      invented documents, labelled questions, sample files and images
├── examples/                  outputs of real runs
├── docs/                      setup.md, parameters.md, screenshots/, the report (PDF, DOCX, LaTeX sources)
├── scripts/                   sample images, experiments, example chats, screenshots, package.sh
├── tests/                     pytest with a fake model
├── .tools/docker/             Dockerfile and docker-compose.yml
├── config.yaml                models, generation options per task, retrieval
└── start.sh, start.bat
```

## Limitations

- The documents and the test questions were written together for this project, so the RAG numbers are optimistic; real university rules are longer and less tidy. One question is worth about 3.6 percentage points.
- `gemma3:4b` reads printed notices well and handwriting with small mistakes, and it can shift the cells of a table so that the answer about it is wrong (the timetable example in the report).
- One answer of Bielik 11B takes 15–30 s on an M3 Pro laptop and much longer on a CPU.
- In the chat about files Bielik sometimes answers in Polish when the question is in English, and the batch translation also translates proper names.
- Every document is invented; Akademia Przykładowa does not exist.

## Team

- **Piotr Rojek**
- **[Dawid Olko](https://github.com/dawidolko)**

## License

MIT, see [LICENSE](LICENSE).
