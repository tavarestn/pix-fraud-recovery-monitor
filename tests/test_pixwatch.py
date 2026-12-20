from pathlib import Path

import pandas as pd

from pixwatch import analysis as A
from pixwatch import fetch, simulate

RAW = pd.read_csv(Path(__file__).resolve().parents[1] / "data" / "fraudes_pix.csv")
D = A.tidy(RAW)


def test_bcb_accounting_identity_holds_every_month():
    # accepted = recovered + not returned (3 reasons) + residual
    assert A.accounting_gap(D).max() < 1e-9


def test_our_rate_matches_the_bcb_published_rate():
    assert (D.rate - D.bcb_rate).abs().max() < 0.01


def test_months_are_complete_and_unique():
    assert D.ano_mes.is_unique and D.ano_mes.is_monotonic_increasing
    expected = fetch.months(str(D.ano_mes.min()), str(D.ano_mes.max()))
    assert [str(x) for x in D.ano_mes] == expected


def test_year_to_date_compares_the_same_months():
    ytd = A.year_to_date(D)
    assert ytd.index.max() == D.year.max()
    assert (ytd.recovered < ytd.accepted).all()
    assert ytd.no_balance_share.between(40, 80).all()


def test_before_after_med2_uses_the_same_calendar_months():
    ba = A.before_after_med2(D)
    assert ba["months"].startswith("02")
    assert 0 < ba["before"] < 100 and 0 < ba["after"] < 100


def test_simulation_behaves():
    s = simulate.simulate(n=4000)
    assert (s.med2 >= s.med1 - 1e-9).all()
    assert s.med1.is_monotonic_decreasing and s.med2.is_monotonic_decreasing
    assert 5 < s.med1.iloc[-1] < 15  # close to the 2025 BCB rate by construction


def test_update_merges_new_months_without_duplicates(tmp_path):
    p = tmp_path / "f.csv"
    RAW.head(3).to_csv(p, index=False)
    def fake(ym):
        return [{**RAW.iloc[0].to_dict(), "AnoMes": int(ym)}] if ym <= "202203" else []
    out = fetch.update(p, fetcher=fake)
    assert out.AnoMes.is_unique and len(out) == 3
