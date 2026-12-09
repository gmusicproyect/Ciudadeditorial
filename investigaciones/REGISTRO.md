# Registro de investigaciones tecnológicas — Ciudad Editorial

Fecha: 9 de diciembre de 2026. Estado: investigaciones en curso o pendientes. **Ninguna tecnología de esta lista está adoptada, instalada ni ejecutada.** Toda verificación de código ajeno se hace sin instalarlo, y cualquier adopción pasa por el [Laboratorio](../laboratorio/AGENTS.md) y la autorización de JP.

Objetivo: combinar buenas prácticas de distintos repositorios sin heredar toda su complejidad. La Ciudad conserva su arquitectura propia.

## Candidatos
| Candidato | Interés | Estado del estudio | Siguiente paso |
|---|---|---|---|
| [OpenMAIC](https://github.com/THU-MAIC/OpenMAIC), commit `64b9085592e9343c1ab027e5ab2c2e6cbdae91e4` | Skills bajo demanda, orquestación, compactación de contexto, persistencia, recuperación, procesamiento documental segmentado, evaluación | Evaluación estática favorable para reutilización selectiva. No instalado ni ejecutado. Dependencias transitivas, licencias y vulnerabilidades sin auditar | Leer directamente los archivos prioritarios (abajo). Decisión aprobada: no incorporar OpenMAIC completo |
| Motor Pi (Pi Agent Core, Pi AI) | Agentes, herramientas, conexión con proveedores | No iniciado | Verificar repositorio, versiones, interfaces, licencias y compatibilidad |
| [Oh My ClaudeCode](https://github.com/Yeachan-Heo/oh-my-claudecode) | Coordinación por terminal con tmux, delegación, ejecución paralela, comunicación entre agentes, activación bajo demanda | Candidato; no confirmado que sea el software que JP llama "Oh My Game" ni el instalado en el Mac | Confirmar en el Mac; estudiar Markdown, Skills, comunicación, adaptadores y gestión de terminales |
| [Dagu](https://github.com/dagu-org/dagu) | Automatización local: dependencias, persistencia, reintentos, recuperación, programación, registros, macOS, consumo | Candidato prioritario, no seleccionado | Experimento 3 |
| [n8n](https://github.com/n8n-io/n8n) | Automatización | Candidato | Experimento 3. En el Mac existe una carpeta `.n8n`; uso actual no verificado |
| [Temporal](https://github.com/temporalio/temporal) | Flujos duraderos y recuperación | Candidato | Experimento 3 |
| Comanda | Por definir | Identidad del repositorio sin verificar | Identificar repositorio exacto |
| Hermes Agent | Por definir | Identidad del repositorio sin verificar. En el Mac existe una carpeta `.hermes` | Identificar repositorio exacto |
| MinerU, Docling, PyMuPDF4LLM, OCRmyPDF/Tesseract | Extracción documental | Candidatos | [Experimento 4](../laboratorio/experimentos/exp-04-procesamiento-documental.md) |
| Rclone, API de Google Drive | Respaldo y biblioteca central | Candidatos | [Experimento 8](../laboratorio/experimentos/exp-08-google-drive.md) |
| Comentarios bíblicos | Contraste de interpretaciones | Candidatos | [Registro de evaluación](../municipalidad/registros/evaluacion-comentarios-biblicos.md) |

## Archivos prioritarios de OpenMAIC
Verificar directamente antes de reutilizar mecanismos o código.
| Archivo | Interés |
|---|---|
| `skills/openmaic/SKILL.md` | Procedimiento central modular y referencias bajo demanda |
| `skills/agent-runtime/curriculum-planner/SKILL.md` | Planificación educativa, aprobación previa, ejecución por etapas |
| `skills/agent-runtime/pro-editing/SKILL.md` | Lectura previa, modificaciones precisas, conservación de contenidos |
| `lib/server/agent-runtime/skills.ts` | Descubrimiento, activación y restricciones de Skills |
| `lib/chat/pi/tools/call-agent.ts` | Delegación interna y herramientas autorizadas |
| `lib/chat/pi/director-loop.ts` | Coordinación y dirección de agentes |
| `lib/chat/pi/director-compaction.ts` | Optimización del contexto |
| `lib/agent-runtime/lifecycle.ts` | Ciclo de vida y recuperación |
| `lib/pdf/mineru-chunks.ts` | Procesamiento documental segmentado |
| `lib/pdf/mineru-parser.ts` | Extracción documental |
| `eval/orchestration/pi-harness.ts` | Evaluación de agentes |
| `openmaic.example.yml` | Configuración de modelos y proveedores |

## Investigaciones pendientes (contexto maestro, sección 25)
Código de Oh My ClaudeCode y confirmación del software instalado; comparación de Dagu y alternativas; motor Pi; auditoría de dependencias seleccionadas; licencias; herramientas documentales; conexión de agentes por terminal; automatización con suscripciones existentes; consumo real de recursos; integración con Google Drive.
