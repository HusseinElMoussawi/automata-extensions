"""Génération automatique d'exercices corrigés (énoncé §2.5).

Exemples ::

    >>> ex = generate_exercise("minimisation", seed=3)
    >>> print(ex.statement)        # doctest: +SKIP
    >>> print(ex.solution_text)    # doctest: +SKIP

Les automates sont tirés au hasard (générateur pseudo-aléatoire initialisé
par ``seed`` : même graine = même exercice, pratique pour un TD).
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Any, Iterable, List, Optional

from automata_extensions.fa import _build

KINDS = ("minimisation", "determinisation", "regex_vers_automate",
         "automate_vers_regex", "equivalence")


def random_dfa(n_states: int, alphabet: Iterable[str] = "ab", seed: Optional[int] = None,
               final_ratio: float = 0.4, complete: bool = True):
    """DFA aléatoire à ``n_states`` états ``q0 ... q{n-1}``, tous accessibles.

    On tire d'abord un arbre couvrant depuis ``q0`` (garantit
    l'accessibilité), puis les transitions restantes au hasard.

    Parameters
    ----------
    complete : bool
        Si faux, environ 20 % des transitions restantes sont omises.
    """
    rng = random.Random(seed)
    sigma = sorted(set(alphabet))
    states = [f"q{i}" for i in range(n_states)]
    trans = {q: {} for q in states}
    for i in range(1, n_states):  # arbre couvrant
        parent = states[rng.randrange(i)]
        free = [a for a in sigma if a not in trans[parent]]
        while not free:
            parent = states[rng.randrange(i)]
            free = [a for a in sigma if a not in trans[parent]]
        trans[parent][rng.choice(free)] = states[i]
    for q in states:
        for a in sigma:
            if a not in trans[q] and (complete or rng.random() > 0.2):
                trans[q][a] = rng.choice(states)
    finals = {q for q in states if rng.random() < final_ratio} or {rng.choice(states)}
    edges = [(p, a, q) for p in states for a, q in trans[p].items()]
    return _build.build_dfa(states, sigma, edges, "q0", finals)


def random_nfa(n_states: int, alphabet: Iterable[str] = "ab", seed: Optional[int] = None,
               density: float = 0.3, epsilon: bool = False):
    """NFA aléatoire (chaque arc présent avec probabilité ``density``)."""
    rng = random.Random(seed)
    sigma = sorted(set(alphabet))
    states = list(range(n_states))
    labels = sigma + ([""] if epsilon else [])
    edges = [(p, a, q) for p in states for a in labels for q in states
             if rng.random() < (density / 3 if a == "" else density)]
    finals = {q for q in states if rng.random() < 0.35} or {n_states - 1}
    return _build.build_nfa(states, sigma, edges, 0, finals)


def random_regex(depth: int = 3, alphabet: Iterable[str] = "ab", seed: Optional[int] = None):
    """Expression rationnelle aléatoire de profondeur ≤ ``depth``."""
    from automata_extensions.regex import Regex, ast

    rng = random.Random(seed)
    sigma = sorted(set(alphabet))

    def rec(d: int):
        if d == 0 or rng.random() < 0.25:
            return ast.Symbol(rng.choice(sigma))
        op = rng.choice(["union", "concat", "concat", "star"])
        if op == "star":
            return ast.star(rec(d - 1))
        if op == "union":
            return ast.union(rec(d - 1), rec(d - 1))
        return ast.concat(rec(d - 1), rec(d - 1))

    return Regex(rec(depth))


@dataclass
class Exercise:
    """Exercice généré : énoncé, données, solution."""

    kind: str
    statement: str
    data: Any
    solution: Any
    solution_text: str
    extra: List[str] = field(default_factory=list)

    def __str__(self) -> str:
        return f"[{self.kind}]\n{self.statement}"


def generate_exercise(kind: str, seed: Optional[int] = None, size: int = 5) -> Exercise:
    """Génère un exercice corrigé.

    Parameters
    ----------
    kind : {'minimisation', 'determinisation', 'regex_vers_automate',
            'automate_vers_regex', 'equivalence'}
    seed : int, optional
    size : int
        Nombre d'états des automates tirés.
    """
    rng = random.Random(seed)
    if kind == "minimisation":
        while True:
            dfa = random_dfa(size, seed=rng.randrange(10**9))
            minimal = dfa.minimize()
            if len(minimal.states) < len(dfa.states):
                break
        steps = dfa.moore_steps()
        text = "\n".join(f"étape {i} : " + " | ".join(
            "{" + ",".join(sorted(map(str, b))) + "}" for b in p) for i, p in enumerate(steps))
        return Exercise(kind, "Minimiser l'automate suivant (algorithme de Moore) :\n"
                        + dfa.transition_table(), dfa, minimal,
                        text + "\n\nAutomate minimal :\n" + minimal.relabel().transition_table())
    if kind == "determinisation":
        nfa = random_nfa(max(3, size - 1), seed=rng.randrange(10**9))
        dfa = nfa.determinize()
        return Exercise(kind, "Déterminiser l'automate suivant :\n" + nfa.transition_table(),
                        nfa, dfa, dfa.transition_table())
    if kind == "regex_vers_automate":
        r = random_regex(3, seed=rng.randrange(10**9))
        dfa = r.to_dfa().minimize().relabel()
        return Exercise(kind, f"Donner un automate déterministe minimal pour {r}.", r, dfa,
                        dfa.transition_table())
    if kind == "automate_vers_regex":
        dfa = random_dfa(max(2, size - 2), seed=rng.randrange(10**9)).minimize().relabel()
        r = dfa.trim().to_regex()
        return Exercise(kind, "Donner une expression rationnelle du langage de :\n"
                        + dfa.transition_table(), dfa, r, str(r))
    if kind == "equivalence":
        a = random_dfa(size, seed=rng.randrange(10**9))
        b = a.minimize() if rng.random() < 0.5 else random_dfa(size, seed=rng.randrange(10**9))
        w = a.distinguishing_word(b)
        sol = "équivalents" if w is None else f"non équivalents, contre-exemple : « {w or 'ε'} »"
        return Exercise(kind, "Les deux automates sont-ils équivalents ?\nA :\n"
                        + a.transition_table() + "\nB :\n" + b.relabel("p").transition_table(),
                        (a, b), w, sol)
    raise ValueError(f"type d'exercice inconnu : {kind!r} (choix : {', '.join(KINDS)})")
