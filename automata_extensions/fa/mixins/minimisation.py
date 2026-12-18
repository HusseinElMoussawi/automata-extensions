"""Équivalence d'états et minimisation (algorithmes 29 à 32).

Toutes les méthodes travaillent sur le DFA **accessible et complet** associé à
l'automate : ``self.to_dfa()``, restreint aux états accessibles, puis complété.
Deux états ``p`` et ``q`` sont *équivalents* (au sens de Nerode) si pour tout
mot ``w``, ``δ(p, w) ∈ F ⇔ δ(q, w) ∈ F`` ; sinon ils sont *distinguables* et un
mot ``w`` qui les sépare est un *témoin*.
"""

from __future__ import annotations

from typing import Any, Dict, FrozenSet, List

from automata_extensions._utils import sorted_states, state_sort_key
from automata_extensions.fa import _build

Partition = List[FrozenSet[Any]]


def _sort_partition(blocks) -> Partition:
    return sorted((frozenset(b) for b in blocks),
                  key=lambda b: state_sort_key(sorted_states(b)[0]))


class MinimisationMixin:
    """États distinguables, classes d'équivalence, test de minimalité,
    minimisation (Moore)."""

    __slots__ = ()

    def _complete_accessible_dfa(self, accessible_only: bool = True):
        dfa = self.to_dfa()
        if accessible_only:
            dfa = dfa.induced_subautomaton(dfa.accessible_states())
        return dfa.complete()

    # ------------------------------------------------------------------
    # 29. États distinguables (algorithme des paires / table de Moore)
    # ------------------------------------------------------------------
    def distinguishing_suffixes(self, accessible_only: bool = True
                                ) -> Dict[FrozenSet[Any], str]:
        """Table des paires d'états distinguables, avec un mot témoin.

        Raffinement itératif des couples d'états :

        * étape 0 : ``{p, q}`` est distinguable par ε si exactement un des
          deux est final ;
        * étape k : ``{p, q}`` est distinguable par ``a·w`` si
          ``{δ(p,a), δ(q,a)}`` a été distingué par ``w`` à l'étape k-1.

        On s'arrête quand plus aucune paire n'est ajoutée. Les témoins trouvés
        sont de longueur minimale.

        Returns
        -------
        dict
            ``frozenset({p, q}) -> mot témoin`` pour chaque paire distinguable.

        Complexity
        ----------
        O(|Q|² · |Σ| · |Q|) (au plus |Q| tours sur les |Q|² paires).
        """
        dfa = self._complete_accessible_dfa(accessible_only)
        states = sorted_states(dfa.states)
        finals = dfa.final_states
        delta = dfa.transitions
        witness: Dict[FrozenSet[Any], str] = {}
        pairs = [(p, q) for i, p in enumerate(states) for q in states[i + 1:]]
        for p, q in pairs:
            if (p in finals) != (q in finals):
                witness[frozenset((p, q))] = ""
        changed = True
        while changed:
            changed = False
            new: Dict[FrozenSet[Any], str] = {}
            for p, q in pairs:
                key = frozenset((p, q))
                if key in witness:
                    continue
                for a in sorted(dfa.input_symbols):
                    succ = frozenset((delta[p][a], delta[q][a]))
                    if len(succ) == 2 and succ in witness:
                        new[key] = a + witness[succ]
                        break
            if new:
                witness.update(new)
                changed = True
        return witness

    def distinguishable_pairs(self, accessible_only: bool = True) -> FrozenSet[FrozenSet[Any]]:
        """Ensemble des paires ``{p, q}`` d'états distinguables.

        Voir :meth:`distinguishing_suffixes` pour l'algorithme.

        Complexity
        ----------
        O(|Q|³ · |Σ|).
        """
        return frozenset(self.distinguishing_suffixes(accessible_only))

    # ------------------------------------------------------------------
    # 30. Classes d'équivalence (algorithme de Moore)
    # ------------------------------------------------------------------
    def moore_steps(self, accessible_only: bool = True) -> List[Partition]:
        """Étapes de l'algorithme de Moore (raffinement de partition).

        On part de la partition ``{F, Q \\ F}`` ; à chaque étape on sépare
        deux états d'un même bloc si, pour un symbole, leurs successeurs sont
        dans des blocs différents. On s'arrête quand la partition est stable.

        Returns
        -------
        list of partitions
            La première est ``{F, Q\\F}``, la dernière est stable.

        Complexity
        ----------
        O(|Q|² · |Σ|) (au plus |Q| raffinements de coût O(|Q|·|Σ|)).
        """
        dfa = self._complete_accessible_dfa(accessible_only)
        symbols = sorted(dfa.input_symbols)
        finals = set(dfa.final_states)
        blocks = [b for b in (finals, set(dfa.states) - finals) if b]
        partition = _sort_partition(blocks)
        steps = [partition]
        while True:
            block_of = {q: i for i, b in enumerate(partition) for q in b}
            groups: Dict[Any, set] = {}
            for q in dfa.states:
                signature = (block_of[q],) + tuple(
                    block_of[dfa.transitions[q][a]] for a in symbols)
                groups.setdefault(signature, set()).add(q)
            refined = _sort_partition(groups.values())
            if len(refined) == len(partition):
                return steps
            partition = refined
            steps.append(partition)

    def equivalence_classes(self, accessible_only: bool = True) -> Partition:
        """Classes d'équivalence de Myhill–Nerode des états (partition stable).

        Deux états sont dans la même classe s'ils acceptent exactement les
        mêmes suffixes. Calculées par l'algorithme de Moore
        (:meth:`moore_steps`), sur le DFA accessible complété.

        Returns
        -------
        list of frozenset

        Complexity
        ----------
        O(|Q|² · |Σ|).
        """
        return self.moore_steps(accessible_only)[-1]

    def myhill_nerode_partition(self) -> Partition:
        """Alias de :meth:`equivalence_classes`."""
        return self.equivalence_classes()

    # ------------------------------------------------------------------
    # 31. Test de minimalité
    # ------------------------------------------------------------------
    def is_minimal(self) -> bool:
        """Vrai si l'automate est un DFA minimal.

        Conditions : l'automate est déterministe, tous ses états sont
        accessibles, et chaque classe d'équivalence (calculée sur le DFA
        complété) ne contient qu'un état. Un DFA partiel est minimal au sens
        des DFA partiels si, une fois complété, l'état puits ajouté n'est
        équivalent à aucun état existant.

        Complexity
        ----------
        O(|Q|² · |Σ|).
        """
        if not self.is_deterministic():
            return False
        if self.accessible_states() != frozenset(self.states):
            return False
        return all(len(block) == 1 for block in self.equivalence_classes())

    # ------------------------------------------------------------------
    # 32. Minimisation
    # ------------------------------------------------------------------
    def minimize(self, keep_sink: bool = True):
        """Minimisation : fusion des états équivalents (algorithme de Moore).

        Le DFA est d'abord rendu accessible et complet ; chaque classe
        d'équivalence devient un état. Une classe réduite à un état garde son
        nom, une classe fusionnée est nommée par le ``frozenset`` de ses
        états.

        Parameters
        ----------
        keep_sink : bool, default True
            Si faux, l'état puits éventuel est supprimé (DFA minimal partiel).

        Returns
        -------
        ExtendedDFA minimal (complet par défaut).

        Complexity
        ----------
        O(|Q|² · |Σ|).

        References
        ----------
        E. F. Moore, *Gedanken-experiments on sequential machines* (1956).
        """
        dfa = self._complete_accessible_dfa()
        classes = self.equivalence_classes()
        name = {}
        for block in classes:
            label = next(iter(block)) if len(block) == 1 else frozenset(block)
            for q in block:
                name[q] = label
        edges = {(name[p], a, name[q]) for p, a, q in dfa.edges()}
        result = _build.build_dfa(set(name.values()), dfa.input_symbols, edges,
                                  name[dfa.initial_state],
                                  {name[q] for q in dfa.final_states})
        return result if keep_sink else result.trim()
