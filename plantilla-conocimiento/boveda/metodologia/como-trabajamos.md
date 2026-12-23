# Cómo trabajamos

Cómo se usan las notas de esta bóveda. Las reglas y quién escribe cada cosa están en el `CLAUDE.md` de la raíz del sistema de agentes, que manda si algo choca. Lo propio de un proyecto va en su carpeta `metodologia/`.

## Tareas
- Una nota por tarea en `projects/<nombre>/tasks/`, a partir de `metodologia/plantillas/tarea.md`.
- Nombre: `T-001-descripcion-corta.md`, en minúsculas, sin tildes y con guiones. El número es el siguiente al más alto de ese proyecto. El nombre no cambia aunque cambie el título, para no romper enlaces.
- `estado`: `pendiente`, `en curso`, `bloqueada` o `terminada`. Si está bloqueada, el registro dice por qué.
- Una tarea es un resultado comprobable, no una sesión de trabajo. Pasa a `terminada` cuando se cumple su criterio.
- Registro: una línea por avance, con fecha, qué se ha hecho y resultado. Los fallos también.
- `plan.md` solo tiene hitos y fechas. El avance está en las tareas.

## Journal
- Una nota por semana ISO, de lunes a domingo: `journal/AAAA-Wnn.md`, a partir de `metodologia/plantillas/semana.md`. El año es el ISO, no el natural: el 1 de enero de 2027 pertenece a `2026-W53`.
- La nota se crea con el primer avance de la semana. Si hay una anterior, lleva bajo el título `Viene de [[journal/AAAA-Wnn]]`, con la última que exista.
- Un apartado por día con trabajo (`### 2026-12-23, miércoles`) y una línea por avance, enlazada a su tarea. El detalle va en la tarea, no aquí. Lo que no tiene tarea se marca como "sin tarea".
- Al acabar la semana se rellena el cierre y `estado` pasa a `cerrada`. Si se trabaja más esa misma semana, se reabre y se rehace el cierre.
- Las semanas sin trabajo no tienen nota.

## Research y artifacts
- `research/`: informes en `.md` pedidos por el estudiante, a partir de `metodologia/plantillas/informe.md`. Nombre: `AAAA-MM-DD-tema.md`.
- `artifacts/`: lo que pida generar que no sea `.md` ni código, como PDF, presentaciones, figuras o Excel. Nombre: `AAAA-MM-DD-descripcion.ext`.
- Los dos se enlazan desde el registro de la tarea que los originó.

## Enlaces
Con la ruta desde la raíz de la bóveda, porque nombres como `contexto.md` se repiten: `[[projects/tfg/tasks/T-001-baseline|T-001]]`. Dentro de una tabla, la barra se escribe `\|`. Los archivos de `proyectos/` están fuera de la bóveda: se nombran con su ruta, sin wikilink.
