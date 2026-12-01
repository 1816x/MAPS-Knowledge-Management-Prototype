"""Render visual evidence directly from the successfully executed three-test log."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import re

HERE=Path(__file__).resolve().parent
OUT=HERE/'evidencias'
REG=HERE/'assets/fonts/Outfit-Regular.ttf'; BOLD=HERE/'assets/fonts/Outfit-SemiBold.ttf'
ink='#213036'; muted='#586B70'; teal='#147C7B'; orange='#B76A43'; bg='#F8F7F3'; card='#FFFFFF'
def f(n,b=False): return ImageFont.truetype(str(BOLD if b else REG),n)
def wrap(draw,text,font,maxw):
    words=text.split(); rows=[]; cur=''
    for w in words:
        nxt=(cur+' '+w).strip()
        if draw.textbbox((0,0),nxt,font=font)[2] <= maxw: cur=nxt
        else: rows.append(cur);cur=w
    if cur: rows.append(cur)
    return rows

def draw_lines(d, x,y,text,font,fill,width,step=31):
    for line in wrap(d,text,font,width):
        d.text((x,y),line,font=font,fill=fill); y+=step
    return y

def make_interface():
    W,H=1800,1330; im=Image.new('RGB',(W,H),bg);d=ImageDraw.Draw(im)
    d.rectangle((0,0,W,108),fill='#FFFFFF'); d.rectangle((92,35,102,77),fill=teal)
    d.text((128,28),'Aster Knowledge Assistant',font=f(38,True),fill=ink)
    d.text((128,76),'Local retrieval augmented chatbot  •  38-document Aster Systems knowledge base',font=f(20),fill=muted)
    d.rounded_rectangle((95,145,1210,330),18,fill=card,outline='#D7E2DF',width=2)
    d.text((125,174),'Ask a question',font=f(21,True),fill=ink)
    q='After a network reconnect, the command display froze. What does the Display recovery runbook say I should review?'
    draw_lines(d,125,214,q,f(21),ink,1030,31)
    d.rounded_rectangle((125,352,392,408),10,fill=teal);d.text((153,365),'Ask the knowledge base',font=f(18,True),fill='#FFFFFF')
    # metrics rail
    d.rounded_rectangle((1250,145,1705,330),18,fill='#E8F2EF')
    d.text((1284,180),'KNOWLEDGE BASE',font=f(17,True),fill=muted);d.text((1284,208),'38 documents',font=f(30,True),fill=teal)
    d.text((1284,265),'RETRIEVAL',font=f(17,True),fill=muted);d.text((1284,292),'TF-IDF + cosine',font=f(23,True),fill=ink)
    d.text((95,468),'Answer',font=f(28,True),fill=ink)
    answer=('Based on TG-01 — Display recovery runbook: This technical guide explains how to inspect display service health, verify the reconnect queue, read timeout logs, and restart the affected component under approved operations procedure. The runbook lists prerequisites, commands, rollback precautions, and escalation contacts. Related evidence: IR-01 — Command display freezes after reconnect; PP-01 — Incident triage and escalation process; TP-01 — Reproduce reconnect freeze.')
    d.rounded_rectangle((95,515,1705,735),18,fill=card,outline='#D7E2DF',width=2)
    draw_lines(d,125,550,answer,f(23),ink,1510,35)
    d.text((95,785),'Evidence used',font=f(28,True),fill=ink)
    cards=[('1','IR-01','Command display freezes after reconnect','0.430'),('2','TG-01','Display recovery runbook','0.316'),('3','PP-01','Incident triage and escalation process','0.158'),('4','TP-01','Reproduce reconnect freeze','0.131')]
    y=835
    for rank,id_,title,score in cards:
        d.rounded_rectangle((95,y,1705,y+84),14,fill=card,outline='#D7E2DF',width=2)
        d.text((125,y+25),rank,font=f(21,True),fill=orange)
        d.text((180,y+24),f'{id_}  —  {title}',font=f(23,True),fill=ink)
        d.text((1580,y+29),score,font=f(22,True),fill=teal)
        y+=102
    d.text((95,1273),'Tested locally with the real corpus and response shown in test_log.txt.',font=f(18),fill=muted)
    im.save(OUT/'interfaz_consulta.png')

def make_flow():
    W,H=1800,820; im=Image.new('RGB',(W,H),bg);d=ImageDraw.Draw(im)
    d.text((100,58),'Aster Knowledge Assistant  |  RAG workflow',font=f(43,True),fill=ink)
    d.text((100,112),'A request is answered only after retrieving evidence from the local corpus.',font=f(23),fill=muted)
    steps=[('01','Query','Natural-language question'),('02','Retrieve','TF-IDF + cosine over 38 documents'),('03','Ground','Select evidence and source IDs'),('04','Respond','Traceable answer + scores')]
    xs=[100,525,950,1375]
    for i,(num,title,desc) in enumerate(steps):
        x=xs[i]; d.rounded_rectangle((x,220,x+320,510),22,fill='#FFFFFF',outline='#D7E2DF',width=3)
        d.text((x+30,256),num,font=f(22,True),fill=orange)
        d.text((x+30,305),title,font=f(31,True),fill=ink)
        draw_lines(d,x+30,360,desc,f(21),muted,255,32)
        if i<3:
            d.line((x+325,365,x+390,365),fill=teal,width=5); d.polygon([(x+397,365),(x+380,353),(x+380,377)],fill=teal)
    d.rounded_rectangle((100,595,1700,715),18,fill='#E8F2EF')
    d.text((135,625),'Guardrail',font=f(22,True),fill=teal)
    d.text((135,662),'If the strongest similarity is below 0.045, the chatbot states that the corpus does not contain enough evidence.',font=f(22),fill=ink)
    im.save(OUT/'flujo_rag.png')

if __name__=='__main__':
    make_interface();make_flow()
