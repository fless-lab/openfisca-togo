"""Entités du système fiscal togolais.

Le droit fiscal togolais distingue :
- Employé    : entité-personne (is_person=True) — personne physique salariée
- Entreprise : entité de groupe — personne morale assujettie à TVA, IS, IMF
- Foyer      : entité de groupe — unité fiscale du ménage (extension future)

Note : OpenFisca exige au moins une entité is_person=True.
"""

from openfisca_core.entities import build_entity

# ── Employé (entité-personne) ─────────────────────────────────────────────────
Employe = build_entity(
    key="employe",
    plural="employes",
    label="Employé",
    doc="""
    Personne physique salariée, assujettie à l'IRPP prélevé à la source
    par l'employeur (retenue à la source mensuelle).
    Entité de base (is_person=True) du système OpenFisca Togo.
    """,
    is_person=True,
)

# ── Entreprise (entité de groupe) ─────────────────────────────────────────────
Entreprise = build_entity(
    key="entreprise",
    plural="entreprises",
    label="Entreprise",
    doc="""
    Personne morale (SA, SARL, entreprise individuelle…) assujettie
    à la TVA, à l'Impôt sur les Sociétés (IS) et à l'Impôt Minimum
    Forfaitaire (IMF) selon la Loi de Finances 2025 (OTR).
    """,
    roles=[
        {
            "key": "gerant",
            "plural": "gerants",
            "label": "Gérant",
            "max": 1,
        },
        {
            "key": "employe",
            "plural": "employes",
            "label": "Employé",
        },
    ],
    containing_entities=["foyer_fiscal"],
)

# ── Foyer fiscal (entité de groupe) ───────────────────────────────────────────
FoyerFiscal = build_entity(
    key="foyer_fiscal",
    plural="foyers_fiscaux",
    label="Foyer fiscal",
    doc="""
    Unité fiscale du ménage. Réservé aux extensions futures (revenus
    fonciers, revenus de capitaux mobiliers…).
    """,
    roles=[
        {
            "key": "declarant_principal",
            "plural": "declarants_principaux",
            "label": "Déclarant principal",
            "max": 1,
        },
        {
            "key": "conjoint",
            "plural": "conjoints",
            "label": "Conjoint",
            "max": 1,
        },
        {
            "key": "personne_a_charge",
            "plural": "personnes_a_charge",
            "label": "Personne à charge",
        },
    ],
)

ENTITIES = [Employe, Entreprise, FoyerFiscal]
