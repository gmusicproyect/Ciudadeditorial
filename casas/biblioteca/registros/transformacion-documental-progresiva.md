# Transformación documental progresiva

Fecha: 8 de diciembre de 2026. Estado: requisito funcional aprobado; implementación pendiente.

Complementa el [protocolo de transformación y respaldo](protocolo-transformacion-y-respaldo.md).

## Regla obligatoria
Extraer y verificar página por página, organizar capítulo por capítulo y comprobar la integridad del libro completo antes de entregarlo a Investigación. La segmentación busca reducir errores y reprocesos, sin garantizar su ausencia.

## Procedimiento
1. Identificar cada página del PDF original mediante referencia estable.
2. Extraer y comprobar su contenido, incluyendo notas, tablas e imágenes relevantes; registrar elementos que requieran revisión.
3. Conservar el orden y las referencias de origen. Agrupar páginas según capítulos y secciones, cuidando párrafos y elementos que atraviesen límites de página.
4. Generar Markdown y JSON estructurados, con trazabilidad al original.
5. Persistir el progreso y las verificaciones por segmento. Ante un error, corregir la parte afectada y revisar sus dependencias sin repetir trabajo válido. Ante una interrupción, recuperar el último estado válido.
6. Comprobar cobertura, orden, fidelidad e integridad del libro completo antes de habilitarlo para Investigación. Conservar el PDF local hasta cumplir además el protocolo de respaldo recuperable.

## Criterios de éxito y fallo aprobados
Éxito: material fiel, íntegro, accesible, trazable y respaldado, sin que Investigación deba reparar defectos documentales. Medir también eficiencia de recursos.
- Leve: error de catalogación o formato corregible autónomamente.
- Importante: pérdida de contenido, páginas faltantes o conversión incompleta; bloquear la entrega afectada hasta corregir.
- Grave: pérdida del original, corrupción grave o exposición no autorizada; detener la actividad afectada e informar inmediatamente a Municipalidad.

Una demora explicable por la complejidad de un escaneo no constituye por sí misma un fallo. Calibrar tiempos y recursos con los primeros tres libros completos. No sacrificar fidelidad por ahorrar tiempo, espacio o tokens.

## Validación pendiente
Laboratorio deberá comprobar extracción segmentada, referencias de página, continuidad entre capítulos, corrección localizada, persistencia y recuperación, y validación integral con libros digitales, escaneados y con tablas o ilustraciones. Las herramientas concretas y los umbrales técnicos quedan pendientes de evaluación. No se acredita implementación ni pruebas realizadas.
