"""Arbre de syntaxe abstraite (AST) des expressions rationnelles.

Six sortes de nœuds, tous **immuables** et hachables (``dataclass(frozen=True)``) :

========== ======================= =========================
Nœud        Langage                 Notation
========== ======================= =========================
``Empty``   ∅                       ``∅``
``Epsilon`` {ε}                     ``ε``
``Symbol``  {a}                     ``a``
``Union``   L1 ∪ L2 ∪ ...           ``r|s``
``Concat``  L1 · L2                 ``rs``
``Star``    L*                      ``r*``
========== ======================= =========================

Les nœuds ne doivent pas être construits directement mais via les
*constructeurs intelligents* :func:`union`, :func:`concat` et :func:`star`, qui
appliquent les identités élémentaires (∅ absorbant, ε neutre, union
associative-commutative-idempotente, concaténation associative à droite).
Cette forme normale « modulo ACI » garantit la **terminaison** du calcul de
l'automate des dérivées de Brzozowski.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, FrozenSet, Iterator, List, Optional, Set, Tuple


class Node:
    """Classe de base des nœuds de l'AST."""

    __slots__ = ()

    def __str__(self) -> str:
        return to_string(self)


@dataclass(frozen=True)
class Empty(Node):
    """Langage vide ∅."""


@dataclass(frozen=True)
class Epsilon(Node):
    """Langage {ε} réduit au mot vide."""


@dataclass(frozen=True)
class Symbol(Node):
    """Langage {a} réduit à un symbole."""

    char: str


@dataclass(frozen=True)
class Union(Node):
    """Union n-aire (ensemble d'alternatives, sans ordre ni doublon)."""

    items: FrozenSet[Node]


@dataclass(frozen=True)
class Concat(Node):
    """Concaténation binaire, normalisée associative à droite."""

    left: Node
    right: Node


@dataclass(frozen=True)
class Star(Node):
    """Étoile de Kleene."""

    inner: Node


EMPTY = Empty()
EPSILON = Epsilon()


# ----------------------------------------------------------------------
# Constructeurs intelligents
# ----------------------------------------------------------------------
def union(*nodes: Node) -> Node:
    """Union avec simplifications : aplatissement, suppression de ∅,
    élimination des doublons.

    Complexity
    ----------
    O(n log n) pour n alternatives.
    """
    items: Set[Node] = set()
    for n in nodes:
        if isinstance(n, Union):
            items |= n.items
        elif not isinstance(n, Empty):
            items.add(n)
    if not items:
        return EMPTY
    if len(items) == 1:
        return next(iter(items))
    return Union(frozenset(items))


def concat(*nodes: Node) -> Node:
    """Concaténation avec simplifications : ∅ absorbant, ε neutre,
    associativité à droite."""
    if not nodes:
        return EPSILON
    result = nodes[-1]
    for n in reversed(nodes[:-1]):
        result = _concat2(n, result)
    return result


def _concat2(a: Node, b: Node) -> Node:
    if isinstance(a, Empty) or isinstance(b, Empty):
        return EMPTY
    if isinstance(a, Epsilon):
        return b
    if isinstance(b, Epsilon):
        return a
    if isinstance(a, Concat):
        return _concat2(a.left, _concat2(a.right, b))
    return Concat(a, b)


def star(node: Node) -> Node:
    """Étoile avec simplifications : ∅* = ε* = ε et (r*)* = r*."""
    if isinstance(node, (Empty, Epsilon)):
        return EPSILON
    if isinstance(node, Star):
        return node
    return Star(node)


def plus(node: Node) -> Node:
    """r+ = r r*."""
    return concat(node, star(node))


def optional(node: Node) -> Node:
    """r? = ε | r."""
    return union(EPSILON, node)


# ----------------------------------------------------------------------
# Affichage
# ----------------------------------------------------------------------
_PREC = {Union: 1, Concat: 2, Star: 3}


def _prec(n: Node) -> int:
    if isinstance(n, Union):
        non_eps = [i for i in n.items if not isinstance(i, Epsilon)]
        if len(n.items) == 2 and len(non_eps) == 1:
            return 3  # affiché r?
    return _PREC.get(type(n), 4)


def to_string(node: Node, library: bool = False) -> str:
    """Écrit l'expression avec le minimum de parenthèses.

    Parameters
    ----------
    library : bool
        Si vrai, produit une chaîne compatible avec automata-lib : ε est écrit
        ``()`` (∅ n'a pas d'écriture dans automata-lib : ``ValueError``).
    """

    def wrap(child: Node, min_prec: int) -> str:
        s = rec(child)
        return f"({s})" if _prec(child) < min_prec else s

    def rec(n: Node) -> str:
        if isinstance(n, Empty):
            if library:
                raise ValueError("∅ n'est pas représentable dans automata-lib")
            return "∅"
        if isinstance(n, Epsilon):
            return "()" if library else "ε"
        if isinstance(n, Symbol):
            return n.char if n.char not in "|*+?()\\ε∅ " else "\\" + n.char
        if isinstance(n, Star):
            return wrap(n.inner, 4) + "*"
        if isinstance(n, Concat):
            return wrap(n.left, 2) + wrap(n.right, 2)
        if isinstance(n, Union):
            non_eps = [i for i in n.items if not isinstance(i, Epsilon)]
            if len(non_eps) == 1 and len(n.items) == 2:
                return wrap(non_eps[0], 4) + "?"
            parts = sorted(rec(i) for i in n.items)
            return "|".join(parts)
        raise TypeError(n)

    return rec(node)


# ----------------------------------------------------------------------
# Propriétés et dérivées
# ----------------------------------------------------------------------
def nullable(n: Node) -> bool:
    """Vrai si ε appartient au langage de ``n``.

    Complexity
    ----------
    O(|r|).
    """
    if isinstance(n, (Empty, Symbol)):
        return False
    if isinstance(n, (Epsilon, Star)):
        return True
    if isinstance(n, Union):
        return any(nullable(i) for i in n.items)
    if isinstance(n, Concat):
        return nullable(n.left) and nullable(n.right)
    raise TypeError(n)


def derivative(n: Node, a: str) -> Node:
    """Dérivée de Brzozowski ``a⁻¹ L(n) = {w | aw ∈ L(n)}``.

    Règles (Brzozowski, 1964) :

    * ``a⁻¹∅ = a⁻¹ε = ∅`` ; ``a⁻¹a = ε`` ; ``a⁻¹b = ∅`` ;
    * ``a⁻¹(r|s) = a⁻¹r | a⁻¹s`` ;
    * ``a⁻¹(rs) = (a⁻¹r)s | (a⁻¹s si ε ∈ r)`` ;
    * ``a⁻¹(r*) = (a⁻¹r) r*``.

    Complexity
    ----------
    O(|r|²) dans le pire cas (duplication de sous-termes).
    """
    if isinstance(n, (Empty, Epsilon)):
        return EMPTY
    if isinstance(n, Symbol):
        return EPSILON if n.char == a else EMPTY
    if isinstance(n, Union):
        return union(*(derivative(i, a) for i in n.items))
    if isinstance(n, Concat):
        first = concat(derivative(n.left, a), n.right)
        if nullable(n.left):
            return union(first, derivative(n.right, a))
        return first
    if isinstance(n, Star):
        return concat(derivative(n.inner, a), n)
    raise TypeError(n)


def alphabet(n: Node) -> FrozenSet[str]:
    """Ensemble des symboles qui apparaissent dans l'expression."""
    if isinstance(n, Symbol):
        return frozenset({n.char})
    if isinstance(n, Union):
        return frozenset().union(*(alphabet(i) for i in n.items))
    if isinstance(n, Concat):
        return alphabet(n.left) | alphabet(n.right)
    if isinstance(n, Star):
        return alphabet(n.inner)
    return frozenset()


def size(n: Node) -> int:
    """Nombre de nœuds de l'arbre."""
    if isinstance(n, Union):
        return 1 + sum(size(i) for i in n.items)
    if isinstance(n, Concat):
        return 1 + size(n.left) + size(n.right)
    if isinstance(n, Star):
        return 1 + size(n.inner)
    return 1


def children(n: Node) -> List[Node]:
    """Fils d'un nœud, dans un ordre déterministe."""
    if isinstance(n, Union):
        return sorted(n.items, key=to_string)
    if isinstance(n, Concat):
        return [n.left, n.right]
    if isinstance(n, Star):
        return [n.inner]
    return []


def label(n: Node) -> str:
    """Étiquette d'un nœud pour l'affichage de l'arbre."""
    if isinstance(n, Union):
        return "|"
    if isinstance(n, Concat):
        return "·"
    if isinstance(n, Star):
        return "*"
    return to_string(n)


# ----------------------------------------------------------------------
# Simplification
# ----------------------------------------------------------------------
def _factors(n: Node) -> List[Node]:
    """Facteurs d'une concaténation (normalisée à droite)."""
    out: List[Node] = []
    while isinstance(n, Concat):
        out.append(n.left)
        n = n.right
    out.append(n)
    return out


def _alternatives(n: Node) -> FrozenSet[Node]:
    return n.items if isinstance(n, Union) else frozenset({n})


def _absorbed_by_star(opt: Node, st: Node) -> bool:
    """Vrai si ``opt`` = (ε | x1 | ... ) avec chaque xi alternative de r, où
    st = r* : alors r*·opt = opt·r* = r*."""
    if not (isinstance(opt, Union) and EPSILON in opt.items and isinstance(st, Star)):
        return False
    alts = _alternatives(st.inner)
    return all(i in alts for i in opt.items if not isinstance(i, Epsilon))


def _factor_union(items: Set[Node]) -> Optional[Node]:
    """Factorise un préfixe ou un suffixe commun à toutes les alternatives :
    ``xa|xb = x(a|b)`` et ``ax|bx = (a|b)x``."""
    if len(items) < 2 or EPSILON in items:
        return None
    lists = [_factors(i) for i in items]
    k = 0
    while all(len(lst) > k for lst in lists) and len({lst[k] for lst in lists}) == 1:
        k += 1
    if k:
        head = concat(*lists[0][:k])
        return concat(head, union(*(concat(*lst[k:]) for lst in lists)))
    k = 0
    while all(len(lst) > k for lst in lists) and len({lst[-1 - k] for lst in lists}) == 1:
        k += 1
    if k:
        tail = concat(*lists[0][len(lists[0]) - k:])
        return concat(union(*(concat(*lst[:len(lst) - k]) for lst in lists)), tail)
    return None


def _simplify_once(n: Node, factor: bool = True) -> Node:
    if isinstance(n, Union):
        items = {_simplify_once(i, factor) for i in n.items}
        # r | r* = r*  et  ε | r* = r*
        stars = {i.inner for i in items if isinstance(i, Star)}
        if stars:
            items = {i for i in items if i not in stars and not isinstance(i, Epsilon)}
        # ε | r r* = r*   et   ε | r* r = r*
        if EPSILON in items:
            for i in list(items):
                if isinstance(i, Concat):
                    if isinstance(i.right, Star) and i.right.inner == i.left:
                        items.discard(EPSILON)
                        items.discard(i)
                        items.add(i.right)
                        break
                    if isinstance(i.left, Star) and i.left.inner == i.right:
                        items.discard(EPSILON)
                        items.discard(i)
                        items.add(i.left)
                        break
        factored = _factor_union(items) if factor else None
        if factored is not None and size(factored) < size(union(*items)):
            return factored
        return union(*items)
    if isinstance(n, Concat):
        left, right = _simplify_once(n.left, factor), _simplify_once(n.right, factor)
        # r*·(ε|r1|r2) = r*  si les ri sont des alternatives de r (et symétrique)
        head = right.left if isinstance(right, Concat) else right
        rest = right.right if isinstance(right, Concat) else EPSILON
        if _absorbed_by_star(head, left):
            return concat(left, rest)
        if isinstance(head, Star) and _absorbed_by_star(left, head):
            return right
        # r* r* = r*
        if isinstance(left, Star) and left == right:
            return left
        if isinstance(left, Star) and isinstance(right, Concat) and right.left == left:
            return concat(left, right.right)
        # (ε|r) r* = r* r? ... = r*
        if isinstance(right, Star) and isinstance(left, Union) and \
                left.items == frozenset({EPSILON, right.inner}):
            return right
        if isinstance(left, Star) and isinstance(right, Union) and \
                right.items == frozenset({EPSILON, left.inner}):
            return left
        return concat(left, right)
    if isinstance(n, Star):
        inner = _simplify_once(n.inner, factor)
        # (ε|r)* = r*  et  (r*|s)* = (r|s)*
        if isinstance(inner, Union):
            inner = union(*(i.inner if isinstance(i, Star) else i
                            for i in inner.items if not isinstance(i, Epsilon)))
        if isinstance(inner, Concat) and isinstance(inner.left, Star) and \
                isinstance(inner.right, Star):
            # (r*s*)* = (r|s)*
            inner = union(inner.left.inner, inner.right.inner)
        return star(inner)
    return n


def simplify(n: Node, factor: bool = True) -> Node:
    """Simplifie l'expression par réécriture jusqu'à point fixe.

    Règles appliquées (toutes préservent le langage) : celles des
    constructeurs intelligents, plus ``r|r* = r*``, ``ε|r* = r*``,
    ``ε|rr* = r*``, ``r*r* = r*``, ``(ε|r)r* = r*``, ``(ε|r)* = r*``,
    ``(r*|s)* = (r|s)*``, ``(r*s*)* = (r|s)*``, ``r*(ε|r1|…) = r*`` (ri
    alternatives de r) et, si ``factor`` est vrai, la factorisation d'un
    préfixe ou suffixe commun : ``xa|xb = x(a|b)``.

    Complexity
    ----------
    O(k · |r|) où k est le nombre de passes (petit en pratique).
    """
    previous = None
    while previous != n:
        previous, n = n, _simplify_once(n, factor)
    return n


# ----------------------------------------------------------------------
# Positions (Glushkov / McNaughton–Yamada / « dragon book »)
# ----------------------------------------------------------------------
END_MARKER = "#"


def positions(n: Node, augmented: bool = False
              ) -> Tuple[Dict[int, str], bool, FrozenSet[int], FrozenSet[int],
                         Dict[int, FrozenSet[int]]]:
    """Linéarise l'expression et calcule nullable, firstpos, lastpos, followpos.

    Chaque occurrence de symbole reçoit un numéro de position (1, 2, ...) dans
    l'ordre de lecture de gauche à droite.

    Parameters
    ----------
    augmented : bool
        Si vrai, on calcule sur ``(r)#`` : la position du marqueur ``#``
        (la dernière) signale l'acceptation (algorithme du « dragon book »).

    Returns
    -------
    (symbols, nullable, firstpos, lastpos, followpos)
        ``symbols`` associe à chaque position son symbole.

    Complexity
    ----------
    O(|r|²) (followpos peut contenir O(|r|²) couples).
    """
    symbols: Dict[int, str] = {}
    follow: Dict[int, Set[int]] = {}
    counter = [0]

    def rec(m: Node) -> Tuple[bool, Set[int], Set[int]]:
        if isinstance(m, Empty):
            return False, set(), set()
        if isinstance(m, Epsilon):
            return True, set(), set()
        if isinstance(m, Symbol):
            counter[0] += 1
            p = counter[0]
            symbols[p] = m.char
            follow[p] = set()
            return False, {p}, {p}
        if isinstance(m, Union):
            nul, first, last = False, set(), set()
            for child in children(m):
                cn, cf, cl = rec(child)
                nul, first, last = nul or cn, first | cf, last | cl
            return nul, first, last
        if isinstance(m, Concat):
            n1, f1, l1 = rec(m.left)
            n2, f2, l2 = rec(m.right)
            for p in l1:
                follow[p] |= f2
            return n1 and n2, f1 | (f2 if n1 else set()), l2 | (l1 if n2 else set())
        if isinstance(m, Star):
            _, f, last = rec(m.inner)
            for p in last:
                follow[p] |= f
            return True, f, last
        raise TypeError(m)

    root = Concat(n, Symbol(END_MARKER)) if augmented else n
    nul, first, last = rec(root)
    return (symbols, nul, frozenset(first), frozenset(last),
            {p: frozenset(s) for p, s in follow.items()})


def iter_nodes(n: Node) -> Iterator[Node]:
    """Parcours préfixe de l'arbre."""
    yield n
    for c in children(n):
        yield from iter_nodes(c)
