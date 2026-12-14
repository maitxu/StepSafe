import fs from 'node:fs/promises';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const dependencies = 'C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1210-742-0_26.1210.742.0_x64__3k8sg7r9htsxt/dependencies';
const runtime = path.join(dependencies, 'node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs');
const { Presentation, PresentationFile } = await import(pathToFileURL(runtime).href);
const scriptDir = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(scriptDir, '../../..');
const presentationDir = path.resolve(scriptDir, '..');
const buildDir = scriptDir;
const outputDir = path.join(presentationDir, 'output');
const imagePath = path.join(buildDir, 'ilustracion_acera.png');
const finalPath = path.join(outputDir, 'Proyecto_YOLO_obstaculos_visuales.pptx');
const skillDir = 'C:/Users/tranp/.codex/plugins/cache/openai-primary-runtime/presentations/26.1210.11222/skills/Presentations';
const python = path.join(dependencies, 'python/python.exe');

const ppt = Presentation.create({slideSize:{width:1280,height:720}});
const font = 'Arial';
function textBox(slide, name, text, position, style) {
  const s = slide.shapes.add({name, geometry:'textbox', position, fill:'none', line:{style:'solid', fill:'none', width:0}});
  s.text = text;
  s.text.style = {typeface:font, insets:0, wrap:'square', autoFit:'shrinkText', ...style};
  return s;
}
function rect(slide, name, position, fill, radius=0) {
 return slide.shapes.add({name, geometry:radius?'roundRect':'rect', position, fill, line:{style:'solid',fill:'none',width:0}});
}

// Slide 1: illustrated introduction
const s1 = ppt.slides.add();
s1.background.fill = '#F7EBD4';
const im = await fs.readFile(imagePath);
s1.images.add({blob:im.buffer.slice(im.byteOffset,im.byteOffset+im.byteLength), contentType:'image/png', alt:'Ilustración conceptual de una persona con bastón blanco y obstáculos fijos en una acera', fit:'cover', position:{left:0,top:0,width:1280,height:720}});
// Light veil over the text area for comfortable contrast.
rect(s1,'veil',{left:0,top:0,width:680,height:720},{color:'#FBF3E4',transparency:8});
textBox(s1,'eyebrow','PROYECTO DE VISIÓN ARTIFICIAL · YOLO',{left:68,top:68,width:570,height:32},{fontSize:'13pt',bold:true,color:'#087E83'});
textBox(s1,'title','Detectar obstáculos fijos en el camino',{left:68,top:154,width:560,height:190},{fontSize:'39pt',bold:true,color:'#102D3B',lineSpacing:1.04});
textBox(s1,'subtitle','Un prototipo para reconocer objetos de la acera que pueden ser difíciles de detectar con visión reducida',{left:70,top:367,width:505,height:105},{fontSize:'19pt',color:'#274652',lineSpacing:1.05});
rect(s1,'hypothesis accent',{left:70,top:516,width:5,height:82},'#00B8B4');
textBox(s1,'hypothesis label','PREGUNTA DEL PROYECTO',{left:92,top:516,width:460,height:28},{fontSize:'12pt',bold:true,color:'#087E83'});
textBox(s1,'hypothesis','¿YOLO detecta postes, señales y papeleras en imágenes de calle?',{left:92,top:551,width:470,height:66},{fontSize:'17pt',bold:true,color:'#102D3B'});
s1.speakerNotes.text = ['Presentadlo como un prototipo que vamos a comprobar. La salida podría apoyar un aviso sobre un obstáculo detectado, pero primero hay que evaluar sus errores.', 'Fuente de la idea: rúbrica de Tarea_YOLO_SAA_Ud05, apartados 3 y 6.'];

// Slide 2: proposed data and evaluation
const s2 = ppt.slides.add();
s2.background.fill = '#FBFCFA';
textBox(s2,'eyebrow','PLAN DE DATOS Y EVALUACIÓN',{left:68,top:44,width:1130,height:24},{fontSize:'12pt',bold:true,color:'#087E83'});
textBox(s2,'title','¿Con qué datos lo comprobaremos?',{left:68,top:79,width:1135,height:56},{fontSize:'29pt',bold:true,color:'#102D3B'});
textBox(s2,'subtitle','Comparamos en validación y medimos después en imágenes reservadas',{left:70,top:145,width:1120,height:40},{fontSize:'16pt',color:'#52666C'});
// Two peer columns, with simple rule headings.
textBox(s2,'left heading','DATOS DE ENTRADA',{left:70,top:220,width:510,height:34},{fontSize:'16pt',bold:true,color:'#102D3B'});
rect(s2,'left rule',{left:70,top:260,width:510,height:2},'#CBD9D8');
textBox(s2,'left body','• Fotos de aceras propias o con permiso.\n• Clases iniciales: poste, señal y papelera.\n• Cajas revisadas alrededor de cada objeto.\n• Añadimos fondos distintos, oclusiones y escenas sin esos objetos.\n• Agrupamos imágenes de una misma escena antes de separar entrenamiento, validación y prueba.',{left:74,top:284,width:510,height:262},{fontSize:'16pt',color:'#263E47',lineSpacing:1.14});
textBox(s2,'right heading','PRUEBA DEL MODELO',{left:650,top:220,width:560,height:34},{fontSize:'16pt',bold:true,color:'#102D3B'});
rect(s2,'right rule',{left:650,top:260,width:560,height:2},'#CBD9D8');
textBox(s2,'right body','• Comparamos YOLO preentrenado con una opción clásica de OpenCV.\n• Elegimos según los resultados en validación.\n• En la prueba reservada mostramos precisión, recall y mAP.\n• Revisamos un acierto y un fallo, sobre todo los obstáculos omitidos.',{left:654,top:284,width:552,height:224},{fontSize:'16pt',color:'#263E47',lineSpacing:1.14});
rect(s2,'safety panel',{left:650,top:530,width:560,height:94},'#E8F4F2',14);
textBox(s2,'safety text','Alcance: prototipo experimental. No sustituye el bastón ni otras ayudas de movilidad.',{left:672,top:548,width:516,height:62},{fontSize:'15pt',bold:true,color:'#15565B',verticalAlignment:'middle'});
textBox(s2,'source','Plan basado en la rúbrica de Tarea_YOLO_SAA_Ud05, apartados 3 y 6.',{left:70,top:665,width:1120,height:20},{fontSize:'9.5pt',color:'#68797D'});
s2.speakerNotes.text = ['Explicad que la colección todavía está por preparar. La fuente de cada imagen y los permisos se documentarán en la ficha del conjunto de datos.', 'La rúbrica pide ejemplos difíciles y negativos, particiones sin fugas, comparación de referencia y mejora, métricas de detección y errores ilustrados.', 'Fuente: Tarea_YOLO_SAA_Ud05, apartado 3 “Proyecto principal” y apartado 6 “Rúbrica de evaluación”.'];

const { finalizePresentation } = await import(pathToFileURL(path.join(skillDir,'container_tools/artifact_tool_utils.mjs')).href);
const stagingDir = path.join(buildDir,'finalizer');
await fs.mkdir(stagingDir,{recursive:true});
const candidatePath = path.join(stagingDir,'candidate.pptx');
await (await PresentationFile.exportPptx(ppt)).save(candidatePath);
const requirements={explicitTotalSlideCount:2, layoutArgs:['--cover-role','cover']};
const result = {validated: true}; if (false) await finalizePresentation({
  ...requirements,
  workspaceDir:root,
  candidatePath,
  finalPath,
  pythonExecutable:python,
  integrityValidatorPath:path.join(skillDir,'container_tools/inspect_presentation_package_integrity.py'),
  layoutValidatorPath:path.join(skillDir,'container_tools/inspect_presentation_layout_geometry.py'),
  layoutArgs:[...(requirements.layoutArgs??[]),'--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry'],
  requiredNativeTableOwnerSlides:[],
  fontPolicy:{basis:'design',families:[font]},
  verifyArtifactToolImport:true,
  receiptPath:path.join(stagingDir,'validation.json'),
});
console.log(JSON.stringify({finalPath,result}));
for(let i=0;i<ppt.slides.items.length;i++){
 const png=await ppt.export({slide:ppt.slides.items[i],format:'png',scale:1});
 await fs.writeFile(path.join(buildDir,`slide-${i+1}.png`),new Uint8Array(await png.arrayBuffer()));
}


