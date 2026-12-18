"""Tests de l'analyse des états et des décisions (3-9, 13-15, 19, 20, 27, 28,
33, 34, 38)."""

import pytest
from helpers import words

from automata_extensions.fa import ExtendedDFA, ExtendedNFA


# ----------------------------------------------------------------------
# Accessibilité
# ----------------------------------------------------------------------
def test_accessible_states_enonce(dfa_enonce):
    """Test exact de l'énoncé (§3.2.2)."""
    assert dfa_enonce.accessible_states() == {"q0", "q1", "q2"}


def test_accessible_states_inaccessible(dfa_inaccessible):
    assert dfa_inaccessible.accessible_states() == {"q0", "q1", "q2"}
    assert not dfa_inaccessible.is_accessible("q3")
    assert dfa_inaccessible.is_accessible("q2")


def test_accessible_returns_frozenset(dfa_enonce):
    assert isinstance(dfa_enonce.accessible_states(), frozenset)


def test_coaccessible(dfa_inaccessible):
    # q2 est un puits, q3 inaccessible mais co-accessible
    assert dfa_inaccessible.coaccessible_states() == {"q0", "q1", "q3"}
    assert dfa_inaccessible.is_coaccessible("q3")
    assert not dfa_inaccessible.is_coaccessible("q2")


def test_coaccessible_empty_language(dfa_empty):
    assert dfa_empty.coaccessible_states() == {"f"}


def test_useful(dfa_inaccessible):
    assert dfa_inaccessible.useful_states() == {"q0", "q1"}


def test_unknown_state(dfa_enonce):
    with pytest.raises(ValueError):
        dfa_enonce.is_accessible("nope")


# ----------------------------------------------------------------------
# Émondage, sous-automate induit
# ----------------------------------------------------------------------
def test_trim(dfa_inaccessible):
    t = dfa_inaccessible.trim()
    assert set(t.states) == {"q0", "q1"}
    assert t.is_trim()
    assert t.allow_partial  # q0 --b--> puits a disparu
    for w in words():
        assert t.accepts(w) == dfa_inaccessible.accepts(w)


def test_trim_does_not_modify_self(dfa_inaccessible):
    before = set(dfa_inaccessible.states)
    dfa_inaccessible.trim()
    assert set(dfa_inaccessible.states) == before


def test_trim_empty_language(dfa_empty):
    t = dfa_empty.trim()
    assert set(t.states) == {"p"} and not t.final_states


def test_trim_nfa(nfa_two_components):
    t = nfa_two_components.trim()
    assert isinstance(t, ExtendedNFA)
    assert t.is_trim()


def test_is_trim(dfa_enonce, dfa_inaccessible):
    assert dfa_enonce.is_trim()
    assert not dfa_inaccessible.is_trim()


def test_induced_subautomaton(dfa_inaccessible):
    sub = dfa_inaccessible.induced_subautomaton({"q0", "q2"})
    assert set(sub.states) == {"q0", "q2"}
    assert sub.is_empty()


def test_induced_requires_initial(dfa_inaccessible):
    with pytest.raises(ValueError):
        dfa_inaccessible.induced_subautomaton({"q1"})


# ----------------------------------------------------------------------
# Vide, fini, universel
# ----------------------------------------------------------------------
def test_is_empty(dfa_empty, dfa_enonce):
    assert dfa_empty.is_empty()
    assert not dfa_enonce.is_empty()


def test_is_finite(dfa_finite, dfa_enonce, dfa_empty, dfa_inaccessible):
    assert dfa_finite.is_finite()
    assert not dfa_enonce.is_finite()
    assert dfa_empty.is_finite()  # le cycle n'est pas co-accessible
    assert not dfa_inaccessible.is_finite()


def test_epsilon_cycle_does_not_make_language_infinite():
    nfa = ExtendedNFA(states={0, 1, 2}, input_symbols={"a"},
                      transitions={0: {"": {1}}, 1: {"": {0}, "a": {2}}},
                      initial_state=0, final_states={2})
    assert nfa.has_cycle()
    assert nfa.is_finite()


def test_is_finite_matches_library(library_examples):
    from automata.fa.dfa import DFA

    for fa in library_examples:
        lib = DFA.from_nfa(fa.to_nfa()) if not fa._is_dfa() else fa
        assert fa.is_finite() == lib.isfinite()


def test_is_universal(dfa_single, dfa_enonce):
    assert dfa_single.is_universal()
    assert not dfa_enonce.is_universal()


# ----------------------------------------------------------------------
# Reconnaissance
# ----------------------------------------------------------------------
@pytest.mark.parametrize("word,expected", [("ab", True), ("aba", True), ("abaa", True),
                                           ("", False), ("a", False), ("abb", False),
                                           ("b", False)])
def test_accepts_dfa(dfa_enonce, word, expected):
    assert dfa_enonce.accepts(word) is expected


def test_accepts_nfa_eps(nfa_eps):
    assert nfa_eps.accepts("abb")
    assert nfa_eps.accepts("babb")
    assert not nfa_eps.accepts("ab")


def test_accepts_matches_library(library_examples):
    for fa in library_examples:
        for w in words(fa.input_symbols, 5):
            assert fa.accepts(w) == fa.accepts_input(w)


# ----------------------------------------------------------------------
# Complétude, déterminisme, ε-fermeture
# ----------------------------------------------------------------------
def test_is_complete(dfa_enonce, dfa_inaccessible):
    assert not dfa_enonce.is_complete()
    assert dfa_inaccessible.is_complete()


def test_is_deterministic(dfa_enonce, nfa_eps, nfa_two_components):
    assert dfa_enonce.is_deterministic()
    assert not nfa_eps.is_deterministic()
    assert nfa_two_components.is_deterministic()  # NFA dont les transitions sont uniques


def test_epsilon_closure(nfa_eps):
    assert nfa_eps.epsilon_closure(0) == {0, 1}
    assert nfa_eps.epsilon_closure({2, 0}) == {0, 1, 2}
    assert nfa_eps.epsilon_closure([3]) == {3}


def test_epsilon_closure_chain():
    nfa = ExtendedNFA(states={0, 1, 2, 3}, input_symbols={"a"},
                      transitions={0: {"": {1}}, 1: {"": {2}}, 2: {"a": {3}}},
                      initial_state=0, final_states={3})
    assert nfa.epsilon_closure(0) == {0, 1, 2}


def test_epsilon_closure_tuple_state():
    """Un état peut être un tuple (produit) : il ne doit pas être pris pour
    un ensemble d'états."""
    nfa = ExtendedNFA(states={("p", 1), ("q", 2)}, input_symbols={"a"},
                      transitions={("p", 1): {"": {("q", 2)}}},
                      initial_state=("p", 1), final_states={("q", 2)})
    assert nfa.epsilon_closure(("p", 1)) == {("p", 1), ("q", 2)}


# ----------------------------------------------------------------------
# Préfixe clos
# ----------------------------------------------------------------------
def test_is_prefix_closed():
    # a* est préfixe clos ; a*b ne l'est pas
    a_star = ExtendedDFA(states={0}, input_symbols={"a", "b"},
                         transitions={0: {"a": 0}}, initial_state=0, final_states={0})
    assert a_star.is_prefix_closed()
    a_star_b = ExtendedDFA(states={0, 1}, input_symbols={"a", "b"},
                           transitions={0: {"a": 0, "b": 1}}, initial_state=0,
                           final_states={1})
    assert not a_star_b.is_prefix_closed()


def test_is_prefix_closed_finite(dfa_finite):
    assert dfa_finite.is_prefix_closed() is False  # ε ∉ L alors que a ∈ L


def test_largest_prefix_closed_sublanguage():
    # le résultat doit contenir exactement les mots dont tous les préfixes sont dans L
    dfa = ExtendedDFA(states={0, 1, 2}, input_symbols={"a", "b"},
                      transitions={0: {"a": 0, "b": 1}, 1: {"a": 2, "b": 0}, 2: {"a": 2, "b": 2}},
                      initial_state=0, final_states={0, 2})
    sub = dfa.largest_prefix_closed_sublanguage()
    assert sub.is_prefix_closed()
    for w in words():
        expected = all(dfa.accepts(w[:i]) for i in range(len(w) + 1))
        assert sub.accepts(w) == expected


def test_largest_prefix_closed_initial_not_final(dfa_enonce):
    assert dfa_enonce.largest_prefix_closed_sublanguage().is_empty()
