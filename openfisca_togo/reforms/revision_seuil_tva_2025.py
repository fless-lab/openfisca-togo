"""Réformes du seuil d'assujettissement TVA — analyse de politique fiscale.

Modélise différents scénarios autour du changement de seuil TVA
introduit par la Loi de Finances 2025 (Loi n°2024-007 du 30/12/2024) :
passage de 60 000 000 FCFA à 100 000 000 FCFA au 1er janvier 2025.

Scénarios disponibles :
- seuil_maintenu_60m  : contrefactuel — seuil reste à 60M (pas de réforme)
- seuil_rehausse_120m : alternatif plus ambitieux à 120M FCFA
- seuil_abaisse_40m   : élargissement de la base fiscale à 40M FCFA
"""

from openfisca_core.periods import instant
from openfisca_core.reforms import Reform


class seuil_maintenu_60m(Reform):
    """Contrefactuel : seuil TVA bloqué à 60M FCFA (absence de réforme 2025)."""

    name = "Seuil TVA maintenu à 60M FCFA (contrefactuel LF2025)"

    def apply(self):
        self.modify_parameters(modifier_function=_bloquer_seuil_60m)


class seuil_rehausse_120m(Reform):
    """Scénario alternatif : seuil TVA à 120M FCFA dès 2025."""

    name = "Seuil TVA relevé à 120M FCFA (scénario alternatif)"

    def apply(self):
        self.modify_parameters(modifier_function=_rehausser_seuil_120m)


class seuil_abaisse_40m(Reform):
    """Scénario alternatif : seuil TVA à 40M FCFA dès 2025."""

    name = "Seuil TVA abaissé à 40M FCFA (élargissement base)"

    def apply(self):
        self.modify_parameters(modifier_function=_abaisser_seuil_40m)


def _bloquer_seuil_60m(parameters):
    parameters.impots.tva.seuil_assujettissement.update(
        start=instant("2025-01-01"),
        value=60_000_000,
    )
    return parameters


def _rehausser_seuil_120m(parameters):
    parameters.impots.tva.seuil_assujettissement.update(
        start=instant("2025-01-01"),
        value=120_000_000,
    )
    return parameters


def _abaisser_seuil_40m(parameters):
    parameters.impots.tva.seuil_assujettissement.update(
        start=instant("2025-01-01"),
        value=40_000_000,
    )
    return parameters
