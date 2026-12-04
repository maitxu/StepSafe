# Dataset de obstáculos visuales

Carpeta de datos para el proyecto YOLO de detección de obstáculos en aceras.

## Qué incluye

- `descargar_muestra.py`: descarga una muestra anotada de postes, señales de tráfico y papeleras.
- `data.yaml`: configuración para Ultralytics YOLO.
- `FUENTES_Y_LICENCIA.md`: procedencia, atribución y notas de uso.
- `muestra_manifest.csv`: lista de imágenes seleccionadas, partición, clases de origen y fuente.
- `train/`, `valid/`, `test/`: carpetas que se rellenan al ejecutar el descargador.

La muestra ya está descargada: **159 imágenes y sus etiquetas** (93 entrenamiento, 33 validación y 33 prueba), aproximadamente 13 MB. El descargador obtiene solo una muestra de la fuente y guarda las etiquetas en formato YOLO.

## Descargar las imágenes

Desde PowerShell, en esta carpeta, ejecutad:

```powershell
python .\descargar_muestra.py
```

El script usa únicamente la biblioteca estándar de Python. Necesita conexión a Internet para repetir o completar la descarga. Elige hasta 30 imágenes por clase para entrenamiento, 10 por clase para validación y 10 por clase para prueba, más algunas imágenes negativas. No descarga el dataset completo.

Las clases del dataset de origen se convierten así:

| ID YOLO del proyecto | Clase | Clase original |
|---:|---|---|
| 0 | poste | Electrical Pole |
| 1 | señal | Traffic sign |
| 2 | papelera | Dustbin |

## Estructura resultante

```text
dataset_obstaculos_visuales/
  data.yaml
  train/images/  train/labels/
  valid/images/  valid/labels/
  test/images/   test/labels/
```

Los ficheros de etiquetas usan el formato YOLO: `clase x_centro y_centro ancho alto`, con coordenadas normalizadas entre 0 y 1.

## Ejecutar una prueba rápida

Desde la raíz del proyecto, instalad Ultralytics si aún no está instalado:

```powershell
python -m pip install ultralytics
```

Para entrenar una primera versión pequeña:

```powershell
yolo detect train model=yolov8n.pt data=dataset_obstaculos_visuales/data.yaml epochs=20 imgsz=640
```

Ultralytics guardará el mejor modelo bajo `runs/detect/train/weights/best.pt`. Evaluadlo una sola vez en la partición reservada:

```powershell
yolo detect val model=runs/detect/train/weights/best.pt data=dataset_obstaculos_visuales/data.yaml split=test
```

Para mostrar una foto anotada:

```powershell
yolo detect predict model=runs/detect/train/weights/best.pt source=dataset_obstaculos_visuales/test/images
```

La muestra es pequeña; tomad el entrenamiento como prototipo para la asignatura, no como detector listo para uso real.

## Alcance de la muestra

La muestra sirve para probar el flujo, hacer una demo y comparar resultados iniciales. No la presentéis como un conjunto representativo de las calles de vuestra ciudad: procede de varias fuentes y lugares. Indicad esta limitación en el informe y conservad `test` separado de las decisiones que toméis durante el ajuste.

El descargador selecciona por clase dentro de cada partición publicada por el conjunto de origen. No mezcla las particiones. Revisad en Trello que la tarjeta de datos incluya la fuente y esta limitación.
