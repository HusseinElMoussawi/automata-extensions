r"""Exemple 155 : generate(max_length)

Sortie attendue :

    ['a', '(a)', 'a*a', 'a+a']
"""

from automata_extensions.grammar import ContextFreeGrammar
E = ContextFreeGrammar.from_string('''
E -> E+T | T
T -> T*F | F
F -> (E) | a''')
print(E.generate(3))
