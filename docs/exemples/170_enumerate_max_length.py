r"""Exemple 170 : enumerate(max_length)

Sortie attendue :

    ['b', 'ab', 'ba', 'aab']
"""

from automata_extensions import Language
print(Language.from_regex("a*b|ba").enumerate(3))
