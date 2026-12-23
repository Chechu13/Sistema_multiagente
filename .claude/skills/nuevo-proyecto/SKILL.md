---
name: nuevo-proyecto
description: Crea o incorpora un proyecto en proyectos/ con su propio repositorio y lo configura mediante una entrevista corta.
argument-hint: "[nombre-del-proyecto o URL de un repo existente]"
disable-model-invocation: true
---

Proyecto: $ARGUMENTS (si está vacío, pregunta el nombre).

## Crear la carpeta
Usa `download.py`, en la raíz (`python3`; en Windows, `py`):
- **Nuevo**: pregúntame primero qué tipo de proyecto es, propón las carpetas opcionales y espera mi sí. Después, `python3 download.py --nuevo <nombre> --con <carpeta> --con <carpeta>`, con el nombre en minúsculas y con guiones. Orientación:
  - LLM o agentes: `prompts`, `configs`, `results`.
  - Entrenamiento o refuerzo: `configs`, `models`, `results`.
  - Solo análisis: ninguna.
- **Repositorio existente**: `python3 download.py URL [URL ...]`. Lo clona sin modificarlo.
- **Carpeta que ya está en `proyectos/`**: no la crees de nuevo. Si le faltan las notas, ejecuta `python3 download.py --notas <nombre>`.

En los tres casos, el script crea las notas que falten en `conocimiento/projects/<nombre>/`, sin sobrescribir. Avísame de que la bóveda es un repositorio aparte y no tiene copia en GitHub hasta que la suba.

Si es un repositorio existente, lee después su README, el código y los últimos commits para entender en qué punto está. No reorganices nada ni cambies su `.gitignore`. Crea `reports/` solo si el trabajo la necesita.

## Configurar
1. Si hay un enunciado o normativa en la carpeta, léelo primero.
2. Rellena lo que puedas deducir y pregúntame solo lo que falte, de pocas en pocas: qué estudio, objetivo, entregables, fechas, criterios de evaluación, normas de IA, tecnologías, presupuesto de API y horas por semana.
3. Si es un TFG, ayúdame a concretar una pregunta de investigación que se pueda responder con experimentos, un baseline (de un solo agente si el sistema es multiagente) y una métrica principal. Dame opciones; elijo yo.
4. En `conocimiento/projects/<nombre>/`, rellena `metodologia/contexto.md` y propón hitos en `tasks/plan.md`, contando hacia atrás desde la entrega y con margen. Lo desconocido queda como `PENDIENTE`.
5. Si es un trabajo pequeño, dime qué archivos sobran. No borres nada sin preguntar.

## Terminar
1. Si es nuevo, ofrece el primer commit y crear el repositorio en GitHub, **privado** salvo que diga otra cosa. Con mi sí, encárgaselo a `git`.
2. Propón la primera tarea concreta, de menos de dos horas. Con mi sí, ábrela en `tasks/` y apúntalo en el journal.
