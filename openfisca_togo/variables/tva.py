"""Taxe sur la Valeur Ajoutée (TVA) — CGI Togo, Loi de Finances 2025.

Règles modélisées :
- Assujettissement : CA annuel > seuil (60M FCFA avant 2025, 100M après)
- Montant TVA due : CA_ttc * taux / (1 + taux)   [si assujetti]
- Non-conformité  : TVA déclarée < TVA théorique
"""

import numpy as np
from openfisca_core.periods import YEAR
from openfisca_core.variables import Variable
from openfisca_core.indexed_enums import Enum

from openfisca_togo.entities import Entreprise


class chiffre_affaires_annuel(Variable):
    """Chiffre d'affaires annuel déclaré (en FCFA)."""

    value_type = float
    entity = Entreprise
    definition_period = YEAR
    label = "Chiffre d'affaires annuel déclaré (FCFA)"
    reference = "CGI Togo — base de calcul TVA / IS / IMF"
    default_value = 0.0


class tva_assujettie(Variable):
    """L'entreprise est-elle assujettie à la TVA ?

    Vrai si le CA annuel dépasse le seuil légal en vigueur.
    Le seuil est passé de 60M à 100M FCFA au 1er janvier 2025.

    >>> from openfisca_togo import CountryTaxBenefitSystem
    >>> tbs = CountryTaxBenefitSystem()
    >>> tbs is not None
    True
    """

    value_type = bool
    entity = Entreprise
    definition_period = YEAR
    label = "Assujettissement à la TVA"
    reference = "Loi de Finances 2025 — OTR"
    default_value = False

    def formula(entreprise, period, parameters):
        ca = entreprise("chiffre_affaires_annuel", period)
        seuil = parameters(period).impots.tva.seuil_assujettissement
        return ca > seuil


class tva_theorique(Variable):
    """Montant de TVA théorique dû selon le CA déclaré (FCFA).

    Calculé uniquement pour les entreprises assujetties.
    Formule : TVA = CA_ht * taux, où CA_ht = CA_ttc / (1 + taux).
    """

    value_type = float
    entity = Entreprise
    definition_period = YEAR
    label = "TVA théorique due (FCFA)"
    reference = "CGI Togo art. 205 — taux 18%"
    default_value = 0.0

    def formula(entreprise, period, parameters):
        ca = entreprise("chiffre_affaires_annuel", period)
        assujettie = entreprise("tva_assujettie", period)
        taux = parameters(period).impots.tva.taux
        # CA est supposé HT dans ce modèle (déclaration professionnelle)
        tva = ca * taux
        return np.where(assujettie, tva, 0.0)


class tva_declaree(Variable):
    """Montant de TVA effectivement déclaré par l'entreprise (FCFA)."""

    value_type = float
    entity = Entreprise
    definition_period = YEAR
    label = "TVA déclarée par l'entreprise (FCFA)"
    reference = "Déclaration TVA mensuelle — OTR"
    default_value = 0.0


class tva_ecart_non_conformite(Variable):
    """Écart de non-conformité TVA : TVA théorique - TVA déclarée (FCFA).

    Valeur positive = sous-déclaration.
    Valeur nulle ou négative = conforme (ou sur-déclaration).
    Signal principal utilisé par RSI pour le scoring NC_j1.
    """

    value_type = float
    entity = Entreprise
    definition_period = YEAR
    label = "Écart TVA (théorique - déclarée) en FCFA"
    default_value = 0.0

    def formula(entreprise, period, parameters):
        theorique = entreprise("tva_theorique", period)
        declaree = entreprise("tva_declaree", period)
        return np.maximum(0.0, theorique - declaree)
