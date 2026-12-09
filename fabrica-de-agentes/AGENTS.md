# Fábrica de Agentes — Ciudad Editorial

Fecha: 9 de diciembre de 2026. Estado: independencia de proveedor y conexión de agentes completos por terminal **aprobadas como dirección**. Roles, permisos, adaptadores y automatización **pendientes**; nada implementado.

## Propósito
Que Ciudad Editorial sea independiente de un modelo o proveedor. Los agentes son recursos intercambiables que trabajan dentro de la infraestructura, los Markdown, las Skills, los permisos y los contratos de la Ciudad. La memoria pertenece a la Ciudad, no a los agentes ([memoria](../memoria/ARQUITECTURA.md)).

## Decisión aprobada
Conectar agentes completos mediante sus herramientas oficiales de terminal, no solo modelos por API. El ingeniero principal debe poder convocar otros agentes, transferirles instrucciones, recibir resultados y supervisar sus actividades.

## Roles actuales de trabajo (indicados por JP el 9 de diciembre de 2026)
| Agente | Rol actual |
|---|---|
| Claude Code | Ingeniero y arquitecto principal |
| Codex | Auditoría técnica y evaluación |
| Cursor | Trabajo pesado de código y cambios |
| Gemini CLI | Candidato: investigación, creatividad y contraste |
| DeepSeek | Alternativa opcional de respaldo; no es dependencia obligatoria; necesidad a determinar experimentalmente |

Los roles no son restricciones permanentes. Municipalidad selecciona el agente según misión, capacidades, disponibilidad y recursos.

## Dos modos de funcionamiento (aprobados)
- **Supervisado:** JP elige ingeniero y colaboradores, ve terminales y tareas en vivo, interviene, corrige, revisa, pausa o detiene.
- **Autónomo:** JP entrega una misión; la automatización activa casas bajo demanda hasta cumplir requisitos o llegar a un bloqueo. Ventana por defecto 22:00 a 10:00, America/Santiago ([Calendario y Priorización](../municipalidad/skills/calendario-y-priorizacion/SKILL.md)). Al día siguiente JP consulta avances, resultados, evidencias, errores, consumo y decisiones pendientes.

## Suscripciones (aprobado)
Aprovechar las suscripciones existentes antes de contratar servicios. No asumir que automatizar implica una API adicional, pero verificar las condiciones oficiales de autenticación, automatización y cuotas de cada proveedor. No asumir que las cuotas se expresan en tokens. Experimento 2 del [Laboratorio](../laboratorio/AGENTS.md).

## Cómo descubre cada agente estos archivos (verificado el 9 de diciembre de 2026 en documentación oficial)
| Agente | Instrucciones del repositorio | Skills (`SKILL.md`) |
|---|---|---|
| Claude Code | Lee `CLAUDE.md`; desde la versión 2.1.277 usa `AGENTS.md` como respaldo si no hay `CLAUDE.md`, sujeto a flags remotos ([InfoWorld](https://infoworld.com/article/4224410/claude-code-now-also-accepts-instructions-in-openais-agents-md-format.html)). Por eso la raíz tiene `CLAUDE.md` con `@AGENTS.md` | Carga Skills desde `.claude/skills/` (por confirmar en Experimento 1) |
| Codex | `AGENTS.md` (por confirmar en Experimento 1) | Busca `.agents/skills` desde el directorio de trabajo hasta la raíz del repositorio ([OpenAI](https://learn.chatgpt.com/docs/build-skills.md)) |
| Gemini CLI | Por defecto `GEMINI.md`; se configura `context.fileName` en `settings.json` para incluir `AGENTS.md` ([Gemini CLI](https://geminicli.com/docs/cli/gemini-md/)) | No confirmado |
| Cursor | No confirmado: la documentación oficial no pudo consultarse el 9 de diciembre | No confirmado |

**Consecuencia:** ninguno de estos agentes carga automáticamente las Skills ubicadas en `municipalidad/skills/` o `casas/*/skills/`. Las Skills institucionales son la fuente oficial; para que un agente las use hará falta un adaptador (por ejemplo, enlaces o una copia generada en `.claude/skills/` y `.agents/skills/`) o que Municipalidad indique explícitamente qué Skill leer. Esta decisión queda pendiente del Experimento 1.

## Pendiente
Roles definitivos, estrategia de permisos, adaptadores por agente, registro de consumo, recuperación al alcanzar límites y comunicación estructurada entre agentes.
