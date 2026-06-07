"""Tests IMF — Minimum Forfaitaire de Perception (Art. 120 CGI Togo)."""

from openfisca_core.simulation_builder import SimulationBuilder
from openfisca_togo import CountryTaxBenefitSystem


def make_simulation(ca=0, imf_dec=0, est_physique=False):
    tbs = CountryTaxBenefitSystem()
    situation = {
        "employes": {"dummy": {}},
        "entreprises": {
            "E1": {
                "gerants": ["dummy"],
                "chiffre_affaires_annuel": {"2025": ca},
                "imf_declare": {"2025": imf_dec},
                "est_entrepreneur_individuel": {"2025": est_physique},
            }
        },
    }
    return SimulationBuilder().build_from_entities(tbs, situation)


def test_imf_1pct_du_ca():
    """CA 100M FCFA → IMF théorique = 100M × 1% = 1 000 000 FCFA."""
    sim = make_simulation(ca=100_000_000)
    imf_th = sim.calculate("imf_theorique", "2025")
    assert abs(imf_th[0] - 1_000_000) < 1


def test_imf_minimum_20k():
    """CA très faible → IMF théorique = plancher 20 000 FCFA."""
    sim = make_simulation(ca=500_000)
    imf_th = sim.calculate("imf_theorique", "2025")
    assert imf_th[0] == 20_000


def test_imf_nul_si_tpu():
    """Entrepreneur individuel avec CA ≤ 60M → TPU → IMF = 0."""
    sim = make_simulation(ca=40_000_000, est_physique=True)
    imf_th = sim.calculate("imf_theorique", "2025")
    assert imf_th[0] == 0.0


def test_is_du_plancher_imf():
    """IS 0 (bénéfice nul) mais CA 200M → is_du = IMF = 200M × 1% = 2 000 000 FCFA."""
    tbs = CountryTaxBenefitSystem()
    situation = {
        "employes": {"dummy": {}},
        "entreprises": {
            "E1": {
                "gerants": ["dummy"],
                "chiffre_affaires_annuel": {"2025": 200_000_000},
                "benefice_imposable": {"2025": 0},
            }
        },
    }
    sim = SimulationBuilder().build_from_entities(tbs, situation)
    is_du = sim.calculate("is_du", "2025")
    assert abs(is_du[0] - 2_000_000) < 1


def test_ecart_imf_si_non_paiement():
    """IMF déclaré = 0 mais CA 50M → écart = 50M × 1% = 500 000 FCFA."""
    sim = make_simulation(ca=50_000_000, imf_dec=0)
    ecart = sim.calculate("imf_ecart_non_conformite", "2025")
    assert abs(ecart[0] - 500_000) < 1
