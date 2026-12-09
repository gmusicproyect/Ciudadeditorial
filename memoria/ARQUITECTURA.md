# Arquitectura de memoria — Ciudad Editorial

Fecha: 9 de diciembre de 2026. Estado: principio "la memoria pertenece a la Ciudad" **aprobado**; los seis niveles y la distribución Mac, Google Drive y GitHub están **propuestos**. Arquitectura física, indexación, sincronización y recuperación **pendientes de diseño y prueba**.

## Principio
La memoria pertenece a Ciudad Editorial, no a los agentes. Debe permitir cambiar de proveedor o agente sin perder conocimiento ni repetir trabajos. Ninguna ejecución carga toda la memoria: cada casa consulta lo pertinente.

## Seis niveles
| Nivel | Contenido | Ubicación prevista |
|---|---|---|
| 1. Institucional | Misión, visión, principios, protocolos, decisiones aprobadas, arquitectura, historial | GitHub: `MISION.md`, `PROTOCOL.md`, `decisiones/` |
| 2. Especializada | `AGENTS.md`, Skills, procedimientos, herramientas autorizadas, aprendizajes y versiones de cada casa | GitHub: `municipalidad/`, `casas/`, organismos transversales |
| 3. Proyectos | Ficha central, libro original, extracciones, Markdown, JSON, investigaciones, referencias, entregables, correcciones, auditorías, versiones, producto final | Fichas en GitHub `proyectos/`; libros y derivados en Mac local y Drive |
| 4. Operativa | Bitácora: agente, casa, fecha, tarea, acciones, recursos, duración, errores, correcciones, resultados, último punto de recuperación | Mac local (pendiente de diseño) |
| 5. Experimental | Hipótesis, experimentos, configuraciones, versiones anteriores, comparaciones, evaluaciones, evidencias, decisiones, mejoras aprobadas y rechazadas | GitHub `laboratorio/` para registros; evidencias pesadas fuera de GitHub |
| 6. Biblioteca de conocimiento | Libros especializados, documentación técnica, publicaciones, investigaciones externas, metodologías, materiales de formación | Google Drive como biblioteca central |

## Almacenamiento complementario (propuesto)
- **Mac local:** entorno principal de trabajo y ejecución; materiales activos, Markdown y JSON de trabajo, automatizaciones. Calendario prevé además un posible servidor dedicado 24 horas (por evaluar).
- **Google Drive:** biblioteca central de conocimiento y respaldo documental: libros autorizados, documentación técnica, investigaciones, resultados, evidencias y copias verificadas. No sustituye por sí solo una estrategia completa de respaldo. Ver [Experimento 8](../laboratorio/experimentos/exp-08-google-drive.md) y el [protocolo de transformación y respaldo](../casas/biblioteca/registros/protocolo-transformacion-y-respaldo.md).
- **GitHub:** ingeniería, código, protocolos, Markdown, Skills, configuraciones no sensibles, esquemas e historial. Nunca credenciales, libros protegidos ni información privada.

## Fuente oficial por tipo de información
Una sola fuente oficial por tipo para evitar versiones contradictorias: decisiones en `decisiones/REGISTRO.md`; protocolos en `PROTOCOL.md` y Skills; originales PDF en Drive; derivados de trabajo en el Mac. Evitar sincronizaciones que dupliquen archivos o generen conflictos.

## Pendiente
Indexación y recuperación documental con referencias verificables, formato de bitácora, permisos de acceso a Drive, política de retención y pruebas de recuperación.
