# Entrenamientos guardados

Guarda aquí los ZIP descargados desde Google Colab, uno por ejecución. Los nombres deben conservar la versión del dataset y la fecha que genera el cuaderno, por ejemplo `stepsafe_v3_yolo11n_20261214_120000_resultados.zip`.

Cada paquete de resultados contiene `best.pt`, `last.pt`, `results.csv`, gráficas, `args.yaml` y el YAML del dataset. Guarda también aquí los ZIP de evidencias de test, que llevan la versión en su nombre.

Los datasets base v2 y aumentado v3 están versionados por separado en `data/roboflow/exports/`; no hace falta volver a subirlos ni modificar sus originales. La sesión de Colab es temporal, así que descarga los resultados antes de cerrar o reiniciar.
