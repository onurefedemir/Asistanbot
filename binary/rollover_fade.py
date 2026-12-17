"""Gün dönümü sıçramasının tersine giriş — ön kayıt 8 Aralık 2026 (kural bu tarihten sonra değiştirilmez).

Kural:
  - Sıçrama: binary.spikes'ın bulduğu ani mum (tipik dakikanın ≥10 katı), veri hatası olası olanlar hariç.
  - Saat: 00:00–01:59 TSİ (21:00–22:59 UTC; NY 17:00 gün dönümü ve sonrası).
  - Pariteler: OHLC verisi olanlar (EURUSD, GBPUSD, AUDUSD hariç).
  - Giriş: sıçrama mumundan 1 mum sonra, sıçramanın TERS yönüne; vade 5 dk.
  - Aynı paritede işlem açıkken gelen sıçramalar atlanır.
Geçmiş (20 Eki–7 Ara, örtüşmesiz): 170 doğru / 112 yanlış (%60,3); 29 gecenin 22'si artıda.
İleri test: yalnızca 2026-12-09 ve sonrası sayılır. Geçme: ≥ 300 işlem ve %70 ödemenin başa başı
(%58,8) üstünde p < 0,01.

    python -m binary.rollover_fade --candles candles --spikes spikes.csv --since 2026-12-09
"""

from __future__ import annotations

import argparse
import glob
from math import erfc, sqrt

import numpy as np
import pandas as pd

from .user_trend import load_csv

CLOSE_ONLY = {"EURUSD", "GBPUSD", "AUDUSD"}


def trades(frames, spikes: pd.DataFrame, since=None, expiry=5, delay=1):
    sp = spikes.copy()
    sp["ts"] = pd.to_datetime(sp["ts_utc"], utc=True)
    sp = sp[(~sp["veri_hatasi_olasi"].astype(bool)) & (~sp["pair"].isin(CLOSE_ONLY))
            & (sp["tsi"].str[11:13].isin(["00", "01"]))].sort_values("ts")
    if since is not None:
        sp = sp[sp["ts"] >= since]
    rows, free = [], {}
    for _, r in sp.iterrows():
        df = frames.get(r["pair"])
        if df is None:
            continue
        j = df.index.get_indexer([r["ts"]])[0]
        if j < 0 or j < free.get(r["pair"], -1):
            continue
        c = df["close"].to_numpy()
        ts = df.index.as_unit("s").asi8
        k0, k1 = j + delay, j + delay + expiry
        if k1 >= len(c) or ts[k1] - ts[j] != (delay + expiry) * 60:
            continue
        d = -1 if r["yon"] == "yukari" else 1
        mv = c[k1] - c[k0]
        rows.append({"parite": r["pair"], "tsi": r["tsi"], "yon": "CALL" if d == 1 else "PUT",
                     "sonuc": 0 if mv == 0 else (1 if np.sign(mv) == d else -1)})
        free[r["pair"]] = k1
    return pd.DataFrame(rows, columns=["parite", "tsi", "yon", "sonuc"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--candles", default="candles")
    ap.add_argument("--spikes", default="spikes.csv")
    ap.add_argument("--since", default="2026-12-09")
    ap.add_argument("--payout", type=float, default=0.70)
    a = ap.parse_args()
    frames = load_csv(sorted(glob.glob(f"{a.candles}/*.csv.gz")))
    t = trades(frames, pd.read_csv(a.spikes), since=pd.Timestamp(a.since, tz="UTC") if a.since else None)
    w, l, z = (t.sonuc == 1).sum(), (t.sonuc == -1).sum(), (t.sonuc == 0).sum()
    n = w + l
    be = 1 / (1 + a.payout)
    zz = (w - n * be - 0.5) / sqrt(n * be * (1 - be)) if n else 0
    p = 0.5 * erfc(zz / sqrt(2)) if n else float("nan")
    verdict = "GEÇTİ" if n >= 300 and p < 0.01 else "BEKLİYOR"
    print(f"Gün dönümü sıçraması tersine (5 dk) — {a.since or 'tüm veri'} sonrası: {w} doğru / {l} yanlış "
          f"(%{100*w/max(n,1):.1f}), {z} eşit · başa baş %{be*100:.1f} · p={p:.4f} → {verdict}")
    if len(t):
        print(t.tail(15).to_string(index=False))


if __name__ == "__main__":
    main()
