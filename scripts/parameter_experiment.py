"""
Sends the same requests with different Ollama options to Bielik and writes what changed to
examples/parameters/parameters.json: temperature, seed, top_p, top_k, num_predict, num_ctx (the whole rules in the
prompt and a fact from their beginning, which Ollama drops first when the window is too small), repeat_penalty and
stop. The seed is left out unless a test sets it, so the natural variation of the model is visible. --num-ctx reruns
only the context test.
"""

import json
import re
import time

from assistant.config import ROOT
from assistant.service import Assistant

OUTPUT = ROOT / "examples" / "parameters"
DESCRIBE = [{"role": "user", "content": "Opisz w jednym zdaniu, czym jest urlop dziekański."}]
LIST = [{"role": "user", "content": "Wymień 12 rzeczy, które student zabiera na egzamin, po przecinku."}]
RUNS = 3


def texts(assistant: Assistant, messages: list[dict], options: dict, runs: int = RUNS) -> list[str]:
    return [assistant.llm.chat(messages, options=options).strip() for _ in range(runs)]


def distinct_words(text: str) -> float:
    words = re.findall(r"\w+", text.lower())
    return round(len(set(words)) / max(len(words), 1), 3)


def num_ctx(assistant: Assistant, base: dict) -> dict:
    rules = (ROOT / "data" / "knowledge" / "regulamin_studiow.md").read_text(encoding="utf-8")
    long = [
        {
            "role": "user",
            "content": f"{rules}\n\nNa podstawie powyższego regulaminu: po jakim czasie od ukończenia "
            "studiów wygasa konto w USOS-P? Odpowiedz jednym zdaniem.",
        }
    ]
    out = {}
    for size in (1024, 8192):
        options = {**base, "num_ctx": size, "seed": 42}
        started = time.perf_counter()
        answer = assistant.llm.chat(long, options=options).strip()
        out[str(size)] = {
            "answer": answer,
            "has_fact": "3 miesi" in answer or "trzy miesi" in answer or "trzech miesi" in answer,
            "seconds": round(time.perf_counter() - started, 1),
        }

    return out


def main() -> None:
    assistant = Assistant()
    base = {key: value for key, value in assistant.settings.generation.items() if key != "seed"}
    results: dict = {"model": assistant.settings.chat_model, "runs": RUNS}

    results["temperature"] = {}
    for temperature in (0.0, 0.7, 1.3):
        answers = texts(assistant, DESCRIBE, {**base, "temperature": temperature})
        results["temperature"][str(temperature)] = {"distinct": len(set(answers)), "first": answers[0]}

    seeded = texts(assistant, DESCRIBE, {**base, "temperature": 0.9, "seed": 42})
    unseeded = texts(assistant, DESCRIBE, {**base, "temperature": 0.9})
    results["seed"] = {"with seed 42": len(set(seeded)), "without seed": len(set(unseeded))}

    results["top_p"] = {}
    for top_p in (0.1, 1.0):
        answers = texts(assistant, DESCRIBE, {**base, "temperature": 1.0, "top_p": top_p, "top_k": 100})
        results["top_p"][str(top_p)] = {"distinct": len(set(answers))}

    results["top_k"] = {}
    for top_k in (1, 100):
        answers = texts(assistant, DESCRIBE, {**base, "temperature": 1.0, "top_p": 1.0, "top_k": top_k})
        results["top_k"][str(top_k)] = {"distinct": len(set(answers))}

    results["num_predict"] = {"12 tokens": assistant.llm.chat(DESCRIBE, options={**base, "num_predict": 12})}

    results["num_ctx"] = num_ctx(assistant, base)

    results["repeat_penalty"] = {}
    for penalty in (1.0, 1.5):
        answer = assistant.llm.chat(LIST, options={**base, "repeat_penalty": penalty, "seed": 42}).strip()
        results["repeat_penalty"][str(penalty)] = {"distinct_word_ratio": distinct_words(answer), "answer": answer}

    results["stop"] = {"stop at '.'": assistant.llm.chat(DESCRIBE, options={**base, "stop": ["."]}).strip()}

    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT / "parameters.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    import sys

    if sys.argv[1:] == ["--num-ctx"]:
        assistant = Assistant()
        base = {key: value for key, value in assistant.settings.generation.items() if key != "seed"}
        file = OUTPUT / "parameters.json"
        results = json.loads(file.read_text(encoding="utf-8"))
        results["num_ctx"] = num_ctx(assistant, base)
        file.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(results["num_ctx"], ensure_ascii=False, indent=2))
    else:
        main()
