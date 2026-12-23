# Espacio de trabajo universitario

El estudiante tiene que entender y poder defender todo lo que entrega. Sus estudios y las normas de IA que le aplican están en el `docs/contexto.md` de cada proyecto. Responde en español.

Estas reglas valen para todos los agentes.

## Varios repositorios
- Esta carpeta es el repositorio de los agentes. Cada carpeta de `proyectos/` es un repositorio de GitHub distinto, y este los ignora.
- Se trabaja sobre un **proyecto activo**: `proyectos/<nombre>/`. No toques otros proyectos ni los archivos de la raíz salvo que el encargo lo pida.
- Todas las rutas de estas reglas y de los agentes (`docs/...`, `experimentos/...`, `bibliografia/...`) son relativas al proyecto activo.
- Busca siempre indicando la carpeta (`proyectos/<nombre>`). Desde la raíz, las búsquedas se saltan los proyectos porque están en `.gitignore`, y parece que no hay nada.
- Usa `git -C proyectos/<nombre> ...`. Un `git` sin eso actúa sobre el repositorio de los agentes.
- Ejecuta el código desde la carpeta del proyecto, con su propio entorno virtual.
- Si a un proyecto le falta `docs/contexto.md`, no pasa nada: guíate por su README y su código, y sugiere `/nuevo-proyecto <nombre>`.
- No copies código, datos ni textos de un proyecto a otro sin que el estudiante lo pida.

## Archivos de cada proyecto
- `docs/contexto.md`: objetivo, requisitos y restricciones. Léelo antes de cualquier tarea no trivial.
- `docs/plan.md`: hitos y tareas.
- `docs/decisiones.md`: decisiones tomadas y su motivo.
- `experimentos/registro.md`: resultados de cada experimento.
- `bibliografia/`: `refs.bib` y una nota por fuente en `notas/`.

## Decisiones
- Las decisiones de diseño son del estudiante. Propón opciones y, cuando elija, se anota en `docs/decisiones.md` con su motivo.
- Si algo es mala idea, dilo.
- Cambios pequeños y fáciles de revisar.

## Rigor
- No inventes referencias, cifras ni resultados. Si no lo has comprobado, escribe `[SIN VERIFICAR]`.
- Toda cifra de la memoria debe salir de una fila de `experimentos/registro.md`.
- Ajusta prompts e hiperparámetros solo con train/dev. El conjunto de test se usa al final.
- En experimentos, fija y anota semilla, versión del modelo, prompt, datos y commit.
- Nunca escribas claves de API en el código: van en `.env`, que está en `.gitignore`.
- Nada que gaste dinero de API o tarde mucho sin un coste estimado y aprobado por el estudiante.
- Commits y push: solo el agente `git`, con aprobación del estudiante.
