-- =====================================================================
-- Phase 2 — Alimentation du modèle en étoile depuis le staging
-- Version SQL pure (équivalent de ce que fait Talend). Exécuter après 01_create_schema.sql
-- et après le chargement de stg.data_churn et des stg.ref_*.
-- Le CSV utilise des champs vides pour les valeurs manquantes -> NULLIF(x,'').
-- =====================================================================

-- Dates YYYYMMDD stockées en texte parfois avec ".0" (colonnes numériques exportées en flottant)
CREATE OR REPLACE FUNCTION dwh.to_date8(t text) RETURNS date LANGUAGE sql IMMUTABLE AS $$
    SELECT CASE WHEN NULLIF(t,'') IS NULL THEN NULL
                ELSE to_date(split_part(t,'.',1), 'YYYYMMDD') END
$$;

-- Dimensions de référence (libellés issus des fichiers Excel)
INSERT INTO dwh.dim_categorie_compte (categorie_id, libelle) SELECT category_id, description FROM stg.ref_account_category;
INSERT INTO dwh.dim_devise           (devise_code, libelle)  SELECT currency_code, description FROM stg.ref_currency;
INSERT INTO dwh.dim_motif_cloture    (motif_id, libelle)     SELECT reason_id, description FROM stg.ref_closure_reason;
INSERT INTO dwh.dim_secteur          (secteur_code, libelle) SELECT industry_code, description FROM stg.ref_industry;

INSERT INTO dwh.dim_ligne_metier (lob_code, libelle, partyclass)
SELECT t.target_code, t.description, (SELECT max(s.partyclass) FROM stg.data_churn s WHERE s.lob::numeric::int = t.target_code)
FROM stg.ref_target t;

INSERT INTO dwh.dim_agence (branch_group) SELECT DISTINCT branch_group FROM stg.data_churn WHERE branch_group IS NOT NULL;

INSERT INTO dwh.dim_produit (product_group, product_line)
SELECT DISTINCT COALESCE(NULLIF(product_group,''),'SANS_PRODUIT'), COALESCE(NULLIF(product_line,''),'SANS_PRODUIT') FROM stg.data_churn;

-- dim_client : 1 ligne par client (attributs constants par client, vérifié en phase 1)
INSERT INTO dwh.dim_client (customer_no, nationality_region, residence_region, marital_status, birth_period, nature_client, score_kyc,
                            dossier_complet, cust_opening_date, last_review_date, next_review_date, salary, a_un_compte,
                            secteur_key, lob_key, agence_key)
SELECT s.customer_no,
       max(s.nationality_region), max(s.residence_region), COALESCE(max(NULLIF(s.marital_status,'')),'Inconnu'),
       max(NULLIF(s.birth_period,'')::numeric)::int, max(s.nature_client), COALESCE(max(NULLIF(s.score_kyc,'')),'Inconnu'),
       bool_or(s.completed_file = 'YES'),
       max(dwh.to_date8(s.cust_opening_date)), max(dwh.to_date8(s.last_review_date)), max(dwh.to_date8(s.next_review_date)),
       max(NULLIF(s.salary,'')::numeric),
       bool_or(NULLIF(s.account_no,'') IS NOT NULL),
       max(sec.secteur_key), max(l.lob_key), max(a.agence_key)
FROM stg.data_churn s
LEFT JOIN dwh.dim_secteur sec     ON sec.secteur_code = s.industry
LEFT JOIN dwh.dim_ligne_metier l  ON l.lob_code = s.lob::numeric::int
LEFT JOIN dwh.dim_agence a        ON a.branch_group = s.branch_group
GROUP BY s.customer_no;

-- fact_compte : 1 ligne par compte, après suppression des doublons ; exclut les lignes sans compte
INSERT INTO dwh.fact_compte (account_no, client_key, categorie_key, devise_key, motif_key, produit_key,
                             date_ouverture_key, date_cloture_key, churn, solde, montant, taux_fixe, product_status, start_date, maturity_date)
SELECT DISTINCT ON (s.account_no)
       s.account_no, c.client_key, cat.categorie_key, dv.devise_key, m.motif_key, p.produit_key,
       to_char(dwh.to_date8(s.acct_opening_date),'YYYYMMDD')::int,
       to_char(dwh.to_date8(s.acct_close_date),'YYYYMMDD')::int,
       CASE s.account_status WHEN 'Closed' THEN 1 ELSE 0 END,
       NULLIF(s.acct_balance,'')::numeric, NULLIF(s.amount,'')::numeric, NULLIF(s.fixedrate,'')::numeric,
       NULLIF(s.product_status,''), dwh.to_date8(s.startdate), dwh.to_date8(s.maturitydate)
FROM stg.data_churn s
JOIN dwh.dim_client c ON c.customer_no = s.customer_no
LEFT JOIN dwh.dim_categorie_compte cat ON cat.categorie_id = s.account_category
LEFT JOIN dwh.dim_devise dv            ON dv.devise_code = s.currency
LEFT JOIN dwh.dim_motif_cloture m      ON m.motif_id = s.closure_reason
LEFT JOIN dwh.dim_produit p ON p.product_group = COALESCE(NULLIF(s.product_group,''),'SANS_PRODUIT')
                           AND p.product_line  = COALESCE(NULLIF(s.product_line,''),'SANS_PRODUIT')
WHERE NULLIF(s.account_no,'') IS NOT NULL AND s.account_status IN ('Active','Closed')
ORDER BY s.account_no;

-- ---------------------------------------------------------------------
-- Contrôles de chargement (source vs entrepôt) : attendus issus de la phase 1
-- ---------------------------------------------------------------------
SELECT 'lignes staging'            AS controle, count(*) AS valeur, 483536 AS attendu FROM stg.data_churn
UNION ALL SELECT 'clients (dim_client)',   count(*), 363024 FROM dwh.dim_client
UNION ALL SELECT 'comptes (fact_compte)',  count(*), 410309 FROM dwh.fact_compte
UNION ALL SELECT 'comptes churn = 1',      count(*), 148215 FROM dwh.fact_compte WHERE churn = 1
UNION ALL SELECT 'clients sans compte',    count(*), 43984  FROM dwh.dim_client WHERE NOT a_un_compte;
