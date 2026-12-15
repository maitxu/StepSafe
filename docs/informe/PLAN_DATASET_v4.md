# V4 y evaluación sintética del test

## V4 creado

La v4 deriva de v3. Conserva sin cambios train (256 imágenes), validación (49) y test original (23), y añade `test_augmented` con dos variantes fotométricas por cada foto original de test (46 imágenes sintéticas). Sus etiquetas YOLO se copian porque solo cambia brillo/contraste.

El test aumentado sirve para medir sensibilidad del modelo a esos cambios de iluminación. Sus métricas se reportan aparte del test original: las 46 variantes proceden de 23 escenas y no son 46 ejemplos independientes. No se usa para afirmar generalización a nuevas calles.

El ZIP está en `data/roboflow/exports/v4-local/StepSafe_v4_test_aumentado.yolov11.zip`. La receta para recrearlo está en `tools/data/aumentar_test_robustez.ps1`. Para evaluar los `best.pt` existentes de v2 y v3 sobre ambos splits, usa `notebooks/evaluar_v2_v3_test_aumentado.ipynb` en Colab.

## Test independiente

La evaluación sintética no sustituye un test nuevo con escenas reales. El conjunto original tiene 23 imágenes, de las que 8 son fotogramas de un único vídeo, y el proyecto registra una evaluación anterior. Debe tratarse como dato de desarrollo. Para una estimación final independiente harían falta capturas nuevas, reservadas desde el principio y sin variantes sintéticas mezcladas.
