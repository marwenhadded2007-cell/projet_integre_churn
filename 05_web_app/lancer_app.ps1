# lancer_app.ps1 : lance l'application Streamlit avec le bon environnement
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

# Python de l'env churn_ml (meme versions que celles du modele)
$py = "$env:USERPROFILE\anaconda3\envs\churn_ml\python.exe"

# Page "Clients a risque" (profils fictifs) : mot de passe de demo
if (-not $env:APP_PASSWORD) { $env:APP_PASSWORD = Read-Host "Mot de passe (page clients a risque)" }

# Modele .pkl hors du depot : adapte ce chemin si besoin
$env:MODEL_PATH = "..\04_machine_learning\models\model_final.pkl"

& $py -m streamlit run app.py
