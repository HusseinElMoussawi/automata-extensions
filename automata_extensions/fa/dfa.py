"""Automate fini déterministe étendu."""

from __future__ import annotations

from typing import Optional

from automata.fa.dfa import DFA

from automata_extensions.fa.base import ExtendedFA


class ExtendedDFA(ExtendedFA, DFA):
    """``DFA`` d'automata-lib enrichi de tous les algorithmes de l'extension.

    Différence de confort avec ``DFA`` : si ``allow_partial`` n'est pas
    précisé, il est **déduit** des transitions (un DFA dont il manque des
    transitions est accepté comme DFA partiel), et un état sans transition
    sortante peut être omis du dictionnaire ``transitions``.

    Examples
    --------
    >>> dfa = ExtendedDFA(
    ...     states={'q0', 'q1', 'q2'},
    ...     input_symbols={'a', 'b'},
    ...     transitions={'q0': {'a': 'q1'}, 'q1': {'b': 'q2'}, 'q2': {'a': 'q2'}},
    ...     initial_state='q0',
    ...     final_states={'q2'},
    ... )
    >>> sorted(dfa.accessible_states())
    ['q0', 'q1', 'q2']
    """

    def __init__(self, *, states, input_symbols, transitions, initial_state,
                 final_states, allow_partial: Optional[bool] = None) -> None:
        full = {q: dict(transitions.get(q, {})) for q in states}
        for q, paths in transitions.items():  # états inconnus : laissés à la validation
            full.setdefault(q, dict(paths))
        if allow_partial is None:
            allow_partial = any(set(full[q]) != set(input_symbols) for q in states)
        super().__init__(states=states, input_symbols=input_symbols, transitions=full,
                         initial_state=initial_state, final_states=final_states,
                         allow_partial=allow_partial)

    def __str__(self) -> str:
        return self.transition_table()

    def __hash__(self) -> int:  # DFA définit __eq__ (égalité de langages)
        return id(self)
