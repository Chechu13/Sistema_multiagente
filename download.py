#!/usr/bin/env python3
"""Prepara este espacio de trabajo: comprueba herramientas y descarga proyectos.

  python3 download.py                      comprueba todo y descarga lo de proyectos.txt
  python3 download.py URL [URL ...]        descarga esos repositorios
  python3 download.py --nuevo tfg          crea un proyecto vacío con su propio git
  python3 download.py --comprobar          solo comprueba, no cambia nada

En Windows, usa py en lugar de python3.

Se puede ejecutar varias veces: nunca sobrescribe ni borra nada.
Solo necesita Python 3.8+ y git. No instala programas ni sube nada a GitHub.
"""
import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
PROYECTOS = RAIZ / "proyectos"
PLANTILLA = RAIZ / "plantilla-proyecto"
LISTA = RAIZ / "proyectos.txt"
NOTAS = ["docs/contexto.md", "docs/plan.md", "docs/decisiones.md"]

AYUDA = {
    "git": "https://git-scm.com/downloads",
    "claude": "https://code.claude.com/docs/en/setup",
    "gh": "https://cli.github.com",
}


class ErrorProyecto(Exception):
    """Fallo en un proyecto que no impide seguir con los demás."""


def ejecutar(*orden, mostrar=False):
    """Ejecuta una orden y devuelve (código, salida)."""
    r = subprocess.run(
        orden, text=True, encoding="utf-8", errors="replace",
        stdout=None if mostrar else subprocess.PIPE,
        stderr=None if mostrar else subprocess.STDOUT,
    )
    return r.returncode, (r.stdout or "").strip()


def git(carpeta, *args):
    return ejecutar("git", "-C", str(carpeta), *args)


def comprobar():
    """Informa del estado de las herramientas. Devuelve False si falta algo imprescindible."""
    print("Herramientas")
    for nombre, enlace in AYUDA.items():
        if shutil.which(nombre):
            print(f"  [ok]    {nombre}")
        else:
            nota = " (opcional: hace falta para PR, issues y crear repos)" if nombre == "gh" else ""
            print(f"  [falta] {nombre}{nota} -> {enlace}")

    if not shutil.which("git"):
        return False
    for clave, ejemplo in (("user.name", "Tu Nombre"), ("user.email", "tu@correo.com")):
        if ejecutar("git", "config", "--global", clave)[0] != 0:
            print(f'  [falta] git {clave} -> git config --global {clave} "{ejemplo}"')
    gh = shutil.which("gh")
    if gh and ejecutar(gh, "auth", "status")[0] != 0:
        print("  [falta] sesión de GitHub -> gh auth login")

    faltan = [r for r in ("CLAUDE.md", ".claude/settings.json", ".claude/agents/pm.md", "plantilla-proyecto")
              if not (RAIZ / r).exists()]
    for ruta in faltan:
        print(f"  [falta] {ruta} -> vuelve a clonar el repositorio de los agentes")
    return not faltan


def ocultar(url):
    """Tapa lo que haya antes de la @ (usuario, contraseña o token) para poder mostrar la URL."""
    return re.sub(r"^([\w+.-]+://)?.*@", r"\1***@", url)


def normalizar(url):
    """Acepta usuario/repo, https://..., ssh://... y git@...; rechaza lo demás."""
    if re.fullmatch(r"[A-Za-z0-9][\w-]*/[\w.-]+", url):
        return f"https://github.com/{url}"
    # En ssh:// el usuario solo (git@) es normal; lo que no se admite es una contraseña.
    if re.match(r"(https|ssh)://[^/@]*:\S*@|https://[^/@]+@", url):
        raise ErrorProyecto("la URL lleva credenciales dentro. Quítalas y usa `gh auth login` o una clave SSH")
    if re.match(r"(https://|ssh://|git@[\w.-]+:)\S+$", url):
        return url
    raise ErrorProyecto(f"no parece un repositorio: {ocultar(url)}")


def validar_nombre(nombre):
    if not re.fullmatch(r"\w[\w.-]*", nombre):
        raise ErrorProyecto(f"nombre no válido: {ocultar(nombre)!r} (usa letras, números, guiones y puntos)")
    return nombre


def misma_url(a, b):
    """Compara dos URL sin importar https/ssh, mayúsculas ni el .git final."""
    def clave(u):
        u = re.sub(r"^(https://|ssh://)?([^@/]+@)?", "", u.strip().lower())
        return re.sub(r"(\.git)?/*$", "", u.replace(":", "/", 1))
    return clave(a) == clave(b)


def es_repo_propio(carpeta):
    """True si la carpeta es la raíz de su propio repositorio, no parte del de los agentes."""
    codigo, raiz = git(carpeta, "rev-parse", "--show-toplevel")
    return codigo == 0 and Path(raiz).resolve() == carpeta.resolve()


def crear_notas(carpeta, privadas=True):
    """Copia las notas que falten y, si son privadas, las oculta solo en esta copia."""
    creadas = []
    for ruta in NOTAS:
        destino = carpeta / ruta
        if not destino.exists():
            destino.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(PLANTILLA / ruta, destino)
            creadas.append(ruta)
    if creadas and privadas:
        _, ruta = git(carpeta, "rev-parse", "--git-path", "info/exclude")
        exclude = carpeta / ruta  # si la ruta es absoluta, se queda con ella
        exclude.parent.mkdir(parents=True, exist_ok=True)
        previo = exclude.read_text(encoding="utf-8") if exclude.exists() else ""
        nuevas = [f"/{r}" for r in creadas if f"/{r}" not in previo.splitlines()]
        if nuevas:
            separador = "" if not previo or previo.endswith("\n") else "\n"
            exclude.write_text(previo + separador + "\n".join(nuevas) + "\n", encoding="utf-8")
    return creadas


def descargar(url, nombre=None, privadas=True):
    url = normalizar(url)
    nombre = validar_nombre(nombre or re.split(r"[/:]", re.sub(r"(\.git)?/*$", "", url))[-1])
    carpeta = PROYECTOS / nombre
    print(f"\n{nombre}")
    if carpeta.exists():
        if not es_repo_propio(carpeta):
            raise ErrorProyecto(f"proyectos/{nombre} existe pero no es un repositorio. No la toco")
        codigo, actual = git(carpeta, "config", "--get", "remote.origin.url")
        if codigo != 0 or not misma_url(actual, url):
            raise ErrorProyecto(
                f"proyectos/{nombre} ya está enlazada a {ocultar(actual) if codigo == 0 else 'ningún remoto'}. "
                "Pon otro nombre de carpeta en proyectos.txt: URL otro-nombre")
        print("  ya estaba descargado; no lo actualizo (hazlo con git pull)")
    else:
        if ejecutar("git", "clone", "--", url, str(carpeta), mostrar=True)[0] != 0:
            raise ErrorProyecto("no se ha podido clonar. Revisa la URL y tu acceso (gh auth login)")
        print("  descargado")
    creadas = crear_notas(carpeta, privadas)
    if creadas:
        print(f"  notas creadas{' (privadas, no se suben)' if privadas else ''}: {', '.join(creadas)}")


def crear(nombre):
    carpeta = PROYECTOS / validar_nombre(nombre)
    print(f"\n{nombre}")
    if carpeta.exists():
        raise ErrorProyecto(f"proyectos/{nombre} ya existe. No la toco")
    shutil.copytree(PLANTILLA, carpeta)
    if git(carpeta, "init")[0] != 0 or git(carpeta, "symbolic-ref", "HEAD", "refs/heads/main")[0] != 0:
        raise ErrorProyecto("la carpeta se ha creado, pero git init ha fallado")
    print("  creado con su propio git. Todavía no está en GitHub")


def leer_lista():
    """Lee proyectos.txt: una línea por repo, 'URL' o 'URL carpeta'. # es comentario."""
    if not LISTA.exists():
        return []
    pares = []
    for linea in LISTA.read_text(encoding="utf-8-sig").splitlines():
        partes = re.sub(r"(^|\s)#.*", "", linea).split()
        if partes:
            pares.append((partes[0], partes[1] if len(partes) > 1 else None))
    return pares


def main():
    for flujo in (sys.stdout, sys.stderr):
        if hasattr(flujo, "reconfigure"):
            flujo.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)

    p = argparse.ArgumentParser(description="Prepara el espacio de trabajo y descarga proyectos.")
    p.add_argument("urls", nargs="*", help="repositorios: URL o usuario/repo")
    p.add_argument("--nuevo", metavar="NOMBRE", action="append", default=[], help="crea un proyecto vacío")
    p.add_argument("--subir-notas", action="store_true", help="no oculta las notas de los agentes a git")
    p.add_argument("--comprobar", action="store_true", help="solo comprueba, sin cambiar nada")
    a = p.parse_args()

    if not comprobar():
        print("\nArregla lo que falta y vuelve a ejecutarlo.")
        return 1
    if a.comprobar:
        return 0

    PROYECTOS.mkdir(exist_ok=True)
    tareas = [(u, lambda u=u: descargar(u, None, not a.subir_notas)) for u in a.urls]
    tareas += [(n, lambda n=n: crear(n)) for n in a.nuevo]
    if not tareas:
        tareas = [(u, lambda u=u, n=n: descargar(u, n, not a.subir_notas)) for u, n in leer_lista()]
    if not tareas:
        print("\nNo hay nada que descargar. Pasa una URL o crea proyectos.txt con una por línea.")
        return 0

    fallos = []
    for etiqueta, tarea in tareas:
        try:
            tarea()
        except (ErrorProyecto, OSError) as e:
            print(f"  [error] {e}")
            fallos.append(ocultar(etiqueta))

    print(f"\nListo: {len(tareas) - len(fallos)} de {len(tareas)}.")
    if fallos:
        print("Con errores: " + ", ".join(fallos))
        return 1
    print("Siguiente paso: ejecuta `claude` en esta carpeta y escribe /nuevo-proyecto <nombre>")
    return 0


if __name__ == "__main__":
    sys.exit(main())
