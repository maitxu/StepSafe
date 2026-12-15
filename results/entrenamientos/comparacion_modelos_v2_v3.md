# Comparación de candidatos StepSafe v2 y v3

Fecha de revisión: 14/12/2026. Fuente: ZIP de resultados de cada entrenamiento, en particular `results.csv`, `results.png`, `confusion_matrix.png` y `args.yaml`.

## Métricas de validación

Se toma para cada versión el epoch que alcanza el mayor mAP50–95 en la curva de validación. Ambos entrenamientos usaron YOLO11n preentrenado, 640 px, batch 8, semilla 0, máximo 50 epochs, paciencia 15 y la misma augmentación dinámica de Ultralytics. V2 paró en el epoch 39; v3 completó 50.

| Candidato | Epoch elegido | Precisión | Recall | mAP50 | mAP50–95 |
|---|---:|---:|---:|---:|---:|
| v2 base | 24 | 0,387 | 0,272 | 0,247 | 0,114 |
| v3 aumentada | 50 | 0,505 | 0,220 | 0,250 | 0,142 |

V3 sube 11,8 puntos porcentuales en precisión y 2,8 puntos en mAP50–95. El mAP50 prácticamente no cambia (+0,3 puntos). El recall cae 5,1 puntos. En otras palabras, v3 produce detecciones más precisas y mejor localizadas según mAP50–95, pero encuentra menos objetos al punto de operación resumido por la métrica de recall.

## Lectura por clase de las matrices de confusión

En la matriz guardada, las columnas corresponden a clases reales; la fila `background` recoge objetos reales que no se detectaron y la columna `background` detecciones sin objeto emparejado. Como resumen cualitativo de esa matriz:

| Clase | v2: aciertos en diagonal | v3: aciertos en diagonal | Lectura |
|---|---:|---:|---|
| Papelera | 25 | 20 | v2 encuentra más papeleras; v3 deja más como no detectadas. |
| Poste | 74 | 61 | v2 encuentra más postes; v3 deja más como no detectados. |
| Señal | 22 | 32 | v3 acierta más señales y las confunde menos con poste. |

La matriz registra más elementos de fondo entre las detecciones v2 que en v3. Esto concuerda con la precisión agregada superior de v3. Sus conteos dependen del umbral y del emparejamiento usados al crear la matriz; no hay que interpretarlos como la misma cifra de recall de la tabla.

## Tendencia durante el entrenamiento

En v3, las pérdidas de validación dejan de mejorar claramente hacia los epochs 25–30 y algunas suben después, mientras mAP50–95 sigue aumentando hasta el final. Es una señal para vigilar posible sobreajuste, aunque no basta para descartarlo. V2 se detuvo antes por paciencia y alcanzó su mejor mAP50–95 en el epoch 24.

## Comparación adicional en test original y aumentado (15/12/2026)

Se evaluaron los dos `best.pt` sobre los mismos 23 ejemplos originales y sobre 46 variantes sintéticas (dos por foto). Las métricas se leen directamente de `results/modelos/comparacion_modelos/comparacion_test_v2_v3.json`.

| Split | Modelo | Precisión | Recall | mAP50 | mAP50–95 |
|---|---|---:|---:|---:|---:|
| Original | v2 | 0,453 | 0,257 | 0,238 | 0,107 |
| Original | v3 | **0,473** | **0,283** | **0,279** | **0,166** |
| Aumentado | v2 | 0,425 | **0,256** | 0,236 | 0,105 |
| Aumentado | v3 | **0,484** | 0,255 | **0,267** | **0,164** |

V3 supera a v2 en todas las métricas globales del test original. En el test aumentado mantiene una ventaja clara en precisión y mAP; el recall queda prácticamente empatado.

### Recall por clase

| Clase | Original v2 | Original v3 | Aumentado v2 | Aumentado v3 |
|---|---:|---:|---:|---:|
| Papelera | 0,316 | **0,474** | 0,316 | **0,421** |
| Poste | **0,241** | 0,185 | **0,261** | 0,167 |
| Señal | **0,214** | 0,190 | **0,190** | 0,179 |

V3 mejora en papeleras. V2 conserva más recall en postes y señales; los postes son el punto débil concreto de v3. El conjunto aumentado aporta una comprobación de sensibilidad a brillo/contraste, pero no añade escenas independientes: las 46 variantes proceden de las 23 fotos originales.

## Decisión provisional

Para la demo se selecciona **v3 (`weights/best.pt`)** por su mejor desempeño global y su estabilidad de mAP50–95 en ambos splits. Antes de presentarlo, hay que comprobar visualmente sus fallos con postes. Si el requisito prioritario es no omitir postes, v2 sigue siendo una alternativa a revisar, porque su recall de esa clase fue superior.

El archivo seleccionado se copia en `results/modelos/candidato_actual/stepsafe_v3_best.pt`; su origen y SHA-256 están en `metadata.json`. Esta decisión usa los resultados del test para comparar los candidatos y debe describirse como provisional: el test es pequeño, contiene 8 fotogramas correlacionados de un clip y ya se había usado en una evaluación anterior. No representa una evaluación final independiente ni justifica usar el sistema para guiar a una persona.
