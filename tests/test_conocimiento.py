"""Pruebas del aviso de inicio y de download.py. Ejecutar: python3 -m unittest discover tests"""
import io
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
RAIZ = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RAIZ), str(RAIZ / ".claude" / "hooks")]

import download  # noqa: E402
import estado_conocimiento as hook  # noqa: E402

HOY = date(2026, 12, 23)


class ConBoveda(unittest.TestCase):
    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.boveda = Path(temporal.name) / "conocimiento"
        self.boveda.mkdir()

    def nota(self, ruta, texto):
        destino = self.boveda / ruta
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(texto, encoding="utf-8")
        return destino

    def aviso(self, hoy=HOY):
        return "\n".join(hook.resumen(self.boveda, hoy))


class TestAviso(ConBoveda):
    def test_semana_iso_en_cambio_de_anio(self):
        self.assertEqual(hook.semana_iso(date(2027, 1, 1)), "2026-W53")
        self.assertEqual(hook.semana_iso(date(2027, 1, 4)), "2027-W01")

    def test_sin_boveda(self):
        self.boveda.rmdir()
        self.assertIn("No existe conocimiento/", self.aviso())

    def test_boveda_normal(self):
        self.nota("journal/2026-W52.md", "---\nestado: abierta\n---\n")
        self.nota("projects/tfg/tasks/T-001-a.md", "---\nestado: pendiente\n---\n")
        self.nota("projects/tfg/tasks/T-002-b.md", '---\r\nestado: "En curso"  # nota\r\n---\r\n')
        self.nota("projects/tfg/tasks/T-003-c.md", "---\nestado: terminada\n---\n")
        self.nota("projects/tfg/tasks/plan.md", "# Plan\n")
        aviso = self.aviso()
        self.assertIn("Journal de esta semana: abierta", aviso)
        self.assertIn("- tfg: T-002-b (en curso), T-001-a (pendiente)", aviso)
        self.assertNotIn("T-003", aviso)
        self.assertNotIn("AVISO", aviso)
        self.assertNotIn("sin un estado", aviso)

    def test_semana_anterior_abierta(self):
        self.nota("journal/2026-W50.md", "---\nestado: cerrada\n---\n")
        self.nota("journal/2026-W53.md", "---\nestado: abierta\n---\n")
        aviso = self.aviso(date(2027, 1, 4))
        self.assertIn("sin cerrar: 2026-W53.", aviso)
        self.assertIn("todavía no existe", aviso)

    def test_nota_mal_formada_no_oculta_las_demas(self):
        self.nota("projects/tfg/tasks/T-001-a.md", "sin propiedades")
        self.nota("projects/tfg/tasks/T-002-b.md", "---\nestado: pendiente\n")  # sin cerrar
        self.nota("projects/tfg/tasks/T-003-c.md", "").write_bytes(b"---\nestado: \xff\n---\n")
        self.nota("projects/tfg/tasks/T-004-d.md", "---\nestado: pendiente\n---\n")
        aviso = self.aviso()
        self.assertIn("- tfg: T-004-d (pendiente)", aviso)
        for tarea in ("T-001-a", "T-002-b", "T-003-c"):
            self.assertIn(f"tasks/{tarea}.md", aviso.splitlines()[-1])


class TestNotas(ConBoveda):
    def test_crea_lo_que_falta_y_no_sobrescribe(self):
        propia = self.nota("projects/tfg/metodologia/decisiones.md", "contenido mío")
        with mock.patch.object(download, "BOVEDA", self.boveda), mock.patch("builtins.print"):
            download.crear_notas("tfg", "https://github.com/u/tfg")
        proyecto = self.boveda / "projects" / "tfg"
        contexto = (proyecto / "metodologia" / "contexto.md").read_text(encoding="utf-8")
        self.assertEqual(propia.read_text(encoding="utf-8"), "contenido mío")
        self.assertIn("proyectos/tfg/", contexto)
        self.assertIn("https://github.com/u/tfg", contexto)
        for ruta in ("tasks/plan.md", "research", "artifacts"):
            self.assertTrue((proyecto / ruta).exists())


class EspacioTemporal(ConBoveda):
    """Usa un espacio de trabajo temporal con la raíz dentro de un repositorio, como el real."""

    def setUp(self):
        super().setUp()
        raiz = self.boveda.parent
        self.proyectos = raiz / "proyectos"
        self.proyectos.mkdir()
        self.git(raiz, "init")
        for nombre, valor in (("BOVEDA", self.boveda), ("PROYECTOS", self.proyectos)):
            self.sustituir(nombre, valor)
        silencio = mock.patch("builtins.print")
        silencio.start()
        self.addCleanup(silencio.stop)

    def sustituir(self, nombre, valor):
        parche = mock.patch.object(download, nombre, valor)
        parche.start()
        self.addCleanup(parche.stop)

    def git(self, carpeta, *args):
        return subprocess.run(["git", "-C", str(carpeta), *args], check=True, capture_output=True, text=True).stdout


class TestDescarga(EspacioTemporal):
    def test_boveda_a_medias_se_completa_sin_sobrescribir(self):
        propia = self.nota("metodologia/como-trabajamos.md", "contenido mío")
        self.assertFalse(download.es_repo_propio(self.boveda))
        download.crear_boveda()
        self.assertEqual(propia.read_text(encoding="utf-8"), "contenido mío")
        self.assertTrue((self.boveda / "metodologia/plantillas/tarea.md").is_file())
        self.assertTrue(download.es_repo_propio(self.boveda))

    def test_git_init_fallido_se_repite_y_no_da_por_buena_la_boveda(self):
        (self.boveda / ".git").write_text("roto", encoding="utf-8")
        for _ in range(2):
            with mock.patch.object(sys, "argv", ["download.py"]):
                self.assertEqual(download.main(), 1)

    def test_descargar_no_modifica_un_repositorio_existente(self):
        repo = self.proyectos / "tfg"
        repo.mkdir()
        self.git(repo, "init")
        self.git(repo, "remote", "add", "origin", "https://github.com/u/tfg.git")
        (repo / "a.txt").write_text("mío", encoding="utf-8")

        def foto():
            return {p: p.read_bytes() for p in repo.rglob("*") if p.is_file()}

        antes = foto()
        download.descargar("u/tfg")
        self.assertEqual(foto(), antes)
        self.assertTrue((self.boveda / "projects/tfg/tasks/plan.md").is_file())

    def test_notas_de_un_proyecto_sin_remoto_o_con_credenciales(self):
        for nombre, url in (("sin-remoto", None), ("con-token", "https://secreto@github.com/u/r")):
            repo = self.proyectos / nombre
            repo.mkdir()
            self.git(repo, "init")
            if url:
                self.git(repo, "remote", "add", "origin", url)
            download.completar_notas(nombre)
            contexto = (self.boveda / "projects" / nombre / "metodologia/contexto.md").read_text(encoding="utf-8")
            self.assertIn("**Repositorio**: PENDIENTE", contexto)
            self.assertNotIn("secreto", contexto)


class TestNuevo(EspacioTemporal):
    BASE = (
        ".github/workflows/tests.yml", ".gitignore", "README.md", "pyproject.toml", "data/.gitkeep",
        "notebooks/.gitkeep", "reports/experiments.md", "reports/bibliography/refs.bib",
        "reports/bibliography/notes/.gitkeep", "scripts/.gitkeep", "src/__init__.py", "src/ejemplo.py",
        "tests/test_ejemplo.py",
    )

    def main(self, *args):
        with mock.patch.object(sys, "argv", ["download.py", *args]), mock.patch.object(sys, "stderr", io.StringIO()):
            return download.main()

    def subibles(self, carpeta):
        """Los archivos que git subiría, es decir, los que no están ignorados."""
        return set(self.git(carpeta, "ls-files", "--others", "--exclude-standard").splitlines())

    def test_base(self):
        self.assertEqual(self.main("--nuevo", "tfg"), 0)
        tfg = self.proyectos / "tfg"
        self.assertTrue(download.es_repo_propio(tfg))
        self.assertEqual(self.subibles(tfg), set(self.BASE))
        self.assertIn("# tfg", (tfg / "README.md").read_text(encoding="utf-8"))

    def test_con_carpetas_opcionales(self):
        self.assertEqual(self.main("--nuevo", "tfg", "--con", "prompts", "--con", "models"), 0)
        tfg = self.proyectos / "tfg"
        self.assertEqual(self.subibles(tfg), {*self.BASE, "prompts/.gitkeep", "models/.gitkeep"})

    def test_carpeta_opcional_repetida(self):
        self.assertEqual(self.main("--nuevo", "tfg", "--con", "configs", "--con", "configs"), 0)
        self.assertEqual(self.subibles(self.proyectos / "tfg"), {*self.BASE, "configs/.gitkeep"})

    def test_el_test_de_ejemplo_funciona(self):
        """Lo ejecuta sin pytest, para no necesitar instalar nada."""
        download.crear("tfg")
        orden = "from tests.test_ejemplo import test_media; test_media()"
        r = subprocess.run([sys.executable, "-B", "-c", orden], cwd=self.proyectos / "tfg", capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_plantilla_con_caches_y_binarios(self):
        plantilla = self.boveda.parent / "plantilla"
        for ruta, contenido in (("src/__pycache__/a.pyc", b"\x90\xff"), (".venv/b", b"\xff"),
                                ("logo.png", b"\x90\r\n\xff"), ("LEEME.md", b"{{nombre}}\n")):
            (plantilla / ruta).parent.mkdir(parents=True, exist_ok=True)
            (plantilla / ruta).write_bytes(contenido)
        self.sustituir("PLANTILLA", plantilla)
        download.crear("año")
        proyecto = self.proyectos / "año"
        self.assertEqual({p.name for p in proyecto.iterdir()}, {".git", "logo.png", "LEEME.md"})
        self.assertEqual((proyecto / "logo.png").read_bytes(), b"\x90\r\n\xff")
        self.assertEqual((proyecto / "LEEME.md").read_text(encoding="utf-8"), "año\n")

    def test_creacion_a_medias_se_avisa_y_no_se_toca(self):
        with mock.patch.object(download, "iniciar_git", side_effect=OSError("corte")), self.assertRaises(OSError):
            download.crear("tfg")
        antes = {p: p.stat().st_mtime_ns for p in (self.proyectos / "tfg").rglob("*")}
        for accion in (download.crear, download.completar_notas):
            with self.subTest(accion.__name__), self.assertRaisesRegex(download.ErrorProyecto, "repositorio propio"):
                accion("tfg")
        self.assertEqual({p: p.stat().st_mtime_ns for p in (self.proyectos / "tfg").rglob("*")}, antes)
        self.assertFalse((self.boveda / "projects/tfg").exists())

    def test_que_se_ignora(self):
        self.main("--nuevo", "tfg", "--con", "models")
        tfg = self.proyectos / "tfg"
        for ruta in ("data/raw/a.csv", "models/a.pt", ".env", ".env.local", ".env.example", "src/models/red.py"):
            (tfg / ruta).parent.mkdir(parents=True, exist_ok=True)
            (tfg / ruta).touch()
        self.assertEqual(self.subibles(tfg), {*self.BASE, "models/.gitkeep", ".env.example", "src/models/red.py"})

    def test_opciones_incorrectas_no_crean_nada(self):
        for args in (("--nuevo", "tfg", "--con", "prompts", "--con", "otra"), ("--con", "prompts"),
                     ("u/repo", "--con", "prompts")):
            with self.subTest(args), self.assertRaises(SystemExit) as salida:
                self.main(*args)
            self.assertEqual(salida.exception.code, 2)
        self.assertEqual(list(self.proyectos.iterdir()), [])
        self.assertEqual(list(self.boveda.iterdir()), [])

    def test_no_sobrescribe_un_proyecto_existente(self):
        propio = self.proyectos / "tfg" / "README.md"
        propio.parent.mkdir()
        propio.write_text("mío", encoding="utf-8")
        self.assertEqual(self.main("--nuevo", "tfg", "--con", "prompts"), 1)
        self.assertEqual(propio.read_text(encoding="utf-8"), "mío")
        self.assertEqual(list(propio.parent.iterdir()), [propio])

    def test_nombre_valido_en_pyproject(self):
        for nombre, paquete in (("Práctica_PLN.v2", "proyecto-practica-pln-v2"), ("_año_", "proyecto-ano"),
                                ("日本", "proyecto"), ("pytest", "proyecto-pytest")):
            with self.subTest(nombre):
                download.crear(nombre)
                texto = (self.proyectos / nombre / "pyproject.toml").read_text(encoding="utf-8")
                self.assertIn(f'name = "{paquete}"', texto)


class TestNombres(unittest.TestCase):
    def test_validos(self):
        for nombre in ("tfg", "Practica_PLN_II", "v1.2", "console", "com10"):
            self.assertEqual(download.validar_nombre(nombre), nombre)

    def test_no_validos(self):
        for nombre in ("Sistema_multiagente", "SISTEMA_MULTIAGENTE", "tfg.", "con", "NUL.txt", "com1", "LPT9.a", "../x", ""):
            with self.subTest(nombre), self.assertRaises(download.ErrorProyecto):
                download.validar_nombre(nombre)

    def test_tambien_al_clonar(self):
        with mock.patch.object(download, "ejecutar") as ejecutar:
            for url in ("u/Sistema_multiagente", "https://github.com/u/nul.git"):
                with self.subTest(url), self.assertRaises(download.ErrorProyecto):
                    download.descargar(url)
            ejecutar.assert_not_called()


if __name__ == "__main__":
    unittest.main()
