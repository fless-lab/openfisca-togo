"""Impôt sur le Revenu des Personnes Physiques (IRPP) — CGI Togo, LF 2025.

L'IRPP est prélevé à la source sur les salaires (retenue mensuelle par l'employeur).
Le barème est progressif par tranches.

Note : dans ce modèle, l'IRPP est calculé à l'année sur l'entité Employé.
La conversion mensuelle est le quotient annuel / 12.
"""

import numpy as np
from openfisca_core.periods import YEAR, MONTH
from openfisca_core.variables import Variable

from openfisca_togo.entities import Employe


class salaire_annuel_brut(Variable):
    """Salaire annuel brut déclaré (FCFA)."""

    value_type = float
    entity = Employe
    definition_period = YEAR
    label = "Salaire annuel brut (FCFA)"
    reference = "CGI Togo — base IRPP"
    default_value = 0.0


class irpp_theorique(Variable):
    """IRPP théorique annuel calculé selon le barème progressif.

    Barème 2025 (tranches annuelles) :
        0  –  900 000 FCFA : 0%
        900 001 – 1 800 000 : 8%
        1 800 001 – 3 000 000 : 15%
        3 000 001 – 6 000 000 : 23%
        > 6 000 000 FCFA      : 35%
    """

    value_type = float
    entity = Employe
    definition_period = YEAR
    label = "IRPP théorique annuel (FCFA)"
    reference = "CGI Togo — barème progressif IRPP"
    default_value = 0.0

    def formula(employe, period, parameters):
        salaire = employe("salaire_annuel_brut", period)
        bareme = parameters(period).impots.irpp.tranches
        return bareme.calc(salaire)


class irpp_retenu_a_la_source(Variable):
    """IRPP effectivement retenu à la source par l'employeur (FCFA)."""

    value_type = float
    entity = Employe
    definition_period = YEAR
    label = "IRPP retenu à la source (FCFA)"
    default_value = 0.0


class irpp_ecart_non_conformite(Variable):
    """Écart IRPP : IRPP théorique - IRPP retenu (FCFA).

    Valeur positive = sous-retenue (non-conformité de l'employeur).
    """

    value_type = float
    entity = Employe
    definition_period = YEAR
    label = "Écart IRPP (théorique - retenu) en FCFA"
    default_value = 0.0

    def formula(employe, period, parameters):
        theorique = employe("irpp_theorique", period)
        retenu = employe("irpp_retenu_a_la_source", period)
        return np.maximum(0.0, theorique - retenu)
