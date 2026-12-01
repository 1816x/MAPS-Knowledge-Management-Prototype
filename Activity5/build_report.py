"""Build the Activity 5 report from the runnable local chatbot artifacts."""
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

HERE=Path(__file__).resolve().parent; E=HERE/'evidencias'
INK=RGBColor(31,45,49); MUTED=RGBColor(82,101,105); TEAL=RGBColor(20,124,123)

def shade(c,fill):
    p=c._tc.get_or_add_tcPr(); x=OxmlElement('w:shd'); x.set(qn('w:fill'),fill); p.append(x)
def border(c):
    p=c._tc.get_or_add_tcPr(); b=OxmlElement('w:tcBorders')
    for n in ('top','left','bottom','right'):
        x=OxmlElement('w:'+n);x.set(qn('w:val'),'single');x.set(qn('w:sz'),'4');x.set(qn('w:color'),'D9D9D9');b.append(x)
    p.append(b)
def ct(c,text,bold=False,size=8.6,color=INK):
    c.text=''; p=c.paragraphs[0];p.paragraph_format.space_after=Pt(0)
    r=p.add_run(str(text));r.bold=bold;r.font.name='Outfit';r.font.size=Pt(size);r.font.color.rgb=color
    c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER;border(c)
def table(headers,rows,widths):
    t=doc.add_table(rows=1,cols=len(headers));t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
    for i,x in enumerate(headers): t.columns[i].width=Inches(widths[i]);ct(t.rows[0].cells[i],x,True,8.5);shade(t.rows[0].cells[i],'E8EEEC')
    for ri,row in enumerate(rows):
        cells=t.add_row().cells
        for i,x in enumerate(row):
            ct(cells[i],x)
            if ri%2: shade(cells[i],'F8F8F5')
    doc.add_paragraph().paragraph_format.space_after=Pt(0);return t
def p(text='',style=None): return doc.add_paragraph(text,style=style)
def fig(path,w,caption):
    x=doc.add_paragraph();x.alignment=WD_ALIGN_PARAGRAPH.CENTER;x.add_run().add_picture(str(path),width=Inches(w))
    c=doc.add_paragraph(caption,style='Caption');c.alignment=WD_ALIGN_PARAGRAPH.CENTER

doc=Document();s=doc.sections[0];s.top_margin=Inches(.66);s.bottom_margin=Inches(.62);s.left_margin=Inches(.83);s.right_margin=Inches(.83);s.header_distance=Inches(.3);s.footer_distance=Inches(.35)
styles=doc.styles;styles['Normal'].font.name='Outfit';styles['Normal'].font.size=Pt(10.15);styles['Normal'].font.color.rgb=INK;styles['Normal'].paragraph_format.space_after=Pt(6)
for n,size,before,after in [('Title',19,0,8),('Heading 1',12.5,13,5),('Heading 2',10.6,9,3)]:
    st=styles[n];st.font.name='Outfit';st.font.size=Pt(size);st.font.bold=True;st.font.color.rgb=RGBColor(0,0,0);st.paragraph_format.space_before=Pt(before);st.paragraph_format.space_after=Pt(after)
ppr=styles['Title']._element.get_or_add_pPr()
for x in ppr.findall(qn('w:pBdr')):ppr.remove(x)
styles['Caption'].font.name='Outfit';styles['Caption'].font.size=Pt(8.1);styles['Caption'].font.color.rgb=MUTED
styles['Caption'].paragraph_format.space_after=Pt(7)
meta=styles.add_style('Meta',WD_STYLE_TYPE.PARAGRAPH);meta.font.name='Outfit';meta.font.size=Pt(9);meta.font.color.rgb=MUTED;meta.paragraph_format.space_after=Pt(3)
f=s.footer.paragraphs[0];f.alignment=WD_ALIGN_PARAGRAPH.RIGHT;r=f.add_run('MAPS  ·  Activity 5  ·  Santiago Rivera');r.font.name='Outfit';r.font.size=Pt(8);r.font.color.rgb=MUTED

t=doc.add_paragraph(style='Title');t.add_run('Natural language chatbot with RAG')
p('MAPS  ·  Activity 5  ·  Santiago Rivera  ·  Professor Alfredo Paul Aguirre Torres','Meta')
p('Aster Systems  |  38-document simulated support knowledge base  |  13 November 2026','Meta')
p('This prototype turns the Activity 3 corpus into a local natural-language assistant. It retrieves evidence before responding, displays the source documents and similarity scores, and declines questions with insufficient evidence. The three required tests ran successfully.')

doc.add_heading('1 Context and problem',1)
table(['Element','Definition'],[
('Organization','Aster Systems, a simulated technology company that manages incidents, technical guides, test procedures, release notes, policies and knowledge records.'),
('Information','The same 38-document CSV corpus developed in Activity 3.'),
('Problem','Support and operations teams can lose time locating the correct recovery procedure after an incident such as a command-display freeze.'),
('Chatbot goal','Accept a natural-language question, retrieve relevant internal knowledge and show a traceable answer with source IDs.'),
],[1.38,5.0])

doc.add_heading('2 Chosen approach',1)
p('The project uses a local RAG architecture. The retrieval stage indexes the corpus with TF-IDF unigrams and bigrams, then ranks candidates with cosine similarity. The augmentation stage passes the retrieved passages to a small answer composer. The response is extractive and grounded: it condenses the retrieved text, names the documents used, and does not call an external model or API. This makes the prototype reproducible and prevents unsupported answers.')

doc.add_heading('3 Operational workflow',1)
table(['Stage','Input','Process','Output'],[
('Query','User question','Normalize text and create a TF-IDF query vector.','Interpreted query vector.'),
('Processing','Query vector + corpus','Cosine similarity ranks relevant documents; the system keeps four evidence passages.','Ranked sources with IDs and scores.'),
('Response','Retrieved text','Compose a short grounded response; refuse if best score is under 0.045.','Answer plus visible evidence.'),
],[.83,1.38,2.66,1.51])
fig(E/'flujo_rag.png',5.0,'Figure 1. Query to grounded response workflow.')

# page 2

doc.add_page_break();doc.add_heading('4 Implemented interface and knowledge base',1)
p('The runnable interface is `app.py` and is started with `streamlit run Activity5/app.py`. The knowledge base is `Activity3/corpus.csv`, which remains unchanged. The page presents an input field, a response panel, and expandable evidence cards. The response below is generated from the successful T3 execution in `evidencias/test_log.txt`; source order and scores are visible to the user.')
fig(E/'interfaz_consulta.png',6.72,'Figure 2. Chatbot interface state using the T3 free-form query and real retrieval output.')

doc.add_page_break()
doc.add_heading('5 Required chatbot tests',1)
table(['Test','Question type','Question','Result obtained'],[
('T1','General information','What is the Display recovery runbook document about?','Retrieved TG-01 first (0.4652). It explains service-health checks, reconnect queue, timeout logs, restart, rollback and escalation.'),
('T2','Recommendation','What related documents exist for the command display reconnect freeze?','Returned TP-01, IR-01, RN-01 and TG-01. This connects reproduction, incident, release correction and recovery knowledge.'),
('T3','Free-form interpretation','After a network reconnect, the command display froze. What does the Display recovery runbook say I should review?','Grounded answer selected TG-01 and listed review actions. IR-01, PP-01 and TP-01 were presented as related evidence.'),
],[.54,1.12,2.29,2.43])
p('Execution evidence: `run_tests.py` generated the three test cases and saved their complete questions, responses, document IDs and scores in `evidencias/test_log.txt`. A Streamlit AppTest also confirmed that the input, button action, answer and evidence components render without application exceptions.',style='Normal')

doc.add_heading('6 Analysis and reflection',1)
doc.add_heading('Clarity and consistency',2)
p('Each response exposes the supporting document ID, title and similarity score. The output is concise because it uses the highest-ranking evidence as the main answer and lists related documents afterward. The same retrieval and answer sequence is used for all three question types, so the interaction remains consistent.')
doc.add_heading('Limitations',2)
p('TF-IDF relies on shared terms. It may under-rank a useful document when a user uses a synonym that does not appear in the corpus. The corpus is small and simulated, so the relevance pattern is not representative of all organizational questions. The answer composer is intentionally extractive; it cannot reason beyond the documents or synthesize a complex multi-step recommendation. Similarity is not a guarantee that a source is current or authorized for the user.')
doc.add_heading('Improvements for a real environment',2)
table(['Improvement','Why it matters'],[
('Embeddings and reranking','Better semantic matching for synonyms and paraphrases; retain lexical search as a transparent baseline.'),
('Metadata filters','Limit results by system, version, owner, approval date, security level or user role.'),
('Document governance','Index approved current documents, track revisions, and expire obsolete manuals.'),
('Evaluation loop','Collect click and feedback signals; test precision, recall and task completion across labeled query sets.'),
],[2.0,4.38])
doc.add_heading('Performance reflection',1)
p('The prototype is useful for a first knowledge-management interaction because it turns a vague operational question into visible evidence rather than an opaque answer. Its value depends on maintaining the corpus and testing relevance over many questions. The most important next step is an expert-labeled evaluation set that measures whether the retrieved documents truly reduce resolution time for support and operations staff.')

out=HERE/'Informe_Actividad_5.docx';doc.save(out);print(out)
