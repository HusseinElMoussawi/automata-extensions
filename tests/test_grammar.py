"""Tests des grammaires, des arbres de dérivation et des transformations
(55, 56) ainsi que de la conversion grammaire → automate à pile."""

import pytest
from helpers import words

from automata_extensions.grammar import (
    ContextFreeGrammar,
    ContextSensitiveGrammar,
    Grammar,
    Leaf,
    Node,
    ParseTree,
    RegularGrammar,
    tokenize,
)

ANBN = "S -> aSb | ε"
ARITH = """
E -> E+T | T
T -> T*F | F
F -> (E) | a
"""


@pytest.fixture
def anbn():
    return ContextFreeGrammar.from_string(ANBN)


@pytest.fixture
def arith():
    return ContextFreeGrammar.from_string(ARITH)


# ----------------------------------------------------------------------
# Construction, affichage, classification
# ----------------------------------------------------------------------
def test_tokenize():
    assert tokenize("aSb") == ("a", "S", "b")
    assert tokenize("ε") == ()
    assert tokenize("A1 b A'") == ("A1", "b", "A'")
    assert tokenize("T_2X1") == ("T_2", "X1")


def test_from_string(anbn):
    assert anbn.start == "S"
    assert anbn.nonterminals == {"S"} and anbn.terminals == {"a", "b"}
    assert str(anbn) == "S → aSb | ε"


def test_constructor_dict():
    g = ContextFreeGrammar({"S", "A"}, {"a"}, {"S": ["aA", ""], "A": ["S"]}, "S")
    assert g.productions("S") == [("a", "A"), ()]


def test_validation_errors():
    with pytest.raises(ValueError):
        Grammar({"S"}, {"a"}, {"S": ["b"]}, "S")  # symbole inconnu
    with pytest.raises(ValueError):
        Grammar({"S"}, {"a"}, {"S": ["a"]}, "X")  # axiome inconnu
    with pytest.raises(ValueError):
        ContextFreeGrammar.from_string("S -> a\naS -> b")
    with pytest.raises(ValueError):
        RegularGrammar.from_string("S -> aSb | ε")
    with pytest.raises(ValueError):
        Grammar.from_string("S a")


def test_chomsky_types(anbn, arith):
    assert RegularGrammar.from_string("S -> aS | b").chomsky_type() == 3
    assert anbn.chomsky_type() == 2
    assert arith.chomsky_type() == 2
    csg = Grammar.from_string("""
        S -> aSBC | aBC
        CB -> BC
        aB -> ab
        bB -> bb
        bC -> bc
        cC -> cc""")
    assert csg.chomsky_type() == 1
    assert Grammar.from_string("S -> aSb | ε\naSb -> ε").chomsky_type() == 0


def test_context_sensitive_validation():
    with pytest.raises(ValueError):
        ContextSensitiveGrammar.from_string("S -> a\nSa -> ε")


def test_linearity():
    right = RegularGrammar.from_string("S -> aS | b")
    left = RegularGrammar.from_string("S -> Sa | b")
    assert right.is_right_linear() and not right.is_left_linear()
    assert left.is_left_linear() and not left.is_right_linear()


# ----------------------------------------------------------------------
# Dérivations et génération
# ----------------------------------------------------------------------
def test_derive_one_step(anbn):
    assert anbn.derive("aSb") == [("a", "a", "S", "b", "b"), ("a", "b")]


def test_generate_cfg_exact(anbn):
    assert anbn.generate(6) == ["", "ab", "aabb", "aaabbb"]


def test_generate_type0_anbncn():
    g = Grammar.from_string("""
        S -> aSBC | aBC
        CB -> BC
        aB -> ab
        bB -> bb
        bC -> bc
        cC -> cc""")
    assert g.generate(6) == ["abc", "aabbcc"]


def test_generate_left_recursive(arith):
    assert arith.generate(3) == ["a", "(a)", "a*a", "a+a"]


# ----------------------------------------------------------------------
# Analyse syntaxique, arbres
# ----------------------------------------------------------------------
@pytest.mark.parametrize("word,expected", [("", True), ("ab", True), ("aabb", True),
                                           ("aab", False), ("ba", False), ("abab", False)])
def test_accepts(anbn, word, expected):
    assert anbn.accepts(word) is expected


def test_accepts_unknown_symbol(anbn):
    assert not anbn.accepts("abc")
    assert anbn.parse("abc") is None


def test_accepts_vs_generate(arith):
    generated = set(arith.generate(5))
    for w in words("a+*()", 4):
        assert arith.accepts(w) == (w in generated)


def test_parse_tree(anbn):
    t = anbn.parse("aabb")
    assert isinstance(t, ParseTree)
    assert str(t) == "S(a S(a S(ε) b) b)"
    assert t.word() == "aabb"
    assert t.height() == 3
    assert t.size() == 8


def test_parse_left_recursive(arith):
    t = arith.parse("a+a*a")
    assert str(t) == "E(E(T(F(a))) + T(T(F(a)) * F(a)))"
    assert t.word() == "a+a*a"


def test_parse_rejected(arith):
    assert arith.parse("a+") is None


def test_parse_with_cycle_rules():
    g = ContextFreeGrammar.from_string("S -> S | A\nA -> a | ε")
    assert str(g.parse("a")) == "S(A(a))"
    assert g.parse("") is not None


def test_leftmost_rightmost(arith):
    left = arith.leftmost_derivation("a+a")
    right = arith.rightmost_derivation("a+a")
    assert left == ["E", "E+T", "T+T", "F+T", "a+T", "a+F", "a+a"]
    assert right == ["E", "E+T", "E+F", "E+a", "T+a", "F+a", "a+a"]
    assert arith.leftmost_derivation("+") is None


def test_tree_draw_and_exports(anbn):
    t = anbn.parse("ab")
    assert t.draw() == "S\n├── a\n├── S\n│   └── ε\n└── b"
    assert t.to_tikz() == "\\Tree [.S a [.S $\\varepsilon$ ] b ]"
    assert t.to_dot().count("->") == 4


def test_tree_svg(anbn):
    assert anbn.parse("ab").svg().lstrip().startswith("<?xml")


def test_tree_equality():
    t1 = ParseTree(Node("S", [Leaf("a")]))
    t2 = ParseTree(Node("S", [Leaf("a")]))
    assert t1 == t2 and hash(t1) == hash(t2)


# ----------------------------------------------------------------------
# Transformations
# ----------------------------------------------------------------------
def test_nullable_productive_accessible():
    g = ContextFreeGrammar.from_string("""
        S -> AB | C
        A -> a | ε
        B -> b | ε
        C -> Cc
        D -> d""")
    assert g.nullable_nonterminals() == {"S", "A", "B"}
    assert g.productive_nonterminals() == {"S", "A", "B", "D"}
    assert g.accessible_nonterminals() == {"S", "A", "B", "C"}
    r = g.reduce()
    assert r.nonterminals == {"S", "A", "B"}
    assert r.generate(2) == g.generate(2)


def test_reduce_empty_language():
    g = ContextFreeGrammar.from_string("S -> aS")
    assert g.reduce().generate(3) == []


def test_remove_epsilon(anbn):
    g = anbn.remove_epsilon_rules()
    assert g.start == "S0"
    assert all(r or lhs == ("S0",) for lhs, r in g.rules)
    assert g.generate(6) == anbn.generate(6)


def test_remove_unit(arith):
    g = arith.remove_unit_rules()
    assert not any(len(r) == 1 and r[0] in g.nonterminals for _l, r in g.rules)
    assert g.generate(4) == arith.generate(4)


def test_cnf(arith, anbn):
    for g in (arith, anbn):
        cnf = g.to_cnf()
        assert cnf.is_cnf()
        assert cnf.generate(5) == g.generate(5)
    assert not arith.is_cnf()


# ----------------------------------------------------------------------
# Grammaires régulières
# ----------------------------------------------------------------------
def test_regular_to_nfa():
    g = RegularGrammar.from_string("S -> aS | bA\nA -> bA | ε")
    nfa = g.to_nfa()
    for w in words():
        assert nfa.accepts(w) == g.accepts(w)


def test_regular_long_rules():
    g = RegularGrammar.from_string("S -> abS | ba")
    nfa = g.to_nfa()
    for w in words(max_length=6):
        assert nfa.accepts(w) == g.accepts(w)


def test_left_linear_to_nfa():
    g = RegularGrammar.from_string("S -> Sa | Ab\nA -> Ab | b")
    nfa = g.to_nfa()
    for w in words(max_length=6):
        assert nfa.accepts(w) == g.accepts(w)


# ----------------------------------------------------------------------
# Grammaire -> automate à pile
# ----------------------------------------------------------------------
def test_to_pda(anbn):
    pda = anbn.to_pda()
    for w in words(max_length=6):
        assert pda.accepts_input(w) == anbn.accepts(w)


def test_to_pda_trace(anbn):
    trace = anbn.to_pda().trace("ab")
    assert trace[0] == ["(q0, ab, Z)"]
    assert any("(f, ε, ε)" in step for step in trace)
