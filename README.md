# Student Assistant LLM

> 🎓 **A Polish student assistant on Bielik 11B** - answers that cite the paragraph of the university rules they rest on, questions about photos of notices, batch summaries and translations, and a chat about your own files, all on Ollama with no paid API

A Python application for students of the fictional **Akademia Przykładowa**. Ask about exams, grants, the dean's office or the dormitory and the answer comes from the university documents with the paragraph it rests on (`[§3.2]`); when the documents do not have the answer, the assistant says so instead of inventing one. A photo of a notice or a timetable is read by a vision model first, a whole folder of notes is summarised and translated (Polish ↔ English) in one run, and a chat answers questions about uploaded text files, citing the file, with a `.txt` report and an `.svg` chart.

Everything runs locally: **Bielik 11B v3.0** (SpeakLeash) for Polish, `gemma3:4b` for images and `bge-m3` for search, served by Ollama. It is a team project of the *Introduction to Large Language Models* course at the University of Rzeszów, so the README maps every feature to the grading thresholds, and every number below comes from a real run.

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Ollama](https://img.shields.io/badge/Ollama-0.32-000000?logo=ollama&logoColor=white)
![Bielik](https://img.shields.io/badge/Bielik-11B_v3.0-B91C1C)
![Gradio](https://img.shields.io/badge/Gradio-6.32-F97316?logo=gradio&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

---

## 🎯 Key Features

- 📜 **Answers with a source** — hybrid search (BM25 + `bge-m3` embeddings, Reciprocal Rank Fusion) finds the paragraphs, and Bielik answers with the paragraph id; the JSON schema lets it cite only paragraphs it was shown.
- 🛑 **No source, no answer** — an answer marked unsupported, without a source or citing a paragraph that was not retrieved is replaced with "not in the documents"; out of scope questions are declined, not invented.
- 💬 **Console chat** — `assistant talk`, a plain chat with Bielik that keeps the history.
- 🖼️ **Photos and scans** — `gemma3:4b` writes out the text of a notice, poster or timetable, and Bielik answers the question about it.
- 📦 **Batch** — every `.txt` and `.md` file in a folder gets a summary and a translation into the other language, with a table of the run.
- 🗨️ **Chat about files** — upload text files and ask; answers cite the file, follow-up questions work, `/report`, `/chart` and `/save` write the output files.
- 📊 **Honest evaluation** — Bielik with and without RAG on 32 labelled questions, and the three retrievers by recall and MRR.
- 🖥️ **Two interfaces, one core** — a Typer + Rich CLI and a Gradio web app with six tabs, a Polish / English interface and a light / dark theme, on the same `Assistant` class.
- 🐳 **One-command start** — Docker Compose starts Ollama, pulls the models and serves the app.

---

## 🎓 Grading Thresholds

| Grade | Requirement | Where it is done |
|---|---|---|
| **3.0** | An existing tool for the basic task, setup steps, what the parameters mean, usage examples | Ollama + Bielik 11B; `assistant talk`; [docs/setup.md](docs/setup.md); [docs/parameters.md](docs/parameters.md) with an [experiment](examples/parameters/README.md) |
| **3.5** | Multimodal input | `assistant image` and the *Image* tab: text read from photos and scans by `gemma3:4b`, answered by Bielik |
| **4.0** | A Python app that automates work | `assistant batch` and the *Batch* tab: summaries and PL ↔ EN translations of a whole folder |
| **4.5** | Conversation through the model API with prompt engineering, questions about uploaded text files, `.txt` and `.svg` output | `assistant chat` and the *Chat about files* tab: system prompt, few-shot, history, `/report` → `.txt`, `/chart` → `.svg` |
| **5.0** | Answers from the model's knowledge and from documents (RAG) | `assistant ask`: paragraphs found by hybrid search, answers that cite them, compared with the model alone in `assistant evaluate` |

The full write-up for the course (in Polish) is in [docs/Sprawozdanie_Projekt_LLM.pdf](docs/Sprawozdanie_Projekt_LLM.pdf) and [docs/Sprawozdanie_Projekt_LLM.docx](docs/Sprawozdanie_Projekt_LLM.docx); its LaTeX sources are in [docs/report/](docs/report/) and `docs/report/build.sh` rebuilds both. `scripts/package.sh` packs the submission zip.

---

## 📊 Results & Screenshots

### Web app

[<img src="docs/screenshots/01_ask.png" alt="Ask tab: a question about the rector's grant answered from the documents, with the cited paragraph §7.3 and the retrieved paragraphs" width="100%"/>](docs/screenshots/01_ask.png)

| Image | Batch |
|---|---|
| [<img src="docs/screenshots/02_image.png" alt="Image tab: text read from a grant poster and the answer about the amount and the deadline" width="100%"/>](docs/screenshots/02_image.png) | [<img src="docs/screenshots/03_batch.png" alt="Batch tab: tiles, the table of summaries and the translated files" width="100%"/>](docs/screenshots/03_batch.png) |
| **Chat about files** | **Documents (RAG)** |
| [<img src="docs/screenshots/04_chat.png" alt="Chat tab: a question about Erasmus+ and a follow-up, answers citing the file" width="100%"/>](docs/screenshots/04_chat.png) | [<img src="docs/screenshots/05_knowledge.png" alt="Documents tab: paragraphs found for a question about the dormitory and the whole knowledge base" width="100%"/>](docs/screenshots/05_knowledge.png) |

### Evaluation

`assistant evaluate` on 32 labelled questions: 28 about the documents (six of them worded without the words of the paragraph) and 4 outside them.

| Variant | Facts correct | Right paragraph | Declined out of scope | Declined in scope | s / answer |
|---|---|---|---|---|---|
| Bielik without RAG | 0.393 | – | 0.250 | 0.000 | 18.4 |
| **Bielik + RAG** | **1.000** | **1.000** | **1.000** | 0.000 | 19.2 |

| Retriever | Recall@1 | Recall@3 | MRR |
|---|---|---|---|
| BM25 | 0.893 | 0.964 | 0.927 |
| Dense (`bge-m3`) | **0.964** | 0.964 | **0.971** |
| **Hybrid (RRF)** | 0.893 | **1.000** | 0.946 |

What the numbers say:

- **Without RAG** Bielik got 39% of the facts, mostly where the invented rules match common Polish rules (two absences, seven days, quiet hours from 22:00). It never guessed the values specific to this university, and 3 of 4 out of scope questions got a confident invention: a rector "prof. dr hab. Jan Kowalski", a library phone number, ECTS rules for Erasmus+.
- **With RAG** every fact came with the right paragraph, all four out of scope questions were declined and no answerable question was refused, at almost the same speed.
- **Hybrid search** is the only method with the right paragraph always in the top three, which is what matters with four paragraphs in the prompt; dense search ranks it first most often.

### Example output

| Folder | Content |
|---|---|
| [examples/evaluation/](examples/evaluation/) | every answer of both variants, the metrics and the chart |
| [examples/parameters/](examples/parameters/) | the parameter experiment, including `num_ctx` silently dropping the start of a long prompt |
| [examples/batch/](examples/batch/) | summaries and translations of the four sample files, `summary.csv` |
| [examples/chat/](examples/chat/) | a five-question chat about the sample files, its `report.txt` and `chart.svg` |
| [examples/talk/](examples/talk/) | a console chat where the last question only makes sense with the history |

---

## 🏗️ How It Works

```
 question ──► hybrid search ──► Bielik 11B ──► check the answer ──► answer
              BM25 + bge-m3     system prompt   valid JSON?          text with [§X.Y]
              (RRF, top 4)      + few-shot      sources retrieved?   + cited paragraphs
                                + paragraphs    supported?           or "not in the documents"

 photo ──► gemma3:4b writes out the text ──► Bielik answers from that text
 folder ──► language guess ──► summary + translation per file ──► summary.csv
 files ──► system prompt with the files ──► chat with history ──► /report /chart /save
```

1. **Retrieve** — the knowledge base is split into 36 paragraphs (`§1.1`–`§8.5`); hybrid search returns the four best.
2. **Answer** — Bielik gets the persona, one few-shot example and the paragraphs, and answers with `{answer, sources, supported}`, where `sources` may only hold the ids it was shown.
3. **Check** — invalid JSON is retried once; an unsupported answer, an answer without a source or one that cites an unseen paragraph is replaced with "not in the documents".

---

## 🛠️ Technology Stack

| Layer | Technology |
|---|---|
| Model server | Ollama 0.32 (natively with Metal on macOS, or the `ollama/ollama` container) |
| Chat model | Bielik 11B v3.0 Instruct, Q4_K_M GGUF from `hf.co/speakleash` (6.7 GB) |
| Vision model | `gemma3:4b` (3.3 GB) |
| Embeddings | `bge-m3` (multilingual, 1.2 GB) |
| Retrieval | rank-bm25, NumPy, Reciprocal Rank Fusion |
| Validation | Pydantic 2 (the schema is also the `format` sent to Ollama) |
| Interfaces | Typer + Rich (CLI), Gradio 6.32 (web) |
| Reports | pandas, matplotlib (SVG) |
| Tests | pytest with a fake model, ruff |

---

## 🚀 Getting Started

### Prerequisites

- **Docker** with Compose v2 — for the one-command path (about 11 GB of models)
- or **Python 3.11+** and **[Ollama](https://ollama.com/download)** — for running on the host
- 16 GB of memory or more: Bielik 11B alone needs about 8 GB

### Run with Docker (recommended)

The same Compose file runs on every system. It starts Ollama, pulls the three models on the first run and serves the app at **http://localhost:7880**.

**Windows** (PowerShell or cmd, Docker Desktop running):

```powershell
git clone https://github.com/dawidolko/StudentAssistant-LLM-Python.git
cd StudentAssistant-LLM-Python
docker compose -f .tools/docker/docker-compose.yml up --build
```

or run `start.bat`, which starts the stack in the background and waits until the app answers.

**Linux**:

```bash
git clone https://github.com/dawidolko/StudentAssistant-LLM-Python.git
cd StudentAssistant-LLM-Python
docker compose -f .tools/docker/docker-compose.yml up --build
```

or `./start.sh`. Ollama in the container runs on the CPU, so an answer of Bielik 11B takes much longer than on a GPU.

**macOS**: Docker on a Mac cannot use the Apple GPU, so with [Ollama](https://ollama.com/download) installed natively the app container should use it:

```bash
git clone https://github.com/dawidolko/StudentAssistant-LLM-Python.git
cd StudentAssistant-LLM-Python
./start.sh
```

`start.sh` pulls the models into the native Ollama if needed and runs only the app container, the same as:

```bash
OLLAMA_HOST=http://host.docker.internal:11434 \
  docker compose -f .tools/docker/docker-compose.yml up --build --no-deps app
```

**Every system**, the CLI inside the running container and stopping the stack:

```bash
docker compose -f .tools/docker/docker-compose.yml exec app assistant check
docker compose -f .tools/docker/docker-compose.yml exec app assistant ask "Ile kosztuje duplikat legitymacji?"
docker compose -f .tools/docker/docker-compose.yml down
```

The web app has no login, so it is published on `127.0.0.1` only (`APP_BIND`, default `127.0.0.1`; `APP_PORT`, default 7880) and Ollama is not published at all. Set `APP_BIND=0.0.0.0` only behind a reverse proxy that asks for a login.

### Run on the host

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt && pip install -e .
ollama pull hf.co/speakleash/Bielik-11B-v3.0-Instruct-GGUF:Q4_K_M && ollama pull gemma3:4b && ollama pull bge-m3
assistant check
```

Step-by-step instructions and every configuration variable are in [docs/setup.md](docs/setup.md).

### Commands

| Command | What it does |
|---|---|
| `assistant check` | Checks the connection to Ollama and that the models are pulled |
| `assistant talk` | Plain console chat with Bielik, with history (`/exit` to leave) |
| `assistant ask "pytanie" [--mode rag\|plain]` | One answer from the documents with its paragraphs, or from the model alone |
| `assistant image data/images/ogloszenie_egzamin.png -q "Kiedy egzamin?"` | Reads the image, then answers about it |
| `assistant batch data/documents -o out/batch` | Summaries and translations of every `.txt` and `.md` file |
| `assistant chat data/documents` | Chat about files; `/report`, `/chart`, `/save`, `/exit` |
| `assistant knowledge [--query "..."]` | Lists or searches the paragraphs |
| `assistant evaluate [--rescore]` | Compares the retrievers and Bielik with and without RAG |
| `assistant web` | The Gradio app on port 7880 |
| `python scripts/parameter_experiment.py` | The parameter experiment for [docs/parameters.md](docs/parameters.md) |
| `pytest` | Unit tests, no Ollama needed |

### Web app

| Tab | Content |
|---|---|
| **Ask** | A question, RAG or the model alone, the answer card with the cited paragraphs |
| **Image** | Upload a photo or scan, ask about it, see the text that was read |
| **Batch** | Upload text files, get summaries, translations, a table and the files to download |
| **Chat about files** | Load files, ask with follow-ups, save the report, the chart and the chat log |
| **Documents (RAG)** | Search with BM25, dense or hybrid retrieval and read all 36 paragraphs |
| **Evaluation** | The results of `assistant evaluate` |

The toolbar switches the interface between **Polish and English** and between the **light and dark** theme; both choices are remembered in the browser. Only the interface changes language: documents and answers stay as they are.

---

## 📁 Project Structure

```
StudentAssistant-LLM-Python/
├── 🐍 src/assistant/
│   ├── config.py              # config.yaml + .env
│   ├── llm.py                 # Ollama client: chat, stream, image, embeddings
│   ├── prompts.py             # persona, grounded RAG prompt with few-shot, image, batch and file-chat prompts
│   ├── schema.py              # GroundedReply and Answer; the schema sent as Ollama's format
│   ├── knowledge.py           # the documents split into §X.Y paragraphs
│   ├── retrieval.py           # BM25, bge-m3 embeddings, Reciprocal Rank Fusion
│   ├── rag.py                 # answers that cite paragraphs, checked in code; the model alone
│   ├── vision.py              # text read from an image and the answer about it
│   ├── batch.py               # summaries and translations of a folder
│   ├── chat.py                # chat about files with history, report and chart
│   ├── report.py              # SVG charts
│   ├── evaluate.py            # retriever and answer metrics
│   ├── service.py             # Assistant: one entry point for the CLI and the web app
│   ├── cli/                   # Typer commands split by area, Rich views
│   └── web/                   # Gradio app, PL/EN interface, one file per tab in web/tabs/
├── 📊 data/
│   ├── knowledge/             # four invented documents of Akademia Przykładowa, 36 paragraphs
│   ├── questions.csv          # 32 labelled questions with the gold paragraph and key facts
│   ├── documents/             # sample files for the batch and the chat
│   └── images/                # 6 generated notices, timetables and notes
├── 📈 examples/               # results of real runs: evaluation, parameters, batch, chat, talk
├── 📚 docs/
│   ├── setup.md               # setup on every system
│   ├── parameters.md          # Ollama parameters explained
│   ├── screenshots/           # the web app
│   ├── Sprawozdanie_Projekt_LLM.pdf / .docx   # the course report (Polish)
│   └── report/                # its LaTeX sources, one file per section, and build.sh
├── 📜 scripts/                # sample images, experiments, example chats, report screenshots, package.sh
├── 🧪 tests/                  # pytest with a fake model
├── 🐳 .tools/docker/          # Dockerfile and docker-compose.yml
├── ⚙️ config.yaml             # models, generation options per task, retrieval
├── 🚀 start.sh / start.bat
└── 📦 requirements.txt / pyproject.toml
```

---

## ⚠️ Limitations

- The documents and the test questions were written together for this project, so the RAG numbers are optimistic; real university rules are longer and less tidy. One question is about 3.6 percentage points.
- `gemma3:4b` reads printed notices well, handwriting with small mistakes, and can shift the cells of a table so that the answer about it is wrong (see the timetable example in the report).
- One answer of Bielik 11B takes 15–30 s on an M3 Pro laptop and much longer on a CPU (Docker on macOS).
- In the chat about files Bielik sometimes answers in Polish when the question is in English, and the batch translation also translates proper names.
- Every document is invented; Akademia Przykładowa does not exist.

---

## 📄 License

This project is open source and available under the terms described in the [LICENSE](LICENSE) file.

---

## 👨‍💻 Authors

- **Piotr Rojek**
- **[Dawid Olko](https://github.com/dawidolko)** — [dawidolko.pl](https://dawidolko.pl/) · [LinkedIn](https://www.linkedin.com/in/dawidolko/)
