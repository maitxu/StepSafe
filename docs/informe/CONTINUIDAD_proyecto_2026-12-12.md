# Punto de continuidad StepSafe

Fecha: 12/12/2026

## Objetivo del proyecto

StepSafe es un proyecto educativo para detectar papeleras, postes y señales fijas en imágenes de aceras. No estima distancia ni debe presentarse como sistema de navegación o garantía de seguridad.

## Última evidencia Hello World recibida

El archivo `results/demo/stepsafe_hello_world_evidencias.zip` contiene seis imágenes anotadas, `resumen.csv` y `detecciones.csv`.

- En `caption_jpg.rf.86ab9651bf953830d80a9c4a1b199f94.jpg`, con una papelera anotada, confianza 0,25 dio tres detecciones. La papelera con confianza 0,782 coincide con la etiqueta con IoU aproximado 0,69. Las otras dos cajas son falsas detecciones. A confianza 0,50 queda solo la papelera correcta.
- En `1396694631_jpg.rf.7cbec2810793501f993dcacc87388cbf.jpg`, hay seis objetos anotados, una papelera, dos postes y tres señales. El modelo no detectó ninguno con umbral 0,25 ni con 0,50.
- La imagen subida como negativa es idéntica a la imagen difícil. No cuenta como prueba negativa válida y debe repetirse con una imagen distinta sin las tres clases.
- Hay una posible negativa local en `results/demo/hello_world_imagen_negativa_rod.jpg`. Procede de una imagen con etiqueta vacía en la validación del subconjunto ROD, fuera del test reservado de v2.

## Archivos actualizados

- Notebook de inferencia: `notebooks/demostracion_hello_world.ipynb`
- Ejemplos iniciales: `results/demo/stepsafe_hello_world_ejemplos.zip`
- Evidencia ejecutada: `results/demo/stepsafe_hello_world_evidencias.zip`
- Resultados extraídos: `results/demo/hello_world_v1/`
- Resumen de evidencia: `results/demo/README_hello_world.md`
- Plan e informe en preparación: `docs/informe/PLAN_DE_TRABAJO.md` y `docs/informe/build/create_report.py`

## Informe

El DOCX anterior sigue en `docs/informe/StepSafe_informe_vivo.docx` y LibreOffice dejó un archivo de bloqueo. Para no sobrescribirlo se generó una versión v4.0 en `docs/informe/StepSafe_informe_vivo_v4_0.docx`. La versión v4.0 registra los resultados preliminares y señala que la imagen negativa es inválida.

Pendiente: convertir la versión v4.0 a PDF e inspeccionar sus páginas A4, numeración, índice y formato. La exportación headless de LibreOffice se inició, pero no produjo un PDF antes de detenerse. No eliminar el archivo de bloqueo ni sobrescribir el DOCX anterior sin confirmar que no está abierto.

## Siguiente paso

Subir a Colab `hello_world_imagen_negativa_rod.jpg`, ejecutar de nuevo la celda de carga de negativa y la celda de inferencia. Descargar el ZIP actualizado. Después guardar el nuevo resultado, corregir el informe y terminar la revisión visual del PDF v4.0.
