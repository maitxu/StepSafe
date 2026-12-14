"""Descarga una muestra anotada de ROD-Dataset y remapea tres clases a YOLO."""

from __future__ import annotations

import csv
import io
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict
from pathlib import Path


REPO = "https://huggingface.co/datasets/Abtinzandi/Obstacle-Detection-Dataset-YOLO/resolve/main"
MANIFEST_URL = f"{REPO}/images_manifest.csv?download=true"
ROOT = Path(__file__).resolve().parent
MANIFEST_CACHE = ROOT / ".cache" / "images_manifest.csv"

# Índices publicados en data.yaml del dataset de origen.
SOURCE_TO_TARGET = {6: 0, 5: 1, 9: 2}
TARGET_NAMES = {0: "poste", 1: "señal", 2: "papelera"}
SOURCE_NAMES = {"electrical pole": 0, "traffic sign": 1, "dustbin": 2}
LIMITS = {"train": 30, "valid": 10, "test": 10}
NEGATIVES_PER_SPLIT = 3


def get(url: str, attempts: int = 3) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "YOLO-class-project/1.0"})
    last_error: Exception | None = None
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                return response.read()
        except (urllib.error.URLError, TimeoutError) as exc:
            last_error = exc
            if attempt + 1 < attempts:
                time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"No se pudo descargar {url}: {last_error}")


def manifest_rows() -> list[dict[str, str]]:
    MANIFEST_CACHE.parent.mkdir(parents=True, exist_ok=True)
    if not MANIFEST_CACHE.exists():
        print("Descargando manifiesto de imágenes...")
        MANIFEST_CACHE.write_bytes(get(MANIFEST_URL))
    with MANIFEST_CACHE.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def value(row: dict[str, str], *names: str) -> str:
    normalized = {key.strip().lower().replace(" ", "_"): val for key, val in row.items() if key}
    for name in names:
        if name in normalized and normalized[name] is not None:
            return str(normalized[name]).strip()
    return ""


def row_split(row: dict[str, str], filename: str) -> str | None:
    raw = value(row, "split", "set", "partition").lower()
    if raw in {"validation", "val", "valid"}:
        return "valid"
    if raw in {"train", "training", "test", "testing"}:
        return "train" if raw == "training" else ("test" if raw == "testing" else raw)
    match = re.search(r"(\d+)", filename)
    if not match:
        return None
    index = int(match.group(1))
    if index <= 19186:
        return "train"
    if index <= 20815:
        return "test"
    return "valid"


def row_target_classes(row: dict[str, str]) -> set[int]:
    names = value(row, "class_names", "classes", "labels", "class_names_present").lower()
    found = {target for source_name, target in SOURCE_NAMES.items() if source_name in names}
    ids = value(row, "class_ids", "category_ids")
    if ids:
        try:
            parsed = json.loads(ids)
            if isinstance(parsed, list):
                found.update(SOURCE_TO_TARGET[int(item)] for item in parsed if str(item).lstrip("-").isdigit() and int(item) in SOURCE_TO_TARGET)
        except (ValueError, TypeError):
            for item in re.findall(r"\d+", ids):
                source_id = int(item)
                if source_id in SOURCE_TO_TARGET:
                    found.add(SOURCE_TO_TARGET[source_id])
    return found


def choose_rows(rows: list[dict[str, str]]) -> tuple[dict[str, list[tuple[dict[str, str], set[int]]]], dict[str, int]]:
    chosen: dict[str, list[tuple[dict[str, str], set[int]]]] = {split: [] for split in LIMITS}
    class_counts = {split: defaultdict(int) for split in LIMITS}
    negatives = defaultdict(int)
    negatives_found = {split: [] for split in LIMITS}

    for row in rows:
        filename = Path(value(row, "file_name", "image", "filename", "image_filename")).name
        if not filename:
            continue
        split = row_split(row, filename)
        if split not in chosen:
            continue
        targets = row_target_classes(row)
        if not targets:
            if len(negatives_found[split]) < NEGATIVES_PER_SPLIT:
                negatives_found[split].append((row, set()))
            continue
        limit = LIMITS[split]
        if not any(class_counts[split][class_id] < limit for class_id in targets):
            continue
        chosen[split].append((row, targets))
        for class_id in targets:
            if class_counts[split][class_id] < limit:
                class_counts[split][class_id] += 1

    for split in LIMITS:
        chosen[split].extend(negatives_found[split])
    totals = {f"{split}/{TARGET_NAMES[class_id]}": class_counts[split][class_id]
              for split in LIMITS for class_id in TARGET_NAMES}
    return chosen, totals


def download_split(split: str, entries: list[tuple[dict[str, str], set[int]]]) -> int:
    image_dir = ROOT / split / "images"
    label_dir = ROOT / split / "labels"
    image_dir.mkdir(parents=True, exist_ok=True)
    label_dir.mkdir(parents=True, exist_ok=True)
    saved = 0
    for row, _ in entries:
        source_image = Path(value(row, "file_name", "image", "filename", "image_filename")).name
        if not source_image:
            continue
        source_label = Path(value(row, "label_file", "label", "annotation", "label_filename")).name
        if not source_label:
            source_label = Path(source_image).with_suffix(".txt").name
        output_image = image_dir / source_image
        output_label = label_dir / Path(source_image).with_suffix(".txt")
        # Hugging Face stores the training files in two numbered shards.
        shard = ""
        if split == "train":
            match = re.search(r"(\d+)", source_image)
            if match:
                shard = "0/" if int(match.group(1)) <= 10000 else "1/"
        image_url = f"{REPO}/{split}/images/{shard}{urllib.parse.quote(source_image)}?download=true"
        label_url = f"{REPO}/{split}/labels/{shard}{urllib.parse.quote(source_label)}?download=true"
        try:
            image_bytes = None if output_image.exists() else get(image_url)
            label_text = get(label_url).decode("utf-8-sig")
        except RuntimeError as exc:
            print(f"Omitida {source_image}: {exc}")
            continue

        output_lines = []
        for line in label_text.splitlines():
            parts = line.split()
            if len(parts) < 5:
                continue
            try:
                source_id = int(parts[0])
                coordinates = [float(value) for value in parts[1:]]
            except ValueError:
                continue
            if source_id in SOURCE_TO_TARGET:
                if len(coordinates) == 4:
                    # Standard YOLO bounding box: center_x, center_y, width, height.
                    box = coordinates
                elif len(coordinates) >= 6 and len(coordinates) % 2 == 0:
                    # Some source rows are YOLO segmentation polygons; convert each
                    # polygon to the bounding box required by this detection project.
                    xs, ys = coordinates[0::2], coordinates[1::2]
                    left, right = min(xs), max(xs)
                    top, bottom = min(ys), max(ys)
                    box = [(left + right) / 2, (top + bottom) / 2, right - left, bottom - top]
                else:
                    continue
                output_lines.append(f"{SOURCE_TO_TARGET[source_id]} " + " ".join(f"{number:.8f}" for number in box))

        if image_bytes is not None:
            output_image.write_bytes(image_bytes)
        output_label.write_text("\n".join(output_lines), encoding="utf-8")
        saved += 1
        if saved % 10 == 0:
            print(f"{split}: {saved}/{len(entries)} imágenes guardadas")
    return saved


def write_sample_manifest(selected: dict[str, list[tuple[dict[str, str], set[int]]]]) -> None:
    output = ROOT / "muestra_manifest.csv"
    fields = ["split", "imagen", "etiqueta_origen", "clases_origen", "clases_proyecto", "fuente"]
    with output.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for split, entries in selected.items():
            for row, target_ids in entries:
                image_name = Path(value(row, "file_name", "image", "filename", "image_filename")).name
                label_name = Path(value(row, "label_file", "label", "annotation", "label_filename")).name
                if not label_name:
                    label_name = Path(image_name).with_suffix(".txt").name
                writer.writerow({
                    "split": split,
                    "imagen": image_name,
                    "etiqueta_origen": label_name,
                    "clases_origen": value(row, "class_names", "classes", "labels", "class_names_present"),
                    "clases_proyecto": ", ".join(TARGET_NAMES[target_id] for target_id in sorted(target_ids)),
                    "fuente": "https://huggingface.co/datasets/Abtinzandi/Obstacle-Detection-Dataset-YOLO",
                })


def main() -> None:
    rows = manifest_rows()
    selected, counts = choose_rows(rows)
    print("Ejemplos elegidos por clase y partición:")
    for key, count in counts.items():
        print(f"  {key}: {count}")
    write_sample_manifest(selected)
    print("Descargando imágenes y etiquetas (puede tardar un poco)...")
    grand_total = 0
    for split, entries in selected.items():
        if not entries:
            print(f"No se encontraron filas para {split}; revisad el manifiesto.")
            continue
        grand_total += download_split(split, entries)
    print(f"Terminado: {grand_total} imágenes guardadas en {ROOT}")
    print("Revisad las carpetas y abrid data.yaml antes de empezar el entrenamiento.")


if __name__ == "__main__":
    main()
