"""Create a Spanish, Colab-ready teaching notebook for the StepSafe v2 export."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUTPUT = ROOT / "notebooks" / "entrenamiento_yolo_stepsafe_v2.ipynb"


def md(source: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": source.splitlines(keepends=True)}


def code(source: str) -> dict:
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": source.splitlines(keepends=True),
    }


cells = [
    md("""# StepSafe · Entrenamiento local de YOLO11 con Roboflow v2

Este cuaderno usa el ZIP descargado de Roboflow. Está pensado para ejecutarse en **Google Colab**, no necesita una clave API de Roboflow porque el conjunto ya viene descargado.

## Qué vamos a hacer

1. Preparar el entorno y cargar la partición local derivada de la exportación v2.
2. Leer clases y particiones y corregir las rutas del `data.yaml` para Colab.
3. Ajustar un YOLO11n preentrenado usando train y validación.
4. Ver las métricas y comparar confianza 0,25 y 0,50 en una imagen de validación.
5. Comparar un método clásico de OpenCV con YOLO sobre validación.
6. Evaluar test una sola vez cuando el modelo y los ajustes ya estén decididos.

**Partición local derivada de v2:** 200 imágenes (128 train, 49 validación y 23 test). De las 75 fotos añadidas, 45 quedan en train, 15 en validación y 15 en test. Test incluye además 8 fotogramas de un solo vídeo. Las copias exactas se mantienen en la misma partición y hay un negativo en train y otro en test. La foto que estaba vacía en validación ya tiene una caja aprobada para el módulo de contenedores. Esta separación mejora la evaluación con fotos nuevas, pero el test sigue siendo pequeño, hay que revisar las escenas y procedencias antes de interpretar el resultado. La exportación original de Roboflow permanece intacta.

> Es un prototipo educativo. No debe usarse para guiar a una persona ni para afirmar que un camino está libre.
"""),
    md("## 1. Instalar las herramientas\n\nUltralytics proporciona el modelo YOLO y el ciclo de entrenamiento. En Colab, esta celda instala el paquete en el entorno temporal de la sesión."),
    code("%pip -q install ultralytics\n"),
    md("## 2. Comprobar si Colab ofrece GPU\n\nLa GPU acelera el entrenamiento. Si el entorno no tiene GPU, el cuaderno puede usar CPU, pero tardará más."),
    code("""import sys
import torch
import ultralytics

DEVICE = 0 if torch.cuda.is_available() else "cpu"
print("Python:", sys.version.split()[0])
print("Ultralytics:", ultralytics.__version__)
print("Dispositivo de entrenamiento:", "GPU" if DEVICE == 0 else "CPU (más lento)")
if torch.cuda.is_available():
    print("GPU:", torch.cuda.get_device_name(0))
"""),
    md("## 3. Subir y extraer la partición local\n\nAl ejecutar esta celda, selecciona `StepSafe_v2_separacion_local.yolov11.zip`. Es una copia derivada del ZIP v2: la exportación original no se modifica. La validación de rutas evita extraer archivos fuera de la carpeta del dataset."),
    code("""from google.colab import files
from pathlib import Path, PurePosixPath
import hashlib
import zipfile

uploaded = files.upload()
zip_names = [name for name in uploaded if name.lower().endswith(".zip")]
if len(zip_names) != 1:
    raise ValueError("Sube exactamente un ZIP: la partición local StepSafe v2")

ZIP_PATH = Path(zip_names[0])
DATA_DIR = Path("/content/stepsafe_v2_corregido").resolve()
if DATA_DIR.exists():
    raise FileExistsError("Ya existe /content/stepsafe_v2_corregido. Reinicia el entorno de ejecución o elige una carpeta vacía distinta antes de extraer.")
DATA_DIR.mkdir(parents=True)

seen = set()
yaml_digest = None
with zipfile.ZipFile(ZIP_PATH) as archive:
    if archive.testzip() is not None:
        raise ValueError("El ZIP está dañado")
    for info in archive.infolist():
        member = PurePosixPath(info.filename)
        if member.is_absolute() or ".." in member.parts:
            raise ValueError(f"Ruta no permitida dentro del ZIP: {info.filename}")
        if info.filename == "data.yaml":
            digest = hashlib.sha256(archive.read(info)).digest()
            if yaml_digest is not None:
                if digest != yaml_digest:
                    raise ValueError("Las copias de data.yaml no coinciden")
                continue
            yaml_digest = digest
        elif info.filename in seen:
            raise ValueError(f"Archivo duplicado inesperado en el ZIP: {info.filename}")
        seen.add(info.filename)
        archive.extract(info, DATA_DIR)

print("Datos preparados en:", DATA_DIR)
"""),
    md("## 4. Revisar clases y corregir las rutas\n\nEl `data.yaml` está junto a las carpetas `train`, `valid` y `test`, aquí creamos una configuración explícita para Colab. El orden de clases importa: el ID 0 es papelera, el 1 poste y el 2 senal."),
    code("""import yaml

RAW_YAML = DATA_DIR / "data.yaml"
raw_config = yaml.safe_load(RAW_YAML.read_text(encoding="utf-8"))
class_names = raw_config["names"]
if isinstance(class_names, dict):
    class_names = [class_names[i] if i in class_names else class_names[str(i)] for i in range(len(class_names))]
expected_names = ["papelera", "poste", "senal"]
if list(class_names) != expected_names:
    raise ValueError(f"El orden de clases no coincide con lo auditado: {class_names}")

DATA_YAML = DATA_DIR / "data_stepsafe.yaml"
fixed_config = {
    "path": str(DATA_DIR),
    "train": "train/images",
    "val": "valid/images",
    "test": "test/images",
    "names": {i: name for i, name in enumerate(class_names)},
}
DATA_YAML.write_text(yaml.safe_dump(fixed_config, allow_unicode=True, sort_keys=False), encoding="utf-8")
print(DATA_YAML.read_text(encoding="utf-8"))
"""),
    md("## 5. Comprobar que imágenes y etiquetas están presentes\n\nUna etiqueta YOLO vacía representa una imagen sin objetos de nuestras clases. En el ZIP corregido hay un negativo en train, ninguno en validación y uno en test. La etiqueta de validación que estaba vacía ahora incluye la papelera visible."),
    code("""from collections import Counter

for split in ("train", "valid", "test"):
    image_dir = DATA_DIR / split / "images"
    label_dir = DATA_DIR / split / "labels"
    images = [p for p in image_dir.iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png"}]
    labels = list(label_dir.glob("*.txt"))
    missing = [p.name for p in images if not (label_dir / f"{p.stem}.txt").is_file()]
    empty = sum(not p.read_text(encoding="utf-8").strip() for p in labels)
    print(f"{split}: {len(images)} imágenes, {len(labels)} etiquetas, {empty} etiquetas vacías, {len(missing)} sin etiqueta")
    if missing:
        raise ValueError(f"Faltan etiquetas en {split}: {missing[:5]}")
"""),
    md("""## 6. Entrenar una versión mejorada

`yolo11n.pt` significa YOLO11 en tamaño nano, con pesos preentrenados. El modelo ya aprendió características visuales generales, el entrenamiento las ajusta a nuestras tres clases. `epochs` son pasadas por los datos de entrenamiento, `imgsz` es el tamaño de entrada. En cada época también se calcula validación.

La primera ejecución de referencia usó 20 épocas y mostró pérdidas aún descendentes, mAP bajo y varios objetos omitidos. En esta tercera ejecución ampliaremos el máximo a 50 épocas y usaremos parada temprana con paciencia 15. Mantenemos el mismo modelo preentrenado, datos, tamaño de imagen y batch para comprobar el efecto de entrenar más tiempo. No reanudamos desde `best.pt`, así la comparación parte otra vez de los mismos pesos preentrenados. Si el entorno se queda sin memoria, baja `batch` a 4 (o a 2). No uses el conjunto test para cambiar estos valores."""),
    code("""from ultralytics import YOLO

EPOCHS = 50
PATIENCE = 15
BATCH = 8 if torch.cuda.is_available() else 4
RUN_DIR = Path("/content/stepsafe_runs")
from datetime import datetime
RUN_NAME = "stepsafe_v2_local_corregido_yolo11n_50ep_" + datetime.now().strftime("%Y%m%d_%H%M%S")

model = YOLO("yolo11n.pt")  # pesos preentrenados
train_results = model.train(
    data=str(DATA_YAML),
    epochs=EPOCHS,
    patience=PATIENCE,
    imgsz=640,
    batch=BATCH,
    device=DEVICE,
    workers=2,
    project=str(RUN_DIR),
    name=RUN_NAME,
    plots=True,
)

BEST = RUN_DIR / RUN_NAME / "weights" / "best.pt"
LAST = RUN_DIR / RUN_NAME / "weights" / "last.pt"
print("Mejores pesos según validación:", BEST)
print("Pesos de la última época:", LAST)
print("Máximo de épocas:", EPOCHS, "| paciencia de parada temprana:", PATIENCE)
"""),
    md("## 7. Leer los resultados del entrenamiento\n\n`best.pt` es el modelo que tuvo el mejor resultado de validación durante el entrenamiento. `results.csv` guarda una fila por época, `results.png` resume cómo evolucionaron las pérdidas y métricas. La matriz de confusión ayuda a ver qué clases se confunden. Revisemos las figuras y anotemos un ejemplo correcto y un error real."),
    code("""from IPython.display import Image, display

for filename in ("results.png", "confusion_matrix.png", "val_batch0_pred.jpg"):
    path = RUN_DIR / RUN_NAME / filename
    if path.exists():
        print(filename)
        display(Image(filename=str(path), width=700))
"""),
    md("## 8. Comparar 0,25 y 0,50 en la misma imagen de validación\n\nEl umbral de confianza decide qué detecciones mostramos. Con 0,50 se suelen mostrar menos cajas, no significa automáticamente que el modelo sea mejor. Comparamos sobre **validación**, no sobre test."),
    code("""valid_images = sorted((DATA_DIR / "valid" / "images").glob("*.jpg"))
if not valid_images:
    raise FileNotFoundError("No hay imágenes JPG en validación")
sample_image = valid_images[0]
best_model = YOLO(str(BEST))
print("Imagen usada en ambas pruebas:", sample_image.name)

for threshold in (0.25, 0.50):
    best_model.predict(
        source=str(sample_image),
        conf=threshold,
        save=True,
        project=str(RUN_DIR),
        name=f"umbral_{int(threshold * 100)}",
        exist_ok=True,
    )
"""),
    md("""## 9. Comparar YOLO con una referencia clásica de OpenCV

La referencia clásica encuentra contornos a partir de bordes y propone cajas geométricas. No aprende las clases y no puede decir si un contorno es una papelera, un poste o una señal. Para que la comparación sea justa, medimos solo localización de objetos en las mismas 49 imágenes de validación, sin exigir que coincida la clase. Consideramos acierto una caja con IoU de al menos 0,50. YOLO usa el umbral de confianza elegido de 0,25. La referencia OpenCV es una heurística sencilla, no un sistema listo para uso real.

Los parámetros de bordes, tamaño y supresión de cajas quedan fijos para esta prueba. No se usa el conjunto test para ajustarlos."""),
    code("""import cv2
import numpy as np
import csv

CLASS_NAMES = {0: "papelera", 1: "poste", 2: "senal"}
IOU_MATCH = 0.50
YOLO_CONF = 0.25

def box_iou(a, b):
    x1 = max(a[0], b[0])
    y1 = max(a[1], b[1])
    x2 = min(a[2], b[2])
    y2 = min(a[3], b[3])
    intersection = max(0, x2 - x1) * max(0, y2 - y1)
    area_a = max(0, a[2] - a[0]) * max(0, a[3] - a[1])
    area_b = max(0, b[2] - b[0]) * max(0, b[3] - b[1])
    union = area_a + area_b - intersection
    return intersection / union if union else 0.0

def opencv_contour_boxes(image_path):
    image = cv2.imread(str(image_path))
    if image is None:
        raise FileNotFoundError(image_path)
    height, width = image.shape[:2]
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blurred, 50, 150)
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
    joined_edges = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel, iterations=2)
    contours, _ = cv2.findContours(joined_edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    min_area = max(64, int(width * height * 0.0001))
    max_area = int(width * height * 0.15)
    candidates = []
    for contour in contours:
        x, y, box_width, box_height = cv2.boundingRect(contour)
        area = box_width * box_height
        aspect = box_width / max(box_height, 1)
        if area < min_area or area > max_area or not 0.08 <= aspect <= 8.0:
            continue
        candidates.append([x, y, x + box_width, y + box_height, float(area)])

    candidates.sort(key=lambda box: box[4], reverse=True)
    selected = []
    while candidates and len(selected) < 30:
        current = candidates.pop(0)
        selected.append(current)
        candidates = [box for box in candidates if box_iou(current, box) < 0.30]
    return selected

def read_ground_truth(label_path, width, height):
    boxes = []
    for line in label_path.read_text(encoding="utf-8").splitlines():
        values = line.split()
        if len(values) != 5:
            continue
        _, xc, yc, box_width, box_height = map(float, values)
        boxes.append([
            (xc - box_width / 2) * width,
            (yc - box_height / 2) * height,
            (xc + box_width / 2) * width,
            (yc + box_height / 2) * height,
        ])
    return boxes

def count_matches(predictions, ground_truth):
    matched = set()
    true_positives = 0
    for prediction in sorted(predictions, key=lambda box: box[4], reverse=True):
        choices = [
            (box_iou(prediction, truth), index)
            for index, truth in enumerate(ground_truth)
            if index not in matched
        ]
        best_iou, best_index = max(choices, default=(0.0, None))
        if best_index is not None and best_iou >= IOU_MATCH:
            matched.add(best_index)
            true_positives += 1
    false_positives = len(predictions) - true_positives
    false_negatives = len(ground_truth) - true_positives
    return true_positives, false_positives, false_negatives

totals = {
    "opencv": {"tp": 0, "fp": 0, "fn": 0},
    "yolo": {"tp": 0, "fp": 0, "fn": 0},
}
image_rows = []
valid_images = sorted((DATA_DIR / "valid" / "images").glob("*.jpg"))
for image_path in valid_images:
    image = cv2.imread(str(image_path))
    height, width = image.shape[:2]
    label_path = DATA_DIR / "valid" / "labels" / f"{image_path.stem}.txt"
    ground_truth = read_ground_truth(label_path, width, height)

    cv_predictions = opencv_contour_boxes(image_path)
    cv_counts = count_matches(cv_predictions, ground_truth)

    yolo_result = best_model.predict(
        source=str(image_path), conf=YOLO_CONF, verbose=False
    )[0]
    yolo_predictions = []
    for box in yolo_result.boxes:
        x1, y1, x2, y2 = box.xyxy[0].tolist()
        confidence = float(box.conf[0])
        yolo_predictions.append([x1, y1, x2, y2, confidence])
    yolo_counts = count_matches(yolo_predictions, ground_truth)

    for key, counts in (("opencv", cv_counts), ("yolo", yolo_counts)):
        totals[key]["tp"] += counts[0]
        totals[key]["fp"] += counts[1]
        totals[key]["fn"] += counts[2]
    image_rows.append({
        "imagen": image_path.name,
        "objetos_reales": len(ground_truth),
        "cajas_opencv": len(cv_predictions),
        "opencv_aciertos": cv_counts[0],
        "opencv_falsos_positivos": cv_counts[1],
        "opencv_falsos_negativos": cv_counts[2],
        "cajas_yolo": len(yolo_predictions),
        "yolo_aciertos": yolo_counts[0],
        "yolo_falsos_positivos": yolo_counts[1],
        "yolo_falsos_negativos": yolo_counts[2],
    })

def print_metrics(name, counts):
    precision = counts["tp"] / max(counts["tp"] + counts["fp"], 1)
    recall = counts["tp"] / max(counts["tp"] + counts["fn"], 1)
    print(
        f"{name}: TP={counts['tp']} FP={counts['fp']} FN={counts['fn']} "
        f"precisión={precision:.3f} recall={recall:.3f}"
    )

print(f"Imágenes de validación evaluadas: {len(valid_images)}")
print(f"IoU mínimo para contar acierto: {IOU_MATCH:.2f}")
print_metrics("OpenCV contornos", totals["opencv"])
print_metrics("YOLO11n conf 0,25", totals["yolo"])

CSV_COMPARISON = RUN_DIR / "comparacion_opencv_yolo_validacion.csv"
with CSV_COMPARISON.open("w", newline="", encoding="utf-8-sig") as file:
    writer = csv.DictWriter(file, fieldnames=image_rows[0].keys())
    writer.writeheader()
    writer.writerows(image_rows)
print("Detalle por imagen guardado en:", CSV_COMPARISON)
"""),
    md("## 10. Evaluar el conjunto test una sola vez\n\nHaz esta evaluación cuando ya hayas elegido los ajustes usando validación. El test local tiene 23 imágenes: 15 fotos añadidas y 8 fotogramas de un mismo vídeo. Registra ambos tipos por separado y trata las métricas como preliminares. No cambies el modelo basándote en este resultado."),
    code("""test_metrics = best_model.val(data=str(DATA_YAML), split="test", plots=True)
print("Precisión media:", test_metrics.box.mp)
print("Recall medio:", test_metrics.box.mr)
print("mAP@0,50:", test_metrics.box.map50)
print("mAP50-95:", test_metrics.box.map)
"""),
    md("## 11. Guardar los pesos y las evidencias\n\nLos resultados están en la carpeta que imprime `RUN_NAME`, dentro de `/content/stepsafe_runs/`. La siguiente celda crea un ZIP con `best.pt`, `results.csv`, las gráficas, la configuración, el YAML usado y el CSV de comparación OpenCV. Conserva también una copia de este cuaderno, estos archivos permitirán completar el informe. No incluyas una clave API."),
    code("""from google.colab import files
import zipfile

RUN_PATH = RUN_DIR / RUN_NAME
ARTIFACT_ZIP = Path("/content/stepsafe_v2_resultados.zip")
artifacts = [
    (BEST, "weights/best.pt"),
    (RUN_PATH / "results.csv", "results.csv"),
    (RUN_PATH / "results.png", "results.png"),
    (RUN_PATH / "confusion_matrix.png", "confusion_matrix.png"),
    (RUN_PATH / "args.yaml", "args.yaml"),
    (DATA_YAML, "data_stepsafe.yaml"),
    (CSV_COMPARISON, "comparacion_opencv_yolo_validacion.csv"),
]
with zipfile.ZipFile(ARTIFACT_ZIP, "w", compression=zipfile.ZIP_DEFLATED) as archive:
    for path, archive_name in artifacts:
        if path.exists():
            archive.write(path, arcname=archive_name)
print("Paquete creado:", ARTIFACT_ZIP)
files.download(str(ARTIFACT_ZIP))
"""),
    md("""## Qué hemos aprendido

- El archivo `.pt` contiene los pesos aprendidos.
- Train actualiza el modelo, validación permite elegir la configuración, test estima el resultado final una sola vez.
- Precisión, recall y mAP se reportarán con el número y tipo de imágenes evaluadas.
- La partición local reserva 15 fotos añadidas en validación y 15 en test sin usar Roboflow. Revisa manualmente que no haya escenas casi idénticas entre particiones y registra licencias/procedencias, el manifiesto deja constancia del reparto. El test es pequeño y sus resultados son preliminares.
- Este prototipo detecta objetos, no calcula distancia ni determina por sí solo si un objeto bloquea la trayectoria.

El modelo YOLO11n y la API de entrenamiento se documentan en la [guía oficial de YOLO11](https://docs.ultralytics.com/es/models/yolo11)."""),
]

notebook = {
    "cells": cells,
    "metadata": {
        "accelerator": "GPU",
        "colab": {"name": OUTPUT.name},
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3"},
    },
    "nbformat": 4,
    "nbformat_minor": 5,
}
OUTPUT.write_text(json.dumps(notebook, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"Created {OUTPUT} ({len(cells)} cells)")
