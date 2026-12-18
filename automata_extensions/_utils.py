"""Fonctions utilitaires partagées par tous les modules de l'extension.

Ce module ne dépend d'aucune autre partie du paquet : il peut être importé
partout sans risque d'import circulaire.
"""

from __future__ import annotations

from typing import Any, Hashable, Iterable, List, Set

EPSILON = ""
"""Symbole utilisé par automata-lib pour les transitions ε (chaîne vide)."""


def state_sort_key(state: Any) -> tuple:
    """Clé de tri totale pour des états de types hétérogènes.

    automata-lib autorise n'importe quel objet hachable comme état
    (``'q0'``, ``3``, ``frozenset({...})``, ``('p', 'q')``...). Ces objets ne
    sont pas comparables entre eux ; cette clé permet néanmoins d'obtenir un
    ordre **déterministe**, indispensable pour des sorties reproductibles
    (affichage, nommage, tests).

    Complexity
    ----------
    O(taille de la représentation textuelle de l'état).
    """
    if isinstance(state, bool):
        return (1, int(state), "")
    if isinstance(state, (int, float)):
        return (1, state, "")
    if isinstance(state, str):
        return (2, 0, state)
    if isinstance(state, tuple):
        return (3, len(state), tuple(state_sort_key(s) for s in state))
    if isinstance(state, frozenset):
        return (4, len(state), tuple(sorted(state_sort_key(s) for s in state)))
    return (5, 0, repr(state))


def sorted_states(states: Iterable[Any]) -> List[Any]:
    """Retourne les états triés selon :func:`state_sort_key`."""
    return sorted(states, key=state_sort_key)


def fresh_state(existing: Iterable[Hashable], base: str = "puits") -> str:
    """Retourne un nom d'état absent de ``existing``.

    Essaie ``base``, puis ``base_1``, ``base_2``... C'est utile pour ajouter un
    état puits, un nouvel état initial, etc. sans collision de noms.

    >>> fresh_state({'puits', 'q0'})
    'puits_1'
    """
    taken: Set[Hashable] = set(existing)
    if base not in taken:
        return base
    i = 1
    while f"{base}_{i}" in taken:
        i += 1
    return f"{base}_{i}"


def format_state(state: Any) -> str:
    """Représentation lisible d'un état (ensembles entre accolades, ε...).

    >>> format_state(frozenset({'q1', 'q0'}))
    '{q0,q1}'
    >>> format_state(('p', 1))
    '(p,1)'
    """
    if isinstance(state, frozenset):
        if not state:
            return "∅"
        return "{" + ",".join(format_state(s) for s in sorted_states(state)) + "}"
    if isinstance(state, tuple):
        return "(" + ",".join(format_state(s) for s in state) + ")"
    if state == "":
        return "ε"
    return str(state)


def format_word(word: str) -> str:
    """Affiche un mot, le mot vide étant noté ``ε``."""
    return word if word else "ε"


def format_symbol(symbol: str) -> str:
    """Affiche une étiquette de transition (``''`` devient ``ε``)."""
    return "ε" if symbol == EPSILON else str(symbol)
