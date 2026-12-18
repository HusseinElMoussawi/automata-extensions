r"""Exemple 174 : shuffle(other)

Sortie attendue :

    ['abc', 'acb', 'cab']
"""

from automata_extensions import Language
print(Language.from_regex("ab").shuffle(Language.from_regex("c")).enumerate(3))
