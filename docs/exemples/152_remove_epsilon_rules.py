r"""Exemple 152 : remove_epsilon_rules()

Sortie attendue :

    S0 → ε | S
    S → aSb | ab
"""

from automata_extensions.grammar import ContextFreeGrammar
G = ContextFreeGrammar.from_string("S -> aSb | ε")
print(G.remove_epsilon_rules())
