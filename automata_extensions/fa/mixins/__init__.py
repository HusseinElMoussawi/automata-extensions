"""Mixins des automates finis : un fichier par famille d'algorithmes.

Règles suivies (cf. énoncé §3.2.3) : aucun mixin ne définit ``__init__`` ni
ne stocke d'état (``__slots__ = ()``), chaque nom se termine par ``Mixin``,
et les méthodes ne modifient jamais ``self``.
"""

from automata_extensions.fa.mixins.algebre import AlgebreMixin, TransitionMonoid
from automata_extensions.fa.mixins.analyse import AnalyseMixin
from automata_extensions.fa.mixins.conversions import ConversionsMixin
from automata_extensions.fa.mixins.grammaire import GrammaireMixin
from automata_extensions.fa.mixins.minimisation import MinimisationMixin
from automata_extensions.fa.mixins.parcours import ParcoursMixin
from automata_extensions.fa.mixins.relations import RelationsMixin
from automata_extensions.fa.mixins.simulation import ExecutionTrace, SimulationMixin
from automata_extensions.fa.mixins.transformations import TransformationsMixin
from automata_extensions.fa.mixins.visualisation import VisualisationMixin

__all__ = [
    "ParcoursMixin",
    "AnalyseMixin",
    "TransformationsMixin",
    "MinimisationMixin",
    "RelationsMixin",
    "ConversionsMixin",
    "GrammaireMixin",
    "AlgebreMixin",
    "SimulationMixin",
    "VisualisationMixin",
    "TransitionMonoid",
    "ExecutionTrace",
]
