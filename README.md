# OpenFisca Togo

[![License: AGPL v3](https://img.shields.io/badge/License-AGPL%20v3-blue.svg)](https://www.gnu.org/licenses/agpl-3.0)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/)

Modélisation du système fiscal togolais avec [OpenFisca](https://openfisca.org), basée sur la **Loi de Finances 2025** (Loi n°2024-007 du 30 décembre 2024 — Office Togolais des Recettes, OTR).

Ce package est un **Rules as Code (RaC)** autonome, indépendant, réutilisable par quiconque. Il est développé par [Togo DataLab](https://github.com/fless-lab) et vise à rejoindre l'écosystème officiel [OpenFisca](https://openfisca.org) — de la même façon qu'OpenFisca-France est maintenu par des équipes nationales avant d'être transféré à l'organisation OpenFisca centrale.

---

## Règles fiscales modélisées (v0.1.0)

L'objectif n'est pas de couvrir l'intégralité du CGI mais de modéliser quelques règles critiques **de manière complète et correcte** — avec paramètres versionnés, tests, et documentation des articles sources.

| Règle | Variables | Référence CGI | Taux / Seuil |
|---|---|---|---|
| **TVA** | `tva_assujettie`, `tva_theorique`, `tva_ecart_non_conformite` | Art. 172–177 | 18% ; seuil 60M FCFA (→100M au 1er janv. 2025) |
| **IS** | `is_assujetti`, `is_theorique`, `is_du`, `is_ecart_non_conformite` | Art. 113 | 27% du bénéfice imposable |
| **IMF** (MFP) | `imf_theorique`, `imf_ecart_non_conformite` | Art. 120 | 1% du CA HT, min. 20 000 FCFA |
| **IRPP** | `irpp_theorique`, `irpp_ecart_non_conformite` | Barème progressif | 0 % → 8 % → 15 % → 23 % → 35 % |
| **TPU** | `assujetti_tpu`, `tpu_theorique`, `tpu_ecart_non_conformite` | Art. 128–140 | Commerce 2%, Services 8% ; CA ≤ 60M FCFA |

> La TPU (Taxe Professionnelle Unique, art. 128) libère l'entrepreneur individuel de l'IS, de l'IMF, de la TVA et de la Patente (art. 129).

---

## Installation

```bash
git clone https://github.com/fless-lab/openfisca-togo
cd openfisca-togo
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

## Tests

```bash
python -m pytest openfisca_togo/tests/ -v
```

34 tests couvrant les 5 règles (assujettissement, montants théoriques, écarts de conformité, barème progressif IRPP, régimes TPU forfaitaire/déclaratif).

## API locale (OpenFisca Web API)

```bash
openfisca serve --port 5000 --country-package openfisca_togo
curl http://localhost:5000/spec
```

---

## Structure du package

```
openfisca_togo/
├── entities.py              # Employe (personne), Entreprise, FoyerFiscal
├── variables/
│   ├── tva.py               # TVA — Art. 172–177
│   ├── impot_societes.py    # IS — Art. 86–113
│   ├── imf.py               # Minimum Forfaitaire de Perception — Art. 120
│   ├── irpp.py              # IRPP (retenue à la source) — barème progressif
│   └── tpu.py               # TPU — Art. 128–140
└── parameters/impots/
    ├── tva/                 # seuil_assujettissement.yaml, taux.yaml
    ├── is_societes/         # taux.yaml (27%)
    ├── imf/                 # taux.yaml (1%), montant_minimum.yaml (20 000 FCFA)
    ├── irpp/                # tranches.yaml (barème 5 tranches)
    └── tpu/                 # seuils, taux_commerce.yaml, taux_services.yaml
```

---

## Sources

- Code Général des Impôts et Livre des Procédures Fiscales — OTR 2025
- Loi de Finances 2025 (Loi n°2024-007 du 30 décembre 2024)
- [OpenFisca Country Template](https://github.com/openfisca/country-template)
- [Documentation OpenFisca](https://openfisca.org/doc)

## Licence

[AGPL-3.0](LICENSE) — Togo DataLab / Abdou-Raouf Atarmla
