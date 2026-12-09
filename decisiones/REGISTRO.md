# Registro central de decisiones — Ciudad Editorial

Fuente única del estado de cada decisión. Los demás documentos desarrollan el detalle y enlazan aquí; si hay contradicción, se registra y se eleva a JP.

Estados: **propuesto** (planteado, sin aprobación), **aprobado** (aprobado por JP; puede ser conceptual), **implementado** (existe y funciona, con evidencia), **verificado** (comprobado experimentalmente en el Laboratorio). Aprobado no equivale a implementado.

Para agregar una decisión: una fila nueva con fecha, decisión en una línea, estado y enlace al documento que la desarrolla. Cambiar de estado requiere evidencia (para implementado o verificado) o aprobación de JP (para aprobado).

## Identidad y gobierno
| Fecha | Decisión | Estado | Documento |
|---|---|---|---|
| 2026-12-09 | Identidad, filosofía y fundamentos bíblicos de Ciudad Editorial | aprobado | [MISION.md](../MISION.md) |
| 2026-12-09 | Nombres oficiales: Ciudad Editorial (infraestructura), Hábitos 365 (primer producto), Brújula (compañero de estudio), Municipalidad (coordinación) | aprobado | [MISION.md](../MISION.md) |
| 2026-12-09 | Repositorio oficial `gmusicproyect/Ciudadeditorial`, rama `main` | aprobado | — |
| 2026-12-09 | Pasar el repositorio a privado antes de incorporar más documentación interna o material bibliográfico | aprobado, pendiente de ejecutar por JP | — |
| 2026-12-08 | Municipalidad y sus Skills de Planificación, Delegación, Evaluación de Propuestas y Calendario | aprobado | [municipalidad/AGENTS.md](../municipalidad/AGENTS.md) |
| 2026-12-09 | Auditoría como Casa 5 con independencia funcional; Municipalidad verifica el cierre con sus informes; una sola auditoría | aprobado | [casas/auditoria/AGENTS.md](../casas/auditoria/AGENTS.md) |
| 2026-12-09 | Roles de trabajo actuales: Claude Code ingeniero, Codex auditoría técnica, Cursor código pesado | aprobado | [fabrica-de-agentes/AGENTS.md](../fabrica-de-agentes/AGENTS.md) |

## Organización y flujo
| Fecha | Decisión | Estado | Documento |
|---|---|---|---|
| 2026-12-09 | Macroflujo de seis casas y organismos transversales bajo demanda | aprobado (conceptual) | [MISION.md](../MISION.md) |
| 2026-12-09 | Unidad de propósito y ficha central de proyecto | aprobado | [PROTOCOL.md](../PROTOCOL.md) §1-2 |
| 2026-12-09 | Control de calidad en cadena | aprobado | [PROTOCOL.md](../PROTOCOL.md) §3 |
| 2026-12-09 | Plantilla universal de casa de diez secciones (5 componentes + 7 elementos) | aprobado | [plantillas/casa/AGENTS.md](../plantillas/casa/AGENTS.md) |
| 2026-12-08 | Estándar de siete elementos para diseñar casas | aprobado, integrado en la plantilla | [evaluacion-de-propuestas](../municipalidad/skills/evaluacion-de-propuestas/SKILL.md) |
| 2026-12-09 | Estándar documental: `AGENTS.md`, `skills/<nombre>/SKILL.md`, `manifest.json`, `schema.json`; migración con historial | aprobado | [AGENTS.md](../AGENTS.md) |
| 2026-12-09 | Campos del sobre de comunicación | propuesto | [PROTOCOL.md](../PROTOCOL.md) §4 |
| 2026-12-09 | Máquina de estados unificada de ocho estados | propuesto | [PROTOCOL.md](../PROTOCOL.md) §5 |
| 2026-12-09 | Confiabilidad del conocimiento: cuatro fuentes | aprobado | [PROTOCOL.md](../PROTOCOL.md) §6 |
| 2026-12-08 | Trabajar un libro a la vez; tareas independientes del mismo libro permitidas | aprobado | [delegacion-y-supervision](../municipalidad/skills/delegacion-y-supervision/SKILL.md) |
| 2026-12-08 | Ficha de validación bíblica de ocho puntos y contraste de tres perspectivas | aprobado | [auditoria-institucional](../casas/auditoria/skills/auditoria-institucional/SKILL.md) |
| 2026-12-08 | Comentarios bíblicos candidatos; ninguno adoptado | propuesto | [registro](../municipalidad/registros/evaluacion-comentarios-biblicos.md) |

## Operación y recursos
| Fecha | Decisión | Estado | Documento |
|---|---|---|---|
| 2026-12-08 | Ventana nocturna automática de 22:00 a 10:00, America/Santiago | aprobado | [calendario-y-priorizacion](../municipalidad/skills/calendario-y-priorizacion/SKILL.md) |
| 2026-12-09 | Dos modos: supervisado y autónomo | aprobado | [fabrica-de-agentes/AGENTS.md](../fabrica-de-agentes/AGENTS.md) |
| 2026-12-09 | Independencia de proveedor; agentes completos por terminal | aprobado (dirección) | [fabrica-de-agentes/AGENTS.md](../fabrica-de-agentes/AGENTS.md) |
| 2026-12-09 | Activación de agentes bajo demanda | aprobado | [PROTOCOL.md](../PROTOCOL.md) §7 |
| 2026-12-09 | Aprovechar suscripciones existentes; DeepSeek no obligatorio | aprobado | [fabrica-de-agentes/AGENTS.md](../fabrica-de-agentes/AGENTS.md) |
| 2026-12-08 | Servidor dedicado 24 horas (Mac mini o mini PC) | propuesto | [calendario-y-priorizacion](../municipalidad/skills/calendario-y-priorizacion/SKILL.md) |
| 2026-12-09 | Aplicación local DMG como centro de control, después de validar la infraestructura | propuesto (futuro) | [HOJA-DE-RUTA.md](../HOJA-DE-RUTA.md) |

## Biblioteca y memoria
| Fecha | Decisión | Estado | Documento |
|---|---|---|---|
| 2026-12-08 | Diseño rector de Biblioteca | aprobado | [casas/biblioteca/AGENTS.md](../casas/biblioteca/AGENTS.md) |
| 2026-12-08 | Transformación documental segmentada por página y capítulo; herramientas deterministas antes que IA | aprobado | [registro](../casas/biblioteca/registros/transformacion-documental-progresiva.md) |
| 2026-12-08 | PDF originales en Drive, derivados en local, código y documentos en GitHub | aprobado (funcional) | [registro](../casas/biblioteca/registros/protocolo-transformacion-y-respaldo.md) |
| 2026-12-09 | Candidatos documentales: MinerU, Docling, PyMuPDF4LLM, OCRmyPDF/Tesseract; selección por prueba comparativa | aprobado (evaluar) | [exp-04](../laboratorio/experimentos/exp-04-procesamiento-documental.md) |
| 2026-12-09 | La memoria pertenece a la Ciudad, no a los agentes | aprobado | [memoria/ARQUITECTURA.md](../memoria/ARQUITECTURA.md) |
| 2026-12-09 | Memoria en seis niveles; Google Drive como biblioteca central | propuesto, a preservar | [memoria/ARQUITECTURA.md](../memoria/ARQUITECTURA.md) |

## Mejora continua
| Fecha | Decisión | Estado | Documento |
|---|---|---|---|
| 2026-12-08 | Ciclo de tres libros y diagnóstico de causa raíz antes de mejoras ordinarias | aprobado | [evaluacion-de-propuestas](../municipalidad/skills/evaluacion-de-propuestas/SKILL.md) |
| 2026-12-09 | Mejora continua basada en evidencia y biblioteca experimental | aprobado | [innovacion/AGENTS.md](../innovacion/AGENTS.md) |
| 2026-12-09 | Protocolo de evaluación y adquisición de conocimiento | aprobado (conceptual) | [innovacion/AGENTS.md](../innovacion/AGENTS.md) |
| 2026-12-09 | Excelencia y madurez tecnológica (MANTENER, MEJORAR, INVESTIGAR, ESPERAR, REEMPLAZAR) | aprobado | [innovacion/AGENTS.md](../innovacion/AGENTS.md) |
| 2026-12-09 | Frecuencias del Observatorio: semanal, mensual y alertas | propuesto | [innovacion/AGENTS.md](../innovacion/AGENTS.md) |
| 2026-12-09 | No incorporar OpenMAIC completo; adaptar solo componentes útiles | aprobado | [investigaciones/REGISTRO.md](../investigaciones/REGISTRO.md) |

## Implementado
| Fecha | Elemento | Estado | Evidencia |
|---|---|---|---|
| 2026-12-01 | Aplicación Hábitos 365 con 365 días y versículos RV1909 validados | implementado | Código en la raíz; [ficha](../proyectos/habitos-365/FICHA.md) |
| 2026-12-04 | Materialización técnica de M004 (rama sin fusionar) | implementado en rama; experimento no ejecutado | [antecedente](../laboratorio/antecedentes/m004.md) |

No hay elementos de la infraestructura de Ciudad Editorial implementados ni verificados experimentalmente a la fecha.
