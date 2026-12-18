r"""Exemple 188 : build_dfa / build_nfa

Sortie attendue :

    ExtendedDFA True ExtendedNFA True
"""

from automata_extensions.fa._build import build_dfa, build_nfa
D = build_dfa({0, 1}, {'a'}, [(0, 'a', 1)], 0, {1})
N = build_nfa({0, 1}, {'a'}, [(0, '', 1), (0, 'a', 0)], 0, {1})
print(type(D).__name__, D.allow_partial, type(N).__name__, N.accepts('aa'))
