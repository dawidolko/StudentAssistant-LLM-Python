# Parameter experiment

Output of `python scripts/parameter_experiment.py` with Bielik 11B v3.0; the raw answers are in
[parameters.json](parameters.json). The seed is left out unless a test sets it, so the natural variation of the
model is visible. What each parameter means is in [docs/parameters.md](../../docs/parameters.md).

| Test | Result |
| --- | --- |
| `temperature` 0 / 0.7 / 1.3, "describe a dean's leave in one sentence", three answers each | 1 / 3 / 3 distinct answers |
| `seed` at temperature 0.9, three answers | seed 42: 1 distinct answer of 3; no seed: 3 of 3 |
| `top_p` 0.1 / 1.0 at temperature 1.0, three answers | 1 / 3 distinct answers |
| `top_k` 1 / 100 at temperature 1.0, three answers | 1 / 3 distinct answers |
| `num_predict` 12 | the answer stops mid-word: "Urlop dziekański to przerwa od stud" |
| `num_ctx` 1024 / 8192, the whole study rules in the prompt and a question about §1.3 near their beginning | 1024: the start of the prompt was dropped and the model invented "a year after the thesis"; 8192: the right answer, "3 months after graduation" (18.4 s / 32.2 s) |
| `repeat_penalty` 1.0 / 1.5, a list of twelve things to take to an exam | share of distinct words 0.745 / 0.848, but at 1.5 the Polish breaks down ("egazminach", "koncentracjii", "pozytyne") |
| `stop` `["."]` | the answer ends at its first full stop |

Low temperature, a small `top_p` or `top_k = 1`, or a fixed seed make the answer repeatable, which is why answers
from the documents use temperature 0.2 and seed 42. `num_ctx` must be large enough for everything the model needs to
read: Ollama silently drops the beginning of a prompt that does not fit. A high `repeat_penalty` reduces repetition
but pushes the model away from correct word forms, so the app keeps it at 1.1.
