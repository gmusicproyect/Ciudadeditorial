# Tarea de Laboratorio — Integración de Biblioteca con Google Drive

Fecha: 8 de diciembre de 2026. Estado: pendiente de investigación y pruebas; no ejecutada.
Experimento 8 del Laboratorio. Mandato: evaluar mecanismos para que Ciudad Editorial archive PDF originales en Google Drive y conserve Markdown y JSON en el servidor local, optimizando recursos sin perder trazabilidad.

## Candidatos
- Rclone: https://github.com/rclone/rclone — evaluar transferencia local/remota y verificación.
- API oficial de Google Drive: https://developers.google.com/workspace/drive/api/guides/about-sdk — evaluar integración propia y control de permisos.

Investigar arquitectura, licencias, requisitos de instalación en macOS, autenticación, compatibilidad con futuro instalador y posibilidad de desarrollo independiente. No adoptar ni clonar en producción sin evaluación y autorización aplicable.

## Prueba controlada
1. Usar un PDF de prueba autorizado, una carpeta remota aislada y credenciales de mínimo privilegio. No usar libros privados ni borrar originales reales.
2. Registrar hash y tamaño del archivo; generar y verificar Markdown y JSON conforme al protocolo de Biblioteca.
3. Comparar transferencia, verificación de integridad y recuperación por ambos candidatos. Recuperar una copia y cotejarla con el original.
4. Simular fallos de red, credenciales, cuota, interrupciones, archivos duplicados y reintentos. Verificar que no se pierda el original ni se dupliquen respaldos.
5. Probar liberación de la copia local únicamente con archivos de laboratorio y verificar que no se propague la eliminación a Drive.
6. Medir tiempo, consumo de recursos, espacio liberado, confiabilidad, complejidad de instalación y mantenimiento, costo y seguridad.
7. Documentar arquitectura, versiones, evidencias, limitaciones y recomendación: integrar, adaptar, desarrollar solución propia o postergar.

## Criterios de aceptación
Original recuperable e íntegro, trazabilidad desde Markdown/JSON, ausencia de pérdidas en escenarios de fallo, transferencia no destructiva, credenciales protegidas, permisos restringidos, recuperación reproducible y funcionamiento cotidiano con datos locales. No aceptar por velocidad si falla un requisito esencial.

## Salida
Informe comparativo y propuesta para Evaluación de Propuestas de Municipalidad. Cualquier nueva inversión o cambio estructural requiere la autorización correspondiente. No se ha instalado, conectado, probado ni seleccionado ninguna herramienta por este registro.
