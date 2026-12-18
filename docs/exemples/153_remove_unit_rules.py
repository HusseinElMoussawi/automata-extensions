r"""Exemple 153 : remove_unit_rules()

Sortie attendue :

    E → E+T | (E) | a | T*F
    F → (E) | a
    T → (E) | a | T*F
"""

from automata_extensions.grammar import ContextFreeGrammar
E = ContextFreeGrammar.from_string('''
E -> E+T | T
T -> T*F | F
F -> (E) | a''')
print(E.remove_unit_rules())
