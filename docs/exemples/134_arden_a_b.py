r"""Exemple 134 : arden(a, b)

Sortie attendue :

    a*b (a|b)*
"""

from automata_extensions import arden
print(arden("a", "b"), arden("a|b", "ε"))
