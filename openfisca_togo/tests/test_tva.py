"""Tests TVA — OpenFisca Togo."""

from openfisca_core.simulation_builder import SimulationBuilder
from openfisca_togo import CountryTaxBenefitSystem


def make_simulation(ca_2024=0, ca_2025=0, tva_dec_2024=0, tva_dec_2025=0):
    """Construit une simulation minimale avec une seule entreprise.

    Note OpenFisca : au moins un `employe` (entité-personne) doit être
    présent dans toute situation, même si on ne calcule que des variables
    d'entreprise.
    """
    tbs = CountryTaxBenefitSystem()
    situation = {
        "employes": {
            "dummy": {}  # employé vide — requis par OpenFisca
        },
        "entreprises": {
            "E1": {
                "gerants": ["dummy"],
                "chiffre_affaires_annuel": {
                    "2024": ca_2024,
                    "2025": ca_2025,
                },
                "tva_declaree": {
                    "2024": tva_dec_2024,
                    "2025": tva_dec_2025,
                },
            }
        },
    }
    return SimulationBuilder().build_from_entities(tbs, situation)


def test_seuil_tva_avant_2025():
    """Avant 2025, seuil = 60M FCFA. CA 72M FCFA → assujetti."""
    sim = make_simulation(ca_2024=72_000_000)
    result = sim.calculate("tva_assujettie", "2024")
    assert result[0] == True  # noqa: E712


def test_seuil_tva_apres_2025():
    """Après 2025, seuil = 100M FCFA. CA 72M FCFA → NON assujetti."""
    sim = make_simulation(ca_2025=72_000_000)
    result = sim.calculate("tva_assujettie", "2025")
    assert result[0] == False  # noqa: E712


def test_tva_theorique_200m():
    """CA 200M FCFA → TVA théorique = 200M × 18% = 36M FCFA."""
    sim = make_simulation(ca_2025=200_000_000)
    tva_th = sim.calculate("tva_theorique", "2025")
    assert abs(tva_th[0] - 36_000_000) < 1


def test_ecart_zero_si_conforme():
    """TVA déclarée == TVA théorique → écart = 0."""
    sim = make_simulation(ca_2025=200_000_000, tva_dec_2025=36_000_000)
    ecart = sim.calculate("tva_ecart_non_conformite", "2025")
    assert ecart[0] == 0.0


def test_ecart_positif_si_sous_declaration():
    """CA 200M, TVA déclarée 0 → écart = 36M FCFA (non-conformité totale)."""
    sim = make_simulation(ca_2025=200_000_000, tva_dec_2025=0)
    ecart = sim.calculate("tva_ecart_non_conformite", "2025")
    assert abs(ecart[0] - 36_000_000) < 1


def test_cas_rsi_paper():
    """Cas §4 du paper RSI : CA 72M, TVA déclarée 0.

    En 2024 (seuil=60M) → assujettie, écart = 72M*18% = 12.96M FCFA.
    En 2025 (seuil=100M) → non assujettie, écart = 0 (plus assujettie).
    """
    sim_2024 = make_simulation(ca_2024=72_000_000, tva_dec_2024=0)
    sim_2025 = make_simulation(ca_2025=72_000_000, tva_dec_2025=0)

    ecart_2024 = sim_2024.calculate("tva_ecart_non_conformite", "2024")
    ecart_2025 = sim_2025.calculate("tva_ecart_non_conformite", "2025")

    assert abs(ecart_2024[0] - 12_960_000) < 10  # float32 precision
    assert ecart_2025[0] == 0.0  # plus assujettie après révision du seuil
