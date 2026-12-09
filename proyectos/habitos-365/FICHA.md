# Ficha de proyecto — Hábitos 365

Fecha: 9 de diciembre de 2026. Estado: **implementado** (aplicación web operativa en la raíz del repositorio). Esta ficha registra decisiones; no autoriza cambios en la aplicación. Durante la Fase 0 el código y los datos de la app no se modifican.

## Identidad
Hábitos 365 es el primer producto y proyecto piloto de Ciudad Editorial. Brújula es su compañero de estudio. En el código la app todavía se presenta como "Libros 365" y el paquete se llama `365-dias`; unificar el nombre visible queda pendiente de autorización porque modifica la aplicación.

## Objetivo
Transformar conocimiento en aprendizajes diarios aplicables, no limitarse a resumir. Cada aprendizaje contribuye a comprender, practicar y servir.

## Fuente
*365 Hábitos Simples e Poderosos*, Paulo Houch (portugués de Brasil). El contenido de la app es una reescritura en español, no una copia literal; cada día indica "Basado en el hábito N".

## Decisiones editoriales vigentes (registradas desde el código y el historial)
No reabrir automáticamente contenidos ya aprobados.
- Recorrido diario: entender → reflexionar → aplicar → cerrar → repasar.
- Campos por día: título, idea, por qué, reflexión, acción de hoy, disparador, error común, repaso, versículo con referencia y puente, categoría y fuente (`src/book-days.json`).
- Texto bíblico Reina-Valera 1909 (dominio público), con versículos validados contra un registro y ortografía modernizada controlada (`scripts/`).
- Español latinoamericano con tú; el validador rechaza el voseo (`scripts/validate-day.py`).
- Control de similitud entre días para evitar repeticiones (umbral 0,9 en disparador, error común y acción).
- Inicio en la biblioteca por categorías; el libro abre en el día de hoy. Progreso y diario en `localStorage`.

## Del contexto maestro, aún no verificado en la app
- Recuperación de aprendizajes a 7 y 30 días: no se encontró en el código revisado el 9 de diciembre (existe un repaso diario).
- Brújula como personaje con estilos amigable, formal y desafiante: no implementado. Definición en [Experiencia de Aprendizaje](../../casas/experiencia-aprendizaje/AGENTS.md).

## Tareas abiertas
| Prioridad | Tarea | Responsable | Estado |
|---|---|---|---|
| Alta | Revisión de derechos de autor del contenido derivado del libro de Paulo Houch | [Derechos de Autor](../../casas/derechos-de-autor/AGENTS.md), con asesoría especializada si corresponde | Pendiente |
| Alta | Pasar el repositorio a privado | JP | Pendiente |
| Media | Contrastar las decisiones editoriales de la app con la plantilla de la Casa Editorial | Editorial | Pendiente |
