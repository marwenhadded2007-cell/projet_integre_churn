# Comparaison des modèles de churn

Test : 20 % des clients, découpage par client. Seuil de décision 0,5. Variables A (client, référence) puis B (client + produit, avec fuite) pour comparaison.

| features | modele | ROC_AUC | PR_AUC | F1 | Precision | Rappel |
|---|---|---|---|---|---|---|
| A_client | Baseline (prior) | 0.5 | 0.36 | 0.0 | 0.0 | 0.0 |
| A_client | Régression logistique | 0.6638 | 0.4968 | 0.5522 | 0.5104 | 0.6014 |
| A_client | Random Forest | 0.7119 | 0.575 | 0.5733 | 0.5319 | 0.6218 |
| A_client | XGBoost | 0.7129 | 0.5776 | 0.5774 | 0.53 | 0.6341 |
| A_client | Gradient Boosting (HGB) | 0.7115 | 0.5766 | 0.5772 | 0.5306 | 0.6327 |
| A_client | XGBoost optimisé | 0.71 | 0.5746 | 0.5746 | 0.5322 | 0.6243 |
| B_client+produit | Baseline (prior) | 0.5 | 0.36 | 0.0 | 0.0 | 0.0 |
| B_client+produit | Régression logistique | 0.8857 | 0.8378 | 0.7799 | 0.7513 | 0.8107 |
| B_client+produit | Random Forest | 0.9186 | 0.8973 | 0.8069 | 0.8113 | 0.8025 |
| B_client+produit | XGBoost | 0.9205 | 0.8998 | 0.8084 | 0.8125 | 0.8044 |
| B_client+produit | Gradient Boosting (HGB) | 0.9201 | 0.8994 | 0.8078 | 0.8129 | 0.8027 |

## Ablation (Gradient Boosting)

| features | modele | ROC_AUC | PR_AUC | F1 | Precision | Rappel |
|---|---|---|---|---|---|---|
| A_client | Gradient Boosting (HGB) | 0.7115 | 0.5766 | 0.5772 | 0.5306 | 0.6327 |
| B_client+produit | Gradient Boosting (HGB) | 0.9201 | 0.8994 | 0.8078 | 0.8129 | 0.8027 |
| C_client+produit+contrat | Gradient Boosting (HGB) | 0.9216 | 0.9012 | 0.812 | 0.8153 | 0.8087 |

## Test de fuite produit (comptes avec produit)

| features | ROC_AUC | PR_AUC |
|---|---|---|
| A_client (comptes avec produit) | 0.7506 | 0.371 |
| B_client+produit (comptes avec produit) | 0.7901 | 0.4829 |
