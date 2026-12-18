"""Chaque exemple de la documentation PDF est exécuté : la documentation ne
peut pas contenir d'exemple faux ou obsolète sans que ce test échoue."""

import contextlib
import io
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "docs"))
from catalogue import all_examples  # noqa: E402


@pytest.mark.parametrize("number,title,code", all_examples(),
                         ids=[f"{n:03d}" for n, _t, _c in all_examples()])
def test_example_runs(number, title, code, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)  # certains exemples écrivent des fichiers
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        exec(compile(code, f"exemple_{number:03d}", "exec"), {"__name__": "__main__"})
    assert buffer.getvalue().strip(), f"l'exemple {number} ({title}) n'affiche rien"
