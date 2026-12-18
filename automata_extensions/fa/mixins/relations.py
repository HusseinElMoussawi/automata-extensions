"""Relations entre automates (algorithmes 24, 25, 26) et contre-exemples.

Les décisions sur les langages (inclusion, égalité, disjonction) se ramènent
toutes au **test du vide** d'un produit cartésien. En bonus, on sait produire
un *contre-exemple* : un plus court mot qui distingue deux langages.
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from automata_extensions._utils import sorted_states


class RelationsMixin:
    """Inclusion, égalité, disjonction de langages ; isomorphisme ;
    mots distinguants."""

    __slots__ = ()

    # ------------------------------------------------------------------
    # 24. Inclusion
    # ------------------------------------------------------------------
    def language_subset(self, other) -> bool:
        """Inclusion de langages ``L(self) ⊆ L(other)``.

        ``L1 ⊆ L2 ⇔ L1 ∩ complément(L2) = ∅`` : on construit le produit
        « différence » et on teste s'il reconnaît le langage vide. Les deux
        automates sont ramenés au même alphabet.

        Complexity
        ----------
        O(|Q1| · |Q2| · |Σ|) pour deux DFA.
        """
        return self.product(other, "difference").is_empty()

    # ------------------------------------------------------------------
    # 25. Égalité / équivalence
    # ------------------------------------------------------------------
    def language_equals(self, other) -> bool:
        """Égalité des langages : double inclusion.

        Complexity
        ----------
        O(|Q1| · |Q2| · |Σ|) pour deux DFA.
        """
        return self.language_subset(other) and other.language_subset(self)

    def is_equivalent(self, other) -> bool:
        """Vrai si les deux automates reconnaissent le même langage
        (alias de :meth:`language_equals`)."""
        return self.language_equals(other)

    def language_disjoint(self, other) -> bool:
        """Vrai si ``L(self) ∩ L(other) = ∅``.

        Complexity
        ----------
        O(|Q1| · |Q2| · |Σ|).
        """
        return self.product(other, "intersection").is_empty()

    def distinguishing_word(self, other) -> Optional[str]:
        """Contre-exemple : un plus court mot accepté par un seul des deux
        automates, ou ``None`` s'ils sont équivalents.

        Parcours en largeur du produit « différence symétrique » : le premier
        état final rencontré donne un mot de longueur minimale.

        Complexity
        ----------
        O(|Q1| · |Q2| · |Σ|).

        Examples
        --------
        >>> a.distinguishing_word(b)   # doctest: +SKIP
        'ab'
        """
        prod = self.product(other, "symmetric_difference")
        words = prod.shortest_paths()
        candidates = [words[q] for q in prod.final_states if q in words]
        if not candidates:
            return None
        return min(candidates, key=lambda w: (len(w), w))

    # ------------------------------------------------------------------
    # 26. Isomorphisme
    # ------------------------------------------------------------------
    def isomorphism(self, other) -> Optional[Dict[Any, Any]]:
        """Cherche un isomorphisme (renommage bijectif des états) de ``self``
        vers ``other``.

        Un isomorphisme ``φ`` doit envoyer l'état initial sur l'état initial,
        les finaux sur les finaux, et vérifier
        ``p --a--> q ⇔ φ(p) --a--> φ(q)``.

        Recherche avec retour arrière (backtracking) : les états de ``self``
        sont traités dans l'ordre d'un parcours en largeur, et on ne tente de
        les associer qu'à des états de même « signature » (initial/final,
        arcs entrants/sortants par symbole) compatibles avec les associations
        déjà faites. Pour deux DFA accessibles, chaque état n'a alors qu'un
        seul candidat : aucun retour arrière n'a lieu en pratique.

        Returns
        -------
        dict ou None

        Complexity
        ----------
        O(|Q|² · |E|) pour deux DFA accessibles ; exponentielle dans le pire
        cas général (problème proche de l'isomorphisme de graphes).
        """
        if set(self.input_symbols) != set(other.input_symbols):
            return None
        if len(self.states) != len(other.states):
            return None
        if len(self.final_states) != len(other.final_states):
            return None
        edges_a = set(self.edges())
        edges_b = set(other.edges())
        if len(edges_a) != len(edges_b):
            return None

        def signature(fa, edges, q):
            out = sorted((a, 1) for p, a, _ in edges if p == q)
            inn = sorted((a, 1) for _, a, r in edges if r == q)
            loops = sorted(a for p, a, r in edges if p == q == r)
            return (q in fa.final_states, q == fa.initial_state, tuple(out),
                    tuple(inn), tuple(loops))

        sig_b: Dict[Any, Any] = {q: signature(other, edges_b, q) for q in other.states}
        sig_a: Dict[Any, Any] = {q: signature(self, edges_a, q) for q in self.states}
        if sorted(map(repr, sig_a.values())) != sorted(map(repr, sig_b.values())):
            return None

        order = self.bfs()
        order += [q for q in sorted_states(self.states) if q not in set(order)]
        out_a: Dict[Any, set] = {q: set() for q in self.states}
        for p, a, q in edges_a:
            out_a[p].add((a, q))

        mapping: Dict[Any, Any] = {}
        used: set = set()

        def consistent(q, image) -> bool:
            # arcs entre q et les états déjà associés (dans les deux sens)
            for p, a, r in edges_a:
                if p == q and r in mapping or r == q and p in mapping or p == r == q:
                    src = image if p == q else mapping[p]
                    dst = image if r == q else mapping[r]
                    if (src, a, dst) not in edges_b:
                        return False
            return True

        def backtrack(i: int) -> bool:
            if i == len(order):
                return True
            q = order[i]
            for image in sorted_states(other.states):
                if image in used or sig_b[image] != sig_a[q]:
                    continue
                if not consistent(q, image):
                    continue
                mapping[q] = image
                used.add(image)
                if backtrack(i + 1):
                    return True
                del mapping[q]
                used.discard(image)
            return False

        if backtrack(0):
            # vérification finale complète (sécurité)
            if {(mapping[p], a, mapping[q]) for p, a, q in edges_a} == edges_b:
                return dict(mapping)
        return None

    def is_isomorphic(self, other) -> bool:
        """Vrai si les deux automates sont égaux à un renommage des états près.

        Voir :meth:`isomorphism`. Attention : deux automates **équivalents**
        (même langage) ne sont pas forcément isomorphes ; en revanche deux DFA
        minimaux complets équivalents le sont toujours.
        """
        return self.isomorphism(other) is not None
