"""Tests automatisés : l'application doit s'ouvrir sans erreur avec les données de démonstration."""
import os
import sys
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "app.py")
PAGES = ["Indicateurs", "Prévision du KPI", "Segments", "Simuler un profil", "Clients à risque"]


@pytest.fixture(autouse=True)
def _env(tmp_path, monkeypatch):
    monkeypatch.setenv("AGG_DIR", str(tmp_path / "vide"))          # force les données de démonstration
    monkeypatch.setenv("MODEL_PATH", str(tmp_path / "absent.pkl"))  # modèle absent
    monkeypatch.delenv("APP_PASSWORD", raising=False)


@pytest.mark.parametrize("page", PAGES)
def test_page_sans_erreur(page):
    at = AppTest.from_file(APP, default_timeout=30).run()
    at.sidebar.radio[0].set_value(page).run()
    assert not at.exception


def test_demo_banner_affiche():
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert any("démonstration" in w.value for w in at.warning)


def test_page_clients_desactivee_sans_mot_de_passe():
    at = AppTest.from_file(APP, default_timeout=30).run()
    at.sidebar.radio[0].set_value("Clients à risque").run()
    assert any("Authentification non configurée" in w.value for w in at.warning)


def test_authentification_refuse_mauvais_mot_de_passe(monkeypatch):
    monkeypatch.setenv("APP_PASSWORD", "secret-test")
    at = AppTest.from_file(APP, default_timeout=30).run()
    at.sidebar.radio[0].set_value("Clients à risque").run()
    at.text_input[0].set_value("faux").run()
    at.button[0].click().run()
    assert not at.session_state["auth"] if "auth" in at.session_state else True
    assert any("incorrect" in e.value for e in at.error)
