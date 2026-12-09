# Hoja de ruta — Ciudad Editorial

Fecha: 9 de diciembre de 2026. Estado: propuesta del ingeniero; Fase 0 aprobada por JP el 9 de diciembre de 2026. Las fases siguientes requieren aprobación al cerrar la anterior.

Prioridad: un primer flujo editorial funcional, verificable y recuperable antes de construir infraestructura grande. Cada fase tiene una puerta que debe cumplirse para pasar a la siguiente.

| Fase | Contenido | Puerta | Dónde se ejecuta |
|---|---|---|---|
| 0. Consolidación documental | Misión, registro de decisiones, protocolo, plantilla de casa, migración con historial, investigaciones, Laboratorio, recuperación de M004, esta hoja de ruta. Repositorio privado | JP revisa y aprueba el PR; repositorio en privado | Repositorio |
| 1. Contratos mínimos | Aprobar los esquemas v0.2 y la máquina de estados; validador pequeño con pruebas. No toca la app ni incluye motor de automatización | El validador supera los nueve [casos de prueba](esquemas/CASOS-DE-PRUEBA.md) | Repositorio |
| 2. Biblioteca mínima | Experimento 4 con un PDF autorizado de prueba; extracción por página, estado por segmento, reproceso de un solo segmento | Un libro en Markdown y JSON trazable a páginas, con un segmento dañado reparado sin repetir el resto | Mac de JP |
| 3. Primer libro de principio a fin, supervisado | Casas 2 a 6 en versión mínima con la plantilla; Claude Code como ingeniero; estados en archivos, sin motor de automatización | Producto validado por Auditoría, bitácora completa, una interrupción recuperada (Experimento 6) | Mac de JP |
| 4. Modo autónomo y ciclo de tres libros | Experimentos 1, 2 y 3 (agentes por terminal, suscripciones, motor); ventana 22:00 a 10:00 con informe de jornada; primera revisión de Innovación | Tres libros con bitácoras comparables | Mac de JP o servidor |

Después, justificados con la evidencia de los tres primeros libros: Google Drive (Experimento 8), Observatorio Tecnológico, Brújula interactiva y la aplicación DMG.

## Qué puede hacerse ya y qué depende de pruebas reales
- Con los recursos actuales: Fases 0 y 1.
- Dependen de pruebas en el Mac de JP: Fases 2, 3 y 4.

## Paralelo a la Fase 1
- Pasar el repositorio a privado y revisar los derechos de autor de Hábitos 365 (prioridad alta; la privacidad no equivale a autorización de uso).
- Recuperar `e3-golden.json` y las pruebas ocultas de M004 desde Cursor, corregir sus rutas absolutas y proponer su incorporación en un PR independiente.
