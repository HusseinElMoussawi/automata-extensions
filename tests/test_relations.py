"""Tests des relations entre automates (24, 25, 26) et des contre-exemples."""

from automata_extensions.fa import ExtendedDFA, ExtendedNFA


def test_subset(dfa_enonce, dfa_inaccessible):
    # ab a* ⊆ a(a|b)*
    assert dfa_enonce.language_subset(dfa_inaccessible)
    assert not dfa_inaccessible.language_subset(dfa_enonce)


def test_subset_reflexive(library_examples):
    for fa in library_examples:
        assert fa.language_subset(fa)


def test_subset_empty(dfa_empty, dfa_mod3):
    assert dfa_empty.language_subset(dfa_mod3)


def test_equals_different_structures(dfa_redundant):
    assert dfa_redundant.language_equals(dfa_redundant.minimize())
    assert dfa_redundant.is_equivalent(dfa_redundant.brzozowski())


def test_equals_nfa_vs_dfa(nfa_eps):
    assert nfa_eps.language_equals(nfa_eps.determinize())


def test_not_equal(dfa_enonce, dfa_mod3):
    assert not dfa_enonce.language_equals(dfa_mod3)


def test_equals_matches_library(library_examples):
    from automata.fa.dfa import DFA

    for a in library_examples:
        for b in library_examples:
            if set(a.input_symbols) != set(b.input_symbols):
                continue
            lib = DFA.__eq__(a.to_dfa().complete(), b.to_dfa().complete())
            assert a.language_equals(b) == lib


def test_different_alphabets():
    """Piège n°4 de l'énoncé : comparer des automates d'alphabets différents."""
    a = ExtendedDFA(states={0}, input_symbols={"a"}, transitions={0: {"a": 0}},
                    initial_state=0, final_states={0})
    ab = ExtendedDFA(states={0}, input_symbols={"a", "b"}, transitions={0: {"a": 0, "b": 0}},
                     initial_state=0, final_states={0})
    assert a.language_subset(ab)
    assert not ab.language_subset(a)
    assert a.distinguishing_word(ab) == "b"


def test_disjoint(dfa_enonce, dfa_mod3, dfa_empty):
    assert not dfa_enonce.language_disjoint(dfa_mod3)  # "abaa" est dans les deux
    starts_b = ExtendedDFA(states={0, 1}, input_symbols={"a", "b"},
                           transitions={0: {"b": 1}, 1: {"a": 1, "b": 1}},
                           initial_state=0, final_states={1})
    assert dfa_enonce.language_disjoint(starts_b)
    assert dfa_empty.language_disjoint(dfa_empty)


def test_distinguishing_word(dfa_enonce, dfa_inaccessible):
    w = dfa_enonce.distinguishing_word(dfa_inaccessible)
    assert w == "a"
    assert dfa_enonce.accepts(w) != dfa_inaccessible.accepts(w)


def test_distinguishing_word_none(dfa_redundant):
    assert dfa_redundant.distinguishing_word(dfa_redundant.minimize()) is None


def test_distinguishing_word_is_shortest(dfa_mod3, dfa_single):
    # Σ* contre (#a ≡ 0 mod 3) : le plus court mot rejeté par mod3 est "a"
    assert dfa_mod3.distinguishing_word(dfa_single) == "a"


def test_distinguishing_word_epsilon(dfa_single, dfa_enonce):
    assert dfa_single.distinguishing_word(dfa_enonce) == ""


# ----------------------------------------------------------------------
# Isomorphisme
# ----------------------------------------------------------------------
def test_isomorphic_relabel(dfa_mod3):
    renamed = dfa_mod3.relabel("p")
    mapping = dfa_mod3.isomorphism(renamed)
    assert mapping == {0: "p0", 1: "p1", 2: "p2"}
    assert dfa_mod3.is_isomorphic(renamed)


def test_isomorphic_minimal_dfas(dfa_redundant):
    """Deux DFA minimaux complets équivalents sont isomorphes."""
    assert dfa_redundant.minimize().is_isomorphic(dfa_redundant.brzozowski().complete())


def test_not_isomorphic_but_equivalent(dfa_redundant):
    assert dfa_redundant.language_equals(dfa_redundant.minimize())
    assert not dfa_redundant.is_isomorphic(dfa_redundant.minimize())


def test_isomorphic_with_inaccessible_states(dfa_inaccessible):
    assert dfa_inaccessible.is_isomorphic(dfa_inaccessible.relabel("r"))


def test_isomorphic_nfa(nfa_eps):
    renamed = nfa_eps.relabel("s")
    assert nfa_eps.is_isomorphic(renamed)


def test_not_isomorphic_finals(dfa_mod3):
    other = ExtendedDFA(states={0, 1, 2}, input_symbols={"a", "b"},
                        transitions=dict(dfa_mod3.transitions), initial_state=0,
                        final_states={1})
    assert not dfa_mod3.is_isomorphic(other)


def test_isomorphism_symmetric_graph():
    """Cas où le backtracking doit vraiment chercher."""
    a = ExtendedNFA(states={1, 2, 3}, input_symbols={"a"},
                    transitions={1: {"a": {2, 3}}, 2: {"a": {3}}, 3: {"a": {2}}},
                    initial_state=1, final_states={2, 3})
    b = ExtendedNFA(states={"x", "y", "z"}, input_symbols={"a"},
                    transitions={"x": {"a": {"y", "z"}}, "z": {"a": {"y"}}, "y": {"a": {"z"}}},
                    initial_state="x", final_states={"y", "z"})
    m = a.isomorphism(b)
    assert m is not None and m[1] == "x"
