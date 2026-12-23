# Sistema_multiagente

Un equipo de agentes para todos tus proyectos. Hablas con un PM que planifica y delega.

```
Sistema_multiagente/     <- este repositorio (se comparte)
├── .claude/             agentes, comandos, permisos y aviso de inicio
├── CLAUDE.md            reglas comunes
├── download.py          comprueba, descarga proyectos y crea sus notas
├── INSTALAR.md          guía para que un agente lo configure
├── plantilla-proyecto/  lo que se copia en cada proyecto nuevo
├── plantilla-conocimiento/  lo que se copia en la base de conocimiento
├── tests/               pruebas del aviso de inicio y de download.py
├── conocimiento/        <- ignorado por git, repositorio propio
└── proyectos/           <- ignorado por git
    ├── tfg/             repositorio propio
    └── practica-pln/    repositorio propio
```

## Empezar
Necesitas Python 3.8+, git y [Claude Code](https://code.claude.com/docs/en/setup) con una cuenta que lo incluya (el plan gratuito no). `gh` es opcional, para PR, issues y crear repositorios.

1. Clona este repositorio y entra en la carpeta.
2. Prepara tus proyectos de una de estas dos formas:
   - **Con el script**: `python3 download.py URL1 URL2` (en Windows, `py download.py ...`). Comprueba las herramientas y clona tus repositorios. También acepta `usuario/repo`, y `--nuevo nombre` para empezar uno vacío (ver [Proyectos nuevos](#proyectos-nuevos)).
   - **Con un agente**: abre `claude` y escribe "sigue INSTALAR.md". Te guía y resuelve los fallos.
3. Ejecuta `claude` **en la raíz**, no dentro de un proyecto, y escribe `/nuevo-proyecto <nombre>` para configurarlo.

El script no modifica los repositorios que clona: las notas de los agentes van en `conocimiento/`. Si tienes varios repositorios, apúntalos en `proyectos.txt` (uno por línea) y ejecuta `python3 download.py` sin nada más; sirve también para montar otro ordenador.

Si vienes de la versión anterior, mueve a mano tus `contexto.md`, `plan.md` y `decisiones.md` de `docs/` a `conocimiento/projects/<nombre>/` (el plan, a `tasks/`; los otros dos, a `metodologia/`), en lugar de los vacíos que crea el script.

Para trabajar, di el proyecto: "vamos con el tfg". Para actualizar los agentes: `git pull` en la raíz; no toca tus proyectos.

## Proyectos nuevos
`python3 download.py --nuevo tfg` crea esta base, con su propio git:

```
tfg/
├── .github/workflows/tests.yml  pasa los tests en GitHub
├── data/                        su contenido no se sube
├── notebooks/
├── reports/                     experiments.md y bibliography/
├── scripts/
├── src/
├── tests/
└── .gitignore, README.md, pyproject.toml
```

Añade carpetas opcionales con `--con`, que se puede repetir: `--nuevo tfg --con prompts --con configs`. Admite `prompts`, `configs`, `models` (su contenido no se sube) y `results`. Para usar el proyecto hace falta [uv](https://docs.astral.sh/uv/).

## Base de conocimiento
`conocimiento/` guarda las notas en Markdown. Se crea sola con `download.py`.

```
conocimiento/
├── journal/2026-W52.md     qué se ha hecho cada semana
├── metodologia/            cómo trabajan los agentes, y plantillas de nota
└── projects/tfg/           mismo nombre que en proyectos/
    ├── metodologia/        contexto, decisiones y reglas del proyecto
    ├── tasks/              plan con hitos y una nota por tarea
    ├── research/           informes que pidas
    └── artifacts/          PDF, presentaciones, figuras, Excel
```

Para verla en Obsidian: **Abrir carpeta como bóveda** y elige `conocimiento/`. No necesita plugins, y los agentes funcionan igual sin Obsidian.

El PM apunta cada avance en su tarea y en el journal; si no hay tarea relacionada, te propone abrir una. La semana se cierra con `/cerrar-semana`, o la cierra él al ver que ya ha pasado.

## Copia de seguridad
Lo que hay en `proyectos/` y en `conocimiento/` **no se sube con este repositorio**. Cada proyecto, y la base de conocimiento, solo está a salvo cuando tiene su propio repositorio en GitHub y has hecho push. El de `conocimiento/`, mejor privado. No uses `git clean` con `-x` en la raíz: puede borrarlos.

## Agentes
| Agente | Hace | No hace |
|---|---|---|
| `pm` | Habla contigo, planifica, delega y comprueba | Escribir código |
| `investigador` | Busca y resume fuentes | Guardar archivos |
| `developer` | Escribe, prueba y ejecuta código | Commits |
| `revisor-codigo` | Busca errores y fugas de datos | Corregirlos |
| `revisor-memoria` | Revisa argumento, cifras y citas | Reescribir por ti |
| `documentalista` | Escribe informes, cierres de semana y ordena la base de conocimiento | Código ni texto de la memoria |
| `git` | Clona repositorios; commits, ramas, push, PR, issues en cada uno | Actuar sin tu visto bueno |

Parte de estos límites son instrucciones, no bloqueos. Las formas habituales de commit, push y los principales cambios en GitHub piden permiso (ver `.claude/settings.json`). Lee lo que apruebas, sobre todo **a qué repositorio va**.

## Qué decirle al PM
- "Clona https://github.com/usuario/repo"
- "¿Qué hago hoy? Tengo dos horas" (mira todos los proyectos)
- "En el tfg, implementa el baseline de un solo agente"
- "Se me ha ocurrido añadir un cuarto agente, ¿merece la pena?"
- "Prepárame la reunión con el tutor"
- "Hazme un informe sobre métricas de resumen automático"
- "Guarda esto y súbelo"

## Comandos
| Comando | Cuándo |
|---|---|
| `/nuevo-proyecto tfg` | Al empezar o incorporar un proyecto |
| `/buscar-fuentes debate multiagente en resumen automático` | Al explorar un tema |
| `/experimento 3 agentes frente a 1 con igual presupuesto` | En cada prueba |
| `/defensa src/orquestador.py` | Antes de entregar o de ver al tutor |
| `/cerrar-semana` | Al acabar la semana |

## Sin PM
Para algo rápido, `claude --agent developer` te deja hablar directamente con el desarrollador. Para usar Claude Code normal, quita la línea `"agent": "pm"` de `.claude/settings.json`.

## Ajustarlo
- Reglas comunes en `CLAUDE.md`; cada agente en `.claude/agents/`. Si un proyecto necesita reglas propias, ponlas en `conocimiento/projects/<nombre>/metodologia/`.
- Cada delegación gasta uso de tu plan. Si el PM delega demasiado, díselo o ajústalo en `pm.md`.
