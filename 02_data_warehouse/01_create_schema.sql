-- =====================================================================
-- Phase 2 — Entrepôt de données PostgreSQL (modèle en étoile)
-- Base : churn_dwh   |   Schémas : stg (staging brut) et dwh (modèle final)
-- Grain de la table de faits : 1 ligne = 1 COMPTE (après déduplication)
-- À exécuter dans pgAdmin : Query Tool sur la base churn_dwh -> F5
-- =====================================================================

CREATE SCHEMA IF NOT EXISTS stg;
CREATE SCHEMA IF NOT EXISTS dwh;

-- ---------------------------------------------------------------------
-- 1) STAGING : copie brute du CSV (tout en texte, aucune transformation)
-- ---------------------------------------------------------------------
DROP TABLE IF EXISTS stg.data_churn;
CREATE TABLE stg.data_churn (
    customer_no        text, account_no         text, nationality_region text, residence_region text,
    marital_status     text, cust_opening_date  text, birth_period       text, nature_client    text,
    branch_group       text, score_kyc          text, completed_file     text, last_review_date text,
    next_review_date   text, account_status     text, acct_opening_date  text, account_category text,
    account_type_desc  text, currency           text, acct_close_date    text, closure_reason   text,
    acct_balance       text, industry           text, salary             text, product_group    text,
    product_line       text, startdate          text, maturitydate       text, amount           text,
    fixedrate          text, product_status     text, partyclass         text, lob              text
);

-- Référentiels (chargés depuis les 5 fichiers Excel)
DROP TABLE IF EXISTS stg.ref_account_category; CREATE TABLE stg.ref_account_category (category_id text, description text);
DROP TABLE IF EXISTS stg.ref_closure_reason;   CREATE TABLE stg.ref_closure_reason   (reason_id text, description text);
DROP TABLE IF EXISTS stg.ref_currency;         CREATE TABLE stg.ref_currency         (currency_code text, description text);
DROP TABLE IF EXISTS stg.ref_industry;         CREATE TABLE stg.ref_industry         (industry_code text, description text);
DROP TABLE IF EXISTS stg.ref_target;           CREATE TABLE stg.ref_target           (target_code int, description text);

-- ---------------------------------------------------------------------
-- 2) DIMENSIONS
-- ---------------------------------------------------------------------
DROP TABLE IF EXISTS dwh.fact_compte CASCADE;
DROP TABLE IF EXISTS dwh.dim_client, dwh.dim_categorie_compte, dwh.dim_devise, dwh.dim_motif_cloture,
                     dwh.dim_secteur, dwh.dim_ligne_metier, dwh.dim_agence, dwh.dim_produit, dwh.dim_date CASCADE;

CREATE TABLE dwh.dim_categorie_compte (categorie_key serial PRIMARY KEY, categorie_id text UNIQUE NOT NULL, libelle text);
CREATE TABLE dwh.dim_devise           (devise_key     serial PRIMARY KEY, devise_code text UNIQUE NOT NULL, libelle text);
CREATE TABLE dwh.dim_motif_cloture    (motif_key      serial PRIMARY KEY, motif_id    text UNIQUE NOT NULL, libelle text);
CREATE TABLE dwh.dim_secteur          (secteur_key    serial PRIMARY KEY, secteur_code text UNIQUE NOT NULL, libelle text);
CREATE TABLE dwh.dim_ligne_metier     (lob_key        serial PRIMARY KEY, lob_code int UNIQUE NOT NULL, libelle text, partyclass text);
CREATE TABLE dwh.dim_agence           (agence_key     serial PRIMARY KEY, branch_group text UNIQUE NOT NULL);
CREATE TABLE dwh.dim_produit (
    produit_key  serial PRIMARY KEY,
    product_group text, product_line text,
    UNIQUE (product_group, product_line)
);

CREATE TABLE dwh.dim_client (
    client_key        serial PRIMARY KEY,
    customer_no       text UNIQUE NOT NULL,           -- clé métier
    nationality_region text, residence_region text, marital_status text,
    birth_period      int,                            -- début de tranche de 5 ans
    nature_client     text, score_kyc text,
    dossier_complet   boolean,                        -- COMPLETED_FILE : YES -> true, vide -> false
    cust_opening_date date, last_review_date date, next_review_date date,
    salary            numeric,
    a_un_compte       boolean,
    secteur_key int REFERENCES dwh.dim_secteur, lob_key int REFERENCES dwh.dim_ligne_metier,
    agence_key  int REFERENCES dwh.dim_agence
);

-- Calendrier (à construire : non fourni). Plage large car les dates sont décalées.
CREATE TABLE dwh.dim_date (
    date_key int PRIMARY KEY,                         -- YYYYMMDD
    date_complete date UNIQUE NOT NULL,
    annee int, trimestre int, mois int, semaine_iso int, jour_semaine int, lundi_semaine date
);
INSERT INTO dwh.dim_date
SELECT to_char(d, 'YYYYMMDD')::int, d, extract(year FROM d), extract(quarter FROM d), extract(month FROM d),
       extract(week FROM d), extract(isodow FROM d), date_trunc('week', d)::date
FROM generate_series('1975-01-01'::date, '2032-12-31'::date, interval '1 day') AS g(d);

-- ---------------------------------------------------------------------
-- 3) TABLE DE FAITS : 1 ligne par compte
-- ---------------------------------------------------------------------
CREATE TABLE dwh.fact_compte (
    compte_key        serial PRIMARY KEY,
    account_no        text UNIQUE NOT NULL,           -- clé métier (dégénérée)
    client_key        int NOT NULL REFERENCES dwh.dim_client,
    categorie_key     int REFERENCES dwh.dim_categorie_compte,
    devise_key        int REFERENCES dwh.dim_devise,
    motif_key         int REFERENCES dwh.dim_motif_cloture,
    produit_key       int REFERENCES dwh.dim_produit,
    date_ouverture_key int REFERENCES dwh.dim_date,
    date_cloture_key   int REFERENCES dwh.dim_date,
    churn             smallint NOT NULL CHECK (churn IN (0,1)),   -- 1 = Closed
    solde             numeric,                        -- FUITE de cible : ne pas utiliser comme feature
    montant           numeric,
    taux_fixe         numeric,
    product_status    text,
    start_date date, maturity_date date
);
CREATE INDEX ON dwh.fact_compte (client_key);
CREATE INDEX ON dwh.fact_compte (date_cloture_key);
