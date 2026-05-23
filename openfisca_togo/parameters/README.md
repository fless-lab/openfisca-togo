# Paramètres fiscaux — OpenFisca Togo

Tous les paramètres sont des séries temporelles au format YAML.
Un paramètre peut changer de valeur à une date donnée (ex: le seuil TVA).

## Structure

```
impots/
├── tva/
│   ├── taux.yaml                    # 18%
│   └── seuil_assujettissement.yaml  # 60M→100M FCFA (2025)
├── is/
│   └── taux.yaml                    # 29%
├── imf/
│   ├── taux.yaml                    # 0.1% du CA
│   └── montant_minimum.yaml         # 500 000 FCFA
├── irpp/
│   └── tranches.yaml                # Barème progressif
└── secteur_informel/
    └── taux_tpi.yaml                # 5% forfaitaire
```

## Source

Office Togolais des Recettes (OTR) — Loi n°2024-007 du 30 décembre 2024
portant Loi de Finances pour l'exercice 2025.
