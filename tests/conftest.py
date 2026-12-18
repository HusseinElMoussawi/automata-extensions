"""Fixtures partagées par les tests.

Chaque algorithme est testé sur une petite famille d'automates représentatifs
(cas nominal, état inaccessible, état puits, langage vide, automate réduit à
un état, plusieurs composantes, ε-transitions) et, pour les opérations sur
les langages, comparé à un **oracle** : énumération brute de tous les mots
courts et/ou résultat d'automata-lib.
"""

import pytest

from automata_extensions.fa import ExtendedDFA, ExtendedNFA


@pytest.fixture
def dfa_enonce():
    """Exemple de l'énoncé (DFA partiel)."""
    return ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a", "b"},
        transitions={"q0": {"a": "q1"}, "q1": {"b": "q2"}, "q2": {"a": "q2"}},
        initial_state="q0",
        final_states={"q2"},
    )


@pytest.fixture
def dfa_test_install():
    """DFA du test d'installation de l'énoncé (§2.1) : langage a+."""
    return ExtendedDFA(
        states={"1", "2", "3"},
        input_symbols={"a", "b"},
        transitions={"1": {"a": "2", "b": "3"}, "2": {"a": "2", "b": "3"},
                     "3": {"a": "3", "b": "3"}},
        initial_state="1",
        final_states={"2"},
    )


@pytest.fixture
def dfa_inaccessible():
    """DFA complet avec un état inaccessible (q3) et un puits (q2).

    Langage : mots qui commencent par a.
    """
    return ExtendedDFA(
        states={"q0", "q1", "q2", "q3"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1", "b": "q2"},
            "q1": {"a": "q1", "b": "q1"},
            "q2": {"a": "q2", "b": "q2"},
            "q3": {"a": "q0", "b": "q1"},
        },
        initial_state="q0",
        final_states={"q1"},
    )


@pytest.fixture
def dfa_mod3():
    """Nombre de a multiple de 3 (minimal, 3 états, cyclique)."""
    return ExtendedDFA(
        states={0, 1, 2},
        input_symbols={"a", "b"},
        transitions={0: {"a": 1, "b": 0}, 1: {"a": 2, "b": 1}, 2: {"a": 0, "b": 2}},
        initial_state=0,
        final_states={0},
    )


@pytest.fixture
def dfa_redundant():
    """DFA non minimal : q1 et q2 sont équivalents. Langage : mots de
    longueur ≥ 2."""
    return ExtendedDFA(
        states={"q0", "q1", "q2", "q3"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1", "b": "q2"},
            "q1": {"a": "q3", "b": "q3"},
            "q2": {"a": "q3", "b": "q3"},
            "q3": {"a": "q3", "b": "q3"},
        },
        initial_state="q0",
        final_states={"q3"},
    )


@pytest.fixture
def dfa_empty():
    """Langage vide : l'état final n'est pas accessible."""
    return ExtendedDFA(
        states={"p", "f"},
        input_symbols={"a"},
        transitions={"p": {"a": "p"}, "f": {"a": "f"}},
        initial_state="p",
        final_states={"f"},
    )


@pytest.fixture
def dfa_single():
    """Automate à un seul état final : Σ*."""
    return ExtendedDFA(states={"s"}, input_symbols={"a", "b"},
                       transitions={"s": {"a": "s", "b": "s"}},
                       initial_state="s", final_states={"s"})


@pytest.fixture
def dfa_finite():
    """Langage fini {a, ab, b}."""
    return ExtendedDFA(
        states={0, 1, 2, 3},
        input_symbols={"a", "b"},
        transitions={0: {"a": 1, "b": 2}, 1: {"b": 3}},
        initial_state=0,
        final_states={1, 2, 3},
    )


@pytest.fixture
def nfa_eps():
    """ε-NFA de (a|b)*abb construit à la main (style Thompson simplifié)."""
    return ExtendedNFA(
        states={0, 1, 2, 3, 4},
        input_symbols={"a", "b"},
        transitions={
            0: {"": {1}, "a": {0}, "b": {0}},
            1: {"a": {2}},
            2: {"b": {3}},
            3: {"b": {4}},
        },
        initial_state=0,
        final_states={4},
    )


@pytest.fixture
def nfa_two_components():
    """NFA avec deux composantes fortement connexes non triviales."""
    return ExtendedNFA(
        states={"A", "B", "C", "D"},
        input_symbols={"a", "b"},
        transitions={
            "A": {"a": {"B"}},
            "B": {"a": {"A"}, "b": {"C"}},
            "C": {"b": {"D"}},
            "D": {"a": {"C"}},
        },
        initial_state="A",
        final_states={"D"},
    )


@pytest.fixture
def library_examples(dfa_enonce, dfa_inaccessible, dfa_mod3, dfa_redundant, dfa_empty,
                     dfa_single, dfa_finite, nfa_eps, nfa_two_components, dfa_test_install):
    """Tous les automates de test (pour les tests paramétrés)."""
    return [dfa_enonce, dfa_inaccessible, dfa_mod3, dfa_redundant, dfa_empty,
            dfa_single, dfa_finite, nfa_eps, nfa_two_components, dfa_test_install]
