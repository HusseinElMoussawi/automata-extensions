"""Extensions des automates à pile d'automata-lib : traces d'exécution.

Fonctionnalité « manquante » citée dans l'énoncé (§2.5) : afficher le contenu
de la pile à chaque étape de l'exécution d'un automate à pile.
"""

from __future__ import annotations

from typing import List

from automata.pda.dpda import DPDA
from automata.pda.npda import NPDA


def _fmt_config(config) -> str:
    stack = "".join(reversed(config.stack.stack)) or "ε"
    rest = config.remaining_input or "ε"
    return f"({config.state}, {rest}, {stack})"


class PDATraceMixin:
    """Trace détaillée d'un automate à pile (sommet de pile à gauche)."""

    __slots__ = ()

    def trace(self, word: str) -> List[List[str]]:
        """Configurations successives ``(état, reste du mot, pile)``.

        La pile est écrite sommet à gauche. Pour un automate non déterministe,
        chaque étape contient l'ensemble des configurations possibles (triées).

        Returns
        -------
        list of list of str

        Complexity
        ----------
        Celle de la simulation d'automata-lib (exponentielle au pire pour
        un NPDA).
        """
        steps: List[List[str]] = []
        try:
            for configs in self.read_input_stepwise(word):
                if not isinstance(configs, (set, frozenset)):
                    configs = {configs}
                steps.append(sorted(_fmt_config(c) for c in configs))
        except Exception:  # rejet : on garde les étapes déjà parcourues
            pass
        return steps

    def trace_str(self, word: str) -> str:
        """Trace mise en forme, une étape par ligne, suivie du verdict."""
        lines = [f"{i:>3} : " + "  ".join(step) for i, step in enumerate(self.trace(word))]
        verdict = "accepté" if self.accepts_input(word) else "rejeté"
        return "\n".join(lines + [f"=> {word or 'ε'} {verdict}"])


class ExtendedDPDA(PDATraceMixin, DPDA):
    """``DPDA`` d'automata-lib + trace."""


class ExtendedNPDA(PDATraceMixin, NPDA):
    """``NPDA`` d'automata-lib + trace."""


__all__ = ["ExtendedDPDA", "ExtendedNPDA", "PDATraceMixin"]
