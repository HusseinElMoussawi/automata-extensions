"""Grammaires formelles (hiérarchie de Chomsky) — algorithmes 55 et 56.

Classes :

* :class:`Grammar` (= :class:`UnrestrictedGrammar`, type 0) : règles
  ``α → β`` quelconques (α non vide) ;
* :class:`ContextSensitiveGrammar` (type 1) : ``|α| ≤ |β|`` (sauf ``S → ε``) ;
* :class:`ContextFreeGrammar` (type 2, algébrique) : ``A → β`` ;
* :class:`RegularGrammar` (type 3) : linéaire à droite (``A → wB | w``) ou
  à gauche (``A → Bw | w``), ``w`` mot de terminaux.

Représentation : un symbole est une chaîne (``'S'``, ``'a'``, ``'A1'``...),
une règle est un couple ``(lhs, rhs)`` de tuples de symboles ; ``rhs == ()``
représente ε.

Écriture rapide avec :meth:`Grammar.from_string` ::

    S -> aSb | ε

Les non-terminaux sont les symboles commençant par une **majuscule**
(éventuellement suivie de chiffres, ``_`` ou ``'``) ; les autres caractères
sont des terminaux (un caractère = un symbole). Si une partie droite contient
des espaces, elle est découpée sur les espaces.
"""

from __future__ import annotations

import itertools
from collections import deque
from typing import Dict, FrozenSet, Iterable, List, Optional, Set, Tuple

from automata_extensions._utils import fresh_state
from automata_extensions.grammar.parse_tree import EPS_LEAF, Leaf, Node, ParseTree

Symbol = str
Form = Tuple[Symbol, ...]
Rule = Tuple[Form, Form]
EPSILONS = {"ε", "eps", "epsilon", ""}


def tokenize(text: str) -> Form:
    """Découpe un membre de règle en symboles.

    >>> tokenize("aSb")
    ('a', 'S', 'b')
    >>> tokenize("A1 b A'")
    ('A1', 'b', "A'")
    """
    text = text.strip()
    if text in EPSILONS:
        return ()
    if " " in text:
        return tuple(t for t in text.split() if t not in EPSILONS)
    out: List[str] = []
    i = 0
    while i < len(text):
        c = text[i]
        if c.isupper():
            j = i + 1
            while j < len(text) and (text[j].isdigit() or text[j] in "_'"):
                j += 1
            out.append(text[i:j])
            i = j
        else:
            if c not in EPSILONS:
                out.append(c)
            i += 1
    return tuple(out)


def _fmt(form: Form) -> str:
    if not form:
        return "ε"
    sep = " " if any(len(s) > 1 for s in form) else ""
    return sep.join(form)


class Grammar:
    """Grammaire générale (type 0).

    Parameters
    ----------
    nonterminals : iterable of str
    terminals : iterable of str
    rules : dict ou iterable
        ``{lhs: [rhs, ...]}`` (``lhs``/``rhs`` en chaînes ou tuples) ou liste
        de couples ``(lhs, rhs)``.
    start : str
        Axiome.

    Examples
    --------
    >>> g = Grammar.from_string("S -> aSb | ε")
    >>> print(g)
    S → aSb | ε
    """

    def __init__(self, nonterminals: Iterable[Symbol], terminals: Iterable[Symbol],
                 rules, start: Symbol) -> None:
        self.nonterminals: FrozenSet[Symbol] = frozenset(nonterminals)
        self.terminals: FrozenSet[Symbol] = frozenset(terminals)
        self.start: Symbol = start
        parsed: List[Rule] = []
        items = rules.items() if isinstance(rules, dict) else [(lhs_, [r]) for lhs_, r in rules]
        for lhs, rhss in items:
            if isinstance(rhss, (str, tuple)):
                rhss = [rhss]
            lhs_t = tokenize(lhs) if isinstance(lhs, str) else tuple(lhs)
            for rhs in rhss:
                rhs_t = tokenize(rhs) if isinstance(rhs, str) else tuple(rhs)
                if (lhs_t, rhs_t) not in parsed:
                    parsed.append((lhs_t, rhs_t))
        self.rules: Tuple[Rule, ...] = tuple(parsed)
        self.validate()

    # ------------------------------------------------------------------
    @classmethod
    def from_string(cls, text: str, start: Optional[Symbol] = None,
                    terminals: Optional[Iterable[Symbol]] = None):
        """Construit une grammaire à partir de lignes ``A -> α | β``.

        ``->`` ou ``→`` sont acceptés. L'axiome est le membre gauche de la
        première règle (sauf si ``start`` est donné).
        """
        rules: List[Rule] = []
        for line in text.strip().splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            sep = "→" if "→" in line else "->"
            if sep not in line:
                raise ValueError(f"règle sans flèche : {line!r}")
            lhs, rhs = line.split(sep, 1)
            lhs_t = tokenize(lhs)
            for alt in rhs.split("|"):
                rules.append((lhs_t, tokenize(alt)))
        symbols = {s for lhs_, r in rules for s in lhs_ + r}
        nts = {s for s in symbols if s[0].isupper()}
        terms = set(terminals) if terminals is not None else symbols - nts
        if start is None:
            start = rules[0][0][0]
        grouped: Dict[Form, List[Form]] = {}
        for lhs_, r in rules:
            grouped.setdefault(lhs_, []).append(r)
        return cls(nts, terms, grouped, start)

    def validate(self) -> None:
        """Vérifie la cohérence (symboles connus, axiome non-terminal)."""
        if self.start not in self.nonterminals:
            raise ValueError(f"l'axiome {self.start!r} n'est pas un non-terminal")
        if self.nonterminals & self.terminals:
            raise ValueError("terminaux et non-terminaux doivent être disjoints")
        known = self.nonterminals | self.terminals
        for lhs, rhs in self.rules:
            if not lhs:
                raise ValueError("membre gauche vide")
            for s in lhs + rhs:
                if s not in known:
                    raise ValueError(f"symbole inconnu {s!r}")
            if not any(s in self.nonterminals for s in lhs):
                raise ValueError(f"le membre gauche {_fmt(lhs)} ne contient pas de non-terminal")

    # ------------------------------------------------------------------
    def productions(self, lhs) -> List[Form]:
        """Parties droites des règles de membre gauche ``lhs``."""
        lhs = (lhs,) if isinstance(lhs, str) and lhs in self.nonterminals else \
            (tokenize(lhs) if isinstance(lhs, str) else tuple(lhs))
        return [r for lhs_, r in self.rules if lhs_ == lhs]

    def __str__(self) -> str:
        grouped: Dict[Form, List[Form]] = {}
        for lhs_, r in self.rules:
            grouped.setdefault(lhs_, []).append(r)
        order = sorted(grouped, key=lambda lhs_: (lhs_ != (self.start,), _fmt(lhs_)))
        return "\n".join(f"{_fmt(lhs_)} → " + " | ".join(_fmt(r) for r in grouped[lhs_])
                         for lhs_ in order)

    def __repr__(self) -> str:
        return f"{type(self).__name__}(\n{self}\n)"

    def __eq__(self, other) -> bool:
        return (isinstance(other, Grammar) and self.start == other.start
                and set(self.rules) == set(other.rules)
                and self.nonterminals == other.nonterminals
                and self.terminals == other.terminals)

    def __hash__(self) -> int:
        return hash((self.start, frozenset(self.rules)))

    # ------------------------------------------------------------------
    # Classification de Chomsky
    # ------------------------------------------------------------------
    def _is_nt(self, s: Symbol) -> bool:
        return s in self.nonterminals

    def is_context_free(self) -> bool:
        """Type 2 : tous les membres gauches sont un unique non-terminal."""
        return all(len(lhs_) == 1 and self._is_nt(lhs_[0]) for lhs_, _ in self.rules)

    def is_right_linear(self) -> bool:
        """Linéaire à droite : ``A → wB`` ou ``A → w`` (w ∈ T*)."""
        return self.is_context_free() and all(
            all(not self._is_nt(s) for s in r[:-1]) for _, r in self.rules)

    def is_left_linear(self) -> bool:
        """Linéaire à gauche : ``A → Bw`` ou ``A → w`` (w ∈ T*)."""
        return self.is_context_free() and all(
            all(not self._is_nt(s) for s in r[1:]) for _, r in self.rules)

    def is_regular(self) -> bool:
        """Type 3 : linéaire à droite **ou** linéaire à gauche."""
        return self.is_right_linear() or self.is_left_linear()

    def is_context_sensitive(self) -> bool:
        """Type 1 : règles non contractantes ``|α| ≤ |β|`` ; seule ``S → ε``
        est permise, à condition que ``S`` n'apparaisse dans aucun membre
        droit."""
        start_in_rhs = any(self.start in r for _, r in self.rules)
        for lhs_, r in self.rules:
            if not r:
                if lhs_ != (self.start,) or start_in_rhs:
                    return False
            elif len(lhs_) > len(r):
                return False
        return True

    def chomsky_type(self) -> int:
        """Type le plus restrictif de la hiérarchie de Chomsky (3, 2, 1 ou 0)."""
        if self.is_regular():
            return 3
        if self.is_context_free():
            return 2
        if self.is_context_sensitive():
            return 1
        return 0

    # ------------------------------------------------------------------
    # Dérivations
    # ------------------------------------------------------------------
    def _as_form(self, form) -> Form:
        if isinstance(form, str):
            return tokenize(form)
        return tuple(form)

    def derive(self, form) -> List[Form]:
        """Toutes les dérivations **en un pas** d'un proto-mot.

        On applique chaque règle ``α → β`` à chaque occurrence de ``α``.

        Complexity
        ----------
        O(|règles| · |form|²).

        Examples
        --------
        >>> g = Grammar.from_string("S -> aSb | ε")
        >>> g.derive("aSb")
        [('a', 'a', 'S', 'b', 'b'), ('a', 'b')]
        """
        form = self._as_form(form)
        result: List[Form] = []
        for lhs, rhs in self.rules:
            k = len(lhs)
            for i in range(len(form) - k + 1):
                if form[i:i + k] == lhs:
                    new = form[:i] + rhs + form[i + k:]
                    if new not in result:
                        result.append(new)
        return result

    def generate(self, max_length: int, max_forms: int = 200_000) -> List[str]:
        """Mots du langage de longueur ≤ ``max_length`` (semi-algorithme).

        Parcours en largeur des proto-mots à partir de l'axiome ; on élague
        les proto-mots contenant plus de ``max_length`` terminaux ou trop
        longs (``2·max_length + 3`` symboles). Résultat exact pour les
        grammaires non contractantes ; pour les autres grammaires de type 0
        c'est une approximation par en dessous. ``ContextFreeGrammar``
        redéfinit cette méthode par un calcul exact.

        Returns
        -------
        list of str, triée par longueur puis ordre alphabétique.
        """
        bound = 2 * max_length + 3
        start = (self.start,)
        seen = {start}
        queue = deque([start])
        words: Set[str] = set()
        while queue and len(seen) < max_forms:
            form = queue.popleft()
            for new in self.derive(form):
                if new in seen:
                    continue
                n_term = sum(1 for s in new if not self._is_nt(s))
                if n_term > max_length or len(new) > bound:
                    continue
                seen.add(new)
                if n_term == len(new):
                    words.add("".join(new))
                else:
                    queue.append(new)
        return sorted(words, key=lambda w: (len(w), w))


UnrestrictedGrammar = Grammar


class ContextSensitiveGrammar(Grammar):
    """Grammaire contextuelle (type 1)."""

    def validate(self) -> None:
        super().validate()
        if not self.is_context_sensitive():
            raise ValueError("règle contractante : ce n'est pas une grammaire contextuelle")


class ContextFreeGrammar(Grammar):
    """Grammaire algébrique (hors contexte, type 2).

    Examples
    --------
    >>> g = ContextFreeGrammar.from_string("S -> aSb | ε")
    >>> g.accepts("aabb"), g.accepts("aab")
    (True, False)
    >>> print(g.parse("ab"))
    S(a S(ε) b)
    """

    def validate(self) -> None:
        super().validate()
        if not self.is_context_free():
            raise ValueError("un membre gauche n'est pas un non-terminal seul")

    def productions(self, lhs) -> List[Form]:
        return [r for lhs_, r in self.rules if lhs_ == (lhs,)]

    def _rules_by_lhs(self) -> Dict[Symbol, List[Form]]:
        out: Dict[Symbol, List[Form]] = {a: [] for a in self.nonterminals}
        for (a,), r in self.rules:
            out[a].append(r)
        return out

    # ------------------------------------------------------------------
    # Symboles utiles
    # ------------------------------------------------------------------
    def nullable_nonterminals(self) -> FrozenSet[Symbol]:
        """Non-terminaux qui dérivent ε (point fixe).

        Complexity
        ----------
        O(|N| · |G|).
        """
        nullable: Set[Symbol] = set()
        changed = True
        while changed:
            changed = False
            for (a,), r in self.rules:
                if a not in nullable and all(s in nullable for s in r):
                    nullable.add(a)
                    changed = True
        return frozenset(nullable)

    def productive_nonterminals(self) -> FrozenSet[Symbol]:
        """Non-terminaux qui dérivent au moins un mot de terminaux."""
        prod: Set[Symbol] = set()
        changed = True
        while changed:
            changed = False
            for (a,), r in self.rules:
                if a not in prod and all(s in prod or s in self.terminals for s in r):
                    prod.add(a)
                    changed = True
        return frozenset(prod)

    def accessible_nonterminals(self) -> FrozenSet[Symbol]:
        """Non-terminaux qui apparaissent dans un proto-mot dérivé de l'axiome."""
        rules = self._rules_by_lhs()
        seen = {self.start}
        stack = [self.start]
        while stack:
            a = stack.pop()
            for r in rules[a]:
                for s in r:
                    if s in self.nonterminals and s not in seen:
                        seen.add(s)
                        stack.append(s)
        return frozenset(seen)

    def reduce(self) -> "ContextFreeGrammar":
        """Grammaire réduite : suppression des symboles improductifs puis
        inaccessibles (dans cet ordre, qui est le bon).

        Complexity
        ----------
        O(|N| · |G|).
        """
        prod = self.productive_nonterminals()
        if self.start not in prod:
            return type(self)({self.start}, self.terminals, {}, self.start)
        rules = [((a,), r) for (a,), r in self.rules
                 if a in prod and all(s in prod or s in self.terminals for s in r)]
        tmp = ContextFreeGrammar(prod | {self.start}, self.terminals, rules, self.start)
        acc = tmp.accessible_nonterminals()
        rules = [((a,), r) for (a,), r in rules if a in acc]
        return type(self)(acc, self.terminals, rules, self.start)

    # ------------------------------------------------------------------
    # Transformations
    # ------------------------------------------------------------------
    def remove_epsilon_rules(self) -> "ContextFreeGrammar":
        """Élimine les règles ``A → ε`` (le langage perd au plus ε, que l'on
        récupère avec un nouvel axiome ``S0 → S | ε`` si nécessaire).

        Pour chaque règle, on ajoute toutes les variantes obtenues en effaçant
        des non-terminaux annulables.

        Complexity
        ----------
        O(|G| · 2^k), k = nombre maximal d'annulables dans une partie droite.
        """
        nullable = self.nullable_nonterminals()
        rules: Set[Rule] = set()
        for (a,), r in self.rules:
            idx = [i for i, s in enumerate(r) if s in nullable]
            for mask in itertools.product((False, True), repeat=len(idx)):
                drop = {i for i, d in zip(idx, mask) if d}
                new = tuple(s for i, s in enumerate(r) if i not in drop)
                if new:
                    rules.add(((a,), new))
        nts, start = set(self.nonterminals), self.start
        if self.start in nullable:
            start = fresh_state(nts, self.start + "0")
            nts.add(start)
            rules |= {((start,), (self.start,)), ((start,), ())}
        return ContextFreeGrammar(nts, self.terminals, sorted(rules), start)

    def remove_unit_rules(self) -> "ContextFreeGrammar":
        """Élimine les règles unitaires ``A → B``.

        On calcule les couples unitaires ``(A, B)`` (``A ⇒* B`` par règles
        unitaires) puis on remplace par les règles non unitaires de ``B``.

        Complexity
        ----------
        O(|N|² · |G|).
        """
        rules = self._rules_by_lhs()
        unit: Dict[Symbol, Set[Symbol]] = {a: {a} for a in self.nonterminals}
        changed = True
        while changed:
            changed = False
            for a in self.nonterminals:
                for b in list(unit[a]):
                    for r in rules[b]:
                        if len(r) == 1 and r[0] in self.nonterminals and r[0] not in unit[a]:
                            unit[a].add(r[0])
                            changed = True
        new: List[Rule] = []
        for a in sorted(self.nonterminals):
            for b in sorted(unit[a]):
                for r in rules[b]:
                    if not (len(r) == 1 and r[0] in self.nonterminals):
                        if ((a,), r) not in new:
                            new.append(((a,), r))
        return ContextFreeGrammar(self.nonterminals, self.terminals, new, self.start)

    def is_cnf(self) -> bool:
        """Forme normale de Chomsky : ``A → BC``, ``A → a`` (et ``S → ε``)."""
        for (a,), r in self.rules:
            if not r:
                if a != self.start:
                    return False
            elif len(r) == 1:
                if r[0] not in self.terminals:
                    return False
            elif len(r) == 2:
                if not all(s in self.nonterminals for s in r):
                    return False
            else:
                return False
        return True

    def to_cnf(self) -> "ContextFreeGrammar":
        """Mise en forme normale de Chomsky.

        Étapes : suppression des règles ε, des règles unitaires, des symboles
        inutiles ; puis remplacement des terminaux dans les règles longues par
        des non-terminaux ``T_a`` et binarisation des règles de longueur > 2.

        Complexity
        ----------
        O(|G|²) environ (hors explosion due à la suppression des ε).
        """
        g = self.remove_epsilon_rules().remove_unit_rules().reduce()
        nts = set(g.nonterminals)
        term_nt: Dict[Symbol, Symbol] = {}
        rules: List[Rule] = []

        def nt_for(t: Symbol) -> Symbol:
            if t not in term_nt:
                term_nt[t] = fresh_state(nts, "T_" + t if t.isalnum() else "T")
                nts.add(term_nt[t])
                rules.append(((term_nt[t],), (t,)))
            return term_nt[t]

        counter = itertools.count(1)
        suffix_nt: Dict[Form, Symbol] = {}  # un même suffixe -> un même non-terminal

        def nt_for_suffix(suffix: Form) -> Symbol:
            if suffix not in suffix_nt:
                x = fresh_state(nts, f"X{next(counter)}")
                nts.add(x)
                suffix_nt[suffix] = x
                head, rest = suffix[0], suffix[1:]
                tail = rest[0] if len(rest) == 1 else nt_for_suffix(rest)
                rules.append(((x,), (head, tail)))
            return suffix_nt[suffix]

        for (a,), r in g.rules:
            if len(r) <= 1:
                rules.append(((a,), r))
                continue
            r = tuple(nt_for(s) if s in g.terminals else s for s in r)
            if len(r) == 2:
                rules.append(((a,), r))
            else:
                rules.append(((a,), (r[0], nt_for_suffix(r[1:]))))
        return ContextFreeGrammar(nts, g.terminals, rules, g.start)

    # ------------------------------------------------------------------
    # Génération exacte
    # ------------------------------------------------------------------
    def generate(self, max_length: int, max_forms: int = 0) -> List[str]:
        """Mots de longueur ≤ ``max_length`` (calcul **exact** par point fixe).

        ``W[A]`` = ensemble des mots de longueur ≤ n dérivables de ``A`` ;
        on itère ``W[A] ← ∪_{A→X1…Xk} W[X1]·…·W[Xk]`` (tronqué à n) jusqu'à
        stabilité. Les ensembles sont finis : l'itération termine.

        Complexity
        ----------
        Polynomiale en le nombre de mots de longueur ≤ n.
        """
        rules = self._rules_by_lhs()
        words: Dict[Symbol, Set[str]] = {a: set() for a in self.nonterminals}
        changed = True
        while changed:
            changed = False
            for a in self.nonterminals:
                for r in rules[a]:
                    current = {""}
                    for s in r:
                        options = {s} if s in self.terminals else words[s]
                        current = {u + v for u in current for v in options
                                   if len(u) + len(v) <= max_length}
                        if not current:
                            break
                    new = current - words[a]
                    if new:
                        words[a] |= new
                        changed = True
        return sorted(words[self.start], key=lambda w: (len(w), w))

    # ------------------------------------------------------------------
    # Analyse syntaxique
    # ------------------------------------------------------------------
    def _spans(self, word: str) -> Dict[Tuple[Symbol, int], Set[int]]:
        """``spans[(X, i)]`` = ensemble des ``j`` tels que ``X ⇒* word[i:j]``.

        Calcul par point fixe (généralisation de CYK à des règles
        quelconques, ε-règles et récursivité gauche comprises).
        """
        n = len(word)
        spans: Dict[Tuple[Symbol, int], Set[int]] = {}
        for i, c in enumerate(word):
            spans.setdefault((c, i), set()).add(i + 1)
        rules = [(a, r) for (a,), r in self.rules]
        changed = True
        while changed:
            changed = False
            for a, r in rules:
                for i in range(n + 1):
                    ends = {i}
                    for s in r:
                        ends = {j for p in ends for j in spans.get((s, p), ())}
                        if not ends:
                            break
                    target = spans.setdefault((a, i), set())
                    if not ends <= target:
                        target |= ends
                        changed = True
        return spans

    def accepts(self, word: str) -> bool:
        """Vrai si ``word`` appartient au langage engendré.

        Complexity
        ----------
        O(|G| · n³) par itération du point fixe (n = |word|).
        """
        if any(c not in self.terminals for c in word):
            return False
        return len(word) in self._spans(word).get((self.start, 0), set())

    def parse(self, word: str) -> Optional[ParseTree]:
        """Construit un arbre de dérivation de ``word`` (ou ``None``).

        On calcule d'abord les « portées » ``X ⇒* word[i:j]`` (point fixe),
        puis on reconstruit un arbre de haut en bas en choisissant, pour
        chaque nœud, une règle et un découpage compatibles. Un garde-fou
        interdit de revisiter le même triplet ``(X, i, j)`` sur une branche,
        ce qui évite les boucles (règles ``A → A``, ε...).

        Complexity
        ----------
        Polynomiale pour le calcul des portées ; la reconstruction peut être
        exponentielle dans le pire cas (grammaires très ambiguës).
        """
        if any(c not in self.terminals for c in word):
            return None
        spans = self._spans(word)
        if len(word) not in spans.get((self.start, 0), set()):
            return None
        rules = self._rules_by_lhs()

        def build(a: Symbol, i: int, j: int, path: frozenset) -> Optional[Node]:
            key = (a, i, j)
            if key in path:
                return None
            path = path | {key}
            for r in rules[a]:
                kids = split(r, i, j, path)
                if kids is not None:
                    return Node(a, kids if kids else [Leaf(EPS_LEAF)])
            return None

        def split(r: Form, i: int, j: int, path) -> Optional[List[Node]]:
            if not r:
                return [] if i == j else None
            s, rest = r[0], r[1:]
            for k in sorted(spans.get((s, i), ())):
                if k > j:
                    continue
                if s in self.terminals:
                    head = Leaf(s)
                else:
                    head = build(s, i, k, path)
                    if head is None:
                        continue
                tail = split(rest, k, j, path)
                if tail is not None:
                    return [head] + tail
            return None

        root = build(self.start, 0, len(word), frozenset())
        return ParseTree(root, set(self.nonterminals)) if root else None

    def leftmost_derivation(self, word: str) -> Optional[List[str]]:
        """Dérivation la plus à gauche de ``word`` (liste de proto-mots)."""
        tree = self.parse(word)
        return tree.leftmost_derivation() if tree else None

    def rightmost_derivation(self, word: str) -> Optional[List[str]]:
        """Dérivation la plus à droite de ``word`` (liste de proto-mots)."""
        tree = self.parse(word)
        return tree.rightmost_derivation() if tree else None

    # ------------------------------------------------------------------
    # Grammaire → automate à pile
    # ------------------------------------------------------------------
    def to_pda(self):
        """Automate à pile (NPDA d'automata-lib) reconnaissant le langage.

        Construction classique « expansion / vérification » à un état de
        travail ``q`` : on empile l'axiome au-dessus du fond de pile ``Z`` ;
        ``(q, ε, A) → (q, β)`` pour chaque règle ``A → β`` (expansion) ;
        ``(q, a, a) → (q, ε)`` pour chaque terminal (vérification) ;
        ``(q, ε, Z) → (f, ε)`` mène à l'état final ``f``.

        Attention : avec une grammaire récursive à gauche, la simulation
        d'automata-lib peut ne pas terminer sur un mot rejeté.

        Returns
        -------
        automata_extensions.pda.ExtendedNPDA (acceptation par état final).
        """
        from automata_extensions.pda import ExtendedNPDA

        bottom = fresh_state(set(self.nonterminals) | set(self.terminals), "Z")
        trans: Dict[str, Dict[str, Dict[str, Set]]] = {
            "q0": {"": {bottom: {("q", (self.start, bottom))}}},
            "q": {"": {}},
        }
        for (a,), r in self.rules:
            trans["q"][""].setdefault(a, set()).add(("q", r if r else ""))
        trans["q"][""][bottom] = {("f", "")}
        for t in self.terminals:
            trans["q"].setdefault(t, {})[t] = {("q", "")}
        return ExtendedNPDA(
            states={"q0", "q", "f"},
            input_symbols=set(self.terminals),
            stack_symbols=set(self.nonterminals) | set(self.terminals) | {bottom},
            transitions=trans,
            initial_state="q0",
            initial_stack_symbol=bottom,
            final_states={"f"},
            acceptance_mode="final_state",
        )


class RegularGrammar(ContextFreeGrammar):
    """Grammaire régulière (linéaire à droite ou à gauche) — algorithme 55.

    Examples
    --------
    >>> g = RegularGrammar.from_string('''
    ...     S -> aS | bA
    ...     A -> bA | ε''')
    >>> nfa = g.to_nfa()
    >>> nfa.accepts("aabb"), nfa.accepts("aba")
    (True, False)
    """

    def validate(self) -> None:
        super().validate()
        if not self.is_regular():
            raise ValueError("grammaire ni linéaire à droite ni linéaire à gauche")

    def to_nfa(self):
        """Grammaire régulière → ε-NFA.

        Linéaire à droite : un état par non-terminal plus un état final ``F`` ;
        ``A → a1…ak B`` devient un chemin ``A --a1--> … --ak--> B`` (états
        intermédiaires ajoutés si k > 1) ; ``A → B`` devient ``A --ε--> B`` ;
        ``A → w`` mène à ``F`` ; ``A → ε`` rend ``A`` final.
        Linéaire à gauche : on traite la grammaire miroir puis on renverse
        l'automate.

        Returns
        -------
        ExtendedNFA

        Complexity
        ----------
        O(|G|).
        """
        from automata_extensions.fa._build import build_nfa

        if not self.is_right_linear():
            mirror = RegularGrammar(self.nonterminals, self.terminals,
                                    [(lhs_, tuple(reversed(r))) for lhs_, r in self.rules],
                                    self.start)
            return mirror.to_nfa().reverse()
        states = set(self.nonterminals)
        final = fresh_state(states, "F")
        states.add(final)
        edges = []
        finals = {final}
        counter = itertools.count(1)
        for (a,), r in self.rules:
            if not r:
                finals.add(a)
                continue
            target = r[-1] if r[-1] in self.nonterminals else final
            word = r[:-1] if r[-1] in self.nonterminals else r
            if not word:
                edges.append((a, "", target))
                continue
            current = a
            for t in word[:-1]:
                mid = fresh_state(states, f"{a}_{next(counter)}")
                states.add(mid)
                edges.append((current, t, mid))
                current = mid
            edges.append((current, word[-1], target))
        return build_nfa(states, self.terminals, edges, self.start, finals)

    @classmethod
    def from_automaton(cls, automaton) -> "RegularGrammar":
        """Automate fini → grammaire linéaire à droite (voir
        ``ExtendedFA.to_grammar``)."""
        return automaton.to_grammar()
