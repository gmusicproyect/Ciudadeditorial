# Laboratorio — Ciudad Editorial

Fecha: 9 de diciembre de 2026. Estado: función aprobada; ningún experimento ejecutado bajo esta estructura. Los experimentos quedan pendientes para cuando JP trabaje directamente en su Mac.

## Propósito
Entorno aislado de experimentación. Comprueba propuestas antes de que lleguen a la infraestructura estable. No modifica automáticamente la infraestructura estable. Quien propone una mejora no aprueba su propio resultado.

## Reglas
- Usar materiales autorizados de prueba; nunca libros privados ni originales reales sin protocolo.
- No instalar en producción, no comprometer recursos ni ejecutar pruebas con costo sin autorización de JP.
- Cada experimento registra hipótesis, método, versiones, evidencias, resultado, limitaciones y recomendación (MANTENER, MEJORAR, INVESTIGAR, ESPERAR o REEMPLAZAR).

## Experimentos
| # | Experimento | Qué comprueba | Registro | Estado |
|---|---|---|---|---|
| 1 | Conexión de agentes | Claude Code, Codex, Gemini CLI, Cursor y DeepSeek por terminal, autenticación oficial y comunicación estructurada; cómo descubre cada uno `AGENTS.md` y Skills; hipótesis del adaptador universal ([Fábrica de Agentes](../fabrica-de-agentes/AGENTS.md)); M004 como banco de pruebas | Pendiente de crear | Pendiente |
| 2 | Suscripciones | Si las suscripciones actuales permiten el trabajo sin costos adicionales; límites y mecanismos autorizados | Pendiente de crear | Pendiente |
| 3 | Orquestación | Motores candidatos: ejecución local, dependencias, recuperación, reintentos, estados, programación, registros, activación bajo demanda, macOS | [investigaciones](../investigaciones/REGISTRO.md) | Pendiente |
| 4 | Procesamiento documental | MinerU, Docling, PyMuPDF4LLM y OCRmyPDF/Tesseract con los mismos documentos | [exp-04](experimentos/exp-04-procesamiento-documental.md) | Pendiente |
| 5 | Libro completo | Una misión supervisada y una autónoma: calidad, consumo, duración, interrupciones, coordinación, cumplimiento | Pendiente de crear | Pendiente |
| 6 | Recuperación | Interrupción controlada; otro agente continúa sin perder ni duplicar | Pendiente de crear | Pendiente |
| 7 | Seguridad | Dependencias, licencias, permisos, aislamiento, credenciales, datos | Pendiente de crear | Pendiente |
| 8 | Google Drive | Conexiones oficiales, acceso, indexación, sincronización, respaldo | [exp-08](experimentos/exp-08-google-drive.md) | Pendiente |
| 9 | Mejora continua | Comparar una Skill modificada con su versión anterior sobre un libro de referencia | Pendiente de crear | Pendiente |

## Antecedentes
- [M004 — evaluación de agentes con tareas controladas](antecedentes/m004.md) (4 de diciembre de 2026). Antecedente parcialmente verificado; candidato para reutilizar en el Experimento 1. Su incorporación se propondrá en un PR independiente.
