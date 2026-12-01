"""Create the original architecture diagram included in the report."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE=Path(__file__).resolve().parent
R=HERE/'assets/fonts/Outfit-Regular.ttf';B=HERE/'assets/fonts/Outfit-SemiBold.ttf'
def font(n,bold=False): return ImageFont.truetype(str(B if bold else R),n)
def lines(d,text,x,y,maxw,ft,fill,step):
    words=text.split(); row=''; result=[]
    for word in words:
        trial=(row+' '+word).strip()
        if d.textbbox((0,0),trial,font=ft)[2] <= maxw: row=trial
        else: result.append(row);row=word
    if row:result.append(row)
    for row in result: d.text((x,y),row,font=ft,fill=fill);y+=step
    return y
W,H=1900,1300; bg='#F8F7F3'; ink='#213036'; muted='#52656A'; teal='#147C7B'; orange='#B76A43'; pale='#E8F2EF';white='#FFFFFF'
im=Image.new('RGB',(W,H),bg);d=ImageDraw.Draw(im)
d.rectangle((95,75,106,235),fill=teal)
d.text((140,74),'REDISEÑO MODULAR',font=font(27,True),fill=teal)
d.text((140,115),'Sistema inteligente para trámites escolares',font=font(58,True),fill=ink)
d.text((140,195),'Universidad Tecmilenio  /  arquitectura desacoplada con APIs y servicios independientes',font=font(25),fill=muted)
# layers
layers=[
 ('01  PRESENTACIÓN', 'Alumnos y personal', 'Streamlit Web App\nConsulta de trámites\nCarga de documentos', 100, 320, 340, 280, teal),
 ('02  API GATEWAY', 'Backend', 'FastAPI Gateway\nAutenticación y rate limit\nRutas REST', 500, 320, 340, 280, orange),
 ('03  MICROSERVICIOS', 'Procesamiento', 'Ingesta  ·  Clasificación\nEmbeddings  ·  Búsqueda\nChatbot  ·  Auditoría', 900, 320, 430, 280, teal),
 ('04  DATOS', 'Persistencia', 'MongoDB: expedientes y metadatos\nVector store: embeddings\nNeo4j: relaciones de trámites', 1390, 320, 400, 280, orange),
]
for label,sub,body,x,y,w,h,color in layers:
 d.rounded_rectangle((x,y,x+w,y+h),22,fill=white,outline='#C8D8D5',width=3)
 d.rectangle((x,y,x+w,y+46),fill=color)
 d.text((x+22,y+11),label,font=font(18,True),fill=white)
 d.text((x+22,y+77),sub,font=font(29,True),fill=ink)
 for i,line in enumerate(body.split('\n')):d.text((x+22,y+130+i*38),line,font=font(22),fill=muted)
# arrows top
for a,b in [(440,500),(840,900),(1330,1390)]:
 d.line((a,460,b-18,460),fill=teal,width=6);d.polygon([(b-6,460),(b-26,448),(b-26,472)],fill=teal)
# pipeline
pipeline=[
 ('1','Documento','PDF, formulario, reglamento'),
 ('2','Ingesta','API recibe y valida'),
 ('3','Clasificación','SVM o Naive Bayes'),
 ('4','Embeddings','Texto a vectores'),
 ('5','Índice','Vector store + metadatos'),
 ('6','Chatbot','Recupera evidencia y responde'),
]
y=740; xs=[100,390,680,970,1260,1550]
for i,(num,title,desc) in enumerate(pipeline):
 x=xs[i]; w=230
 d.rounded_rectangle((x,y,x+w,y+250),18,fill=pale if i%2==0 else white,outline='#C8D8D5',width=2)
 d.text((x+25,y+25),num,font=font(22,True),fill=orange)
 d.text((x+25,y+70),title,font=font(26,True),fill=ink)
 lines(d,desc,x+25,y+120,180,font(19),muted,28)
 if i<len(pipeline)-1:
  d.line((x+w+8,y+125,x+w+48,y+125),fill=teal,width=5);d.polygon([(x+w+60,y+125),(x+w+43,y+113),(x+w+43,y+137)],fill=teal)
# resilience note
d.rounded_rectangle((100,1100,1790,1210),18,fill='#213036')
d.text((132,1124),'Resultado:',font=font(23,True),fill='#FFFFFF')
d.text((285,1124),'actualizar un modelo o reindexar documentos no desconecta la interfaz ni detiene al chatbot.',font=font(23),fill='#FFFFFF')
d.text((132,1165),'Cada servicio escala y se recupera por separado; la cola de eventos evita bloquear solicitudes del usuario.',font=font(21),fill='#BEDBD5')
im.save(HERE/'evidencias/diagrama_arquitectura_modular.png')
