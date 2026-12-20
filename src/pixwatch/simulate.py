"""Illustrative simulation: why the first hours decide how much a Pix fraud victim gets back.

Synthetic, not BCB data. Stolen money lands in a first mule account and is pushed onward through a
chain of accounts; each account forwards most of its balance after a random delay, and the last account
cashes out (withdrawal, crypto, merchant). When the victim reports, the system blocks what is still
sitting in the accounts it can reach:
- MED 1.0 reaches only the first receiving account.
- MED 2.0 traces the money through the chain and blocks every account it finds (up to MAX_HOPS).
Parameters are chosen so that MED 1.0 recovers roughly the share seen in the 2025 BCB data.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

MAX_HOPS = 5


def simulate(n: int = 20_000, report_hours=(0.5, 1, 2, 4, 8, 24, 48, 72), seed: int = 11,
             hops: int = 4, mean_delay_h: float = 1.5, forward_share: float = 0.91,
             cashout_delay_h: float = 3.0) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    # time at which money leaves each account in the chain (cumulative), per fraud
    delays = rng.exponential(mean_delay_h, size=(n, hops))
    leave = np.cumsum(delays, axis=1)
    cashout = leave[:, -1] + rng.exponential(cashout_delay_h, size=n)
    rows = []
    for t in report_hours:
        med1 = med2 = 0.0
        # balance in account k at time t: what arrived minus what was forwarded
        amount_in = 1.0
        for k in range(hops):
            arrived = (np.zeros(n) if k == 0 else leave[:, k - 1]) <= t
            forwarded = leave[:, k] <= t
            stays = amount_in * np.where(forwarded, 1 - forward_share, 1.0) * arrived
            if k == 0:
                med1 += stays
            if k < MAX_HOPS:
                med2 += stays
            amount_in = amount_in * forward_share
        # the last account still holds the money until cash-out
        last_holds = (leave[:, -1] <= t) & (cashout > t)
        med2 += amount_in * last_holds
        rows.append({"report_hours": t, "med1": 100 * med1.mean(), "med2": 100 * med2.mean()})
    return pd.DataFrame(rows)
