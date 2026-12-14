# Auditoría de Roboflow v2

**Exportada:** 12/12/2026, 17:33 GMT, según el README del ZIP.  
**ZIP:** `data/roboflow/exports/v2/StepSafe_desde_cero_v2_75_fotos_reales.yolov11.zip`  
**Licencia indicada en el YAML:** `Private`.

SHA-256 del ZIP: `D13E4C865C94AF5A3D4864CF54EBFAC148FDA7378EEBD0042F7BE0D98DFDB5F8`.

## Recuento y etiquetas

| Partición | Imágenes | Cajas por clase (IDs del YAML) | Etiquetas vacías |
|---|---:|---|---:|
| Train | 158 | papelera 140, poste 307, senal 156 | 3 |
| Validación | 34 | papelera 26, poste 59, senal 29 | 0 |
| Test | 8 | papelera 10, poste 12, senal 19 | 0 |
| **Total** | **200** | **papelera 176, poste 378, senal 204** | **3** |

No faltan archivos de etiqueta para imágenes y no se detectaron líneas YOLO mal formadas. Esta comprobación estructural no sustituye la inspección visual de las cajas.

## Comparación con Roboflow v1

- v1: 125 imágenes, 83/34/8.
- v2: 200 imágenes, 158/34/8.
- Los 75 nombres de imagen añadidos entre v1 y v2 aparecen todos en `train`, validación y test no cambiaron.
- Las nuevas imágenes suman 75 fotos, 3 negativas (etiquetas vacías) y 435 cajas: 64 papelera, 261 poste y 110 senal.
- En consecuencia, la v2 incorpora fotos reales para entrenar, pero su validación/test no mide todavía el desempeño sobre esas nuevas fotos.

## Origen, clases y particiones

- El YAML fija el orden `0 papelera`, `1 poste`, `2 senal`. La copia local anterior usa `0 poste`, `1 señal`, `2 papelera`, no combinar etiquetas sin remapear.
- Los 42 fotogramas de vídeo están agrupados: 34 de seis clips en validación y 8 de otro clip en test. Ningún clip aparece en más de una partición.
- Test consta de 8 fotogramas de un solo vídeo, por lo que su resultado será preliminar y poco representativo.
- En el ZIP original, las 75 imágenes nuevas están solo en train. Varias conservan en el nombre referencias a medios, webs turísticas o lugares, registrar la fuente y revisar derechos/atribuciones antes de publicar o redistribuir.
- El `data.yaml` del ZIP usa `../train/images`, `../valid/images` y `../test/images`. Como las carpetas están al mismo nivel que el YAML, el notebook StepSafe genera una configuración corregida con `path` explícito antes de entrenar.
- El ZIP no contiene pesos de modelo ni resultados de entrenamiento.

## Notebook recibido

`../archive/notebooks/entrenamiento_yolo_roboflow_original.ipynb` es una plantilla genérica de Roboflow. Descarga otro proyecto (`liangdianzhong/-qvdww`), solicita una clave API de Roboflow, instala una versión antigua fijada de Ultralytics e incluye pasos para desplegar/subir pesos. No se debe ejecutar sin adaptar. La copia `notebooks/entrenamiento_yolo_stepsafe_v2.ipynb` usa el ZIP StepSafe local y no pide una clave API ni realiza despliegues. Se preparó para Colab, pero aún no se ha ejecutado.

## Rúbrica, estado provisional

Datos: parcial, porque ya hay tres clases, cajas y splits, faltan revisión visual, licencias y validación/test con fotos reales nuevas. Entrenamiento, métricas y comparación de modelos: pendientes. La primera evaluación final deberá usar un test reservado y suficientemente variado, la v2 actual tiene solo ocho fotogramas de un clip.


## Separación local sin Roboflow (12/12/2026)

La exportación original no se modificó. Como ya no se dispone de acceso adicional a Roboflow, se creó `data/roboflow/exports/v2-local/StepSafe_v2_separacion_local.yolov11.zip` y el manifiesto reproducible `data/roboflow/exports/v2-local/particion_local_fotos_reales.csv`. Se identificaron las 75 fotos añadidas comparando los nombres de train de la v1 y la v2 archivadas.

- De las fotos nuevas, 45 permanecen en train, 15 se reservan para validación y 15 para test. Los totales del conjunto son 128/49/23.
- El manifiesto de partición parte de un negativo original en cada conjunto. En la derivación local se añadió una etiqueta de clase 0 a una imagen de validación que contenía papeleras. La derivación actual queda con un negativo en train, ninguno en validación y uno en test. No faltan ficheros de etiqueta y se conserva el orden de clase de Roboflow.
- Se encontraron dos archivos con contenido idéntico, se mantuvieron juntos en train. La comprobación no detecta escenas solo parecidas: hay que revisar visualmente los grupos y las etiquetas.
- El test contiene 15 fotos añadidas y 8 fotogramas del mismo vídeo. Es una evaluación inicial, pequeña y heterogénea, no permite afirmar seguridad ni generalización amplia.
- `tools/data/separar_dataset_local.py` reproduce el ZIP derivado usando el ZIP original, el manifiesto y `correcciones_etiquetas.csv`. El notebook de Colab usa la derivación corregida.

- **Revisión manual posterior:** el equipo inspeccionó las 15 fotos nuevas de validación y 15 de test con las cajas superpuestas. Al ver el primer modelo, identificó un módulo de papeleras en una imagen que tenía etiqueta vacía. El equipo aprobó la clase y la caja local. La comprobación de licencias por imagen y una búsqueda exhaustiva de escenas casi duplicadas siguen pendientes. Las métricas anteriores a esa corrección son preliminares y no se usarán como resultado final.
