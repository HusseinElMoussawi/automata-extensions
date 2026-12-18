r"""Exemple 156 : accepts(word)

Sortie attendue :

    True False
"""

from automata_extensions.grammar import ContextFreeGrammar
E = ContextFreeGrammar.from_string('''
E -> E+T | T
T -> T*F | F
F -> (E) | a''')
print(E.accepts("(a+a)*a"), E.accepts("a+"))
