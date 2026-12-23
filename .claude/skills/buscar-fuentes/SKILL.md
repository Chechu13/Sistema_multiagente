---
name: buscar-fuentes
description: Busca bibliografía sobre un tema y la guarda en el proyecto.
argument-hint: "[tema o pregunta]"
disable-model-invocation: true
---

Tema: $ARGUMENTS

1. Si el tema es muy amplio, propón dividirlo en 2 o 3 preguntas y espera mi respuesta.
2. Lanza el subagente `investigador` por cada pregunta, en paralelo si son independientes (máximo 3).
3. Junta los resultados, quita duplicados y enséñame una tabla. Pregunta cuáles guardo.
4. Por cada fuente elegida, crea `reports/bibliography/notes/<clave>.md` y añade la entrada a `reports/bibliography/refs.bib`, solo con datos comprobados.
5. Deja en cada nota un apartado "Mis notas" vacío: lo relleno yo al leerla.
