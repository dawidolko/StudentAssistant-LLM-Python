# AGENTS.md

Guide for agents working on Student Assistant. Add a section per area as conventions emerge — do not pad sections
with content that is not established yet.

## What this project is

A Polish student assistant on Bielik 11B served by Ollama: a console chat, questions about photos read by a vision
model, batch summaries and translations, a chat about uploaded files and answers grounded in the documents of the
fictional Akademia Przykładowa (RAG). A Typer CLI and a Gradio web app share one `Assistant` class. It is a team
project of a university course on large language models.

Read [README.md](README.md) first — it documents the architecture and the commands used day to day.

## Language

**Code, names, comments, the README and `docs/*.md` are English.** The course report in `docs/report/` is Polish,
and so are the documents and questions in `data/`.

## Comments

Every code file starts with one multi-line block comment (a module docstring in Python) that says what the file does
and why it looks the way it does. There are no other comments in the code; CLI help texts live in the `HELP` tables.

## Data

Every document in `data/` is invented. Never add real university documents, real people or personal data.

## Results

Every number in the README, the report and `examples/` comes from a real run. After changing a prompt, the schema,
the documents or the retriever, run `assistant evaluate` again and update the numbers.

## Before finishing

- [ ] `ruff check .` and `ruff format --check .` pass.
- [ ] `pytest` passes (no Ollama needed).
- [ ] `docker compose -f .tools/docker/docker-compose.yml build` succeeds.
- [ ] No `.env`, models or `out/` committed.
