r"""Exemple 112 : ast_tree()

Sortie attendue :

    ·
    ├── a
    └── *
        └── |
            ├── b
            └── c
"""

from automata_extensions import Regex
print(Regex("a(b|c)*").ast_tree())
