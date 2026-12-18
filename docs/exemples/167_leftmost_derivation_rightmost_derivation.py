r"""Exemple 167 : leftmost_derivation() / rightmost_derivation()

Sortie attendue :

    ['E', 'T', 'T*F', 'F*F', 'a*F', 'a*a']
    ['E', 'T', 'T*F', 'T*a', 'F*a', 'a*a']
"""

from automata_extensions.grammar import ContextFreeGrammar
E = ContextFreeGrammar.from_string('''
E -> E+T | T
T -> T*F | F
F -> (E) | a''')
t = E.parse("a*a")
print(t.leftmost_derivation())
print(t.rightmost_derivation())
