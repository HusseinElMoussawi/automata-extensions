r"""Exemple 154 : is_cnf() / to_cnf()

Sortie attendue :

    S0 → T_a X1 | T_a T_b | ε
    S → T_a X1 | T_a T_b
    T_a → a
    T_b → b
    X1 → S T_b
    False True True
"""

from automata_extensions.grammar import ContextFreeGrammar
G = ContextFreeGrammar.from_string("S -> aSb | ε")
C = G.to_cnf()
print(C)
print(G.is_cnf(), C.is_cnf(), C.generate(6) == G.generate(6))
