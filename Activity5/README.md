# MAPS Activity 5 — Aster Knowledge Assistant

## Approach
This project implements a small, local RAG architecture for the simulated Aster Systems support organization. The retriever uses TF-IDF plus cosine similarity on the unchanged Activity 3 corpus. The response composer summarizes only the retrieved corpus text and displays source IDs and scores. It does **not** use an external model or API.

## Context
Aster Systems handles support incidents, runbooks, technical procedures, release notes and knowledge-management records. Engineers can lose time locating the right recovery document after an operational incident. The chatbot accepts natural-language questions, retrieves evidence, and presents a traceable response.

## Run
From the delivery archive root:

```bash
python -m pip install -r Activity5/requirements.txt
streamlit run Activity5/app.py
```

Open the local URL shown by Streamlit. For the reproducible evidence tests:

```bash
python Activity5/run_tests.py | tee Activity5/evidencias/test_log.txt
```

## Files
- `app.py` — commented Streamlit interface.
- `rag_chatbot.py` — retrieval and grounded response pipeline.
- `run_tests.py` — required three test cases.
- `evidencias/` — test log and interface screenshots.
- `Informe_Actividad_5.docx` — context, workflow, tests, evidence and reflection.

The archive includes `Activity3/corpus.csv`, which is the 38-document knowledge base used by the chatbot.
