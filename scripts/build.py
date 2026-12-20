"""Refresh data (optional) and rebuild every figure and the summary.

    python scripts/build.py            # uses data/fraudes_pix.csv
    python scripts/build.py --fetch    # downloads new months from the BCB first
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd  # noqa: E402

from pixwatch import analysis, charts, fetch, simulate  # noqa: E402

UK_Q2_2026 = 92.0  # PSR APP scams reimbursement dashboard, Q2 2026 (updated 11 Dec 2026)


def main():
    if "--fetch" in sys.argv:
        fetch.update()
    d = analysis.tidy(pd.read_csv(ROOT / "data" / "fraudes_pix.csv"))
    ytd = analysis.year_to_date(d)
    sim = simulate.simulate()
    fig = ROOT / "docs" / "figures"
    fig.mkdir(parents=True, exist_ok=True)
    charts.recovery_rate(d, fig / "01_taxa_devolucao.png")
    charts.where_it_goes(ytd, fig / "02_destino_do_dinheiro.png")
    charts.simulation(sim, fig / "03_simulacao_med.png")
    charts.br_vs_uk(ytd.rate.iloc[-1], UK_Q2_2026, fig / "04_brasil_reino_unido.png")
    ba = analysis.before_after_med2(d)
    cur = ytd.iloc[-1]
    summary = {
        "last_month": int(d.ano_mes.max()),
        "ytd_months": ytd.attrs["months"],
        "ytd_accepted": round(cur.accepted), "ytd_recovered": round(cur.recovered),
        "ytd_rate": round(cur.rate, 2), "ytd_not_recovered": round(cur.not_recovered),
        "ytd_no_balance_share": round(cur.no_balance_share, 1),
        "previous_year_rate": round(ytd.rate.iloc[-2], 2),
        "med2_before": ba["before"], "med2_after": ba["after"], "med2_months": ba["months"],
        "sim": sim.round(1).to_dict(orient="records"),
    }
    (ROOT / "data" / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False))
    ytd.round(2).to_csv(ROOT / "data" / "acumulado_no_ano.csv")
    print(json.dumps({k: v for k, v in summary.items() if k != "sim"}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
