"""Build the Word summary from the fixed evaluation outputs."""
from pathlib import Path
import csv, json
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

HERE = Path(__file__).resolve().parent
E = HERE / 'evidencias'
result = json.loads((E/'metrics.json').read_text())
rows = list(csv.DictReader((E/'validation.csv').open(encoding='utf-8', newline='')))
lookup = {r['id']:r for r in rows}
INK = RGBColor(31,45,49)
MUTED = RGBColor(82,101,105)
TEAL = RGBColor(20,124,123)
ORANGE = RGBColor(183,106,67)


def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd'); shd.set(qn('w:fill'), fill); tcPr.append(shd)

def borders(cell):
    tcPr = cell._tc.get_or_add_tcPr()
    b = OxmlElement('w:tcBorders')
    for edge in ('top','left','bottom','right'):
        el = OxmlElement('w:'+edge); el.set(qn('w:val'),'single'); el.set(qn('w:sz'),'4'); el.set(qn('w:color'),'D9D9D9'); b.append(el)
    tcPr.append(b)

def cell_text(cell, text, bold=False, color=INK, size=8.7):
    cell.text = ''
    p = cell.paragraphs[0]; p.paragraph_format.space_after = Pt(0)
    run = p.add_run(str(text)); run.bold = bold; run.font.name='Outfit'; run.font.size=Pt(size); run.font.color.rgb=color
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    borders(cell)

def add_table(headers, data, widths):
    t = doc.add_table(rows=1, cols=len(headers)); t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit=False
    for i,h in enumerate(headers):
        t.columns[i].width = Inches(widths[i]); cell_text(t.rows[0].cells[i],h,True,INK,8.3); shade(t.rows[0].cells[i],'E8EEEC')
    for ri,row in enumerate(data):
        cells=t.add_row().cells
        for i,val in enumerate(row):
            cell_text(cells[i],val,False,INK,8.3)
            if ri%2: shade(cells[i],'F8F8F5')
    doc.add_paragraph().paragraph_format.space_after=Pt(0)
    return t

def para(text='', style=None):
    p=doc.add_paragraph(style=style); p.add_run(text); return p

def fig(path, width, caption):
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(path),width=Inches(width))
    c=doc.add_paragraph(caption,style='Caption'); c.alignment=WD_ALIGN_PARAGRAPH.CENTER


doc=Document(); sec=doc.sections[0]
sec.top_margin=Inches(.67); sec.bottom_margin=Inches(.64); sec.left_margin=Inches(.83); sec.right_margin=Inches(.83)
sec.header_distance=Inches(.32); sec.footer_distance=Inches(.35)
styles=doc.styles
styles['Normal'].font.name='Outfit'; styles['Normal'].font.size=Pt(10.2); styles['Normal'].font.color.rgb=INK
styles['Normal'].paragraph_format.space_after=Pt(6)
for n,size,before,after in [('Title',19,0,8),('Heading 1',12.5,14,5),('Heading 2',10.5,9,3)]:
    s=styles[n]; s.font.name='Outfit'; s.font.size=Pt(size); s.font.bold=True; s.font.color.rgb=RGBColor(0,0,0)
    s.paragraph_format.space_before=Pt(before); s.paragraph_format.space_after=Pt(after)
title_ppr = styles['Title']._element.get_or_add_pPr()
for border in title_ppr.findall(qn('w:pBdr')):
    title_ppr.remove(border)
styles['Caption'].font.name='Outfit'; styles['Caption'].font.size=Pt(8.2); styles['Caption'].font.color.rgb=MUTED
styles['Caption'].paragraph_format.space_after=Pt(8)
meta=styles.add_style('Meta',WD_STYLE_TYPE.PARAGRAPH); meta.font.name='Outfit'; meta.font.size=Pt(9); meta.font.color.rgb=MUTED; meta.paragraph_format.space_after=Pt(3)
footer=sec.footer.paragraphs[0]; footer.alignment=WD_ALIGN_PARAGRAPH.RIGHT
r=footer.add_run('MAPS  ·  Activity 4  ·  Santiago Rivera'); r.font.name='Outfit'; r.font.size=Pt(8); r.font.color.rgb=MUTED

p=doc.add_paragraph(style='Title'); p.add_run('Evaluation of the document recommender')
para('MAPS  ·  Activity 4  ·  Santiago Rivera  ·  Professor Alfredo Paul Aguirre Torres', 'Meta')
para('Aster Systems  |  Simulated enterprise knowledge base  |  13 November 2026', 'Meta')
para('This report evaluates the unchanged Activity 3 recommender on one support incident. For seed IR-01, three of its five suggestions are relevant; one relevant recovery guide is missed. The test shows useful coverage with avoidable noise, not a general accuracy claim.')

doc.add_heading('System and test',1)
para('The prototype loads the same 38 fictional documents, cleans each document’s text field, vectorizes it with TF-IDF (unigrams and bigrams), and ranks by cosine similarity. The text field includes a heading in this corpus. It returns the five closest documents to seed IR-01 and excludes the seed itself. Activity 4 adds an evaluation script and a manually reviewed relevance file; it does not alter the recommender or corpus.')
para('Information need: investigate and remedy the command display freeze after network reconnect. A document is relevant when it directly supports triage, reproduction, recovery, or correction of that failure. Four of the 37 eligible documents satisfy this rule: PP-01, TP-01, TG-01 and RN-01.')

doc.add_heading('Ground truth against Top 5',1)
para('A “retrieved” label means that the document appears in the five returned results. The table shows all five results, the missed relevant guide, and a negative control. The complete 37-document judgment table is in evidencias/validation.csv.')
ids=['PP-01','IR-04','TP-01','RN-01','IR-06','TG-01','IR-02']
ranks={v['id']:i+1 for i,v in enumerate(result['retrieved'])}
data=[]
for id_ in ids:
    x=lookup[id_]
    data.append([id_,x['title'], 'Yes' if x['ground_truth_relevant']=='1' else 'No',
                 f"Yes · #{ranks[id_]}" if id_ in ranks else 'No', x['cosine_score'] or '—'])
add_table(['ID','Document','Relevant','Retrieved','Cosine'],data,[.69,3.06,.84,1.01,.75])

doc.add_heading('Metrics',1)
add_table(['Metric','Result','Meaning in this test'],[
 ('Precision','3/5 = 0.600','Three of five returned documents are useful; two are false positives.'),
 ('Recall','3/4 = 0.750','Three of four useful candidates appear in Top 5; one is missed.'),
 ('F1-score','6/9 = 0.667','Harmonic balance of precision and recall for this case.'),
],[1.12,1.24,4.03])

# Page 2

doc.add_page_break()
doc.add_heading('Confusion matrix and performance',1)
para('Rows represent the manual relevance label; columns represent Top-5 membership. Thus TN=31, FP=2, FN=1, TP=3. The seed is outside this 37-document evaluation universe.')
fig(E/'confusion_matrix.png',3.45,'Figure 1. Confusion matrix from scikit-learn, label order No / Yes.')
fig(E/'metrics.png',4.05,'Figure 2. Precision, recall and F1-score for the fixed seed.')

doc.add_heading('What the result means',1)
para('Recall (0.75) is higher than precision (0.60). The system retrieves an adequate three of four documents judged useful for this narrow incident, but IR-04 and IR-06 concern different failures and consume two result slots. It misses TG-01, the recovery guide. In a support team, those distractions can delay diagnosis, while the omission can lead to repeated troubleshooting or an improvised recovery step.')
para('The next iteration should separate shared incident wording from fault-specific terms, add incident and product metadata, and test reranking that prioritizes current runbooks when the need is recovery. An expert-labeled set of varied queries should be evaluated at a fixed K before and after changes; monitor false positives and omissions by category. These are proposed changes, not results of this test.')
para('Limit: the corpus is simulated, the labels were assigned for one need, and one Top-5 case cannot estimate average enterprise performance. Scores measure set membership rather than rank quality. The full log and row-level labels allow this case to be reproduced.', 'Normal')

# Page 3

doc.add_page_break()
doc.add_heading('Organizational value of evaluation',1)
para('The infographic connects measured errors to concrete support, operations, and knowledge management decisions. It can also be submitted separately as PNG.')
fig(E/'infografia_valor_organizacional.png',6.72,'Figure 3. Evaluation turns relevance judgments into an improvement loop.')
para('Method and source: scikit-learn metrics and confusion_matrix, https://scikit-learn.org/stable/modules/model_evaluation.html. Reproducibility: run Activity4/evaluate.py with the included Activity3 files; inspect evidencias/run.log, validation.csv, metrics.json, and the two plots.', 'Meta')

out=HERE/'Informe_Actividad_4.docx'; doc.save(out); print(out)
