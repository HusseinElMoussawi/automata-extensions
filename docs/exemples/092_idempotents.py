r"""Exemple 92 : idempotents()

Sortie attendue :

    ['', 'aa', 'ab', 'ba']
"""

from automata_extensions import Regex
print(Regex('(ab)*').to_dfa().syntactic_monoid().idempotents())
