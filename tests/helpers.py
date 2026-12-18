"""Oracles utilisés par les tests."""

from itertools import product


def words(alphabet="ab", max_length=6):
    """Tous les mots sur ``alphabet`` de longueur ≤ ``max_length``."""
    for n in range(max_length + 1):
        for t in product(sorted(alphabet), repeat=n):
            yield "".join(t)


def _accepts(fa, word):
    """Appartenance, pour un automate étendu ou un automate d'automata-lib."""
    if hasattr(fa, "accepts"):
        return fa.accepts(word)
    return fa.accepts_input(word)


def same_language(a, b, alphabet="ab", max_length=6):
    """Oracle : comparaison mot à mot sur tous les mots courts."""
    return all(_accepts(a, w) == _accepts(b, w) for w in words(alphabet, max_length))
