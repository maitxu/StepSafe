# StepSafe v4: test de robustez sintético

Derivada del ZIP aumentado v3, conserva intactos train (256 imágenes), validación (49) y test original (23). Añade un split independiente llamado `test_augmented` con dos variantes fotométricas por cada imagen original de test: una ligeramente más clara y otra más oscura, ambas con cambios moderados de brillo/contraste. Sus etiquetas se copian porque no se cambia la geometría.

- Test original: 23 imágenes, se mantiene para reportar la evaluación normal.
- Test sintético: 46 variantes derivadas de esas 23 imágenes, sirve como prueba de robustez a iluminación.
- Reporta ambos resultados por separado. El test sintético no equivale a 46 escenas nuevas ni debe mezclarse con el test normal para afirmar generalización.

ZIP: `StepSafe_v4_test_aumentado.yolov11.zip`.

Para recrearlo desde la raíz del proyecto en PowerShell 7:

```powershell
.\StepSafe\tools\data\aumentar_test_robustez.ps1
```

En Colab, sube este ZIP en el cuaderno comparativo. El `data.yaml` normal sigue apuntando al test original; activa `RUN_AUGMENTED_STRESS_TEST` para medir por separado las variantes sintéticas.

Para evaluar los modelos v2 y v3 existentes, usa `../../../../notebooks/evaluar_v2_v3_test_aumentado.ipynb` en Colab y sube este ZIP junto con los dos ZIPs de resultados. El cuaderno evalúa cada `best.pt` en los splits original y sintético por separado; no reentrena.
