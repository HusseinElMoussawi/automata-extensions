r"""Exemple 179 : trace(word)

Sortie attendue :

    [['(q0, ab, Z)'], ['(q, ab, SZ)'], ['(q, ab, Z)', '(q, ab, aSbZ)']]
"""

from automata_extensions.grammar import ContextFreeGrammar
G = ContextFreeGrammar.from_string("S -> aSb | ε")
print(G.to_pda().trace("ab")[:3])
