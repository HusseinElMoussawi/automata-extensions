"""Objets algébriques associés aux langages rationnels (algorithmes 59 à 62).

* classes de Myhill–Nerode d'un langage, avec un mot représentant par classe ;
* quotients à gauche (résiduels) et automate des résiduels ;
* morphismes d'automates (vérification, recherche, fusion d'états) ;
* monoïde des transitions et monoïde syntaxique.
"""

from __future__ import annotations

from collections import deque
from typing import Any, Dict, FrozenSet, Iterable, List, Optional, Tuple

from automata_extensions._utils import format_state, format_word, sorted_states
from automata_extensions.fa import _build

Transformation = Tuple[int, ...]


class TransitionMonoid:
    """Monoïde des transitions d'un DFA complet.

    Chaque mot ``w`` induit une transformation ``f_w : Q → Q``,
    ``f_w(q) = δ(q, w)``. L'ensemble de ces transformations, muni de la
    composition (``f_uv = f_v ∘ f_u``), est un monoïde fini dont l'élément
    neutre est ``f_ε``. Chaque élément est représenté par le plus petit mot
    (ordre longueur puis alphabétique) qui l'induit.

    Attributes
    ----------
    states : list
        États dans l'ordre utilisé pour écrire les transformations.
    elements : dict
        ``{mot représentant: transformation}`` (tuple d'indices d'états).
    """

    def __init__(self, dfa) -> None:
        self.states: List[Any] = sorted_states(dfa.states)
        self.symbols: List[str] = sorted(dfa.input_symbols)
        index = {q: i for i, q in enumerate(self.states)}
        gen = {a: tuple(index[dfa.transitions[q][a]] for q in self.states)
               for a in self.symbols}
        self._gen = gen
        identity: Transformation = tuple(range(len(self.states)))
        self.elements: Dict[str, Transformation] = {"": identity}
        self._by_transformation: Dict[Transformation, str] = {identity: ""}
        queue = deque([""])
        while queue:  # parcours en largeur : mots courts d'abord
            w = queue.popleft()
            f = self.elements[w]
            for a in self.symbols:
                g = tuple(gen[a][f[i]] for i in range(len(f)))  # appliquer w puis a
                if g not in self._by_transformation:
                    self._by_transformation[g] = w + a
                    self.elements[w + a] = g
                    queue.append(w + a)
        self.final_indices = frozenset(index[q] for q in dfa.final_states)
        self.initial_index = index[dfa.initial_state]

    def __len__(self) -> int:
        return len(self.elements)

    def __iter__(self):
        return iter(self.elements)

    def transformation(self, word: str) -> Transformation:
        """Transformation induite par ``word`` (tuple : image de chaque état,
        par indice dans ``states``).

        Complexity
        ----------
        O(|w| · |Q|).
        """
        f = self.elements[""]
        for a in word:
            g = self._gen[a]
            f = tuple(g[f[i]] for i in range(len(f)))
        return f

    def representative(self, word: str) -> str:
        """Représentant (plus petit mot) de l'élément induit par ``word``."""
        return self._by_transformation[self.transformation(word)]

    def multiply(self, u: str, v: str) -> str:
        """Produit de deux éléments donnés par des mots : représentant de ``uv``."""
        return self.representative(u + v)

    def table(self) -> List[List[str]]:
        """Table de multiplication (ligne ``u``, colonne ``v`` : ``uv``)."""
        words = list(self.elements)
        return [[self.multiply(u, v) for v in words] for u in words]

    def idempotents(self) -> List[str]:
        """Éléments ``e`` tels que ``e·e = e``."""
        return [w for w in self.elements if self.multiply(w, w) == w]

    def is_commutative(self) -> bool:
        """Vrai si ``uv = vu`` pour tous éléments."""
        words = list(self.elements)
        return all(self.multiply(u, v) == self.multiply(v, u) for u in words for v in words)

    def is_aperiodic(self) -> bool:
        """Vrai si pour tout élément ``x`` il existe ``n`` avec ``xⁿ = xⁿ⁺¹``.

        Théorème de Schützenberger : un langage est **sans étoile** (exprimable
        avec union, concaténation et complément, sans étoile) si et seulement
        si son monoïde syntaxique est apériodique.
        """
        for w in self.elements:
            power = w
            seen = []
            while power not in seen:
                seen.append(power)
                nxt = self.multiply(power, w)
                if nxt == power:
                    break
                power = nxt
            else:
                return False
        return True

    def accepting_elements(self) -> List[str]:
        """Éléments ``m`` tels que ``m`` envoie l'état initial sur un état
        final (le langage est l'image réciproque de cet ensemble)."""
        return [w for w, f in self.elements.items() if f[self.initial_index] in self.final_indices]

    def __str__(self) -> str:
        header = "élément | " + " ".join(format_state(q) for q in self.states)
        lines = [header, "-" * len(header)]
        for w, f in self.elements.items():
            lines.append(f"{format_word(w):>7} | "
                         + " ".join(format_state(self.states[i]) for i in f))
        return "\n".join(lines)

    def to_markdown(self) -> str:
        """Table de multiplication au format Markdown."""
        words = list(self.elements)
        head = "| · | " + " | ".join(format_word(w) for w in words) + " |"
        sep = "|---" * (len(words) + 1) + "|"
        rows = [f"| **{format_word(u)}** | " + " | ".join(format_word(x) for x in row) + " |"
                for u, row in zip(words, self.table())]
        return "\n".join([head, sep] + rows)


class AlgebreMixin:
    """Myhill–Nerode, résiduels, morphismes, monoïdes."""

    __slots__ = ()

    # ------------------------------------------------------------------
    # 59. Classes de Myhill–Nerode du langage
    # ------------------------------------------------------------------
    def nerode_classes(self) -> Dict[str, FrozenSet[Any]]:
        """Classes de Myhill–Nerode du **langage**, avec un représentant.

        Deux mots ``u`` et ``v`` sont équivalents si ``u⁻¹L = v⁻¹L``. Il y a une
        classe par état du DFA minimal ; on la représente par le plus court
        mot qui y mène, et on donne l'ensemble des états du DFA (accessible,
        complété) qui lui correspondent.

        Returns
        -------
        dict
            ``{mot représentant: frozenset d'états}``.

        Complexity
        ----------
        O(|Q|² · |Σ|).
        """
        dfa = self._complete_accessible_dfa()
        words = dfa.shortest_paths()
        out: Dict[str, FrozenSet[Any]] = {}
        for block in self.equivalence_classes():
            rep = min((words[q] for q in block), key=lambda w: (len(w), w))
            out[rep] = block
        return dict(sorted(out.items(), key=lambda kv: (len(kv[0]), kv[0])))

    # ------------------------------------------------------------------
    # 60. Résiduels et automate des résiduels
    # ------------------------------------------------------------------
    def residual(self, word: str):
        """Résiduel (quotient à gauche) ``u⁻¹L``, en DFA minimal."""
        return self.quotient_left(word).minimize()

    def residuals(self) -> Dict[str, Any]:
        """Tous les résiduels distincts ``u⁻¹L`` du langage.

        Parcours en largeur des mots ``u`` ; un nouveau résiduel n'est
        conservé que s'il est différent (test d'égalité de langages) de ceux
        déjà trouvés. Un langage rationnel a un nombre fini de résiduels : le
        parcours termine.

        Returns
        -------
        dict
            ``{u: DFA de u⁻¹L}`` avec ``u`` le plus court mot de chaque classe.

        Complexity
        ----------
        O(r² · coût d'un test d'équivalence) pour r résiduels.
        """
        found: Dict[str, Any] = {}
        queue = deque([""])
        sigma = sorted(self.input_symbols)
        while queue:
            u = queue.popleft()
            res = self.residual(u)
            if any(res.language_equals(other) for other in found.values()):
                continue
            found[u] = res
            queue.extend(u + a for a in sigma)
        return found

    def residual_automaton(self):
        """Automate des résiduels : un état par quotient à gauche ``u⁻¹L``.

        États : les résiduels (nommés par leur plus court mot ``u``, ``ε``
        pour ``L`` lui-même) ; transition ``u⁻¹L --a--> (ua)⁻¹L`` ; état final
        si ``ε ∈ u⁻¹L``. C'est le DFA minimal complet, construit directement
        à partir du langage (théorème de Myhill–Nerode).

        Returns
        -------
        ExtendedDFA

        Complexity
        ----------
        Voir :meth:`residuals`.
        """
        found = self.residuals()
        names = {u: format_word(u) for u in found}

        def class_of(word: str) -> str:
            res = self.residual(word)
            for u, other in found.items():
                if res.language_equals(other):
                    return u
            raise RuntimeError("résiduel inattendu")  # pragma: no cover

        edges = [(names[u], a, names[class_of(u + a)])
                 for u in found for a in sorted(self.input_symbols)]
        finals = {names[u] for u, res in found.items() if res.accepts("")}
        return _build.build_dfa(names.values(), self.input_symbols, edges, names[""], finals)

    # ------------------------------------------------------------------
    # 61. Morphismes d'automates
    # ------------------------------------------------------------------
    def is_morphism(self, other, mapping: Dict[Any, Any]) -> bool:
        """Vrai si ``mapping`` est un morphisme de DFA de ``self`` vers ``other``.

        Conditions : ``φ(q0) = q0'``, ``φ(δ(q, a)) = δ'(φ(q), a)`` pour toute
        transition, et ``q ∈ F ⇔ φ(q) ∈ F'``. Un morphisme préserve donc le
        langage reconnu.

        Complexity
        ----------
        O(|Q| + |E|).
        """
        if set(mapping) != set(self.states):
            return False
        if mapping[self.initial_state] != other.initial_state:
            return False
        if any((q in self.final_states) != (mapping[q] in other.final_states)
               for q in self.states):
            return False
        other_edges = set(other.edges())
        return all((mapping[p], a, mapping[q]) in other_edges for p, a, q in self.edges())

    def find_morphism(self, other) -> Optional[Dict[Any, Any]]:
        """Cherche un morphisme de DFA de ``self`` (accessible) vers ``other``.

        Pour un DFA accessible, le morphisme est forcé : on le construit par
        un parcours en largeur simultané depuis les états initiaux.

        Returns
        -------
        dict ou None

        Complexity
        ----------
        O(|Q| · |Σ|).
        """
        a_dfa, b_dfa = self.to_dfa(), other.to_dfa()
        mapping = {a_dfa.initial_state: b_dfa.initial_state}
        queue = deque([a_dfa.initial_state])
        while queue:
            p = queue.popleft()
            for a, q in a_dfa.transitions[p].items():
                if a not in b_dfa.transitions[mapping[p]]:
                    return None
                image = b_dfa.transitions[mapping[p]][a]
                if q in mapping:
                    if mapping[q] != image:
                        return None
                else:
                    mapping[q] = image
                    queue.append(q)
        if set(mapping) != set(a_dfa.states):
            return None
        return mapping if a_dfa.is_morphism(b_dfa, mapping) else None

    def quotient_by(self, partition: Iterable[Iterable[Any]]):
        """Automate quotient par une partition des états (fusion d'états).

        La partition doit être une **congruence** : deux états d'un même bloc
        ont, pour chaque symbole, leurs successeurs dans un même bloc, et les
        blocs ne mélangent pas finaux et non-finaux. L'application
        « état ↦ bloc » est alors un morphisme surjectif.

        Raises
        ------
        ValueError
            Si la partition n'est pas une congruence compatible avec F.

        Returns
        -------
        ExtendedDFA dont les états sont des ``frozenset``.
        """
        dfa = self.to_dfa()
        blocks = [frozenset(b) for b in partition]
        block_of = {q: b for b in blocks for q in b}
        if set(block_of) != set(dfa.states) or sum(map(len, blocks)) != len(dfa.states):
            raise ValueError("ce n'est pas une partition des états")
        edges = set()
        for b in blocks:
            if len({q in dfa.final_states for q in b}) > 1:
                raise ValueError(f"le bloc {set(b)} mélange finaux et non-finaux")
            for a in dfa.input_symbols:
                targets = {block_of[dfa.transitions[q][a]] for q in b if a in dfa.transitions[q]}
                defined = {a in dfa.transitions[q] for q in b}
                if len(targets) > 1 or len(defined) > 1:
                    raise ValueError(f"le bloc {set(b)} n'est pas compatible avec '{a}'")
                if targets:
                    edges.add((b, a, targets.pop()))
        return _build.build_dfa(blocks, dfa.input_symbols, edges,
                                block_of[dfa.initial_state],
                                {block_of[q] for q in dfa.final_states})

    def canonical_morphism(self) -> Dict[Any, Any]:
        """Morphisme du DFA accessible complété vers le DFA minimal
        (``état ↦ sa classe d'équivalence``)."""
        minimal = self.minimize()
        mapping = {}
        for block in self.equivalence_classes():
            label = next(iter(block)) if len(block) == 1 else frozenset(block)
            for q in block:
                mapping[q] = label
        assert all(v in minimal.states for v in mapping.values())
        return mapping

    # ------------------------------------------------------------------
    # 62. Monoïdes
    # ------------------------------------------------------------------
    def transition_monoid(self) -> TransitionMonoid:
        """Monoïde des transitions du DFA accessible complété.

        Complexity
        ----------
        O(|M| · |Σ| · |Q|) où |M| ≤ |Q|^|Q| est la taille du monoïde.
        """
        return TransitionMonoid(self._complete_accessible_dfa())

    def syntactic_monoid(self) -> TransitionMonoid:
        """Monoïde syntaxique du langage = monoïde des transitions du DFA
        minimal complet (états renommés q0, q1... dans l'ordre du parcours en
        largeur). Il ne dépend que du langage.

        Examples
        --------
        >>> m = dfa.syntactic_monoid()   # doctest: +SKIP
        >>> len(m), m.is_aperiodic()     # doctest: +SKIP
        (3, True)
        """
        return TransitionMonoid(self.minimize().relabel())
