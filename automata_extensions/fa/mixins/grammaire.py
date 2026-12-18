"""Automate fini ↔ grammaire régulière (algorithme 55)."""

from __future__ import annotations

import string
from typing import Any, Dict

from automata_extensions._utils import sorted_states


class GrammaireMixin:
    """Conversion d'un automate fini en grammaire régulière."""

    __slots__ = ()

    def _nonterminal_names(self) -> Dict[Any, str]:
        """Nomme les états par des non-terminaux : ``S`` pour l'état initial,
        puis ``A, B, C...`` dans l'ordre du parcours en largeur
        (``A1, B1...`` au-delà de 25 états)."""
        order = self.bfs()
        order += [q for q in sorted_states(self.states) if q not in set(order)]
        letters = [c for c in string.ascii_uppercase if c != "S"]
        names = {}
        for k, q in enumerate(order):
            if k == 0:
                names[q] = "S"
            else:
                idx = k - 1
                suffix = "" if idx < len(letters) else str(idx // len(letters))
                names[q] = letters[idx % len(letters)] + suffix
        return names

    def to_grammar(self):
        """Grammaire **linéaire à droite** équivalente.

        Un non-terminal par état (``S`` = état initial) ; chaque transition
        ``p --a--> q`` donne la règle ``P → aQ`` ; une transition ε donne
        ``P → Q`` ; un état final ``p`` donne ``P → ε``.

        Returns
        -------
        RegularGrammar

        Complexity
        ----------
        O(|Q| + |E|).

        Examples
        --------
        >>> print(dfa.to_grammar())   # doctest: +SKIP
        S → aA | bS
        A → aA | bS | ε
        """
        from automata_extensions.grammar import RegularGrammar

        self._require_finite_automaton("to_grammar")
        names = self._nonterminal_names()
        rules = []
        for p, a, q in self.edges():
            rules.append(((names[p],), ((a, names[q]) if a else (names[q],))))
        for q in sorted_states(self.final_states):
            rules.append(((names[q],), ()))
        return RegularGrammar(set(names.values()), set(self.input_symbols), rules,
                              names[self.initial_state])

    def to_left_grammar(self):
        """Grammaire **linéaire à gauche** équivalente.

        Le non-terminal ``Q`` engendre les mots qui mènent de l'état initial
        à ``q`` : ``Q → Pa`` pour ``p --a--> q`` et ``S → ε`` pour l'état
        initial ; un nouvel axiome ``Z`` vérifie ``Z → Q`` pour chaque état
        final ``q``.

        Returns
        -------
        RegularGrammar (linéaire à gauche)
        """
        from automata_extensions._utils import fresh_state
        from automata_extensions.grammar import RegularGrammar

        self._require_finite_automaton("to_left_grammar")
        names = self._nonterminal_names()
        axiom = fresh_state(set(names.values()), "Z")
        rules = [((names[q],), ((names[p], a) if a else (names[p],)))
                 for p, a, q in self.edges()]
        rules.append(((names[self.initial_state],), ()))
        rules += [((axiom,), (names[q],)) for q in sorted_states(self.final_states)]
        return RegularGrammar(set(names.values()) | {axiom}, set(self.input_symbols),
                              rules, axiom)

    @classmethod
    def from_grammar(cls, grammar):
        """Automate (ε-NFA) d'une grammaire régulière (``grammar.to_nfa()``)."""
        return grammar.to_nfa()
