-- =====================================================================
-- SCHEMA POSTGRESQL COMPLET : PLATEFORME DE RECHERCHE DE STAGE
-- Version corrigée avec VARCHAR pour les types polymorphes
-- =====================================================================

-- ---------------------------------------------------------------------
-- 0. EXTENSIONS
-- ---------------------------------------------------------------------
CREATE EXTENSION IF NOT EXISTS pgcrypto;   -- pour gen_random_uuid()
CREATE EXTENSION IF NOT EXISTS citext;     -- pour email insensible a la casse

-- ---------------------------------------------------------------------
-- 0b. TYPES ENUM (uniquement pour les colonnes qui en ont vraiment besoin)
-- ---------------------------------------------------------------------
CREATE TYPE role_admin AS ENUM ('super_admin', 'moderateur');
CREATE TYPE statut_compte AS ENUM ('actif', 'suspendu', 'supprime');
CREATE TYPE niveau_competence AS ENUM ('debutant', 'intermediaire', 'avance', 'expert');
CREATE TYPE taille_entreprise AS ENUM ('tpe', 'pme', 'eti', 'grand_groupe');
CREATE TYPE type_stage AS ENUM ('convention', 'pfe', 'observation', 'alternance');
CREATE TYPE statut_offre AS ENUM ('brouillon', 'active', 'fermee', 'expiree');
CREATE TYPE statut_candidature AS ENUM ('en_attente', 'vue', 'presele', 'entretien', 'acceptee', 'refusee');
CREATE TYPE type_entretien AS ENUM ('presentiel', 'visio', 'telephone');
CREATE TYPE statut_entretien AS ENUM ('planifie', 'realise', 'annule');

-- ---------------------------------------------------------------------
-- 0c. FONCTION TRIGGER GENERIQUE POUR updated_at
-- ---------------------------------------------------------------------
CREATE OR REPLACE FUNCTION trigger_set_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- ---------------------------------------------------------------------
-- 1. ADMINISTRATION DE LA PLATEFORME
-- ---------------------------------------------------------------------
CREATE TABLE admins (
    id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    nom                     VARCHAR(100) NOT NULL,
    email                   CITEXT UNIQUE NOT NULL,
    mot_de_passe            VARCHAR(255) NOT NULL,
    role                    role_admin NOT NULL DEFAULT 'moderateur',

    token_reset             VARCHAR(255),
    token_reset_expire      TIMESTAMPTZ,
    tentatives_echouees     INT NOT NULL DEFAULT 0,
    derniere_tentative      TIMESTAMPTZ,
    compte_verrouille_jusqu TIMESTAMPTZ,

    created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at              TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE TRIGGER set_updated_at_admins BEFORE UPDATE ON admins
    FOR EACH ROW EXECUTE FUNCTION trigger_set_updated_at();

-- ---------------------------------------------------------------------
-- 2. COTE UTILISATEUR (CANDIDAT)
-- ---------------------------------------------------------------------
CREATE TABLE utilisateurs (
    id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    nom                     VARCHAR(100) NOT NULL,
    prenom                  VARCHAR(100) NOT NULL,
    email                   CITEXT UNIQUE NOT NULL,
    mot_de_passe            VARCHAR(255) NOT NULL,
    telephone               VARCHAR(20),
    date_naissance          DATE,
    adresse                 VARCHAR(255),
    ville                   VARCHAR(100),
    niveau_etude            VARCHAR(100),
    etablissement           VARCHAR(150),
    domaine_recherche       VARCHAR(150),
    photo_profil            VARCHAR(255),
    bio                     TEXT,
    statut_compte           statut_compte NOT NULL DEFAULT 'actif',

    email_verifie            BOOLEAN NOT NULL DEFAULT FALSE,
    token_verification_email VARCHAR(255),

    token_reset             VARCHAR(255),
    token_reset_expire      TIMESTAMPTZ,
    tentatives_echouees     INT NOT NULL DEFAULT 0,
    derniere_tentative      TIMESTAMPTZ,
    compte_verrouille_jusqu TIMESTAMPTZ,

    created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at              TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE TRIGGER set_updated_at_utilisateurs BEFORE UPDATE ON utilisateurs
    FOR EACH ROW EXECUTE FUNCTION trigger_set_updated_at();

CREATE TABLE cvs (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    utilisateur_id  UUID NOT NULL REFERENCES utilisateurs(id) ON DELETE CASCADE,
    titre           VARCHAR(150),
    fichier_path    VARCHAR(255) NOT NULL,
    est_principal   BOOLEAN NOT NULL DEFAULT FALSE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Un seul CV principal par utilisateur
CREATE UNIQUE INDEX uniq_cv_principal_par_utilisateur
    ON cvs (utilisateur_id) WHERE est_principal = TRUE;

CREATE TABLE formations (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    utilisateur_id  UUID NOT NULL REFERENCES utilisateurs(id) ON DELETE CASCADE,
    etablissement   VARCHAR(150) NOT NULL,
    diplome         VARCHAR(150),
    domaine         VARCHAR(150),
    date_debut      DATE,
    date_fin        DATE,
    description     TEXT,
    CHECK (date_fin IS NULL OR date_debut IS NULL OR date_fin >= date_debut)
);

CREATE TABLE experiences (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    utilisateur_id  UUID NOT NULL REFERENCES utilisateurs(id) ON DELETE CASCADE,
    entreprise_nom  VARCHAR(150),
    poste           VARCHAR(150),
    date_debut      DATE,
    date_fin        DATE,
    description     TEXT,
    CHECK (date_fin IS NULL OR date_debut IS NULL OR date_fin >= date_debut)
);

CREATE TABLE competences (
    id      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    nom     VARCHAR(100) UNIQUE NOT NULL
);

CREATE TABLE utilisateur_competences (
    utilisateur_id  UUID NOT NULL REFERENCES utilisateurs(id) ON DELETE CASCADE,
    competence_id   UUID NOT NULL REFERENCES competences(id) ON DELETE CASCADE,
    niveau          niveau_competence,
    PRIMARY KEY (utilisateur_id, competence_id)
);

-- ---------------------------------------------------------------------
-- 3. COTE ENTREPRISE
-- ---------------------------------------------------------------------
CREATE TABLE entreprises (
    id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    nom_entreprise          VARCHAR(150) NOT NULL,
    email                   CITEXT UNIQUE NOT NULL,
    mot_de_passe            VARCHAR(255) NOT NULL,
    secteur_activite        VARCHAR(150),
    taille_entreprise       taille_entreprise,
    adresse                 VARCHAR(255),
    ville                   VARCHAR(100),
    telephone               VARCHAR(20),
    site_web                VARCHAR(255),
    logo                    VARCHAR(255),
    description             TEXT,
    verifiee                BOOLEAN NOT NULL DEFAULT FALSE,
    statut_compte           statut_compte NOT NULL DEFAULT 'actif',

    email_verifie            BOOLEAN NOT NULL DEFAULT FALSE,
    token_verification_email VARCHAR(255),

    token_reset             VARCHAR(255),
    token_reset_expire      TIMESTAMPTZ,
    tentatives_echouees     INT NOT NULL DEFAULT 0,
    derniere_tentative      TIMESTAMPTZ,
    compte_verrouille_jusqu TIMESTAMPTZ,

    created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at              TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE TRIGGER set_updated_at_entreprises BEFORE UPDATE ON entreprises
    FOR EACH ROW EXECUTE FUNCTION trigger_set_updated_at();

-- L'OFFRE : ce que l'entreprise propose
CREATE TABLE offres_stage (
    id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    entreprise_id           UUID NOT NULL REFERENCES entreprises(id) ON DELETE CASCADE,
    titre                   VARCHAR(200) NOT NULL,
    description             TEXT NOT NULL,
    domaine                 VARCHAR(150),
    type_stage              type_stage,
    competences_requises    TEXT,
    duree_mois              INT CHECK (duree_mois > 0),
    date_debut              DATE,
    date_limite_candidature DATE,
    lieu                    VARCHAR(150),
    remunere                BOOLEAN NOT NULL DEFAULT FALSE,
    remuneration_montant    NUMERIC(10,2) CHECK (remuneration_montant IS NULL OR remuneration_montant >= 0),
    nombre_postes           INT NOT NULL DEFAULT 1 CHECK (nombre_postes > 0),
    statut                  statut_offre NOT NULL DEFAULT 'brouillon',

    created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at              TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE TRIGGER set_updated_at_offres BEFORE UPDATE ON offres_stage
    FOR EACH ROW EXECUTE FUNCTION trigger_set_updated_at();

-- Vérifier que date_limite_candidature est après la date de début
ALTER TABLE offres_stage ADD CONSTRAINT check_dates_offre
    CHECK (date_limite_candidature IS NULL OR date_debut IS NULL OR date_limite_candidature <= date_debut);

CREATE TABLE favoris (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    utilisateur_id  UUID NOT NULL REFERENCES utilisateurs(id) ON DELETE CASCADE,
    offre_id        UUID NOT NULL REFERENCES offres_stage(id) ON DELETE CASCADE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (utilisateur_id, offre_id)
);

-- LA DEMANDE : gestion des candidats ayant postule (cote entreprise)
CREATE TABLE candidatures (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    utilisateur_id      UUID NOT NULL REFERENCES utilisateurs(id) ON DELETE CASCADE,
    offre_id            UUID NOT NULL REFERENCES offres_stage(id) ON DELETE CASCADE,
    cv_id               UUID REFERENCES cvs(id) ON DELETE SET NULL,
    lettre_motivation   TEXT,
    statut              statut_candidature NOT NULL DEFAULT 'en_attente',
    note_interne        TEXT,

    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    UNIQUE (utilisateur_id, offre_id)
);
CREATE TRIGGER set_updated_at_candidatures BEFORE UPDATE ON candidatures
    FOR EACH ROW EXECUTE FUNCTION trigger_set_updated_at();

CREATE TABLE entretiens (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    candidature_id  UUID NOT NULL REFERENCES candidatures(id) ON DELETE CASCADE,
    date_entretien  TIMESTAMPTZ NOT NULL,
    lieu_ou_lien    VARCHAR(255),
    type_entretien  type_entretien,
    statut          statut_entretien NOT NULL DEFAULT 'planifie',
    notes           TEXT,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ---------------------------------------------------------------------
-- 4. COMMUNICATION / NOTIFICATIONS (transverses aux deux cotes)
-- CORRECTION : type_compte ENUM -> VARCHAR(50) pour éviter les erreurs
-- ---------------------------------------------------------------------
CREATE TABLE messages (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    expediteur_id       UUID NOT NULL,
    expediteur_type     VARCHAR(50) NOT NULL,  -- Changé de type_compte à VARCHAR
    destinataire_id     UUID NOT NULL,
    destinataire_type   VARCHAR(50) NOT NULL,  -- Changé de type_compte à VARCHAR
    candidature_id      UUID REFERENCES candidatures(id) ON DELETE CASCADE,
    contenu             TEXT NOT NULL,
    lu                  BOOLEAN NOT NULL DEFAULT FALSE,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Contrainte CHECK pour valider les types
ALTER TABLE messages ADD CONSTRAINT check_expediteur_type
    CHECK (expediteur_type IN ('utilisateur', 'entreprise', 'admin'));
ALTER TABLE messages ADD CONSTRAINT check_destinataire_type
    CHECK (destinataire_type IN ('utilisateur', 'entreprise', 'admin'));

CREATE TABLE notifications (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    destinataire_id     UUID NOT NULL,
    destinataire_type   VARCHAR(50) NOT NULL,  -- Changé de type_compte à VARCHAR
    type                VARCHAR(50),
    contenu             VARCHAR(255) NOT NULL,
    lu                  BOOLEAN NOT NULL DEFAULT FALSE,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Contrainte CHECK pour valider les types
ALTER TABLE notifications ADD CONSTRAINT check_notif_destinataire_type
    CHECK (destinataire_type IN ('utilisateur', 'entreprise', 'admin'));

-- ---------------------------------------------------------------------
-- INDEX UTILES (au-dela des UNIQUE deja crees par les contraintes)
-- ---------------------------------------------------------------------
CREATE INDEX idx_offres_entreprise ON offres_stage(entreprise_id);
CREATE INDEX idx_offres_statut ON offres_stage(statut);
CREATE INDEX idx_offres_domaine ON offres_stage(domaine);
CREATE INDEX idx_offres_date_debut ON offres_stage(date_debut);
CREATE INDEX idx_offres_lieu ON offres_stage(lieu);

CREATE INDEX idx_candidatures_offre ON candidatures(offre_id);
CREATE INDEX idx_candidatures_utilisateur ON candidatures(utilisateur_id);
CREATE INDEX idx_candidatures_statut ON candidatures(statut);
CREATE INDEX idx_candidatures_created ON candidatures(created_at);

CREATE INDEX idx_cvs_utilisateur ON cvs(utilisateur_id);

CREATE INDEX idx_messages_expediteur ON messages(expediteur_id, expediteur_type);
CREATE INDEX idx_messages_destinataire ON messages(destinataire_id, destinataire_type);
CREATE INDEX idx_messages_candidature ON messages(candidature_id);
CREATE INDEX idx_messages_created ON messages(created_at);
CREATE INDEX idx_messages_lu ON messages(lu);

CREATE INDEX idx_notifications_destinataire ON notifications(destinataire_id, destinataire_type, lu);
CREATE INDEX idx_notifications_created ON notifications(created_at);
CREATE INDEX idx_notifications_type ON notifications(type);

CREATE INDEX idx_formations_utilisateur ON formations(utilisateur_id);
CREATE INDEX idx_experiences_utilisateur ON experiences(utilisateur_id);

CREATE INDEX idx_utilisateur_competences_user ON utilisateur_competences(utilisateur_id);
CREATE INDEX idx_utilisateur_competences_competence ON utilisateur_competences(competence_id);

-- ---------------------------------------------------------------------
-- 5. VUES UTILES (optionnelles)
-- ---------------------------------------------------------------------

-- Vue des offres actives avec informations entreprise
CREATE OR REPLACE VIEW v_offres_actives AS
SELECT 
    o.id,
    o.titre,
    o.description,
    o.domaine,
    o.type_stage,
    o.duree_mois,
    o.date_debut,
    o.date_limite_candidature,
    o.lieu,
    o.remunere,
    o.remuneration_montant,
    o.nombre_postes,
    o.created_at,
    e.nom_entreprise,
    e.ville AS entreprise_ville,
    e.verifiee AS entreprise_verifiee
FROM offres_stage o
JOIN entreprises e ON o.entreprise_id = e.id
WHERE o.statut = 'active'
  AND (o.date_limite_candidature IS NULL OR o.date_limite_candidature >= CURRENT_DATE);

-- Vue des candidatures avec détails
CREATE OR REPLACE VIEW v_candidatures_detail AS
SELECT 
    c.id,
    c.utilisateur_id,
    c.offre_id,
    c.statut,
    c.created_at,
    u.nom AS candidat_nom,
    u.prenom AS candidat_prenom,
    u.email AS candidat_email,
    u.ville AS candidat_ville,
    o.titre AS offre_titre,
    o.domaine AS offre_domaine,
    e.nom_entreprise,
    e.id AS entreprise_id
FROM candidatures c
JOIN utilisateurs u ON c.utilisateur_id = u.id
JOIN offres_stage o ON c.offre_id = o.id
JOIN entreprises e ON o.entreprise_id = e.id;

-- ---------------------------------------------------------------------
-- 6. DONNÉES INITIALES (optionnelles)
-- ---------------------------------------------------------------------

-- Créer un admin par défaut (mot de passe: Admin123!)
INSERT INTO admins (nom, email, mot_de_passe, role)
VALUES (
    'Admin Principal',
    'admin@plateforme.com',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPx3wI4U5XnPq',  -- Admin123!
    'super_admin'
) ON CONFLICT (email) DO NOTHING;

-- ---------------------------------------------------------------------
-- 7. MAINTENANCE : VIDER LES TABLES (utile pour les tests)
-- ---------------------------------------------------------------------
-- DO $$ DECLARE
--     r RECORD;
-- BEGIN
--     FOR r IN (SELECT tablename FROM pg_tables WHERE schemaname = 'public') LOOP
--         EXECUTE 'TRUNCATE TABLE ' || quote_ident(r.tablename) || ' CASCADE;';
--     END LOOP;
-- END $$;