r"""Exemple 186 : fresh_state(existing, base='puits')

Sortie attendue :

    puits puits_2
"""

from automata_extensions._utils import fresh_state
print(fresh_state({'q0'}), fresh_state({'puits', 'puits_1'}))
