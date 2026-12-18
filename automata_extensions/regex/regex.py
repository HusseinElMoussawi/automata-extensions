"""Classe :class:`Regex` : expressions rationnelles comme objets.

automata-lib manipule les expressions rationnelles comme de simples chaînes
(module ``automata.regex.regex``). Cette classe leur donne une vraie structure
(AST) et ajoute les algorithmes du cahier des charges :

* AST, ``simplify()``, ``nullable()`` ;
* dérivées de Brzozowski (``derivative``) et automate des dérivées (49) ;
* ``firstpos`` / ``lastpos`` / ``followpos`` et conversion **directe** en DFA ;
* construction de Thompson regex → NFA (51) et automate de Glushkov.

Un objet ``Regex`` est immuable ; il se convertit en chaîne compatible
automata-lib avec :meth:`to_library_string`.
"""

from __future__ import annotations

from collections import deque
from typing import Dict, FrozenSet, Iterable, List, Optional, Tuple, Union as U

from automata_extensions.regex import ast
from automata_extensions.regex.parser import parse


class Regex:
    """Expression rationnelle.

    Parameters
    ----------
    expression : str ou ast.Node ou Regex
        Par exemple ``"a(b|c)*"``. Voir :mod:`automata_extensions.regex.parser`
        pour la syntaxe.

    Examples
    --------
    >>> r = Regex("(a|b)*abb")
    >>> r.accepts("aabb")
    True
    >>> str(r.derivative("a"))
    '(a|b)*abb|bb'
    """

    __slots__ = ("_node",)

    def __init__(self, expression: U[str, ast.Node, "Regex"]) -> None:
        if isinstance(expression, Regex):
            node = expression.node
        elif isinstance(expression, ast.Node):
            node = expression
        elif isinstance(expression, str):
            node = parse(expression)
        else:
            raise TypeError("une expression rationnelle est une chaîne ou un AST")
        object.__setattr__(self, "_node", node)

    def __setattr__(self, name, value):
        raise AttributeError("Regex est immuable")

    # ------------------------------------------------------------------
    # Représentation
    # ------------------------------------------------------------------
    @property
    def node(self) -> ast.Node:
        """Racine de l'arbre de syntaxe abstraite."""
        return self._node

    def __str__(self) -> str:
        return ast.to_string(self._node)

    def __repr__(self) -> str:
        return f"Regex({str(self)!r})"

    def __eq__(self, other) -> bool:
        """Égalité **syntaxique** (modulo ACI) ; voir :meth:`equivalent` pour
        l'égalité des langages."""
        return isinstance(other, Regex) and self._node == other._node

    def __hash__(self) -> int:
        return hash(self._node)

    def to_library_string(self) -> str:
        """Chaîne compatible avec automata-lib (ε écrit ``()``).

        >>> Regex("a?b").to_library_string()
        'a?b'
        """
        return ast.to_string(self._node, library=True)

    def alphabet(self) -> FrozenSet[str]:
        """Symboles apparaissant dans l'expression."""
        return ast.alphabet(self._node)

    def size(self) -> int:
        """Nombre de nœuds de l'AST."""
        return ast.size(self._node)

    def ast_tree(self) -> str:
        """Dessin de l'AST en texte (style commande ``tree``).

        Complexity
        ----------
        O(|r|).

        Examples
        --------
        >>> print(Regex("a(b|c)*").ast_tree())
        ·
        ├── a
        └── *
            └── |
                ├── b
                └── c
        """
        lines: List[str] = []

        def rec(n: ast.Node, prefix: str, is_last: bool, root: bool) -> None:
            if root:
                lines.append(ast.label(n))
                child_prefix = ""
            else:
                lines.append(prefix + ("└── " if is_last else "├── ") + ast.label(n))
                child_prefix = prefix + ("    " if is_last else "│   ")
            kids = ast.children(n)
            for i, c in enumerate(kids):
                rec(c, child_prefix, i == len(kids) - 1, False)

        rec(self._node, "", True, True)
        return "\n".join(lines)

    def ast_dot(self) -> str:
        """AST au format Graphviz DOT."""
        lines = ["digraph AST {", "  node [shape=circle, fontname=Helvetica];"]
        counter = [0]

        def rec(n: ast.Node) -> str:
            ident = f"n{counter[0]}"
            counter[0] += 1
            lbl = ast.label(n).replace('"', '\\"')
            shape = "box" if not ast.children(n) else "circle"
            lines.append(f'  {ident} [label="{lbl}", shape={shape}];')
            for c in ast.children(n):
                lines.append(f"  {ident} -> {rec(c)};")
            return ident

        rec(self._node)
        lines.append("}")
        return "\n".join(lines)

    # ------------------------------------------------------------------
    # Opérations
    # ------------------------------------------------------------------
    def union(self, other: "Regex") -> "Regex":
        """``r|s``."""
        return Regex(ast.union(self._node, Regex(other)._node))

    def concat(self, other: "Regex") -> "Regex":
        """``rs``."""
        return Regex(ast.concat(self._node, Regex(other)._node))

    def star(self) -> "Regex":
        """``r*``."""
        return Regex(ast.star(self._node))

    def __or__(self, other) -> "Regex":
        return self.union(other)

    def __add__(self, other) -> "Regex":
        return self.concat(other)

    # ------------------------------------------------------------------
    # Simplification, dérivées
    # ------------------------------------------------------------------
    def simplify(self) -> "Regex":
        """Expression simplifiée (même langage). Voir :func:`ast.simplify`."""
        return Regex(ast.simplify(self._node))

    def nullable(self) -> bool:
        """Vrai si le mot vide appartient au langage.

        Complexity
        ----------
        O(|r|).
        """
        return ast.nullable(self._node)

    def is_empty(self) -> bool:
        """Vrai si le langage est vide (test syntaxique après normalisation
        par les dérivées : on regarde l'automate des dérivées)."""
        return self.to_dfa().is_empty()

    def derivative(self, symbol: str) -> "Regex":
        """Dérivée de Brzozowski par un symbole : ``a⁻¹L``.

        Complexity
        ----------
        O(|r|²) dans le pire cas.
        """
        if len(symbol) != 1:
            raise ValueError("dériver par un symbole ; utilisez derivative_word pour un mot")
        return Regex(ast.simplify(ast.derivative(self._node, symbol), factor=False))

    def derivative_word(self, word: str) -> "Regex":
        """Dérivée par un mot : ``(a1...an)⁻¹L = an⁻¹(...(a1⁻¹L))``."""
        node = self._node
        for a in word:
            node = ast.derivative(node, a)
        return Regex(ast.simplify(node, factor=False))

    def accepts(self, word: str) -> bool:
        """Appartenance d'un mot par dérivations successives :
        ``w ∈ L ⇔ ε ∈ w⁻¹L``.

        Complexity
        ----------
        O(|w| · |r|²).
        """
        return self.derivative_word(word).nullable()

    # ------------------------------------------------------------------
    # Positions
    # ------------------------------------------------------------------
    def linearized(self) -> str:
        """Expression linéarisée : chaque occurrence de symbole est indicée
        par sa position (``a(b|a)*`` → ``a1(b2|a3)*``)."""
        counter = [0]

        def rec(n: ast.Node, min_prec: int = 0) -> str:
            if isinstance(n, ast.Symbol):
                counter[0] += 1
                return f"{n.char}{counter[0]}"
            if isinstance(n, (ast.Empty, ast.Epsilon)):
                return ast.to_string(n)
            if isinstance(n, ast.Star):
                inner = rec(n.inner, 4)
                return (inner if ast._prec(n.inner) >= 4 else f"({inner})") + "*"
            if isinstance(n, ast.Concat):
                parts = []
                for c in (n.left, n.right):
                    s = rec(c, 2)
                    parts.append(s if ast._prec(c) >= 2 else f"({s})")
                return "".join(parts)
            if isinstance(n, ast.Union):
                non_eps = [c for c in ast.children(n) if not isinstance(c, ast.Epsilon)]
                if len(non_eps) == 1 and len(n.items) == 2:
                    inner = rec(non_eps[0], 4)
                    return (inner if ast._prec(non_eps[0]) >= 4 else f"({inner})") + "?"
                return "|".join(rec(c, 1) for c in ast.children(n))
            raise TypeError(n)

        return rec(self._node)

    def positions(self) -> Dict[int, str]:
        """Positions (1, 2, ...) et symbole associé à chacune."""
        return ast.positions(self._node)[0]

    def firstpos(self) -> FrozenSet[int]:
        """Positions pouvant commencer un mot du langage."""
        return ast.positions(self._node)[2]

    def lastpos(self) -> FrozenSet[int]:
        """Positions pouvant terminer un mot du langage."""
        return ast.positions(self._node)[3]

    def followpos(self) -> Dict[int, FrozenSet[int]]:
        """``followpos(p)`` : positions pouvant suivre immédiatement ``p``.

        Complexity
        ----------
        O(|r|²).
        """
        return ast.positions(self._node)[4]

    # ------------------------------------------------------------------
    # Conversions vers les automates
    # ------------------------------------------------------------------
    def to_nfa(self):
        """Construction de **Thompson** : regex → ε-NFA (algorithme 51).

        Chaque sous-expression donne un fragment à un état d'entrée et un
        état de sortie :

        * symbole ``a`` : ``s --a--> f`` ; ε : ``s --ε--> f`` ; ∅ : pas d'arc ;
        * union : nouvel ``s`` relié par ε aux entrées, sorties reliées par ε
          à un nouvel ``f`` ;
        * concaténation : sortie du premier reliée par ε à l'entrée du second ;
        * étoile : ``s --ε--> entrée``, ``sortie --ε--> f``, ``s --ε--> f`` et
          ``sortie --ε--> entrée``.

        Returns
        -------
        ExtendedNFA dont les états sont des entiers ; au plus 2·|r| états.

        Complexity
        ----------
        O(|r|).
        """
        from automata_extensions.fa._build import build_nfa

        edges: List[Tuple[int, str, int]] = []
        counter = [0]

        def new() -> int:
            counter[0] += 1
            return counter[0] - 1

        def rec(n: ast.Node) -> Tuple[int, int]:
            s, f = new(), new()
            if isinstance(n, ast.Epsilon):
                edges.append((s, "", f))
            elif isinstance(n, ast.Symbol):
                edges.append((s, n.char, f))
            elif isinstance(n, ast.Union):
                for c in ast.children(n):
                    cs, cf = rec(c)
                    edges.extend([(s, "", cs), (cf, "", f)])
            elif isinstance(n, ast.Concat):
                s1, f1 = rec(n.left)
                s2, f2 = rec(n.right)
                edges.extend([(s, "", s1), (f1, "", s2), (f2, "", f)])
            elif isinstance(n, ast.Star):
                cs, cf = rec(n.inner)
                edges.extend([(s, "", cs), (cf, "", f), (s, "", f), (cf, "", cs)])
            return s, f

        start, end = rec(self._node)
        return build_nfa(range(counter[0]), self.alphabet(), edges, start, {end})

    def to_glushkov_nfa(self):
        """Automate de **Glushkov** (des positions) : NFA sans ε à |pos|+1 états.

        État 0 initial ; ``0 --a--> p`` pour ``p ∈ firstpos`` de symbole a ;
        ``p --a--> q`` pour ``q ∈ followpos(p)`` de symbole a ; états finaux :
        ``lastpos`` (plus 0 si l'expression est nullable).

        Complexity
        ----------
        O(|r|²).
        """
        from automata_extensions.fa._build import build_nfa

        symbols, nul, first, last, follow = ast.positions(self._node)
        edges = [(0, symbols[p], p) for p in first]
        edges += [(p, symbols[q], q) for p in follow for q in follow[p]]
        finals = set(last) | ({0} if nul else set())
        return build_nfa({0} | set(symbols), self.alphabet(), edges, 0, finals)

    def to_dfa(self, method: str = "derivatives", alphabet: Optional[Iterable[str]] = None):
        """Conversion **directe** regex → DFA, sans passer par un NFA.

        Parameters
        ----------
        method : {'derivatives', 'positions'}
            * ``'derivatives'`` (algorithme 49) : automate des dérivées de
              Brzozowski. Les états sont les dérivées successives
              (normalisées modulo ACI, ce qui garantit un nombre fini
              d'états) ; un état est final si sa dérivée est nullable. Les
              états sont **nommés par l'expression** qu'ils représentent.
            * ``'positions'`` : algorithme followpos du « dragon book » sur
              ``(r)#`` ; les états sont des ensembles de positions.
        alphabet : iterable, optional
            Alphabet du DFA (par défaut, les symboles de l'expression).

        Returns
        -------
        ExtendedDFA complet (méthode des dérivées, l'état ``∅`` sert de puits)
        ou partiel (méthode des positions).

        Complexity
        ----------
        Exponentielle dans le pire cas (taille du DFA), polynomiale par état.
        """
        from automata_extensions.fa._build import build_dfa

        sigma = sorted(set(alphabet) if alphabet is not None else self.alphabet())
        if method == "derivatives":
            # Les états sont calculés modulo ACI uniquement (constructeurs
            # intelligents) : cela garantit un nombre fini de dérivées. La
            # simplification ne sert qu'à donner des noms lisibles.
            start = self._node
            seen = {start}
            queue = deque([start])
            edges = []
            while queue:
                n = queue.popleft()
                for a in sigma:
                    d = ast.derivative(n, a)
                    edges.append((n, a, d))
                    if d not in seen:
                        seen.add(d)
                        queue.append(d)
            names: Dict[ast.Node, str] = {}
            used = set()
            order = [start] + sorted(seen - {start}, key=lambda x: (ast.size(x), ast.to_string(x)))
            for n in order:
                name = ast.to_string(ast.simplify(n, factor=False))
                while name in used:
                    name += "'"
                used.add(name)
                names[n] = name
            return build_dfa(names.values(), sigma,
                             [(names[p], a, names[q]) for p, a, q in edges],
                             names[start], {names[n] for n in seen if ast.nullable(n)})
        if method == "positions":
            if ast.END_MARKER in sigma:
                raise ValueError("le symbole '#' est réservé par la méthode des positions")
            symbols, _nul, first, _last, follow = ast.positions(self._node, augmented=True)
            end = max(symbols)
            start = frozenset(first)
            seen = {start}
            queue = deque([start])
            edges = []
            while queue:
                s = queue.popleft()
                for a in sigma:
                    t = frozenset(q for p in s if symbols[p] == a for q in follow[p])
                    if not t:
                        continue
                    edges.append((s, a, t))
                    if t not in seen:
                        seen.add(t)
                        queue.append(t)
            return build_dfa(seen, sigma, edges, start, {s for s in seen if end in s})
        raise ValueError(f"méthode inconnue : {method!r}")

    # ------------------------------------------------------------------
    # Relations
    # ------------------------------------------------------------------
    def equivalent(self, other: U[str, "Regex"]) -> bool:
        """Vrai si les deux expressions dénotent le même langage
        (comparaison des DFA des dérivées sur l'alphabet commun)."""
        other = Regex(other)
        sigma = self.alphabet() | other.alphabet()
        return self.to_dfa(alphabet=sigma).language_equals(other.to_dfa(alphabet=sigma))

    @classmethod
    def from_library(cls, text: str) -> "Regex":
        """Crée une ``Regex`` depuis une chaîne au format automata-lib."""
        return cls(text)
