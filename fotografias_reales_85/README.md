# 85 fotografías reales para YOLO

Esta carpeta contiene 85 fotografías reales de calles del ROD-Dataset, tomadas de la muestra fotográfica ya descargada para el proyecto. Cada imagen tiene su etiqueta YOLO correspondiente para `poste`, `señal` o `papelera`.

## Particiones

- `train/`: 60 fotos
- `valid/`: 13 fotos
- `test/`: 12 fotos
- `data.yaml`: configuración de Ultralytics YOLO
- `manifest.csv`: nombre original, clase y partición de cada foto

Para entrenar desde la raíz del proyecto:

```powershell
yolo detect train model=yolov8n.pt data=dataset_obstaculos_visuales/fotografias_reales_85/data.yaml epochs=20 imgsz=640
```

Los tres `video_fotos_reales_*.gif` son secuencias animadas compuestas con fotogramas de estas mismas fotografías; no son grabaciones de vídeo. Para entrenar con vídeo hay que extraer fotogramas y proporcionarles etiquetas.

Fuente: Abtin Zandi et al., ROD-Dataset, https://huggingface.co/datasets/Abtinzandi/Obstacle-Detection-Dataset-YOLO (DOI: 10.57967/hf/9144). El conjunto integrado declara licencia MIT, pero las colecciones incorporadas pueden conservar las licencias originales; revisad `../FUENTES_Y_LICENCIA.md` antes de redistribuir.
