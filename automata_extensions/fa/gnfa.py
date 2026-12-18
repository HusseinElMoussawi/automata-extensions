"""Automate fini généralisé (GNFA) étendu.

Un GNFA porte des expressions rationnelles sur ses arcs. Les algorithmes de
graphe (parcours, accessibilité, composantes fortement connexes, cycles,
export DOT/TikZ) s'appliquent tels quels ; les algorithmes qui lisent des
mots (simulation, déterminisation...) ne sont pas définis sur un GNFA.
"""

from __future__ import annotations

from automata.fa.gnfa import GNFA

from automata_extensions.fa.base import ExtendedFA


class ExtendedGNFA(ExtendedFA, GNFA):
    """``GNFA`` d'automata-lib enrichi des algorithmes de graphe."""

    def to_regex(self, method: str = "library"):
        """Expression rationnelle par l'algorithme de Kleene d'automata-lib
        (``GNFA.to_regex``), renvoyée sous forme d'objet ``Regex``."""
        from automata_extensions.regex import Regex

        if method != "library":
            raise ValueError("un GNFA ne supporte que method='library'")
        text = GNFA.to_regex(self)  # None si le langage est vide
        return Regex("∅" if text is None else text)

    def __hash__(self) -> int:
        return id(self)
