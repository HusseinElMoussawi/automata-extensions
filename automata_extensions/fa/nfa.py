"""Automate fini non déterministe étendu (transitions ε notées ``''``)."""

from __future__ import annotations

from automata.fa.nfa import NFA

from automata_extensions.fa.base import ExtendedFA


class ExtendedNFA(ExtendedFA, NFA):
    """``NFA`` d'automata-lib enrichi de tous les algorithmes de l'extension.

    Confort : un état sans transition sortante peut être omis du dictionnaire
    ``transitions`` et les ensembles d'arrivée peuvent être des listes.

    Examples
    --------
    >>> nfa = ExtendedNFA(
    ...     states={0, 1, 2},
    ...     input_symbols={'a', 'b'},
    ...     transitions={0: {'a': {0, 1}, 'b': {0}}, 1: {'b': {2}}},
    ...     initial_state=0,
    ...     final_states={2},
    ... )
    >>> nfa.accepts('aab')
    True
    """

    def __init__(self, *, states, input_symbols, transitions, initial_state,
                 final_states) -> None:
        full = {q: {a: set(t) for a, t in transitions.get(q, {}).items()} for q in states}
        for q, paths in transitions.items():
            full.setdefault(q, {a: set(t) for a, t in paths.items()})
        super().__init__(states=states, input_symbols=input_symbols, transitions=full,
                         initial_state=initial_state, final_states=final_states)

    def __str__(self) -> str:
        return self.transition_table()

    def __hash__(self) -> int:
        return id(self)
