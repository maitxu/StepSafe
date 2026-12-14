# StepSafe · plan de trabajo para la entrega

**Estado:** trabajo en curso · **Versión:** 4.1 · **Actualizado:** 14/12/2026
**Identidad visual:** azul petróleo `#102D3B`, turquesa `#087E83` y `#00B8B4`, crema `#F7EBD4`, blanco roto `#FBFCFA`, verde niebla `#E8F4F2`.

Este plan sigue la rúbrica y el informe vivo. No se anotarán como hechos los entrenamientos, resultados o pruebas hasta que haya evidencia guardada.

## Ruta acordada

Roboflow para anotar y versionar los datos. El entrenamiento se hace en Google Colab con Ultralytics YOLO11 para que el equipo pueda seguir el proceso y entender los resultados, guardaremos el notebook y las salidas en el repositorio. No se usará de nuevo Roboflow: la partición de evaluación se preparó localmente desde la exportación v2 y el ZIP original permanece intacto. La alternativa de comparación será OpenCV.

## Pasos, en orden

| Paso | Trabajo | Evidencia que guardaremos | Estado |
|---|---|---|---|
| 0 | Acordar alcance: detectar poste, señal y papelera fijos en imágenes/vídeo, no estimar distancia ni asegurar que una ruta esté libre. | Decisión de alcance en informe y diapositivas. | Hecho como propuesta, confirmar en equipo |
| 1 | Dejar una copia de datos en formato estándar y resolver las rutas inconsistentes entre `entrenamiento` y `train/images`. Auditar nombres de clase, etiquetas y recuentos sin mezclar train/valid/test. | `data/procesados/rod_159_baseline/`, 159 archivos 93/33/33. | Copia lista, revisión visual/licencias pendiente |
| 2 | Revisar a mano las etiquetas reservadas y las escenas relacionadas, revisar los 7 MP4, fuentes y permisos. Si se extraen fotogramas, separar por vídeo completo. | El equipo revisó las 15 fotos de validación y 15 de test, no pidió correcciones. Fuentes/licencias y escenas similares pendientes. | Revisión de etiquetas hecha, resto pendiente |
| 3 | Revisar la distribución v2 y preparar una separación de evaluación reproducible sin Roboflow. | ZIP original: 200 imágenes, 158/34/8. Derivación local: 128/49/23, con 15 fotos añadidas en validación y 15 en test. Una etiqueta vacía de validación se corrigió tras localizar una papelera visible. | Hecho, ZIP local corregido |
| 4 | Entrenar YOLO11 con la derivación local corregida, usando validación para observar el aprendizaje. | Referencia: 20 épocas, P 0,463, R 0,253, mAP50 0,252, mAP50-95 0,107. Tercera ejecución: 39 épocas, mejor época 24, P 0,387, R 0,272, mAP50 0,246, mAP50-95 0,114. | Candidata provisional: tercera ejecución a 0,25 por mayor cobertura en ejemplos. Recall sigue bajo, no es apta para uso real |
| 5 | Reentrenar/evaluar con particiones mejoradas que representen fotos reales no vistas, usar test una vez al final. | Tercera ejecución con validación y evaluación final única. Test: 23 imágenes, 115 objetos, P 0,453, R 0,257, mAP50 0,238 y mAP50-95 0,107. | Hecho. Falta guardar las salidas visuales de test y describir un error concreto de esa partición |
| 6 | Hello World: inferir un ejemplo visible, un caso difícil y una imagen negativa con confianza 0,25 y 0,50. Explicar un fallo real. | Primera ejecución: caso visible con 3 detecciones a 0,25 (una correcta y dos falsas) y 1 a 0,50; caso difícil con seis objetos omitidos a ambos umbrales. Repetición con negativa válida: 0 detecciones a 0,25 y 0,50. Evidencias en `results/demo/stepsafe_hello_world_evidencias.zip` y `results/demo/stepsafe_hello_world_evidencias_negativa_valida.zip`. | Hecho. La negativa pertenece a la muestra local ROD y no al test v2; revisar atribución/licencia antes de redistribuirla. |
| 7 | Comparar YOLO con OpenCV en validación, fijar criterio de éxito antes de mirar test. | IoU 0,50, 49 imágenes, clase agnóstica. OpenCV: P 0,000, R 0,000, 0 TP, 1216 FP y 239 FN. YOLO a 0,25: P 0,505, R 0,201, 48 TP, 47 FP y 191 FN. | Hecho. YOLO supera OpenCV en precisión y recall. El recall es insuficiente para uso real |
| 8 | Evaluar una sola vez en test reservado y documentar métricas, ejemplos y errores. | 23 imágenes, 115 objetos. P 0,453, R 0,257, mAP50 0,238 y mAP50-95 0,107. Por clase: papelera P 0,677, R 0,316, mAP50 0,379 y mAP50-95 0,173. Poste P 0,170, R 0,241, mAP50 0,129 y mAP50-95 0,0468. Señal P 0,511, R 0,214, mAP50 0,207 y mAP50-95 0,102. | Hecho una vez. Resultados preliminares. Falta guardar las salidas visuales y describir un error concreto de test |
| 9 | Preparar demo reproducible con salida ante incertidumbre y medir latencia/FPS si es vídeo. | Notebook de inferencia, imágenes anotadas y CSV guardados, incluida una negativa válida con cero detecciones a ambos umbrales. | Parcial. Falta montar y practicar la demo para exposición; medir latencia/FPS si se presenta vídeo |
| 10 | Revisar privacidad/licencias, atribución y RIA, terminar diapositivas y defensa de los integrantes. | README, ficha de datos, RIA, presentación y guion. | Pendiente |

## Organización inmediata del equipo

Los dos primeros pasos de coordinación ya están hechos: el commit está en GitHub y el compañero ha sincronizado su copia. Confirmado el 14/12/2026.

| Responsable | Trabajo que puede avanzar en paralelo | Resultado que debe guardar |
|---|---|---|
| Integrante A | Hecho: repetir Hello World con una imagen negativa válida a confianza 0,25 y 0,50 y guardar las salidas. | `results/demo/stepsafe_hello_world_evidencias_negativa_valida.zip`. El CSV registra 0 detecciones en ambos umbrales. |
| Integrante B | Revisar fuentes, licencias y atribuciones del conjunto; anotar el origen y las condiciones de uso de cada fuente, y revisar si hay escenas casi idénticas entre train, validación y test. No modificar las particiones ni las etiquetas reservadas. | Tabla de fuentes/licencias y registro de posibles escenas similares con sus nombres de archivo. |
| Ambos, después | Con las dos tareas anteriores listas, preparar la demo de exposición: un acierto y un fallo, explicar límites y decidir quién presenta cada parte. | Guion breve y demo reproducible con archivos de entrada y salida guardados. |

Los integrantes pueden intercambiar las tareas A y B. Para evitar conflictos, cada uno debe trabajar en archivos distintos y comunicar el resultado antes de editar el plan o el informe compartido.

## Qué ya hay en el repositorio

- Informe vivo corporativo: `docs/informe/StepSafe_informe_vivo.docx`.
- El informe incluye un índice estático con enlaces internos y numeración automática de páginas en el pie corporativo.
- El informe usa tamaño A4 y flujo continuo entre apartados. Conserva saltos solo después de la portada y del índice.
- El pie corporativo contiene un campo dinámico de número de página.
- Test evaluado una sola vez con `best.pt` de la tercera ejecución elegida en validación. 23 imágenes y 115 objetos. No se usará este resultado para reajustar el modelo.
- Presentación inicial de 2 diapositivas: `docs/presentacion/output/Proyecto_YOLO_obstaculos_visuales.pptx`.
- Muestra anotada ROD con manifiesto de 159 imágenes y tres clases. Las rutas originales no coincidían, la copia de importación se ha normalizado.
- Subconjunto documentado de 85 fotografías, es un subconjunto de ROD, no una colección independiente.
- Exportación original Roboflow v2: `data/roboflow/exports/v2/StepSafe_desde_cero_v2_75_fotos_reales.yolov11.zip`, intacta. Para el trabajo activo se usa la derivación `data/roboflow/exports/v2-local/StepSafe_v2_separacion_local.yolov11.zip`, 200 imágenes (128/49/23), clases con IDs 0 papelera, 1 poste, 2 senal. Ningún ZIP contiene pesos ni métricas.
- En el ZIP original, las 75 imágenes nuevas y los tres negativos estaban en train. La derivación local reparte las fotos nuevas 45/15/15. Una etiqueta de validación se corrigió para incluir una papelera visible. La copia corregida contiene un negativo en train y otro en test.
- El ZIP original contiene 42 fotogramas de 7 vídeos agrupados por clip, ningún clip cruza particiones. En la copia local, validación y test incluyen 15 fotos añadidas cada una, test conserva además 8 fotogramas de un clip. Las imágenes nuevas se asignaron mediante manifiesto reproducible, las cajas y clases de las 30 fotos reservadas fueron revisadas visualmente, falta comprobar fuentes/licencias y descartar escenas muy parecidas.
- La plantilla original está archivada fuera del repositorio en `../archive/notebooks/`, descarga otro dataset y usa una clave API/deploy. La copia didáctica está en `notebooks/entrenamiento_yolo_stepsafe_v2.ipynb` y no pide clave.
- El entrenamiento y la evaluación final están registrados. El cuaderno de Hello World se ejecutó y sus imágenes anotadas y CSV están en `results/demo/`. La primera ejecución usó por error el caso difícil como negativa; se repitió con `hello_world_imagen_negativa_rod.jpg`, que registró 0 detecciones a 0,25 y 0,50. La exportación Roboflow v2 original se conserva sin cambios, no se necesita volver a acceder a Roboflow.
- Se generó `data/procesados/rod_159_baseline/`, una copia local en estructura YOLO con manifiesto, configuración y README, el conjunto original sigue intacto.

## Entrega final que construiremos

1. Informe técnico vivo con alcance, datos/licencias, metodología, comparación, resultados, errores, limitaciones y RIA.
2. Repositorio reproducible con README, dependencias, configuración, código de inferencia/demo, entrada y salida de ejemplo, pesos o instrucciones para obtenerlos.
3. Evidencias de Hello World: mismas imágenes a 0,25/0,50, cajas y CSV/JSON.
4. Evidencias de entrenamiento/evaluación: versión de Roboflow, validación, test reservado y análisis de errores.
5. Presentación actualizada y vídeo de demo con un acierto y un fallo, ambos integrantes explican una decisión técnica.

## Punto de partida para la siguiente sesión

La partición local derivada está creada y revisada. En Colab se comprobó la GPU, se subió el ZIP corregido y se validaron YAML, rutas, clases y estructura. La tercera ejecución completó 39 épocas, con mejor resultado en la época 24. En validación obtuvo P 0,387, R 0,272, mAP50 0,246 y mAP50-95 0,114. En la única evaluación de test, sobre 23 imágenes y 115 objetos, obtuvo P 0,453, R 0,257, mAP50 0,238 y mAP50-95 0,107. La precisión aumentó, mientras que recall y mAP bajaron levemente frente a validación. La comparación clase agnóstica con IoU 0,50 en 49 imágenes dio P 0,000 y R 0,000 para OpenCV, frente a P 0,505 y R 0,201 para YOLO a confianza 0,25. El criterio comparativo se cumple porque YOLO supera OpenCV en ambas métricas. El recall de YOLO sigue siendo demasiado bajo para el uso previsto. La tercera ejecución se conserva como candidata académica, no como sistema de asistencia real. El commit está en GitHub y el compañero ha sincronizado el repositorio. La tarea Hello World con negativa válida está completada y registró cero detecciones a ambos umbrales. El siguiente avance individual es la revisión de fuentes/licencias y escenas similares. Después, ambos completarán la demo de presentación. No se volverá a Roboflow.
