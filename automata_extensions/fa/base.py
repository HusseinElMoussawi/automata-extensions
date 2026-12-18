"""Couche commune à tous les automates finis étendus.

``ExtendedFA`` assemble tous les mixins au-dessus de la classe abstraite
``FA`` d'automata-lib. 95 % des algorithmes sont écrits une seule fois ici et
sont hérités par ``ExtendedDFA``, ``ExtendedNFA`` et ``ExtendedGNFA``.

Ordre de résolution des méthodes (MRO) pour ``ExtendedDFA`` ::

    ExtendedDFA -> ExtendedFA -> ParcoursMixin -> ... -> VisualisationMixin
                -> DFA -> FA -> Automaton -> object

Les mixins passent donc **avant** les classes d'automata-lib.
"""

from __future__ import annotations

from automata.fa.fa import FA

from automata_extensions.fa.mixins import (
    AlgebreMixin,
    AnalyseMixin,
    ConversionsMixin,
    GrammaireMixin,
    MinimisationMixin,
    ParcoursMixin,
    RelationsMixin,
    SimulationMixin,
    TransformationsMixin,
    VisualisationMixin,
)


class ExtendedFA(
    ParcoursMixin,
    AnalyseMixin,
    TransformationsMixin,
    MinimisationMixin,
    RelationsMixin,
    ConversionsMixin,
    GrammaireMixin,
    AlgebreMixin,
    SimulationMixin,
    VisualisationMixin,
    FA,
):
    """Automate fini étendu (classe abstraite, comme ``FA``)."""

    __slots__ = ()

    @property
    def input_parameters(self):
        """Paramètres du constructeur (``states``, ``transitions``...).

        automata-lib les lit dans ``self.__slots__`` ; comme les mixins
        déclarent ``__slots__ = ()``, on va chercher les slots de la classe
        d'automata-lib (``DFA``, ``NFA`` ou ``GNFA``). Indispensable pour
        ``copy()``, ``repr()`` et la sérialisation (pickle).
        """
        for klass in type(self).__mro__:
            slots = klass.__dict__.get("__slots__")
            if slots and klass.__module__.startswith("automata."):
                return {name: getattr(self, name) for name in slots
                        if not name.startswith("_")}
        return {}  # pragma: no cover
