"""Tests du module d'expressions rationnelles (AST, simplification, dérivées
de Brzozowski, positions, Thompson, Glushkov, conversions directes)."""

import re

import pytest
from automata.regex.regex import isequal
from helpers import words

from automata_extensions.fa import ExtendedNFA
from automata_extensions.regex import Regex, RegexSyntaxError, ast

EXPRESSIONS = ["a", "ab", "a|b", "a*", "(a|b)*abb", "a*b*", "(ab|b)*a", "a?b+",
               "(a|b)(a|b)", "((a|ε)b)*", "ε", "∅", "a(b|ε)*a", "(aa)*|(bbb)*"]


def python_regex(expr: str) -> str:
    return expr.replace("ε", "").replace("∅", "(?!)")


# ----------------------------------------------------------------------
# Analyse syntaxique et AST
# ----------------------------------------------------------------------
def test_parse_and_print():
    assert str(Regex("a(b|c)*")) == "a(b|c)*"
    assert str(Regex("(a)")) == "a"
    assert str(Regex("a|ε")) == "a?"
    assert str(Regex("()")) == "ε"


def test_parse_errors():
    for bad in ["(a", "a)", "*a", "a|*", "\\"]:
        with pytest.raises(RegexSyntaxError):
            Regex(bad)


def test_escape():
    r = Regex("a\\*")
    assert r.accepts("a*") and not r.accepts("aa")


def test_aci_normalisation():
    assert Regex("a|b") == Regex("b|a") == Regex("a|b|a")
    assert Regex("a∅") == Regex("∅")
    assert Regex("aε") == Regex("a")
    assert Regex("(a*)*") == Regex("a*")


def test_ast_tree():
    assert Regex("a(b|c)*").ast_tree() == "·\n├── a\n└── *\n    └── |\n        ├── b\n        └── c"


def test_ast_dot():
    dot = Regex("ab").ast_dot()
    assert dot.startswith("digraph AST") and dot.count("->") == 2


def test_size_alphabet():
    r = Regex("a(b|c)*")
    assert r.alphabet() == {"a", "b", "c"}
    assert r.size() == 6


def test_library_string():
    assert Regex("a?b").to_library_string() == "a?b"
    assert Regex("(a|ε)b").to_library_string() == "a?b"
    assert Regex("ε").to_library_string() == "()"
    with pytest.raises(ValueError):
        Regex("∅").to_library_string()


def test_library_string_roundtrip():
    for e in ["a(b|c)*", "(a|b)*abb", "a?b+"]:
        lib = Regex(e).to_library_string()
        assert isequal(lib, e.replace("ε", "()"))


# ----------------------------------------------------------------------
# Propriétés et simplification
# ----------------------------------------------------------------------
@pytest.mark.parametrize("expr,expected", [("a*", True), ("a", False), ("a?b?", True),
                                           ("ε", True), ("∅", False), ("(a|ε)b", False)])
def test_nullable(expr, expected):
    assert Regex(expr).nullable() is expected


@pytest.mark.parametrize("expr,expected", [
    ("a|a*", "a*"), ("ε|a*", "a*"), ("a*a*", "a*"), ("(ε|a)*", "a*"),
    ("(a*|b)*", "(a|b)*"), ("(a*b*)*", "(a|b)*"), ("ε|aa*", "a*"),
    ("(a|b)*(a|b|ε)", "(a|b)*"), ("xa|xb", "x(a|b)"), ("ab|cb", "(a|c)b"),
])
def test_simplify(expr, expected):
    s = Regex(expr).simplify()
    assert str(s) == expected
    assert s.equivalent(expr)


@pytest.mark.parametrize("expr", EXPRESSIONS)
def test_simplify_preserves_language(expr):
    assert Regex(expr).simplify().equivalent(expr)


# ----------------------------------------------------------------------
# Dérivées de Brzozowski
# ----------------------------------------------------------------------
def test_derivative_rules():
    assert str(Regex("ab").derivative("a")) == "b"
    assert str(Regex("ab").derivative("b")) == "∅"
    assert str(Regex("a*").derivative("a")) == "a*"
    assert str(Regex("(a|b)*abb").derivative("a")) == "(a|b)*abb|bb"


def test_derivative_word():
    assert Regex("(a|b)*abb").derivative_word("abb").nullable()


def test_derivative_requires_symbol():
    with pytest.raises(ValueError):
        Regex("a").derivative("ab")


@pytest.mark.parametrize("expr", EXPRESSIONS)
def test_accepts_vs_python_re(expr):
    pattern = re.compile(python_regex(expr))
    r = Regex(expr)
    for w in words(max_length=6):
        assert r.accepts(w) == bool(pattern.fullmatch(w)), (expr, w)


@pytest.mark.parametrize("expr", EXPRESSIONS)
def test_derivative_semantics(expr):
    r = Regex(expr)
    for a in "ab":
        d = r.derivative(a)
        for w in words(max_length=4):
            assert d.accepts(w) == r.accepts(a + w)


# ----------------------------------------------------------------------
# Positions
# ----------------------------------------------------------------------
def test_positions_dragon_book():
    """Exemple classique (a|b)*abb du « dragon book »."""
    r = Regex("(a|b)*abb")
    assert r.linearized() == "(a1|b2)*a3b4b5"
    assert r.firstpos() == {1, 2, 3}
    assert r.lastpos() == {5}
    assert r.followpos() == {1: {1, 2, 3}, 2: {1, 2, 3}, 3: {4}, 4: {5}, 5: set()}


def test_linearized_optional():
    assert Regex("a?b").linearized() == "a1?b2"


# ----------------------------------------------------------------------
# Conversions vers les automates
# ----------------------------------------------------------------------
@pytest.mark.parametrize("expr", EXPRESSIONS)
@pytest.mark.parametrize("conversion", ["thompson", "glushkov", "derivatives", "positions"])
def test_conversions_language(expr, conversion):
    r = Regex(expr)
    fa = {"thompson": lambda: r.to_nfa(),
          "glushkov": lambda: r.to_glushkov_nfa(),
          "derivatives": lambda: r.to_dfa("derivatives", alphabet="ab"),
          "positions": lambda: r.to_dfa("positions", alphabet="ab")}[conversion]()
    for w in words(max_length=6):
        assert fa.accepts(w) == r.accepts(w), (expr, conversion, w)


def test_thompson_size():
    r = Regex("(a|b)*abb")
    nfa = r.to_nfa()
    assert isinstance(nfa, ExtendedNFA)
    assert len(nfa.states) <= 2 * r.size()
    assert len(nfa.final_states) == 1


def test_glushkov_no_epsilon():
    nfa = Regex("(a|b)*abb").to_glushkov_nfa()
    assert all(a != "" for _p, a, _q in nfa.edges())
    assert len(nfa.states) == 6  # 5 positions + état initial


def test_derivative_dfa_states_are_named_by_expressions():
    d = Regex("(a|b)*abb").to_dfa()
    assert d.initial_state == "(a|b)*abb"
    assert len(d.minimize().states) == 4


def test_positions_dfa_is_minimal_here():
    assert Regex("(a|b)*abb").to_dfa("positions").is_minimal()


def test_positions_reserved_symbol():
    with pytest.raises(ValueError):
        Regex("a#").to_dfa("positions")


def test_unknown_method():
    with pytest.raises(ValueError):
        Regex("a").to_dfa("magic")


def test_equivalent():
    assert Regex("(a|b)*").equivalent("(a*b*)*")
    assert Regex("a(ba)*").equivalent("(ab)*a")
    assert not Regex("a*").equivalent("a+")


def test_operators():
    r = Regex("a") | "b"
    assert str(r) == "a|b"
    assert str((Regex("a") + "b").star()) == "(ab)*"


def test_immutable():
    r = Regex("a")
    with pytest.raises(AttributeError):
        r.x = 1


def test_ast_module_helpers():
    assert ast.nullable(ast.EPSILON)
    assert ast.union() == ast.EMPTY
    assert ast.concat() == ast.EPSILON
