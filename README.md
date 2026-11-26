# Projet Intégré — Analyse et Prédiction du Churn Client

> **École** : ESPRIT School of Business — Licence 3 Business Computing BI
> **Tuteurs** : Aymen Ben Brik et Hela Hammami · **Année** : 2026

## Composition de l'équipe

| Nom | Rôle principal | Email |
|---|---|---|
| Marwen Hadded | Toutes les étapes (données, ETL/DWH, reporting, modèles, déploiement) | marwen240520@gmail.com |

## Avancement

| Phase | Échéance | Statut |
|---|---|---|
| 1. Données (analyse univariée, synthèse) | semaine du 9/11 | Terminée |
| 2. DWH et ETL (étoile, jobs Talend, contrôles) | semaine du 16/11 | Terminée |
| 3. Reporting Power BI | 23/11 | Terminée (le .pbix reste hors dépôt) |
| 4. Modèles prédictifs | 1/12 | Terminée (notebooks 01 à 03 exécutés) |
| 5. Déploiement | 7/12 | En cours (application, tests, CI, Docker prêts) |

## Structure

| Dossier | Contenu |
|---|---|
| `01_etl/` | Notebook EDA (analyse univariée, exploration bivariée seaborn, tableau de bord Dash), synthèse par variable, jobs Talend exportés (sans mot de passe) |
| `02_data_warehouse/` | Scripts SQL PostgreSQL, schéma en étoile, contrôles de chargement |
| `03_power_bi/` | Mesures DAX et colonnes calculées (`mesures_dax.md`), captures des pages du rapport (sans donnée client) |
| `04_machine_learning/` | Notebooks : série temporelle (KPI, LSTM/RNN) et churn (modèles hors dépôt) |
| `05_web_app/` | Application Streamlit, export des agrégats, tests, Docker, diagrammes UML |
| `06_rapport/` | Rapport (Word et PDF) |
| `07_presentation/` | Présentation orale (PowerPoint et PDF) |

## Reproduire le chargement
1. Créer la base `churn_dwh` dans pgAdmin, puis exécuter `02_data_warehouse/01_create_schema.sql` et `00_fonctions.sql`.
2. Importer le projet Talend `01_etl/talend/PI_3LBC` et suivre `01_etl/talend/README.md` (mot de passe à ressaisir, chemins des fichiers à adapter).
3. Exécuter `job_load_staging`, `job_load_ref`, puis `job_load_dwh`.
4. Vérifier avec `02_data_warehouse/controles/controles_chargement.sql`.

## Règles
- Les données fournies sont réservées au projet : elles ne sont pas versionnées (voir `.gitignore`).
- Aucune tentative de ré-identification de l'établissement, d'une agence ou d'un client.
- Application publique : uniquement des agrégats et des profils fictifs.
