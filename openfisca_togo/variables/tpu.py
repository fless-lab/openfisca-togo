"""Taxe Professionnelle Unique (TPU) — CGI Togo, Loi de Finances 2025.

Régime d'imposition synthétique institué par Art. 128 (Chapitre V).
Applicable aux personnes physiques (entrepreneurs individuels) dont le CA
annuel est inférieur ou égal à 60 000 000 FCFA (Art. 130).

La TPU libère des impôts suivants (Art. 129) :
  - IRPP catégorie revenus d'affaires
  - Minimum forfaitaire de perception (IMF)
  - Patente
  - TVA

Deux régimes (Art. 131) :
  - Forfaitaire : CA ≤ 30 000 000 FCFA (schedule Art. 135, par activité)
  - Déclaratif  : 30 000 001 ≤ CA ≤ 60 000 000 FCFA (taux Art. 134)

Ce module modélise le régime déclaratif (Art. 134) :
  - 2% du CA pour les activités de production et de commerce
  - 8% du CA pour les prestations de services
  - Montant minimum : 20 000 FCFA

Pour le régime forfaitaire (Art. 135), le montant est établi selon des
tableaux par type d'activité — ce module applique les taux du régime
déclaratif comme approximation. Une extension future peut implémenter
les tables complètes de l'Art. 135.
"""

import numpy as np
from openfisca_core.periods import YEAR
from openfisca_core.variables import Variable

from openfisca_togo.entities import Entreprise


class est_entrepreneur_individuel(Variable):
    """L'entreprise est-elle une personne physique (entrepreneur individuel) ?

    Vrai pour les entrepreneurs individuels relevant potentiellement du régime TPU.
    Faux pour les personnes morales (SA, SARL, etc.) soumises à l'IS.
    Variable d'entrée fournie par l'utilisateur.
    """

    value_type = bool
    entity = Entreprise
    definition_period = YEAR
    label = "Personne physique / entrepreneur individuel"
    reference = "CGI Togo Art. 128 et 130"
    default_value = False


class est_prestataire_services(Variable):
    """L'activité principale est-elle une prestation de services ?

    Vrai → taux TPU 8% (Art. 134).
    Faux → taux TPU 2% (production/commerce, Art. 134).
    Variable d'entrée fournie par l'utilisateur.
    """

    value_type = bool
    entity = Entreprise
    definition_period = YEAR
    label = "Activité de prestation de services (vs. production/commerce)"
    reference = "CGI Togo Art. 134"
    default_value = False


class assujetti_tpu(Variable):
    """L'entreprise est-elle assujettie à la Taxe Professionnelle Unique (TPU) ?

    Conditions cumulatives :
      1. Être une personne physique (entrepreneur individuel)
      2. CA annuel ≤ 60 000 000 FCFA
    Les exclusions de l'Art. 129-2 (BNC, boulangers, import/export) ne sont
    pas modélisées en v0.1.0.
    """

    value_type = bool
    entity = Entreprise
    definition_period = YEAR
    label = "Assujettissement à la TPU"
    reference = "CGI Togo Art. 128 à 130"
    default_value = False

    def formula(entreprise, period, parameters):
        est_physique = entreprise("est_entrepreneur_individuel", period)
        ca = entreprise("chiffre_affaires_annuel", period)
        seuil = parameters(period).impots.tpu.seuil_assujettissement
        return est_physique & (ca <= seuil)


class tpu_regime_declaratif(Variable):
    """L'assujetti TPU est-il sous le régime déclaratif ?

    Vrai si assujetti_tpu ET CA > 30 000 000 FCFA (Art. 131-2).
    Faux si CA ≤ 30 000 000 FCFA (régime forfaitaire, Art. 131-1).
    """

    value_type = bool
    entity = Entreprise
    definition_period = YEAR
    label = "TPU — régime déclaratif (vs. forfaitaire)"
    reference = "CGI Togo Art. 131"
    default_value = False

    def formula(entreprise, period, parameters):
        assujetti = entreprise("assujetti_tpu", period)
        ca = entreprise("chiffre_affaires_annuel", period)
        seuil_dec = parameters(period).impots.tpu.seuil_regime_declaratif
        return assujetti & (ca > seuil_dec)


class tpu_theorique(Variable):
    """TPU théorique due selon le CA et la nature d'activité (FCFA).

    Régime déclaratif (Art. 134) :
      - Commerce/production : CA × 2%, minimum 20 000 FCFA
      - Services            : CA × 8%, minimum 20 000 FCFA

    Régime forfaitaire (Art. 135) : approximé par les taux du déclaratif.
    Zéro pour les entités non assujetties à la TPU.
    """

    value_type = float
    entity = Entreprise
    definition_period = YEAR
    label = "TPU théorique due (FCFA)"
    reference = "CGI Togo Art. 134 et 135"
    default_value = 0.0

    def formula(entreprise, period, parameters):
        assujetti = entreprise("assujetti_tpu", period)
        ca = entreprise("chiffre_affaires_annuel", period)
        est_services = entreprise("est_prestataire_services", period)
        p = parameters(period).impots.tpu

        taux = np.where(est_services, p.taux_services, p.taux_commerce)
        montant = np.maximum(ca * taux, p.montant_minimum)
        return np.where(assujetti, montant, 0.0)


class tpu_declare(Variable):
    """TPU effectivement déclarée par l'entreprise (FCFA)."""

    value_type = float
    entity = Entreprise
    definition_period = YEAR
    label = "TPU déclarée (FCFA)"
    default_value = 0.0


class tpu_ecart_non_conformite(Variable):
    """Écart TPU : TPU théorique - TPU déclarée (FCFA).

    Valeur positive = sous-déclaration ou non-paiement de la TPU.
    """

    value_type = float
    entity = Entreprise
    definition_period = YEAR
    label = "Écart TPU (théorique - déclarée) en FCFA"
    reference = "CGI Togo Art. 134"
    default_value = 0.0

    def formula(entreprise, period, parameters):
        theorique = entreprise("tpu_theorique", period)
        declare = entreprise("tpu_declare", period)
        return np.maximum(0.0, theorique - declare)
