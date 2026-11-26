"""Application web Churn : indicateurs agrégés, prévision du KPI, simulation d'un profil FICTIF.

Règles :
- l'application n'affiche que des agrégats et des profils fictifs ;
- aucune liste de clients réels, aucune donnée dans le dépôt ;
- sans fichiers dans `agregats/` (ignorés par git), l'application affiche des données de démonstration fictives.
"""
import os
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

BASE = Path(__file__).resolve().parent
AGG_DIR = Path(os.environ.get("AGG_DIR", BASE / "agregats"))
MODEL_PATH = Path(os.environ.get("MODEL_PATH",
                                 BASE.parent / "04_machine_learning" / "models" / "model_final.pkl"))

st.set_page_config(page_title="Churn client", page_icon="📉", layout="wide")


# ---------------------------------------------------------------- données (agrégats ou démonstration)
def _demo_indicateurs():
    return pd.DataFrame({"indicateur": ["Nb comptes", "Nb comptes clos", "Taux churn compte", "Nb clients"],
                         "valeur": [100000, 30000, 0.30, 80000]})


def _demo_serie():
    rng = np.random.default_rng(0)
    idx = pd.date_range("2021-01-04", periods=150, freq="7D")
    y = rng.poisson(40, len(idx)).astype(float)
    y[[20, 55, 90]] = [900, 1200, 700]
    return pd.DataFrame({"semaine": idx, "nb_clotures": y})


def _demo_segments():
    rows = []
    for dim, mods in {"tranche_age": ["< 25", "25-34", "35-44", "45-54", "55-64", "65+"],
                      "produit": ["Produit A", "Produit B", "Produit C", "Produit D"],
                      "nature_client": ["Type 1", "Type 2", "Type 3"]}.items():
        rng = np.random.default_rng(len(dim))
        for m in mods:
            n = int(rng.integers(500, 5000))
            c = int(n * rng.uniform(0.1, 0.6))
            rows.append({"dimension": dim, "modalite": m, "nb_comptes": n, "nb_clos": c, "taux_churn": c / n})
    return pd.DataFrame(rows)


@st.cache_data
def charger(nom: str):
    """Retourne (dataframe, est_demo)."""
    f = AGG_DIR / f"{nom}.csv"
    if f.exists():
        df = pd.read_csv(f)
        if "semaine" in df.columns:
            df["semaine"] = pd.to_datetime(df["semaine"])
        return df, False
    return {"indicateurs": _demo_indicateurs, "serie_hebdo": _demo_serie, "segments": _demo_segments}[nom](), True


def bandeau_demo(est_demo: bool):
    if est_demo:
        st.warning("Données de démonstration (fictives). Les agrégats réels sont chargés depuis `agregats/` "
                   "après exécution de `export_agregats.py`.")


# ---------------------------------------------------------------- modèle
@st.cache_resource
def charger_modele():
    if not MODEL_PATH.exists():
        return None
    import joblib
    return joblib.load(MODEL_PATH)


def niveau_risque(p: float) -> str:
    return "faible" if p < 0.30 else ("moyen" if p < 0.50 else "élevé")


# ---------------------------------------------------------------- pages
def page_indicateurs():
    st.header("Indicateurs de synthèse")
    ind, demo = charger("indicateurs")
    bandeau_demo(demo)
    d = dict(zip(ind["indicateur"], ind["valeur"]))
    cols = st.columns(4)
    cols[0].metric("Comptes", f"{int(d.get('Nb comptes', 0)):,}".replace(",", " "))
    cols[1].metric("Comptes clos", f"{int(d.get('Nb comptes clos', 0)):,}".replace(",", " "))
    cols[2].metric("Taux de churn (comptes)", f"{float(d.get('Taux churn compte', 0)):.2%}")
    cols[3].metric("Clients", f"{int(d.get('Nb clients', 0)):,}".replace(",", " "))

    st.subheader("Clôtures de comptes par semaine")
    serie, demo2 = charger("serie_hebdo")
    st.line_chart(serie.set_index("semaine")["nb_clotures"])
    st.caption("Les clôtures sont concentrées sur quelques semaines : lecture à faire avec la moyenne mobile.")
    st.line_chart(serie.set_index("semaine")["nb_clotures"].rolling(8, min_periods=1).mean())


def page_prevision():
    st.header("Prévision du KPI : clôtures hebdomadaires")
    serie, demo = charger("serie_hebdo")
    bandeau_demo(demo)
    prev_file = AGG_DIR / "prevision.csv"
    df = serie.set_index("semaine")[["nb_clotures"]].rename(columns={"nb_clotures": "réel"})
    if prev_file.exists():
        prev = pd.read_csv(prev_file, parse_dates=["semaine"]).set_index("semaine")
        df = df.join(prev[["prevision_lstm", "prevision_naive"]], how="outer")
        st.line_chart(df.tail(60))
        st.caption("Prévision à une semaine (LSTM) comparée à la prévision naïve, sur la fin de la série.")
    else:
        st.info("Prévision non disponible : exécuter le notebook 02 (LSTM/RNN) puis `export_agregats.py`.")
        st.line_chart(df.tail(60))


def page_segments():
    st.header("Analyse du churn par segment")
    seg, demo = charger("segments")
    bandeau_demo(demo)
    dim = st.selectbox("Axe d'analyse", sorted(seg["dimension"].unique()))
    sub = seg[seg["dimension"] == dim].sort_values("taux_churn", ascending=False)
    st.bar_chart(sub.set_index("modalite")["taux_churn"])
    st.dataframe(sub.assign(taux_churn=(sub["taux_churn"] * 100).round(1).astype(str) + " %")
                 [["modalite", "nb_comptes", "nb_clos", "taux_churn"]], hide_index=True)
    st.caption("Les modalités de moins de 20 comptes sont masquées (confidentialité).")


def page_simulation():
    st.header("Simuler le churn d'un profil fictif")
    st.info("Saisir un profil **fictif**. Aucune donnée client réelle n'est utilisée ni enregistrée.")
    modele = charger_modele()
    if modele is None:
        st.error("Modèle non disponible : exécuter le notebook `03_churn_ml.ipynb` "
                 "(il enregistre `models/model_final.pkl`, hors dépôt).")
        return

    colonnes = list(getattr(modele, "feature_names_in_", []))

    def options(col, defaut):
        """Modalités connues du modèle pour une variable catégorielle (sinon liste par défaut)."""
        try:
            enc = modele.named_steps["prep"].named_transformers_["cat"]
            cats = enc.categories_[list(enc.feature_names_in_).index(col)]
            return [str(c) for c in cats]
        except Exception:
            return defaut

    c1, c2 = st.columns(2)
    saisie = {}
    saisie["age_approx"] = c1.number_input("Âge approximatif", 18, 100, 40)
    saisie["anciennete_ans"] = c1.number_input("Ancienneté client (ans)", 0.0, 60.0, 5.0, step=0.5)
    saisie["salary"] = c1.number_input("Salaire (valeur indicative)", 0.0, 100000.0, 800.0, step=50.0)
    for col, titre, zone in [("nature_client", "Nature client", c2), ("score_kyc", "Score KYC", c2),
                             ("marital_status", "Situation familiale", c2)]:
        if col in colonnes:
            saisie[col] = zone.selectbox(titre, options(col, ["Inconnu"]))

    if st.button("Calculer la probabilité de churn"):
        ligne_df = pd.DataFrame([{c: saisie.get(c, np.nan) for c in colonnes}])
        p = float(modele.predict_proba(ligne_df)[0, 1])
        st.metric("Probabilité de churn estimée", f"{p:.1%}")
        st.progress(min(max(p, 0.0), 1.0))
        st.write(f"Niveau de risque : **{niveau_risque(p)}** (indicatif).")
        st.caption("Les variables non saisies sont traitées comme manquantes. "
                   "Le modèle n'utilise que le profil client (pas le produit : voir l'étude de fuite de cible). "
                   "C'est un outil d'aide à la décision, non une décision.")


def page_clients_risque():
    st.header("Clients à risque (accès restreint)")
    mot_de_passe = os.environ.get("APP_PASSWORD")
    if not mot_de_passe:
        st.warning("Authentification non configurée (variable `APP_PASSWORD`). Page désactivée.")
        return
    if not st.session_state.get("auth"):
        saisi = st.text_input("Mot de passe", type="password")
        if st.button("Se connecter"):
            if saisi == mot_de_passe:
                st.session_state["auth"] = True
                st.rerun()
            else:
                st.error("Mot de passe incorrect.")
        return
    st.success("Connecté.")
    st.write("Cette page affichera la liste des clients à risque, **uniquement en local**. "
             "Aucune liste de clients n'est incluse dans le dépôt ni dans l'application publique.")
    fictifs = pd.DataFrame({"identifiant": [f"CLIENT-FICTIF-{i:03d}" for i in range(1, 6)],
                            "probabilité de churn": [0.82, 0.77, 0.71, 0.66, 0.61]})
    st.dataframe(fictifs, hide_index=True)
    if st.button("Se déconnecter"):
        st.session_state["auth"] = False
        st.rerun()


PAGES = {"Indicateurs": page_indicateurs, "Prévision du KPI": page_prevision,
         "Segments": page_segments, "Simuler un profil": page_simulation,
         "Clients à risque": page_clients_risque}

st.sidebar.title("Churn client")
choix = st.sidebar.radio("Navigation", list(PAGES))
st.sidebar.caption("Projet Intégré, ESPRIT School of Business")
PAGES[choix]()
