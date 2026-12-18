r"""Exemple 187 : format_state / format_word / format_symbol

Sortie attendue :

    {q0,q1} (p,1) ε ε
"""

from automata_extensions._utils import format_state, format_word, format_symbol
print(format_state(frozenset({'q1', 'q0'})), format_state(('p', 1)), format_word(''), format_symbol(''))
