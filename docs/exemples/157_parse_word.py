r"""Exemple 157 : parse(word)

Sortie attendue :

    E(E(T(F(a))) + T(T(F(a)) * F(a)))
"""

from automata_extensions.grammar import ContextFreeGrammar
E = ContextFreeGrammar.from_string('''
E -> E+T | T
T -> T*F | F
F -> (E) | a''')
print(E.parse("a+a*a"))
