"""Minimum Forfaitaire de Perception (MFP/IMF) — CGI Togo, Loi de Finances 2025.

Dénommé "Minimum forfaitaire de perception" dans le CGI (Art. 120, Chapitre IV).
Couramment abrégé IMF dans la pratique fiscale togolaise.

Plancher d'imposition applicable aux entités au régime du bénéfice réel (IS).
Taux : 1% du CA HT. Montant minimum : 20 000 FCFA (Art. 120).
Les entités relevant du régime TPU en sont dispensées (Art. 121).
"""

import numpy as np
from openfisca_core.periods import YEAR
from openfisca_core.variables import Variable

from openfisca_togo.entities import Entreprise


class imf_theorique(Variable):
    """IMF théorique = max(taux × CA, montant_minimum).

    Nul pour les entités non assujetties à l'IS (régime TPU).
    """

    value_type = float
    entity = Entreprise
    definition_period = YEAR
    label = "IMF théorique (FCFA)"
    reference = "CGI Togo Art. 120"
    default_value = 0.0

    def formula(entreprise, period, parameters):
        assujetti = entreprise("is_assujetti", period)
        ca = entreprise("chiffre_affaires_annuel", period)
        p = parameters(period).impots.imf
        imf_sur_ca = ca * p.taux
        montant = np.maximum(imf_sur_ca, p.montant_minimum)
        return np.where(assujetti, montant, 0.0)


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
    reference = "CGI Togo Art. 120"
    default_value = 0.0

    def formula(entreprise, period, parameters):
        theorique = entreprise("imf_theorique", period)
        declare = entreprise("imf_declare", period)
        return np.maximum(0.0, theorique - declare)


class is_du(Variable):
    """IS réellement dû après application du plancher IMF (MFP).

    is_du = max(is_theorique, imf_theorique).
    C'est le montant légalement exigible par l'OTR pour les entités au régime réel.
    Nul pour les entités relevant du régime TPU.
    """

    value_type = float
    entity = Entreprise
    definition_period = YEAR
    label = "IS effectivement dû (avec plancher IMF) en FCFA"
    reference = "CGI Togo Art. 113 et Art. 120"
    default_value = 0.0

    def formula(entreprise, period, parameters):
        is_th = entreprise("is_theorique", period)
        imf_th = entreprise("imf_theorique", period)
        return np.maximum(is_th, imf_th)
