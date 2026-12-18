"""Tests transverses : architecture (mixins, MRO, immuabilité), compatibilité
avec automata-lib, automates à pile, générateur d'exercices."""

import pickle
from itertools import islice

import pytest
from automata.fa.dfa import DFA
from automata.fa.nfa import NFA
from automata.pda.npda import NPDA

import automata_extensions
from automata_extensions import ExtendedDPDA, ExtendedNPDA, generate_exercise, random_dfa
from automata_extensions.exercises import KINDS, random_nfa, random_regex
from automata_extensions.fa import ExtendedDFA, ExtendedFA, ExtendedNFA
from automata_extensions.fa import mixins


# ----------------------------------------------------------------------
# Architecture
# ----------------------------------------------------------------------
def test_inheritance():
    assert issubclass(ExtendedDFA, DFA) and issubclass(ExtendedDFA, ExtendedFA)
    assert issubclass(ExtendedNFA, NFA)


def test_mixins_before_library_in_mro():
    mro = ExtendedDFA.__mro__
    assert mro.index(mixins.AnalyseMixin) < mro.index(DFA)


def test_mixin_rules():
    """Règles de l'énoncé : pas de __init__, pas d'état, suffixe Mixin."""
    for name in mixins.__all__:
        cls = getattr(mixins, name)
        if not name.endswith("Mixin"):
            continue
        assert "__init__" not in cls.__dict__
        assert cls.__slots__ == ()


def test_immutability(dfa_enonce):
    with pytest.raises(AttributeError):
        dfa_enonce.states = set()


def test_copy_repr_pickle(dfa_enonce, nfa_eps):
    for fa in (dfa_enonce, nfa_eps):
        assert fa.copy().language_equals(fa)
        assert repr(fa).startswith(type(fa).__name__ + "(states=")
        assert pickle.loads(pickle.dumps(fa)).language_equals(fa)


def test_library_methods_still_work(dfa_inaccessible):
    # méthodes d'automata-lib non redéfinies
    assert dfa_inaccessible.minify() == dfa_inaccessible
    assert dfa_inaccessible.isfinite() is False
    assert dfa_inaccessible.accepts_input("ab")
    assert list(islice(dfa_inaccessible.successors("a", strict=True), 2)) == ["aa", "aaa"]


def test_library_constructors_return_extended():
    d = ExtendedDFA.from_nfa(ExtendedNFA.from_regex("ab*"))
    assert isinstance(d, ExtendedDFA)
    assert d.accessible_states()


def test_auto_allow_partial():
    complete = ExtendedDFA(states={0}, input_symbols={"a"}, transitions={0: {"a": 0}},
                           initial_state=0, final_states={0})
    assert not complete.allow_partial
    partial = ExtendedDFA(states={0, 1}, input_symbols={"a"}, transitions={0: {"a": 1}},
                          initial_state=0, final_states={1})
    assert partial.allow_partial and 1 in partial.transitions


def test_explicit_allow_partial_false_still_validated():
    from automata.base.exceptions import MissingSymbolError

    with pytest.raises(MissingSymbolError):
        ExtendedDFA(states={0}, input_symbols={"a", "b"}, transitions={0: {"a": 0}},
                    initial_state=0, final_states=set(), allow_partial=False)


def test_nfa_list_targets():
    nfa = ExtendedNFA(states={0, 1}, input_symbols={"a"}, transitions={0: {"a": [0, 1]}},
                      initial_state=0, final_states={1})
    assert nfa.accepts("aa")


def test_versions():
    assert automata_extensions.AUTOMATA_LIB_VERSION == "9.2.0"
    assert automata_extensions.__version__


# ----------------------------------------------------------------------
# Automates à pile
# ----------------------------------------------------------------------
@pytest.fixture
def npda_palindromes():
    return ExtendedNPDA(
        states={"q0", "q1", "q2"},
        input_symbols={"a", "b"},
        stack_symbols={"A", "B", "#"},
        transitions={
            "q0": {
                "": {"#": {("q2", "#")}},
                "a": {"#": {("q0", ("A", "#"))}, "A": {("q0", ("A", "A")), ("q1", "")},
                      "B": {("q0", ("A", "B"))}},
                "b": {"#": {("q0", ("B", "#"))}, "A": {("q0", ("B", "A"))},
                      "B": {("q0", ("B", "B")), ("q1", "")}},
            },
            "q1": {"": {"#": {("q2", "#")}}, "a": {"A": {("q1", "")}}, "b": {"B": {("q1", "")}}},
        },
        initial_state="q0",
        initial_stack_symbol="#",
        final_states={"q2"},
        acceptance_mode="final_state",
    )


def test_npda_trace(npda_palindromes):
    assert isinstance(npda_palindromes, NPDA)
    trace = npda_palindromes.trace("abba")
    assert trace[0] == ["(q0, abba, #)"]
    assert "(q1, a, A#)" in trace[3]


def test_npda_trace_str(npda_palindromes):
    text = npda_palindromes.trace_str("ab")
    assert text.endswith("=> ab rejeté")


def test_dpda_trace():
    dpda = ExtendedDPDA(
        states={"q0", "q1", "q2", "q3"},
        input_symbols={"a", "b"},
        stack_symbols={"0", "1"},
        transitions={
            "q0": {"a": {"0": ("q1", ("1", "0"))}},
            "q1": {"a": {"1": ("q1", ("1", "1"))}, "b": {"1": ("q2", "")}},
            "q2": {"b": {"1": ("q2", "")}, "": {"0": ("q3", ("0",))}},
        },
        initial_state="q0",
        initial_stack_symbol="0",
        final_states={"q3"},
        acceptance_mode="final_state",
    )
    trace = dpda.trace("aabb")
    assert trace[0] == ["(q0, aabb, 0)"]
    assert trace[2] == ["(q1, bb, 110)"]
    assert dpda.trace_str("aabb").endswith("accepté")


# ----------------------------------------------------------------------
# Exercices
# ----------------------------------------------------------------------
def test_random_dfa_accessible():
    for seed in range(20):
        d = random_dfa(6, seed=seed)
        assert d.accessible_states() == frozenset(d.states)
        assert d.is_complete()


def test_random_dfa_reproducible():
    assert random_dfa(5, seed=42).transitions == random_dfa(5, seed=42).transitions


def test_random_partial_nfa_regex():
    assert random_dfa(6, seed=1, complete=False).accessible_states()
    assert random_nfa(4, seed=1, epsilon=True).states == {0, 1, 2, 3}
    assert random_regex(seed=1).alphabet() <= {"a", "b"}


@pytest.mark.parametrize("kind", KINDS)
def test_generate_exercise(kind):
    ex = generate_exercise(kind, seed=7)
    assert ex.kind == kind and ex.statement and ex.solution_text
    assert str(ex).startswith(f"[{kind}]")


def test_generate_exercise_solutions_are_correct():
    ex = generate_exercise("minimisation", seed=3)
    assert ex.solution.is_minimal() and ex.solution.language_equals(ex.data)
    ex = generate_exercise("determinisation", seed=3)
    assert ex.solution.language_equals(ex.data)
    ex = generate_exercise("automate_vers_regex", seed=3)
    assert ex.data.language_equals(ex.solution.to_dfa(alphabet=ex.data.input_symbols))
    ex = generate_exercise("equivalence", seed=5)
    a, b = ex.data
    assert (ex.solution is None) == a.language_equals(b)


def test_generate_exercise_unknown():
    with pytest.raises(ValueError):
        generate_exercise("magie")
