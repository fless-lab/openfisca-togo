"""OpenFisca Togo — Modélisation du système fiscal togolais.

Basé sur la Loi de Finances 2025 (Loi n°2024-007 du 30 décembre 2024).
Source: Office Togolais des Recettes (OTR).
"""

import os

from openfisca_core.taxbenefitsystems import TaxBenefitSystem

from openfisca_togo.entities import ENTITIES

COUNTRY_DIR = os.path.dirname(os.path.abspath(__file__))


def CountryTaxBenefitSystem():  # noqa: N802
    """Instancie le système fiscal togolais avec variables et paramètres."""
    tbs = TaxBenefitSystem(ENTITIES)
    tbs.add_variables_from_directory(os.path.join(COUNTRY_DIR, "variables"))
    tbs.load_parameters(os.path.join(COUNTRY_DIR, "parameters"))
    return tbs
