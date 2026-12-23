#!/usr/bin/env python3
"""Prepara este espacio de trabajo: herramientas, base de conocimiento y proyectos.

  python3 download.py                      comprueba todo y descarga lo de proyectos.txt
  python3 download.py URL [URL ...]        descarga esos repositorios
  python3 download.py --nuevo tfg          crea un proyecto vacío con su propio git
  python3 download.py --nuevo tfg --con prompts --con configs
                                           lo mismo, con carpetas opcionales
  python3 download.py --notas tfg          crea las notas que falten de un proyecto que ya existe
  python3 download.py --comprobar          solo comprueba, no cambia nada

En Windows, usa py en lugar de python3.

Se puede ejecutar varias veces: nunca sobrescribe ni borra nada.
Las notas de cada proyecto van en conocimiento/, no dentro de su repositorio.
Solo necesita Python 3.8+ y git. No instala programas ni sube nada a GitHub.
"""
import argparse
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
PROYECTOS = RAIZ / "proyectos"
PLANTILLA = RAIZ / "plantilla-proyecto"
CARPETAS_OPCIONALES = ("prompts", "configs", "models", "results")
# Aparecen al ejecutar algo dentro de una plantilla; no se copian
CACHES = {"__pycache__", ".pytest_cache", ".ruff_cache", ".mypy_cache", ".ipynb_checkpoints", ".venv", "venv"}
LISTA = RAIZ / "proyectos.txt"
BOVEDA = RAIZ / "conocimiento"
PLANTILLA_BOVEDA = RAIZ / "plantilla-conocimiento" / "boveda"
PLANTILLA_NOTAS = RAIZ / "plantilla-conocimiento" / "proyecto"

# Windows no admite estos nombres, tampoco con extensión (con.txt)
RESERVADOS_WINDOWS = {"con", "prn", "aux", "nul"} | {p + n for p in ("com", "lpt") for n in "123456789¹²³"}
NOMBRE_SISTEMA = "sistema_multiagente"  # sus notas son las del propio sistema de agentes

AYUDA = {
    "git": "https://git-scm.com/downloads",
    "claude": "https://code.claude.com/docs/en/setup",
    "gh": "https://cli.github.com",
    "uv": "https://docs.astral.sh/uv/getting-started/installation/",
}
OPCIONALES = {
    "gh": "para PR, issues y crear repos",
    "uv": "para usar los proyectos creados con --nuevo",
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
            nota = f" (opcional: hace falta {OPCIONALES[nombre]})" if nombre in OPCIONALES else ""
            print(f"  [falta] {nombre}{nota} -> {enlace}")

    if not shutil.which("git"):
        return False
    for clave, ejemplo in (("user.name", "Tu Nombre"), ("user.email", "tu@correo.com")):
        if ejecutar("git", "config", "--global", clave)[0] != 0:
            print(f'  [falta] git {clave} -> git config --global {clave} "{ejemplo}"')
    gh = shutil.which("gh")
    if gh and ejecutar(gh, "auth", "status")[0] != 0:
        print("  [falta] sesión de GitHub -> gh auth login")

    faltan = [r for r in ("CLAUDE.md", ".claude/settings.json", ".claude/agents/pm.md", "plantilla-proyecto",
                          "plantilla-conocimiento")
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
    otro = "Elige otro; para un repositorio, en proyectos.txt: URL otro-nombre"
    if nombre.endswith(".") or nombre.split(".")[0].lower() in RESERVADOS_WINDOWS:
        raise ErrorProyecto(f"nombre no válido en Windows: {nombre!r}. {otro}")
    if nombre.lower() == NOMBRE_SISTEMA:
        raise ErrorProyecto(f"{nombre!r} está reservado para las notas del propio sistema de agentes. {otro}")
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


def exigir_repo_propio(carpeta):
    """crear() inicia git al final: si falta, puede que la creación se quedara a medias."""
    if not es_repo_propio(carpeta):
        raise ErrorProyecto(f"proyectos/{carpeta.name} existe, pero no tiene repositorio propio y puede estar "
                            "incompleta. No la toco: revísala tú")


def iniciar_git(carpeta):
    if git(carpeta, "init")[0] != 0 or git(carpeta, "symbolic-ref", "HEAD", "refs/heads/main")[0] != 0:
        raise ErrorProyecto(f"git init ha fallado en {carpeta}. Los archivos están, pero sin repositorio propio")


def copiar_lo_que_falta(plantilla, destino, cambios=None):
    """Copia los archivos que no existan, sin sobrescribir. Devuelve cuántos ha creado."""
    creados = 0
    for origen in sorted(plantilla.rglob("*")):
        relativa = origen.relative_to(plantilla)
        archivo = destino / relativa
        if origen.is_dir() or archivo.exists() or CACHES.intersection(relativa.parts):
            continue
        # En bytes, para admitir archivos que no sean texto y no cambiar los saltos de línea
        contenido = origen.read_bytes()
        for marca, valor in (cambios or {}).items():
            contenido = contenido.replace(marca.encode("utf-8"), valor.encode("utf-8"))
        archivo.parent.mkdir(parents=True, exist_ok=True)
        archivo.write_bytes(contenido)
        creados += 1
    return creados


def crear_boveda():
    """Crea conocimiento/ con su propio git, o completa lo que le falte."""
    creados = copiar_lo_que_falta(PLANTILLA_BOVEDA, BOVEDA)
    # Sin git propio, git actuaría sobre el repositorio de los agentes.
    sin_git = not es_repo_propio(BOVEDA)
    if sin_git:
        iniciar_git(BOVEDA)
    if creados or sin_git:
        print("\nconocimiento\n  base de conocimiento preparada, con su propio git")


def crear_notas(nombre, repositorio="PENDIENTE"):
    """Crea en la base de conocimiento las notas del proyecto que falten."""
    cambios = {"{{nombre}}": nombre, "{{repositorio}}": repositorio}
    if copiar_lo_que_falta(PLANTILLA_NOTAS, BOVEDA / "projects" / nombre, cambios):
        print(f"  notas en conocimiento/projects/{nombre}/")
    else:
        print("  ya tenía todas sus notas")


def completar_notas(nombre):
    """Crea las notas que falten de un proyecto que ya está en proyectos/, tenga remoto o no."""
    carpeta = PROYECTOS / validar_nombre(nombre)
    print(f"\n{nombre}")
    if not carpeta.is_dir():
        raise ErrorProyecto(f"proyectos/{nombre} no existe")
    exigir_repo_propio(carpeta)
    try:
        url = normalizar(git(carpeta, "config", "--get", "remote.origin.url")[1])
    except ErrorProyecto:
        url = "PENDIENTE"  # sin remoto, o con credenciales que no deben acabar en una nota
    crear_notas(nombre, url)


def descargar(url, nombre=None):
    url = normalizar(url)
    nombre = validar_nombre(nombre or re.split(r"[/:]", re.sub(r"(\.git)?/*$", "", url))[-1])
    carpeta = PROYECTOS / nombre
    print(f"\n{nombre}")
    if carpeta.exists():
        exigir_repo_propio(carpeta)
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
    crear_notas(nombre, url)


def nombre_paquete(nombre):
    """Adapta el nombre a lo que admite pyproject.toml: letras sin tilde, números y guiones.

    El prefijo evita que un proyecto llamado como una librería (pytest) dependa de sí mismo.
    """
    sin_tildes = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", f"proyecto-{sin_tildes}".lower()).strip("-")


def crear(nombre, opcionales=()):
    carpeta = PROYECTOS / validar_nombre(nombre)
    print(f"\n{nombre}")
    if carpeta.exists():
        exigir_repo_propio(carpeta)
        raise ErrorProyecto(f"proyectos/{nombre} ya existe. No la toco. "
                            f"Para crear las notas que le falten: download.py --notas {nombre}")
    copiar_lo_que_falta(PLANTILLA, carpeta, {"{{nombre}}": nombre, "{{paquete}}": nombre_paquete(nombre)})
    for opcional in opcionales:
        (carpeta / opcional).mkdir(exist_ok=True)
        (carpeta / opcional / ".gitkeep").touch()  # git no guarda carpetas vacías
    iniciar_git(carpeta)
    print("  creado con su propio git. Todavía no está en GitHub")
    crear_notas(nombre)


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
    p.add_argument("--con", action="append", default=[], choices=CARPETAS_OPCIONALES,
                   help="añade una carpeta opcional al proyecto de --nuevo; se puede repetir")
    p.add_argument("--notas", metavar="NOMBRE", action="append", default=[],
                   help="crea las notas que falten de un proyecto que ya existe")
    p.add_argument("--comprobar", action="store_true", help="solo comprueba, sin cambiar nada")
    a = p.parse_args()
    if a.con and not a.nuevo:
        p.error("--con solo se puede usar junto a --nuevo")

    if not comprobar():
        print("\nArregla lo que falta y vuelve a ejecutarlo.")
        return 1
    if a.comprobar:
        return 0

    try:
        PROYECTOS.mkdir(exist_ok=True)
        crear_boveda()
    except (ErrorProyecto, OSError) as e:
        print(f"  [error] {e}")
        return 1
    tareas = [(u, lambda u=u: descargar(u)) for u in a.urls]
    tareas += [(n, lambda n=n: crear(n, a.con)) for n in a.nuevo]
    tareas += [(n, lambda n=n: completar_notas(n)) for n in a.notas]
    if not tareas:
        tareas = [(u, lambda u=u, n=n: descargar(u, n)) for u, n in leer_lista()]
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
