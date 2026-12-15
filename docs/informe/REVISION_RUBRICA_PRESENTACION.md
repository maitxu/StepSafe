# Revisión de la rúbrica para preparar la presentación

**Fecha:** 15/12/2026  
**Rúbrica:** `docs/rubrica/Tarea_YOLO_SAA_Ud05.docx`  
**Presentación existente:** `docs/presentacion/output/Proyecto_YOLO_obstaculos_visuales.pptx` (2 diapositivas; planteamiento inicial, no presentación final).

## Estado por apartado de la rúbrica

| Apartado (2 puntos) | Evidencia disponible | Falta cerrar para la entrega |
|---|---|---|
| Hello World | Notebook, dos umbrales (0,25 y 0,50), imágenes anotadas, CSV y negativa válida con cero detecciones. Hay un acierto y un caso difícil con objetos omitidos. | Elegir las imágenes exactas para enseñar y explicar brevemente el fallo. Incluir la evidencia como anexo o enlace al repositorio. Revisar atribución/licencia de la imagen ROD negativa. |
| Recogida y etiquetado | Ficha y auditoría del dataset; tres clases; recuento y particiones locales 128/49/23; revisión visual de las 15 imágenes añadidas a validación y 15 a test; se corrigió una etiqueta vacía con una papelera visible. | Completar tabla de procedencia, permisos/licencias y atribuciones; comprobar escenas muy similares entre particiones. Dejar una lámina con ejemplos de cajas/clases y el recuento final por split. |
| Pruebas y análisis | Comparación de referencia/mejora, OpenCV frente a YOLO en validación, test reservado con métricas por clase, comparación v2/v3 y revisión visual de postes. | Añadir a la presentación un error concreto del test y su consecuencia. Explicar claramente el tamaño y los límites del test: 23 imágenes, 115 objetos, con 8 fotogramas del mismo clip; las variantes de test aumentadas son sintéticas y no escenas nuevas. Presentar v3 como modelo elegido por el equipo, sin afirmar que es apto para navegación. |
| Demo y stack tecnológico | Hay notebooks de entrenamiento, evaluación y Hello World; los pesos seleccionados de v3 están guardados en `results/modelos/candidato_actual/`. Un compañero está preparando la demo. | Confirmar que la demo integrada ejecuta el flujo y muestra un acierto y un fallo/caso límite. Decir qué salida concreta apoya el caso de uso y qué hace el sistema si hay duda. Justificar brevemente Roboflow, Colab/Ultralytics YOLO11 y la comparación OpenCV. Medir latencia/FPS solo si la modalidad final es vídeo o cámara en directo. |
| Presentación y defensa | Existe un planteamiento del problema y advertencia de alcance en las diapositivas actuales. | Convertir las 2 diapositivas iniciales en una presentación de resultados. Repartir intervenciones; cada integrante explica una decisión técnica y su evidencia. Incluir una limitación concreta y una evaluación de riesgo RIA con mitigaciones. |

## Contenido mínimo para la presentación de mañana

1. **Problema y alcance:** detectar poste, señal y papelera en imágenes de acera; explicar a quién ayuda el resultado y qué puede apoyar. Dejar claro que el sistema no calcula distancia ni determina si el paso está libre.
2. **Datos:** de dónde salen, cómo se etiquetaron, ejemplos de las tres clases, número por partición y cómo se evitó que fotogramas relacionados cruzaran splits. Añadir atribuciones/licencias cuando estén comprobadas.
3. **Método y decisión:** YOLO11n, qué significan caja/clase/confianza, y por qué el equipo se queda con v3. Explicar augmentation de entrenamiento como variación fotométrica de imágenes de train; separar esto del test aumentado, que solo explora robustez y no añade escenas independientes.
4. **Pruebas:** referencia frente a mejora en validación, resultado de test de v3, métricas comprensibles (precisión, recall, mAP) y una comparación breve con OpenCV. Mostrar un acierto y un fallo real.
5. **Demo y riesgo:** ejecutar el flujo preparado por el compañero, explicar la reacción ante baja confianza o ausencia de detección y mencionar el riesgo de omitir obstáculos. Mitigación propuesta: presentarlo como prototipo experimental, avisar de incertidumbre y no usarlo como guía de movilidad.
6. **Cierre y defensa:** limitaciones (muestra pequeña/correlacionada, recall bajo, licencias por cerrar) y reparto de quién presenta cada parte. La rúbrica prevé unos 10 minutos de presentación/demo y 5 minutos de preguntas.

## Prioridades antes de cerrar las diapositivas

1. Confirmar con el compañero qué hace ya la demo y guardar una captura/salida reproducible de acierto y fallo.
2. Completar la procedencia y licencia/atribución de las imágenes que se mostrarán o redistribuirán; al menos identificar claramente las fuentes pendientes.
3. Seleccionar una imagen del test donde v3 falle y describir el tipo de error y su consecuencia. No usar el test aumentado como si fueran datos independientes.
4. Acordar una frase de riesgo/mitigación y repartir las intervenciones entre ambos integrantes.

**Decisión vigente:** el equipo ya ha elegido v3. Este documento no reabre esa selección; la revisión por clase y las limitaciones se explican como contexto.
