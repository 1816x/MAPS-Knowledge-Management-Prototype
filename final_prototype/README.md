# Aster Knowledge Hub

Browser-only integrated prototype for the MAPS final challenge. It loads the synthetic Aster Systems corpus and provides five connected functions:

1. **Automated classification** — Multinomial Naive Bayes built from the labeled corpus.
2. **Semantic-style retrieval** — TF-IDF with cosine similarity.
3. **Related-document recommendations** — Results from the same similarity context.
4. **Grounded chatbot** — Retrieves evidence, summarizes the strongest result, and shows sources.
5. **Knowledge graph** — Displays relationships among document nodes, categories, and concepts.

## Run locally

```bash
python -m http.server 8000 -d final_prototype
```

Open `http://localhost:8000`. No API key, back end, or installation is required.

## Scope and limits

This prototype is fully interactive but uses a small synthetic corpus. Retrieval is lexical TF-IDF rather than an embedding model. The chat answer is grounded in retrieved records and should not be treated as an authoritative operational instruction. A production system would use a secured API, document-version governance, vector index, access controls, logs, evaluation sets, and feedback.
