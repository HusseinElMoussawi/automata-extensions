"""Analyse des états et décisions sur le langage.

Algorithmes du cahier des charges couverts : 3 à 9, 13 à 15, 19, 20, 27, 28,
33, 34, 38.

Toutes les méthodes sont écrites au niveau ``ExtendedFA`` : elles s'appuient
sur la représentation « liste d'arcs » (voir :class:`ParcoursMixin`) et
traitent les transitions ε (étiquette ``''``) comme dans un ε-NFA.
"""

from __future__ import annotations

from typing import Any, Dict, FrozenSet, Iterable, Set, Tuple

from automata_extensions.fa import _build

DeltaT = Dict[Tuple[Any, str], Set[Any]]


class AnalyseMixin:
    """États accessibles/coaccessibles, émondage, tests de propriétés."""

    __slots__ = ()

    # ------------------------------------------------------------------
    # Outils internes
    # ------------------------------------------------------------------
    def _is_gnfa(self) -> bool:
        from automata.fa.gnfa import GNFA

        return isinstance(self, GNFA)

    def _require_finite_automaton(self, what: str) -> None:
        if self._is_gnfa():
            raise TypeError(
                f"{what} n'est pas défini sur un GNFA (étiquettes = expressions) ;"
                " convertissez d'abord avec to_nfa()/to_dfa() sur l'automate d'origine"
            )

    def _delta(self) -> DeltaT:
        """Fonction de transition sous forme ``(p, a) -> {q}`` (ε compris)."""
        delta: DeltaT = {}
        for p, a, q in self.edges():
            delta.setdefault((p, a), set()).add(q)
        return delta

    def _is_dfa(self) -> bool:
        from automata.fa.dfa import DFA

        return isinstance(self, DFA)

    # ------------------------------------------------------------------
    # 3-7. Accessibilité, co-accessibilité, états utiles
    # ------------------------------------------------------------------
    def accessible_states(self) -> FrozenSet[Any]:
        """États accessibles : atteignables depuis l'état initial.

        Parcours (DFS) du graphe de l'automate à partir de l'état initial.

        Returns
        -------
        frozenset

        Complexity
        ----------
        O(|Q| + |E|).

        References
        ----------
        Hopcroft, Motwani & Ullman, *Introduction to Automata Theory*, §4.4.
        """
        return self.reachable_from(self.initial_state)

    def is_accessible(self, state: Any) -> bool:
        """Vrai si ``state`` est accessible depuis l'état initial.

        Complexity
        ----------
        O(|Q| + |E|).
        """
        self._check_state(state)
        return state in self.accessible_states()

    def coaccessible_states(self) -> FrozenSet[Any]:
        """États co-accessibles : depuis lesquels un état final est atteignable.

        On parcourt l'automate **renversé** (arcs inversés) à partir des états
        finaux : c'est un parcours sur les prédécesseurs.

        Complexity
        ----------
        O(|Q| + |E|).
        """
        pred = self._predecessor_map()
        seen: Set[Any] = set(self.final_states)
        stack = list(seen)
        while stack:
            q = stack.pop()
            for p in pred[q]:
                if p not in seen:
                    seen.add(p)
                    stack.append(p)
        return frozenset(seen)

    def is_coaccessible(self, state: Any) -> bool:
        """Vrai si un état final est atteignable depuis ``state``.

        Complexity
        ----------
        O(|Q| + |E|).
        """
        self._check_state(state)
        return state in self.coaccessible_states()

    def useful_states(self) -> FrozenSet[Any]:
        """États utiles : à la fois accessibles et co-accessibles.

        Ce sont exactement les états qui apparaissent sur au moins un chemin
        acceptant.

        Complexity
        ----------
        O(|Q| + |E|).
        """
        return self.accessible_states() & self.coaccessible_states()

    # ------------------------------------------------------------------
    # 19. Sous-automate induit
    # ------------------------------------------------------------------
    def induced_subautomaton(self, states: Iterable[Any]):
        """Restriction de l'automate à un ensemble d'états.

        On conserve les états donnés et uniquement les transitions dont les
        deux extrémités sont dans cet ensemble. L'état initial doit en faire
        partie.

        Parameters
        ----------
        states : iterable
            Sous-ensemble des états de l'automate.

        Returns
        -------
        ExtendedDFA ou ExtendedNFA
            Même type que ``self`` (un DFA peut devenir partiel).

        Raises
        ------
        ValueError
            Si l'état initial n'est pas dans ``states`` ou si un état est inconnu.

        Complexity
        ----------
        O(|Q| + |E|).
        """
        self._require_finite_automaton("induced_subautomaton")
        keep = set(states)
        unknown = keep - set(self.states)
        if unknown:
            raise ValueError(f"états inconnus : {unknown!r}")
        if self.initial_state not in keep:
            raise ValueError("l'état initial doit appartenir au sous-automate")
        edges = [(p, a, q) for p, a, q in self.edges() if p in keep and q in keep]
        build = _build.build_dfa if self._is_dfa() else _build.build_nfa
        return build(keep, self.input_symbols, edges, self.initial_state,
                     set(self.final_states) & keep)

    # ------------------------------------------------------------------
    # 8-9. Émondage
    # ------------------------------------------------------------------
    def trim(self):
        """Émonde l'automate : supprime les états qui ne sont pas utiles.

        L'état initial est toujours conservé (un automate doit en avoir un) :
        si le langage est vide, le résultat est réduit à l'état initial, sans
        transition ni état final.

        Returns
        -------
        Nouvel automate du même type (un DFA émondé est en général partiel).
        ``self`` n'est jamais modifié.

        Complexity
        ----------
        O(|Q| + |E|).

        Examples
        --------
        >>> dfa2 = dfa.trim()   # doctest: +SKIP
        """
        return self.induced_subautomaton(self.useful_states() | {self.initial_state})

    def is_trim(self) -> bool:
        """Vrai si tous les états sont utiles (automate émondé).

        Complexity
        ----------
        O(|Q| + |E|).
        """
        return self.useful_states() == frozenset(self.states)

    # ------------------------------------------------------------------
    # 13-14. Langage vide, langage infini
    # ------------------------------------------------------------------
    def is_empty(self) -> bool:
        """Problème du langage vide : vrai si aucun état final n'est accessible.

        Complexity
        ----------
        O(|Q| + |E|).
        """
        return not (self.accessible_states() & frozenset(self.final_states))

    def is_finite(self) -> bool:
        """Problème du langage fini.

        Le langage est **infini** si et seulement s'il existe un cycle formé
        d'états utiles (accessibles et co-accessibles) qui lit au moins un
        symbole. Un cycle composé uniquement de transitions ε ne rend pas le
        langage infini : on cherche donc, dans chaque composante fortement
        connexe du sous-graphe utile, un arc interne non-ε.

        Complexity
        ----------
        O(|Q| + |E|).
        """
        useful = self.useful_states()
        if not useful:
            return True
        sub = self.induced_subautomaton(useful | {self.initial_state})
        for comp in sub.strongly_connected_components():
            for p, a, q in sub.edges():
                if p in comp and q in comp and p in useful and q in useful and a != "":
                    return False
        return True

    def is_infinite(self) -> bool:
        """Négation de :meth:`is_finite`."""
        return not self.is_finite()

    def is_universal(self) -> bool:
        """Problème du langage universel : le langage vaut-il Σ* ?

        Méthode du cahier des charges : on calcule le complément puis on teste
        si son langage est vide.

        Complexity
        ----------
        O(2^|Q| · |Σ|) dans le pire cas pour un NFA (déterminisation),
        O(|Q| · |Σ|) pour un DFA.
        """
        return self.complement().is_empty()

    # ------------------------------------------------------------------
    # 33-34. Déterminisme, ε-fermeture
    # ------------------------------------------------------------------
    def is_deterministic(self) -> bool:
        """Vrai si l'automate est déterministe.

        Pas de transition ε, et au plus une transition par couple
        (état, symbole). Un ``ExtendedDFA`` est toujours déterministe.

        Complexity
        ----------
        O(|E|).
        """
        self._require_finite_automaton("is_deterministic")
        seen: Set[Tuple[Any, str]] = set()
        for p, a, _q in self.edges():
            if a == "" or (p, a) in seen:
                return False
            seen.add((p, a))
        return True

    def epsilon_closure(self, states: Any) -> FrozenSet[Any]:
        """ε-fermeture d'un état ou d'un ensemble d'états.

        Ensemble des états atteignables en n'empruntant que des transitions ε
        (les états de départ sont inclus).

        Parameters
        ----------
        states : état ou ensemble d'états
            Un état seul est accepté s'il appartient à l'automate ; sinon
            l'argument est interprété comme un ensemble d'états.

        Complexity
        ----------
        O(|Q| + |E|).

        Examples
        --------
        >>> nfa.epsilon_closure('q0')   # doctest: +SKIP
        frozenset({'q0', 'q1'})
        """
        self._require_finite_automaton("epsilon_closure")
        try:
            single = states in self.states
        except TypeError:  # liste, set... non hachables
            single = False
        start = {states} if single else set(states)
        for q in start:
            self._check_state(q)
        eps: Dict[Any, Set[Any]] = {}
        for p, a, q in self.edges():
            if a == "":
                eps.setdefault(p, set()).add(q)
        closure = set(start)
        stack = list(start)
        while stack:
            q = stack.pop()
            for r in eps.get(q, ()):
                if r not in closure:
                    closure.add(r)
                    stack.append(r)
        return frozenset(closure)

    def _step(self, current: FrozenSet[Any], symbol: str, delta: DeltaT) -> FrozenSet[Any]:
        """Un pas de simulation : lecture de ``symbol`` puis ε-fermeture."""
        nxt: Set[Any] = set()
        for q in current:
            nxt |= delta.get((q, symbol), set())
        return self.epsilon_closure(nxt) if nxt else frozenset()

    # ------------------------------------------------------------------
    # 15. Reconnaissance d'un mot
    # ------------------------------------------------------------------
    def accepts(self, word: str) -> bool:
        """Reconnaissance d'un mot par simulation de l'automate.

        On maintient l'ensemble des états courants (un singleton pour un DFA),
        clos par ε-transitions, et on lit le mot symbole par symbole. Un DFA
        partiel bloqué rejette le mot.

        Parameters
        ----------
        word : str
            Mot à tester (chaque caractère est un symbole).

        Complexity
        ----------
        O(|w|) pour un DFA, O(|w| · (|Q| + |E|)) pour un ε-NFA.

        Examples
        --------
        >>> dfa.accepts('abba')   # doctest: +SKIP
        True
        """
        self._require_finite_automaton("accepts")
        delta = self._delta()
        current = self.epsilon_closure(self.initial_state)
        for symbol in word:
            current = self._step(current, symbol, delta)
            if not current:
                return False
        return bool(current & frozenset(self.final_states))

    # ------------------------------------------------------------------
    # 20. Complétude
    # ------------------------------------------------------------------
    def is_complete(self) -> bool:
        """Vrai si chaque état possède une transition pour chaque symbole.

        Pour un NFA, on demande au moins une transition (non ε) par couple
        (état, symbole).

        Complexity
        ----------
        O(|Q| · |Σ| + |E|).
        """
        self._require_finite_automaton("is_complete")
        present = {(p, a) for p, a, _q in self.edges() if a != ""}
        return all((q, a) in present for q in self.states for a in self.input_symbols)

    # ------------------------------------------------------------------
    # 27-28. Langages préfixes clos
    # ------------------------------------------------------------------
    def is_prefix_closed(self) -> bool:
        """Vrai si le langage est clos par préfixe (tout préfixe d'un mot du
        langage est dans le langage).

        Critère : dans un DFA **émondé**, le langage est préfixe clos si et
        seulement si tous les états utiles sont finaux. Pour un NFA on
        déterminise d'abord (le critère n'est que suffisant sur un NFA).

        Complexity
        ----------
        O(|Q| + |E|) pour un DFA (plus la déterminisation pour un NFA).
        """
        dfa = self.to_dfa()
        return dfa.useful_states() <= frozenset(dfa.final_states)

    def largest_prefix_closed_sublanguage(self):
        """Plus grand sous-langage préfixe clos : ``{w ∈ L | Pref(w) ⊆ L}``.

        Sur un DFA, un mot appartient à ce sous-langage si et seulement si le
        chemin qu'il emprunte ne passe que par des états finaux. On supprime
        donc les états non finaux (et les transitions qui y mènent). Si l'état
        initial n'est pas final, le résultat est le langage vide.

        Returns
        -------
        ExtendedDFA (partiel).

        Complexity
        ----------
        O(|Q| + |E|) pour un DFA (plus la déterminisation pour un NFA).
        """
        dfa = self.to_dfa()
        if dfa.initial_state not in dfa.final_states:
            return _build.build_dfa({dfa.initial_state}, dfa.input_symbols, [],
                                    dfa.initial_state, set())
        return dfa.induced_subautomaton(dfa.final_states).trim()
