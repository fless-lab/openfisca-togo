"""Tests des réformes du seuil TVA — OpenFisca Togo."""

from openfisca_core.simulation_builder import SimulationBuilder
from openfisca_togo import CountryTaxBenefitSystem
from openfisca_togo.reforms.revision_seuil_tva_2025 import (
    seuil_abaisse_40m,
    seuil_maintenu_60m,
    seuil_rehausse_120m,
)


def _sim(tbs, ca_2025=72_000_000):
    situation = {
        "employes": {"g": {}},
        "entreprises": {
            "E": {
                "gerants": ["g"],
                "chiffre_affaires_annuel": {"2025": ca_2025},
                "tva_declaree": {"2025": 0},
            }
        },
    }
    return SimulationBuilder().build_from_entities(tbs, situation)


def test_baseline_lf2025_seuil_100m():
    """Baseline LF2025 : seuil 100M → CA 72M non assujetti."""
    sim = _sim(CountryTaxBenefitSystem())
    assert sim.calculate("tva_assujettie", "2025")[0] == False  # noqa: E712
    assert sim.calculate("tva_ecart_non_conformite", "2025")[0] == 0.0


def test_contrefactuel_seuil_60m():
    """Contrefactuel 60M : CA 72M devient assujetti, écart = 12.96M FCFA."""
    tbs = seuil_maintenu_60m(CountryTaxBenefitSystem())
    sim = _sim(tbs)
    assert sim.calculate("tva_assujettie", "2025")[0] == True  # noqa: E712
    ecart = sim.calculate("tva_ecart_non_conformite", "2025")[0]
    assert abs(ecart - 12_960_000) < 10


def test_alternatif_seuil_120m():
    """Alternatif 120M : CA 105M non assujetti."""
    tbs = seuil_rehausse_120m(CountryTaxBenefitSystem())
    sim = _sim(tbs, ca_2025=105_000_000)
    assert sim.calculate("tva_assujettie", "2025")[0] == False  # noqa: E712


def test_alternatif_seuil_40m():
    """Alternatif 40M : CA 55M devient assujetti."""
    tbs = seuil_abaisse_40m(CountryTaxBenefitSystem())
    sim = _sim(tbs, ca_2025=55_000_000)
    assert sim.calculate("tva_assujettie", "2025")[0] == True  # noqa: E712


def test_reformes_2025_sans_effet_en_2024():
    """Les réformes 2025 ne modifient pas le comportement en 2024."""
    tbs_reel = CountryTaxBenefitSystem()
    tbs_cf = seuil_maintenu_60m(CountryTaxBenefitSystem())
    situation = {
        "employes": {"g": {}},
        "entreprises": {
            "E": {
                "gerants": ["g"],
                "chiffre_affaires_annuel": {"2024": 72_000_000, "2025": 72_000_000},
                "tva_declaree": {"2024": 0, "2025": 0},
            }
        },
    }
    sim_reel = SimulationBuilder().build_from_entities(tbs_reel, situation)
    sim_cf = SimulationBuilder().build_from_entities(tbs_cf, situation)

    assert sim_reel.calculate("tva_assujettie", "2024")[0] == True  # noqa: E712
    assert sim_cf.calculate("tva_assujettie", "2024")[0] == True  # noqa: E712
    assert sim_reel.calculate("tva_assujettie", "2025")[0] == False  # noqa: E712
    assert sim_cf.calculate("tva_assujettie", "2025")[0] == True  # noqa: E712
