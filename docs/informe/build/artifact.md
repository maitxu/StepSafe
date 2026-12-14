# Contrato de creación del informe StepSafe

## Documento de referencia

- Ruta: `docs/informe/build/StepSafe_modelo_documento_reference.docx` (copia byte a byte, original retenido en `docs\identidad`)
- SHA-256 antes de la edición: `9a4820ae7137b306a9a3be95c443f1b23ef75cdf9d7b0e71ab7489b69dc4478b`
- Guía de identidad: `docs/identidad/StepSafe_guia_identidad.docx`
- El modelo original permanece intacto. Se usa una copia para el nuevo informe.
- El paquete del modelo contiene 19 partes. Las partes no tocadas se conservan byte a byte, los cambios previstos se limitan al contenido del documento, el pie rellenado, el isotipo, las relaciones para imagen/hipervínculos, el tipo de contenido PNG y metadatos de informe.

## Sistema de página y elementos repetidos

- Un único bloque de sección, vertical, tamaño A4 de 210 × 297 mm.
- Márgenes: 0.8 pulgadas izquierda y derecha, 0.7 arriba y abajo, cabecera y pie a 0.5 pulgadas.
- Cabecera repetida: `StepSafe     DETECCIÓN DE OBJETOS ESTÁTICOS`.
- Portada: la palabra StepSafe se acompaña con el isotipo positivo suministrado en PNG, con texto alternativo descriptivo. El isotipo conserva azul petróleo y turquesa.
- Pie repetido: marca del equipo y campo dinámico `PAGE`, en un párrafo alineado a la derecha. El campo se marca para actualización al abrir.
- Sin primera página distinta. Se conserva un salto de página tras la portada y otro tras el índice. El resto del cuerpo fluye de forma continua con la paginación natural de A4.
- El pie contiene un campo dinámico de página. El cuerpo no contiene columnas ni cuadros de texto.
- Todas las tablas usan anchos cuya suma no supera 6.65 pulgadas, para caber dentro de los márgenes de 0.8 pulgadas en A4.
- La verificación estructural confirma página A4, dos saltos manuales intencionales y un campo de página complejo en el pie. La revisión en LibreOffice confirmó doce páginas A4 con numeración ascendente y pie alineado a la derecha. Las tablas de validación y test están separadas. El historial de versiones se divide en bloques con encabezados de columna visibles.
- Se guarda una exportación PDF de consulta en `docs/informe/StepSafe_informe_vivo.pdf`. El DOCX sigue siendo el informe editable para futuras actualizaciones.

## Tipografía y color

- Familia: Arial en toda la plantilla y según la guía de identidad.
- Cuerpo `Normal`: 10 pt, color `#274652`.
- `Title`: 27 pt, negrita, `#102D3B`, 15 pt después, interlineado 1.0.
- `Heading 1`: 16 pt, negrita, `#102D3B`, espacio anterior 24 pt, mantener con el párrafo siguiente.
- `Heading 2`: 13 pt, negrita, 10 pt antes, mantener con el párrafo siguiente. El estilo de muestra usa `#4F81BD`, las nuevas subsecciones usarán el turquesa corporativo `#087E83` según la guía vigente.
- Paleta corporativa: azul petróleo `#102D3B`, turquesa profundo `#087E83`, turquesa vivo `#00B8B4`, crema `#F7EBD4`, blanco roto `#FBFCFA`, verde niebla `#E8F4F2`.
- Los títulos principales y el cuerpo ya corresponden a la identidad actual. Las tablas nuevas y la tabla existente usan cabecera azul petróleo con texto blanco, bordes verde grisáceo claro y filas alternas blanco roto/verde niebla.

## Orden de contenido y mapa de espacios

1. Portada: marca StepSafe, descriptor, título, pregunta/tema, equipo, asignatura, centro y fecha/versión.
2. Salto de página manual.
3. Índice estático con enlaces internos a los encabezados de nivel 1 y 2.
4. Salto de página manual para iniciar el cuerpo después del índice.
5. Resumen.
6. Objetivo: problema, usuario, clases, modalidad, decisión que podría apoyar, error prioritario y criterio de éxito.
7. Método: datos, clases y anotación, fuentes/permisos, particiones, modelos comparados, flujo de evaluación, demo, tratamiento de incertidumbre.
8. Resultados: estado actual de evidencias, inventario de datos y métricas.
9. Conclusión y próximos pasos: plan de trabajo y seguimiento de los 20 puntos de evidencia de la rúbrica.
10. Alcance y uso responsable: limitaciones, privacidad y riesgo RIA.
11. Fuentes y créditos.
12. Control de versiones para futuras actualizaciones.

## Evidencia del contenido actual

- `data/fuentes/rod/muestra_manifest.csv` registra 159 imágenes: 93 entrenamiento, 33 validación y 33 prueba. La selección incluye 9 negativas y 195 cajas. Se preparó una copia YOLO ordenada en `data/procesados/rod_159_baseline/`.
- La exportación Roboflow v2 contiene 200 imágenes: 158 entrenamiento, 34 validación y 8 prueba. Las 75 imágenes nuevas están solo en train, tres etiquetas de train están vacías. Test son 8 fotogramas de un único vídeo.
- El YAML de Roboflow v2 declara clases `papelera`, `poste`, `senal`, la muestra ROD local usa otro orden. No mezclar etiquetas sin remapear.
- Hay 7 vídeos MP4 en `data/videos/originales/`. La exportación v2 incluye 42 fotogramas de 7 clips separados entre validación y test.
- Existe una presentación de dos diapositivas en `docs/presentacion/output/`. Se recibieron evidencias de la ejecución Hello World en `results/demo/stepsafe_hello_world_evidencias.zip`, con seis imágenes anotadas y dos CSV. El caso negativo se duplicó con la escena difícil y sigue pendiente repetirlo.
- La rúbrica pide 20 evidencias repartidas en Hello World, datos, pruebas/análisis, demo/tecnología y presentación/defensa. La matriz marca evidencia localizada, no una nota oficial.

## Reglas de edición y revisión

- Trabajar desde una copia del modelo. Mantener sin cambios la cabecera, el salto de portada, los estilos y las partes opacas no relacionadas.
- Reemplazar texto de cada espacio conservando las propiedades de párrafo y de ejecución. No dejar instrucciones entre corchetes de la plantilla.
- Rellenar datos de proyecto solo cuando haya evidencia. En métricas sin resultados, escribir claramente `Pendiente de evaluación`, nunca inventar números.
- Incluir enlaces directos a las fuentes externas de datos y registrar atribución/licencia según los documentos disponibles.
- El paquete final puede añadir el PNG corporativo con una relación de imagen y el tipo de contenido PNG, el resto de las partes del modelo se conserva.
- Mantener la advertencia corporativa: prototipo educativo en evaluación, las predicciones no son garantía de seguridad ni sustituyen ayudas de movilidad.
- Actualizar fecha, versión y fila del historial en cada hito. Añadir resultados de test solo después de cerrar decisiones en validación.
- El pie mantiene la marca del equipo y añade el campo automático `PAGE` en un párrafo alineado a la derecha. El campo queda marcado para actualizarse al abrir en un procesador compatible.
- Comprobaciones previstas: abrir de nuevo el DOCX, confirmar secciones/tablas/hipervínculos, comparar las partes no editadas con el modelo, verificar que el modelo original conserva su SHA-256 y renderizar/inspeccionar cada página cuando haya un LibreOffice empaquetado disponible.

