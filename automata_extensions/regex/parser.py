"""Analyseur syntaxique (descente récursive) des expressions rationnelles.

Syntaxe acceptée (compatible avec celle d'automata-lib pour les opérateurs
communs) :

=================  =====================================================
``r|s``            union
``rs``             concaténation (juxtaposition)
``r*``             étoile de Kleene
``r+``             au moins une fois (``rr*``)
``r?``             optionnel (``ε|r``)
``(r)``            parenthèses ; ``()`` désigne ε
``ε`` / ``∅``      mot vide / langage vide
``\\c``            le caractère spécial ``c`` pris littéralement
=================  =====================================================

Les espaces sont ignorés. Tout autre caractère est un symbole de l'alphabet.

Grammaire (LL(1)) ::

    expr   := term ('|' term)*
    term   := factor*            (vide => ε)
    factor := atom ('*' | '+' | '?')*
    atom   := SYMBOLE | 'ε' | '∅' | '(' expr ')'
"""

from __future__ import annotations

from typing import List

from automata_extensions.regex import ast

SPECIAL = set("|*+?()")


class RegexSyntaxError(ValueError):
    """Expression rationnelle mal formée."""


class _Parser:
    def __init__(self, text: str) -> None:
        self.tokens: List[str] = []
        i = 0
        while i < len(text):
            c = text[i]
            if c == "\\":
                if i + 1 >= len(text):
                    raise RegexSyntaxError("'\\' en fin d'expression")
                self.tokens.append("\\" + text[i + 1])
                i += 2
                continue
            if not c.isspace():
                self.tokens.append(c)
            i += 1
        self.pos = 0

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def take(self) -> str:
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def parse(self) -> ast.Node:
        node = self.expr()
        if self.peek() is not None:
            raise RegexSyntaxError(f"symbole inattendu {self.peek()!r} en position {self.pos}")
        return node

    def expr(self) -> ast.Node:
        alternatives = [self.term()]
        while self.peek() == "|":
            self.take()
            alternatives.append(self.term())
        return ast.union(*alternatives)

    def term(self) -> ast.Node:
        factors = []
        while self.peek() is not None and self.peek() not in ("|", ")"):
            factors.append(self.factor())
        return ast.concat(*factors)

    def factor(self) -> ast.Node:
        node = self.atom()
        while self.peek() in ("*", "+", "?"):
            op = self.take()
            node = {"*": ast.star, "+": ast.plus, "?": ast.optional}[op](node)
        return node

    def atom(self) -> ast.Node:
        tok = self.peek()
        if tok is None:
            raise RegexSyntaxError("expression incomplète")
        if tok == "(":
            self.take()
            node = self.expr()
            if self.peek() != ")":
                raise RegexSyntaxError("parenthèse fermante manquante")
            self.take()
            return node
        if tok in SPECIAL:
            raise RegexSyntaxError(f"opérateur {tok!r} sans opérande")
        self.take()
        if tok == "ε":
            return ast.EPSILON
        if tok == "∅":
            return ast.EMPTY
        if tok.startswith("\\"):
            return ast.Symbol(tok[1])
        return ast.Symbol(tok)


def parse(text: str) -> ast.Node:
    """Analyse ``text`` et retourne l'AST (normalisé par les constructeurs
    intelligents).

    Raises
    ------
    RegexSyntaxError
        Si l'expression est mal formée.

    Complexity
    ----------
    O(|text|).
    """
    return _Parser(text).parse()
