"""Tests de la visualisation (40, 41) et du simulateur (16)."""

import shutil
import subprocess

import pytest

from automata_extensions.fa import ExtendedDFA

needs_dot = pytest.mark.skipif(shutil.which("dot") is None, reason="Graphviz absent")
needs_latex = pytest.mark.skipif(shutil.which("pdflatex") is None, reason="LaTeX absent")


# ----------------------------------------------------------------------
# DOT
# ----------------------------------------------------------------------
def test_to_dot_structure(dfa_enonce):
    dot = dfa_enonce.to_dot()
    assert dot.startswith("digraph automaton {") and dot.endswith("}")
    assert dot.count("doublecircle") == 1
    assert "__start -> n0;" in dot
    assert 'label="a"' in dot and 'label="b"' in dot


def test_to_dot_groups_labels(dfa_single):
    assert 'label="a,b"' in dfa_single.to_dot()


def test_to_dot_epsilon(nfa_eps):
    assert 'label="ε"' in nfa_eps.to_dot()


def test_to_dot_highlight(dfa_enonce):
    dot = dfa_enonce.to_dot(highlight={"q1"}, highlight_edges=[("q0", "a", "q1")], title="T")
    assert "fillcolor" in dot and "penwidth" in dot and 'label="T"' in dot


def test_to_dot_escapes_quotes():
    dfa = ExtendedDFA(states={'x"y'}, input_symbols={"a"}, transitions={'x"y': {"a": 'x"y'}},
                      initial_state='x"y', final_states=set())
    assert 'x\\"y' in dfa.to_dot()


def test_frozenset_states_labels(nfa_eps):
    assert "{0,1}" in nfa_eps.determinize().to_dot()


# ----------------------------------------------------------------------
# SVG / PDF / PNG
# ----------------------------------------------------------------------
@needs_dot
def test_svg(dfa_enonce, tmp_path):
    svg = dfa_enonce.svg(tmp_path / "a.svg")
    assert "<svg" in svg and (tmp_path / "a.svg").exists()


@needs_dot
def test_pdf_png(dfa_enonce, tmp_path):
    assert dfa_enonce.pdf(tmp_path / "a.pdf").startswith(b"%PDF")
    assert dfa_enonce.png(tmp_path / "a.png").startswith(b"\x89PNG")


@needs_dot
def test_repr_mimebundle(dfa_enonce):
    assert "image/svg+xml" in dfa_enonce._repr_mimebundle_()


@needs_dot
def test_graph_object(dfa_enonce):
    pytest.importorskip("graphviz")
    assert "digraph" in dfa_enonce.graph().source


def test_render_without_graphviz(monkeypatch, dfa_enonce):
    import automata_extensions.fa.mixins.visualisation as vis

    monkeypatch.setattr(vis.shutil, "which", lambda _name: None)
    with pytest.raises(RuntimeError):
        dfa_enonce.svg()
    assert dfa_enonce._repr_mimebundle_() == {"text/plain": repr(dfa_enonce)}
    # TikZ se rabat sur une disposition en cercle
    assert "\\node[state, initial]" in dfa_enonce.to_tikz()


# ----------------------------------------------------------------------
# TikZ / LaTeX
# ----------------------------------------------------------------------
def test_to_tikz(dfa_enonce):
    tikz = dfa_enonce.to_tikz()
    assert tikz.startswith("\\begin{tikzpicture}") and tikz.endswith("\\end{tikzpicture}")
    assert "\\node[state, initial] (n0)" in tikz
    assert "accepting" in tikz
    assert "loop above" in tikz
    assert "{$q_{0}$}" in tikz


def test_to_tikz_bend(dfa_mod3):
    assert "loop above" in dfa_mod3.to_tikz()


def test_to_tikz_epsilon(nfa_eps):
    assert "$\\varepsilon$" in nfa_eps.to_tikz()


@needs_latex
@needs_dot
def test_latex_compiles(dfa_mod3, nfa_eps, tmp_path):
    for i, fa in enumerate([dfa_mod3, nfa_eps, nfa_eps.determinize()]):
        tex = tmp_path / f"a{i}.tex"
        fa.latex(tex)
        result = subprocess.run(["pdflatex", "-interaction=nonstopmode", tex.name],
                                cwd=tmp_path, capture_output=True, timeout=120)
        assert result.returncode == 0, result.stdout[-2000:]
        assert (tmp_path / f"a{i}.pdf").exists()


# ----------------------------------------------------------------------
# Table de transitions
# ----------------------------------------------------------------------
def test_transition_table_dfa(dfa_enonce):
    table = dfa_enonce.transition_table()
    lines = table.splitlines()
    assert lines[2].startswith("→  q0")
    assert "*" in lines[4] and "—" in table


def test_transition_table_nfa(nfa_eps):
    table = nfa_eps.transition_table()
    assert "ε" in table.splitlines()[0]
    assert "{0,1}" not in table and "{1}" in table


def test_str_is_table(dfa_enonce):
    assert str(dfa_enonce) == dfa_enonce.transition_table()


# ----------------------------------------------------------------------
# 16. Simulation
# ----------------------------------------------------------------------
def test_run_dfa_accepts(dfa_enonce):
    trace = dfa_enonce.run("aba")
    assert trace.accepted and not trace.blocked
    assert trace.configurations == ["q0", "q1", "q2", "q2"]
    assert str(trace) == "q0 --a--> q1 --b--> q2 --a--> q2  ⇒ accepté"


def test_run_dfa_blocked(dfa_enonce):
    trace = dfa_enonce.run("abb")
    assert not trace.accepted and trace.blocked
    assert trace.configurations == ["q0", "q1", "q2", None]
    assert "blocage" in str(trace)


def test_run_rejected_not_blocked(dfa_mod3):
    trace = dfa_mod3.run("a")
    assert not trace.accepted and not trace.blocked
    assert str(trace).endswith("⇒ rejeté")


def test_run_nfa(nfa_eps):
    trace = nfa_eps.run("abb")
    assert trace.configurations[0] == {0, 1}
    assert trace.configurations[-1] == {0, 1, 4}
    assert trace.accepted


def test_trace_alias(dfa_enonce):
    assert dfa_enonce.trace("ab") == ["q0", "q1", "q2"]


def test_trace_table(dfa_enonce):
    table = dfa_enonce.run("ab").table()
    assert table.splitlines()[0] == "| étape | lu | reste | configuration |"
    assert "| 2 | b | ε | q2 |" in table


@needs_dot
def test_animate(dfa_enonce, nfa_eps, tmp_path):
    html = dfa_enonce.animate("aba", tmp_path / "anim.html")
    assert html.count("<svg") == 4  # 4 étapes
    assert (tmp_path / "anim.html").exists()
    assert "accepté" in html
    html2 = nfa_eps.animate("ab")
    assert html2.count("<svg") == 3 and "rejeté" in html2


@needs_dot
def test_animate_blocked(dfa_enonce):
    html = dfa_enonce.animate("bb")
    assert "⊥" in html
