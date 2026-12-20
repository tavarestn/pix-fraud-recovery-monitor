"""Download the monthly Pix fraud statistics from the Central Bank of Brazil (BCB) open-data API.

Source: https://olinda.bcb.gov.br/olinda/servico/Pix_DadosAbertos/versao/v1/odata  (licence ODbL)
The function EstatisticasFraudesPix takes one month (AAAAMM) per call.
"""
from __future__ import annotations

import json
import urllib.request
from datetime import date
from pathlib import Path

import pandas as pd

BASE = "https://olinda.bcb.gov.br/olinda/servico/Pix_DadosAbertos/versao/v1/odata"
OUT = Path(__file__).resolve().parents[2] / "data" / "fraudes_pix.csv"


def month_url(ym: str) -> str:
    return f"{BASE}/EstatisticasFraudesPix(Database=@Database)?@Database=%27{ym}%27&$format=json"


def fetch_month(ym: str, opener=urllib.request.urlopen) -> list[dict]:
    try:
        with opener(month_url(ym), timeout=40) as r:
            return json.loads(r.read().decode("utf-8")).get("value", [])
    except Exception:  # the API answers 500 for months it does not have yet
        return []


def months(start: str = "202201", end: str | None = None) -> list[str]:
    end = end or date.today().strftime("%Y%m")
    y, m, out = int(start[:4]), int(start[4:]), []
    while f"{y}{m:02d}" <= end:
        out.append(f"{y}{m:02d}")
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def update(path: Path = OUT, fetcher=fetch_month) -> pd.DataFrame:
    """Fetch missing months (and re-fetch the last 3, which the BCB may revise) and save the CSV."""
    old = pd.read_csv(path) if path.exists() else pd.DataFrame(columns=["AnoMes"])
    have = sorted(str(x) for x in old.AnoMes)
    todo = [m for m in months() if m not in have] + have[-3:]
    rows = [r for ym in todo for r in fetcher(ym)]
    new = pd.DataFrame(rows)
    df = pd.concat([old, new]).drop_duplicates("AnoMes", keep="last").sort_values("AnoMes")
    df.to_csv(path, index=False)
    return df


if __name__ == "__main__":
    d = update()
    print(f"{len(d)} meses, de {d.AnoMes.min()} a {d.AnoMes.max()}")
