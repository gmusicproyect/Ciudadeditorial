# Instrucciones para agentes — repositorio Ciudadeditorial

Este repositorio contiene dos cosas:
1. **Ciudad Editorial**: documentación institucional (misión, protocolos, casas, Skills, decisiones). Empieza por [MISION.md](MISION.md).
2. **Hábitos 365**: la aplicación web operativa en la raíz (`index.html`, `src/`, `public/`, `scripts/`). Su ficha está en [proyectos/habitos-365/FICHA.md](proyectos/habitos-365/FICHA.md).

## Reglas obligatorias
- No modificar el código de Hábitos 365 ni sus datos sin autorización expresa de JP.
- No instalar dependencias ni repositorios externos sin autorización.
- No fusionar ramas sin autorización de JP. Todo cambio entra por pull request revisado.
- Distinguir siempre **propuesta**, **aprobado**, **implementado** y **verificado experimentalmente**. No declarar implementado lo que solo está documentado. El estado de cada decisión está en [decisiones/REGISTRO.md](decisiones/REGISTRO.md).
- No subir credenciales, libros protegidos ni información privada.
- Cargar solo el contexto necesario: lee el `AGENTS.md` de la casa en la que trabajas y las Skills que tu tarea requiere, no todo el repositorio.

## Mapa
| Ruta | Contenido |
|---|---|
| `MISION.md` | Identidad, filosofía, organización |
| `PROTOCOL.md` | Comunicación entre casas, control en cadena, estados, confiabilidad del conocimiento |
| `HOJA-DE-RUTA.md` | Fases y puertas |
| `decisiones/REGISTRO.md` | Fuente única del estado de las decisiones |
| `municipalidad/`, `casas/`, `laboratorio/`, `fabrica-de-agentes/`, `innovacion/` | Un `AGENTS.md` rector por organismo y sus `skills/<nombre>/SKILL.md` |
| `memoria/` | Arquitectura de memoria |
| `investigaciones/` | Registro de investigaciones tecnológicas |
| `plantillas/` | Plantilla universal de casa |
| `esquemas/` | Contratos JSON (borradores) |
| `proyectos/` | Fichas de proyecto |

Las Skills institucionales en `*/skills/` no se cargan automáticamente en ningún agente; ver [fabrica-de-agentes/AGENTS.md](fabrica-de-agentes/AGENTS.md).
