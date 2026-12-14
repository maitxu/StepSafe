# Evidencias Hello World

`stepsafe_hello_world_evidencias.zip` contiene la primera ejecución del cuaderno independiente. Incluye seis imágenes anotadas, `resumen.csv` y `detecciones.csv`.

En la imagen de validación con una papelera visible, el umbral 0,25 produce una detección correcta y dos falsas detecciones. La caja correcta tiene confianza 0,782 y alcanza IoU aproximado 0,69 con la etiqueta. A 0,50 solo permanece esa caja correcta.

El caso difícil contiene seis objetos etiquetados y el modelo no detecta ninguno a 0,25 ni a 0,50. La imagen que se subió como negativa es idéntica al caso difícil, así que esta primera ejecución no valida un caso negativo.

`hello_world_imagen_negativa_rod.jpg` es una imagen con etiqueta vacía de validación en la muestra local ROD. Puede usarse para repetir solo la celda de carga de imagen negativa y la celda de inferencia. No forma parte del test reservado de la partición v2. La atribución y licencia de las imágenes ROD siguen pendientes de revisión antes de redistribuirlas.
