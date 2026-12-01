# MAPS · Aster Knowledge Hub
Hugo de la O and Santiago Rivera · Tecmilenio · Professor Alfredo Paul Aguirre Torres

**[Open the live prototype](https://aster-knowledge-hub.vercel.app/)** · [Executive presentation with speaker notes](deliverables/Final_Project.pptx) · [Technical explanation](deliverables/Aster_Knowledge_Hub_Technical_Explanation.docx)

| Submission | Contents |
|---|---|
| [Project progress](MAPS-Knowledge-Management-Prototype/) | Original Python classification and retrieval prototype, ontology, knowledge maps and evidence |
| [Activity 3](Activity3/) | Top-5 recommender, corpus, tests, [report](Activity3/Activity3_Report.pdf) and reflection video |
| [Activity 4](Activity4/) | Evaluation code, [report](Activity4/Informe_Actividad_4.pdf) and [evidence](Activity4/evidencias/) |
| [Activity 5](Activity5/) | Streamlit chatbot, [report](Activity5/Informe_Actividad_5.pdf) and [evidence](Activity5/evidencias/) |
| [Topic 10](Tema10/Tema_10_Evaluacion_Sistemas_Inteligentes_Santiago_Rivera.docx) | Individual evaluation case study |
| [Architecture audit](Arquitectura_Inteligente/Auditoria_y_Rediseno_Arquitectura_Inteligente.pdf) | University case, modular redesign and architecture diagram |
| [Final prototype](final_prototype/) | Interactive search, recommendations, classification, evidence-based chat and graph |
| [Final deliverables](deliverables/) | Slide deck, technical explanation and architecture diagram |

## Run the final prototype
From the repository root, run `python -m http.server 8000 -d final_prototype` and open http://localhost:8000. Choose **Classify → Operator ticket → Classify document**, then repeat with **Version update** to see the prediction change. Search and Chatbot accept your own text as well.

The final app uses 32 synthetic documents. The Activity 4 metrics describe one separately evaluated Activity 3 recommendation scenario using 38 documents.
