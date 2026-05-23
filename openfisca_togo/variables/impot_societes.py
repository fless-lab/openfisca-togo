"""Impôt sur les Sociétés (IS) — CGI Togo, Loi de Finances 2025.

Taux : 29% du bénéfice imposable.
L'IS ne peut être inférieur à l'IMF (voir imf.py).
"""

import numpy as np
from openfisca_core.periods import YEAR
from openfisca_core.variables import Variable

from openfisca_togo.entities import Entreprise


class benefice_imposable(Variable):
    """Bénéfice imposable déclaré avant IS (FCFA)."""

    value_type = float
    entity = Entreprise
    definition_period = YEAR
    label = "Bénéfice imposable déclaré (FCFA)"
    reference = "CGI Togo — assiette IS"
    default_value = 0.0


class is_theorique(Variable):
    """IS théorique = bénéfice imposable × taux IS.

    Ne tient pas compte de l'IMF (plancher).
    Voir is_du pour le montant réellement exigible.
    """

    value_type = float
    entity = Entreprise
    definition_period = YEAR
    label = "IS théorique (FCFA)"
    reference = "CGI Togo — taux 29%"
    default_value = 0.0

    def formula(entreprise, period, parameters):
        benefice = entreprise("benefice_imposable", period)
        taux = parameters(period).impots.is_societes.taux
        return np.maximum(0.0, benefice * taux)


class is_declare(Variable):
    """IS effectivement déclaré par l'entreprise (FCFA)."""

    value_type = float
    entity = Entreprise
    definition_period = YEAR
    label = "IS déclaré (FCFA)"
    default_value = 0.0


class is_ecart_non_conformite(Variable):
    """Écart IS : IS théorique - IS déclaré (FCFA).

    Valeur positive = sous-déclaration IS.
    """

    value_type = float
    entity = Entreprise
    definition_period = YEAR
    label = "Écart IS (théorique - déclaré) en FCFA"
    default_value = 0.0

    def formula(entreprise, period, parameters):
        theorique = entreprise("is_theorique", period)
        declare = entreprise("is_declare", period)
        return np.maximum(0.0, theorique - declare)
