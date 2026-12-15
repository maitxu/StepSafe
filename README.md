# StepSafe

Proyecto educativo de visión artificial para detectar postes, señales y papeleras en imágenes de aceras. Es un prototipo: no estima distancias, no decide si un obstáculo invade la trayectoria y no sirve para guiar a una persona.

## Estructura del repositorio

```text
StepSafe/
├── README.md
├── data/
│   ├── fuentes/
│   │   ├── rod/                     # muestra fuente, etiquetas y manifiesto
│   │   └── fotos_reales_donostialdea/ # 5 fotos locales, sin etiquetas YOLO
│   ├── roboflow/exports/v2/         # ZIP actual: 200 imágenes
│   ├── procesados/rod_159_baseline/ # copia limpia de referencia, 93/33/33
│   └── videos/originales/           # 7 vídeos de captura
├── docs/
│   ├── rubrica/                     # enunciado de la tarea
│   ├── informe/                     # informe vivo, auditoría y plan
│   ├── identidad/                   # guía, logos y plantilla StepSafe
│   ├── presentacion/                # diapositivas y fuente editable
│   └── referencias/                 # documentación complementaria
├── notebooks/
│   ├── entrenamiento_yolo_stepsafe_v2.ipynb       # entrenamiento base
│   └── entrenamiento_yolo_stepsafe_v2_v3.ipynb    # comparación v2/v3 y guardado de resultados
├── tools/data/
│   └── preparar_exportacion_roboflow.py
└── results/                         # pesos, métricas y demo cuando se generen
```

Las exportaciones antiguas, plantillas originales y una copia histórica del repositorio están en `../archive/`, no hacen falta para ejecutar el proyecto actual.

## Entrenamiento didáctico

Para entrenar y guardar cada ejecución, abre `notebooks/entrenamiento_yolo_stepsafe_v2_v3.ipynb` en Google Colab, selecciona GPU si está disponible y ejecuta las celdas en orden. El cuaderno identifica v2 o v3 por el ZIP que subes y descarga un paquete de resultados con la versión y fecha. Guárdalo en `results/entrenamientos/`. Reinicia Colab antes de entrenar la otra versión. Cuando el cuaderno lo pida, sube el ZIP de la versión elegida:

`data/roboflow/exports/v2-local/StepSafe_v2_separacion_local.yolov11.zip`

El notebook instala Ultralytics en Colab, reescribe el YAML con rutas correctas para el ZIP local y entrena YOLO11n. Usa `data/roboflow/exports/v2-local/StepSafe_v2_separacion_local.yolov11.zip`, derivado localmente de la v2 sin volver a Roboflow. La exportación original sigue intacta. No requiere una clave API de Roboflow. La plantilla genérica original está archivada fuera del repositorio en `../archive/notebooks/entrenamiento_yolo_roboflow_original.ipynb`, no es el cuaderno de StepSafe.

## Datos actuales y límites

- Exportación original Roboflow v2: 200 imágenes, 158/34/8. La derivación local para entrenar y evaluar también contiene 200 imágenes, ahora en 128/49/23, distribuye las 75 fotos añadidas en 45/15/15. Una etiqueta vacía de validación se corrigió para incluir una papelera visible.
- La exportación original dejó las 75 fotos nuevas solo en train. La derivación local reserva 15 fotos para validación y 15 para test. Test también incluye 8 fotogramas de un clip, el resultado seguirá siendo preliminar y requiere revisión manual de similitud y etiquetas.
- En el ZIP original había tres negativos en train. En la derivación local se añadió una caja para una papelera visible en una imagen de validación que estaba vacía. La copia corregida tiene un negativo en train y otro en test.
- El orden de clases de Roboflow v2 es `0 papelera`, `1 poste`, `2 senal`. La copia local ROD usa otro orden. No mezcles sus etiquetas sin remapear los IDs.
- La exportación v2 marca el proyecto como privado. Revisa las licencias y atribuciones de cada fuente antes de publicar o redistribuir imágenes.
- La carpeta `data/fuentes/fotos_reales_donostialdea/` contiene 5 fotos locales sin etiquetar, no equivale a las 75 fotos del ZIP.

La auditoría completa está en [`docs/informe/AUDITORIA_roboflow_v2.md`](docs/informe/AUDITORIA_roboflow_v2.md), y el avance según la rúbrica en [`docs/informe/PLAN_DE_TRABAJO.md`](docs/informe/PLAN_DE_TRABAJO.md). El informe vivo está en [`docs/informe/StepSafe_informe_vivo.docx`](docs/informe/StepSafe_informe_vivo.docx).

La referencia YOLO11n terminó en 20 épocas. La tercera ejecución permitió 50 épocas con parada temprana y se detuvo en la 39, con mejor resultado en la 24. En validación obtuvo P 0,387, R 0,272, mAP50 0,246 y mAP50-95 0,114, frente a 0,463, 0,253, 0,252 y 0,107 de la referencia. La comparación con OpenCV en las mismas 49 imágenes, clase agnóstica e IoU 0,50 dio P 0,000 y R 0,000 para contornos, frente a P 0,505 y R 0,201 para YOLO a confianza 0,25. YOLO supera el baseline, pero su recall es demasiado bajo para guiar a una persona.

La tercera ejecución se eligió en validación y se evaluó una sola vez en el conjunto test. Sobre 23 imágenes y 115 objetos obtuvo P 0,453, R 0,257, mAP50 0,238 y mAP50-95 0,107. Por clase, los resultados más débiles corresponden a poste, con P 0,170, R 0,241, mAP50 0,129 y mAP50-95 0,0468. La muestra test incluye 15 fotos añadidas y 8 fotogramas de un único vídeo. Las métricas son preliminares y no justifican usar el prototipo para navegación. Los pesos y salidas de Colab todavía deben descargarse al repositorio para conservarlos.

### Dataset v3 con augmenting fotométrico

Se conserva v2 como base y se creó `data/roboflow/exports/v3-local/StepSafe_v3_aumentado.yolov11.zip` con una variante moderada de brillo/contraste por imagen de train: 256 train, 49 validación y 23 test. Las cajas se mantienen porque no se altera la geometría. El cuaderno permite usar este ZIP o el base. Compara los resultados de validación con las mismas condiciones; evalúa test una sola vez, después de elegir el modelo.

### V4: test de robustez sintético

`data/roboflow/exports/v4-local/StepSafe_v4_test_aumentado.yolov11.zip` conserva el test original de 23 imágenes y añade 46 variantes fotométricas en `test_augmented`, separadas del test normal. Usa [el cuaderno de evaluación v2/v3](notebooks/evaluar_v2_v3_test_aumentado.ipynb) para comparar ambos `best.pt` en los dos splits sin reentrenar. Las métricas sintéticas indican robustez a iluminación; no equivalen a una evaluación con nuevas escenas independientes.

### V4: evaluación de robustez sintética

V4 conserva el test original y añade 46 variantes sintéticas separadas. Para comparar los modelos existentes sin reentrenar, usa `notebooks/evaluar_v2_v3_test_aumentado.ipynb`; sube ese ZIP y los dos ZIPs de resultados. El test aumentado mide sensibilidad a brillo/contraste, no generalización a nuevas escenas.

### Candidato provisional para la demo

La comparación de test original y aumentado favorece globalmente a v3. Se conserva `results/modelos/candidato_actual/stepsafe_v3_best.pt` como candidato actual; revisa especialmente los postes, donde v2 tuvo mayor recall. La elección es provisional porque el test es pequeño y ya se había consultado en iteraciones anteriores.

### Revisión visual de postes

Para comparar dónde v2 y v3 omiten postes en las 49 imágenes de validación, abre `notebooks/revisar_postes_v2_v3.ipynb` en Colab. Sube el ZIP de datos v4 y los ZIPs de resultados v2/v3. El cuaderno usa confianza 0,25 e IoU 0,50, genera paneles v2/v3 donde algún modelo omite un poste y descarga CSV por clase y por imagen.
