# StepSafe dataset listo para importar en Roboflow

Exportación YOLO preparada desde `data/fuentes/rod/muestra_manifest.csv`. Esta es la copia preparada de referencia; la exportación actual para entrenamiento didáctico es `data/roboflow/exports/v2/`.

- Train: 93 imágenes
- Validación: 33 imágenes
- Test reservado: 33 imágenes
- Clases, en orden YOLO: poste, señal, papelera
- El conjunto incluye etiquetas vacías para imágenes negativas.

Fuente: ROD-Dataset, https://huggingface.co/datasets/Abtinzandi/Obstacle-Detection-Dataset-YOLO (DOI: https://doi.org/10.57967/hf/9144).

Esta carpeta es una copia; los originales no se modifican. Antes de subirla a un servicio externo o compartirla, comprobad las licencias originales de las imágenes incorporadas y añadid las atribuciones exigidas. No añadáis aquí fotos propias sin permiso para procesarlas y alojarlas.

Conservad `test` separado: no lo uséis para elegir modelo, parámetros ni umbral. Esta muestra pequeña no representa todas las calles ni condiciones.
