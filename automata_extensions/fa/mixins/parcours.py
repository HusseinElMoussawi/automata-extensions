"""Parcours de graphe sur les automates finis (algorithmes 1, 2, 10, 11, 12, 17, 18).

Un automate fini est vu ici comme un **graphe orienté étiqueté** : les sommets
sont les états, les arcs sont les transitions. Toutes les méthodes de ce mixin
ne dépendent que de ``states``, ``initial_state`` et ``iter_transitions()`` :
elles fonctionnent donc indifféremment sur ``ExtendedDFA``, ``ExtendedNFA`` et
``ExtendedGNFA``.

Convention : les successeurs d'un état sont toujours visités dans un ordre
déterministe (tri par :func:`state_sort_key`), pour que les parcours soient
reproductibles d'une exécution à l'autre.
"""

from __future__ import annotations

from collections import deque
from typing import Any, Dict, FrozenSet, List, Optional, Set, Tuple

from automata_extensions._utils import sorted_states

Edge = Tuple[Any, str, Any]


class ParcoursMixin:
    """Parcours en profondeur/largeur, composantes fortement connexes, cycles."""

    __slots__ = ()

    # ------------------------------------------------------------------
    # Représentation commune : liste d'arcs
    # ------------------------------------------------------------------
    def edges(self) -> List[Edge]:
        """Retourne la liste des transitions sous la forme ``(p, a, q)``.

        ``a`` vaut ``''`` pour une transition ε. Pour un GNFA, ``a`` est
        l'expression rationnelle qui étiquette l'arc.

        Returns
        -------
        list of tuple
            Arcs triés de manière déterministe.

        Complexity
        ----------
        O(|E| log |E|) (tri).

        Examples
        --------
        >>> dfa.edges()   # doctest: +SKIP
        [('q0', 'a', 'q1'), ('q1', 'b', 'q0')]
        """
        result = [(p, a, q) for (p, q, a) in self.iter_transitions()]
        from automata_extensions._utils import state_sort_key

        return sorted(
            result,
            key=lambda e: (state_sort_key(e[0]), str(e[1]), state_sort_key(e[2])),
        )

    def _successor_map(self) -> Dict[Any, List[Any]]:
        """Dictionnaire état -> liste triée (sans doublon) des successeurs."""
        succ: Dict[Any, Set[Any]] = {q: set() for q in self.states}
        for p, _a, q in self.edges():
            succ[p].add(q)
        return {p: sorted_states(qs) for p, qs in succ.items()}

    def _predecessor_map(self) -> Dict[Any, List[Any]]:
        """Dictionnaire état -> liste triée des prédécesseurs directs."""
        pred: Dict[Any, Set[Any]] = {q: set() for q in self.states}
        for p, _a, q in self.edges():
            pred[q].add(p)
        return {q: sorted_states(ps) for q, ps in pred.items()}

    def _check_state(self, state: Any) -> None:
        if state not in self.states:
            raise ValueError(f"{state!r} n'est pas un état de l'automate")

    # ------------------------------------------------------------------
    # 1. Parcours en profondeur (DFS)
    # ------------------------------------------------------------------
    def dfs_recursive(self, start: Optional[Any] = None) -> List[Any]:
        """Parcours en profondeur **récursif** depuis ``start``.

        Parameters
        ----------
        start : état, optional
            État de départ (par défaut l'état initial).

        Returns
        -------
        list
            États dans l'ordre de première visite (ordre préfixe).

        Complexity
        ----------
        O(|Q| + |E|). Profondeur de récursion au plus |Q|.

        Examples
        --------
        >>> dfa.dfs_recursive()   # doctest: +SKIP
        ['q0', 'q1', 'q2']
        """
        start = self.initial_state if start is None else start
        self._check_state(start)
        succ = self._successor_map()
        visited: Set[Any] = set()
        order: List[Any] = []

        def visit(q: Any) -> None:
            visited.add(q)
            order.append(q)
            for r in succ[q]:
                if r not in visited:
                    visit(r)

        visit(start)
        return order

    def dfs_iterative(self, start: Optional[Any] = None) -> List[Any]:
        """Parcours en profondeur **itératif** (avec une pile explicite).

        Produit le même ordre de visite que :meth:`dfs_recursive` : les
        successeurs sont empilés en ordre inverse pour que le plus petit soit
        dépilé en premier.

        Complexity
        ----------
        O(|Q| + |E|).
        """
        start = self.initial_state if start is None else start
        self._check_state(start)
        succ = self._successor_map()
        visited: Set[Any] = set()
        order: List[Any] = []
        stack = [start]
        while stack:
            q = stack.pop()
            if q in visited:
                continue
            visited.add(q)
            order.append(q)
            for r in reversed(succ[q]):
                if r not in visited:
                    stack.append(r)
        return order

    def dfs(self, start: Optional[Any] = None, recursive: bool = False) -> List[Any]:
        """Parcours en profondeur (itératif par défaut, récursif si demandé)."""
        if recursive:
            return self.dfs_recursive(start)
        return self.dfs_iterative(start)

    # ------------------------------------------------------------------
    # 2. Parcours en largeur (BFS)
    # ------------------------------------------------------------------
    def bfs(self, start: Optional[Any] = None) -> List[Any]:
        """Parcours en largeur depuis ``start`` (par défaut l'état initial).

        Returns
        -------
        list
            États dans l'ordre de découverte (niveau par niveau).

        Complexity
        ----------
        O(|Q| + |E|).
        """
        return [q for level in self.bfs_levels(start) for q in level]

    def bfs_levels(self, start: Optional[Any] = None) -> List[List[Any]]:
        """Parcours en largeur, résultat découpé par niveaux.

        Le niveau ``k`` contient les états dont la distance (en nombre de
        transitions) depuis ``start`` vaut exactement ``k``.

        Complexity
        ----------
        O(|Q| + |E|).

        Examples
        --------
        >>> dfa.bfs_levels()   # doctest: +SKIP
        [['q0'], ['q1', 'q2'], ['q3']]
        """
        start = self.initial_state if start is None else start
        self._check_state(start)
        succ = self._successor_map()
        visited = {start}
        levels: List[List[Any]] = []
        frontier = [start]
        while frontier:
            levels.append(frontier)
            nxt: List[Any] = []
            for q in frontier:
                for r in succ[q]:
                    if r not in visited:
                        visited.add(r)
                        nxt.append(r)
            frontier = nxt
        return levels

    def shortest_paths(self, start: Optional[Any] = None) -> Dict[Any, str]:
        """Pour chaque état atteignable, un plus court mot qui y mène (BFS).

        Les transitions ε ne comptent pas dans la longueur du mot mais comptent
        comme un pas de parcours.

        Complexity
        ----------
        O(|Q| + |E|) opérations sur les mots.
        """
        start = self.initial_state if start is None else start
        self._check_state(start)
        out: Dict[Any, List[Tuple[str, Any]]] = {q: [] for q in self.states}
        for p, a, q in self.edges():
            out[p].append((a, q))
        words = {start: ""}
        queue = deque([start])
        while queue:
            p = queue.popleft()
            for a, q in out[p]:
                if q not in words:
                    words[q] = words[p] + a
                    queue.append(q)
        return words

    # ------------------------------------------------------------------
    # 17-18. Atteignables / prédécesseurs
    # ------------------------------------------------------------------
    def reachable_from(self, state: Any) -> FrozenSet[Any]:
        """Ensemble des états atteignables depuis ``state`` (``state`` inclus).

        Complexity
        ----------
        O(|Q| + |E|).

        Examples
        --------
        >>> dfa.reachable_from('q1')   # doctest: +SKIP
        frozenset({'q1', 'q2'})
        """
        return frozenset(self.bfs(state))

    def successors_of(self, state: Any) -> FrozenSet[Any]:
        """Successeurs **directs** de ``state`` (une seule transition)."""
        self._check_state(state)
        return frozenset(self._successor_map()[state])

    def predecessors_of(self, state: Any, transitive: bool = False) -> FrozenSet[Any]:
        """Prédécesseurs de ``state`` (parcours inverse des transitions).

        Parameters
        ----------
        state : état
        transitive : bool, default False
            ``False`` : prédécesseurs directs (états ``p`` tels qu'il existe une
            transition ``p -> state``).
            ``True`` : tous les états depuis lesquels ``state`` est atteignable
            (``state`` lui-même inclus).

        Complexity
        ----------
        O(|Q| + |E|).
        """
        self._check_state(state)
        pred = self._predecessor_map()
        if not transitive:
            return frozenset(pred[state])
        seen = {state}
        stack = [state]
        while stack:
            q = stack.pop()
            for p in pred[q]:
                if p not in seen:
                    seen.add(p)
                    stack.append(p)
        return frozenset(seen)

    # ------------------------------------------------------------------
    # 10. Composantes fortement connexes (Tarjan)
    # ------------------------------------------------------------------
    def strongly_connected_components(self) -> List[FrozenSet[Any]]:
        """Composantes fortement connexes (algorithme de Tarjan).

        Deux états sont dans la même composante si chacun est atteignable
        depuis l'autre. Les composantes sont renvoyées dans l'ordre où Tarjan
        les termine, c'est-à-dire en **ordre topologique inverse** du graphe
        des composantes.

        Returns
        -------
        list of frozenset

        Complexity
        ----------
        O(|Q| + |E|). Implémentation itérative (pas de limite de récursion).

        Examples
        --------
        >>> dfa.strongly_connected_components()   # doctest: +SKIP
        [frozenset({'q2'}), frozenset({'q0', 'q1'})]
        """
        succ = self._successor_map()
        index: Dict[Any, int] = {}
        low: Dict[Any, int] = {}
        on_stack: Set[Any] = set()
        stack: List[Any] = []
        components: List[FrozenSet[Any]] = []
        counter = 0

        for root in sorted_states(self.states):
            if root in index:
                continue
            # pile d'appels simulée : (état, itérateur sur ses successeurs)
            work = [(root, iter(succ[root]))]
            index[root] = low[root] = counter
            counter += 1
            stack.append(root)
            on_stack.add(root)
            while work:
                q, it = work[-1]
                advanced = False
                for r in it:
                    if r not in index:
                        index[r] = low[r] = counter
                        counter += 1
                        stack.append(r)
                        on_stack.add(r)
                        work.append((r, iter(succ[r])))
                        advanced = True
                        break
                    if r in on_stack:
                        low[q] = min(low[q], index[r])
                if advanced:
                    continue
                work.pop()
                if work:
                    parent = work[-1][0]
                    low[parent] = min(low[parent], low[q])
                if low[q] == index[q]:
                    comp = set()
                    while True:
                        r = stack.pop()
                        on_stack.discard(r)
                        comp.add(r)
                        if r == q:
                            break
                    components.append(frozenset(comp))
        return components

    # ------------------------------------------------------------------
    # 11-12. Détection de cycles
    # ------------------------------------------------------------------
    def _has_cycle_among(self, roots: List[Any], allowed: Optional[Set[Any]] = None) -> bool:
        """DFS tricolore : vrai si un arc arrière est rencontré."""
        succ = self._successor_map()
        allowed = set(self.states) if allowed is None else allowed
        WHITE, GRAY, BLACK = 0, 1, 2
        color = {q: WHITE for q in allowed}
        for root in roots:
            if root not in allowed or color[root] != WHITE:
                continue
            color[root] = GRAY
            work = [(root, iter(succ[root]))]
            while work:
                q, it = work[-1]
                for r in it:
                    if r not in allowed:
                        continue
                    if color[r] == GRAY:  # arc arrière -> cycle
                        return True
                    if color[r] == WHITE:
                        color[r] = GRAY
                        work.append((r, iter(succ[r])))
                        break
                else:
                    color[q] = BLACK
                    work.pop()
        return False

    def has_cycle(self) -> bool:
        """Vrai si le graphe de l'automate contient au moins un cycle.

        Méthode : parcours en profondeur avec trois couleurs (blanc = non
        visité, gris = en cours, noir = terminé). Un arc vers un état **gris**
        est un arc arrière, donc ferme un cycle. Une boucle ``q -> q`` est un
        cycle.

        Complexity
        ----------
        O(|Q| + |E|).
        """
        return self._has_cycle_among(sorted_states(self.states))

    def has_cycle_from(self, state: Any) -> bool:
        """Vrai s'il existe un cycle atteignable depuis ``state``.

        Le DFS est restreint au sous-graphe des états atteignables depuis
        ``state``.

        Complexity
        ----------
        O(|Q| + |E|).
        """
        reach = set(self.reachable_from(state))
        return self._has_cycle_among([state], reach)
