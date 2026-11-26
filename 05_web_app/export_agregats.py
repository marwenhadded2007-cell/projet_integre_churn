"""Exporte des AGRÉGATS depuis le DWH vers `agregats/` (dossier ignoré par git).

Usage :  python export_agregats.py
Le mot de passe PostgreSQL est demandé à l'exécution. Aucun identifiant client ou compte n'est exporté.
Les modalités de moins de MIN_EFFECTIF comptes sont supprimées (confidentialité).
"""
import getpass
import os
from pathlib import Path

import numpy as np
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

OUT = Path(os.environ.get("AGG_DIR", Path(__file__).resolve().parent / "agregats"))
MIN_EFFECTIF = 20


def moteur():
    pwd = os.environ.get("PGPASSWORD") or getpass.getpass("Mot de passe PostgreSQL : ")
    return create_engine(URL.create("postgresql+psycopg2", username=os.environ.get("PGUSER", "postgres"),
                                    password=pwd, host=os.environ.get("PGHOST", "localhost"),
                                    port=int(os.environ.get("PGPORT", "5432")),
                                    database=os.environ.get("PGDATABASE", "churn_dwh")))


def tranche_age(birth_period):
    age = 2024 - pd.to_numeric(birth_period, errors="coerce")
    bins = [-np.inf, 25, 35, 45, 55, 65, np.inf]
    labels = ["< 25", "25-34", "35-44", "45-54", "55-64", "65+"]
    out = pd.cut(age, bins=bins, labels=labels, right=False).astype(object)
    return out.where(age.notna(), "Inconnu")


def exporter(engine):
    OUT.mkdir(parents=True, exist_ok=True)
    fact = pd.read_sql("SELECT client_key, produit_key, churn FROM dwh.fact_compte", engine)
    client = pd.read_sql("SELECT * FROM dwh.dim_client", engine)
    produit = pd.read_sql("SELECT produit_key, product_line FROM dwh.dim_produit", engine)
    fact["churn"] = fact["churn"].astype(int)

    ind = pd.DataFrame({"indicateur": ["Nb comptes", "Nb comptes clos", "Taux churn compte", "Nb clients"],
                        "valeur": [len(fact), int(fact["churn"].sum()), fact["churn"].mean(), len(client)]})
    ind.to_csv(OUT / "indicateurs.csv", index=False)

    serie = pd.read_csv("../04_machine_learning/data_local/serie_hebdo.csv") \
        if Path("../04_machine_learning/data_local/serie_hebdo.csv").exists() else None
    if serie is None:
        q = """SELECT d.lundi_semaine AS semaine, COUNT(*) AS nb_clotures
               FROM dwh.fact_compte f JOIN dwh.dim_date d ON d.date_key = f.date_cloture_key
               WHERE f.churn = 1 GROUP BY d.lundi_semaine ORDER BY d.lundi_semaine"""
        serie = pd.read_sql(q, engine)
    serie.to_csv(OUT / "serie_hebdo.csv", index=False)

    df = fact.merge(client, on="client_key", how="left").merge(produit, on="produit_key", how="left")
    df["tranche_age"] = tranche_age(df["birth_period"])
    df["produit"] = df["product_line"]
    parts = []
    for dim in ["tranche_age", "produit", "nature_client", "score_kyc"]:
        g = df.groupby(dim, dropna=False)["churn"].agg(nb_comptes="size", nb_clos="sum").reset_index()
        g = g.rename(columns={dim: "modalite"})
        g["modalite"] = g["modalite"].fillna("Inconnu").astype(str)
        g = g[g["nb_comptes"] >= MIN_EFFECTIF]
        g["taux_churn"] = g["nb_clos"] / g["nb_comptes"]
        g.insert(0, "dimension", dim)
        parts.append(g)
    pd.concat(parts, ignore_index=True).to_csv(OUT / "segments.csv", index=False)
    print("Agrégats écrits dans", OUT)


if __name__ == "__main__":
    exporter(moteur())
