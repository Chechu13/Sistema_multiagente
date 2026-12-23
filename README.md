# Sistema_multiagente

Un equipo de agentes para todos tus proyectos. Hablas con un PM que planifica y delega.

```
Sistema_multiagente/     <- este repositorio (se comparte)
├── .claude/             agentes, comandos y permisos
├── CLAUDE.md            reglas comunes
├── download.py          comprueba y descarga proyectos
├── INSTALAR.md          guía para que un agente lo configure
├── plantilla-proyecto/  lo que se copia en cada proyecto nuevo
└── proyectos/           <- ignorado por git
    ├── tfg/             repositorio propio
    └── practica-pln/    repositorio propio
```

## Empezar
Necesitas Python 3.8+, git y [Claude Code](https://code.claude.com/docs/en/setup) con una cuenta que lo incluya (el plan gratuito no). `gh` es opcional, para PR, issues y crear repositorios.

1. Clona este repositorio y entra en la carpeta.
2. Prepara tus proyectos de una de estas dos formas:
   - **Con el script**: `python3 download.py URL1 URL2` (en Windows, `py download.py ...`). Comprueba las herramientas y clona tus repositorios. También acepta `usuario/repo`, y `--nuevo nombre` para empezar uno vacío.
   - **Con un agente**: abre `claude` y escribe "sigue INSTALAR.md". Te guía y resuelve los fallos.
3. Ejecuta `claude` **en la raíz**, no dentro de un proyecto, y escribe `/nuevo-proyecto <nombre>` para configurarlo.

Las notas que los agentes crean en un repositorio existente son privadas: no se suben. Si tienes varios repositorios, apúntalos en `proyectos.txt` (uno por línea) y ejecuta `python3 download.py` sin nada más; sirve también para montar otro ordenador.

Para trabajar, di el proyecto: "vamos con el tfg". Para actualizar los agentes: `git pull` en la raíz; no toca tus proyectos.

## Copia de seguridad
Lo que hay en `proyectos/` **no se sube con este repositorio**. Un proyecto solo está a salvo cuando tiene su propio repositorio en GitHub y has hecho push. No uses `git clean` con `-x` en la raíz: puede borrar los proyectos.

## Agentes
| Agente | Hace | No hace |
|---|---|---|
| `pm` | Habla contigo, planifica, delega y comprueba | Escribir código |
| `investigador` | Busca y resume fuentes | Guardar archivos |
| `developer` | Escribe, prueba y ejecuta código | Commits |
| `revisor-codigo` | Busca errores y fugas de datos | Corregirlos |
| `revisor-memoria` | Revisa argumento, cifras y citas | Reescribir por ti |
| `git` | Clona repositorios; commits, ramas, push, PR, issues en cada uno | Actuar sin tu visto bueno |

Parte de estos límites son instrucciones, no bloqueos. Las formas habituales de commit, push y los principales cambios en GitHub piden permiso (ver `.claude/settings.json`). Lee lo que apruebas, sobre todo **a qué repositorio va**.

## Qué decirle al PM
- "Clona https://github.com/usuario/repo"
- "¿Qué hago hoy? Tengo dos horas" (mira todos los proyectos)
- "En el tfg, implementa el baseline de un solo agente"
- "Se me ha ocurrido añadir un cuarto agente, ¿merece la pena?"
- "Prepárame la reunión con el tutor"
- "Guarda esto y súbelo"

## Comandos
| Comando | Cuándo |
|---|---|
| `/nuevo-proyecto tfg` | Al empezar o incorporar un proyecto |
| `/buscar-fuentes debate multiagente en resumen automático` | Al explorar un tema |
| `/experimento 3 agentes frente a 1 con igual presupuesto` | En cada prueba |
| `/defensa src/orquestador.py` | Antes de entregar o de ver al tutor |

## Sin PM
Para algo rápido, `claude --agent developer` te deja hablar directamente con el desarrollador. Para usar Claude Code normal, quita la línea `"agent": "pm"` de `.claude/settings.json`.

## Ajustarlo
- Reglas comunes en `CLAUDE.md`; cada agente en `.claude/agents/`. Si un proyecto necesita reglas propias, ponlas en su propio `CLAUDE.md`.
- Cada delegación gasta uso de tu plan. Si el PM delega demasiado, díselo o ajústalo en `pm.md`.
