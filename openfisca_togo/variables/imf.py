"""Impôt Minimum Forfaitaire (IMF) — CGI Togo, Loi de Finances 2025.

L'IMF est un plancher d'imposition : toute entreprise doit payer au moins
max(taux_imf * CA, montant_minimum) même si son IS calculé est inférieur.

C'est une règle anti-optimisation fiscale agressive.
"""

import numpy as np
from openfisca_core.periods import YEAR
from openfisca_core.variables import Variable

from openfisca_togo.entities import Entreprise


class imf_theorique(Variable):
    """IMF théorique = max(taux × CA, montant_minimum).

    Représente le plancher d'imposition dû indépendamment du bénéfice.
    """

    value_type = float
    entity = Entreprise
    definition_period = YEAR
    label = "IMF théorique (FCFA)"
    reference = "CGI Togo — Impôt Minimum Forfaitaire"
    default_value = 0.0

    def formula(entreprise, period, parameters):
        ca = entreprise("chiffre_affaires_annuel", period)
        p = parameters(period).impots.imf
        imf_sur_ca = ca * p.taux
        return np.maximum(imf_sur_ca, p.montant_minimum)


class imf_declare(Variable):
    """IMF effectivement déclaré/payé par l'entreprise (FCFA)."""

    value_type = float
    entity = Entreprise
    definition_period = YEAR
    label = "IMF déclaré (FCFA)"
    default_value = 0.0


class imf_ecart_non_conformite(Variable):
    """Écart IMF : IMF théorique - IMF déclaré (FCFA).

    Valeur positive = non-paiement du plancher d'imposition.
    """

    value_type = float
    entity = Entreprise
    definition_period = YEAR
    label = "Écart IMF (théorique - déclaré) en FCFA"
    default_value = 0.0

    def formula(entreprise, period, parameters):
        theorique = entreprise("imf_theorique", period)
        declare = entreprise("imf_declare", period)
        return np.maximum(0.0, theorique - declare)


class is_du(Variable):
    """IS réellement dû après application du plancher IMF.

    is_du = max(is_theorique, imf_theorique).
    C'est le montant légalement exigible par l'OTR.
    """

    value_type = float
    entity = Entreprise
    definition_period = YEAR
    label = "IS effectivement dû (avec plancher IMF) en FCFA"
    default_value = 0.0

    def formula(entreprise, period, parameters):
        is_th = entreprise("is_theorique", period)
        imf_th = entreprise("imf_theorique", period)
        return np.maximum(is_th, imf_th)
