# Jobs Talend (Talend Open Studio 8.0.1)

Projet exporté : `PI_3LBC/` (importable via *Fichier > Importer des éléments*). **Aucun mot de passe ni donnée n'est versionné.**

| Job | Rôle | Résultat attendu |
|---|---|---|
| `job_load_staging` | `tFileInputDelimited` (CSV, séparateur `,`, en-tête 1) -> `tDBOutput` `stg.data_churn` | 483 536 lignes |
| `job_load_ref` | 5 × `tFileInputExcel` -> `tDBOutput` `stg.ref_*` | 14 / 12 / 5 / 22 / 6 |
| `job_load_dwh` | `tDBRow` TRUNCATE -> 7 dimensions -> `dim_client` -> `fact_compte` (ordre imposé par `On Subjob Ok`) | 363 024 clients, 410 309 comptes |

## Avant d'exécuter
1. Exécuter `02_data_warehouse/01_create_schema.sql` puis `00_fonctions.sql` dans pgAdmin.
2. Reconfigurer la connexion `pg_churn_dwh` (Métadonnées) : mot de passe à saisir (volontairement vidé), puis le sélectionner à nouveau dans les composants en mode Built-in.
3. Adapter les chemins des fichiers (`C:/pi/data_churn.csv`, `C:/pi/*.xlsx`) : les données restent hors du dépôt.
4. Ordre : `job_load_staging` -> `job_load_ref` -> `job_load_dwh`.
5. Contrôler avec `02_data_warehouse/controles/controles_chargement.sql`.

## Points d'attention
- Colonnes de `stg.data_churn` en minuscules, l'action sur la table des `tDBOutput` doit rester « Par défaut » (jamais « Supprimer et créer »).
- `dim_client` : paramètre JDBC `stringtype=unspecified` pour les colonnes de dates.
