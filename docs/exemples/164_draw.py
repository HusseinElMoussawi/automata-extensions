r"""Exemple 164 : draw()

Sortie attendue :

    S
    ├── a
    ├── S
    │   └── ε
    └── b
"""

from automata_extensions.grammar import ContextFreeGrammar
G = ContextFreeGrammar.from_string("S -> aSb | ε")
print(G.parse("ab").draw())
