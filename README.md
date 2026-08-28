# 🚀 StageConnect — Backend API

Backend RESTful d'une plateforme de gestion de stages, développé avec **FastAPI**, **PostgreSQL**, **SQLAlchemy** et **Pydantic**.

Le backend permet de gérer les **candidats, entreprises, offres de stage, candidatures, entretiens, favoris, messages et notifications**.

---

## 📋 Table des matières

* [Technologies](#-technologies)
* [Installation](#-installation)
* [Configuration de la base de données](#-configuration-de-la-base-de-données)
* [Lancer le projet](#-lancer-le-projet)
* [Créer un administrateur](#-créer-un-administrateur)
* [Architecture](#-architecture)
* [API](#-api)
* [Structure du projet](#-structure-du-projet)
* [Tests](#-tests)
* [Fonctionnalités](#-fonctionnalités)
* [Améliorations possibles](#-améliorations-possibles)
* [État du projet](#-état-du-projet)

---

## 🛠️ Technologies

| Technologie        | Utilisation                           |
| ------------------ | ------------------------------------- |
| **Python**         | Langage principal                     |
| **FastAPI**        | Framework REST API                    |
| **PostgreSQL**     | Base de données                       |
| **SQLAlchemy 2.x** | ORM asynchrone                        |
| **Pydantic v2**    | Validation des données                |
| **JWT**            | Authentification                      |
| **CORS**           | Communication frontend/backend        |
| **Uvicorn**        | Serveur ASGI                          |
| **python-dotenv**  | Gestion des variables d'environnement |

---

# ⚙️ Installation

## 1. Cloner le projet

```bash
git clone <URL_DU_REPOSITORY>
cd backend
```

## 2. Créer un environnement virtuel

### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

### Linux / macOS

```bash
python3 -m venv venv
source venv/bin/activate
```

## 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

---

# 🗄️ Configuration de la base de données

Le projet utilise **PostgreSQL**.

Assurez-vous que PostgreSQL est installé et que le serveur est démarré.

## Supprimer et recréer la base

> ⚠️ **Attention : cette opération supprime définitivement toutes les données de `stage_db`.**

```bash
psql -U postgres -c "DROP DATABASE IF EXISTS stage_db;"
psql -U postgres -c "CREATE DATABASE stage_db;"
```

## Réimporter le schéma

```bash
psql -U postgres -d stage_db -f init_db.sql
```

> Si votre fichier SQL porte un autre nom, par exemple `init_db_corrige.sql`, adaptez la commande.

---

# 🔐 Variables d'environnement

Créer un fichier `.env` à la racine du backend :

```env
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/stage_db

SECRET_KEY=your-secret-key
ALGORITHM=HS256

ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
```

> ⚠️ Ne jamais publier le fichier `.env` sur GitHub.

Ajoutez-le à `.gitignore` :

```gitignore
.env
venv/
__pycache__/
*.pyc
```

---

# ▶️ Lancer le projet

Depuis le dossier `backend/` :

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

L'API sera accessible à :

```text
http://localhost:8000
```

### Documentation Swagger

```text
http://localhost:8000/docs
```

### Documentation ReDoc

```text
http://localhost:8000/redoc
```

---

# 👤 Créer un administrateur

Un administrateur peut être inséré directement dans PostgreSQL.

```sql
INSERT INTO admins (nom, email, mot_de_passe, role)
VALUES (
    'Admin Principal',
    'admin@stageconnect.com',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPx3wI4U5XnPq',
    'super_admin'
)
ON CONFLICT (email) DO NOTHING;
```

Le mot de passe correspondant au hash ci-dessus est :

```text
Admin123!
```

> ⚠️ Ce compte et ce mot de passe sont adaptés à un environnement de développement. Utilisez un mot de passe différent et fort en production.

---

# 🏗️ Architecture

Le backend repose sur une architecture organisée par responsabilités :

```text
Client / Frontend
       │
       ▼
   FastAPI
       │
       ├── API / Routes
       │
       ├── Schemas Pydantic
       │
       ├── Services métier
       │
       ├── CRUD / Repository
       │
       ├── SQLAlchemy
       │
       ▼
   PostgreSQL
```

---

# 🔑 API

Toutes les routes principales sont regroupées sous :

```text
/api/v1
```

---

## 1. 🔐 Authentification

Base URL :

```text
/api/v1/auth
```

| Méthode | Endpoint                | Fonction                      |
| ------- | ----------------------- | ----------------------------- |
| `POST`  | `/register/utilisateur` | Inscription candidat          |
| `POST`  | `/register/entreprise`  | Inscription entreprise        |
| `POST`  | `/login`                | Connexion                     |
| `POST`  | `/refresh`              | Rafraîchir le token           |
| `GET`   | `/verify-email`         | Vérifier l'adresse email      |
| `POST`  | `/forgot-password`      | Mot de passe oublié           |
| `POST`  | `/reset-password`       | Réinitialiser le mot de passe |

---

## 2. 👨‍🎓 Utilisateurs / Candidats

Base URL :

```text
/api/v1/utilisateurs
```

### Profil

| Méthode  | Endpoint | Fonction            |
| -------- | -------- | ------------------- |
| `GET`    | `/me`    | Consulter le profil |
| `PUT`    | `/me`    | Modifier le profil  |
| `DELETE` | `/me`    | Supprimer le compte |

### CV

| Méthode  | Endpoint       | Fonction        |
| -------- | -------------- | --------------- |
| `GET`    | `/me/cvs`      | Liste des CV    |
| `POST`   | `/me/cvs`      | Ajouter un CV   |
| `PUT`    | `/me/cvs/{id}` | Modifier un CV  |
| `DELETE` | `/me/cvs/{id}` | Supprimer un CV |

### Formations

| Méthode  | Endpoint              | Fonction                |
| -------- | --------------------- | ----------------------- |
| `GET`    | `/me/formations`      | Liste des formations    |
| `POST`   | `/me/formations`      | Ajouter une formation   |
| `PUT`    | `/me/formations/{id}` | Modifier une formation  |
| `DELETE` | `/me/formations/{id}` | Supprimer une formation |

### Expériences

| Méthode  | Endpoint               | Fonction                 |
| -------- | ---------------------- | ------------------------ |
| `GET`    | `/me/experiences`      | Liste des expériences    |
| `POST`   | `/me/experiences`      | Ajouter une expérience   |
| `PUT`    | `/me/experiences/{id}` | Modifier une expérience  |
| `DELETE` | `/me/experiences/{id}` | Supprimer une expérience |

### Compétences

| Méthode  | Endpoint               | Fonction                 |
| -------- | ---------------------- | ------------------------ |
| `GET`    | `/me/competences`      | Compétences du candidat  |
| `POST`   | `/me/competences`      | Associer une compétence  |
| `PUT`    | `/me/competences/{id}` | Modifier le niveau       |
| `DELETE` | `/me/competences/{id}` | Dissocier une compétence |
| `GET`    | `/competences`         | Liste globale            |
| `POST`   | `/competences`         | Créer une compétence     |

---

# 🏢 3. Entreprises

Base URL :

```text
/api/v1/entreprises
```

| Méthode  | Endpoint          | Fonction            |
| -------- | ----------------- | ------------------- |
| `GET`    | `/me`             | Consulter le profil |
| `PUT`    | `/me`             | Modifier le profil  |
| `GET`    | `/me/offres`      | Liste des offres    |
| `POST`   | `/me/offres`      | Créer une offre     |
| `PUT`    | `/me/offres/{id}` | Modifier une offre  |
| `DELETE` | `/me/offres/{id}` | Supprimer une offre |

---

# 💼 4. Offres

Base URL :

```text
/api/v1/offres
```

| Méthode | Endpoint         | Fonction                    |
| ------- | ---------------- | --------------------------- |
| `GET`   | `/`              | Liste publique avec filtres |
| `GET`   | `/{offre_id}`    | Détail d'une offre          |
| `GET`   | `/entreprise/me` | Offres de l'entreprise      |

---

# 📝 5. Candidatures

Base URL :

```text
/api/v1/candidatures
```

| Méthode | Endpoint            | Fonction                 |
| ------- | ------------------- | ------------------------ |
| `GET`   | `/me`               | Candidatures du candidat |
| `POST`  | `/offre/{offre_id}` | Postuler à une offre     |
| `GET`   | `/entreprise`       | Candidatures reçues      |
| `PATCH` | `/{id}/statut`      | Modifier le statut       |
| `POST`  | `/{id}/entretien`   | Planifier un entretien   |

---

# ⭐ 6. Favoris

Base URL :

```text
/api/v1/favoris
```

| Méthode  | Endpoint            | Fonction            |
| -------- | ------------------- | ------------------- |
| `GET`    | `/me`               | Liste des favoris   |
| `POST`   | `/offre/{offre_id}` | Ajouter aux favoris |
| `DELETE` | `/offre/{offre_id}` | Retirer des favoris |

---

# 💬 7. Messages

Base URL :

```text
/api/v1/messages
```

| Méthode | Endpoint     | Fonction                     |
| ------- | ------------ | ---------------------------- |
| `POST`  | `/send`      | Envoyer un message           |
| `GET`   | `/recus`     | Messages reçus               |
| `GET`   | `/envoyes`   | Messages envoyés             |
| `GET`   | `/non-lus`   | Compter les messages non lus |
| `PATCH` | `/{id}/read` | Marquer comme lu             |

---

# 🔔 8. Notifications

Base URL :

```text
/api/v1/notifications
```

| Méthode | Endpoint         | Fonction                           |
| ------- | ---------------- | ---------------------------------- |
| `GET`   | `/me`            | Liste des notifications            |
| `GET`   | `/non-lues`      | Compter les notifications non lues |
| `PATCH` | `/{id}/read`     | Marquer comme lue                  |
| `POST`  | `/mark-all-read` | Tout marquer comme lu              |

---

# 📅 9. Entretiens

La gestion des entretiens comprend :

* ✅ Planification d'entretien
* ✅ Changement du statut d'une candidature
* ✅ Notifications automatiques
* ✅ Association d'un entretien à une candidature

---

# 📁 Structure du projet

```text
backend/
│
├── app/
│   │
│   ├── api/
│   │   └── v1/
│   │       ├── endpoints/
│   │       │   ├── auth.py
│   │       │   ├── utilisateurs.py
│   │       │   ├── entreprises.py
│   │       │   ├── offres.py
│   │       │   ├── candidatures.py
│   │       │   ├── favoris.py
│   │       │   ├── messages.py
│   │       │   └── notifications.py
│   │       │
│   │       └── router.py
│   │
│   ├── core/
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── security.py
│   │   ├── enums.py
│   │   └── exceptions.py
│   │
│   ├── crud/
│   │   ├── base.py
│   │   ├── crud_*.py
│   │   └── __init__.py
│   │
│   ├── models/
│   │   ├── *.py
│   │   └── __init__.py
│   │
│   ├── schemas/
│   │   ├── *.py
│   │   └── __init__.py
│   │
│   ├── services/
│   │   └── notification_service.py
│   │
│   └── main.py
│
├── init_db_corrige.sql
├── test_complet_avance.py
├── test_notifications_final.py
├── .env
├── .gitignore
└── requirements.txt
```

---

# 🧪 Tests

## Lancer le serveur

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Exécuter les tests complets

```bash
python test_complet_avance.py
```

## Tester les notifications

```bash
python test_notifications_final.py
```

## Tester l'API manuellement

Ouvrir Swagger :

```text
http://localhost:8000/docs
```

---

# 🚀 Fonctionnalités

Le backend couvre actuellement les fonctionnalités principales d'une plateforme de recherche de stage :

* ✅ Gestion des candidats
* ✅ Gestion des entreprises
* ✅ Publication d'offres
* ✅ Recherche et filtrage des offres
* ✅ Gestion des candidatures
* ✅ Suivi du statut des candidatures
* ✅ Planification des entretiens
* ✅ Gestion des favoris
* ✅ Messagerie
* ✅ Notifications
* ✅ Authentification JWT
* ✅ Vérification email
* ✅ Réinitialisation du mot de passe
* ✅ Gestion des compétences
* ✅ Gestion des CV
* ✅ Gestion des formations
* ✅ Gestion des expériences
* ✅ API RESTful
* ✅ Documentation Swagger / OpenAPI

---

# 📊 État du projet

| Composant          |  État  |
| ------------------ | :----: |
| PostgreSQL         | ✅ 100% |
| Schéma SQL         | ✅ 100% |
| Modèles SQLAlchemy | ✅ 100% |
| Schémas Pydantic   | ✅ 100% |
| CRUD               | ✅ 100% |
| Authentification   | ✅ 100% |
| Utilisateurs       | ✅ 100% |
| Entreprises        | ✅ 100% |
| Offres             | ✅ 100% |
| Candidatures       | ✅ 100% |
| Favoris            | ✅ 100% |
| Messages           | ✅ 100% |
| Notifications      | ✅ 100% |
| Entretiens         | ✅ 100% |
| Tests              | ✅ 100% |
| Documentation API  | ✅ 100% |

---

# 🔮 Améliorations possibles

Même si le backend couvre les fonctionnalités principales, plusieurs améliorations peuvent être ajoutées.

## 1. 🧪 Tests unitaires

Ajouter une véritable suite de tests avec :

```bash
pip install pytest pytest-asyncio httpx
```

---

## 2. 📚 Documentation OpenAPI

Améliorer la documentation avec :

* Descriptions détaillées des endpoints
* Exemples de requêtes
* Exemples de réponses
* Documentation des codes HTTP
* Schémas d'authentification

FastAPI fournit déjà automatiquement Swagger et ReDoc.

---

## 3. 🔒 Sécurité renforcée

Possibilités :

* Rate limiting avec `slowapi`
* Validation plus poussée des données
* Rotation des refresh tokens
* Gestion avancée des permissions
* Logs centralisés
* Protection contre les abus API

---

## 4. ⏰ Tâches planifiées

Ajouter **Celery** ou **APScheduler** pour :

* Expirer automatiquement les offres
* Envoyer des emails de rappel
* Envoyer des rappels d'entretien
* Nettoyer les comptes inactifs
* Automatiser certaines notifications

---

## 5. ⚡ Communication temps réel

Ajouter des **WebSockets** pour :

* Chat en temps réel
* Notifications instantanées
* Mise à jour du statut des candidatures
* Notifications push

---

## 6. 🐳 Déploiement

Préparer le projet pour la production avec :

* Docker
* Docker Compose
* GitHub Actions / GitLab CI
* Gestion des secrets
* Environnement staging
* Environnement production

---

## 7. 📈 Analytics

Ajouter un système de statistiques :

* Nombre d'offres par domaine
* Nombre de candidatures
* Taux de conversion
* Nombre d'utilisateurs actifs
* Statistiques des entreprises
* Statistiques des offres
* Statistiques des candidatures

---

# 🎯 Résumé

**StageConnect Backend** fournit une API complète permettant de connecter candidats et entreprises autour de la recherche de stages.

```text
                    STAGECONNECT
                         │
          ┌──────────────┴──────────────┐
          │                             │
      👨‍🎓 Candidats                 🏢 Entreprises
          │                             │
          ├── Profil                    ├── Profil
          ├── CV                        ├── Offres
          ├── Formations                └── Candidatures
          ├── Expériences
          ├── Compétences
          └── Candidatures
                         │
                         ▼
                  💼 Offres de stage
                         │
          ┌──────────────┼──────────────┐
          ▼              ▼              ▼
       ⭐ Favoris     💬 Messages    📅 Entretiens
                         │
                         ▼
                    🔔 Notifications
```

---

# 🎉 Conclusion

Le backend **StageConnect** est prêt à être utilisé comme fondation pour une plateforme complète de gestion et de recherche de stages.

Il peut maintenant être connecté à un frontend développé avec :

* ⚛️ React
* 🟢 Vue.js
* 🅰️ Angular
* ▲ Next.js

La prochaine étape logique consiste à développer le **frontend**, connecter l'API REST et construire l'interface utilisateur autour des fonctionnalités déjà disponibles.

---

## 👨‍💻 Développement

Projet développé dans le cadre d'un projet académique / professionnel autour de la gestion des stages.

**Stack principale :**

```text
Python + FastAPI + PostgreSQL + SQLAlchemy + Pydantic
```
