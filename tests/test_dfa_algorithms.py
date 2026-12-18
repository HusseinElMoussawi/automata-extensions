"""Tests des transformations : complétion, complément, déterminisation,
ε-suppression, miroir, produit, opérations rationnelles, quotients,
minimisation (21-23, 29-32, 35-37, 42-48, 50, 52)."""

import pytest
from automata.fa.dfa import DFA
from automata.fa.nfa import NFA
from helpers import same_language, words

from automata_extensions.fa import ExtendedDFA, ExtendedNFA


# ----------------------------------------------------------------------
# 21. Complétion
# ----------------------------------------------------------------------
def test_complete(dfa_enonce):
    c = dfa_enonce.complete()
    assert c.is_complete()
    assert not c.allow_partial
    assert "puits" in c.states and "puits" not in c.final_states
    assert same_language(c, dfa_enonce)


def test_complete_already_complete(dfa_inaccessible):
    c = dfa_inaccessible.complete()
    assert set(c.states) == set(dfa_inaccessible.states)


def test_complete_sink_name_collision():
    dfa = ExtendedDFA(states={"puits"}, input_symbols={"a", "b"},
                      transitions={"puits": {"a": "puits"}}, initial_state="puits",
                      final_states={"puits"})
    assert "puits_1" in dfa.complete().states


def test_complete_custom_sink(dfa_enonce):
    assert "trap" in dfa_enonce.complete(sink="trap").states


def test_complete_nfa(nfa_two_components):
    c = nfa_two_components.complete()
    assert isinstance(c, ExtendedNFA) and c.is_complete()
    assert same_language(c, nfa_two_components)


# ----------------------------------------------------------------------
# 22. Complément
# ----------------------------------------------------------------------
def test_complement_partial_dfa(dfa_enonce):
    comp = dfa_enonce.complement()
    for w in words():
        assert comp.accepts(w) != dfa_enonce.accepts(w)


def test_complement_operator(dfa_enonce):
    comp = ~dfa_enonce  # l'opérateur d'automata-lib appelle notre complement()
    assert isinstance(comp, ExtendedDFA)
    assert comp.accepts("") and not comp.accepts("ab")


def test_complement_nfa(nfa_eps):
    comp = nfa_eps.complement()
    for w in words():
        assert comp.accepts(w) != nfa_eps.accepts(w)


def test_complement_matches_library(dfa_inaccessible):
    lib = DFA.complement(dfa_inaccessible)
    assert dfa_inaccessible.complement() == lib


def test_complement_minify(dfa_redundant):
    assert dfa_redundant.complement(minify=True).is_minimal()


# ----------------------------------------------------------------------
# 35. Déterminisation
# ----------------------------------------------------------------------
def test_determinize(nfa_eps):
    d = nfa_eps.determinize()
    assert isinstance(d, ExtendedDFA)
    assert d.initial_state == frozenset({0, 1})
    assert same_language(d, nfa_eps)
    assert len(d.states) == 4


def test_determinize_matches_library(nfa_eps):
    assert nfa_eps.determinize().complete() == DFA.from_nfa(nfa_eps)


def test_determinize_include_empty():
    nfa = ExtendedNFA(states={0, 1}, input_symbols={"a", "b"},
                      transitions={0: {"a": {1}}}, initial_state=0, final_states={1})
    d = nfa.determinize(include_empty=True)
    assert frozenset() in d.states and d.is_complete()


def test_determinize_exponential_blowup():
    """(a|b)*a(a|b)^{n-1} : n+1 états en NFA, 2^n en DFA."""
    n = 5
    states = set(range(n + 1))
    trans = {0: {"a": {0, 1}, "b": {0}}}
    for i in range(1, n):
        trans[i] = {"a": {i + 1}, "b": {i + 1}}
    nfa = ExtendedNFA(states=states, input_symbols={"a", "b"}, transitions=trans,
                      initial_state=0, final_states={n})
    assert len(nfa.determinize().states) == 2 ** n


# ----------------------------------------------------------------------
# 36-37. Miroir, suppression des ε
# ----------------------------------------------------------------------
def test_reverse(dfa_enonce):
    r = dfa_enonce.reverse()
    for w in words():
        assert r.accepts(w) == dfa_enonce.accepts(w[::-1])


def test_reverse_several_finals(dfa_finite):
    r = dfa_finite.reverse()
    assert r.initial_state not in dfa_finite.states
    for w in words():
        assert r.accepts(w) == dfa_finite.accepts(w[::-1])


def test_reverse_twice(nfa_eps):
    assert same_language(nfa_eps.reverse().reverse(), nfa_eps)


def test_remove_epsilon(nfa_eps):
    n = nfa_eps.remove_epsilon()
    assert all(a != "" for _p, a, _q in n.edges())
    assert set(n.states) == set(nfa_eps.states)
    assert same_language(n, nfa_eps)


def test_remove_epsilon_final_propagation():
    nfa = ExtendedNFA(states={0, 1}, input_symbols={"a"},
                      transitions={0: {"": {1}}}, initial_state=0, final_states={1})
    n = nfa.remove_epsilon()
    assert 0 in n.final_states and n.accepts("")


# ----------------------------------------------------------------------
# 23, 42-44. Produit et opérations booléennes
# ----------------------------------------------------------------------
@pytest.mark.parametrize("mode,op", [
    ("intersection", lambda x, y: x and y),
    ("union", lambda x, y: x or y),
    ("difference", lambda x, y: x and not y),
    ("symmetric_difference", lambda x, y: x != y),
])
def test_product_modes(dfa_enonce, dfa_mod3, mode, op):
    p = dfa_enonce.product(dfa_mod3, mode)
    assert all(isinstance(q, tuple) for q in p.states)
    for w in words():
        assert p.accepts(w) == op(dfa_enonce.accepts(w), dfa_mod3.accepts(w))


def test_product_is_lazy(dfa_mod3):
    # seuls les couples accessibles sont construits
    p = dfa_mod3.product(dfa_mod3, "intersection")
    assert len(p.states) == 3


def test_product_unknown_mode(dfa_mod3):
    with pytest.raises(ValueError):
        dfa_mod3.product(dfa_mod3, "xor")


def test_product_different_alphabets():
    a_only = ExtendedDFA(states={0}, input_symbols={"a"}, transitions={0: {"a": 0}},
                         initial_state=0, final_states={0})
    b_only = ExtendedDFA(states={0}, input_symbols={"b"}, transitions={0: {"b": 0}},
                         initial_state=0, final_states={0})
    u = a_only.union(b_only)
    assert u.input_symbols == {"a", "b"}
    assert u.accepts("aaa") and u.accepts("bb") and not u.accepts("ab")


def test_union_operator_library(dfa_enonce, dfa_mod3):
    u = dfa_enonce | dfa_mod3  # opérateur d'automata-lib -> notre union
    for w in words():
        assert u.accepts(w) == (dfa_enonce.accepts(w) or dfa_mod3.accepts(w))


def test_union_epsilon_method(nfa_eps, dfa_mod3):
    u = nfa_eps.union(dfa_mod3)  # NFA -> méthode epsilon par défaut
    assert isinstance(u, ExtendedNFA)
    for w in words():
        assert u.accepts(w) == (nfa_eps.accepts(w) or dfa_mod3.accepts(w))


def test_union_same_state_names(dfa_mod3):
    u = dfa_mod3.union(dfa_mod3, method="epsilon")
    assert same_language(u, dfa_mod3)


def test_intersection_difference_vs_library(dfa_inaccessible, dfa_redundant):
    assert dfa_inaccessible.intersection(dfa_redundant) == \
        DFA.intersection(dfa_inaccessible, dfa_redundant)
    assert dfa_inaccessible.difference(dfa_redundant) == \
        DFA.difference(dfa_inaccessible, dfa_redundant)


# ----------------------------------------------------------------------
# 45-46. Concaténation, étoile
# ----------------------------------------------------------------------
def test_concatenate(dfa_finite, dfa_mod3):
    c = dfa_finite.concatenate(dfa_mod3)
    for w in words(max_length=5):
        expected = any(dfa_finite.accepts(w[:i]) and dfa_mod3.accepts(w[i:])
                       for i in range(len(w) + 1))
        assert c.accepts(w) == expected


def test_concatenate_matches_library(nfa_eps):
    lib = NFA.concatenate(nfa_eps.to_nfa(), nfa_eps.to_nfa())
    assert same_language(nfa_eps.concatenate(nfa_eps), lib)


def test_kleene_star(dfa_finite):
    s = dfa_finite.kleene_star()
    assert s.accepts("")
    lib = NFA.kleene_star(dfa_finite.to_nfa())
    assert same_language(s, lib)


def test_star_no_spurious_words():
    """Piège classique : rendre l'état initial final ajoute des mots."""
    # L = a*b : l'état initial a une boucle ; L* ne doit pas contenir "a"
    dfa = ExtendedDFA(states={0, 1}, input_symbols={"a", "b"},
                      transitions={0: {"a": 0, "b": 1}}, initial_state=0, final_states={1})
    s = dfa.star()
    assert s.accepts("") and s.accepts("abab") and not s.accepts("a")


def test_plus(dfa_finite):
    p = dfa_finite.plus()
    assert not p.accepts("") and p.accepts("aba")


# ----------------------------------------------------------------------
# 47-48. Quotients
# ----------------------------------------------------------------------
def test_quotient_left_word(dfa_enonce):
    q = dfa_enonce.quotient_left("a")
    for w in words():
        assert q.accepts(w) == dfa_enonce.accepts("a" + w)


def test_quotient_left_word_blocking(dfa_enonce):
    assert dfa_enonce.quotient_left("b").is_empty()


def test_quotient_left_nfa(nfa_eps):
    q = nfa_eps.quotient_left("ab")
    for w in words():
        assert q.accepts(w) == nfa_eps.accepts("ab" + w)


def test_quotient_left_language(nfa_eps, dfa_finite):
    q = nfa_eps.quotient_left(dfa_finite)
    # convention automata-lib : M1.left_quotient(M2) = L(M2)⁻¹ L(M1)
    lib = NFA.left_quotient(nfa_eps.to_nfa(), dfa_finite.to_nfa())
    assert same_language(q, lib)


@pytest.mark.parametrize("method", ["direct", "reverse"])
def test_quotient_right_word(nfa_eps, method):
    q = nfa_eps.quotient_right("bb", method=method)
    for w in words():
        assert q.accepts(w) == nfa_eps.accepts(w + "bb")


@pytest.mark.parametrize("method", ["direct", "reverse"])
def test_quotient_right_language(dfa_mod3, dfa_finite, method):
    q = dfa_mod3.quotient_right(dfa_finite, method=method)
    lib = NFA.right_quotient(dfa_mod3.to_nfa(), dfa_finite.to_nfa())
    assert same_language(q, lib)


def test_quotient_right_keeps_dfa(dfa_mod3):
    assert isinstance(dfa_mod3.quotient_right("a"), ExtendedDFA)


# ----------------------------------------------------------------------
# 29-32. Minimisation
# ----------------------------------------------------------------------
def test_distinguishable_pairs(dfa_redundant):
    pairs = dfa_redundant.distinguishable_pairs()
    assert frozenset({"q1", "q2"}) not in pairs
    assert frozenset({"q0", "q1"}) in pairs


def test_distinguishing_suffixes_are_witnesses(dfa_mod3):
    table = dfa_mod3.distinguishing_suffixes()
    t = dfa_mod3.transitions
    for pair, w in table.items():
        p, q = tuple(pair)
        for a in w:
            p, q = t[p][a], t[q][a]
        assert (p in dfa_mod3.final_states) != (q in dfa_mod3.final_states)


def test_moore_steps(dfa_redundant):
    steps = dfa_redundant.moore_steps()
    assert steps[0] == [frozenset({"q0", "q1", "q2"}), frozenset({"q3"})]
    assert steps[-1] == [frozenset({"q0"}), frozenset({"q1", "q2"}), frozenset({"q3"})]


def test_equivalence_classes(dfa_redundant):
    assert frozenset({"q1", "q2"}) in dfa_redundant.equivalence_classes()


def test_is_minimal(dfa_redundant, dfa_mod3, dfa_inaccessible, nfa_eps):
    assert not dfa_redundant.is_minimal()
    assert dfa_mod3.is_minimal()
    assert not dfa_inaccessible.is_minimal()  # état inaccessible
    assert not nfa_eps.is_minimal()


def test_minimize(dfa_redundant):
    m = dfa_redundant.minimize()
    assert len(m.states) == 3
    assert m.is_minimal()
    assert frozenset({"q1", "q2"}) in m.states
    assert m == dfa_redundant  # égalité de langages d'automata-lib


def test_minimize_matches_library(library_examples):
    for fa in library_examples:
        lib = DFA.from_nfa(NFA(**fa.to_nfa().input_parameters))
        lib = (lib.to_complete() if lib.allow_partial else lib).minify()
        assert len(fa.minimize().states) == len(lib.states)
        assert fa.minimize() == lib


def test_minimize_keep_sink_false(dfa_enonce):
    m = dfa_enonce.minimize(keep_sink=False)
    assert "puits" not in m.states and m.allow_partial


def test_minimize_idempotent(dfa_redundant):
    m = dfa_redundant.minimize()
    assert len(m.minimize().states) == len(m.states)


# ----------------------------------------------------------------------
# 50. Brzozowski
# ----------------------------------------------------------------------
def test_brzozowski_minimal(library_examples):
    for fa in library_examples:
        b = fa.brzozowski()
        assert same_language(b, fa, alphabet=fa.input_symbols, max_length=5)
        # minimal partiel = minimal complet sans son puits
        assert len(b.states) == len(fa.minimize(keep_sink=False).states)


def test_brzozowski_isomorphic_to_moore(dfa_redundant):
    assert dfa_redundant.brzozowski().complete().is_isomorphic(
        dfa_redundant.minimize().relabel())


# ----------------------------------------------------------------------
# Divers
# ----------------------------------------------------------------------
def test_relabel(nfa_eps):
    d = nfa_eps.determinize().relabel()
    assert set(d.states) == {"q0", "q1", "q2", "q3"}
    assert d.initial_state == "q0"


def test_with_alphabet(dfa_enonce):
    d = dfa_enonce.with_alphabet({"c"})
    assert d.input_symbols == {"a", "b", "c"} and not d.accepts("abc")


def test_chaining_is_pure(dfa_inaccessible):
    """Composition fluide sans effet de bord."""
    states_before = set(dfa_inaccessible.states)
    r = dfa_inaccessible.trim().complete().complement().minimize().to_regex()
    assert set(dfa_inaccessible.states) == states_before
    assert str(r)
