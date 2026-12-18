"""Tests des objets algébriques (59-62) : classes de Myhill–Nerode,
résiduels, morphismes, monoïdes."""

import pytest
from helpers import same_language

from automata_extensions import Regex


# ----------------------------------------------------------------------
# 59. Classes de Myhill–Nerode
# ----------------------------------------------------------------------
def test_nerode_classes(dfa_redundant):
    classes = dfa_redundant.nerode_classes()
    assert classes == {"": frozenset({"q0"}), "a": frozenset({"q1", "q2"}),
                       "aa": frozenset({"q3"})}


def test_nerode_count_equals_minimal(library_examples):
    for fa in library_examples:
        assert len(fa.nerode_classes()) == len(fa.minimize().states)


# ----------------------------------------------------------------------
# 60. Résiduels
# ----------------------------------------------------------------------
def test_residual(dfa_enonce):
    r = dfa_enonce.residual("ab")
    assert r.accepts("") and r.accepts("aa") and not r.accepts("b")


def test_residuals_count():
    d = Regex("(a|b)*abb").to_dfa()
    assert set(d.residuals()) == {"", "a", "ab", "abb"}


def test_residual_automaton(dfa_mod3):
    ra = dfa_mod3.residual_automaton()
    assert set(ra.states) == {"ε", "a", "aa"}
    assert ra.initial_state == "ε" and ra.final_states == {"ε"}
    assert ra.is_isomorphic(dfa_mod3.minimize())
    assert same_language(ra, dfa_mod3)
    assert len(ra.states) == len(dfa_mod3.minimize().states)


def test_residual_automaton_is_minimal(library_examples):
    for fa in library_examples:
        ra = fa.residual_automaton()
        assert ra.is_minimal()
        assert ra.language_equals(fa)


# ----------------------------------------------------------------------
# 61. Morphismes
# ----------------------------------------------------------------------
def test_find_morphism_to_minimal(dfa_redundant):
    m = dfa_redundant.minimize()
    phi = dfa_redundant.find_morphism(m)
    assert phi == {"q0": "q0", "q1": frozenset({"q1", "q2"}),
                   "q2": frozenset({"q1", "q2"}), "q3": "q3"}
    assert dfa_redundant.is_morphism(m, phi)


def test_no_morphism(dfa_mod3, dfa_redundant):
    assert dfa_mod3.find_morphism(dfa_redundant.minimize()) is None


def test_is_morphism_rejects_bad_mapping(dfa_redundant):
    m = dfa_redundant.minimize()
    bad = {"q0": "q3", "q1": "q3", "q2": "q3", "q3": "q3"}
    assert not dfa_redundant.is_morphism(m, bad)
    assert not dfa_redundant.is_morphism(m, {"q0": "q0"})


def test_quotient_by_congruence(dfa_redundant):
    q = dfa_redundant.quotient_by([{"q0"}, {"q1", "q2"}, {"q3"}])
    assert len(q.states) == 3 and q.language_equals(dfa_redundant)


def test_quotient_by_not_congruence(dfa_redundant):
    with pytest.raises(ValueError):
        dfa_redundant.quotient_by([{"q0", "q3"}, {"q1", "q2"}])
    with pytest.raises(ValueError):
        dfa_redundant.quotient_by([{"q0", "q1"}, {"q2"}, {"q3"}])
    with pytest.raises(ValueError):
        dfa_redundant.quotient_by([{"q0"}, {"q1"}])


def test_canonical_morphism(dfa_redundant):
    phi = dfa_redundant.canonical_morphism()
    assert dfa_redundant.is_morphism(dfa_redundant.minimize(), phi)


# ----------------------------------------------------------------------
# 62. Monoïdes
# ----------------------------------------------------------------------
def test_transition_monoid_mod3(dfa_mod3):
    m = dfa_mod3.transition_monoid()
    assert len(m) == 3  # groupe cyclique Z/3Z
    assert set(m.elements) == {"", "a", "aa"}
    assert m.multiply("aa", "a") == ""
    assert m.is_commutative()
    assert not m.is_aperiodic()
    assert m.idempotents() == [""]
    assert m.accepting_elements() == [""]


def test_syntactic_monoid_abb():
    d = Regex("(a|b)*abb").to_dfa()
    m = d.syntactic_monoid()
    assert len(m) == 7
    assert m.is_aperiodic()  # langage sans étoile
    assert not m.is_commutative()


def test_syntactic_monoid_independent_of_automaton(dfa_redundant):
    assert len(dfa_redundant.syntactic_monoid()) == \
        len(dfa_redundant.minimize().relabel().syntactic_monoid())


def test_monoid_representative_and_table(dfa_mod3):
    m = dfa_mod3.syntactic_monoid()
    assert m.representative("aaaa") == "a"
    assert m.representative("bab") == "a"
    table = m.table()
    assert len(table) == 3 and all(len(row) == 3 for row in table)
    assert "| · |" in m.to_markdown()
    assert "élément" in str(m)


def test_monoid_transformation(dfa_mod3):
    m = dfa_mod3.syntactic_monoid()
    assert m.transformation("a") == m.elements["a"]


def test_monoid_trivial(dfa_single):
    m = dfa_single.syntactic_monoid()
    assert len(m) == 1 and m.is_aperiodic()
