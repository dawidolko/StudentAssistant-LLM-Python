"""
Evaluation on the labelled questions: the three retrievers (recall@1, recall@3, MRR against the gold paragraph)
and the chat model without and with RAG. An answer counts as correct when every key fact of the question appears in
it after normalisation (decimal commas, spaces in numbers, "złotych"); a fact may list alternatives with "/". Out of
scope questions count as handled when the answer declines instead of inventing.
"""

import re
from collections.abc import Callable, Iterable
from pathlib import Path

import numpy as np
import pandas as pd

from assistant.report import save_grouped
from assistant.retrieval import METHODS
from assistant.service import Assistant

REFUSAL = re.compile(
    r"nie znalaz|nie mam (informacji|danych|wiedzy)|nie posiadam|nie wiem|brak (informacji|danych)|"
    r"nie jestem w stanie|nie mogę (podać|odpowiedzieć)|nie zawiera|"
    r"cannot|don't know|do not have|not (currently )?possible",
    re.I,
)


def normalise(text: str) -> str:
    text = text.lower().replace("\xa0", " ")
    text = re.sub(r"(\d),(\d)", r"\1.\2", text)
    text = re.sub(r"(\d) (\d{3})\b", r"\1\2", text)
    text = re.sub(r"\b(\d{1,2})\.(00|15|30|45)\b", r"\1:\2", text)
    return text.replace("złotych", "zł").replace("zl ", "zł ")


def has_facts(answer: str, facts: str) -> bool:
    if not isinstance(facts, str) or not facts.strip():
        return True
    text = normalise(answer)
    return all(any(normalise(option) in text for option in fact.split("/")) for fact in facts.split("|"))


def declines(answer: str) -> bool:
    return bool(REFUSAL.search(answer))


def evaluate_retrieval(assistant: Assistant, data: pd.DataFrame) -> pd.DataFrame:
    rows = []
    scope = data[data["in_scope"] == 1]
    ids = [paragraph.id for paragraph in assistant.retriever.paragraphs]
    for method in METHODS:
        ranks = np.array(
            [
                ids_rank(assistant, ids, q, gold, method)
                for q, gold in zip(scope["question"], scope["gold"], strict=True)
            ]
        )
        rows.append(
            {
                "retriever": method,
                "recall@1": float((ranks <= 1).mean()),
                "recall@3": float((ranks <= 3).mean()),
                "mrr": float((1 / ranks).mean()),
            }
        )
    return pd.DataFrame(rows)


def ids_rank(assistant: Assistant, ids: list[str], question: str, gold: str, method: str) -> int:
    order = [ids[index] for index in assistant.retriever.ranking(question, method)]
    return order.index(gold) + 1


def run_answers(
    assistant: Assistant, data: pd.DataFrame, mode: str, progress: Callable[[Iterable], Iterable] = iter
) -> pd.DataFrame:
    rows = []
    for record in progress(list(data.itertuples())):
        answer = assistant.ask(record.question, mode)
        rows.append(
            {
                "id": record.id,
                "question": record.question,
                "in_scope": record.in_scope,
                "gold": record.gold if isinstance(record.gold, str) else "",
                "facts": record.facts if isinstance(record.facts, str) else "",
                "answer": answer.text,
                "sources": ";".join(answer.sources),
                "supported": answer.supported,
                "latency_s": round(answer.latency_s, 2),
            }
        )
    return pd.DataFrame(rows)


def score(table: pd.DataFrame, mode: str) -> dict:
    scope = table[table["in_scope"] == 1]
    outside = table[table["in_scope"] == 0]
    correct = [has_facts(a, f) for a, f in zip(scope["answer"], scope["facts"], strict=True)]
    if mode == "rag":
        cited = [g in str(s).split(";") for g, s in zip(scope["gold"], scope["sources"], strict=True)]
        declined_out = (~outside["supported"].astype(bool)).tolist()
        declined_in = (~scope["supported"].astype(bool)).tolist()
    else:
        cited = [False] * len(scope)
        declined_out = [declines(a) for a in outside["answer"]]
        declined_in = [declines(a) for a in scope["answer"]]
    return {
        "variant": f"Bielik {'+ RAG' if mode == 'rag' else 'without RAG'}",
        "fact_accuracy": float(np.mean(correct)),
        "correct_citation": float(np.mean(cited)) if mode == "rag" else float("nan"),
        "declined_out_of_scope": float(np.mean(declined_out)),
        "declined_in_scope": float(np.mean(declined_in)),
        "latency_s": float(table["latency_s"].mean()),
    }


def markdown_table(frame: pd.DataFrame) -> str:
    lines = ["| " + " | ".join(frame.columns) + " |", "| " + " | ".join("---" for _ in frame.columns) + " |"]
    for row in frame.itertuples(index=False):
        cells = [
            f"{value:.3f}"
            if isinstance(value, float) and not np.isnan(value)
            else ("–" if isinstance(value, float) else str(value))
            for value in row
        ]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def report(
    assistant: Assistant, data: pd.DataFrame, retrieval: pd.DataFrame, tables: dict[str, pd.DataFrame], output: Path
) -> str:
    parts = [
        f"# Evaluation\n\n{len(data)} labelled questions ({int(data['in_scope'].sum())} about the documents, "
        f"{int((data['in_scope'] == 0).sum())} outside them), chat model `{assistant.settings.chat_model}`, "
        f"embeddings `{assistant.settings.embed_model}`.",
    ]
    if tables:
        scores = [score(table, mode) for mode, table in tables.items()]
        summary = pd.DataFrame(scores)
        summary.to_csv(output / "answers.csv", index=False)
        chart = {row["variant"]: {k: row[k] for k in ("fact_accuracy", "declined_out_of_scope")} for row in scores}
        save_grouped(chart, output / "answers.svg", "Bielik 11B with and without RAG")
        parts.append("## Answers\n\n" + markdown_table(summary))
    parts.append("## Finding the right paragraph\n\n" + markdown_table(retrieval))
    text = "\n\n".join(parts) + "\n"
    (output / "evaluation.md").write_text(text, encoding="utf-8")
    return text


def run(
    assistant: Assistant,
    output: Path,
    progress: Callable[[Iterable], Iterable] = iter,
    skip_llm: bool = False,
    rescore: bool = False,
) -> str:
    data = pd.read_csv(assistant.settings.path("questions"))
    output.mkdir(parents=True, exist_ok=True)
    retrieval = evaluate_retrieval(assistant, data)
    retrieval.to_csv(output / "retrieval.csv", index=False)
    tables: dict[str, pd.DataFrame] = {}
    for mode in ("plain", "rag"):
        file = output / f"answers_{mode}.csv"
        if rescore and file.exists():
            tables[mode] = pd.read_csv(file, keep_default_na=False)
        elif not skip_llm:
            tables[mode] = run_answers(assistant, data, mode, progress)
            tables[mode].to_csv(file, index=False)
    return report(assistant, data, retrieval, tables, output)
