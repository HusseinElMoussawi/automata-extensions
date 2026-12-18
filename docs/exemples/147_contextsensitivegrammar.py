r"""Exemple 147 : ContextSensitiveGrammar

Sortie attendue :

    règle contractante : ce n'est pas une grammaire contextuelle
"""

from automata_extensions.grammar import ContextSensitiveGrammar
try:
    ContextSensitiveGrammar.from_string("S -> a\nSa -> ε")
except ValueError as e:
    print(e)
