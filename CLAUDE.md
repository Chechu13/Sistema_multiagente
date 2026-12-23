# Espacio de trabajo universitario

El estudiante tiene que entender y poder defender todo lo que entrega. Sus estudios y las normas de IA que le aplican están en el `contexto.md` de cada proyecto. Responde en español.

Estas reglas valen para todos los agentes.

## Varios repositorios
- Esta carpeta es el repositorio de los agentes. Cada carpeta de `proyectos/` es un repositorio de GitHub distinto, y este los ignora. `conocimiento/`, la base de conocimiento, también es un repositorio aparte e ignorado.
- Se trabaja sobre un **proyecto activo**: `proyectos/<nombre>/`. No toques otros proyectos ni los archivos de la raíz salvo que el encargo lo pida.
- `reports/...` y `results/...` son rutas relativas al proyecto activo. Las que empiezan por `conocimiento/` parten de la raíz, y `<nombre>` es el del proyecto activo.
- Busca siempre indicando la carpeta (`proyectos/<nombre>` o `conocimiento`). Desde la raíz, las búsquedas se saltan las dos porque están en `.gitignore`, y parece que no hay nada.
- Usa `git -C proyectos/<nombre> ...`. Un `git` sin eso actúa sobre el repositorio de los agentes.
- Ejecuta el código desde la carpeta del proyecto, con su propio entorno virtual.
- Si a un proyecto le falta su `contexto.md`, no pasa nada: guíate por su README y su código, y sugiere `/nuevo-proyecto <nombre>`.
- No copies código, datos ni textos de un proyecto a otro sin que el estudiante lo pida.
- Las tareas del propio sistema de agentes van en `conocimiento/projects/Sistema_multiagente/`. No tiene carpeta en `proyectos/`: su código es la raíz.

## Base de conocimiento
`conocimiento/` es una bóveda de Obsidian con notas en Markdown y artefactos. El código sigue en `proyectos/`. Si falta, sugiere ejecutar `download.py`.
- `conocimiento/journal/AAAA-Wnn.md`: qué se ha hecho cada semana ISO.
- `conocimiento/metodologia/`: cómo se trabaja, en general.
- `conocimiento/projects/<nombre>/`, con el mismo nombre que en `proyectos/`:
  - `metodologia/`: `contexto.md` (objetivo, requisitos y restricciones), `decisiones.md` (decisiones y su motivo) y reglas propias.
  - `tasks/`: `plan.md` (hitos y fechas) y una nota por tarea.
  - `research/`: informes en `.md`, solo si el estudiante los pide.
  - `artifacts/`: lo que pida generar que no sea `.md` ni código.

Reglas:
- Antes de una tarea no trivial, lee `conocimiento/metodologia/como-trabajamos.md` y la carpeta `metodologia/` del proyecto. Si algo choca con este archivo, manda este archivo.
- En tareas y journal solo escribe el PM. La excepción es lo que él encargue a `documentalista`, como el cierre de semana. Los demás agentes devuelven su informe.
- Las notas de un proyecto no se copian a otro ni a la metodología general sin que el estudiante lo pida.

## Archivos en el repositorio de cada proyecto
- `reports/experiments.md`: resultados de cada experimento.
- `reports/bibliography/`: `refs.bib` y una nota por fuente en `notes/`.
- Compatibilidad: si un proyecto tiene `experimentos/registro.md` o `bibliografia/`, usa esas rutas para todo: registro, salidas en `experimentos/<id>/` y notas en `bibliografia/notas/`. Si no tiene registro, consulta los resultados donde diga su `contexto.md` y propón crear `reports/experiments.md` antes de registrar uno nuevo.

## Decisiones
- Las decisiones de diseño son del estudiante. Propón opciones y, cuando elija, se anota en el `decisiones.md` del proyecto con su motivo.
- Si algo es mala idea, dilo.
- Cambios pequeños y fáciles de revisar.

## Rigor
- No inventes referencias, cifras ni resultados. Si no lo has comprobado, escribe `[SIN VERIFICAR]`.
- Toda cifra de la memoria debe salir de una fila de `reports/experiments.md`.
- Ajusta prompts e hiperparámetros solo con train/dev. El conjunto de test se usa al final.
- En experimentos, fija y anota semilla, versión del modelo, prompt, datos y commit.
- Nunca escribas claves de API en el código: van en `.env`, que está en `.gitignore`.
- Nada que gaste dinero de API o tarde mucho sin un coste estimado y aprobado por el estudiante.
- Commits y push: solo el agente `git`, con aprobación del estudiante.
