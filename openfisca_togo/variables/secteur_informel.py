"""Taxe Professionnelle sur le secteur informel (TPI) — CGI Togo.

Applicable aux entreprises dont le CA est inférieur au seuil d'assujettissement
à la TVA (régime du forfait). Alternative à l'IS pour les très petites structures.
"""

import numpy as np
from openfisca_core.periods import YEAR
from openfisca_core.variables import Variable

from openfisca_togo.entities import Entreprise


class releve_secteur_informel(Variable):
    """L'entreprise relève-t-elle du secteur informel / régime du forfait ?

    Vrai si l'entreprise n'est pas assujettie à la TVA.
    """

    value_type = bool
    entity = Entreprise
    definition_period = YEAR
    label = "Relève du secteur informel (régime forfait)"
    default_value = False

    def formula(entreprise, period, parameters):
        assujettie_tva = entreprise("tva_assujettie", period)
        return ~assujettie_tva


class tpi_theorique(Variable):
    """Taxe Professionnelle Informelle théorique = CA × taux_tpi.

    Due uniquement pour les entreprises du secteur informel.
    """

    value_type = float
    entity = Entreprise
    definition_period = YEAR
    label = "TPI théorique (FCFA)"
    reference = "CGI Togo — régime du forfait"
    default_value = 0.0

    def formula(entreprise, period, parameters):
        ca = entreprise("chiffre_affaires_annuel", period)
        informel = entreprise("releve_secteur_informel", period)
        taux = parameters(period).impots.secteur_informel.taux_tpi
        return np.where(informel, ca * taux, 0.0)


class tpi_declare(Variable):
    """TPI effectivement déclarée (FCFA)."""

    value_type = float
    entity = Entreprise
    definition_period = YEAR
    label = "TPI déclarée (FCFA)"
    default_value = 0.0


class tpi_ecart_non_conformite(Variable):
    """Écart TPI : TPI théorique - TPI déclarée (FCFA)."""

    value_type = float
    entity = Entreprise
    definition_period = YEAR
    label = "Écart TPI (théorique - déclarée) en FCFA"
    default_value = 0.0

    def formula(entreprise, period, parameters):
        theorique = entreprise("tpi_theorique", period)
        declare = entreprise("tpi_declare", period)
        return np.maximum(0.0, theorique - declare)
