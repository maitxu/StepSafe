# Muestra fuente de ROD-Dataset

Esta carpeta conserva la muestra local de ROD y sus archivos originales. Tiene 159 imágenes en el manifiesto: 93 train, 33 validación y 33 test; incluye 9 escenas negativas y 195 cajas.

## Estructura y rutas

Las imágenes de entrenamiento originales están en `entrenamiento/`; sus etiquetas están en `train/labels/`. El `data.yaml` original espera `train/images`, por lo que no se debe usar directamente para entrenar.

Para preparar una copia con la estructura YOLO esperada, desde la raíz del proyecto ejecuta:

```powershell
python tools/data/preparar_exportacion_roboflow.py
```

El script crea `data/procesados/rod_159_roboflow_ready/` y no modifica esta carpeta fuente. Si ya existe la carpeta de salida, revisa su contenido antes de regenerarla.

También se puede volver a descargar la muestra con:

```powershell
python data/fuentes/rod/descargar_muestra.py
```

## Clases

| ID YOLO | Clase | Clase en la fuente |
|---:|---|---|
| 0 | poste | Electrical Pole |
| 1 | señal | Traffic sign |
| 2 | papelera | Dustbin |

Consulta `FUENTES_Y_LICENCIA.md` y `muestra_manifest.csv` para procedencia y atribución. Las imágenes agregadas desde colecciones de terceros pueden tener condiciones distintas.

La carpeta `fotografias_reales_85/` es un subconjunto derivado de ROD, no una fuente independiente. `data/fuentes/fotos_reales_donostialdea/` es otra colección y contiene actualmente 5 imágenes sin etiquetas YOLO; no equivale a las 75 fotos del export Roboflow v2.

Para el primer entrenamiento didáctico actual se utiliza la exportación privada v2 indicada en el README del repositorio. Mantén el test reservado y no presentes esta muestra pequeña como representativa de todas las calles.
