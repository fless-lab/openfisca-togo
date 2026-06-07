"""Tests IRPP — Impôt sur le Revenu des Personnes Physiques (CGI Togo)."""

from openfisca_core.simulation_builder import SimulationBuilder
from openfisca_togo import CountryTaxBenefitSystem


def make_simulation(salaire=0, irpp_retenu=0):
    tbs = CountryTaxBenefitSystem()
    situation = {
        "employes": {
            "E1": {
                "salaire_annuel_brut": {"2025": salaire},
                "irpp_retenu_a_la_source": {"2025": irpp_retenu},
            }
        },
        "entreprises": {
            "ENT": {
                "gerants": ["E1"],
            }
        },
    }
    return SimulationBuilder().build_from_entities(tbs, situation)


def test_irpp_nul_en_dessous_seuil():
    """Salaire 900 000 FCFA → tranche 0% → IRPP = 0."""
    sim = make_simulation(salaire=900_000)
    irpp = sim.calculate("irpp_theorique", "2025")
    assert irpp[0] == 0.0


def test_irpp_tranche_8pct():
    """Salaire 1 350 000 FCFA → 0% sur 900 000 + 8% sur (1 350 000 - 900 000) = 36 000 FCFA."""
    sim = make_simulation(salaire=1_350_000)
    irpp = sim.calculate("irpp_theorique", "2025")
    assert abs(irpp[0] - 36_000) < 1


def test_irpp_tranche_15pct():
    """Salaire 2 400 000 FCFA → 0 + 8% sur 900 000 + 15% sur 600 000 = 162 000 FCFA."""
    sim = make_simulation(salaire=2_400_000)
    irpp = sim.calculate("irpp_theorique", "2025")
    expected = 0 + 0.08 * (1_800_000 - 900_000) + 0.15 * (2_400_000 - 1_800_000)
    assert abs(irpp[0] - expected) < 1


def test_irpp_tranche_35pct():
    """Salaire 10M FCFA → calcul des 5 tranches."""
    sim = make_simulation(salaire=10_000_000)
    irpp = sim.calculate("irpp_theorique", "2025")
    expected = (
        0.08 * (1_800_000 - 900_000)
        + 0.15 * (3_000_000 - 1_800_000)
        + 0.23 * (6_000_000 - 3_000_000)
        + 0.35 * (10_000_000 - 6_000_000)
    )
    assert abs(irpp[0] - expected) < 10  # tolérance float32


def test_ecart_irpp_si_conforme():
    """IRPP retenu = IRPP théorique → écart = 0."""
    sim = make_simulation(salaire=1_350_000, irpp_retenu=36_000)
    ecart = sim.calculate("irpp_ecart_non_conformite", "2025")
    assert abs(ecart[0]) < 1


def test_ecart_irpp_si_sous_retenue():
    """IRPP retenu = 0, salaire 1 350 000 → écart = 36 000 FCFA."""
    sim = make_simulation(salaire=1_350_000, irpp_retenu=0)
    ecart = sim.calculate("irpp_ecart_non_conformite", "2025")
    assert abs(ecart[0] - 36_000) < 1
