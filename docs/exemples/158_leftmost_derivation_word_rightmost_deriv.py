r"""Exemple 158 : leftmost_derivation(word) / rightmost_derivation(word)

Sortie attendue :

    E => E+T => T+T => F+T => a+T => a+F => a+a
    E => E+T => E+F => E+a => T+a => F+a => a+a
"""

from automata_extensions.grammar import ContextFreeGrammar
E = ContextFreeGrammar.from_string('''
E -> E+T | T
T -> T*F | F
F -> (E) | a''')
print(" => ".join(E.leftmost_derivation("a+a")))
print(" => ".join(E.rightmost_derivation("a+a")))
