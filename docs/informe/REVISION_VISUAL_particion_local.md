# Revisión visual de la partición local

**Fecha:** 12/12/2026  
**Alcance:** 15 fotos reservadas para validación y 15 para test, con las cajas/clases superpuestas para comprobar las etiquetas.

El equipo ha comunicado que revisó las imágenes de validación y test y que las anotaciones se ven correctas. No se solicitaron correcciones, la partición y las etiquetas del ZIP derivado se mantienen.

La vista previa se conserva en `data/procesados/revision_particion_local/valid/anotadas/` y `data/procesados/revision_particion_local/test/anotadas/`. El informe de auditoría de datos está en `AUDITORIA_roboflow_v2.md`.

La revisión confirma las etiquetas de las fotos reservadas e incluye la corrección del negativo de validación. No sustituye una revisión de licencia y atribución por fuente, ni una prueba del modelo. El resultado del primer entrenamiento se conserva como evidencia histórica, pero no se tomará como métrica final porque se obtuvo antes de corregir esta etiqueta. La evaluación del test seguirá siendo preliminar por su tamaño (23 imágenes: 15 fotos nuevas y 8 fotogramas de un único vídeo).
