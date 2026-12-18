r"""Exemple 168 : Language.from_regex / from_automaton / from_grammar / from_words / empty / universal

Sortie attendue :

    True Language('ab|b') True True
"""

from automata_extensions import Language, Regex
from automata_extensions.grammar import RegularGrammar
L1 = Language.from_regex("a*b")
L2 = Language.from_automaton(Regex("a*b").to_nfa())
L3 = Language.from_grammar(RegularGrammar.from_string("S -> aS | b"))
print(L1 == L2 == L3, Language.from_words(["ab", "b"]), Language.empty("ab").is_empty(),
      Language.universal("ab").is_universal())
