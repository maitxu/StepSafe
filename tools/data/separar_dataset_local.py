from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from collections import Counter
import argparse, csv, hashlib, re

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SOURCE = ROOT / "data/roboflow/exports/v2/StepSafe_desde_cero_v2_75_fotos_reales.yolov11.zip"
DEFAULT_MANIFEST = ROOT / "data/roboflow/exports/v2-local/particion_local_fotos_reales.csv"
DEFAULT_CORRECTIONS = ROOT / "data/roboflow/exports/v2-local/correcciones_etiquetas.csv"
DEFAULT_OUTPUT = ROOT / "data/roboflow/exports/v2-local/StepSafe_v2_separacion_local.yolov11.zip"
IMAGE_RE = re.compile(r"^(train|valid|test)/(images|labels)/(.+)$")

def main():
    parser = argparse.ArgumentParser(description="Aplica una partición local reproducible a las fotos reales de StepSafe.")
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--corrections", type=Path, default=DEFAULT_CORRECTIONS)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    with args.manifest.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    moves = {row["image"]: row["particion_local"] for row in rows}
    if len(moves) != len(rows) or not rows:
        raise ValueError("El manifiesto está vacío o contiene nombres repetidos")
    if any(split not in {"train", "valid", "test"} for split in moves.values()):
        raise ValueError("Hay una partición desconocida en el manifiesto")
    with args.corrections.open(encoding="utf-8-sig", newline="") as handle:
        correction_rows = list(csv.DictReader(handle))
    corrections = {row["image"]: row["yolo_label"] for row in correction_rows}
    if len(corrections) != len(correction_rows):
        raise ValueError("Hay correcciones repetidas para la misma foto")
    if any(name not in moves for name in corrections):
        raise ValueError("Una corrección apunta a una imagen que no está en el manifiesto")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    yaml_written = False
    with ZipFile(args.source) as source:
        image_members = {Path(n).name: n for n in source.namelist() if re.match(r"^train/images/[^/]+\.(jpg|jpeg|png)$", n, re.I)}
        label_members = {Path(n).name: n for n in source.namelist() if re.match(r"^train/labels/[^/]+\.txt$", n, re.I)}
        if set(moves) != set(image_members) & set(moves):
            missing = sorted(set(moves) - set(image_members))
            raise ValueError(f"El manifiesto contiene fotos que no están en el ZIP: {missing[:5]}")
        row_by_name = {row["image"]: row for row in rows}
        for image_name, row in row_by_name.items():
            digest = hashlib.sha256(source.read(image_members[image_name])).hexdigest()
            if digest != row["sha256"]:
                raise ValueError(f"El hash de {image_name} no coincide con el manifiesto")
            label_name = Path(image_name).stem + ".txt"
            label = source.read(label_members[label_name]).decode("utf-8").strip()
            classes = sorted({int(line.split()[0]) for line in label.splitlines() if line.strip()})
            expected_classes = [int(x) for x in row["clases_id"].split(",") if x]
            if classes != expected_classes or (not label) != (row["etiqueta_vacia"] == "true"):
                raise ValueError(f"Las etiquetas de {image_name} no coinciden con el manifiesto")
    with ZipFile(args.source) as source, ZipFile(args.output, "w", ZIP_DEFLATED) as output:
        for info in source.infolist():
            name = info.filename
            if info.is_dir() or name.endswith("/"):
                continue
            match = IMAGE_RE.match(name)
            if match:
                part, kind, filename = match.groups()
                if kind == "images":
                    image_name = Path(filename).name
                else:
                    image_name = Path(filename).with_suffix(".jpg").name
                if image_name in moves:
                    if part != "train" and moves[image_name] != part:
                        raise ValueError(f"La foto {image_name} ya está en {part}, no en train")
                    name = f"{moves[image_name]}/{kind}/{filename}"
            correction_image = Path(name).with_suffix(".jpg").name
            if "/labels/" in name and correction_image in corrections:
                output.writestr(name, corrections[correction_image].encode("utf-8"))
                continue
            if name.endswith("data.yaml"):
                if yaml_written:
                    continue
                text = source.read(info).decode("utf-8-sig")
                text = re.sub(r"^train:.*$", "train: train/images", text, flags=re.M)
                text = re.sub(r"^val:.*$", "val: valid/images", text, flags=re.M)
                text = re.sub(r"^test:.*$", "test: test/images", text, flags=re.M)
                output.writestr("data.yaml", text.encode("utf-8"))
                yaml_written = True
            else:
                output.writestr(name, source.read(info))
    if not yaml_written:
        raise ValueError("No se encontró data.yaml en el ZIP de entrada")

    with ZipFile(args.output) as result:
        counts = {split: sum(bool(re.match(fr"^{split}/images/[^/]+\.(jpg|jpeg|png)$", name, re.I)) for name in result.namelist()) for split in ("train", "valid", "test")}
    expected = {"train": 128, "valid": 49, "test": 23}
    if counts != expected:
        raise ValueError(f"Recuento inesperado {counts}, esperado {expected}")
    print(f"ZIP generado: {args.output}")
    print(f"Imágenes por partición: {counts}")
    print(f"Etiquetas corregidas: {sorted(corrections)}")

if __name__ == "__main__":
    main()
