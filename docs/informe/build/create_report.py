from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from copy import deepcopy
from docx import Document
from docx.shared import Inches, Mm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
import hashlib, shutil

root = Path(__file__).resolve().parents[3]
work = root/'docs'/'informe'/'build'
reference = work/'StepSafe_modelo_documento_reference.docx'
template_original = root/'docs'/'identidad'/'StepSafe_modelo_documento.docx'
final = root/'docs'/'informe'/'StepSafe_informe_vivo_v4_0.docx'
tmp = work/'authoring_copy.docx'
package_tmp = work/'package_rebuilt.docx'
logo = work/'StepSafe_isotipo.png'

# Verify the retained reference before using it.
expected_sha = '9a4820ae7137b306a9a3be95c443f1b23ef75cdf9d7b0e71ab7489b69dc4478b'
actual_sha = hashlib.sha256(reference.read_bytes()).hexdigest()
if actual_sha != expected_sha:
    raise RuntimeError(f'Reference copy changed: {actual_sha}')
if hashlib.sha256(template_original.read_bytes()).hexdigest() != expected_sha:
    raise RuntimeError('Original template changed')

D = Document(str(reference))
section = D.sections[0]
section.page_width = Mm(210)
section.page_height = Mm(297)
paras = D.paragraphs
if len(paras) < 20 or len(D.tables) != 1:
    raise RuntimeError('Template structure differs from the distilled reference')

def replace_p(p, text):
    runs = p.runs
    if runs:
        runs[0].text = text
        for run in runs[1:]:
            run.text = ''
    else:
        p.add_run(text)

def set_cell(cell, text):
    p = cell.paragraphs[0]
    if p.runs:
        p.runs[0].text = text
        for run in p.runs[1:]:
            run.text = ''
    else:
        p.add_run(text)
    for extra in cell.paragraphs[1:]:
        for run in extra.runs:
            run.text = ''

def set_shading(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = tcPr.find(qn('w:shd'))
    if shd is None:
        shd = OxmlElement('w:shd')
        tcPr.append(shd)
    shd.set(qn('w:fill'), fill)
    shd.set(qn('w:val'), 'clear')

def set_cell_margins(cell, top=85, start=95, bottom=85, end=95):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    mar = tcPr.first_child_found_in('w:tcMar')
    if mar is None:
        mar = OxmlElement('w:tcMar')
        tcPr.append(mar)
    for edge, value in [('top',top),('start',start),('bottom',bottom),('end',end)]:
        node = mar.find(qn('w:'+edge))
        if node is None:
            node = OxmlElement('w:'+edge)
            mar.append(node)
        node.set(qn('w:w'), str(value))
        node.set(qn('w:type'), 'dxa')

def set_borders(cell, color='B9CECD', size='5'):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = tcPr.first_child_found_in('w:tcBorders')
    if borders is None:
        borders = OxmlElement('w:tcBorders')
        tcPr.append(borders)
    for edge in ('top','left','bottom','right','insideH','insideV'):
        tag = 'w:'+edge
        element = borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            borders.append(element)
        element.set(qn('w:val'), 'single')
        element.set(qn('w:sz'), size)
        element.set(qn('w:space'), '0')
        element.set(qn('w:color'), color)

def row_cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    if trPr.find(qn('w:cantSplit')) is None:
        trPr.append(OxmlElement('w:cantSplit'))

def format_table(table, widths, header=True, font_pt=9.5):
    table.style = 'Table Grid'
    table.autofit = False
    tblPr = table._tbl.tblPr
    layout = tblPr.find(qn('w:tblLayout'))
    if layout is None:
        layout = OxmlElement('w:tblLayout')
        tblPr.append(layout)
    layout.set(qn('w:type'), 'fixed')
    tblW = tblPr.find(qn('w:tblW'))
    if tblW is None:
        tblW = OxmlElement('w:tblW')
        tblPr.append(tblW)
    tblW.set(qn('w:w'), str(int(sum(widths)*1440)))
    tblW.set(qn('w:type'), 'dxa')
    for i, width in enumerate(widths):
        table.columns[i].width = Inches(width)
    for ri,row in enumerate(table.rows):
        row_cant_split(row)
        if ri == 0 and header:
            trPr = row._tr.get_or_add_trPr()
            mark = OxmlElement('w:tblHeader')
            mark.set(qn('w:val'), 'true')
            trPr.append(mark)
        for ci,cell in enumerate(row.cells):
            cell.width = Inches(widths[ci])
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
            set_cell_margins(cell)
            set_borders(cell)
            if header and ri == 0:
                set_shading(cell, '102D3B')
            else:
                set_shading(cell, 'E8F4F2' if ri % 2 == 0 else 'FBFCFA')
            for p in cell.paragraphs:
                p.paragraph_format.space_after = Pt(1.5)
                p.paragraph_format.line_spacing = 1.02
                for r in p.runs:
                    r.font.name = 'Arial'
                    r.font.size = Pt(font_pt)
                    r.font.color.rgb = RGBColor.from_string('FFFFFF' if header and ri == 0 else '274652')
                    if header and ri == 0:
                        r.bold = True

def add_table_after(anchor, rows, widths, font_pt=9.5):
    anchor = anchor._p if hasattr(anchor, '_p') else (anchor._tbl if hasattr(anchor, '_tbl') else anchor)
    table = D.add_table(rows=1, cols=len(widths))
    for head_i, head in enumerate(rows[0]):
        set_cell(table.rows[0].cells[head_i], head)
    for row_data in rows[1:]:
        cells = table.add_row().cells
        for ci, value in enumerate(row_data):
            set_cell(cells[ci], value)
    format_table(table, widths, True, font_pt)
    anchor.addnext(table._tbl)
    return table

def add_para_after(anchor, text, style='Normal', color=None, bold=False, italic=False, size=None):
    anchor = anchor._p if hasattr(anchor, '_p') else (anchor._tbl if hasattr(anchor, '_tbl') else anchor)
    p = D.add_paragraph(style=style)
    r = p.add_run(text)
    if style == 'Heading 2':
        r.font.name = 'Arial'
        r.font.color.rgb = RGBColor.from_string('087E83')
    if color:
        r.font.color.rgb = RGBColor.from_string(color)
    if bold:
        r.bold = True
    if italic:
        r.italic = True
    if size:
        r.font.size = Pt(size)
    anchor.addnext(p._p)
    return p

def add_hyperlink(paragraph, label, url):
    rid = paragraph.part.relate_to(url, RT.HYPERLINK, is_external=True)
    hyperlink = OxmlElement('w:hyperlink')
    hyperlink.set(qn('r:id'), rid)
    run = OxmlElement('w:r')
    rPr = OxmlElement('w:rPr')
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:ascii'), 'Arial')
    rFonts.set(qn('w:hAnsi'), 'Arial')
    rPr.append(rFonts)
    color = OxmlElement('w:color')
    color.set(qn('w:val'), '087E83')
    rPr.append(color)
    underline = OxmlElement('w:u')
    underline.set(qn('w:val'), 'single')
    rPr.append(underline)
    run.append(rPr)
    t = OxmlElement('w:t')
    t.text = label
    run.append(t)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)

# Cover slots, preserving each source paragraph/run's own formatting.
replace_p(paras[1], 'INFORME DE PROYECTO')
replace_p(paras[2], 'StepSafe: detección de obstáculos fijos en aceras')
replace_p(paras[3], '¿Puede YOLO reconocer objetos estáticos relevantes en imágenes y vídeos de calle?')
replace_p(paras[4], 'Equipo StepSafe, integrantes por completar\nSistemas de Aprendizaje Automático, Unidad 5\nCentro educativo no indicado\nVersión 4.0, actualizado el 12 de diciembre de 2026')
logo_run = paras[0].add_run()
logo_picture = logo_run.add_picture(str(logo), width=Inches(0.38))
logo_picture._inline.docPr.set('descr', 'Isotipo corporativo StepSafe: objeto fijo dentro de un marco de detección con ondas de sensor')
logo_run.add_text('\u00a0')
paras[0].runs[0]._r.addprevious(logo_run._r)
replace_p(paras[7], 'StepSafe estudia si un detector de objetos puede reconocer postes, señales y papeleras en imágenes de aceras para apoyar la percepción de personas con baja visión. La exportación Roboflow v2 contiene 200 imágenes y se conserva intacta. Como no se dispone de más acceso a Roboflow, se creó una partición local derivada con 128 imágenes de train, 49 de validación y 23 de test. De las 75 fotos añadidas, 45/15/15 quedaron en train/validación/test. Tras corregir una papelera visible que estaba sin etiqueta, se completaron un entrenamiento de referencia de 20 épocas y una tercera ejecución con máximo de 50 épocas y parada temprana. La tercera ejecución obtuvo en validación P 0,387, R 0,272, mAP50 0,246 y mAP50-95 0,114. En la única evaluación de test, sobre 23 imágenes y 115 objetos, obtuvo P 0,453, R 0,257, mAP50 0,238 y mAP50-95 0,107. El resultado es parecido al de validación, con menor recall y mAP. La muestra es pequeña y no representa todas las calles ni condiciones reales.')
replace_p(paras[9], 'El objetivo inicial es comprobar si YOLO localiza y clasifica postes, señales y papeleras en imágenes o vídeos de acera. La salida prevista son cajas, clase y confianza. Más adelante se podría probar un aviso cuando uno de esos objetos aparezca en una zona definida de la imagen.')
replace_p(paras[11], 'Usaremos detección de objetos, porque necesitamos una clase y una caja por objeto. La colección principal es una muestra anotada de ROD-Dataset con tres clases y particiones separadas. El entrenamiento se hizo en Colab con Ultralytics YOLO11 usando la partición local derivada. Roboflow se utilizó para la exportación y no hace falta volver a acceder al servicio. La rúbrica también pide comparar con una alternativa aplicable, como una técnica clásica de OpenCV. Se completó el segundo entrenamiento de referencia de YOLO11n y una tercera ejecución con máximo de 50 épocas y paciencia 15. El mejor resultado de la tercera ejecución fue en la época 24 y la parada temprana ocurrió en la 39. La comparación con OpenCV se ejecutó sobre las mismas 49 imágenes de validación, localización de clase agnóstica e IoU mínimo 0,50. OpenCV obtuvo precisión y recall 0,000. YOLO11n a 0,25 obtuvo precisión 0,505 y recall 0,201. YOLO supera al baseline, aunque el recall sigue siendo bajo. El test se evaluó una sola vez cuando la selección quedó cerrada.')
replace_p(paras[13], 'La referencia YOLO11n terminó tras 20 épocas con GPU Tesla T4, entrada 640 y batch 8. La tercera ejecución permitió hasta 50 épocas y paciencia 15, se detuvo en la época 39 y seleccionó la época 24. En validación, sobre 49 imágenes y 239 objetos, obtuvo P 0,387, R 0,272, mAP50 0,246 y mAP50-95 0,114. En test, sobre 23 imágenes y 115 objetos, obtuvo P 0,453, R 0,257, mAP50 0,238 y mAP50-95 0,107. La precisión subió en test y las otras métricas quedaron ligeramente por debajo de validación. Por el tamaño y composición de test, la diferencia no permite afirmar una mejora general.')
replace_p(paras[15], 'La exportación Roboflow v2 original conserva las 75 fotos nuevas en train. Para evaluar sin volver a Roboflow se creó una copia local: 45 fotos nuevas en train, 15 en validación y 15 en test. Test tiene 23 imágenes, de las que 8 son fotogramas de un solo clip. Dos archivos de imagen con bytes idénticos se mantienen juntos. El equipo revisó las etiquetas reservadas y aprobó la corrección de una papelera que estaba sin etiquetar. El modelo elegido se evaluó una sola vez en test, sin usar el resultado para cambiar pesos o umbral.')
replace_p(paras[17], 'StepSafe es un prototipo educativo en evaluación. Una detección no demuestra que el objeto bloquee el recorrido ni indica su distancia. Las predicciones pueden fallar y no deben usarse como navegación ni como señal de que el camino está libre. El proyecto no sustituye el bastón, el perro guía ni otras ayudas de movilidad.')
replace_p(paras[19], 'Las fuentes y atribuciones se detallan al final. Los recuentos actuales proceden de los manifiestos, configuraciones y notas guardados en el repositorio del proyecto.')

# Update section names to reflect the expanded report.
replace_p(paras[16], '5. Alcance y uso responsable')
replace_p(paras[18], '6. Fuentes y créditos')

# Fill and move the template's native metrics table to the Results section.
metric_table = D.tables[0]
metric_values = [
    ('Métrica', 'Val. corregida', 'Comentario'),
    ('Precisión', '0,387', 'Tercera ejecución, mejor época 24.'),
    ('Recall', '0,272', 'Tercera ejecución, mejor época 24.'),
    ('mAP@0,50', '0,246', 'Tercera ejecución, mejor época 24.'),
    ('mAP@0,50:0,95', '0,114', 'Tercera ejecución, mejor época 24.'),
]
while len(metric_table.rows) < len(metric_values):
    metric_table.add_row()
for ri,row in enumerate(metric_values):
    for ci,value in enumerate(row):
        set_cell(metric_table.rows[ri].cells[ci], value)
for i in range(len(metric_table.rows[0].cells)):
    metric_table.columns[i].width = Inches([1.2,1.25,4.2][i])
    for row in metric_table.rows:
        row.cells[i].width = Inches([1.2,1.25,4.2][i])
# Update a metric table row by cloning the existing cell structure.
newrow = metric_table.add_row()
for ci,value in enumerate(('Imágenes e instancias','49 y 239','Validación corregida.')):
    set_cell(newrow.cells[ci], value)
format_table(metric_table, [1.2,1.25,4.2], True, 9.5)
paras[13]._p.addnext(metric_table._tbl)
test_rows = [
    ('Métrica o clase', 'Test', 'Detalle'),
    ('Precisión', '0,453', '23 imágenes, evaluación final única.'),
    ('Recall', '0,257', '115 objetos anotados en total.'),
    ('mAP@0,50', '0,238', 'Resultado global de las tres clases.'),
    ('mAP@0,50:0,95', '0,107', 'Resultado global de las tres clases.'),
    ('Papelera', 'P 0,677 · R 0,316', '13 imágenes, 19 objetos. mAP50 0,379 y mAP50-95 0,173.'),
    ('Poste', 'P 0,170 · R 0,241', '20 imágenes, 54 objetos. mAP50 0,129 y mAP50-95 0,0468.'),
    ('Señal', 'P 0,511 · R 0,214', '18 imágenes, 42 objetos. mAP50 0,207 y mAP50-95 0,102.'),
]
test_title = add_para_after(metric_table._tbl, 'Evaluación final con el conjunto de test', color='087E83', bold=True, size=11)
test_title.paragraph_format.keep_with_next = True
test_table = add_table_after(test_title._p, test_rows, [1.25,1.4,4.0], 8.5)

# Objective detail.
cursor = paras[9]._p
cursor = add_para_after(cursor, 'Alcance de la primera versión', 'Heading 2')
cursor = add_para_after(cursor, 'El usuario previsto son personas con visión reducida. La entrada inicial será una foto o un vídeo grabado de una acera. La salida mostrará detecciones de las tres clases, la integración de un aviso sigue pendiente. Los datos actuales describen los objetos, pero no marcan si están dentro de la trayectoria peatonal o a qué distancia se encuentran. Antes de asociar una predicción con un aviso habrá que definir una zona de interés y comprobar su utilidad.')
cursor = add_para_after(cursor, 'Criterio de éxito y error prioritario', 'Heading 2')
cursor = add_para_after(cursor, 'La medida principal propuesta es el recall por clase en la prueba reservada, acompañado por precisión y mAP. En la validación corregida el recall global de la tercera ejecución fue 0,272 y poste obtuvo 0,221. El error prioritario es un obstáculo omitido. El equipo aún debe fijar, antes de abrir test, el nivel de recall que considerará aceptable y la tolerancia a falsos positivos.')

# Method details and inventory table.
cursor = paras[11]._p
cursor = add_para_after(cursor, '2.1 Datos localizados', 'Heading 2')
para = add_para_after(cursor, 'La muestra principal procede del ')
para.add_run('ROD-Dataset, una colección pública de detección de obstáculos peatonales. ')
add_hyperlink(para, 'Consultar la ficha de ROD-Dataset', 'https://huggingface.co/datasets/Abtinzandi/Obstacle-Detection-Dataset-YOLO')
para.add_run('. El repositorio conserva una muestra seleccionada y su manifiesto.')
cursor = para._p
rows = [
 ('Fuente o conjunto','Evidencia localizada','Estado y límite'),
 ('Muestra ROD local','159 registros en el manifiesto: 93 train, 33 validación y 33 test, incluye 9 negativos y 195 cajas.','Las rutas originales no coincidían. Se generó `data/procesados/rod_159_baseline/` con estructura YOLO ordenada y 93/33/33, sin modificar los originales.'),
 ('Subconjunto de 85 fotografías','README y manifiesto declaran 60 train, 13 validación y 12 test.','Es un subconjunto de ROD, no una fuente independiente. Las 60 fotos train están en `entrenamiento`, la ruta de `data.yaml` no las encuentra en `train/images`.'),
 ('Roboflow v2 original','200 imágenes: 158 train, 34 validación y 8 test, incluye las 75 fotos añadidas.','Se conserva intacta como fuente de la derivación local. Sin pesos ni métricas, el YAML marca el dataset como privado.'),
 ('Partición local derivada','200 imágenes: 128 train, 49 validación, 23 test. Las fotos añadidas se reparten 45/15/15.','Creada desde el ZIP local sin volver a Roboflow. El manifiesto registra los 75 destinos y las correcciones locales quedan en un CSV separado.'),
 ('Etiquetas de la partición local','200 imágenes y 200 ficheros de etiqueta. Una etiqueta vacía de validación se corrigió, queda un negativo en train y otro en test.','No faltan etiquetas y las líneas pasan comprobaciones estructurales. El equipo revisó las cajas reservadas. Licencias y escenas similares siguen pendientes.'),
 ('Vídeos de captura','Hay 7 ficheros MP4 en `data/videos/originales/`, el ZIP contiene 42 fotogramas etiquetados.','34 fotogramas pertenecen a 6 clips de validación y 8 a un clip de test, ningún clip se reparte entre particiones. La partición local añade 15 fotos nuevas a validación y 15 a test.'),
]
t = add_table_after(cursor, rows, [1.2,2.3,3.15], 8.8)
cursor = t._tbl
cursor = add_para_after(cursor, 'En la carpeta de 85 fotografías también hay tres GIF construidos con fotogramas de esas imágenes. El README aclara que no son grabaciones de vídeo independientes.')

cursor = add_para_after(cursor, '2.2 Clases, anotación y particiones', 'Heading 2')
cursor = add_para_after(cursor, 'El YAML de Roboflow v2 declara 3 clases con orden 0 papelera, 1 poste y 2 senal. La copia local ROD usa otro orden (0 poste, 1 señal y 2 papelera), no se deben combinar etiquetas sin remapear IDs. En la exportación original había 3 etiquetas vacías en train. En la derivación local se añadió una caja para la papelera visible en una imagen de validación que estaba vacía. La copia corregida contiene un negativo en train y otro en test. Ninguna imagen carece de fichero de etiqueta y no se detectaron líneas YOLO mal formadas. El equipo aprobó la corrección. Aún hay que comprobar fuentes/licencias por foto y descartar escenas casi duplicadas.')
cursor = add_para_after(cursor, 'La exportación original reparte los datos en 158/34/8. En la derivación local se movieron 15 fotos añadidas a validación y 15 a test, quedan 128/49/23. Los 42 fotogramas de vídeo siguen agrupados por clip, test contiene 8 fotogramas de uno de ellos. Una etiqueta vacía de validación se corrigió para incluir una papelera visible. El conjunto corregido tiene un negativo en train y uno en test. Las dos imágenes byte a byte idénticas se mantuvieron juntas en train. La comprobación no descarta escenas parecidas. El test local es pequeño y mixto, por lo que sus resultados serán preliminares.')

cursor = add_para_after(cursor, '2.3 Modelos y herramientas', 'Heading 2')
cursor = add_para_after(cursor, 'La hipótesis de trabajo es que YOLO puede localizar las tres clases con menos reglas manuales que un método clásico. Como alternativa de comparación se probó OpenCV en una condición controlada. La elección final considera resultados de validación, facilidad de ejecución y errores observados. El tercer entrenamiento de YOLO11n preentrenado permitió 50 épocas con parada temprana de paciencia 15 y seleccionó la época 24. El experimento usó Python 3.13.18, Ultralytics 8.4.235, PyTorch 2.14.1 con CUDA 13.0 y GPU Tesla T4. Se configuró entrada de 640 píxeles, batch 8 y dos workers. Tras cerrar la selección con validación, se ejecutó una vez la evaluación de test.')
cursor = add_para_after(cursor, 'La v2 es la exportación original. `tools/data/separar_dataset_local.py` aplica el manifiesto `data/roboflow/exports/v2-local/particion_local_fotos_reales.csv` para generar la derivación local sin modificar la fuente. `notebooks/entrenamiento_yolo_stepsafe_v2.ipynb` usa esa derivación, corrige las rutas del YAML y no requiere claves ni despliegue. La sesión Colab quedó verificada con Python 3.13.18, Ultralytics 8.4.235 y GPU Tesla T4. YOLO11n se entrenó durante 20 épocas. La derivación corregida se extrajo en `/content/stepsafe_v2_corregido`. Colab validó las rutas y clases con 128, 49 y 23 imágenes. El segundo entrenamiento produjo los resultados de validación registrados en este informe.')

cursor = add_para_after(cursor, '2.4 Hello World y evaluación', 'Heading 2')
cursor = add_para_after(cursor, 'Se creó el cuaderno independiente `notebooks/demostracion_hello_world.ipynb` para cargar los pesos existentes y ejecutar inferencia sin reentrenar. La primera ejecución comparó los umbrales 0,25 y 0,50 en una imagen de validación con una papelera visible y otra escena difícil. También generó seis imágenes anotadas y dos CSV. La imagen subida como negativa resultó ser una copia exacta del caso difícil, por lo que queda pendiente repetir esa parte con una imagen realmente vacía de las tres clases.')
cursor = add_para_after(cursor, 'Para el proyecto principal se compararon referencia y mejora en validación. Tras cerrar la selección, se ejecutó una vez el test reservado. Se informan precisión, recall, mAP, número de ejemplos y errores ilustrados. La coincidencia entre caja predicha y etiqueta se revisa mediante IoU, también para explicar cajas mal ajustadas. Si la demo usa vídeo, indicaremos el tiempo de respuesta o FPS del equipo de presentación. La selección de umbral se hizo en validación, sin ajustar con el conjunto final de prueba.')

cursor = add_para_after(cursor, '2.5 Acción y resultado dudoso', 'Heading 2')
cursor = add_para_after(cursor, 'La acción prevista para la demo es resaltar un objeto detectado en el fotograma y mostrar su clase y confianza. La detección no determina por sí sola si el objeto invade la trayectoria. Si la predicción es dudosa o no hay detección, la interfaz no debe presentar el camino como libre. Esta lógica aún no está implementada.')

# Results table moved below results narrative.
result_note = add_para_after(paras[13]._p, 'La tabla recoge la tercera ejecución con los datos corregidos. Se configuró un máximo de 50 épocas y paciencia de parada temprana 15. El entrenamiento se detuvo en la época 39 y el mejor resultado de validación fue el de la época 24. Sobre 49 imágenes y 239 objetos obtuvo precisión 0,387, recall 0,272, mAP50 0,246 y mAP50-95 0,114. Frente a la referencia de 20 épocas, el recall subió 0,019 y mAP50-95 subió 0,007, mientras que precisión bajó 0,076 y mAP50 bajó 0,006. El balance de la mejora es mixto. En la evaluación única de test, sobre 23 imágenes y 115 objetos, obtuvo precisión 0,453, recall 0,257, mAP50 0,238 y mAP50-95 0,107. El desempeño se mantiene en un rango parecido, sin una mejora general en las métricas de detección.')
add_para_after(result_note._p, 'Comparación de umbrales en la imagen de validación `20261209_112040_frame_2_jpg.rf.7b9747d41ef4d00cafbed5ce815397f1.jpg`. La etiqueta contiene tres señales y tres postes. Con confianza 0,25 se obtuvieron cinco cajas: tres superan IoU 0,50 con objetos de la clase correcta, dos señales y un poste, dos son falsas detecciones y quedan tres objetos omitidos. Con confianza 0,50 quedan dos cajas: una señal correcta y una caja duplicada sobre la misma señal. El umbral alto elimina tres cajas, entre ellas dos de los aciertos, por lo que reduce la cobertura de esta escena. En el caso difícil `1396694631_jpg.rf.7cbec2810793501f993dcacc87388cbf.jpg`, el modelo de referencia y la tercera ejecución producen cero detecciones tanto a 0,25 como a 0,50, pese a que la etiqueta contiene seis objetos. Aumentar el máximo de épocas no corrigió este falso negativo.', italic=False, color='274652', size=9.5)
add_para_after(result_note._p, 'Comparación con el modelo de referencia en `146433331-400x300_jpg.rf.5c024b268547e4dc777869d1a51af6d2.jpg`. La imagen contiene dos señales y una papelera. La referencia produjo cuatro detecciones erróneas a 0,25 y ninguna a 0,50. La tercera ejecución produce cero detecciones en ambos umbrales. El nuevo modelo elimina las falsas detecciones de confianza baja, pero sigue omitiendo los tres objetos reales. No se considera una corrección del fallo.', italic=False, color='274652', size=9.5)
add_para_after(result_note._p, 'En el fotograma `20261209_111421_frame_1_jpg.rf.84c178a9ff37a22acf2416fb0be3b8b1.jpg`, cuya etiqueta contiene una papelera y tres postes, la tercera ejecución predice una papelera con confianza 0,316 y un poste con 0,263 a umbral 0,25. La caja de la papelera alcanza IoU 0,757 con la anotación y cuenta como acierto. La caja de poste alcanza IoU máximo 0,263, por lo que no cuenta como acierto con IoU 0,50. La referencia había predicho una señal y un poste en posiciones que no coincidían con objetos anotados. A umbral 0,50 ambas ejecuciones quedan sin detecciones. El nuevo modelo recupera la papelera, pero sigue omitiendo los tres postes y la detección de poste está mal localizada.', italic=False, color='274652', size=9.5)
add_para_after(result_note._p, 'Decisión final de evaluación: se conserva la tercera ejecución y confianza 0,25, elegidas mediante validación. En los ejemplos revisados, el umbral bajo mantiene más detecciones correctas que 0,50, aunque también genera falsas detecciones. La comparación de validación mostró un recall de 0,201 en localización clase agnóstica. La evaluación final en test dio recall 0,257 y mAP50 0,238. Los resultados no justifican usar el prototipo para navegación ni indican que una ruta esté despejada.', italic=False, color='274652', size=9.5)
add_para_after(result_note._p, 'Comparación OpenCV y YOLO en las mismas 49 imágenes de validación, localización clase agnóstica e IoU mínimo 0,50. La referencia OpenCV de bordes y contornos obtuvo TP 0, FP 1216 y FN 239, precisión 0,000 y recall 0,000. YOLO11n con confianza 0,25 obtuvo TP 48, FP 47 y FN 191, precisión 0,505 y recall 0,201. Criterio comparativo fijado antes de abrir test: la solución elegida debe superar a OpenCV tanto en precisión como en recall sobre validación. YOLO cumple ambos puntos. Sin embargo, su recall del 20,1 por ciento es demasiado bajo para afirmar que cumple el objetivo de apoyar la detección de obstáculos en uso real. Esta evaluación es clase agnóstica y no sustituye las métricas por clase ni el mAP.', italic=False, color='274652', size=9.5)
add_para_after(result_note._p, 'En las curvas de la tercera ejecución, las pérdidas de entrenamiento bajan durante el proceso y las de validación descienden en conjunto, con fluctuaciones y estabilización al final. Las métricas de precisión y recall también oscilan, y el checkpoint elegido corresponde a la época 24. En la matriz de confusión sin normalizar aparecen confusiones entre poste y señal y objetos en fondo que quedan sin detectar. La columna de fondo muestra recuentos brutos de predicciones no emparejadas, no porcentajes. En el lote visual hay detecciones de papelera y grupos de cajas de poste solapadas. Los casos concretos de fallo de la referencia se volvieron a revisar con el nuevo `best.pt` antes de cerrar la selección.', italic=False, color='274652', size=9.5)
add_para_after(result_note._p, 'La matriz de confusión está expresada en recuentos absolutos. Sus ejes muestran la clase real en horizontal y la predicha en vertical. Se observan confusiones entre clases y errores asociados al fondo. La columna de fondo contiene recuentos muy altos, por lo que no debe interpretarse como una tasa de error ni compararse directamente con la precisión global. Ultralytics puede construir esta matriz con un umbral de confianza distinto al usado para resumir las métricas. Hay que fijar y comparar umbrales sobre validación antes de concluir cuántos falsos positivos verá la demo.', italic=False, color='274652', size=9.5)
add_para_after(result_note._p, 'Resultados por clase de la tercera ejecución en validación. Papelera: P 0,580, R 0,326, mAP50 0,306 y mAP50-95 0,177. Poste: P 0,251, R 0,221, mAP50 0,160 y mAP50-95 0,0475. Señal: P 0,331, R 0,268, mAP50 0,273 y mAP50-95 0,117. Poste continúa siendo la clase más débil. Los ejemplos de error se revisaron con el modelo seleccionado antes de cerrar la comparación.', italic=False, color='274652', size=9.5)
test_limits = add_para_after(test_table._tbl, 'Resultados preliminares. La partición test reúne 15 fotos añadidas y 8 fotogramas de un único vídeo. Las métricas se obtuvieron una sola vez después de cerrar la selección en validación. El tamaño y la mezcla de escenas limitan la generalización de la estimación.', italic=True, color='52666C', size=9)
demo_title = add_para_after(test_limits._p, 'Hello World: resultados de inferencia', 'Heading 2')
demo_title.paragraph_format.keep_with_next = True
add_para_after(demo_title._p, 'En el caso `caption_jpg.rf.86ab9651bf953830d80a9c4a1b199f94.jpg`, cuya etiqueta de validación contiene una papelera, el umbral 0,25 produjo tres detecciones. La papelera con confianza 0,782 coincide con la etiqueta con IoU aproximado 0,69 y cuenta como acierto. Las cajas de poste con confianza 0,303 y papelera con 0,297 son falsas detecciones respecto a la anotación. Con umbral 0,50 se conserva solo la papelera correcta. En el caso difícil `1396694631_jpg.rf.7cbec2810793501f993dcacc87388cbf.jpg`, el modelo no detecta ninguno de los seis objetos anotados a ninguno de los dos umbrales. La foto subida como negativa era idéntica a esta escena, así que no se registra como prueba negativa. La primera ejecución demuestra que el umbral 0,50 reduce falsas detecciones en el ejemplo visible, mientras que el caso difícil confirma el riesgo de omitir obstáculos. Evidencias guardadas en `results/demo/stepsafe_hello_world_evidencias.zip` con imágenes anotadas y CSV. La prueba negativa debe repetirse con una imagen distinta sin objetos de las clases.', color='274652', size=9.5)

# Conclusions and a sequenced work plan.
cursor = paras[15]._p
cursor = add_para_after(cursor, 'Plan de trabajo inmediato', 'Heading 2')
plan = [
 ('Paso','Entrega verificable','Estado'),
 ('1','Revisar etiquetas, escenas parecidas, fuentes y permisos de las fotos, no mezclar los IDs de clase de ROD con los de Roboflow.','Derivación local creada, revisión visual/licencias pendiente'),
 ('2','Completar Hello World con imagen fácil, difícil y negativa, comparar 0,25 y 0,50 y guardar salidas/CSV.','Parcial. Notebook ejecutado y evidencias guardadas. La imagen negativa era duplicado del caso difícil y hay que sustituirla'),
 ('3','Revisar las curvas, ejemplos de aciertos y errores, y decidir una mejora guiada por validación.','Tercera ejecución evaluada y seleccionada provisionalmente a 0,25. Resultados mixtos y limitaciones documentadas'),
 ('4','Comparar YOLO con OpenCV en validación y fijar criterio de éxito antes de test.','Hecho. YOLO supera la referencia de contornos en precisión y recall clase agnósticos. El recall de YOLO sigue bajo'),
 ('5','Evaluar una sola vez en test. Registrar precisión, recall, mAP, tamaño y tipo de imágenes, falsos negativos/positivos y un acierto/fallo.','Hecho una vez. 23 imágenes, 115 objetos, P 0,453, R 0,257, mAP50 0,238 y mAP50-95 0,107. Falta guardar las salidas visuales de test y describir un error concreto de esa partición'),
 ('8','Preparar demo reproducible de imagen o vídeo, instrucciones y salida ante incertidumbre, guardar configuración, código y modelo o instrucciones de acceso sin exponer claves.','Parcial. Notebook de inferencia y evidencias iniciales disponibles. Falta validar una negativa y preparar la demo de presentación'),
 ('9','Revisar la escala RIA de la asignatura, privacidad y atribución. Actualizar presentación, vídeo de demo y defensa de los dos integrantes.','Pendiente'),
]
t_plan = add_table_after(cursor, plan, [0.55,4.9,1.2], 8.8)
cursor = add_para_after(t_plan._tbl, 'Modalidad principal propuesta: vídeo grabado, porque ya hay clips MP4 en el proyecto. El equipo debe confirmar esta elección tras revisar el contenido y los permisos de uso.')

cursor = add_para_after(cursor._p if hasattr(cursor, '_p') else t_plan._tbl, 'Seguimiento de la rúbrica', 'Heading 2')
cursor = add_para_after(cursor._p, 'La tabla registra evidencias localizadas en esta fecha. Balance provisional: 13 evidencias disponibles, 5 parciales y 2 pendientes, de 20 criterios. Los estados son de trabajo y no equivalen a una calificación oficial.')
checks = [
 ('Hello World','Se puede ejecutar.','Disponible. Cuaderno independiente ejecutado en Colab con los pesos entrenados'),
 ('Hello World','Entrega imágenes y datos de detección.','Disponible. Se guardaron seis salidas anotadas y dos CSV. Falta sustituir la imagen negativa duplicada'),
 ('Hello World','Compara los umbrales 0,25 y 0,50 en las mismas imágenes.','Disponible. Se compararon dos escenas distintas en ambos umbrales. La entrada identificada como negativa repitió el caso difícil'),
 ('Hello World','Explica un fallo real.','Disponible. El caso difícil contiene seis objetos anotados y el modelo no detectó ninguno'),
 ('Datos','Documenta procedencia y selección.','Parcial. Las 75 fotos nuevas ya están en v2, faltan licencias/atribución por fuente.'),
 ('Datos','Define clases y muestra etiquetas revisadas.','Disponible. Tres clases y revisión visual confirmada para las 30 fotos reservadas, el orden de ROD sigue siendo distinto.'),
 ('Datos','Incluye casos difíciles o negativos.','Parcial. El caso difícil está documentado y el conjunto tiene negativos anotados. La imagen negativa del Hello World debe repetirse porque duplicó el caso difícil.'),
 ('Datos','Justifica particiones y evita fugas.','Parcial. Manifiesto local reproducible, vídeos agrupados y duplicados exactos juntos, falta revisar escenas similares.'),
 ('Pruebas','Define medida de éxito.','Disponible. Se fija superar la referencia OpenCV en precisión y recall a IoU 0,50 antes de abrir test. El umbral es comparativo y no implica seguridad de uso.'),
 ('Pruebas','Compara referencia y mejora en validación.','Disponible. YOLO11n de 50 épocas con parada temprana supera la referencia de contornos en localización clase agnóstica, 49 imágenes e IoU 0,50.'),
 ('Pruebas','Muestra resultado en prueba reservada.','Disponible. Evaluación única sobre 23 imágenes y 115 objetos, métricas globales y por clase registradas.'),
 ('Pruebas','Explica un error y su consecuencia.','Disponible. Se documentan falsos negativos y cajas mal ajustadas en validación, con el riesgo de dejar obstáculos sin marcar.'),
 ('Demo y tecnología','Ejecuta el flujo en la demo.','Parcial. Se ejecutó inferencia de imagen en Colab. La demo para exposición todavía no está preparada'),
 ('Demo y tecnología','La salida sirve para una acción del proyecto.','Parcial. Se propone resaltar detecciones, la zona y el aviso no están implementados.'),
 ('Demo y tecnología','Justifica las herramientas elegidas.','Disponible. YOLO localiza mejor que el baseline OpenCV, que no reconoce la semántica. El recall de YOLO sigue limitado.'),
 ('Demo y tecnología','Verifica una decisión técnica con una prueba.','Disponible. La comparación clase agnóstica en validación usa IoU 0,50 en ambos métodos.'),
 ('Presentación','Explica problema y decisión que apoya.','Disponible. Existe una presentación breve de dos diapositivas.'),
 ('Presentación','Muestra resultados comprensibles.','Parcial. Hay métricas de validación y test en el informe. Falta actualizar las diapositivas.'),
 ('Presentación','Expone una limitación concreta.','Disponible. El informe y la presentación aclaran que el prototipo no guía ni sustituye ayudas de movilidad.'),
 ('Presentación','Ambas personas intervienen y justifican una decisión técnica.','Pendiente. La defensa oral no se ha realizado.'),
]
rubric_rows=[('Apartado','Evidencia de la rúbrica','Estado de evidencia')]+checks
rubric_table=add_table_after(cursor._p, rubric_rows, [1.15,3.65,1.85], 8.5)

# Responsible use section.
replace_p(paras[17], 'Prototipo educativo en evaluación. La muestra disponible es reducida y no representa necesariamente las calles de la localidad ni todas las condiciones reales. Los falsos negativos pueden dejar sin marcar un objeto y los falsos positivos pueden generar avisos innecesarios. Las cajas de objeto no estiman distancia ni determinan si el obstáculo está en la trayectoria. No se probará como sistema de navegación con usuarios ni se afirmará que un fotograma sin detecciones muestra un camino despejado. El proyecto no sustituye el bastón, el perro guía ni otras ayudas de movilidad. La escala RIA mencionada por la rúbrica no aparece explicada en el material entregado, la clasificación formal queda pendiente de consultar la escala de la asignatura. Antes de usar o compartir fotos y vídeos se revisarán permisos y posibles rostros o matrículas, y se conservará la atribución de cada fuente.')

# Source section with direct links and local evidence names.
source_para = paras[19]
replace_p(source_para, 'Datos externos: Zandi et al., ROD-Dataset, “Real-Time Obstacle Detection for Smartphone-Based Assistive Vision”.')
source_para.add_run(' ')
add_hyperlink(source_para, 'Ficha y descarga', 'https://huggingface.co/datasets/Abtinzandi/Obstacle-Detection-Dataset-YOLO')
source_para.add_run(', ')
add_hyperlink(source_para, 'DOI', 'https://doi.org/10.57967/hf/9144')
source_para.add_run(', ')
add_hyperlink(source_para, 'preprint', 'https://arxiv.org/abs/2611.00681')
source_para.add_run('. La documentación local indica que el paquete integrado declara licencia MIT, mientras que las colecciones incorporadas pueden conservar sus licencias originales. Revisar las licencias por imagen antes de redistribuir.')
cursor = source_para._p
cursor = add_para_after(cursor, 'Exportación Roboflow v2 adjunta: el YAML marca el dataset como privado, el ZIP no incluye pesos. Las fotos reales nuevas incorporan nombres de fuentes editoriales y turísticas, registrar licencia y atribución por fuente antes de redistribuir. No se incluyen claves API en el repositorio.', style='Normal')
para2 = D.add_paragraph(style='Normal')
para2.add_run('Método: documentación oficial de Ultralytics, ')
add_hyperlink(para2, 'YOLO11 y entrenamiento', 'https://docs.ultralytics.com/es/models/yolo11')
para2.add_run('. Evidencia local: `data/roboflow/exports/v2-local/StepSafe_v2_separacion_local.yolov11.zip`, `data/roboflow/exports/v2-local/particion_local_fotos_reales.csv`, `data/roboflow/exports/v2-local/correcciones_etiquetas.csv`, `tools/data/separar_dataset_local.py`, `docs/informe/AUDITORIA_roboflow_v2.md`, `docs/informe/REVISION_VISUAL_particion_local.md` y `notebooks/entrenamiento_yolo_stepsafe_v2.ipynb` y `docs/identidad/StepSafe_guia_identidad.docx`. La plantilla genérica anterior se conserva fuera del repositorio en `../archive/notebooks/`.')
cursor._p.addnext(para2._p)
cursor = para2._p
cursor = add_para_after(cursor, '7. Control de versiones', 'Heading 1')
cursor = add_para_after(cursor, 'Actualizar la versión, la fecha, la matriz y esta tabla cada vez que se complete un hito. Añadir resultados de test solo después de cerrar el modelo en validación.', style='Normal')
version_rows=[
 ('Versión','Fecha','Cambio'),
 ('0.1','10/12/2026','Informe inicial. Alcance, inventario de datos, limitaciones y plan según la rúbrica.'),
 ('0.2','12/12/2026','Se fija Roboflow como entorno de dataset, entrenamiento y evaluación, se reordena el plan para producir una versión completa y reproducible.'),
 ('0.3','12/12/2026','Copia YOLO limpia generada para importación a Roboflow, revisión visual, licencias, carga y entrenamiento siguen pendientes.'),
 ('0.4','12/12/2026','Auditoría del export Roboflow v1: 125 imágenes 83/34/8, orden de clases distinto, test de un clip y ausencia de negativos/métricas. Se registran 75 fotos subidas después, aún no están en el ZIP.'),
 ('0.5','12/12/2026','Auditoría de Roboflow v2: 200 imágenes 158/34/8, las 75 nuevas están solo en train. Se preparó notebook adaptado a StepSafe.'),
 ('0.6','12/12/2026','Sin más acceso a Roboflow, se crea localmente una partición derivada 128/49/23, 15 fotos nuevas quedan en validación y 15 en test. Manifiesto y script reproducibles, el ZIP original queda intacto.'),
 ('0.7','12/12/2026','El equipo revisa las etiquetas de las 15 fotos nuevas de validación y 15 de test con las cajas superpuestas, no solicita cambios. Se registra la revisión y el siguiente paso es entrenar.'),
 ('0.8','12/12/2026','Se prepara Google Colab y se comprueba el entorno. Python 3.13.18, Ultralytics 8.4.235 y GPU Tesla T4.'),
 ('0.9','12/12/2026','El ZIP de la partición local se sube a Colab y se extrae en `/content/stepsafe_v2`.'),
 ('1.0','12/12/2026','Se comprueban en Colab las clases, las rutas y el recuento 128/49/23. No faltan etiquetas y hay un negativo por partición.'),
 ('1.1','12/12/2026','Primera ejecución YOLO11n en 20 épocas. Las métricas de validación se guardaron como preliminares.'),
 ('1.2','12/12/2026','Se detecta y corrige una etiqueta vacía de validación que contenía una papelera. El equipo aprueba la caja. Se reconstruye el ZIP local. Las métricas anteriores no se usarán para elegir el modelo.'),
 ('1.3','12/12/2026','La partición corregida se sube y verifica en Colab. Recuento 128/49/23, etiquetas completas, un negativo en train y otro en test. Se repetirá el entrenamiento.'),
 ('1.4','12/12/2026','Segundo entrenamiento YOLO11n completado durante 20 épocas con datos corregidos. Validación en 49 imágenes y 239 objetos: P 0,463, R 0,253, mAP50 0,252 y mAP50-95 0,107. Test pendiente.'),
 ('1.5','12/12/2026','Se revisan curvas, matriz de confusión y lote de predicciones. Las pérdidas bajan y mAP sube, el recall sigue bajo. La matriz sin normalizar requiere cautela y queda pendiente comparar umbrales y analizar errores concretos.'),
 ('1.6','12/12/2026','Se ejecuta inferencia sobre la misma imagen de validación con confianza 0,25 y 0,50. Colab guarda los resultados en las carpetas umbral_25 y umbral_50. La revisión visual comparativa queda pendiente.'),
 ('1.7','12/12/2026','La comparación visual inicial no muestra diferencias claras entre los umbrales en la captura compartida. Falta imprimir clases, confianzas y cajas para confirmar cuántas detecciones se conservan.'),
 ('1.8','12/12/2026','La imagen 1396694631_jpg.rf.7cbec2810793501f993dcacc87388cbf.jpg tiene seis objetos anotados: una papelera, dos postes y tres señales. El modelo produjo cero detecciones a 0,25 y 0,50. Se registra como falso negativo de validación. Test sigue reservado.'),
 ('1.9','12/12/2026','La imagen 146433331-400x300_jpg.rf.5c024b268547e4dc777869d1a51af6d2.jpg contiene dos señales y una papelera. A 0,25 aparecen una papelera y tres postes con confianza entre 0,288 y 0,435, sin coincidencia con las etiquetas. A 0,50 no aparecen detecciones. Se documenta como error de clase y falsos positivos.'),
 ('2.0','12/12/2026','En el fotograma validado 20261209_111421_frame_1_jpg.rf.84c178a9ff37a22acf2416fb0be3b8b1.jpg, con una papelera y tres postes anotados, YOLO predice una señal y un poste en los bordes con confianza 0,429 y 0,258. No coinciden con las cajas reales. A 0,50 no hay detecciones. Se registran cuatro objetos omitidos y dos falsas detecciones.'),
 ('2.1','12/12/2026','Decisión de mejora: tercera ejecución desde pesos preentrenados YOLO11n, mismos datos, tamaño 640 y batch 8, máximo 50 épocas y paciencia de parada temprana 15. Se cambia la duración del entrenamiento y se conserva test sin usar.'),
 ('2.2','12/12/2026','Tercera ejecución completada en 39 épocas, mejor época 24. Validación: P 0,387, R 0,272, mAP50 0,246 y mAP50-95 0,114. Mejora recall y mAP50-95 frente a la referencia, bajan precisión y mAP50. Balance mixto. Test pendiente.'),
 ('2.3','12/12/2026','Se revisan curvas, matriz de confusión y lote visual de la tercera ejecución. La matriz refleja confusiones entre poste y senal, objetos en fondo y numerosos recuentos brutos de predicciones no emparejadas. Se deben repetir ejemplos de fallo con el nuevo best.pt.'),
 ('2.4','12/12/2026','En la imagen 20261209_112040_frame_2_jpg.rf.7b9747d41ef4d00cafbed5ce815397f1.jpg hay tres señales y tres postes anotados. A 0,25 se cuentan tres aciertos por IoU y clase, dos falsas detecciones y tres objetos omitidos. A 0,50 queda un acierto y una detección duplicada. El umbral alto elimina dos aciertos de confianza menor.'),
 ('2.5','12/12/2026','La tercera ejecución repite cero detecciones a 0,25 y 0,50 en la imagen 1396694631_jpg.rf.7cbec2810793501f993dcacc87388cbf.jpg, igual que la referencia de 20 épocas. El falso negativo de seis objetos no se corrigió al prolongar el entrenamiento.'),
 ('2.6','12/12/2026','En 146433331-400x300_jpg.rf.5c024b268547e4dc777869d1a51af6d2.jpg, con dos señales y una papelera anotadas, la tercera ejecución produce cero detecciones a ambos umbrales. La referencia daba cuatro cajas erróneas a 0,25. El nuevo modelo reduce falsas detecciones en esta escena, pero sigue omitiendo los tres objetos.'),
 ('2.7','12/12/2026','En 20261209_111421_frame_1_jpg.rf.84c178a9ff37a22acf2416fb0be3b8b1.jpg, con una papelera y tres postes anotados, la tercera ejecución predice una papelera a 0,316 y un poste a 0,263 con umbral 0,25. A 0,50 no detecta nada. Falta comparar las coordenadas con las etiquetas para determinar aciertos.'),
 ('2.8','12/12/2026','La caja de papelera alcanza IoU 0,757 y es un acierto. La caja de poste llega a IoU 0,263 como máximo, por lo que no es un acierto al evaluar con IoU 0,50. El nuevo modelo recupera la papelera respecto a la referencia, pero omite los tres postes.'),
 ('2.9','12/12/2026','Se selecciona provisionalmente la tercera ejecución con confianza 0,25 para la comparación final porque conserva más detecciones correctas en los ejemplos revisados. La elección es experimental, el recall sigue bajo y la comparación OpenCV sigue pendiente. Test reservado.'),
 ('3.0','12/12/2026','Se incorpora al notebook una referencia clásica de OpenCV con Canny, cierre morfológico y contornos externos. Se comparará con YOLO en las 49 imágenes de validación, localización clase agnóstica e IoU mínimo 0,50. El test no se usa para ajustar la referencia.'),
 ('3.1','12/12/2026','Comparación ejecutada en validación. OpenCV: TP 0, FP 1216, FN 239, P 0,000 y R 0,000. YOLO11n a 0,25: TP 48, FP 47, FN 191, P 0,505 y R 0,201. YOLO supera el baseline en ambas métricas, aunque el recall sigue bajo. Test reservado para una única evaluación.'),
 ('3.2','12/12/2026','Se incorpora índice navegable con enlaces internos y numeración automática en el pie de página.'),
 ('3.3','12/12/2026','Se fuerza el inicio de cada sección principal en una página nueva para que la estructura paginada sea visible en los editores de documentos.'),
 ('3.4','12/12/2026','Se registra la evaluación única de test en 23 imágenes y 115 objetos con resultados globales y por clase. Se actualiza el seguimiento de la rúbrica.'),
 ('3.5','12/12/2026','Se adapta el informe a página A4 con flujo continuo y se rehace el número de página como campo dinámico compatible.'),
 ('3.6','12/12/2026','Se ajustan las tablas al ancho imprimible A4 y se alinea el pie a la derecha. Se marca el campo PAGE para recalcularse al abrir.'),
 ('3.7','12/12/2026','Se revisa el documento renderizado en LibreOffice. Se separan las tablas de validación y test para que cada una repita su encabezado correcto.'),
 ('3.8','12/12/2026','Se divide el historial de versiones para repetir los títulos de columna en cada continuación de página.'),
 ('3.9','12/12/2026','Se ajusta el corte del historial para que las tablas de continuación comiencen con bloques completos y encabezados propios.'),
 ('4.0','12/12/2026','Se ejecuta el cuaderno independiente Hello World. En validación la papelera correcta se mantiene a 0,25 y 0,50, aparecen dos falsas detecciones a 0,25 y se documenta un caso difícil con seis objetos omitidos. La imagen negativa se duplicó por error y queda pendiente repetirla.')
]
version_widths = [0.85,1.15,4.65]
t_versions = add_table_after(cursor._p, version_rows[:20], version_widths, 9.0)
version_gap = add_para_after(t_versions._tbl, '')
version_gap.paragraph_format.keep_with_next = True
t_versions_cont = add_table_after(version_gap._p, [version_rows[0]] + version_rows[20:33], version_widths, 9.0)
version_gap_2 = add_para_after(t_versions_cont._tbl, '')
version_gap_2.paragraph_format.keep_with_next = True
t_versions_end = add_table_after(version_gap_2._p, [version_rows[0]] + version_rows[33:], version_widths, 9.0)

# Brand-consistent styles for all newly inserted second-level headings.
for p in D.paragraphs:
    if p.style and p.style.name == 'Heading 2':
        for r in p.runs:
            r.font.name = 'Arial'
            r.font.color.rgb = RGBColor.from_string('087E83')

# Add a static, deterministic contents index with internal hyperlinks.
# Bookmarks target every report heading except the index itself.
headings = [p for p in D.paragraphs if p.style and p.style.name in ('Heading 1', 'Heading 2')]
existing_ids = [int(x) for x in D._element.xpath('.//w:bookmarkStart/@w:id') if str(x).isdigit()]
bookmark_id = max(existing_ids, default=0) + 1
targets = []
for number, heading in enumerate(headings, start=1):
    name = f'StepSafeSeccion{number:02d}'
    start = OxmlElement('w:bookmarkStart')
    start.set(qn('w:id'), str(bookmark_id))
    start.set(qn('w:name'), name)
    end = OxmlElement('w:bookmarkEnd')
    end.set(qn('w:id'), str(bookmark_id))
    heading._p.insert(0, start)
    heading._p.append(end)
    targets.append((name, heading.text, heading.style.name))
    bookmark_id += 1

def add_internal_link(paragraph, label, bookmark):
    hyperlink = OxmlElement('w:hyperlink')
    hyperlink.set(qn('w:anchor'), bookmark)
    run = OxmlElement('w:r')
    props = OxmlElement('w:rPr')
    color = OxmlElement('w:color')
    color.set(qn('w:val'), '087E83')
    props.append(color)
    underline = OxmlElement('w:u')
    underline.set(qn('w:val'), 'single')
    props.append(underline)
    run.append(props)
    text = OxmlElement('w:t')
    text.text = label
    run.append(text)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)

index_cursor = paras[5]._p
index_title = add_para_after(index_cursor, 'Índice', 'Heading 1')
index_title.paragraph_format.keep_with_next = True
index_cursor = index_title._p
for name, label, style_name in targets:
    entry = D.add_paragraph()
    entry.paragraph_format.left_indent = Inches(0.28 if style_name == 'Heading 2' else 0)
    entry.paragraph_format.space_after = Pt(3)
    entry.paragraph_format.keep_together = True
    add_internal_link(entry, label, name)
    for run in entry.runs:
        run.font.name = 'Arial'
        run.font.size = Pt(9.5)
    index_cursor.addnext(entry._p)
    index_cursor = entry._p
pagebreak = D.add_paragraph()
pagebreak.add_run().add_break(WD_BREAK.PAGE)
index_cursor.addnext(pagebreak._p)

# Keep the branded footer and add a right-aligned live PAGE field.
footer = D.sections[0].footer.paragraphs[0]
replace_p(footer, 'Equipo StepSafe, informe vivo, versión 4.0     Página ')
footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
field_begin = OxmlElement('w:r')
field_begin_char = OxmlElement('w:fldChar')
field_begin_char.set(qn('w:fldCharType'), 'begin')
field_begin_char.set(qn('w:dirty'), 'true')
field_begin.append(field_begin_char)
footer._p.append(field_begin)
field_instruction = OxmlElement('w:r')
instruction_text = OxmlElement('w:instrText')
instruction_text.set(qn('xml:space'), 'preserve')
instruction_text.text = ' PAGE '
field_instruction.append(instruction_text)
footer._p.append(field_instruction)
field_separator = OxmlElement('w:r')
field_separator_char = OxmlElement('w:fldChar')
field_separator_char.set(qn('w:fldCharType'), 'separate')
field_separator.append(field_separator_char)
footer._p.append(field_separator)
field_result = OxmlElement('w:r')
field_text = OxmlElement('w:t')
field_text.text = '1'
field_result.append(field_text)
footer._p.append(field_result)
field_end = OxmlElement('w:r')
field_end_char = OxmlElement('w:fldChar')
field_end_char.set(qn('w:fldCharType'), 'end')
field_end.append(field_end_char)
footer._p.append(field_end)
for run in footer.runs:
    run.font.name = 'Arial'
    run.font.size = Pt(8)
    run.font.color.rgb = RGBColor.from_string('274652')

D.core_properties.title = 'StepSafe: detección de obstáculos fijos en aceras'
D.core_properties.subject = 'Informe vivo del proyecto YOLO y seguimiento de la rúbrica'
# Ask compatible word processors to refresh PAGE fields when the document opens.
settings = D.settings.element
update_fields = settings.find(qn('w:updateFields'))
if update_fields is None:
    update_fields = OxmlElement('w:updateFields')
    settings.append(update_fields)
update_fields.set(qn('w:val'), 'true')
D.save(str(tmp))

# Preserve every untouched package part byte for byte, only the main document and
# its relationship list change for report text and direct source hyperlinks.
changed = {'word/document.xml','word/_rels/document.xml.rels','word/footer1.xml','word/settings.xml','docProps/core.xml','[Content_Types].xml'}
with ZipFile(reference,'r') as zin, ZipFile(tmp,'r') as ztmp, ZipFile(package_tmp,'w',ZIP_DEFLATED) as zout:
    temp_names=set(ztmp.namelist())
    media_parts={n for n in temp_names-set(zin.namelist()) if n.startswith('word/media/')}
    if len(media_parts)!=1:
        raise RuntimeError(f'Expected the supplied corporate isotipo only, found: {media_parts}')
    for item in zin.infolist():
        data=ztmp.read(item.filename) if item.filename in changed and item.filename in temp_names else zin.read(item.filename)
        zout.writestr(item,data)
    for name in sorted(media_parts):
        zout.writestr(name,ztmp.read(name),compress_type=ZIP_DEFLATED)
shutil.move(package_tmp,final)

# Structural and content checks on the final editable document.
F=Document(str(final))
text_all='\n'.join(p.text for p in F.paragraphs)
for table in F.tables:
    text_all += '\n' + '\n'.join(' | '.join(c.text for c in row.cells) for row in table.rows)
for forbidden in ('[Título del informe o entrega]','[—]','[Objetivo, método','[Anota las fuentes'):
    if forbidden in text_all:
        raise RuntimeError('Unresolved template placeholder: '+forbidden)
if len(F.sections)!=1 or len(F.tables)<4 or len(F.inline_shapes)!=1:
    raise RuntimeError('Unexpected final structure')
rels=ZipFile(final).read('word/_rels/document.xml.rels').decode('utf-8')
if rels.count('TargetMode="External"') < 3:
    raise RuntimeError('Expected source hyperlinks were not saved')
with ZipFile(reference,'r') as a, ZipFile(final,'r') as b:
    diffs=[]
    for name in a.namelist():
        if name not in changed and a.read(name)!=b.read(name): diffs.append(name)
if diffs:
    raise RuntimeError('Unexpected modified package parts: '+', '.join(diffs))
if hashlib.sha256(template_original.read_bytes()).hexdigest()!=expected_sha:
    raise RuntimeError('Original model template changed')
print('CREATED',final)
print('paragraphs',len(F.paragraphs),'tables',len(F.tables),'sections',len(F.sections),'external_links',rels.count('TargetMode="External"'))
print('preserved_original_parts_except_document_footer_relationships_content_types_and_metadata',True)
print('final_bytes',final.stat().st_size)

