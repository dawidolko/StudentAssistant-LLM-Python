# Evaluation

32 labelled questions (28 about the documents, 4 outside them), chat model `hf.co/speakleash/Bielik-11B-v3.0-Instruct-GGUF:Q4_K_M`, embeddings `bge-m3`.

## Answers

| variant | fact_accuracy | correct_citation | declined_out_of_scope | declined_in_scope | latency_s |
| --- | --- | --- | --- | --- | --- |
| Bielik without RAG | 0.393 | – | 0.250 | 0.000 | 18.409 |
| Bielik + RAG | 1.000 | 1.000 | 1.000 | 0.000 | 19.229 |

## Finding the right paragraph

| retriever | recall@1 | recall@3 | mrr |
| --- | --- | --- | --- |
| bm25 | 0.893 | 0.964 | 0.927 |
| dense | 0.964 | 0.964 | 0.971 |
| hybrid | 0.893 | 1.000 | 0.946 |
