# Registro operativo — Transformación y respaldo documental

Fecha: 8 de diciembre de 2026. Estado: funcionamiento acordado; implementación pendiente.

## Objetivo
Optimizar el almacenamiento local de Biblioteca sin perder fidelidad, trazabilidad ni posibilidad de consultar la fuente original.

## Distribución prevista
- GitHub: código, MD, Skills y arquitectura; no almacenar libros originales por defecto.
- Servidor local: Markdown, JSON, índices y materiales de trabajo autorizados.
- Google Drive: originales PDF y respaldos autorizados, en acceso restringido.

## Flujo
1. Recibir PDF autorizado, registrar identidad, edición, procedencia, permisos e identificador estable.
2. Conservar el original durante la transformación. Generar Markdown y JSON con capítulos, páginas, referencias y metadatos. Mantener relación verificable con el original y registrar elementos visuales o información que no se conviertan fielmente.
3. Verificar integridad y fidelidad de la extracción antes de habilitar el material para Investigación. Si faltan páginas, notas, tablas o elementos necesarios, registrar el defecto y corregir o escalar; no inventar contenido.
4. Subir el PDF original a la ubicación de respaldo autorizada en Google Drive. Registrar identificador remoto, ubicación, tamaño y evidencia de integridad (hash cuando esté disponible).
5. Comprobar que el original remoto es recuperable y coincide con el original local. Si falla la conexión, la transferencia, la verificación o los permisos, conservar el PDF local y registrar la incidencia.
6. Solo después de validar conversión y recuperación, eliminar la copia local de trabajo conforme al protocolo autorizado. Nunca eliminar la única copia recuperable ni borrar el respaldo remoto como consecuencia de liberar espacio local.
7. Investigación consulta Markdown y JSON; cuando Auditoría necesita cotejar el original, Biblioteca lo recupera, verifica su identidad y lo proporciona dentro de los permisos concedidos.
8. Registrar conversiones, incidencias, respaldos, verificaciones, liberación de espacio y recuperaciones; mantener estados distintos para contenido convertido y conocimiento validado por Auditoría.

## Controles
No alterar significado, no divulgar archivos ni enviar material a servicios no autorizados. El respaldo remoto no implica autorización de publicación. Usar transferencias no destructivas; no propagar automáticamente eliminaciones locales al respaldo. Proteger credenciales y no versionarlas en GitHub. Mantener el original local cuando el respaldo no esté verificado. El sistema debe operar con los materiales locales ya preparados sin necesidad de conexión a Drive para la lectura cotidiana.

## Implementación
Rclone y la API oficial de Google Drive son candidatos para evaluación en Laboratorio, no tecnologías adoptadas. La elección, configuración, pruebas de recuperación, política de retención y mecanismos de seguridad quedan pendientes. Este registro no autoriza borrar archivos reales ahora ni acredita una conexión activa. Ver tarea de Laboratorio correspondiente.
