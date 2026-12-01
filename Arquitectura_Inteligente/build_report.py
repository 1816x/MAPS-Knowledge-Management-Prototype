from pathlib import Path
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
HERE=Path(__file__).resolve().parent;E=HERE/'evidencias';INK=RGBColor(31,45,49);MUTED=RGBColor(82,101,105)
def shade(c,v):
 p=c._tc.get_or_add_tcPr();x=OxmlElement('w:shd');x.set(qn('w:fill'),v);p.append(x)
def border(c):
 p=c._tc.get_or_add_tcPr();b=OxmlElement('w:tcBorders')
 for n in ('top','left','bottom','right'):
  x=OxmlElement('w:'+n);x.set(qn('w:val'),'single');x.set(qn('w:sz'),'4');x.set(qn('w:color'),'D9D9D9');b.append(x)
 p.append(b)
def cell(c,text,bold=False,size=8.6,color=INK):
 c.text='';p=c.paragraphs[0];p.paragraph_format.space_after=Pt(0);r=p.add_run(str(text));r.font.name='Outfit';r.font.size=Pt(size);r.font.color.rgb=color;r.bold=bold;c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER;border(c)
def table(headers,rows,widths):
 t=doc.add_table(rows=1,cols=len(headers));t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
 for i,h in enumerate(headers):t.columns[i].width=Inches(widths[i]);cell(t.rows[0].cells[i],h,True,8.5);shade(t.rows[0].cells[i],'E8EEEC')
 for ri,row in enumerate(rows):
  cs=t.add_row().cells
  for i,v in enumerate(row):
   cell(cs[i],v)
   if ri%2:shade(cs[i],'F8F8F5')
 doc.add_paragraph().paragraph_format.space_after=Pt(0)
def p(text='',style=None):return doc.add_paragraph(text,style=style)
def fig(path,w,caption):
 q=doc.add_paragraph();q.alignment=WD_ALIGN_PARAGRAPH.CENTER;q.add_run().add_picture(str(path),width=Inches(w));c=doc.add_paragraph(caption,style='Caption');c.alignment=WD_ALIGN_PARAGRAPH.CENTER

doc=Document();s=doc.sections[0];s.top_margin=Inches(.68);s.bottom_margin=Inches(.62);s.left_margin=Inches(.83);s.right_margin=Inches(.83);s.header_distance=Inches(.3);s.footer_distance=Inches(.35)
st=doc.styles;st['Normal'].font.name='Outfit';st['Normal'].font.size=Pt(10.2);st['Normal'].font.color.rgb=INK;st['Normal'].paragraph_format.space_after=Pt(6)
for n,z,b,a in [('Title',19,0,8),('Heading 1',12.5,13,5),('Heading 2',10.6,9,3)]:
 x=st[n];x.font.name='Outfit';x.font.size=Pt(z);x.font.bold=True;x.font.color.rgb=RGBColor(0,0,0);x.paragraph_format.space_before=Pt(b);x.paragraph_format.space_after=Pt(a)
ppr=st['Title']._element.get_or_add_pPr()
for x in ppr.findall(qn('w:pBdr')):ppr.remove(x)
st['Caption'].font.name='Outfit';st['Caption'].font.size=Pt(8.2);st['Caption'].font.color.rgb=MUTED
meta=st.add_style('Meta',WD_STYLE_TYPE.PARAGRAPH);meta.font.name='Outfit';meta.font.size=Pt(9);meta.font.color.rgb=MUTED;meta.paragraph_format.space_after=Pt(3)
f=s.footer.paragraphs[0];f.alignment=WD_ALIGN_PARAGRAPH.RIGHT;r=f.add_run('Arquitectura Inteligente  ·  Santiago Rivera');r.font.name='Outfit';r.font.size=Pt(8);r.font.color.rgb=MUTED

doc.add_paragraph('Auditoría, depuración y rediseño de una arquitectura inteligente',style='Title')
p('MAPS  ·  Santiago Rivera  ·  Profesor Alfredo Paul Aguirre Torres','Meta')
p('Caso de estudio: Universidad Tecmilenio  |  17 de noviembre de 2026','Meta')
p('Conclusión ejecutiva: el problema no es únicamente que la búsqueda sea lenta. La universidad mezcló interfaz, lógica de IA, indexación documental y datos en una sola unidad de despliegue. El rediseño separa esas responsabilidades para que una actualización deje de ser una interrupción global.')

doc.add_heading('1 Auditoría de la arquitectura actual',1)
doc.add_heading('Acoplamiento del monolito',2)
p('En el monolito, el frontend, la API, el cargador de documentos, el modelo de lenguaje y el proceso de búsqueda comparten el mismo proceso y ciclo de despliegue. Cuando admisiones incorpora un documento o se sustituye un modelo, el código vuelve a cargar dependencias, reconstruye índices o consume CPU y memoria en el mismo servidor que atiende a los alumnos. Durante esa operación no existe aislamiento: la interfaz espera recursos del mismo proceso, las peticiones se acumulan y los servicios quedan indisponibles. El error de una dependencia de IA también puede detener rutas que no tienen relación con la consulta, por ejemplo el inicio de sesión o la carga de pantalla.')
p('La falla práctica es de acoplamiento temporal y de despliegue. Una tarea pesada, lenta y ocasional —reindexar o cambiar modelo— bloquea una tarea ligera y continua —responder una consulta web—. El diseño no permite publicar, escalar o recuperar una función sin tocar las demás.')

doc.add_heading('Cuello de botella de datos',2)
p('Una base relacional es útil para transacciones estructuradas: usuarios, inscripciones y pagos. Sin embargo, miles de expedientes y documentos semiestructurados tienen campos variables, texto extenso y versiones. Guardarlos en tablas rígidas obliga a crear columnas o tablas auxiliares, aumenta joins y hace costosa la evolución del esquema. Guardar embeddings como arreglos en esa misma base tampoco ofrece, por sí solo, índices de vecinos cercanos; calcular similitud contra miles de vectores puede obligar a recorridos costosos y explica respuestas de varios minutos.')
p('La propuesta usa MongoDB para documentos, metadatos flexibles y versiones; un vector store especializado para embeddings e índice de búsqueda semántica; y Neo4j cuando se necesite recorrer relaciones como requisito → trámite → documento → área responsable. Neo4j no reemplaza los expedientes: resuelve consultas de relación y dependencias. Esta separación usa cada almacenamiento para el patrón de acceso que maneja mejor.')

doc.add_heading('2 Rediseño modular por capas',1)
fig(E/'diagrama_arquitectura_modular.png',6.68,'Figura 1. Esquema original del rediseño y el flujo de datos.')

# page 2

doc.add_page_break();doc.add_heading('3 Pipeline inteligente',1)
table(['Etapa','Servicio responsable','Flujo y salida'],[
('1. Carga','Ingesta API','El área de admisiones sube PDF, formulario o reglamento. FastAPI valida tipo, tamaño y metadatos y guarda el archivo de forma asíncrona.'),
('2. Clasificación','Servicio de clasificación','Naive Bayes o SVM etiqueta el contenido: admisiones, becas, reinscripción, pagos o titulación. La etiqueta se guarda como metadato.'),
('3. Preparación','Servicio documental','Extrae texto, divide el documento en fragmentos, asocia versión, fecha y área propietaria.'),
('4. Embeddings','Servicio de embeddings','Transforma cada fragmento en vector y lo envía al índice vectorial. Esta tarea ocurre fuera de la solicitud del alumno.'),
('5. Recuperación','Servicio de búsqueda','El chatbot consulta el vector store, aplica filtros de metadatos y devuelve los fragmentos más relevantes.'),
('6. Respuesta','Servicio conversacional','Genera la respuesta apoyada en los fragmentos recuperados, muestra la fuente y registra feedback para evaluación.'),
],[1.12,1.53,4.14])
doc.add_heading('APIs y desacoplamiento',2)
p('Cada servicio expone endpoints claros: `/documents` para carga, `/classify` para clasificación, `/embeddings` para indexación, `/search` para recuperación y `/chat` para conversación. La API Gateway autentica, aplica límites de uso y enruta la solicitud. Una cola de eventos conecta la carga con clasificación e indexación; por eso el usuario no espera a que termine el procesamiento. Si el servicio de embeddings se actualiza, la aplicación conserva las consultas contra el índice vigente y la interfaz sigue disponible.')

doc.add_heading('4 Defensa de la decisión técnica',1)
p('Dejar todo en un servidor barato puede reducir el gasto inicial, pero concentra riesgo y limita el crecimiento. Si el chatbot recibe más tráfico, compite con la ingesta y la generación de embeddings por CPU, memoria y disco. Para aumentar capacidad habría que replicar el monolito completo, incluso las partes que no lo necesitan. Eso desperdicia recursos y vuelve difícil probar cambios sin afectar producción.')
p('Con microservicios, el servicio de búsqueda puede escalar para atender consultas mientras el de embeddings usa workers separados para tareas pesadas. Un fallo en clasificación queda contenido; la API puede mostrar el último índice disponible y reintentar el trabajo en segundo plano. También se puede hacer rollback de un modelo sin revertir la interfaz ni la base documental. La contrapartida es mayor complejidad operativa: observabilidad, versionado de APIs, autenticación entre servicios y monitoreo. En este caso esa complejidad está justificada porque el sistema ya tiene actualizaciones frecuentes, documentos variables y tiempos de respuesta inaceptables.')

doc.add_heading('Riesgos si se mantiene el servidor único',2)
table(['Dimensión','Servidor monolítico','Arquitectura modular'],[
('Escalabilidad','Escala todo el sistema para resolver un único cuello de botella.','Escala búsqueda, embeddings o chat según su demanda.'),
('Resiliencia','Un error de indexación o modelo puede dejar fuera de línea a todos los usuarios.','Aísla fallas, reintenta eventos y mantiene componentes disponibles.'),
('Cambios','Despliegues grandes y riesgosos; difícil rollback selectivo.','Despliegues y rollback por servicio con contratos de API.'),
('Datos','Esquema rígido y consultas costosas para vectores y relaciones.','MongoDB, vector store y Neo4j resuelven necesidades distintas.'),
],[1.08,2.87,2.84])

doc.add_heading('5 Bitácora de reflexión analítica',1)
p('El desafío que más trabajo me costó fue decidir qué componente debía almacenar cada tipo de información sin caer en la idea de que una base sustituye a todas las demás. Al inicio parecía suficiente mover los documentos a NoSQL, pero eso no resuelve ni la búsqueda por similitud ni las dependencias entre trámites. Separar documento, vector y relación me ayudó a ver que el rediseño no busca “usar más tecnología”, sino evitar que una actualización de IA bloquee una consulta básica y que cada capa atienda el problema para el que fue diseñada.')
p('Evidencia visual de proceso: la Figura 1 es un diagrama original elaborado para este análisis y muestra capas, APIs, fuentes de datos y la secuencia completa desde la carga hasta el chatbot.','Meta')
out=HERE/'Auditoria_y_Rediseno_Arquitectura_Inteligente.docx';doc.save(out);print(out)
