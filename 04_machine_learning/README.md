# 04 — Machine Learning (phase 4)

| Notebook | Contenu | Statut |
|---|---|---|
| `notebooks/01_kpi_serie_temporelle.ipynb` | KPI = clôtures hebdomadaires de comptes ; semaines à zéro, pics, tendance, saisonnalité, ACF/PACF, stationnarité | Prêt, à exécuter sur l'entrepôt local |
| `notebooks/02_lstm_rnn.ipynb` | RNN et LSTM (5 graines) contre naïf, naïf saisonnier, moyenne mobile et ARIMA ; MAE et RMSE sur la fin de la série | Prêt, dépend du 01 |
| `notebooks/03_churn_ml.ipynb` | Churn : audit de fuite de cible, split par client, 5 modèles, ablation, XGBoost optimisé, SHAP | Prêt, à exécuter sur l'entrepôt local |
| `comparison.md` | Tableau comparatif des modèles (généré par le notebook 03) | Après exécution |

Ordre d'exécution : 01, puis 02, puis 03.

Règles :
- Le mot de passe PostgreSQL est demandé à l'exécution (jamais écrit dans un notebook).
- Aucun identifiant client ou compte n'est affiché ni exporté. Seules des séries agrégées et des métriques sont enregistrées.
- `data_local/` (série hebdomadaire) et `models/` (modèle final `.pkl`) restent **hors du dépôt** (voir `.gitignore`).

Installation : `pip install -r requirements.txt` à la racine (pandas, scikit-learn, xgboost, shap, statsmodels, tensorflow, sqlalchemy, psycopg2-binary, jupyterlab).
