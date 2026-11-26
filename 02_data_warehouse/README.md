# 02 — Data Warehouse (phase 2)

Modèle en étoile PostgreSQL (base `churn_dwh`, schémas `stg` et `dwh`). **Grain du fait : 1 compte** (dédoublonné) ; les clients sans compte sont conservés dans `dim_client`.

![Schéma en étoile](schema/schema_etoile.png)

| Fichier | Contenu |
|---|---|
| `01_create_schema.sql` | Schémas `stg`/`dwh`, tables de staging et de références, 9 dimensions (dont `dim_date` 1975–2032), `fact_compte` |
| `00_fonctions.sql` | Fonction `dwh.to_date8` (dates `YYYYMMDD`, parfois `20240122.0`) |
| `02_load_dwh_sql_only.sql` | Alternative 100 % SQL au job `job_load_dwh` (mêmes résultats) |
| `controles/controles_chargement.sql` | Contrôles source ↔ entrepôt avec valeurs attendues |

## Ordre d'exécution
1. pgAdmin : `01_create_schema.sql`, puis `00_fonctions.sql`.
2. Talend (`../01_etl/talend/`) : `job_load_staging`, `job_load_ref`, `job_load_dwh`.
3. pgAdmin : `controles/controles_chargement.sql`.

## Résultats vérifiés
| Contrôle | Valeur |
|---|---|
| Lignes staging | 483 536 |
| Clients (`dim_client`) | 363 024 dont 43 984 sans compte |
| Comptes (`fact_compte`) | 410 309 dont 148 215 clos (churn = 1) |
| Dimensions | catégorie 14, devise 5, motif 12, secteur 22, ligne métier 6, agence 21, produit 14 |

## Fuite de cible (à respecter en phase 4)
`solde`, `categorie_key`, `devise_key`, `date_ouverture_key`, `date_cloture_key`, `motif_key` et `product_status` sont vides ou informés différemment selon l'état du compte (67,8 % de vide pour les comptes clos) : ne pas les utiliser comme variables explicatives du churn.
