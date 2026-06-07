"""Tests TPU — Taxe Professionnelle Unique (Arts. 128–140 CGI Togo)."""

from openfisca_core.simulation_builder import SimulationBuilder
from openfisca_togo import CountryTaxBenefitSystem


def make_simulation(ca=0, est_physique=True, est_services=False, tpu_dec=0):
    tbs = CountryTaxBenefitSystem()
    situation = {
        "employes": {"dummy": {}},
        "entreprises": {
            "E1": {
                "gerants": ["dummy"],
                "chiffre_affaires_annuel": {"2025": ca},
                "est_entrepreneur_individuel": {"2025": est_physique},
                "est_prestataire_services": {"2025": est_services},
                "tpu_declare": {"2025": tpu_dec},
            }
        },
    }
    return SimulationBuilder().build_from_entities(tbs, situation)


def test_assujetti_tpu_si_physique_et_ca_inferieur_60m():
    """Entrepreneur individuel, CA 40M FCFA → assujetti à la TPU."""
    sim = make_simulation(ca=40_000_000, est_physique=True)
    assert sim.calculate("assujetti_tpu", "2025")[0] == True  # noqa: E712


def test_non_assujetti_tpu_si_personne_morale():
    """Personne morale (SARL) → non assujettie à la TPU."""
    sim = make_simulation(ca=40_000_000, est_physique=False)
    assert sim.calculate("assujetti_tpu", "2025")[0] == False  # noqa: E712


def test_non_assujetti_tpu_si_ca_superieur_60m():
    """Entrepreneur individuel, CA 80M FCFA → CA > 60M → hors TPU."""
    sim = make_simulation(ca=80_000_000, est_physique=True)
    assert sim.calculate("assujetti_tpu", "2025")[0] == False  # noqa: E712


def test_regime_declaratif_si_ca_entre_30m_et_60m():
    """CA 45M FCFA → régime déclaratif (Art. 131-2)."""
    sim = make_simulation(ca=45_000_000, est_physique=True)
    assert sim.calculate("tpu_regime_declaratif", "2025")[0] == True  # noqa: E712


def test_regime_forfaitaire_si_ca_inferieur_30m():
    """CA 20M FCFA → régime forfaitaire (Art. 131-1)."""
    sim = make_simulation(ca=20_000_000, est_physique=True)
    assert sim.calculate("tpu_regime_declaratif", "2025")[0] == False  # noqa: E712


def test_tpu_commerce_2pct():
    """CA 50M FCFA, activité commerce → TPU = 50M × 2% = 1 000 000 FCFA."""
    sim = make_simulation(ca=50_000_000, est_physique=True, est_services=False)
    tpu_th = sim.calculate("tpu_theorique", "2025")
    assert abs(tpu_th[0] - 1_000_000) < 1


def test_tpu_services_8pct():
    """CA 50M FCFA, prestation de services → TPU = 50M × 8% = 4 000 000 FCFA."""
    sim = make_simulation(ca=50_000_000, est_physique=True, est_services=True)
    tpu_th = sim.calculate("tpu_theorique", "2025")
    assert abs(tpu_th[0] - 4_000_000) < 1


def test_tpu_minimum_20k():
    """CA très faible → TPU = plancher 20 000 FCFA."""
    sim = make_simulation(ca=100_000, est_physique=True, est_services=False)
    tpu_th = sim.calculate("tpu_theorique", "2025")
    assert tpu_th[0] == 20_000


def test_tpu_nulle_si_non_assujetti():
    """Personne morale → non assujettie TPU → tpu_theorique = 0."""
    sim = make_simulation(ca=40_000_000, est_physique=False)
    tpu_th = sim.calculate("tpu_theorique", "2025")
    assert tpu_th[0] == 0.0


def test_ecart_tpu_conforme():
    """TPU déclarée == TPU théorique → écart = 0."""
    sim = make_simulation(ca=50_000_000, est_physique=True, tpu_dec=1_000_000)
    ecart = sim.calculate("tpu_ecart_non_conformite", "2025")
    assert abs(ecart[0]) < 1


def test_ecart_tpu_sous_declaration():
    """TPU déclarée = 0, CA 50M commerce → écart = 1 000 000 FCFA."""
    sim = make_simulation(ca=50_000_000, est_physique=True, tpu_dec=0)
    ecart = sim.calculate("tpu_ecart_non_conformite", "2025")
    assert abs(ecart[0] - 1_000_000) < 1
