# Candidato actual: v3 (general) / v2 (prioridad postes)

La elección depende del objetivo de la demo:

- **Rendimiento global y menos falsas alarmas:** v3. Conserva mejores métricas globales de test y mayor precisión en esta revisión.
- **Recuperar más postes con confianza 0,25:** v2. En las 49 imágenes de validación detecta 21 de 140 postes frente a 17 de v3, aunque genera más falsas alarmas (33 frente a 19 para postes).

La revisión por imágenes y clase está en `../comparacion_modelos/revision_postes_v2_v3.md`. La evaluación usa confianza 0,25 e IoU 0,50. Ninguno de los modelos detecta la mayoría de los postes, así que esta comparación no acredita que sean seguros para navegación.

Antes de la demo, compara los dos modelos en validación con confianza 0,10, 0,15 y 0,25, usando el mismo criterio de emparejamiento. No ajustes la elección con el test aumentado.
