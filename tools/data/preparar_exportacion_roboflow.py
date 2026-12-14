"""Build a clean YOLO-format copy from the reviewed project manifest.

Original dataset files remain untouched. Run from the repository root:
    python tools/data/preparar_exportacion_roboflow.py
"""
from __future__ import annotations

import csv
import shutil
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "data" / "fuentes" / "rod"
OUTPUT = ROOT / "data" / "procesados" / "rod_159_roboflow_ready"
MANIFEST = SOURCE / "muestra_manifest.csv"
CLASSES = ["poste", "señal", "papelera"]
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}


def find_image(name: str, split: str) -> Path:
    candidates = (
        SOURCE / "entrenamiento" / name if split == "train" else SOURCE / split / "images" / name,
        SOURCE / split / "images" / name,
    )
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    raise FileNotFoundError(f"No se encuentra imagen {name!r} de {split}")


def main() -> None:
    with MANIFEST.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        raise ValueError("El manifiesto no contiene registros")

    counts = Counter(row["split"] for row in rows)
    seen: set[tuple[str, str]] = set()
    records = []
    for row in rows:
        split, image_name, label_name = row["split"], row["imagen"], row["etiqueta_origen"]
        if split not in {"train", "valid", "test"}:
            raise ValueError(f"Partición inesperada: {split}")
        key = (split, image_name)
        if key in seen:
            raise ValueError(f"Imagen duplicada en manifiesto: {key}")
        seen.add(key)
        image = find_image(image_name, split)
        label = SOURCE / split / "labels" / label_name
        if not label.is_file():
            raise FileNotFoundError(f"No se encuentra etiqueta {label}")
        if image.suffix.lower() not in IMAGE_EXTENSIONS:
            raise ValueError(f"Formato de imagen no admitido: {image}")
        for line_no, line in enumerate(label.read_text(encoding="utf-8-sig").splitlines(), 1):
            parts = line.split()
            if len(parts) != 5:
                raise ValueError(f"Etiqueta YOLO mal formada: {label}:{line_no}")
            class_id = int(parts[0])
            coords = [float(value) for value in parts[1:]]
            if class_id not in range(len(CLASSES)) or any(not 0 <= value <= 1 for value in coords):
                raise ValueError(f"Clase/coordenada fuera de rango: {label}:{line_no}")
        records.append((split, image, label, image_name, label_name))

    if counts != Counter({"train": 93, "valid": 33, "test": 33}):
        raise ValueError(f"Recuento de particiones inesperado: {dict(counts)}")

    if OUTPUT.exists():
        raise FileExistsError(f"La carpeta de salida ya existe, revísala antes de reemplazar: {OUTPUT}")
    for split, image, label, image_name, label_name in records:
        image_out = OUTPUT / split / "images" / image_name
        label_out = OUTPUT / split / "labels" / (Path(image_name).stem + ".txt")
        image_out.parent.mkdir(parents=True, exist_ok=True)
        label_out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(image, image_out)
        shutil.copy2(label, label_out)

    yaml = "path: .\ntrain: train/images\nval: valid/images\ntest: test/images\n\nnames:\n"
    yaml += "\n".join(f"  {i}: {name}" for i, name in enumerate(CLASSES)) + "\n"
    (OUTPUT / "data.yaml").write_text(yaml, encoding="utf-8")
    readme = f"""# StepSafe dataset listo para importar en Roboflow

Exportación YOLO preparada desde `data/fuentes/rod/muestra_manifest.csv`.

- Train: {counts['train']} imágenes
- Validación: {counts['valid']} imágenes
- Test reservado: {counts['test']} imágenes
- Clases, en orden YOLO: {', '.join(CLASSES)}
- El conjunto incluye etiquetas vacías para imágenes negativas.

Fuente: ROD-Dataset, https://huggingface.co/datasets/Abtinzandi/Obstacle-Detection-Dataset-YOLO (DOI: https://doi.org/10.57967/hf/9144).

Esta carpeta es una copia, los originales no se modifican. Antes de subirla a un servicio externo o compartirla, comprobad las licencias originales de las imágenes incorporadas y añadid las atribuciones exigidas. No añadáis aquí fotos propias sin permiso para procesarlas y alojarlas.

Conservad `test` separado: no lo uséis para elegir modelo, parámetros ni umbral. Esta muestra pequeña no representa todas las calles ni condiciones.
"""
    (OUTPUT / "README.md").write_text(readme, encoding="utf-8")
    print(f"Created {OUTPUT}")
    print(f"Images: {len(records)}, splits: {dict(counts)}, classes: {CLASSES}")


if __name__ == "__main__":
    main()
