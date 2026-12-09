# Protocolo universal de Ciudad Editorial

Estado: control en cadena, misión compartida y confiabilidad del conocimiento **aprobados** por JP. Campos del sobre y máquina de estados **propuestos** (v0.2, revisados con las observaciones técnicas de Codex del 9 de diciembre); sin validador implementado. Consolidado el 9 de diciembre de 2026.

Formatos: Markdown para instrucciones humanas y de agentes; JSON para intercambio estructurado y validaciones.

## 1. Unidad de propósito (aprobado)
Toda casa debe conocer: el propósito de Ciudad Editorial, el objetivo del proyecto, su contribución al resultado, sus responsabilidades, los límites de su función, qué necesita recibir, qué debe entregar y cómo verificar su trabajo. Estos puntos se documentan con la [plantilla universal de casa](plantillas/casa/AGENTS.md).

Se busca autonomía dentro de responsabilidades definidas, no saturación de restricciones. Las casas eligen métodos autorizados, pero no cambian unilateralmente los requisitos del proyecto.

## 2. Misión compartida: ficha central del proyecto (aprobado)
Cada libro que ingresa tiene una ficha central que todas las casas pueden consultar: libro, concepto investigado, objetivo, producto esperado, etapa activa y responsabilidad de cada casa. Conocer el proyecto no implica activar todos los agentes ni entregarles el libro completo. Contrato borrador: [esquemas/ficha-proyecto.schema.json](esquemas/ficha-proyecto.schema.json).

## 3. Control de calidad en cadena (aprobado)
Cada casa receptora es punto de control de la entrega anterior, en modo manual o automatizado:
1. Recibir la entrega.
2. Identificar la misión.
3. Comprender el trabajo realizado anteriormente.
4. Verificar que los requisitos de entrada estén completos.
5. Aceptar o devolver con observaciones.
6. Ejecutar la función propia.
7. Comprobar el resultado.
8. Entregar evidencias a la siguiente casa.

Ejemplos: si Investigación recibe material incompleto de Biblioteca, lo devuelve antes de continuar; si Editorial recibe una investigación sin fuentes o conclusiones suficientes, solicita correcciones. Cada casa verifica lo necesario para su función, sin repetir la labor anterior. Auditoría conserva la revisión integral e independiente. Una casa puede revisar su propio trabajo, pero no otorgarse una aprobación independiente cuando esta sea obligatoria.

## 4. Sobre de comunicación (propuesto, v0.2)
Cada tarea viaja en un sobre. Contrato borrador: [esquemas/entrega.schema.json](esquemas/entrega.schema.json). La versión 0.2 incorpora la revisión técnica de Codex del 9 de diciembre de 2026.

| Campo | Contenido | Obligatorio |
|---|---|---|
| `version_protocolo` | Versión de este protocolo | Siempre |
| `proyecto_id`, `mision_id`, `tarea_id` | Identificadores no vacíos y jerárquicos: `disciplina`, `disciplina/M001`, `disciplina/M001/T001` | Siempre |
| `casa_origen`, `casa_destino` | Casas involucradas | Siempre |
| `objetivo` | Qué se busca | Siempre |
| `productor` | Agente o persona y casa que produjo el trabajo | Siempre |
| `validador` | Agente o persona y casa que valida | En `approved` y `completed` |
| `validacion_independiente_obligatoria` | Si es verdadero, el validador no puede ser el productor | Cuando corresponda |
| `entradas`, `requisitos` | Qué se recibe y qué debe cumplirse | Recomendado |
| `entregables`, `evidencias` | Rutas o referencias; `sha256` de 64 caracteres hexadecimales cuando se use | Al menos uno de cada en `review`, `approved` y `completed` |
| `motivo` | Causa del bloqueo, la corrección, el rechazo o la cancelación | En `blocked`, `rework`, `rejected` y `cancelled` |
| `decision_reanudacion` | Quién autorizó, cuándo y por qué volver a ejecutar una tarea rechazada | Para salir de `rejected` |
| `punto_recuperacion` | Último estado válido para reanudar | En `running`, `paused` y `blocked` |
| `versiones_documentos` | Versión de cada `AGENTS.md` y Skill usada | Siempre |
| `transiciones` | Historial: estado anterior, nuevo, fecha, responsable y motivo | Siempre, con al menos una |
| `errores`, `observaciones`, `proximo_paso` | Incidencias y notas | Opcional |

La [ficha central del proyecto](esquemas/ficha-proyecto.schema.json) agrupa las misiones y sus tareas por identificador, y lleva el estado general del proyecto y sus requisitos obligatorios.

Algunas reglas no se pueden expresar en JSON Schema (independencia del validador, transiciones permitidas, tareas duplicadas, prefijos de identificadores). Están listadas en `x-reglas-de-codigo` de cada esquema y se comprobarán con código en la Fase 1.

## 5. Máquina de estados (propuesto, v0.2)
El estado de cada **tarea** se separa del estado general del **proyecto**.

### Estados de tarea
| Estado | Significado | Equivalencias en documentos anteriores |
|---|---|---|
| `pending` | Registrada, aún no inicia | programado |
| `running` | En ejecución | en curso |
| `paused` | Detenida por cierre de ventana o decisión; reanudable desde `punto_recuperacion` | pausado |
| `blocked` | No puede continuar sin una corrección externa o una decisión | impedimento |
| `review` | Ejecución terminada, esperando validación | finalizado (sin validar) |
| `rework` | Necesita correcciones; vuelve a la casa responsable sin decisión adicional | requiere correcciones |
| `rejected` | Rechazada por defecto de fundamento; requiere una decisión explícita antes de volver a ejecutarse | rechazado |
| `approved` | Validada por quien corresponde | aprobado |
| `completed` | Aprobada y entregada a la siguiente casa | — |
| `cancelled` | Anulada; no se ejecutará | — |

### Transiciones permitidas de una tarea
| De | A | Responsable | Condición |
|---|---|---|---|
| `pending` | `running` | Municipalidad (Delegación) | Entradas verificadas por la casa receptora |
| `running` | `paused` | Municipalidad (Calendario) o JP | Se guarda `punto_recuperacion` |
| `running` | `blocked` | Casa responsable | Se registra `motivo` |
| `running` | `review` | Casa responsable | Entregables y evidencias presentes |
| `paused` | `running` | Municipalidad o JP | Reanuda desde `punto_recuperacion`, sin repetir trabajo válido |
| `blocked` | `running` | Municipalidad | Causa resuelta y registrada |
| `review` | `approved` | Validador (Auditoría cuando la validación independiente es obligatoria) | Validador distinto del productor cuando corresponda |
| `review` | `rework` | Validador | `motivo` con las correcciones esperadas |
| `review` | `rejected` | Validador | `motivo` con el defecto de fundamento |
| `rework` | `running` | Casa responsable | Corrige solo lo observado |
| `rejected` | `pending` | Municipalidad con autorización de JP cuando exceda su mandato | Existe `decision_reanudacion` |
| `approved` | `completed` | Municipalidad (Delegación) | Traspaso a la siguiente casa registrado |
| cualquiera salvo `completed` | `cancelled` | JP, o Municipalidad dentro de su mandato | `motivo` registrado |

Recuperación: tras una interrupción, la tarea vuelve a `running` desde su `punto_recuperacion`; si no existe uno válido, pasa a `blocked`. Nunca se reinicia un trabajo ya aprobado.

### Estados del proyecto
`pending`, `running`, `paused`, `blocked`, `review` (validación final), `completed` y `cancelled`. Reglas:
- Municipalidad no puede cerrar un proyecto (`completed`) mientras exista un requisito obligatorio sin cumplir o una tarea obligatoria que no esté en `approved` o `completed`.
- Solo JP cancela un proyecto.
- Ejecución terminada no equivale a aprobación.

Los casos de prueba que debe superar el futuro validador están en [esquemas/CASOS-DE-PRUEBA.md](esquemas/CASOS-DE-PRUEBA.md).

## 6. Confiabilidad del conocimiento (aprobado)
Todo agente distingue cuatro fuentes:
| Fuente | Origen | Cuidado |
|---|---|---|
| General | Entrenamiento del modelo | Puede ser incompleta o desactualizada |
| Documental | Libros y materiales disponibles | Preservar referencias |
| Actualizada | Investigación externa verificable | Citar fuente y fecha |
| Experimental | Pruebas del Laboratorio | Citar experimento y evidencia |

Las recomendaciones importantes indican su fundamento y sus incertidumbres. No inventar fuentes, no asumir que un modelo conoce íntegramente un libro, no presentar hipótesis como hechos y no usar la fecha de corte del modelo como sustituto de investigación actualizada. La seguridad con que responde una IA no garantiza que tenga razón.

## 7. Uso de recursos (aprobado)
No cargar libros completos innecesariamente, no repetir tareas validadas, no activar agentes sin necesidad, no usar IA para operaciones deterministas cuando existan herramientas adecuadas, limitar el contexto, registrar consumo cuando sea posible, respetar presupuestos y evitar cobros no autorizados. Si un agente alcanza su límite, guardar el estado y evaluar pausar o transferir la misión a otro agente autorizado.
