"""automata-extensions : extension pédagogique de la bibliothèque automata-lib.

Point d'entrée principal ::

    from automata_extensions.fa import ExtendedDFA, ExtendedNFA
    from automata_extensions.regex import Regex
    from automata_extensions.grammar import ContextFreeGrammar
    from automata_extensions import Language

La bibliothèque d'origine (automata-lib 9.2.0, licence MIT, Caleb Evans et
contributeurs : https://github.com/caleb531/automata) n'est jamais modifiée :
toutes les fonctionnalités sont ajoutées par héritage et mixins.
"""

from automata_extensions.exercises import generate_exercise, random_dfa, random_nfa
from automata_extensions.fa import (
    ExecutionTrace,
    ExtendedDFA,
    ExtendedFA,
    ExtendedGNFA,
    ExtendedNFA,
    TransitionMonoid,
)
from automata_extensions.grammar import (
    ContextFreeGrammar,
    ContextSensitiveGrammar,
    Grammar,
    ParseTree,
    RegularGrammar,
    UnrestrictedGrammar,
)
from automata_extensions.language import Language
from automata_extensions.pda import ExtendedDPDA, ExtendedNPDA
from automata_extensions.regex import Regex, SystemOfEquations, arden

__version__ = "1.0.0"
AUTOMATA_LIB_VERSION = "9.2.0"

__all__ = [
    "ExtendedFA", "ExtendedDFA", "ExtendedNFA", "ExtendedGNFA",
    "ExecutionTrace", "TransitionMonoid",
    "Regex", "SystemOfEquations", "arden",
    "Grammar", "UnrestrictedGrammar", "ContextSensitiveGrammar",
    "ContextFreeGrammar", "RegularGrammar", "ParseTree",
    "Language", "ExtendedDPDA", "ExtendedNPDA",
    "generate_exercise", "random_dfa", "random_nfa",
]
