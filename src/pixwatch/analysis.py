"""Recovery of money lost to Pix fraud, from the BCB monthly statistics.

Definitions used throughout (all in R$, nominal):
- accepted   = ValorPixcontestadosaceitos: value of fraud claims accepted by the bank
- recovered  = returned in full + returned in part through the MED
- rate       = recovered / accepted (matches the BCB's PercentualdeDevolucao)
The BCB data satisfies: accepted = recovered + not returned (3 reasons) + residual not returned.
"""
from __future__ import annotations

import pandas as pd

MED2 = 202602  # MED 2.0 mandatory from 2 Feb 2026


def tidy(raw: pd.DataFrame) -> pd.DataFrame:
    d = pd.DataFrame({
        "ano_mes": raw["AnoMes"].astype(int),
        "claims": raw["QtdePixcontestados"],
        "accepted_n": raw["Qtdecontestacoesaceitas"],
        "accepted": raw["ValorPixcontestadosaceitos"],
        "recovered_full": raw["ValorPixdevolvidosintegralmente"],
        "recovered_part": raw["ValorPixdevolvidosparcialmente"],
        "lost_no_balance": raw["ValorPixnaodevolvidossaldoinsuficiente"],
        "lost_account_closed": raw["Valornaodevolvidoscontaencerrada"],
        "lost_other": raw["ValorPixnaodevolvidosmotivosdiversos"],
        "lost_residual": raw["ValorPixresidualnaodevolvido"],
        "blocked_returned": raw["ValorPixbloqueadoscautelarmenteedevolvidos"],
        "blocked_released": raw["ValorPixbloqueadoscautelarmenteeliberados"],
        "users_flagged": raw["QtdeUsuarioscommarcacoesdefraude"],
        "keys_flagged": raw["QtdeChavesPixcommarcacoesdefraude"],
        "bcb_rate": raw["PercentualdeDevolucao"],
    }).sort_values("ano_mes").reset_index(drop=True)
    d["recovered"] = d.recovered_full + d.recovered_part
    d["rate"] = 100 * d.recovered / d.accepted
    d["year"], d["month"] = d.ano_mes // 100, d.ano_mes % 100
    d["date"] = pd.to_datetime(d.ano_mes.astype(str), format="%Y%m")
    return d


def accounting_gap(d: pd.DataFrame) -> pd.Series:
    """Share of accepted value not explained by recovered + lost; should be ~0."""
    explained = d.recovered + d.lost_no_balance + d.lost_account_closed + d.lost_other + d.lost_residual
    return (explained - d.accepted).abs() / d.accepted


def year_to_date(d: pd.DataFrame) -> pd.DataFrame:
    """Same months in every year (Jan to the last month available), so years are comparable."""
    last = d[d.year == d.year.max()].month.max()
    g = d[d.month <= last].groupby("year")[
        ["accepted", "recovered", "lost_no_balance", "lost_account_closed", "lost_other", "lost_residual",
         "blocked_returned", "accepted_n", "claims"]].sum()
    g["rate"] = 100 * g.recovered / g.accepted
    g["not_recovered"] = g.accepted - g.recovered
    g["no_balance_share"] = 100 * g.lost_no_balance / g.not_recovered
    meses = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
    g.attrs["months"] = f"jan–{meses[last - 1]}"
    return g


def before_after_med2(d: pd.DataFrame) -> dict:
    """Recovery rate in the same calendar months, the year before MED 2.0 and the year after."""
    after = d[d.ano_mes >= MED2]
    months = set(after.month)
    before = d[(d.year == MED2 // 100 - 1) & d.month.isin(months)]
    rate = lambda x: 100 * x.recovered.sum() / x.accepted.sum()  # noqa: E731
    return {"months": f"{min(months):02d}–{max(months):02d}", "before": round(rate(before), 2),
            "after": round(rate(after), 2), "before_lost": before.accepted.sum() - before.recovered.sum(),
            "after_lost": after.accepted.sum() - after.recovered.sum()}
