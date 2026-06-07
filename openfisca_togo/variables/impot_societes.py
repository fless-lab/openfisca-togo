"""Impôt sur les Sociétés (IS) — CGI Togo, Loi de Finances 2025.

Taux : 27% du bénéfice imposable (Art. 113).
L'IS ne peut être inférieur au Minimum Forfaitaire de Perception (voir imf.py).
Les personnes physiques relevant du régime TPU sont exonérées d'IS (Art. 129).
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
    reference = "CGI Togo Art. 86 à 111 — assiette IS"
    default_value = 0.0


class is_assujetti(Variable):
    """L'entreprise est-elle soumise à l'IS (régime du bénéfice réel) ?

    Faux pour les entrepreneurs individuels relevant de la TPU, qui en sont
    libérés par Art. 129 CGI. Vrai par défaut pour toutes les autres entités
    (personnes morales : SA, SARL, etc.).
    """

    value_type = bool
    entity = Entreprise
    definition_period = YEAR
    label = "Assujettissement à l'IS"
    reference = "CGI Togo Art. 129 — la TPU libère de l'IS, de l'IMF et de la TVA"
    default_value = True

    def formula(entreprise, period, parameters):
        tpu = entreprise("assujetti_tpu", period)
        return ~tpu


class is_theorique(Variable):
    """IS théorique = bénéfice imposable × taux IS.

    Ne tient pas compte du plancher MFP/IMF.
    Voir is_du (dans imf.py) pour le montant légalement exigible.
    Nul pour les entités non assujetties à l'IS.
    """

    value_type = float
    entity = Entreprise
    definition_period = YEAR
    label = "IS théorique (FCFA)"
    reference = "CGI Togo Art. 113 — taux 27%"
    default_value = 0.0

    def formula(entreprise, period, parameters):
        assujetti = entreprise("is_assujetti", period)
        benefice = entreprise("benefice_imposable", period)
        taux = parameters(period).impots.is_societes.taux
        return np.where(assujetti, np.maximum(0.0, benefice * taux), 0.0)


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
    reference = "CGI Togo Art. 113"
    default_value = 0.0

    def formula(entreprise, period, parameters):
        theorique = entreprise("is_theorique", period)
        declare = entreprise("is_declare", period)
        return np.maximum(0.0, theorique - declare)
