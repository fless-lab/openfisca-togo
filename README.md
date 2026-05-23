# OpenFisca Togo

[![License: AGPL v3](https://img.shields.io/badge/License-AGPL%20v3-blue.svg)](https://www.gnu.org/licenses/agpl-3.0)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/)

Modélisation du système fiscal togolais avec [OpenFisca](https://openfisca.org), basée sur la **Loi de Finances 2025** (Loi n°2024-007 du 30 décembre 2024 — Office Togolais des Recettes, OTR).

Ce package est développé par [Beyond Borders](https://github.com/beyond-borders-org) et destiné à rejoindre l'écosystème officiel OpenFisca.

---

## Règles fiscales modélisées

| Règle | Variable clé | Paramètre |
|---|---|---|
| TVA | `tva_assujettie`, `tva_theorique` | Taux 18%, seuil 60M→100M FCFA (2025) |
| IS | `is_theorique`, `is_du` | Taux 29% |
| IMF | `imf_theorique` | 0.1% CA, min 500 000 FCFA |
| Secteur informel | `tpi_theorique` | TPI 5% forfaitaire |
| IRPP | `irpp_theorique` | Barème progressif 0–35% |

---

## Installation

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

## Tests

```bash
python -m pytest openfisca_togo/tests/ -v
```

## API locale

```bash
openfisca serve --port 5000 --country-package openfisca_togo
curl http://localhost:5000/spec
```

---

## Lien avec RSI (Rule-State Inference)

Ce package constitue la couche **Rules as Code** du framework RSI
([Atarmla, TRUST-AI @ IJCAI 2026](https://github.com/beyond-borders-org/rsi)).

Le changement de seuil TVA (60M→100M FCFA au 1er janvier 2025) est l'événement-clé
modélisé pour estimer le drift paramétrique δᵢ dans RSI.

```
openfisca-togo (RaC)
      ↓  priors structurés
RSI (CAVI)
      ↓  posteriors
Scores NC_j, drift δᵢ, culture η
```

---

## Structure

```
openfisca_togo/
├── entities.py              # Entreprise, Employé, Foyer fiscal
├── variables/
│   ├── tva.py               # TVA 18% — seuil révisé 2025
│   ├── impot_societes.py    # IS 29%
│   ├── imf.py               # Impôt Minimum Forfaitaire
│   ├── secteur_informel.py  # TPI secteur informel
│   └── irpp.py              # Barème progressif IRPP
├── parameters/
│   └── impots/              # YAML datés (seuils, taux, barèmes)
├── tests/
│   └── test_tva.py          # 6 tests TVA dont le cas §4 du paper RSI
└── situation_examples/      # JSON d'exemple pour l'API
```

---

## Sources

- OTR — Loi n°2024-007 du 30 décembre 2024 (Loi de Finances 2025)
- Code Général des Impôts du Togo (CGI)
- [OpenFisca Country Template](https://github.com/openfisca/country-template)

## Licence

[AGPL-3.0](LICENSE) — Beyond Borders / Abdou-Raouf Atarmla
