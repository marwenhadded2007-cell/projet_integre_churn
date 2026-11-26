# 05 - Application web (Phase 5)

Application Streamlit : indicateurs de synthèse, prévision du KPI, churn par segment,
simulation d'un profil **fictif**, page « clients à risque » protégée par mot de passe.

## Règles de confidentialité
- Le dépôt ne contient aucune donnée. `agregats/` et le modèle `.pkl` sont ignorés par git.
- L'application publique n'affiche que des agrégats (effectif minimum 20) et des profils fictifs.
- La liste de clients à risque reste locale, derrière `APP_PASSWORD`, jamais dans le dépôt.
- Sans agrégats, l'application affiche des données de démonstration fictives.

## Lancer
```
pip install -r requirements.txt
python export_agregats.py        # optionnel : crée agregats/*.csv depuis le DWH (mot de passe demandé)
streamlit run app.py
```
Variables optionnelles : `AGG_DIR`, `MODEL_PATH` (défaut `../04_machine_learning/models/model_final.pkl`), `APP_PASSWORD`.

## UML (`uml/`)
- `cas_utilisation.png` : cas d'utilisation global
- `sequence_prediction.png` : séquence « simuler le churn d'un profil fictif »
- `classes.png` : diagramme de classes
Sources : `.dot` (graphviz) et `.mmd` (Mermaid).

## Bonus : démarche DevOps
- Tests automatisés : `pip install pytest && pytest 05_web_app/tests -q` (9 tests : pages, authentification, tranches d'âge).
- Intégration continue : `.github/workflows/ci.yml` (tests, garde-fou « aucun .csv/.pbix/.pkl versionné », build Docker) à chaque push.
- Conteneur : `docker build -t churn-app 05_web_app && docker run -p 8501:8501 churn-app` (démonstration fictive par défaut).

## Bonus : accès mobile
L'interface Streamlit est responsive : ouvrir l'URL de l'application depuis le navigateur du téléphone
(même réseau local, ou après déploiement) et l'ajouter à l'écran d'accueil. Pas d'application native.
