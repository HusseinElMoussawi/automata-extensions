r"""Exemple 122 : firstpos() / lastpos() / followpos()

Sortie attendue :

    {1, 2, 3} {5}
    {1: {1, 2, 3}, 2: {1, 2, 3}, 3: {4}, 4: {5}, 5: set()}
"""

from automata_extensions import Regex
r = Regex("(a|b)*abb")
print(set(r.firstpos()), set(r.lastpos()))
print({p: set(f) for p, f in r.followpos().items()})
