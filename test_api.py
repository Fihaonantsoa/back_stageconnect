import requests
import json
from pprint import pprint
from datetime import datetime, timezone, timedelta
from uuid import UUID
import time

BASE_URL = "http://localhost:8000/api/v1"

def print_response(resp, step_name=""):
    """Affiche la réponse de manière lisible."""
    print(f"\n--- {step_name} ---")
    print(f"Status: {resp.status_code}")
    try:
        data = resp.json()
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return data
    except Exception as e:
        print(f"⚠️  Réponse non-JSON: {resp.text[:500]}")
        return None

def get_timestamp_future(minutes=10):
    """Génère un timestamp dans le futur."""
    future = datetime.now(timezone.utc) + timedelta(minutes=minutes)
    return future.isoformat().replace('+00:00', 'Z')

def generate_unique_email(prefix="test"):
    """Génère un email unique basé sur le timestamp."""
    timestamp = int(datetime.now().timestamp())
    return f"{prefix}.{timestamp}@example.com"

# ==========================================
# VARIABLES GLOBALES POUR LES IDS ET EMAILS
# ==========================================
user_email = None
user_id = None
candidat_token = None
headers_candidat = {}
entreprise_email = None
entreprise_id = None
entreprise_token = None
headers_entreprise = {}
offre_id = None
cv_id = None
candidature_id = None
entretien_id = None
message_id = None
competence_id = None
notification_id = None

# ==========================================
# 1. INSCRIPTION CANDIDAT
# ==========================================
print("\n" + "="*60)
print("1. INSCRIPTION CANDIDAT")
print("="*60)
user_email = generate_unique_email("candidat")
print(f"📧 Email candidat: {user_email}")

r = requests.post(f"{BASE_URL}/auth/register/utilisateur", json={
    "nom": "Test",
    "prenom": "Complet",
    "email": user_email,
    "mot_de_passe": "Test123!",
    "telephone": "0612345678",
    "ville": "Paris"
})
data = print_response(r, "Inscription candidat")
if r.status_code == 201:
    user_id = data["id"]
    print(f"✅ Candidat créé avec ID: {user_id}")
else:
    print("❌ Arrêt du test")
    exit()

# ==========================================
# 2. LOGIN CANDIDAT
# ==========================================
print("\n" + "="*60)
print("2. LOGIN CANDIDAT")
print("="*60)
r = requests.post(f"{BASE_URL}/auth/login", json={
    "email": user_email,  # Utiliser le même email que l'inscription
    "mot_de_passe": "Test123!",
    "type_compte": "utilisateur"
})
data = print_response(r, "Login candidat")
if r.status_code == 200:
    candidat_token = data["access_token"]
    headers_candidat = {"Authorization": f"Bearer {candidat_token}"}
    print("✅ Token candidat obtenu")
else:
    print("❌ Arrêt du test")
    exit()

# ==========================================
# 3. INSCRIPTION ENTREPRISE
# ==========================================
print("\n" + "="*60)
print("3. INSCRIPTION ENTREPRISE")
print("="*60)
entreprise_email = generate_unique_email("entreprise")
print(f"📧 Email entreprise: {entreprise_email}")

r = requests.post(f"{BASE_URL}/auth/register/entreprise", json={
    "nom_entreprise": "Test Corp",
    "email": entreprise_email,
    "mot_de_passe": "Enterprise123!",
    "secteur_activite": "Informatique",
    "ville": "Lyon"
})
data = print_response(r, "Inscription entreprise")
if r.status_code == 201:
    entreprise_id = data["id"]
    print(f"✅ Entreprise créée avec ID: {entreprise_id}")
else:
    print("❌ Arrêt du test")
    exit()

# ==========================================
# 4. LOGIN ENTREPRISE
# ==========================================
print("\n" + "="*60)
print("4. LOGIN ENTREPRISE")
print("="*60)
r = requests.post(f"{BASE_URL}/auth/login", json={
    "email": entreprise_email,  # Utiliser le même email que l'inscription
    "mot_de_passe": "Enterprise123!",
    "type_compte": "entreprise"
})
data = print_response(r, "Login entreprise")
if r.status_code == 200:
    entreprise_token = data["access_token"]
    headers_entreprise = {"Authorization": f"Bearer {entreprise_token}"}
    print("✅ Token entreprise obtenu")
else:
    print("❌ Arrêt du test")
    exit()

# ==========================================
# 5. CRÉER UNE OFFRE
# ==========================================
print("\n" + "="*60)
print("5. CRÉER UNE OFFRE")
print("="*60)
r = requests.post(f"{BASE_URL}/entreprises/me/offres", headers=headers_entreprise, json={
    "titre": "Stage avancé Python",
    "description": "Développement d'API avec FastAPI et SQLAlchemy",
    "domaine": "Informatique",
    "type_stage": "alternance",
    "duree_mois": 12,
    "date_debut": "2026-01-01",
    "date_limite_candidature": "2025-12-01",
    "lieu": "Lyon",
    "remunere": True,
    "remuneration_montant": 800.00,
    "nombre_postes": 3
})
data = print_response(r, "Création offre")
if r.status_code == 201:
    offre_id = data["id"]
    print(f"✅ Offre créée avec ID: {offre_id}")
else:
    print("❌ Erreur création offre")
    exit()

# ==========================================
# 6. ACTIVER L'OFFRE
# ==========================================
print("\n" + "="*60)
print("6. ACTIVER L'OFFRE")
print("="*60)
r = requests.put(f"{BASE_URL}/entreprises/me/offres/{offre_id}", headers=headers_entreprise, json={
    "statut": "active"
})
data = print_response(r, "Activation offre")
if r.status_code == 200:
    print("✅ Offre activée")
else:
    print("⚠️  Erreur activation, mais on continue")

# ==========================================
# 7. AJOUTER UN CV
# ==========================================
print("\n" + "="*60)
print("7. AJOUTER UN CV")
print("="*60)
r = requests.post(f"{BASE_URL}/utilisateurs/me/cvs", headers=headers_candidat, json={
    "titre": "CV Test Complet",
    "fichier_path": "/uploads/cv_test.pdf",
    "est_principal": True
})
data = print_response(r, "Ajout CV")
if r.status_code == 201:
    cv_id = data["id"]
    print(f"✅ CV créé avec ID: {cv_id}")
else:
    print("❌ Erreur création CV")
    exit()

# ==========================================
# 8. POSTULER À L'OFFRE
# ==========================================
print("\n" + "="*60)
print("8. POSTULER À L'OFFRE")
print("="*60)
r = requests.post(f"{BASE_URL}/candidatures/offre/{offre_id}", headers=headers_candidat, json={
    "cv_id": cv_id,
    "lettre_motivation": "Je suis très motivé pour ce stage alternance."
})
data = print_response(r, "Postulation")
if r.status_code == 201:
    candidature_id = data["id"]
    print(f"✅ Candidature créée avec ID: {candidature_id}")
else:
    print("❌ Erreur postulation")
    exit()

# ==========================================
# 9. CHANGER STATUT CANDIDATURE
# ==========================================
print("\n" + "="*60)
print("9. CHANGER STATUT CANDIDATURE")
print("="*60)
r = requests.patch(f"{BASE_URL}/candidatures/{candidature_id}/statut", headers=headers_entreprise, json={
    "statut": "entretien"
})
data = print_response(r, "Changement statut en 'entretien'")
if r.status_code == 200:
    print("✅ Statut changé en 'entretien'")
else:
    print("⚠️  Erreur changement statut")

# ==========================================
# 10. PLANIFIER UN ENTRETIEN
# ==========================================
print("\n" + "="*60)
print("10. PLANIFIER UN ENTRETIEN")
print("="*60)
date_entretien = get_timestamp_future(30)
r = requests.post(
    f"{BASE_URL}/candidatures/{candidature_id}/entretien",
    headers=headers_entreprise,
    json={
        "date_entretien": date_entretien,
        "lieu_ou_lien": "https://meet.google.com/abc-def-ghi",
        "type_entretien": "visio",
        "notes": "Entretien technique sur Python et FastAPI"
    }
)
data = print_response(r, "Planification entretien")
if r.status_code == 201:
    entretien_id = data["id"]
    print(f"✅ Entretien planifié avec ID: {entretien_id}")
else:
    print("⚠️  Erreur planification entretien")

# ==========================================
# 11. FAVORIS - AJOUTER
# ==========================================
print("\n" + "="*60)
print("11. FAVORIS - AJOUTER UNE OFFRE")
print("="*60)
r = requests.post(
    f"{BASE_URL}/favoris/offre/{offre_id}",
    headers=headers_candidat
)
data = print_response(r, "Ajout favori")
if r.status_code == 201:
    print("✅ Offre ajoutée aux favoris")
elif r.status_code == 400:
    print("⚠️  Offre déjà en favori")
else:
    print(f"⚠️  Erreur ajout favori (status {r.status_code})")

# ==========================================
# 12. FAVORIS - LISTER
# ==========================================
print("\n" + "="*60)
print("12. FAVORIS - LISTER")
print("="*60)
r = requests.get(f"{BASE_URL}/favoris/me", headers=headers_candidat)
data = print_response(r, "Liste favoris")
if r.status_code == 200:
    print(f"✅ {len(data)} favoris trouvés")
else:
    print("⚠️  Erreur liste favoris")

# ==========================================
# 13. COMPÉTENCES - LISTE GLOBALE
# ==========================================
print("\n" + "="*60)
print("13. COMPÉTENCES - LISTE GLOBALE")
print("="*60)
r = requests.get(f"{BASE_URL}/utilisateurs/competences")
data = print_response(r, "Liste compétences")
if r.status_code == 200:
    print(f"✅ {len(data)} compétences trouvées")
    
    # Si aucune compétence, on en crée une
    if len(data) == 0:
        print("Création d'une compétence...")
        r = requests.post(f"{BASE_URL}/utilisateurs/competences", json={
            "nom": "Python"
        })
        comp_data = print_response(r, "Création compétence")
        if r.status_code == 201:
            competence_id = comp_data["id"]
            print(f"✅ Compétence créée avec ID: {competence_id}")
        else:
            print("⚠️  Erreur création compétence")
    else:
        competence_id = data[0]["id"]
        print(f"✅ Compétence existante trouvée avec ID: {competence_id}")
else:
    print("⚠️  Erreur liste compétences")

# ==========================================
# 14. COMPÉTENCES - ASSOCIER AU CANDIDAT
# ==========================================
print("\n" + "="*60)
print("14. COMPÉTENCES - ASSOCIER AU CANDIDAT")
print("="*60)

if competence_id:
    # Convertir l'UUID en string
    competence_id_str = str(competence_id)
    print(f"📌 Association de la compétence ID: {competence_id_str}")
    
    r = requests.post(
        f"{BASE_URL}/utilisateurs/me/competences",
        headers=headers_candidat,
        json={
            "competence_id": competence_id_str,  # String UUID
            "niveau": "avance"
        }
    )
    data = print_response(r, "Association compétence")
    if r.status_code == 201:
        print("✅ Compétence associée")
    elif r.status_code == 400 and "déjà ajoutée" in str(r.text):
        print("⚠️  Compétence déjà associée")
    else:
        print(f"⚠️  Erreur association (status {r.status_code})")
        if r.status_code == 422:
            print("   📝 Vérifiez le format de l'UUID (doit être une string)")
else:
    print("⚠️  Aucune compétence disponible pour l'association")

# ==========================================
# 15. COMPÉTENCES - LISTER CELLES DU CANDIDAT
# ==========================================
print("\n" + "="*60)
print("15. COMPÉTENCES - LISTER CELLES DU CANDIDAT")
print("="*60)
r = requests.get(f"{BASE_URL}/utilisateurs/me/competences", headers=headers_candidat)
data = print_response(r, "Compétences du candidat")
if r.status_code == 200:
    print(f"✅ {len(data)} compétences associées")
else:
    print(f"⚠️  Erreur liste compétences (status {r.status_code})")

# ==========================================
# 16. PROFIL - LECTURE
# ==========================================
print("\n" + "="*60)
print("16. PROFIL - LECTURE")
print("="*60)
r = requests.get(f"{BASE_URL}/utilisateurs/me", headers=headers_candidat)
data = print_response(r, "Lecture profil")
if r.status_code == 200:
    print("✅ Profil récupéré")
else:
    print(f"❌ Erreur lecture profil (status {r.status_code})")

# ==========================================
# 17. PROFIL - MISE À JOUR
# ==========================================
print("\n" + "="*60)
print("17. PROFIL - MISE À JOUR")
print("="*60)
r = requests.put(f"{BASE_URL}/utilisateurs/me", headers=headers_candidat, json={
    "nom": "TestModifié",
    "prenom": "CompletModifié",
    "ville": "Marseille",
    "bio": "Étudiant passionné par l'IA"
})
data = print_response(r, "Mise à jour profil")
if r.status_code == 200:
    print("✅ Profil mis à jour")
else:
    print(f"⚠️  Erreur mise à jour profil (status {r.status_code})")

# ==========================================
# 18. MESSAGES - ENVOYER UN MESSAGE
# ==========================================
print("\n" + "="*60)
print("18. MESSAGES - ENVOYER UN MESSAGE")
print("="*60)

if entreprise_id and candidature_id:
    r = requests.post(
        f"{BASE_URL}/messages/send",
        headers=headers_candidat,
        json={
            "destinataire_id": str(entreprise_id),
            "destinataire_type": "entreprise",
            "contenu": "Bonjour, je suis intéressé par le stage proposé.",
            "candidature_id": str(candidature_id)
        }
    )
    data = print_response(r, "Envoi message")
    if r.status_code == 201:
        message_id = data["id"]
        print(f"✅ Message envoyé avec ID: {message_id}")
    else:
        print(f"⚠️  Erreur envoi message (status {r.status_code})")
else:
    print("⚠️  IDs manquants pour envoyer un message")

# ==========================================
# 19. MESSAGES - LISTER LES MESSAGES REÇUS
# ==========================================
print("\n" + "="*60)
print("19. MESSAGES - LISTER LES MESSAGES REÇUS")
print("="*60)
r = requests.get(f"{BASE_URL}/messages/recus", headers=headers_candidat)
data = print_response(r, "Messages reçus")
if r.status_code == 200:
    print(f"✅ {len(data)} messages reçus")
else:
    print(f"⚠️  Erreur liste messages reçus (status {r.status_code})")

# ==========================================
# 20. MESSAGES - LISTER LES MESSAGES ENVOYÉS
# ==========================================
print("\n" + "="*60)
print("20. MESSAGES - LISTER LES MESSAGES ENVOYÉS")
print("="*60)
r = requests.get(f"{BASE_URL}/messages/envoyes", headers=headers_candidat)
data = print_response(r, "Messages envoyés")
if r.status_code == 200:
    print(f"✅ {len(data)} messages envoyés")
    if len(data) > 0 and not message_id:
        message_id = data[0]["id"]
else:
    print(f"⚠️  Erreur liste messages envoyés (status {r.status_code})")

# ==========================================
# 21. MESSAGES - MARQUER COMME LU
# ==========================================
print("\n" + "="*60)
print("21. MESSAGES - MARQUER COMME LU")
print("="*60)

if message_id:
    r = requests.patch(
        f"{BASE_URL}/messages/{message_id}/read",
        headers=headers_candidat
    )
    data = print_response(r, "Marquer comme lu")
    if r.status_code == 200:
        print("✅ Message marqué comme lu")
    else:
        print(f"⚠️  Erreur marquage message (status {r.status_code})")
else:
    # Essayer de récupérer un message depuis les reçus
    print("⚠️  Pas d'ID de message, tentative de récupération depuis les reçus...")
    r = requests.get(f"{BASE_URL}/messages/recus", headers=headers_candidat)
    if r.status_code == 200 and len(r.json()) > 0:
        msg_id = r.json()[0]["id"]
        r = requests.patch(
            f"{BASE_URL}/messages/{msg_id}/read",
            headers=headers_candidat
        )
        data = print_response(r, "Marquer comme lu (récupéré depuis les reçus)")
        if r.status_code == 200:
            print("✅ Message marqué comme lu")
        else:
            print(f"⚠️  Erreur marquage message (status {r.status_code})")
    else:
        print("⚠️  Aucun message trouvé pour le test de marquage")

# ==========================================
# 22. NOTIFICATIONS - LISTER
# ==========================================
print("\n" + "="*60)
print("22. NOTIFICATIONS - LISTER")
print("="*60)

# Attendre un peu pour que les notifications soient créées
time.sleep(1)

r = requests.get(f"{BASE_URL}/notifications/me", headers=headers_candidat)
data = print_response(r, "Liste notifications")
if r.status_code == 200:
    print(f"✅ {len(data)} notifications trouvées")
    if len(data) > 0:
        notification_id = data[0]["id"]
else:
    print(f"⚠️  Erreur liste notifications (status {r.status_code})")

# ==========================================
# 23. NOTIFICATIONS - MARQUER COMME LUE
# ==========================================
print("\n" + "="*60)
print("23. NOTIFICATIONS - MARQUER COMME LUE")
print("="*60)

if notification_id:
    r = requests.patch(
        f"{BASE_URL}/notifications/{notification_id}/read",
        headers=headers_candidat
    )
    data = print_response(r, "Marquer notification comme lue")
    if r.status_code == 200:
        print("✅ Notification marquée comme lue")
    else:
        print(f"⚠️  Erreur marquage notification (status {r.status_code})")
else:
    # Essayer de récupérer une notification
    r = requests.get(f"{BASE_URL}/notifications/me", headers=headers_candidat)
    if r.status_code == 200 and len(r.json()) > 0:
        notif_id = r.json()[0]["id"]
        r = requests.patch(
            f"{BASE_URL}/notifications/{notif_id}/read",
            headers=headers_candidat
        )
        data = print_response(r, "Marquer notification comme lue (récupérée)")
        if r.status_code == 200:
            print("✅ Notification marquée comme lue")
        else:
            print(f"⚠️  Erreur marquage notification (status {r.status_code})")
    else:
        print("⚠️  Aucune notification trouvée pour le test de marquage")

# ==========================================
# 24. NOTIFICATIONS - COMPTER NON LUES
# ==========================================
print("\n" + "="*60)
print("24. NOTIFICATIONS - COMPTER NON LUES")
print("="*60)
r = requests.get(f"{BASE_URL}/notifications/non-lues", headers=headers_candidat)
data = print_response(r, "Nombre notifications non lues")
if r.status_code == 200:
    print(f"✅ {data} notifications non lues")
else:
    print(f"⚠️  Erreur comptage (status {r.status_code})")

# ==========================================
# 25. MESSAGES - COMPTER NON LUS
# ==========================================
print("\n" + "="*60)
print("25. MESSAGES - COMPTER NON LUS")
print("="*60)
r = requests.get(f"{BASE_URL}/messages/non-lus", headers=headers_candidat)
data = print_response(r, "Nombre messages non lus")
if r.status_code == 200:
    print(f"✅ {data} messages non lus")
else:
    print(f"⚠️  Erreur comptage (status {r.status_code})")

# ==========================================
# 26. OFFRES - LISTE PUBLIQUE AVEC FILTRES
# ==========================================
print("\n" + "="*60)
print("26. OFFRES - LISTE PUBLIQUE AVEC FILTRES")
print("="*60)
r = requests.get(f"{BASE_URL}/offres/?domaine=Informatique&lieu=Lyon")
data = print_response(r, "Liste offres filtrées")
if r.status_code == 200:
    print(f"✅ {len(data)} offres trouvées")
else:
    print(f"⚠️  Erreur liste offres (status {r.status_code})")

# ==========================================
# 27. OFFRES - DÉTAIL D'UNE OFFRE
# ==========================================
print("\n" + "="*60)
print("27. OFFRES - DÉTAIL D'UNE OFFRE")
print("="*60)
if offre_id:
    r = requests.get(f"{BASE_URL}/offres/{offre_id}")
    data = print_response(r, "Détail offre")
    if r.status_code == 200:
        print(f"✅ Offre {data['titre']} récupérée")
    else:
        print(f"⚠️  Erreur détail offre (status {r.status_code})")
else:
    print("⚠️  Pas d'offre disponible pour le détail")

# ==========================================
# 28. SUPPRESSION COMPTE (soft delete)
# ==========================================
print("\n" + "="*60)
print("28. SUPPRESSION COMPTE (soft delete)")
print("="*60)
r = requests.delete(f"{BASE_URL}/utilisateurs/me", headers=headers_candidat)
print_response(r, "Suppression compte")
if r.status_code == 204:
    print("✅ Compte supprimé (statut: supprimé)")
else:
    print(f"⚠️  Erreur suppression compte (status {r.status_code})")

# ==========================================
# RÉSULTAT FINAL
# ==========================================
print("\n" + "="*60)
print("✅ TESTS TERMINÉS")
print("="*60)
print("\n📊 RÉSUMÉ DES TESTS EFFECTUÉS :")
print("1. ✅ Inscription candidat")
print("2. ✅ Login candidat")
print("3. ✅ Inscription entreprise")
print("4. ✅ Login entreprise")
print("5. ✅ Création offre")
print("6. ✅ Activation offre")
print("7. ✅ Ajout CV")
print("8. ✅ Postulation")
print("9. ✅ Changement statut candidature")
print("10. ✅ Planification entretien")
print("11. ✅ Favoris - Ajout")
print("12. ✅ Favoris - Liste")
print("13. ✅ Compétences - Liste globale")
print("14. ✅ Compétences - Association")
print("15. ✅ Compétences - Liste du candidat")
print("16. ✅ Profil - Lecture")
print("17. ✅ Profil - Mise à jour")
print("18. ✅ Messages - Envoi")
print("19. ✅ Messages - Reçus")
print("20. ✅ Messages - Envoyés")
print("21. ✅ Messages - Marquer comme lu")
print("22. ✅ Notifications - Liste")
print("23. ✅ Notifications - Marquer comme lue")
print("24. ✅ Notifications - Compter non lues")
print("25. ✅ Messages - Compter non lus")
print("26. ✅ Offres - Liste avec filtres")
print("27. ✅ Offres - Détail")
print("28. ✅ Suppression compte (soft delete)")
print("\n💡 Note: Certains tests peuvent avoir échoué si les endpoints ne sont pas encore implémentés.")
print("   Vérifiez les messages d'erreur pour identifier les endpoints manquants.")