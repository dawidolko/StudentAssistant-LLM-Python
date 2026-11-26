# Ollama parameters

Every call to Ollama takes an `options` object. The values used by the app are in `config.yaml`, in three groups:
`generation` for answers (short and repeatable), `chat` for conversations (a little more varied, a longer context)
and `batch` for summaries and translations (long outputs).

| Parameter | App value | What it does | When to change it |
|---|---|---|---|
| `temperature` | 0.2 (chat 0.4) | Divides the logits before sampling. Low values make the most likely token win almost every time, high values flatten the distribution and the text varies more. | Low for facts and answers that cite documents; higher for creative text. |
| `top_p` | 0.9 | Nucleus sampling: samples only from the smallest set of tokens whose probabilities add up to `top_p`. | Lower it to cut off unlikely words. |
| `top_k` | 40 | Samples only from the `top_k` most likely tokens; `top_k = 1` is greedy decoding. | Lower for stable output, higher for variety. |
| `seed` | 42 | Fixes the random generator, so the same prompt and options give the same answer. | Remove it to see the natural variation of the model. |
| `num_ctx` | 4096 (chat 8192) | Context window in tokens: the prompt, the documents, the history and the answer must fit in it. Text beyond it is cut off and the model never sees it. | Raise it for long files and long conversations; it costs memory. |
| `num_predict` | 400 (chat 700, batch 900) | Maximum number of generated tokens; too low cuts the answer in the middle. | Higher for translations, lower for short answers. |
| `repeat_penalty` | 1.1 | Lowers the probability of tokens that already appeared, against loops and repeated words. | Raise it if the model repeats itself. |
| `stop` | none | Generation stops when one of these strings appears. | Cut the answer at a marker, e.g. the first full stop. |
| `format` | JSON schema (RAG) | Constrains generation to valid JSON that matches the schema; in RAG the list of sources may contain only the ids of the retrieved paragraphs. | Always for answers that code parses. |
| `keep_alive` | 30m | How long the model stays loaded after the last call (a request parameter, not an option). | Shorter on a machine with little memory. |

## Experiment

`python scripts/parameter_experiment.py` sends the same requests with different options to Bielik and writes
[examples/parameters/parameters.json](../examples/parameters/parameters.json). The results of the run used in the
report are summarised in [examples/parameters/README.md](../examples/parameters/README.md).
