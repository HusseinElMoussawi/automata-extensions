"""Construction d'automates étendus à partir d'une liste de transitions.

Les algorithmes de l'extension raisonnent sur une représentation commune
« liste d'arcs » ``(p, a, q)`` (``a == ''`` pour ε). Ce module convertit cette
représentation en objets :class:`ExtendedDFA` / :class:`ExtendedNFA`.

Les classes concrètes sont importées paresseusement (à l'intérieur des
fonctions) pour éviter les imports circulaires entre les mixins et les classes
qui les utilisent.
"""

from __future__ import annotations

from typing import Any, Dict, Iterable, Set, Tuple

Edge = Tuple[Any, str, Any]


def dfa_class():
    """Retourne la classe :class:`ExtendedDFA` (import paresseux)."""
    from automata_extensions.fa.dfa import ExtendedDFA

    return ExtendedDFA


def nfa_class():
    """Retourne la classe :class:`ExtendedNFA` (import paresseux)."""
    from automata_extensions.fa.nfa import ExtendedNFA

    return ExtendedNFA


def gnfa_class():
    """Retourne la classe :class:`ExtendedGNFA` (import paresseux)."""
    from automata_extensions.fa.gnfa import ExtendedGNFA

    return ExtendedGNFA


def build_nfa(
    states: Iterable[Any],
    input_symbols: Iterable[str],
    edges: Iterable[Edge],
    initial_state: Any,
    final_states: Iterable[Any],
):
    """Construit un :class:`ExtendedNFA` à partir d'arcs ``(p, a, q)``.

    Complexity
    ----------
    O(|Q| + |E|).
    """
    states = set(states)
    transitions: Dict[Any, Dict[str, Set[Any]]] = {q: {} for q in states}
    for p, a, q in edges:
        transitions[p].setdefault(a, set()).add(q)
    return nfa_class()(
        states=states,
        input_symbols=set(input_symbols),
        transitions=transitions,
        initial_state=initial_state,
        final_states=set(final_states),
    )


def build_dfa(
    states: Iterable[Any],
    input_symbols: Iterable[str],
    edges: Iterable[Edge],
    initial_state: Any,
    final_states: Iterable[Any],
):
    """Construit un :class:`ExtendedDFA` (éventuellement partiel).

    Lève ``ValueError`` si deux arcs sortent du même état avec le même symbole
    vers des états différents, ou si un arc est étiqueté par ε.

    Complexity
    ----------
    O(|Q| + |E|).
    """
    states = set(states)
    symbols = set(input_symbols)
    transitions: Dict[Any, Dict[str, Any]] = {q: {} for q in states}
    for p, a, q in edges:
        if a == "":
            raise ValueError("un DFA ne peut pas contenir de transition ε")
        if a in transitions[p] and transitions[p][a] != q:
            raise ValueError(f"transition non déterministe depuis {p!r} sur {a!r}")
        transitions[p][a] = q
    complete = all(len(transitions[q]) == len(symbols) for q in states)
    return dfa_class()(
        states=states,
        input_symbols=symbols,
        transitions=transitions,
        initial_state=initial_state,
        final_states=set(final_states),
        allow_partial=not complete,
    )
