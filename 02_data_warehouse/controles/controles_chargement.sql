-- Contrôles de chargement : source (staging) vs entrepôt. Chaque ligne doit avoir valeur = attendu.
SELECT 'lignes staging'     AS controle, count(*) AS valeur, 483536 AS attendu FROM stg.data_churn
UNION ALL SELECT 'clients (dim_client)',  count(*), 363024 FROM dwh.dim_client
UNION ALL SELECT 'comptes (fact_compte)', count(*), 410309 FROM dwh.fact_compte
UNION ALL SELECT 'comptes churn = 1',     count(*), 148215 FROM dwh.fact_compte WHERE churn = 1
UNION ALL SELECT 'clients sans compte',   count(*), 43984  FROM dwh.dim_client WHERE NOT a_un_compte;

-- Référentiels
SELECT 'categorie' AS dimension, count(*) AS valeur, 14 AS attendu FROM dwh.dim_categorie_compte
UNION ALL SELECT 'devise',       count(*), 5  FROM dwh.dim_devise
UNION ALL SELECT 'motif',        count(*), 12 FROM dwh.dim_motif_cloture
UNION ALL SELECT 'secteur',      count(*), 22 FROM dwh.dim_secteur
UNION ALL SELECT 'ligne_metier', count(*), 6  FROM dwh.dim_ligne_metier
UNION ALL SELECT 'agence',       count(*), 21 FROM dwh.dim_agence
UNION ALL SELECT 'produit',      count(*), 14 FROM dwh.dim_produit;

-- Intégrité : aucun compte orphelin (attendu 0)
SELECT count(*) AS comptes_orphelins
FROM dwh.fact_compte f LEFT JOIN dwh.dim_client c ON c.client_key = f.client_key
WHERE c.client_key IS NULL;
