---
name: cerrar-semana
description: Cierra la nota semanal del journal con lo hecho, lo pendiente, los bloqueos y las decisiones. Úsala cuando el estudiante lo pida o cuando haya semanas anteriores sin cerrar.
argument-hint: "[semana AAAA-Wnn, opcional]"
---

Semana: $ARGUMENTS (si está vacío, las anteriores que sigan abiertas; si no hay ninguna, la actual).

No pidas permiso para cerrar. Por cada semana, de la más antigua a la más reciente:

1. Reúne los hechos: la nota de `conocimiento/journal/`, las tareas que enlaza, las que seguían abiertas al final de esa semana y las decisiones con fecha de esa semana. Añade los commits de cada proyecto, y de la raíz si hubo tareas de `Sistema_multiagente`: `git -C <ruta> log --all --since="<inicio> 00:00" --until="<fin> 23:59:59" --format="%h %ad %an %s" --date=short`.
2. Encarga a `documentalista` rellenar el cierre con esos hechos y poner `estado: cerrada`. No edites el journal mientras tanto.
   - **Hecho**: resultados, enlazados a su tarea. Un commit sin tarea se apunta como tal.
   - **Pendiente para la siguiente**: tareas enlazadas, creadas hasta el fin de esa semana y que seguían abiertas entonces según su registro, aunque hoy estén terminadas.
   - **Bloqueos** y **Decisiones**: si no hay, "Ninguno" o "Ninguna".
3. Comprueba la nota: solo contiene lo que sale de esas fuentes.

No crees la nota de la semana actual, de la próxima ni de semanas saltadas: cada una se crea con su primer avance.

Termina contándome en pocas líneas qué has cerrado, qué queda pendiente y qué no cuadra entre journal, tareas y commits. Propón guardar `conocimiento/` con un commit: pide la propuesta a `git` y espera mi sí. Si `git -C conocimiento remote` no devuelve nada, recuérdame que no hay copia fuera de este ordenador.
