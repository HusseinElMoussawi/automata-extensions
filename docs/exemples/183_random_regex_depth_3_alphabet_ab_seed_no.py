r"""Exemple 183 : random_regex(depth=3, alphabet='ab', seed=None)

Sortie attendue :

    ['b*', 'a', 'aab*|b']
"""

from automata_extensions.exercises import random_regex
print([str(random_regex(seed=s)) for s in range(3)])
