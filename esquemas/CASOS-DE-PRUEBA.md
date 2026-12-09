# Casos de prueba del validador (Fase 1)

Fecha: 9 de diciembre de 2026. Estado: **propuesto**. Son los casos que el validador debe superar en la Fase 1; todavía no existe validador ni motor de automatización, y nada de esto está implementado.

Cada caso se implementará como un archivo JSON de ejemplo con su resultado esperado. "Esquema" indica que el JSON Schema ya puede detectarlo; "código" indica una regla de `x-reglas-de-codigo` que necesita el validador.

| # | Caso | Ejemplo | Resultado esperado | Detecta |
|---|---|---|---|---|
| 1 | Entrega válida | Tarea en `review` con identificadores jerárquicos, productor, entregable con SHA-256 válido, evidencia, versiones de documentos y transición registrada | Aceptada | Esquema |
| 2 | Entrega sin evidencias | Igual al caso 1 con `evidencias` vacío | Rechazada: faltan evidencias | Esquema |
| 3 | Entrega incompleta | Sin `productor`, con `tarea_id` vacío o sin `versiones_documentos` | Rechazada: campos obligatorios | Esquema |
| 4 | Aprobación sin autorización | `approved` sin `validador`, o con validador igual al productor cuando la validación independiente es obligatoria | Rechazada | Esquema (falta validador) y código (independencia) |
| 5 | Transición inválida | Historial `pending → approved`, o `rejected → running` sin `decision_reanudacion` | Rechazada: transición no permitida | Código |
| 6 | Tarea duplicada | Dos sobres activos con el mismo `tarea_id`, o la misma tarea dos veces en la ficha | Rechazada | Esquema (ficha, `uniqueItems`) y código (sobres) |
| 7 | Recuperación tras interrupción | Tarea `running` interrumpida: se reanuda desde `punto_recuperacion` sin repetir segmentos aprobados; sin punto válido pasa a `blocked` | Reanudación correcta; ningún entregable aprobado se regenera | Código |
| 8 | Rechazo corregible | `review → rework` con `motivo` → `running` → `review` → `approved` | Aceptado; el historial conserva el ciclo de corrección | Esquema y código |
| 9 | Rechazo definitivo | `review → rejected` con `motivo`; intento de `rejected → pending` sin `decision_reanudacion`; después con decisión de JP | Rechazado sin decisión; aceptado con ella | Código |

Casos adicionales sugeridos por los esquemas:
- SHA-256 con formato inválido: rechazado (esquema).
- Tarea en `running`, `paused` o `blocked` sin `punto_recuperacion`: rechazada (esquema).
- Proyecto en `completed` con un requisito obligatorio sin cumplir o sin evidencia: rechazado (esquema de la ficha).
- `mision_id` que no empieza con `proyecto_id`: rechazado (código).

Comprobación previa realizada el 9 de diciembre de 2026: con una biblioteca estándar de JSON Schema, fuera del repositorio y sin agregar dependencias, los casos 1 a 4 (parte de esquema) y los adicionales de SHA-256, punto de recuperación y proyecto incompleto dieron el resultado esperado. Es una revisión de los borradores, no una implementación.
