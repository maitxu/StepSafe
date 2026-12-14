# Evidencias Hello World

`stepsafe_hello_world_evidencias.zip` contiene la primera ejecución del cuaderno independiente. Incluye seis imágenes anotadas, `resumen.csv` y `detecciones.csv`.

`stepsafe_hello_world_evidencias_negativa_valida.zip` contiene la repetición con una imagen negativa válida. En `resumen.csv`, `sin_objetos.jpg` tiene 0 detecciones con confianza 0,25 y 0 detecciones con confianza 0,50. La imagen de entrada es `hello_world_imagen_negativa_rod.jpg`, con etiqueta vacía de validación en la muestra local ROD.

En la imagen de validación con una papelera visible, el umbral 0,25 produce una detección correcta y dos falsas detecciones. La caja correcta tiene confianza 0,782 y alcanza IoU aproximado 0,69 con la etiqueta. A 0,50 solo permanece esa caja correcta.

El caso difícil contiene seis objetos etiquetados y el modelo no detecta ninguno a 0,25 ni a 0,50. En la primera ejecución se reutilizó por error esa misma imagen como negativa; la segunda ejecución corrige ese problema con la imagen negativa válida indicada arriba.

`hello_world_imagen_negativa_rod.jpg` es una imagen con etiqueta vacía de validación en la muestra local ROD. No forma parte del test reservado de la partición v2. La atribución y licencia de las imágenes ROD siguen pendientes de revisión antes de redistribuirlas. Que no haya detecciones en esta imagen es un resultado favorable para este ejemplo, pero no demuestra que el modelo sea seguro ni que no produzca falsas detecciones en otras escenas.
