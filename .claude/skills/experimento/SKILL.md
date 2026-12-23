---
name: experimento
description: Diseña, ejecuta y registra un experimento reproducible.
argument-hint: "[qué quiero comprobar]"
disable-model-invocation: true
---

Quiero comprobar: $ARGUMENTS

1. **Antes de ejecutar**, acuerda conmigo hipótesis, baseline, única variable que cambia, métrica, partición, número de repeticiones y qué resultado me haría cambiar de opinión.
2. Encarga a `developer` el montaje y una prueba con unos 5 ejemplos, si no cuesta dinero o ya lo he aprobado. Enséñame entradas y salidas reales.
3. Pide a `revisor-codigo` que revise el montaje y devuelve lo bloqueante a `developer`.
4. Estima llamadas, tokens, coste y tiempo a partir de la prueba. Espera mi confirmación.
5. Encarga a `developer` la ejecución. Debe guardar configuración, prompts, salidas y registro de mensajes en `results/<id>/`, y los pesos de modelos en `models/<id>/`.
6. Añade una fila a `reports/experiments.md`, también si sale mal.
7. Pregúntame primero cómo interpreto el resultado. Después da tu lectura, con variación entre repeticiones y análisis de errores concretos.
