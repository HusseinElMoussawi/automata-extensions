r"""Exemple 108 : render_dot(dot, fmt='svg', path=None)

Sortie attendue :

    <?xml version="1.0" encoding="UTF-8" s
"""

from automata_extensions.fa.mixins.visualisation import render_dot
print(render_dot('digraph { a -> b }', 'svg')[:38])
