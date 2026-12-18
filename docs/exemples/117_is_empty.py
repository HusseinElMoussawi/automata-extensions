r"""Exemple 117 : is_empty()

Sortie attendue :

    True False
"""

from automata_extensions import Regex
print(Regex("a∅").is_empty(), Regex("∅*").is_empty())
