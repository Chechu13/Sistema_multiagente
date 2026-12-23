# {{nombre}}

PENDIENTE: qué hace el proyecto y qué pregunta responde, en dos o tres frases.

## Instalación
Necesitas [uv](https://docs.astral.sh/uv/).

```
uv sync
uv run pytest
```

Sube también `uv.lock`: fija las versiones exactas de las dependencias.

## Uso
Ejecuta todo desde esta carpeta, con `-m` para que funcionen los imports de `src`: `uv run python -m scripts.nombre` (sin `.py`).

En los notebooks de `notebooks/`, la primera celda debe ser esta, para poder importar `src`:

```python
import sys
sys.path.insert(0, "..")
```

PENDIENTE: comandos principales.

## Datos
El contenido de `data/` no se sube.

PENDIENTE: origen, licencia y cómo obtenerlos.

## Resultados
Cada experimento es una fila de [reports/experiments.md](reports/experiments.md). Las salidas ligeras van en `results/<id>/` y los pesos de modelos en `models/<id>/`, que no se sube.

PENDIENTE: resultado principal.

## Autores
PENDIENTE
