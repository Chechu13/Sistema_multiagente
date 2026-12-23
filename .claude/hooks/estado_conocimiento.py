#!/usr/bin/env python3
"""Hook SessionStart: resume fecha, semana, journal y tareas abiertas de conocimiento/.

Lo que imprime llega al PM como contexto al empezar la sesión. Solo lee y siempre
termina con código 0: un fallo aquí no debe impedir trabajar.
"""
import re
import sys
from datetime import date, timedelta
from pathlib import Path

BOVEDA = Path(__file__).resolve().parents[2] / "conocimiento"
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
ESTADOS_TAREA = ["en curso", "bloqueada", "pendiente", "terminada"]  # en orden de aviso
ESTADOS_SEMANA = ["abierta", "cerrada"]
MAX_POR_PROYECTO = 8
MAX_LINEAS_PROPIEDADES = 50


def semana_iso(dia):
    """Usa el año ISO, que en torno a Año Nuevo no coincide con el natural."""
    anio, semana, _ = dia.isocalendar()
    return f"{anio}-W{semana:02d}"


def leer_estado(nota, validos):
    """Devuelve la propiedad `estado` de una nota, o None si falta o no es válida."""
    try:
        with nota.open(encoding="utf-8-sig", errors="replace") as f:
            if f.readline().strip() != "---":
                return None
            estado = None
            for _ in range(MAX_LINEAS_PROPIEDADES):
                linea = f.readline()
                if not linea:
                    return None
                if linea.strip() == "---":
                    return estado if estado in validos else None
                m = re.match(r"estado:\s*(.*)", linea)
                if m:
                    valor = re.sub(r"\s+#.*", "", m.group(1))
                    estado = valor.strip().strip("\"'").lower()
    except OSError:
        pass
    return None


def resumen_journal(boveda, actual, mal):
    abiertas, estado_actual = [], None
    for nota in sorted(boveda.glob("journal/*.md")):
        if not re.fullmatch(r"\d{4}-W\d{2}", nota.stem):
            continue
        estado = leer_estado(nota, ESTADOS_SEMANA)
        if estado is None:
            mal.append(f"journal/{nota.name}")
        if nota.stem == actual:
            estado_actual = estado or "con propiedades incorrectas"
        elif nota.stem < actual and estado == "abierta":
            abiertas.append(nota.stem)
    lineas = [f"Journal de esta semana: {estado_actual or 'todavía no existe'}."]
    if abiertas:
        lineas.append(f"AVISO: semanas anteriores sin cerrar: {', '.join(abiertas)}. Usa /cerrar-semana.")
    return lineas


def resumen_tareas(boveda, mal):
    lineas = []
    for proyecto in sorted(boveda.glob("projects/*")):
        abiertas = []
        for nota in sorted(proyecto.glob("tasks/T-*.md")):
            estado = leer_estado(nota, ESTADOS_TAREA)
            if estado is None:
                mal.append(f"projects/{proyecto.name}/tasks/{nota.name}")
            elif estado != "terminada":
                abiertas.append((ESTADOS_TAREA.index(estado), f"{nota.stem} ({estado})"))
        if abiertas:
            textos = [texto for _, texto in sorted(abiertas)]
            resto = len(textos) - MAX_POR_PROYECTO
            mas = f" y {resto} más" if resto > 0 else ""
            lineas.append(f"- {proyecto.name}: {', '.join(textos[:MAX_POR_PROYECTO])}{mas}")
    return ["Tareas abiertas:"] + lineas if lineas else ["Tareas abiertas: ninguna."]


def resumen(boveda, hoy):
    lunes = hoy - timedelta(days=hoy.weekday())
    actual = semana_iso(hoy)
    lineas = [f"Hoy es {DIAS[hoy.weekday()]} {hoy}. Semana {actual} ({lunes} a {lunes + timedelta(days=6)})."]
    if not boveda.is_dir():
        return lineas + ["No existe conocimiento/. Se crea con download.py."]
    mal = []
    lineas += resumen_journal(boveda, actual, mal)
    lineas += resumen_tareas(boveda, mal)
    if mal:
        mas = f" y {len(mal) - 5} más" if len(mal) > 5 else ""
        lineas.append(f"Notas sin un estado válido: {', '.join(mal[:5])}{mas}")
    return lineas


if __name__ == "__main__":
    # En Windows la salida no es UTF-8 por defecto y se romperían las tildes.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    try:
        print("\n".join(resumen(BOVEDA, date.today())))
    except Exception as e:  # cualquier fallo se cuenta, pero no corta la sesión
        print(f"No se ha podido leer conocimiento/: {e}")
