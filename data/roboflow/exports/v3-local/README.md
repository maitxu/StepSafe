# StepSafe v3: augmenting fotométrico

Derivada de la partición local v2, que se conserva intacta. Incluye las 200 imágenes base (128 train, 49 validación, 23 test) y añade una variante de brillo/contraste por cada imagen de train.

- Train: 256 imágenes (128 originales + 128 variantes).
- Validación: 49 imágenes originales, sin augmenting.
- Test: 23 imágenes originales, sin augmenting.
- Las etiquetas YOLO se copian sin cambios, porque la transformación no altera la geometría.
- El augmenting dinámico de Ultralytics continúa activo al entrenar.

ZIP: `StepSafe_v3_aumentado.yolov11.zip`.

Para recrear v3 desde la raíz del repositorio en PowerShell 7:

```powershell
.\StepSafe\tools\data\aumentar_dataset.ps1
```

Para comparar, ejecuta el cuaderno una vez con v2 y otra con v3, usando las mismas condiciones. Decide con las métricas de validación y evalúa test una sola vez al final.
