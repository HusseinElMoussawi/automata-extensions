"""Tests des conversions automate → expression (39, 53, 54), lemme d'Arden
et systèmes d'équations (57, 58), automate ↔ grammaire (55)."""

import pytest
from helpers import same_language, words

from automata_extensions.fa import ExtendedDFA, ExtendedGNFA, ExtendedNFA
from automata_extensions.grammar import RegularGrammar
from automata_extensions.regex import Regex, SystemOfEquations, arden


# ----------------------------------------------------------------------
# Changements de type
# ----------------------------------------------------------------------
def test_to_dfa_keeps_names_when_deterministic(nfa_two_components):
    d = nfa_two_components.to_dfa()
    assert isinstance(d, ExtendedDFA) and set(d.states) == {"A", "B", "C", "D"}


def test_to_dfa_determinizes(nfa_eps):
    assert all(isinstance(q, frozenset) for q in nfa_eps.to_dfa().states)


def test_to_nfa(dfa_enonce):
    n = dfa_enonce.to_nfa()
    assert isinstance(n, ExtendedNFA) and same_language(n, dfa_enonce)


def test_to_gnfa(dfa_enonce):
    g = dfa_enonce.to_gnfa()
    assert isinstance(g, ExtendedGNFA)
    assert Regex(str(g.to_regex())).equivalent(dfa_enonce.to_regex())


def test_gnfa_graph_algorithms(dfa_enonce):
    g = dfa_enonce.to_gnfa()
    assert g.initial_state in g.accessible_states()
    assert g.strongly_connected_components()
    with pytest.raises(TypeError):
        g.accepts("ab")


# ----------------------------------------------------------------------
# 39. ε-AFN normalisé et élimination des états
# ----------------------------------------------------------------------
def test_normalized(dfa_finite):
    n = dfa_finite.normalized()
    i, (f,) = n.initial_state, tuple(n.final_states)
    assert all(q != i for _p, _a, q in n.edges())  # pas d'arc entrant sur i
    assert all(p != f for p, _a, _q in n.edges())  # pas d'arc sortant de f
    assert same_language(n, dfa_finite)


def test_state_elimination_steps(dfa_enonce):
    regex, steps = dfa_enonce.state_elimination()
    assert steps[0]["eliminated"] is None
    assert len(steps) == len(dfa_enonce.states) + 1
    assert list(steps[-1]["edges"]) == [("i", "f")]
    assert str(regex) == "aba*"


def test_state_elimination_order(dfa_enonce):
    r1, _ = dfa_enonce.state_elimination(order=["q0", "q1", "q2"])
    r2, _ = dfa_enonce.state_elimination(order=["q2", "q1", "q0"])
    assert r1.equivalent(r2)


def test_state_elimination_bad_order(dfa_enonce):
    with pytest.raises(ValueError):
        dfa_enonce.state_elimination(order=["zz"])


@pytest.mark.parametrize("method", ["elimination", "arden", "library"])
def test_to_regex_methods(library_examples, method):
    for fa in library_examples:
        r = fa.to_regex(method)
        assert isinstance(r, Regex)
        for w in words(fa.input_symbols, 5):
            assert r.accepts(w) == fa.accepts(w), (method, w)


def test_to_regex_classic(nfa_eps):
    assert str(nfa_eps.to_regex()) == "(a|b)*abb"
    assert str(nfa_eps.to_regex("arden")) == "(a|b)*abb"


def test_to_regex_empty_language(dfa_empty):
    assert str(dfa_empty.to_regex()) == "∅"


def test_unknown_to_regex_method(dfa_enonce):
    with pytest.raises(ValueError):
        dfa_enonce.to_regex("x")


# ----------------------------------------------------------------------
# 57-58. Arden et systèmes d'équations
# ----------------------------------------------------------------------
def test_arden():
    assert str(arden("a", "b")) == "a*b"
    assert str(arden("a|b", "ε")) == "(a|b)*"


def test_system_manual():
    s = SystemOfEquations({"X": ({"X": "a", "Y": "b"}, "∅"), "Y": ({"Y": "b"}, "ε")})
    sol = s.solve()
    assert str(sol["Y"]) == "b*"
    assert sol["X"].equivalent("a*bb*")


def test_system_str():
    s = SystemOfEquations({"X": ({"X": "a", "Y": "b"}, "∅"), "Y": ({"Y": "b"}, "ε")})
    assert str(s) == "X = a·X + b·Y\nY = b·Y + ε"


def test_system_unknown_variable():
    with pytest.raises(ValueError):
        SystemOfEquations({"X": ({"Z": "a"}, "ε")})


def test_system_from_automaton(dfa_mod3):
    s = dfa_mod3.to_equations()
    assert s.initial == "X_0"
    assert "X_0 = b·X_0 + a·X_1 + ε" in str(s)
    assert s.solve_for().equivalent(dfa_mod3.to_regex())


def test_system_steps(dfa_mod3):
    steps = []
    dfa_mod3.to_equations().solve(steps=steps)
    assert steps[0].startswith("Système initial")
    assert any(st.startswith("Arden") for st in steps)
    assert steps[-1].startswith("Solution")


def test_system_custom_order(dfa_mod3):
    s = dfa_mod3.to_equations()
    a = s.solve(order=["X_0", "X_1", "X_2"])["X_0"]
    b = s.solve(order=["X_2", "X_1", "X_0"])["X_0"]
    assert a.equivalent(b)


def test_system_bad_order(dfa_mod3):
    with pytest.raises(ValueError):
        dfa_mod3.to_equations().solve(order=["X_0"])


def test_system_with_epsilon_transitions(nfa_eps):
    assert nfa_eps.to_equations().solve_for().equivalent("(a|b)*abb")


# ----------------------------------------------------------------------
# 55. Automate ↔ grammaire régulière
# ----------------------------------------------------------------------
def test_to_grammar(dfa_enonce):
    g = dfa_enonce.to_grammar()
    assert isinstance(g, RegularGrammar)
    assert g.is_right_linear()
    assert str(g) == "S → aA\nA → bB\nB → aB | ε"


def test_to_grammar_roundtrip(library_examples):
    for fa in library_examples:
        back = fa.to_grammar().to_nfa()
        assert fa.language_equals(back)


def test_to_left_grammar_roundtrip(library_examples):
    for fa in library_examples:
        g = fa.to_left_grammar()
        assert g.is_left_linear()
        assert fa.language_equals(g.to_nfa())


def test_grammar_generate_matches_automaton(dfa_mod3):
    g = dfa_mod3.to_grammar()
    expected = sorted((w for w in words(max_length=4) if dfa_mod3.accepts(w)),
                      key=lambda w: (len(w), w))
    assert g.generate(4) == expected


def test_from_grammar(dfa_enonce):
    g = dfa_enonce.to_grammar()
    assert ExtendedNFA.from_grammar(g).language_equals(dfa_enonce)


def test_many_states_nonterminal_names():
    n = 30
    dfa = ExtendedDFA(states=set(range(n)), input_symbols={"a"},
                      transitions={i: {"a": (i + 1) % n} for i in range(n)},
                      initial_state=0, final_states={0})
    g = dfa.to_grammar()
    assert len(g.nonterminals) == n
    assert g.to_nfa().language_equals(dfa)
