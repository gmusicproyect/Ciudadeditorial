# Protocolo universal de Ciudad Editorial

Estado: control en cadena, misión compartida y confiabilidad del conocimiento **aprobados** por JP. Campos del sobre y máquina de estados **propuestos**; sin validador implementado. Consolidado el 9 de diciembre de 2026.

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

## 4. Sobre de comunicación (propuesto)
Cada instrucción y entrega lleva estos campos. Contrato borrador: [esquemas/entrega.schema.json](esquemas/entrega.schema.json).

| Campo | Contenido |
|---|---|
| `version_protocolo` | Versión de este protocolo |
| `proyecto_id`, `mision_id`, `tarea_id` | Identificadores estables |
| `casa_origen`, `casa_destino` | Casas involucradas |
| `objetivo` | Qué se busca |
| `entradas`, `requisitos` | Qué se recibe y qué debe cumplirse |
| `entregables`, `evidencias` | Qué se entrega y cómo se demuestra (rutas o referencias, con hash cuando corresponda) |
| `estado` | Ver sección 5 |
| `errores`, `observaciones` | Incidencias y notas |
| `proximo_paso` | Qué sigue |
| `versiones_documentos` | Versión de `AGENTS.md` y Skills usadas |
| `responsable_validacion` | Quién valida (nunca quien produjo, si la validación es obligatoria) |
| `punto_recuperacion` | Último estado válido para reanudar |

## 5. Máquina de estados unificada (propuesto)
Une los estados del contexto maestro con los ya aprobados en Calendario y Auditoría. Se implementará con un validador técnico.

| Estado | Equivalencias existentes | Significado |
|---|---|---|
| `pending` | programado | Registrado, aún no inicia |
| `running` | en curso | En ejecución |
| `paused` | pausado | Detenido por cierre de ventana o decisión; reanudable desde `punto_recuperacion` |
| `blocked` | impedimento | No puede continuar sin una corrección o decisión |
| `review` | finalizado (sin validar) | Ejecución terminada, esperando validación |
| `rejected` | requiere correcciones / rechazado | Devuelto a la casa responsable con observaciones |
| `approved` | aprobado | Validado por quien corresponde |
| `completed` | cierre institucional | Misión cerrada por Municipalidad con informe de Auditoría |

Transiciones permitidas: `pending → running`; `running → paused | blocked | review`; `paused → running`; `blocked → running`; `review → approved | rejected`; `rejected → running`; `approved → completed`. Regla: ejecución terminada (`review`) no equivale a aprobación.

Pendiente de decisión: si `rejected` debe distinguir entre "requiere correcciones" y "rechazado por fundamento", como hace Auditoría Institucional.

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
