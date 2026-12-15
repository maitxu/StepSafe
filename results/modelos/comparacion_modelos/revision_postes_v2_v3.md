# Revisión visual de postes: v2 frente a v3

Fuente: `revision_postes_v2_v3.zip`, generado con las mismas 49 imágenes de validación, confianza 0,25 e IoU mínimo 0,50. Cada predicción se emparejó una sola vez con una caja de la misma clase.

## Resultado agregado por clase

| Modelo | Clase | TP | FP | FN | Precisión | Recall |
|---|---|---:|---:|---:|---:|---:|
| v2 | Papelera | 10 | 9 | 33 | 0,526 | 0,233 |
| v2 | Poste | 21 | 33 | 119 | 0,389 | 0,150 |
| v2 | Señal | 14 | 8 | 42 | 0,636 | 0,250 |
| v3 | Papelera | 9 | 3 | 34 | 0,750 | 0,209 |
| v3 | Poste | 17 | 19 | 123 | 0,472 | 0,121 |
| v3 | Señal | 15 | 9 | 41 | 0,625 | 0,268 |

Sumando las clases, v2 obtiene 45 TP, 50 FP y 194 FN (precisión 0,474; recall 0,188). V3 obtiene 41 TP, 31 FP y 198 FN (precisión 0,569; recall 0,172). V2 detecta cuatro objetos más; v3 da menos falsas alarmas.

En postes, v2 detecta 21 de 140 anotaciones y v3 17. Ambos fallan en muchas imágenes: hay postes sin detectar en 41 de las 49 imágenes para v2 y 40 para v3.

## Ejemplos visibles

- `como-llegar-san-sebastian-tren-autobus-puente-maria-cristina...`: v2 detecta 3 de 8 postes y v3 detecta 1.
- `Z15K_Donostia_General_2025_02...`: v2 detecta 4 de 8 y v3 3.
- `20261209_111504_frame_3...`: v2 detecta 1 de 3 y v3 ninguno.
- `c5a6e477-a9fb-4f7a-b310-2ef736c60c9d...`: ambos omiten los 32 postes anotados. Conviene revisar visualmente la anotación y la dificultad/escala de esos objetos.
- `calle-del-camino...`: v2 no detecta ninguno de 9 y v3 detecta 1.

## Conclusión

V3 sigue por delante en las métricas globales del test previo y ofrece mayor precisión. Esta revisión de validación muestra que v2 recupera más postes con confianza 0,25, a costa de más falsos positivos. Si la demo prioriza evitar omisiones de obstáculos, v2 es el candidato más prudente entre estos dos en este umbral; ninguno es fiable para navegación porque omiten la mayoría de los postes.

Antes de cerrar la elección, conviene comparar ambos modelos en validación con confianza 0,10, 0,15 y 0,25. Así se verá cuánto recall se recupera al reducir el umbral y cuántas falsas alarmas añade. No cambiar el modelo usando el test aumentado.
