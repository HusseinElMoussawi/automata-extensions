"""Tests de l'interface Language (énoncé §2.4)."""

import pytest
from helpers import words

from automata_extensions import Language
from automata_extensions.grammar import ContextFreeGrammar, RegularGrammar


def test_from_regex_accepts():
    L = Language.from_regex("(a|b)*abb")
    assert L.accepts("aabb") and "babb" in L and not L.contains("ab")


def test_symbol_outside_alphabet():
    assert not Language.from_regex("a*").accepts("b")


def test_equality_is_semantic():
    assert Language.from_regex("(a|b)*") == Language.from_regex("(a*b*)*")
    assert Language.from_regex("a*") != Language.from_regex("a+")


def test_boolean_operators():
    L1, L2 = Language.from_regex("a*b"), Language.from_regex("ab*")
    assert (L1 & L2) == Language.from_regex("ab")
    assert (L1 | L2).enumerate(3) == ["a", "b", "ab", "aab", "abb"]
    assert (L1 - L2).accepts("aab") and not (L1 - L2).accepts("ab")
    comp = ~L1
    for w in words(max_length=5):
        assert comp.accepts(w) != L1.accepts(w)


def test_rational_operations():
    a, b = Language.from_regex("a"), Language.from_regex("b")
    assert (a + b) == Language.from_regex("ab")
    assert a.star() == Language.from_regex("a*")
    assert a.plus() == Language.from_regex("aa*")
    assert Language.from_regex("ab*").reverse() == Language.from_regex("b*a")


def test_string_operand():
    assert Language.from_regex("a") | "b" == Language.from_regex("a|b")


def test_shuffle():
    L = Language.from_regex("ab").shuffle(Language.from_regex("c"))
    assert L.enumerate(3) == ["abc", "acb", "cab"]


def test_shuffle_infinite():
    L = Language.from_regex("a*").shuffle(Language.from_regex("b"))
    assert L == Language.from_regex("a*ba*")


def test_quotients():
    L = Language.from_regex("abc|abd")
    assert L.quotient_left("ab") == Language.from_regex("c|d", alphabet="abcd")
    assert L.quotient_right("c") == Language.from_regex("ab", alphabet="abcd")
    assert L.quotient_left(Language.from_regex("a|ab", alphabet="abcd")) == \
        Language.from_regex("bc|bd|c|d", alphabet="abcd")


def test_decisions():
    assert Language.from_regex("∅", alphabet="a").is_empty()
    assert Language.from_regex("ab|ba").is_finite()
    assert not Language.from_regex("a*").is_finite()
    assert Language.from_regex("(a|b)*").is_universal()


def test_cardinality():
    assert Language.from_regex("(a|b)(a|b)").cardinality() == 4
    assert len(Language.from_words(["a", "ab", "abc", "b"])) == 4
    with pytest.raises(ValueError):
        Language.from_regex("a*").cardinality()


def test_inclusion():
    assert Language.from_regex("ab") <= Language.from_regex("a*b*")
    assert Language.from_regex("ab") < Language.from_regex("a*b*")
    assert Language.from_regex("ab").issubset("a*b*")
    assert Language.from_regex("a+").isdisjoint("b+")


def test_constructors():
    sigma = "ab"
    assert Language.empty(sigma).is_empty()
    assert Language.universal(sigma).is_universal()
    assert Language.from_words(["ab", "b"]).enumerate(4) == ["b", "ab"]
    g = RegularGrammar.from_string("S -> aS | b")
    assert Language.from_grammar(g) == Language.from_regex("a*b")
    with pytest.raises(ValueError):
        Language.from_grammar(ContextFreeGrammar.from_string("S -> aSb | ε"))


def test_conversions():
    L = Language.from_regex("(a|b)*abb")
    assert L.to_regex().equivalent("(a|b)*abb")
    assert len(L.to_dfa().states) == 4
    assert L.to_nfa().language_equals(L.to_dfa())
    g = L.to_cfg()
    assert g.is_regular()
    assert Language.from_grammar(g) == L
    assert repr(Language.from_regex("ab")) == "Language('ab')"


def test_immutable():
    with pytest.raises(AttributeError):
        Language.from_regex("a").x = 1


def test_from_automaton(dfa_mod3):
    L = Language.from_automaton(dfa_mod3)
    assert L.accepts("aaa") and not L.accepts("aa")
