r"""Exemple 145 : derive(form)

Sortie attendue :

    [('a', 'a', 'S', 'b', 'b'), ('a', 'b')]
"""

from automata_extensions.grammar import ContextFreeGrammar
G = ContextFreeGrammar.from_string("S -> aSb | ε")
print(G.derive("aSb"))
