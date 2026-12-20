"""Figures for the README (PNG, Portuguese labels)."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
BLUE, ORANGE, GREY, LIGHT = "#257de0", "#f47230", "#bdbdbd", "#f9c3a3"
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": GRID,
                     "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
                     "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 150,
                     "savefig.bbox": "tight", "savefig.facecolor": "white", "text.parse_math": False})
SRC = dict(fontsize=8, color=INK2)


def bi(v):
    return f"R$ {v / 1e9:.1f} bi".replace(".", ",")


def _title(fig, t, s):
    fig.text(0.01, 1.05, t, fontsize=14, weight="bold", color=INK)
    fig.text(0.01, 1.0, s, fontsize=10, color=INK2)


def recovery_rate(d: pd.DataFrame, out: Path):
    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.plot(d.date, d.rate, color=BLUE, linewidth=2)
    roll = d.rate.rolling(6).mean()
    ax.plot(d.date, roll, color=INK2, linewidth=1, linestyle="--")
    ax.axvline(pd.Timestamp("2026-02-01"), color=ORANGE, linewidth=1.5)
    ax.text(pd.Timestamp("2026-02-10"), d.rate.max() * 0.98, "MED 2.0\nobrigatório", color=INK, fontsize=9, va="top")
    last = d.iloc[-1]
    ax.annotate(f"{last.rate:.1f}%".replace(".", ","), (last.date, last.rate), xytext=(6, 0),
                textcoords="offset points", fontsize=9, weight="bold", color=INK, va="center")
    ax.set_ylim(0, max(18, d.rate.max() * 1.1))
    ax.set_ylabel("% do valor devolvido")
    ax.yaxis.grid(True, color=GRID)
    ax.set_axisbelow(True)
    _title(fig, "De cada R$ 100 levados em golpes no Pix em 2026, só cerca de R$ 13 voltaram",
           "Valor devolvido pelo MED sobre o valor das contestações aceitas, por mês. Tracejado: média de 6 meses.")
    fig.text(0.01, -0.05, f"Fonte: Banco Central do Brasil, dados abertos do Pix (EstatisticasFraudesPix), "
             f"{MESES[d.month.iloc[0] - 1]}/{d.year.iloc[0]} a {MESES[last.month - 1]}/{last.year}.", **SRC)
    fig.savefig(out)
    plt.close(fig)


def where_it_goes(ytd: pd.DataFrame, out: Path):
    parts = [("recovered", "Devolvido pelo MED", BLUE), ("lost_no_balance", "Não devolvido: conta sem saldo", ORANGE),
             ("lost_account_closed", "Não devolvido: conta encerrada", LIGHT),
             ("lost_other", "Não devolvido: outros motivos", GREY), ("lost_residual", "Resíduo não devolvido", "#dedede")]
    fig, ax = plt.subplots(figsize=(9, 4.4))
    years = [str(y) for y in ytd.index]
    left = pd.Series(0.0, index=ytd.index)
    for col, lab, colr in parts:
        ax.barh(years, ytd[col] / 1e9, left=left / 1e9, color=colr, height=0.62, label=lab, edgecolor="white", linewidth=1)
        left += ytd[col]
    for i, (y, r) in enumerate(ytd.iterrows()):
        ax.text(r.accepted / 1e9 + 0.08, i, f"{bi(r.accepted)}  ·  {r.rate:.1f}% devolvido".replace(".", ",", 1),
                va="center", fontsize=9, color=INK)
    ax.set_xlim(0, ytd.accepted.max() / 1e9 * 1.45)
    ax.set_xlabel("R$ bilhões")
    ax.invert_yaxis()
    ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.14), ncol=3, fontsize=8, frameon=False)
    ax.xaxis.grid(True, color=GRID)
    ax.set_axisbelow(True)
    _title(fig, "O dinheiro some antes da devolução: na maioria, a conta já está vazia",
           f"Contestações aceitas por golpe no Pix, {ytd.attrs['months']} de cada ano, e o destino de cada real")
    fig.text(0.01, -0.12, "Fonte: Banco Central do Brasil, EstatisticasFraudesPix. Valores nominais.", **SRC)
    fig.savefig(out)
    plt.close(fig)


def simulation(sim: pd.DataFrame, out: Path):
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    x = range(len(sim))
    ax.plot(x, sim.med2, color=BLUE, linewidth=2, marker="o", label="MED 2.0: segue o dinheiro por várias contas")
    ax.plot(x, sim.med1, color=ORANGE, linewidth=2, marker="o", label="MED 1.0: só a primeira conta")
    ax.set_xticks(list(x))
    ax.set_xticklabels(["30 min" if h == 0.5 else f"{h:g} h" for h in sim.report_hours])
    ax.set_xlabel("tempo entre o golpe e o pedido de devolução")
    ax.set_ylabel("% do valor bloqueado")
    ax.set_ylim(0, 105)
    ax.yaxis.grid(True, color=GRID)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=9)
    _title(fig, "Cada hora conta: quanto dá para bloquear se a vítima avisa rápido",
           "Simulação ilustrativa com contas laranja em cadeia. Não é dado do Banco Central.")
    fig.text(0.01, -0.06, "Modelo: o dinheiro passa por 4 contas com atrasos aleatórios (média de 1,5 h por salto) e é sacado no fim.\n"
             "Parâmetros escolhidos para o MED 1.0 devolver perto dos 9% vistos em 2025. Código em src/pixwatch/simulate.py.", **SRC)
    fig.savefig(out)
    plt.close(fig)


def br_vs_uk(br_rate: float, uk_rate: float, out: Path):
    fig, ax = plt.subplots(figsize=(7, 3))
    ax.barh(["Reino Unido\n(reembolso obrigatório)", "Brasil\n(devolução pelo MED)"], [uk_rate, br_rate],
            color=[GREY, BLUE], height=0.55)
    for i, v in enumerate([uk_rate, br_rate]):
        ax.text(v + 1.5, i, f"{v:.0f}%".replace(".", ","), va="center", fontsize=12, weight="bold", color=INK)
    ax.set_xlim(0, 110)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    _title(fig, "Quanto volta para a vítima de golpe por transferência",
           "Mecanismos diferentes: no Reino Unido o banco reembolsa; no Brasil, só volta o que é achado na conta.")
    fig.text(0.01, -0.12, "Fontes: Payment Systems Regulator (UK), 2º tri de 2026, painel atualizado em 11/12/2026; "
             "Banco Central do Brasil, jan–out de 2026.", **SRC)
    fig.savefig(out)
    plt.close(fig)
