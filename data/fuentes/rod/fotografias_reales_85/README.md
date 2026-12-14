# 85 fotografías derivadas de ROD-Dataset

Esta carpeta contiene 85 fotografías reales de calles del ROD-Dataset, tomadas de la muestra fotográfica ya descargada para el proyecto. Cada imagen tiene su etiqueta YOLO correspondiente para `poste`, `señal` o `papelera`.

## Particiones

- `train/`: 60 fotos
- `valid/`: 13 fotos
- `test/`: 12 fotos
- `data.yaml`: configuración de Ultralytics YOLO
- `manifest.csv`: nombre original, clase y partición de cada foto

Este conjunto es una selección derivada del material ROD y no corresponde a las 75 fotos reales añadidas al conjunto activo de Roboflow v2. Consúltese su manifiesto y la documentación de fuentes antes de usarlo. El cuaderno de entrenamiento activo para la entrega está en `notebooks/entrenamiento_yolo_stepsafe_v2.ipynb` y trabaja con la exportación v2.

Los tres `video_fotos_reales_*.gif` son secuencias animadas compuestas con fotogramas de estas mismas fotografías; no son grabaciones de vídeo. Para entrenar con vídeo hay que extraer fotogramas y proporcionarles etiquetas.

Fuente: Abtin Zandi et al., ROD-Dataset, https://huggingface.co/datasets/Abtinzandi/Obstacle-Detection-Dataset-YOLO (DOI: 10.57967/hf/9144). El conjunto integrado declara licencia MIT, pero las colecciones incorporadas pueden conservar las licencias originales; revisad `../FUENTES_Y_LICENCIA.md` antes de redistribuir.
