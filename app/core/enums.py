from enum import Enum

class StatutCompte(str, Enum):
    actif = "actif"
    suspendu = "suspendu"
    supprime = "supprime"

class NiveauCompetence(str, Enum):
    debutant = "debutant"
    intermediaire = "intermediaire"
    avance = "avance"
    expert = "expert"

class TailleEntreprise(str, Enum):
    tpe = "tpe"
    pme = "pme"
    eti = "eti"
    grand_groupe = "grand_groupe"

class TypeStage(str, Enum):
    convention = "convention"
    pfe = "pfe"
    observation = "observation"
    alternance = "alternance"

class StatutOffre(str, Enum):
    brouillon = "brouillon"
    active = "active"
    fermee = "fermee"
    expiree = "expiree"

class StatutCandidature(str, Enum):
    en_attente = "en_attente"
    vue = "vue"
    presele = "presele"
    entretien = "entretien"
    acceptee = "acceptee"
    refusee = "refusee"

class TypeEntretien(str, Enum):
    presentiel = "presentiel"
    visio = "visio"
    telephone = "telephone"

class StatutEntretien(str, Enum):
    planifie = "planifie"
    realise = "realise"
    annule = "annule"

class TypeCompte(str, Enum):
    utilisateur = "utilisateur"
    entreprise = "entreprise"

class RoleAdmin(str, Enum):
    super_admin = "super_admin"
    moderateur = "moderateur"