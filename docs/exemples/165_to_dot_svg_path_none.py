r"""Exemple 165 : to_dot() / svg(path=None)

Sortie attendue :

      n0 [label="S", shape=ellipse];
    <?xml version="1.0" encoding="UTF-8" s
"""

from automata_extensions.grammar import ContextFreeGrammar
G = ContextFreeGrammar.from_string("S -> aSb | ε")
t = G.parse("ab")
print(t.to_dot().splitlines()[3])
print(t.svg('arbre.svg')[:38])
