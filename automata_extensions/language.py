"""Interface ``Language`` : manipuler des langages plutôt que des automates.

Section 2.4 de l'énoncé : « Le reste de la bibliothèque ne manipulerait alors
plus des DFA mais des langages, les automates n'étant qu'une représentation
particulière. » Un :class:`Language` est un langage rationnel ; il est stocké
sous la forme canonique de son **DFA minimal complet**, si bien que l'égalité
de deux langages se teste sans ambiguïté.

Examples
--------
>>> L1 = Language.from_regex("a*b")
>>> L2 = Language.from_regex("ab*")
>>> (L1 | L2).accepts("abbb")
True
>>> (L1 & L2) == Language.from_regex("ab")
True
"""

from __future__ import annotations

from typing import Iterable, List, Optional

from automata_extensions.fa import _build


class Language:
    """Langage rationnel (représenté par son DFA minimal complet)."""

    __slots__ = ("_dfa",)

    def __init__(self, automaton) -> None:
        object.__setattr__(self, "_dfa", automaton.minimize().relabel())

    def __setattr__(self, name, value):
        raise AttributeError("Language est immuable")

    # ------------------------------------------------------------------
    # Constructeurs
    # ------------------------------------------------------------------
    @classmethod
    def from_automaton(cls, automaton) -> "Language":
        """Langage reconnu par un automate fini étendu (DFA ou NFA)."""
        return cls(automaton)

    @classmethod
    def from_regex(cls, expression, alphabet: Optional[Iterable[str]] = None) -> "Language":
        """Langage dénoté par une expression rationnelle (``str`` ou ``Regex``)."""
        from automata_extensions.regex import Regex

        return cls(Regex(expression).to_dfa(alphabet=alphabet))

    @classmethod
    def from_grammar(cls, grammar) -> "Language":
        """Langage engendré par une grammaire **régulière**."""
        if not grammar.is_regular():
            raise ValueError("seules les grammaires régulières définissent un langage rationnel")
        from automata_extensions.grammar import RegularGrammar

        g = RegularGrammar(grammar.nonterminals, grammar.terminals, grammar.rules, grammar.start)
        return cls(g.to_nfa())

    @classmethod
    def from_words(cls, words: Iterable[str], alphabet: Optional[Iterable[str]] = None
                   ) -> "Language":
        """Langage fini donné par la liste de ses mots (automate des préfixes)."""
        words = set(words)
        sigma = set(alphabet or ()) | {c for w in words for c in w}
        prefixes = {w[:i] for w in words for i in range(len(w) + 1)}
        edges = [(p[:-1], p[-1], p) for p in prefixes if p]
        return cls(_build.build_dfa(prefixes, sigma, edges, "", words))

    @classmethod
    def empty(cls, alphabet: Iterable[str]) -> "Language":
        """Langage vide ∅ sur l'alphabet donné."""
        return cls(_build.build_dfa({0}, set(alphabet), [], 0, set()))

    @classmethod
    def universal(cls, alphabet: Iterable[str]) -> "Language":
        """Langage universel Σ*."""
        alphabet = set(alphabet)
        return cls(_build.build_dfa({0}, alphabet, [(0, a, 0) for a in alphabet], 0, {0}))

    # ------------------------------------------------------------------
    # Accès
    # ------------------------------------------------------------------
    @property
    def alphabet(self) -> frozenset:
        """Alphabet Σ."""
        return frozenset(self._dfa.input_symbols)

    def accepts(self, word: str) -> bool:
        """Vrai si ``word`` ∈ L."""
        return all(c in self.alphabet for c in word) and self._dfa.accepts(word)

    contains = accepts

    def __contains__(self, word: str) -> bool:
        return self.accepts(word)

    def enumerate(self, max_length: int) -> List[str]:
        """Mots de longueur ≤ ``max_length``, par longueur puis ordre
        alphabétique.

        Complexity
        ----------
        O(nombre de mots produits · |Q|).
        """
        dfa = self._dfa
        words: List[str] = []
        layer = {("", dfa.initial_state)}
        useful = dfa.coaccessible_states()
        for _ in range(max_length + 1):
            words += [w for w, q in layer if q in dfa.final_states]
            layer = {(w + a, dfa.transitions[q][a]) for w, q in layer
                     for a in dfa.input_symbols if dfa.transitions[q][a] in useful}
        return sorted(set(words), key=lambda w: (len(w), w))

    def to_dfa(self):
        """DFA minimal complet (états q0, q1...)."""
        return self._dfa.copy()

    def to_nfa(self):
        """Le même automate, en ``ExtendedNFA``."""
        return self._dfa.to_nfa()

    def to_regex(self, method: str = "elimination"):
        """Expression rationnelle (voir ``ExtendedFA.to_regex``)."""
        return self._dfa.trim().to_regex(method)

    def to_cfg(self):
        """Grammaire (linéaire à droite) qui engendre le langage."""
        return self._dfa.trim().to_grammar()

    to_grammar = to_cfg

    def __repr__(self) -> str:
        return f"Language({str(self.to_regex())!r})"

    # ------------------------------------------------------------------
    # Opérations
    # ------------------------------------------------------------------
    def _other(self, other) -> "Language":
        if isinstance(other, Language):
            return other
        if isinstance(other, str):
            return Language.from_regex(other)
        return Language(other)

    def union(self, other) -> "Language":
        """L1 ∪ L2."""
        return Language(self._dfa.union(self._other(other)._dfa))

    def intersection(self, other) -> "Language":
        """L1 ∩ L2."""
        return Language(self._dfa.intersection(self._other(other)._dfa))

    def difference(self, other) -> "Language":
        """L1 \\ L2."""
        return Language(self._dfa.difference(self._other(other)._dfa))

    def complement(self) -> "Language":
        """Σ* \\ L."""
        return Language(self._dfa.complement())

    def concatenate(self, other) -> "Language":
        """L1 · L2."""
        return Language(self._dfa.concatenate(self._other(other)._dfa))

    def star(self) -> "Language":
        """L*."""
        return Language(self._dfa.kleene_star())

    def plus(self) -> "Language":
        """L+ = L·L*."""
        return Language(self._dfa.plus())

    def reverse(self) -> "Language":
        """Miroir L̃ = {w̃ | w ∈ L}."""
        return Language(self._dfa.reverse())

    def quotient_left(self, prefix) -> "Language":
        """u⁻¹L (``prefix`` mot ou langage)."""
        prefix = prefix if isinstance(prefix, str) else self._other(prefix)._dfa
        return Language(self._dfa.quotient_left(prefix))

    def quotient_right(self, suffix) -> "Language":
        """L u⁻¹ (``suffix`` mot ou langage)."""
        suffix = suffix if isinstance(suffix, str) else self._other(suffix)._dfa
        return Language(self._dfa.quotient_right(suffix))

    def shuffle(self, other) -> "Language":
        """Produit de mélange (shuffle) : entrelacements d'un mot de L1 et
        d'un mot de L2.

        Construction : produit des deux automates où, à chaque pas, **une
        seule** des deux composantes avance : ``(p, q) --a--> (p', q)`` si
        ``p --a--> p'`` et ``(p, q) --a--> (p, q')`` si ``q --a--> q'``.

        Complexity
        ----------
        O(|Q1| · |Q2| · |Σ|) pour la construction (plus la minimisation).
        """
        a = self._dfa.trim()
        b = self._other(other)._dfa.trim()
        states = {(p, q) for p in a.states for q in b.states}
        edges = [((p, q), s, (p2, q)) for p, s, p2 in a.edges() for q in b.states]
        edges += [((p, q), s, (p, q2)) for q, s, q2 in b.edges() for p in a.states]
        finals = {(p, q) for p in a.final_states for q in b.final_states}
        nfa = _build.build_nfa(states, self.alphabet | b.input_symbols, edges,
                               (a.initial_state, b.initial_state), finals)
        return Language(nfa)

    __or__ = union
    __and__ = intersection
    __sub__ = difference
    __invert__ = complement
    __add__ = concatenate

    # ------------------------------------------------------------------
    # Propriétés et comparaisons
    # ------------------------------------------------------------------
    def is_empty(self) -> bool:
        """L = ∅ ?"""
        return self._dfa.is_empty()

    def is_finite(self) -> bool:
        """L fini ?"""
        return self._dfa.is_finite()

    def is_universal(self) -> bool:
        """L = Σ* ?"""
        return self._dfa.is_universal()

    def cardinality(self) -> int:
        """Nombre de mots (``ValueError`` si le langage est infini)."""
        if not self.is_finite():
            raise ValueError("langage infini")
        trimmed = self._dfa.trim()
        count = {q: 1 if q in trimmed.final_states else 0 for q in trimmed.states}
        # programmation dynamique dans l'ordre topologique inverse (DAG)
        order = [next(iter(c)) for c in trimmed.strongly_connected_components()]
        for q in order:
            count[q] += sum(count[r] for p, _a, r in trimmed.edges() if p == q)
        return count[trimmed.initial_state]

    def __len__(self) -> int:
        return self.cardinality()

    def __eq__(self, other) -> bool:
        if not isinstance(other, Language):
            return NotImplemented
        return self._dfa.language_equals(other._dfa)

    def __hash__(self) -> int:
        return hash((self.alphabet, len(self._dfa.states)))

    def __le__(self, other: "Language") -> bool:
        return self._dfa.language_subset(other._dfa)

    def __lt__(self, other: "Language") -> bool:
        return self <= other and not self == other

    def issubset(self, other) -> bool:
        """L1 ⊆ L2 ?"""
        return self <= self._other(other)

    def isdisjoint(self, other) -> bool:
        """L1 ∩ L2 = ∅ ?"""
        return self._dfa.language_disjoint(self._other(other)._dfa)

    def _repr_mimebundle_(self, *args, **kwargs):
        return self._dfa._repr_mimebundle_(*args, **kwargs)
