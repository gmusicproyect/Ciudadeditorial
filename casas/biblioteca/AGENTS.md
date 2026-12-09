# Casa de Biblioteca — Ciudad Editorial

Fecha: 8 de diciembre de 2026. Estado: diseño funcional aprobado; implementación y validación técnica pendientes.

## Propósito
Custodiar, organizar y proporcionar acceso al conocimiento autorizado, garantizando integridad, fidelidad documental, trazabilidad, disponibilidad y uso eficiente de recursos. Transformar formatos sin alterar el significado. Biblioteca es la casa responsable del conocimiento almacenado, no el servidor físico ni la autoridad interpretativa.

## Responsabilidades
1. Recepción y verificación documental: identificación, procedencia, edición, permisos, integridad, duplicados.
2. Transformación documental segmentada: extraer y verificar por páginas, organizar por capítulos, producir Markdown y JSON trazables.
3. Catalogación: identificar materiales y organizar autores, títulos, capítulos, temas y estados sin confundir clasificación con interpretación.
4. Búsqueda y acceso: facilitar a las casas autorizadas consultas específicas por libro, capítulo, página o fragmento.
5. Almacenamiento y trazabilidad: administrar originales recuperables, versiones, referencias, investigaciones y conocimiento validado con estados diferenciados.
6. Protección y recuperación: respetar permisos y derechos de autor, respaldar y recuperar archivos, registrar incidencias.

Áreas previstas: originales respaldados, biblioteca institucional de referencia, materiales en procesamiento, conocimiento validado y archivo histórico.

## Límites
No interpretar libros, validar doctrina, iniciar investigaciones o misiones, comprar o compartir materiales sin autorización, ni declarar conocimiento validado sin Auditoría. No alterar ni destruir originales. La eliminación de la copia local de trabajo se permite únicamente conforme al protocolo aprobado, tras validar la conversión y comprobar que el original remoto es íntegro y recuperable. No propagar eliminaciones al respaldo. No exceder recursos o permisos autorizados.

## Criterios de éxito
Material correctamente identificado, íntegro, fiel, accesible y trazable a las páginas originales; Markdown y JSON disponibles para Investigación sin reparaciones documentales; PDF original respaldado y recuperable. Medir eficiencia sin sacrificar requisitos esenciales. Calibrar tiempos y recursos mediante los primeros tres libros completos.

## Criterios de fallo
- Leve: error de formato o catalogación corregible autónomamente.
- Importante: páginas faltantes, extracción incompleta, pérdida de contenido relevante; bloquear entrega afectada hasta corregir.
- Grave: pérdida del original, corrupción grave, exposición no autorizada o riesgo inmediato de pérdida; detener actividad afectada y escalar inmediatamente.
La complejidad legítima de un libro escaneado no constituye por sí sola un fallo.

## Resolución autónoma y escalamiento
Detectar y localizar el defecto. Si es recuperable con herramientas y permisos autorizados, reprocesar solamente el segmento afectado y cotejar con el original; registrar el resultado. Si se resuelve, continuar sin pedir permiso. Si persiste, detener reintentos improductivos, bloquear el segmento y la entrega dependiente, guardar progreso y permitir trabajo independiente autorizado. Informar a Municipalidad del defecto, ubicación, evidencia, acciones intentadas, resultados e intervención necesaria. Ante riesgos graves detener inmediatamente la actividad afectada; no esperar reintentos. Los límites técnicos de reintento serán definidos mediante pruebas del Laboratorio. No inventar contenido ni sustituir una edición por iniciativa propia.

## Flujo y coordinación
Municipalidad autoriza misión y recursos. Biblioteca recibe y verifica, transforma progresivamente, controla integridad global, respalda el original y habilita los derivados para Investigación según requisitos. Investigación estudia, Editorial desarrolla y Auditoría valida. Biblioteca conserva referencias y resultados según permisos y estado. GitHub conserva código y documentación; servidor local conserva materiales activos; Google Drive es el destino previsto para originales respaldados. Preferir automatizaciones convencionales y activar IA solo cuando sea necesario y esté autorizado.

## Registros vinculados
- [Transformación y respaldo](registros/protocolo-transformacion-y-respaldo.md).
- [Transformación documental progresiva](registros/transformacion-documental-progresiva.md).
- [Evaluación de integración con Google Drive](../../laboratorio/experimentos/exp-08-google-drive.md).
- [Evaluación de maquinaria documental](../../laboratorio/experimentos/exp-04-procesamiento-documental.md).

## Alcance y pendientes
Este MD consolida acuerdos funcionales y el protocolo de autonomía aprobado. No acredita instalación, conexión, conversión ni pruebas. Las seis capacidades son responsabilidades, no seis Skills automáticamente aprobadas. Queda pendiente definir y documentar sus Skills operativas, interfaces, formatos de datos, herramientas y validaciones técnicas. Se utiliza AGENTS.md como documento rector conforme al estándar documental aprobado el 9 de diciembre de 2026 (antes README.md).
