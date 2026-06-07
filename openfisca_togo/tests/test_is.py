"""Tests IS — Impôt sur les Sociétés (Art. 113 CGI Togo)."""

from openfisca_core.simulation_builder import SimulationBuilder
from openfisca_togo import CountryTaxBenefitSystem


def make_simulation(benefice=0, is_dec=0, est_physique=False):
    tbs = CountryTaxBenefitSystem()
    situation = {
        "employes": {"dummy": {}},
        "entreprises": {
            "E1": {
                "gerants": ["dummy"],
                "benefice_imposable": {"2025": benefice},
                "is_declare": {"2025": is_dec},
                "est_entrepreneur_individuel": {"2025": est_physique},
            }
        },
    }
    return SimulationBuilder().build_from_entities(tbs, situation)


def test_taux_is_27_pct():
    """Bénéfice 10M FCFA → IS théorique = 10M × 27% = 2 700 000 FCFA."""
    sim = make_simulation(benefice=10_000_000)
    is_th = sim.calculate("is_theorique", "2025")
    assert abs(is_th[0] - 2_700_000) < 1


def test_is_nul_si_benefice_nul():
    """Bénéfice nul → IS théorique = 0."""
    sim = make_simulation(benefice=0)
    is_th = sim.calculate("is_theorique", "2025")
    assert is_th[0] == 0.0


def test_is_nul_si_benefice_negatif():
    """Bénéfice négatif (déficit) → IS théorique = 0 (pas de remboursement)."""
    sim = make_simulation(benefice=-5_000_000)
    is_th = sim.calculate("is_theorique", "2025")
    assert is_th[0] == 0.0


def test_ecart_zero_si_conforme():
    """IS déclaré == IS théorique → écart = 0."""
    sim = make_simulation(benefice=10_000_000, is_dec=2_700_000)
    ecart = sim.calculate("is_ecart_non_conformite", "2025")
    assert abs(ecart[0]) < 1


def test_ecart_positif_si_sous_declaration():
    """IS déclaré = 0 alors que bénéfice = 10M → écart = 2 700 000 FCFA."""
    sim = make_simulation(benefice=10_000_000, is_dec=0)
    ecart = sim.calculate("is_ecart_non_conformite", "2025")
    assert abs(ecart[0] - 2_700_000) < 1


def test_non_assujetti_si_entrepreneur_individuel_tpu():
    """Entrepreneur individuel avec CA ≤ 60M → assujetti_tpu=True → is_assujetti=False."""
    tbs = CountryTaxBenefitSystem()
    situation = {
        "employes": {"dummy": {}},
        "entreprises": {
            "E1": {
                "gerants": ["dummy"],
                "est_entrepreneur_individuel": {"2025": True},
                "chiffre_affaires_annuel": {"2025": 40_000_000},
                "benefice_imposable": {"2025": 5_000_000},
            }
        },
    }
    sim = SimulationBuilder().build_from_entities(tbs, situation)
    assujetti = sim.calculate("is_assujetti", "2025")
    is_th = sim.calculate("is_theorique", "2025")
    assert assujetti[0] == False  # noqa: E712
    assert is_th[0] == 0.0
