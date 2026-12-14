# Partición local derivada de Roboflow v2

Este ZIP se creó localmente porque el equipo no puede seguir usando Roboflow. La exportación original `../v2/StepSafe_desde_cero_v2_75_fotos_reales.yolov11.zip` no se modifica.

## Reparto

| Partición | Total | Fotos añadidas reservadas |
|---|---:|---:|
| Train | 128 | 45 |
| Validación | 49 | 15 |
| Test | 23 | 15 |

Las otras imágenes que no pertenecían a las 75 nuevas conservan su partición original. El ZIP de origen tenía un negativo por conjunto. La foto `caption_jpg.rf.86ab9651bf953830d80a9c4a1b199f94.jpg` estaba vacía en validación aunque muestra un módulo de papeleras. Se añadió una caja local de clase 0 en `correcciones_etiquetas.csv`. El ZIP corregido tiene un negativo en train, ninguno en validación y uno en test. La presencia de clases entre las fotos nuevas reservadas quedó equilibrada: validación 8 papelera, 12 poste y 11 señales, test 7 papelera, 12 poste y 10 señales (una foto puede tener varias clases). Dos archivos de imagen con bytes idénticos se mantuvieron juntos en train. Las tres clases conservan el orden `0 papelera`, `1 poste`, `2 senal`.

El manifiesto `particion_local_fotos_reales.csv` registra cada imagen añadida, hash SHA-256, clases originales, si tenía etiqueta vacía en la fuente y su destino local. `correcciones_etiquetas.csv` documenta la caja añadida a la papelera visible en validación. Para reproducir la derivación desde la raíz del repositorio:

```powershell
python tools/data/separar_dataset_local.py
```

Antes de interpretar el test, el equipo debe revisar a mano etiquetas y escenas: el hash identifica duplicados exactos, pero no escenas parecidas. Test contiene 15 fotos añadidas y 8 fotogramas de un mismo vídeo, por lo que la evaluación es preliminar y no demuestra que un camino esté libre. Revisad además la procedencia y los permisos de las fotos antes de redistribuirlas.

La ampliación experimental derivada de esta partición se versiona por separado como v3 en `../v3-local/StepSafe_v3_aumentado.yolov11.zip`. La v2 base no se modifica.
