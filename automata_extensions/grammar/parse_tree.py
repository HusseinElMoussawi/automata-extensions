"""Arbres de dérivation (algorithme 56).

Un arbre de dérivation (*parse tree*) d'une grammaire algébrique a pour racine
l'axiome, pour nœuds internes des non-terminaux et pour feuilles des
terminaux (ou ε). Lu de gauche à droite, son feuillage donne le mot dérivé.
"""

from __future__ import annotations

from typing import List, Optional, Sequence, Tuple

EPS_LEAF = "ε"


class Node:
    """Nœud d'un arbre de dérivation.

    Parameters
    ----------
    symbol : str
        Non-terminal (nœud interne), terminal ou ``'ε'`` (feuille).
    children : sequence of Node
        Fils de gauche à droite. Vide pour une feuille.
    """

    __slots__ = ("symbol", "children")

    def __init__(self, symbol: str, children: Sequence["Node"] = ()) -> None:
        self.symbol = symbol
        self.children: Tuple[Node, ...] = tuple(children)

    @property
    def is_leaf(self) -> bool:
        """Vrai pour une feuille (terminal ou ε)."""
        return not self.children

    def __eq__(self, other) -> bool:
        return isinstance(other, Node) and (self.symbol, self.children) == \
            (other.symbol, other.children)

    def __hash__(self) -> int:
        return hash((self.symbol, self.children))

    def __repr__(self) -> str:
        if self.is_leaf:
            return f"Leaf({self.symbol!r})"
        return f"Node({self.symbol!r}, {list(self.children)!r})"


class Leaf(Node):
    """Feuille (terminal ou ε)."""

    __slots__ = ()

    def __init__(self, symbol: str) -> None:
        super().__init__(symbol, ())


class ParseTree:
    """Arbre de dérivation complet.

    Examples
    --------
    >>> t = ParseTree(Node('S', [Leaf('a'), Node('S', [Leaf('ε')]), Leaf('b')]))
    >>> t.word()
    'ab'
    >>> print(t)
    S(a S(ε) b)
    """

    def __init__(self, root: Node, nonterminals: Optional[set] = None) -> None:
        self.root = root
        self.nonterminals = nonterminals

    # ------------------------------------------------------------------
    def word(self) -> str:
        """Mot dérivé : feuillage lu de gauche à droite (ε ignoré)."""
        out: List[str] = []

        def rec(n: Node) -> None:
            if n.is_leaf:
                if n.symbol != EPS_LEAF:
                    out.append(n.symbol)
            for c in n.children:
                rec(c)

        rec(self.root)
        return "".join(out)

    def height(self) -> int:
        """Hauteur (nombre d'arcs de la racine à la feuille la plus profonde)."""

        def rec(n: Node) -> int:
            return 0 if n.is_leaf else 1 + max(rec(c) for c in n.children)

        return rec(self.root)

    def size(self) -> int:
        """Nombre total de nœuds."""

        def rec(n: Node) -> int:
            return 1 + sum(rec(c) for c in n.children)

        return rec(self.root)

    def __eq__(self, other) -> bool:
        return isinstance(other, ParseTree) and self.root == other.root

    def __hash__(self) -> int:
        return hash(self.root)

    def __str__(self) -> str:
        """Notation parenthésée : ``S(a S(ε) b)``."""

        def rec(n: Node) -> str:
            if n.is_leaf:
                return n.symbol
            return f"{n.symbol}(" + " ".join(rec(c) for c in n.children) + ")"

        return rec(self.root)

    def __repr__(self) -> str:
        return f"ParseTree({self})"

    # ------------------------------------------------------------------
    def draw(self) -> str:
        """Dessin de l'arbre en texte (style commande ``tree``).

        Examples
        --------
        >>> print(ParseTree(Node('S', [Leaf('a'), Leaf('b')])).draw())
        S
        ├── a
        └── b
        """
        lines: List[str] = [self.root.symbol]

        def rec(n: Node, prefix: str) -> None:
            for i, c in enumerate(n.children):
                last = i == len(n.children) - 1
                lines.append(prefix + ("└── " if last else "├── ") + c.symbol)
                rec(c, prefix + ("    " if last else "│   "))

        rec(self.root, "")
        return "\n".join(lines)

    def to_dot(self) -> str:
        """Arbre au format Graphviz DOT (feuilles en rectangles)."""
        lines = ["digraph ParseTree {", "  node [fontname=Helvetica];",
                 "  ordering=out;"]
        counter = [0]

        def rec(n: Node) -> str:
            ident = f"n{counter[0]}"
            counter[0] += 1
            shape = "plaintext" if n.is_leaf else "ellipse"
            sym = n.symbol.replace('"', '\\"')
            lines.append(f'  {ident} [label="{sym}", shape={shape}];')
            for c in n.children:
                lines.append(f"  {ident} -> {rec(c)};")
            return ident

        rec(self.root)
        lines.append("}")
        return "\n".join(lines)

    def svg(self, path: Optional[str] = None) -> str:
        """Image SVG de l'arbre (via Graphviz). Écrite dans ``path`` si donné."""
        from automata_extensions.fa.mixins.visualisation import render_dot

        return render_dot(self.to_dot(), "svg", path)

    def _repr_svg_(self) -> str:  # affichage automatique dans Jupyter
        try:
            return self.svg()
        except Exception:  # pragma: no cover - Graphviz absent
            return None

    def to_tikz(self) -> str:
        """Code LaTeX (paquet ``tikz-qtree``) : ``\\Tree [.S a [.S ε ] b ]``."""

        def esc(s: str) -> str:
            return "$\\varepsilon$" if s == EPS_LEAF else s

        def rec(n: Node) -> str:
            if n.is_leaf:
                return esc(n.symbol)
            return f"[.{esc(n.symbol)} " + " ".join(rec(c) for c in n.children) + " ]"

        return "\\Tree " + rec(self.root)

    # ------------------------------------------------------------------
    def _derivation(self, leftmost: bool) -> List[str]:
        """Suite des proto-mots d'une dérivation (gauche ou droite)."""
        # on maintient une liste de nœuds « frontière »
        frontier: List[Node] = [self.root]
        forms = [self._form(frontier)]
        while True:
            idx = [i for i, n in enumerate(frontier) if not n.is_leaf]
            if not idx:
                break
            i = idx[0] if leftmost else idx[-1]
            node = frontier[i]
            frontier = frontier[:i] + list(node.children) + frontier[i + 1:]
            forms.append(self._form(frontier))
        return forms

    @staticmethod
    def _form(frontier: List[Node]) -> str:
        symbols = [n.symbol for n in frontier if not (n.is_leaf and n.symbol == EPS_LEAF)]
        if not symbols:
            return EPS_LEAF
        sep = " " if any(len(s) > 1 for s in symbols) else ""
        return sep.join(symbols)

    def leftmost_derivation(self) -> List[str]:
        """Dérivation la plus à gauche associée à l'arbre."""
        return self._derivation(leftmost=True)

    def rightmost_derivation(self) -> List[str]:
        """Dérivation la plus à droite associée à l'arbre."""
        return self._derivation(leftmost=False)
