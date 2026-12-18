"""Transformations d'automates et opérations rationnelles.

Algorithmes du cahier des charges couverts : 21, 22, 23, 35, 36, 37
(niveau 1) et 42 à 48, 50, 52 (niveau 2).

Principe général : **aucune méthode ne modifie** ``self`` ; chaque
transformation construit et retourne un nouvel automate, ce qui permet de
composer les appels :

>>> dfa.trim().complete().complement().minimize()   # doctest: +SKIP
"""

from __future__ import annotations

from collections import deque
from typing import Any, Callable, Dict, List, Optional, Set, Tuple

from automata_extensions._utils import fresh_state, sorted_states
from automata_extensions.fa import _build

Edge = Tuple[Any, str, Any]


def _tagger(a_states, b_states) -> Tuple[Callable[[Any], Any], Callable[[Any], Any]]:
    """Renommage pour une union disjointe : on garde les noms s'ils ne se
    chevauchent pas, sinon on préfixe par 1 / 2."""
    if not (set(a_states) & set(b_states)):
        return (lambda q: q), (lambda q: q)
    return (lambda q: (1, q)), (lambda q: (2, q))


class TransformationsMixin:
    """Complétion, complément, déterminisation, renversement, produit,
    opérations rationnelles, quotients, algorithme de Brzozowski."""

    __slots__ = ()

    # ------------------------------------------------------------------
    # Outils
    # ------------------------------------------------------------------
    def _same_kind(self, states, symbols, edges, initial, finals):
        """Construit un automate du même type que ``self`` (DFA ou NFA)."""
        build = _build.build_dfa if self._is_dfa() else _build.build_nfa
        return build(states, symbols, edges, initial, finals)

    def relabel(self, prefix: str = "q", start: int = 0):
        """Renomme les états en ``q0, q1, ...`` dans l'ordre d'un parcours en
        largeur depuis l'état initial (les états non accessibles viennent
        ensuite).

        Très utile après une déterminisation ou un produit, dont les états
        sont des ensembles ou des couples.

        Complexity
        ----------
        O(|Q| + |E|).
        """
        self._require_finite_automaton("relabel")
        order = self.bfs()
        order += [q for q in sorted_states(self.states) if q not in set(order)]
        names = {q: f"{prefix}{i + start}" for i, q in enumerate(order)}
        return self._same_kind(
            names.values(),
            self.input_symbols,
            [(names[p], a, names[q]) for p, a, q in self.edges()],
            names[self.initial_state],
            {names[q] for q in self.final_states},
        )

    def with_alphabet(self, symbols):
        """Même automate sur un alphabet élargi (``symbols`` ⊇ alphabet).

        Les nouveaux symboles n'ont aucune transition : un DFA devient donc
        partiel. Indispensable avant de combiner deux automates d'alphabets
        différents (piège n°4 de l'énoncé).
        """
        symbols = set(symbols) | set(self.input_symbols)
        return self._same_kind(self.states, symbols, self.edges(),
                               self.initial_state, self.final_states)

    # ------------------------------------------------------------------
    # 21. Complétion
    # ------------------------------------------------------------------
    def complete(self, sink: Optional[Any] = None):
        """Complétion : ajoute un état puits et les transitions manquantes.

        Pour chaque couple (état, symbole) sans transition, on ajoute une
        transition vers un nouvel état puits non final, qui boucle sur tous
        les symboles. Si l'automate est déjà complet, on retourne une copie.

        Parameters
        ----------
        sink : optional
            Nom de l'état puits (par défaut ``'puits'``, ou ``'puits_1'``...
            en cas de collision).

        Complexity
        ----------
        O(|Q| · |Σ| + |E|).
        """
        self._require_finite_automaton("complete")
        if self.is_complete():
            return self._same_kind(self.states, self.input_symbols, self.edges(),
                                   self.initial_state, self.final_states)
        sink = fresh_state(self.states) if sink is None else sink
        if sink in self.states:
            raise ValueError(f"l'état puits {sink!r} existe déjà")
        present = {(p, a) for p, a, _q in self.edges() if a != ""}
        edges = list(self.edges())
        for q in sorted_states(self.states):
            for a in sorted(self.input_symbols):
                if (q, a) not in present:
                    edges.append((q, a, sink))
        edges += [(sink, a, sink) for a in sorted(self.input_symbols)]
        return self._same_kind(set(self.states) | {sink}, self.input_symbols, edges,
                               self.initial_state, self.final_states)

    # ------------------------------------------------------------------
    # 35 / 52. Déterminisation (construction des sous-ensembles)
    # ------------------------------------------------------------------
    def determinize(self, include_empty: bool = False):
        """Déterminisation par la construction des sous-ensembles.

        Les états du DFA obtenu sont des ``frozenset`` d'états de l'automate
        de départ. On ne construit que les sous-ensembles **accessibles**,
        en partant de l'ε-fermeture de l'état initial ; les transitions ε sont
        prises en compte via les ε-fermetures.

        Parameters
        ----------
        include_empty : bool, default False
            Si vrai, l'ensemble vide ∅ est ajouté comme état puits (DFA
            complet). Sinon le DFA est partiel.

        Returns
        -------
        ExtendedDFA

        Complexity
        ----------
        O(2^|Q| · |Σ| · (|Q| + |E|)) dans le pire cas.

        References
        ----------
        Rabin & Scott (1959). Hopcroft, Motwani & Ullman, §2.3.5.
        """
        self._require_finite_automaton("determinize")
        delta = self._delta()
        start = self.epsilon_closure(self.initial_state)
        seen = {start}
        queue = deque([start])
        edges: List[Edge] = []
        symbols = sorted(self.input_symbols)
        while queue:
            current = queue.popleft()
            for a in symbols:
                target = self._step(current, a, delta)
                if not target and not include_empty:
                    continue
                edges.append((current, a, target))
                if target not in seen:
                    seen.add(target)
                    queue.append(target)
        finals = {s for s in seen if s & frozenset(self.final_states)}
        return _build.build_dfa(seen, self.input_symbols, edges, start, finals)

    # ------------------------------------------------------------------
    # 22. Complément
    # ------------------------------------------------------------------
    def complement(self, *, retain_names: bool = False, minify: bool = False):
        """Complément du langage : Σ* \\ L.

        Méthode : déterminiser (si besoin), **compléter**, puis échanger états
        finaux et non finaux. Oublier de compléter est l'erreur classique : un
        mot qui bloque l'automate partiel doit être accepté par le complément.

        Parameters
        ----------
        retain_names : bool
            Ignoré, présent pour rester compatible avec ``DFA.complement``
            d'automata-lib (utilisé par l'opérateur ``~``).
        minify : bool, default False
            Minimiser le résultat.

        Returns
        -------
        ExtendedDFA (complet)

        Complexity
        ----------
        O(|Q| · |Σ|) pour un DFA, exponentiel pour un NFA (déterminisation).
        """
        dfa = self.to_dfa().complete()
        result = _build.build_dfa(dfa.states, dfa.input_symbols, dfa.edges(),
                                  dfa.initial_state,
                                  set(dfa.states) - set(dfa.final_states))
        return result.minimize() if minify else result

    # ------------------------------------------------------------------
    # 37. Suppression des transitions ε
    # ------------------------------------------------------------------
    def remove_epsilon(self):
        """Supprime les transitions ε (propagation par ε-fermetures).

        Pour chaque état ``q`` et chaque symbole ``a`` :
        ``δ'(q, a) = ε-fermeture(δ(ε-fermeture(q), a))`` ; ``q`` devient final
        si son ε-fermeture contient un état final. Les états sont conservés.

        Returns
        -------
        ExtendedNFA sans transition ε (ou une copie si ``self`` est un DFA).

        Complexity
        ----------
        O(|Q| · |Σ| · (|Q| + |E|)).
        """
        self._require_finite_automaton("remove_epsilon")
        if self._is_dfa():
            return self.copy()
        delta = self._delta()
        edges: List[Edge] = []
        finals = set()
        for q in sorted_states(self.states):
            closure = self.epsilon_closure(q)
            if closure & frozenset(self.final_states):
                finals.add(q)
            for a in sorted(self.input_symbols):
                for r in sorted_states(self._step(closure, a, delta)):
                    edges.append((q, a, r))
        return _build.build_nfa(self.states, self.input_symbols, edges,
                                self.initial_state, finals)

    # ------------------------------------------------------------------
    # 36. Renversement (miroir)
    # ------------------------------------------------------------------
    def reverse(self):
        """Automate du langage miroir : inversion des transitions et échange
        des rôles initial / finaux.

        Comme un automate n'a qu'un état initial, s'il y a plusieurs états
        finaux on ajoute un nouvel état initial relié à chacun par ε.

        Returns
        -------
        ExtendedNFA

        Complexity
        ----------
        O(|Q| + |E|).
        """
        self._require_finite_automaton("reverse")
        edges = [(q, a, p) for p, a, q in self.edges()]
        finals = sorted_states(self.final_states)
        states = set(self.states)
        if len(finals) == 1:
            initial = finals[0]
        else:
            initial = fresh_state(states, "init")
            states.add(initial)
            edges += [(initial, "", f) for f in finals]
        return _build.build_nfa(states, self.input_symbols, edges, initial,
                                {self.initial_state})

    # ------------------------------------------------------------------
    # 23 / 42-44. Produit cartésien et opérations booléennes
    # ------------------------------------------------------------------
    def product(self, other, mode: str = "intersection"):
        """Produit cartésien de deux automates (construction paresseuse).

        Seuls les couples ``(p, q)`` **accessibles** depuis
        ``(p0, q0)`` sont construits. Les deux automates sont d'abord
        déterminisés et ramenés au même alphabet ; pour l'union et les
        différences ils sont aussi complétés (sinon un mot qui bloque un seul
        des deux automates serait perdu).

        Parameters
        ----------
        other : automate fini étendu
        mode : {'intersection', 'union', 'difference', 'symmetric_difference'}
            Règle de choix des états finaux ``(p, q)`` :
            ``p∈F1 et q∈F2`` / ``p∈F1 ou q∈F2`` / ``p∈F1 et q∉F2`` /
            ``p∈F1 xor q∈F2``.

        Returns
        -------
        ExtendedDFA dont les états sont des couples.

        Complexity
        ----------
        O(|Q1| · |Q2| · |Σ|) pour deux DFA.
        """
        rules = {
            "intersection": lambda x, y: x and y,
            "union": lambda x, y: x or y,
            "difference": lambda x, y: x and not y,
            "symmetric_difference": lambda x, y: x != y,
        }
        if mode not in rules:
            raise ValueError(f"mode inconnu : {mode!r}")
        sigma = set(self.input_symbols) | set(other.input_symbols)
        a_dfa = self.to_dfa().with_alphabet(sigma)
        b_dfa = other.to_dfa().with_alphabet(sigma)
        if mode != "intersection":
            a_dfa, b_dfa = a_dfa.complete(), b_dfa.complete()
        ta, tb = a_dfa.transitions, b_dfa.transitions
        start = (a_dfa.initial_state, b_dfa.initial_state)
        seen = {start}
        queue = deque([start])
        edges: List[Edge] = []
        while queue:
            p, q = queue.popleft()
            for a in sorted(sigma):
                if a not in ta[p] or a not in tb[q]:
                    continue
                target = (ta[p][a], tb[q][a])
                edges.append(((p, q), a, target))
                if target not in seen:
                    seen.add(target)
                    queue.append(target)
        rule = rules[mode]
        finals = {(p, q) for (p, q) in seen
                  if rule(p in a_dfa.final_states, q in b_dfa.final_states)}
        return _build.build_dfa(seen, sigma, edges, start, finals)

    def union(self, other, method: Optional[str] = None, **_library_kwargs):
        """Union de deux langages.

        Parameters
        ----------
        method : {'product', 'epsilon'}, optional
            ``'product'`` : produit cartésien complet, résultat DFA.
            ``'epsilon'`` : nouvel état initial relié par ε aux deux états
            initiaux, résultat ε-NFA.
            Par défaut : ``'product'`` si les deux automates sont des DFA,
            ``'epsilon'`` sinon.

        Complexity
        ----------
        Produit : O(|Q1|·|Q2|·|Σ|) ; ε : O(|Q1| + |Q2| + |E1| + |E2|).
        """
        if method is None:
            method = "product" if (self._is_dfa() and other._is_dfa()) else "epsilon"
        if method == "product":
            return self.product(other, "union")
        if method != "epsilon":
            raise ValueError(f"méthode inconnue : {method!r}")
        fa, fb = _tagger(self.states, other.states)
        states = {fa(q) for q in self.states} | {fb(q) for q in other.states}
        init = fresh_state(states, "init")
        edges = [(fa(p), a, fa(q)) for p, a, q in self.edges()]
        edges += [(fb(p), a, fb(q)) for p, a, q in other.edges()]
        edges += [(init, "", fa(self.initial_state)), (init, "", fb(other.initial_state))]
        finals = {fa(q) for q in self.final_states} | {fb(q) for q in other.final_states}
        return _build.build_nfa(states | {init},
                                set(self.input_symbols) | set(other.input_symbols),
                                edges, init, finals)

    def intersection(self, other, **_library_kwargs):
        """Intersection : produit cartésien, états finaux = couples de finaux.

        Complexity
        ----------
        O(|Q1| · |Q2| · |Σ|) (après déterminisation éventuelle).
        """
        return self.product(other, "intersection")

    def difference(self, other, **_library_kwargs):
        """Différence L1 \\ L2 = L1 ∩ complément(L2), par produit.

        Complexity
        ----------
        O(|Q1| · |Q2| · |Σ|).
        """
        return self.product(other, "difference")

    def symmetric_difference(self, other, **_library_kwargs):
        """Différence symétrique (L1 \\ L2) ∪ (L2 \\ L1), par produit."""
        return self.product(other, "symmetric_difference")

    # ------------------------------------------------------------------
    # 45-46. Concaténation, étoile de Kleene
    # ------------------------------------------------------------------
    def concatenate(self, other):
        """Concaténation L1·L2 : transitions ε des états finaux du premier
        automate vers l'état initial du second.

        Returns
        -------
        ExtendedNFA (avec ε-transitions).

        Complexity
        ----------
        O(|Q1| + |Q2| + |E1| + |E2|).
        """
        fa, fb = _tagger(self.states, other.states)
        states = {fa(q) for q in self.states} | {fb(q) for q in other.states}
        edges = [(fa(p), a, fa(q)) for p, a, q in self.edges()]
        edges += [(fb(p), a, fb(q)) for p, a, q in other.edges()]
        edges += [(fa(f), "", fb(other.initial_state)) for f in sorted_states(self.final_states)]
        return _build.build_nfa(states, set(self.input_symbols) | set(other.input_symbols),
                                edges, fa(self.initial_state),
                                {fb(q) for q in other.final_states})

    def kleene_star(self):
        """Étoile de Kleene L* : nouvel état initial **final** relié par ε à
        l'ancien état initial, et ε-transitions des états finaux vers
        l'ancien état initial.

        Le nouvel état initial garantit que ε est accepté sans ajouter de mots
        parasites (ce qui arriverait si l'on rendait simplement l'ancien état
        initial final).

        Returns
        -------
        ExtendedNFA

        Complexity
        ----------
        O(|Q| + |E|).
        """
        self._require_finite_automaton("kleene_star")
        init = fresh_state(self.states, "init")
        edges = list(self.edges()) + [(init, "", self.initial_state)]
        edges += [(f, "", self.initial_state) for f in sorted_states(self.final_states)]
        return _build.build_nfa(set(self.states) | {init}, self.input_symbols, edges,
                                init, set(self.final_states) | {init})

    def star(self):
        """Alias de :meth:`kleene_star`."""
        return self.kleene_star()

    def plus(self):
        """L+ = L·L* (au moins une itération)."""
        return self.concatenate(self.kleene_star())

    # ------------------------------------------------------------------
    # 47-48. Quotients
    # ------------------------------------------------------------------
    def _with_initial_set(self, starts, finals=None):
        """Même automate avec un ensemble d'états initiaux (via ε si besoin)."""
        finals = self.final_states if finals is None else finals
        starts = sorted_states(starts)
        if len(starts) == 1:
            return self._same_kind(self.states, self.input_symbols, self.edges(),
                                   starts[0], finals)
        init = fresh_state(self.states, "init")
        edges = list(self.edges()) + [(init, "", q) for q in starts]
        return _build.build_nfa(set(self.states) | {init}, self.input_symbols,
                                edges, init, finals)

    def quotient_left(self, prefix):
        """Quotient à gauche ``u⁻¹L = {v | uv ∈ L}`` (ou ``K⁻¹L`` pour un
        langage ``K`` donné par un automate).

        Pour un mot ``u`` : on calcule l'ensemble des états atteints après la
        lecture de ``u`` ; ils deviennent les nouveaux états initiaux.
        Pour un langage ``K`` : on explore le produit (automate × automate de
        K) et on garde les états atteints en même temps qu'un état final de K.

        Parameters
        ----------
        prefix : str ou automate fini étendu

        Returns
        -------
        Automate du même type si un seul état initial suffit, ExtendedNFA sinon.

        Complexity
        ----------
        Mot : O(|u| · (|Q| + |E|)). Langage : O(|Q1| · |Q2| · |Σ|).
        """
        self._require_finite_automaton("quotient_left")
        if isinstance(prefix, str):
            delta = self._delta()
            current = self.epsilon_closure(self.initial_state)
            for a in prefix:
                current = self._step(current, a, delta)
        else:
            current = set()
            k_dfa = prefix.to_dfa()
            a_nfa = self.to_nfa()
            delta = a_nfa._delta()
            start = (a_nfa.epsilon_closure(a_nfa.initial_state), k_dfa.initial_state)
            seen = {start}
            queue = deque([start])
            while queue:
                s, k = queue.popleft()
                if k in k_dfa.final_states:
                    current |= s
                for a in sorted(k_dfa.input_symbols):
                    if a not in k_dfa.transitions[k]:
                        continue
                    nxt = (a_nfa._step(s, a, delta), k_dfa.transitions[k][a])
                    if nxt[0] and nxt not in seen:
                        seen.add(nxt)
                        queue.append(nxt)
        if not current:
            init = self.initial_state
            return self._same_kind({init}, self.input_symbols, [], init, set())
        return self._with_initial_set(current)

    def quotient_right(self, suffix, method: str = "direct"):
        """Quotient à droite ``L u⁻¹ = {v | vu ∈ L}`` (ou ``L K⁻¹``).

        Construction duale du quotient à gauche : un état devient final si,
        depuis lui, on peut lire ``u`` (ou un mot de K) et arriver dans un état
        final. Avec ``method='reverse'`` on applique littéralement la dualité :
        ``(ũ⁻¹ L̃)~`` (miroir du quotient à gauche du miroir).

        Parameters
        ----------
        suffix : str ou automate fini étendu
        method : {'direct', 'reverse'}

        Complexity
        ----------
        Mot : O(|Q| · |u| · (|Q| + |E|)). Langage : O(|Q| · |Q1| · |Q2| · |Σ|).
        """
        self._require_finite_automaton("quotient_right")
        if method == "reverse":
            if isinstance(suffix, str):
                return self.reverse().quotient_left(suffix[::-1]).reverse()
            return self.reverse().quotient_left(suffix.reverse()).reverse()
        if method != "direct":
            raise ValueError(f"méthode inconnue : {method!r}")
        finals = set()
        for q in self.states:
            sub = self._same_kind(self.states, self.input_symbols, self.edges(), q,
                                  self.final_states)
            if isinstance(suffix, str):
                if sub.accepts(suffix):
                    finals.add(q)
            elif not sub.intersection(suffix).is_empty():
                finals.add(q)
        return self._same_kind(self.states, self.input_symbols, self.edges(),
                               self.initial_state, finals)

    # ------------------------------------------------------------------
    # 39 (préparation). ε-AFN normalisé
    # ------------------------------------------------------------------
    def normalized(self):
        """ε-AFN normalisé : un unique état initial sans transition entrante,
        un unique état final sans transition sortante.

        On ajoute un nouvel état initial ``i`` (ε vers l'ancien) et un nouvel
        état final ``f`` (ε depuis chaque ancien état final). C'est le point
        de départ de la méthode d'élimination des états.

        Returns
        -------
        ExtendedNFA

        Complexity
        ----------
        O(|Q| + |E|).
        """
        self._require_finite_automaton("normalized")
        i = fresh_state(self.states, "i")
        f = fresh_state(set(self.states) | {i}, "f")
        edges = list(self.edges()) + [(i, "", self.initial_state)]
        edges += [(q, "", f) for q in sorted_states(self.final_states)]
        return _build.build_nfa(set(self.states) | {i, f}, self.input_symbols,
                                edges, i, {f})

    # ------------------------------------------------------------------
    # 50. Automate de Brzozowski
    # ------------------------------------------------------------------
    def reverse_determinize(self):
        """Déterminisé (accessible) du miroir, **sans** état initial artificiel.

        On lit les transitions à l'envers et on part directement de
        l'ensemble des états finaux (ε-fermé dans l'automate renversé), au
        lieu d'ajouter un nouvel état initial relié par ε. C'est indispensable
        pour le théorème de Brzozowski : un état initial artificiel
        apparaîtrait dans le premier sous-ensemble et pourrait le distinguer
        à tort d'un autre.

        Returns
        -------
        ExtendedDFA (partiel) dont les états sont des ``frozenset``.

        Complexity
        ----------
        O(2^|Q| · |Σ| · (|Q| + |E|)) dans le pire cas.
        """
        self._require_finite_automaton("reverse_determinize")
        rdelta: Dict[Tuple[Any, str], Set[Any]] = {}
        for p, a, q in self.edges():
            rdelta.setdefault((q, a), set()).add(p)

        def closure(states):
            seen = set(states)
            stack = list(states)
            while stack:
                q = stack.pop()
                for r in rdelta.get((q, ""), ()):
                    if r not in seen:
                        seen.add(r)
                        stack.append(r)
            return frozenset(seen)

        start = closure(self.final_states)
        seen = {start}
        queue = deque([start])
        edges: List[Edge] = []
        while queue:
            current = queue.popleft()
            for a in sorted(self.input_symbols):
                target = closure({p for q in current for p in rdelta.get((q, a), ())})
                if not target:
                    continue
                edges.append((current, a, target))
                if target not in seen:
                    seen.add(target)
                    queue.append(target)
        finals = {s for s in seen if self.initial_state in s}
        return _build.build_dfa(seen, self.input_symbols, edges, start, finals)

    def brzozowski(self):
        """Minimisation de Brzozowski : ``det(rev(det(rev(A))))``.

        Théorème (Brzozowski, 1962) : si ``B`` est un DFA accessible, le
        déterminisé accessible de son miroir est un DFA minimal. En
        appliquant deux fois « miroir puis déterminisation »
        (:meth:`reverse_determinize`), on obtient le DFA minimal de L.

        Returns
        -------
        ExtendedDFA minimal **partiel** (sans état puits, tous ses états sont
        utiles), états renommés q0, q1...

        Complexity
        ----------
        Exponentielle dans le pire cas (deux déterminisations), souvent
        efficace en pratique.
        """
        return self.reverse_determinize().reverse_determinize().relabel()
