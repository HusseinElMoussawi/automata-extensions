"""Tests aléatoires (« property-based ») : sur des automates tirés au hasard,
chaque algorithme de l'extension est comparé à l'implémentation de référence
d'automata-lib et/ou à une énumération exhaustive des mots courts.

Les graines sont fixées : les tests sont reproductibles.
"""

import pytest
from automata.fa.dfa import DFA
from automata.fa.nfa import NFA
from helpers import same_language, words

from automata_extensions import Language
from automata_extensions.exercises import random_dfa, random_nfa, random_regex

SEEDS = range(25)


def lib_dfa(fa):
    """DFA complet d'automata-lib équivalent (oracle)."""
    d = DFA.from_nfa(NFA(**fa.to_nfa().input_parameters))
    return d.to_complete() if d.allow_partial else d


@pytest.mark.parametrize("seed", SEEDS)
def test_determinize_vs_library(seed):
    nfa = random_nfa(4, seed=seed, epsilon=True)
    assert nfa.determinize().complete() == lib_dfa(nfa)


@pytest.mark.parametrize("seed", SEEDS)
def test_minimize_vs_library(seed):
    dfa = random_dfa(6, seed=seed, complete=seed % 2 == 0)
    lib = lib_dfa(dfa).minify()
    ours = dfa.minimize()
    assert len(ours.states) == len(lib.states)
    assert ours == lib
    assert ours.is_minimal()
    assert len(dfa.brzozowski().states) == len(dfa.minimize(keep_sink=False).states)
    assert dfa.residual_automaton().is_isomorphic(ours)


@pytest.mark.parametrize("seed", SEEDS)
def test_boolean_ops_vs_library(seed):
    a = random_dfa(4, seed=seed)
    b = random_dfa(4, seed=seed + 1000)
    la, lb = lib_dfa(a), lib_dfa(b)
    assert a.union(b) == (la | lb)
    assert a.intersection(b) == (la & lb)
    assert a.difference(b) == (la - lb)
    assert a.symmetric_difference(b) == (la ^ lb)
    assert a.complement() == ~la
    assert a.language_subset(b) == la.issubset(lb)
    assert a.language_disjoint(b) == la.isdisjoint(lb)
    assert a.language_equals(b) == (la == lb)
    w = a.distinguishing_word(b)
    assert (w is None) == (la == lb)
    if w is not None:
        assert a.accepts(w) != b.accepts(w)


@pytest.mark.parametrize("seed", SEEDS)
def test_rational_ops_vs_library(seed):
    a = random_nfa(3, seed=seed, epsilon=True)
    b = random_nfa(3, seed=seed + 1000)
    na, nb = NFA(**a.input_parameters), NFA(**b.input_parameters)
    assert same_language(a.reverse(), na.reverse(), max_length=5)
    assert same_language(a.concatenate(b), na.concatenate(nb), max_length=5)
    assert same_language(a.kleene_star(), na.kleene_star(), max_length=5)
    assert same_language(a.union(b), na.union(nb), max_length=5)
    assert same_language(a.remove_epsilon(), a, max_length=5)


@pytest.mark.parametrize("seed", SEEDS)
def test_to_regex_methods_agree(seed):
    dfa = random_dfa(4, seed=seed)
    for method in ("elimination", "arden", "library"):
        r = dfa.to_regex(method)
        assert r.to_dfa(alphabet=dfa.input_symbols).language_equals(dfa), method


@pytest.mark.parametrize("seed", SEEDS)
def test_regex_conversions_vs_library(seed):
    r = random_regex(4, seed=seed)
    lib = NFA.from_regex(r.to_library_string(), input_symbols={"a", "b"})
    for fa in (r.to_nfa(), r.to_glushkov_nfa(), r.to_dfa(alphabet="ab"),
               r.to_dfa("positions", alphabet="ab")):
        assert same_language(fa, lib, max_length=5)
    assert r.simplify().equivalent(r)


@pytest.mark.parametrize("seed", SEEDS)
def test_grammar_round_trip(seed):
    dfa = random_dfa(4, seed=seed, complete=False)
    assert dfa.to_grammar().to_nfa().language_equals(dfa)
    assert dfa.to_left_grammar().to_nfa().language_equals(dfa)


@pytest.mark.parametrize("seed", SEEDS)
def test_quotients_by_language(seed):
    """Oracle indépendant : v ∈ K⁻¹L ⇔ K ∩ L·v⁻¹ ≠ ∅ et v ∈ L·K⁻¹ ⇔ K ∩ v⁻¹L ≠ ∅
    (quotients par un mot + intersection, eux-mêmes testés contre
    automata-lib). On compare aussi à automata-lib quand celle-ci ne lève pas
    d'exception (sa version 9.2.0 échoue sur certains automates)."""
    from automata.base.exceptions import MissingStateError

    a = random_nfa(3, seed=seed)
    k = random_nfa(3, seed=seed + 7)
    left, right = a.quotient_left(k), a.quotient_right(k)
    right_rev = a.quotient_right(k, method="reverse")
    for v in words(max_length=4):
        assert left.accepts(v) == (not k.intersection(a.quotient_right(v)).is_empty())
        expected = not k.intersection(a.quotient_left(v)).is_empty()
        assert right.accepts(v) == expected
        assert right_rev.accepts(v) == expected
    na, nk = NFA(**a.input_parameters), NFA(**k.input_parameters)
    try:
        lib_left, lib_right = na.left_quotient(nk), na.right_quotient(nk)
    except MissingStateError:
        return
    assert same_language(left, lib_left, max_length=5)
    assert same_language(right, lib_right, max_length=5)


@pytest.mark.parametrize("seed", range(10))
def test_shuffle_vs_library(seed):
    a = random_dfa(3, seed=seed)
    b = random_dfa(2, seed=seed + 50)
    ours = Language.from_automaton(a).shuffle(Language.from_automaton(b))
    lib = NFA(**a.to_nfa().input_parameters).shuffle_product(NFA(**b.to_nfa().input_parameters))
    assert same_language(ours, lib, max_length=5)


@pytest.mark.parametrize("seed", range(10))
def test_finiteness_vs_library(seed):
    dfa = random_dfa(5, seed=seed, complete=False)
    assert dfa.is_finite() == lib_dfa(dfa).isfinite()
    assert dfa.is_empty() == lib_dfa(dfa).isempty()
