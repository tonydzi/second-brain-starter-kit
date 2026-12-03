"""Guard against invalid escape sequences in the kit's Python files.

Passport
  input:   every *.py under engines/, scripts/, tools/, skills/, crm-template/ and plugins/
  checks:  each file compiles with SyntaxWarning (Python 3.12+) and DeprecationWarning
           (older Pythons, same cause) turned into errors, so a backslash that is not a
           valid escape (for example a backslash before "_" or "o" in a normal string)
           fails here
  called:  by CI (python3 -m unittest discover -s tests), and by hand after editing an engine
  breaks:  if a folder is renamed, update SCANNED_DIRS
  stdlib only.
"""
from __future__ import annotations

import unittest
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCANNED_DIRS = ("engines", "scripts", "tools", "skills", "crm-template", "plugins")


def python_files() -> list[Path]:
    files: list[Path] = []
    for name in SCANNED_DIRS:
        folder = ROOT / name
        if folder.is_dir():
            files.extend(sorted(folder.rglob("*.py")))
    return files


def compile_strict(path: Path) -> str | None:
    """Return "file:line: message" for the first warning or syntax error, else None."""
    source = path.read_text(encoding="utf-8")
    with warnings.catch_warnings():
        warnings.simplefilter("error", SyntaxWarning)
        warnings.simplefilter("error", DeprecationWarning)
        try:
            compile(source, str(path), "exec")
        except (SyntaxError, SyntaxWarning, DeprecationWarning) as exc:
            line = getattr(exc, "lineno", None) or "?"
            message = getattr(exc, "msg", None) or str(exc)
            return f"{path.relative_to(ROOT).as_posix()}:{line}: {message}"
    return None


class NoInvalidEscapesTest(unittest.TestCase):
    def test_scanned_folders_hold_python_files(self):
        self.assertTrue(python_files(), "no *.py found; SCANNED_DIRS is out of date")

    def test_every_file_compiles_without_warnings(self):
        for path in python_files():
            problem = compile_strict(path)
            if problem:
                self.fail(problem)


if __name__ == "__main__":
    unittest.main()
