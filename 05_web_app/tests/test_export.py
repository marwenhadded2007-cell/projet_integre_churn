import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from export_agregats import tranche_age  # noqa: E402


def test_tranche_age():
    res = tranche_age(pd.Series([2005, 1990, 1980, 1970, 1960, 1940, None]))
    assert list(res) == ["< 25", "25-34", "35-44", "45-54", "55-64", "65+", "Inconnu"]
