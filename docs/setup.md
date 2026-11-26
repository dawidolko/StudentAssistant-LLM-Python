# Setup

Two ways to run the project: everything in Docker, or Python on the host. Both use the same three models.

| Role | Model | Size | Why this one |
|---|---|---|---|
| chat | `hf.co/speakleash/Bielik-11B-v3.0-Instruct-GGUF:Q4_K_M` | 6.7 GB | a Polish model by SpeakLeash, good Polish and it follows a JSON schema |
| vision | `gemma3:4b` | 3.3 GB | reads text from photos and scans, small enough to sit next to Bielik |
| embeddings | `bge-m3` | 1.2 GB | multilingual embeddings for dense search over Polish documents |

About 11 GB of models in total and 12–16 GB of memory for the chat model and one other model loaded at once.

## 1. Docker (any system)

Requirements: Docker Desktop (or Docker Engine with Compose v2), about 15 GB of free disk and as much memory for
Docker as you can give it (Bielik alone needs about 8 GB).

```bash
git clone https://github.com/dawidolko/StudentAssistant-LLM-Python.git
cd StudentAssistant-LLM-Python
docker compose -f .tools/docker/docker-compose.yml up --build
```

The same command works in PowerShell or cmd on Windows; `start.bat` runs it in the background and `./start.sh` does
the same on Linux and macOS. The stack has three services:

- `ollama` serves the models on port 11434 inside the Compose network; the models live in the `ollama` volume,
- `models` runs once, pulls the three models and exits,
- `app` waits for `models`, then serves the web app on <http://localhost:7880>.

The CLI runs in the same container:

```bash
docker compose -f .tools/docker/docker-compose.yml exec app assistant check
docker compose -f .tools/docker/docker-compose.yml exec app assistant ask "Ile kosztuje duplikat legitymacji?"
```

Files written by the app (`out/`) are bind-mounted back to the host.

The web app has no login, so Compose publishes it on `127.0.0.1` only (`APP_BIND`, default `127.0.0.1`) and Ollama is not published at all. Set `APP_BIND=0.0.0.0` only when the app sits behind a reverse proxy that asks for a login; `APP_PORT` changes the port (default 7880).

### macOS: use the GPU

Docker on macOS has no access to the Apple GPU, so Ollama inside a container runs on the CPU only and Bielik 11B
becomes very slow. With Ollama installed natively ([ollama.com/download](https://ollama.com/download)) the container
can use it instead:

```bash
ollama pull hf.co/speakleash/Bielik-11B-v3.0-Instruct-GGUF:Q4_K_M && ollama pull gemma3:4b && ollama pull bge-m3
OLLAMA_HOST=http://host.docker.internal:11434 \
  docker compose -f .tools/docker/docker-compose.yml up --build --no-deps app
```

`./start.sh` does this automatically when it finds Ollama running on a Mac.

## 2. Python on the host

Requirements: Python 3.11 or newer and Ollama.

```bash
python3 -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pip install -e .
cp .env.example .env                  # Windows: copy .env.example .env
ollama pull hf.co/speakleash/Bielik-11B-v3.0-Instruct-GGUF:Q4_K_M
ollama pull gemma3:4b
ollama pull bge-m3
assistant check
```

`assistant check` lists the three models and says which one is missing.

## 3. Configuration

`config.yaml` holds the generation options of each task (`generation` for answers, `chat` for conversations,
`batch` for summaries and translations), the retriever settings and the paths; `.env` (or environment variables)
overrides the Ollama address and the model names:

| Variable | Default | Meaning |
|---|---|---|
| `OLLAMA_HOST` | `http://localhost:11434` | where Ollama listens |
| `CHAT_MODEL` | Bielik 11B v3.0 | the model that answers, chats, summarises and translates |
| `VISION_MODEL` | `gemma3:4b` | the model that reads images |
| `EMBED_MODEL` | `bge-m3` | the model behind dense search |

What every generation parameter does is described in [parameters.md](parameters.md).

## 4. Tests

```bash
pytest
```

The tests replace Ollama with a fake model, so they run without any model pulled.
