from pathlib import Path

import pandas as pd
import pytest


@pytest.fixture
def input_dir(tmp_path: Path) -> Path:
    """Two small messy files: Excel with ISO dates, CSV with ';', dd.mm.yyyy and decimal commas."""
    d = tmp_path / "input"
    d.mkdir()
    pd.DataFrame({
        "Date": ["2026-01-05", "2026-01-06"],
        "Region": ["North", "South"],
        "Product": ["Pro", "Basic"],
        "Amount": [100.5, 200],
    }).to_excel(d / "a.xlsx", index=False)
    (d / "b.csv").write_text(
        "Date;Region;Product;Amount\n"
        "05.01.2026;North;Pro;100,50\n"      # duplicate of a.xlsx row 1
        "10.02.2026;;Basic;300\n"            # blank region
        "11.02.2026;West;Pro;\n",            # blank amount
        encoding="utf-8")
    return d
