"""Kırılım → destek/direnç çiz → senaryo → risk yönetimiyle giriş (kullanıcı fikri, 8 Aralık 2026).

Kurallar sonuca bakılmadan sabitlendi:
  Seviye   : son N=20 mumun (sinyal mumu hariç) en yükseği / en düşüğü.
  Kırılım  : kapanış seviyenin üstünde (yukarı) / altında (aşağı). Kırılan seviye artık destek (yukarı kırılımda)
             ya da direnç (aşağı kırılımda) olarak çizilir.
  Senaryolar (her kırılımdan sonra en fazla W=10 mum izlenir, ilk gerçekleşen senaryo geçerli):
    S1 Momentum      : kırılım mumunda kırılım yönüne gir.
    S2 Geri test     : fiyat seviyeye döner (fitil seviyeye ± 0,2 ATR kadar yaklaşır) ve kırılım tarafında kapanır
                       → kırılım yönüne gir.
    S3 Sahte kırılım : kapanış seviyenin öbür tarafına 0,2 ATR'den fazla geçer → ters yöne gir.
  Risk yönetimi (R):
    R1 Kırılım mumu > 3 × ATR14 ise girme (sıçrama/haber mumu).
    R2 21:00–23:59 UTC (gün dönümü sıçramaları) girme.
    R3 Bir paritede aynı gün üst üste 2 kayıptan sonra o gün o paritede dur.
    R4 Parite başına günde en fazla 10 işlem.
Giriş sinyal mumundan 1 mum sonra, vade 3 ve 5 dk, işlemler örtüşmez. Yalnızca OHLC verisi olan 7 parite.

    python -m binary.breakout_sr --candles candles [--plot ornek.png]
"""

from __future__ import annotations

import argparse
import glob
from math import erfc, sqrt

import numpy as np
import pandas as pd

from .user_trend import load_csv

CLOSE_ONLY = {"EURUSD", "GBPUSD", "AUDUSD"}
N, W, TOL, SPIKE = 20, 10, 0.2, 3.0


def atr14(df):
    h, l, c = df["high"], df["low"], df["close"]
    tr = pd.concat([h - l, (h - c.shift()).abs(), (l - c.shift()).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1 / 14, adjust=False).mean().to_numpy()


def events(df: pd.DataFrame) -> list[dict]:
    """Her kırılım için seviye ve senaryo sinyallerini çıkarır (yalnızca o ana kadarki veriyle)."""
    o, h, l, c = (df[k].to_numpy() for k in ("open", "high", "low", "close"))
    a = atr14(df)
    hh = pd.Series(h).shift(1).rolling(N).max().to_numpy()
    ll = pd.Series(l).shift(1).rolling(N).min().to_numpy()
    up = (c > hh) & ~(np.r_[False, c[:-1] > hh[:-1]])   # yeni kırılım (önceki mum zaten kırılmış değilse)
    dn = (c < ll) & ~(np.r_[False, c[:-1] < ll[:-1]])
    out = []
    n = len(c)
    for i in np.flatnonzero(up | dn):
        d = 1 if up[i] else -1
        lvl = hh[i] if d == 1 else ll[i]
        tol = TOL * a[i]
        ev = {"i": i, "yon": d, "seviye": lvl, "spike": (h[i] - l[i]) > SPIKE * a[i], "S1": i, "S2": None, "S3": None}
        for j in range(i + 1, min(i + 1 + W, n)):
            if d == 1:
                if c[j] < lvl - tol:
                    ev["S3"] = j
                    break
                if l[j] <= lvl + tol and c[j] > lvl:
                    ev["S2"] = j
                    break
            else:
                if c[j] > lvl + tol:
                    ev["S3"] = j
                    break
                if h[j] >= lvl - tol and c[j] < lvl:
                    ev["S2"] = j
                    break
        out.append(ev)
    return out


def simulate(df, evs, scen, expiry, risk, delay=1):
    """Senaryonun işlemlerini sırayla oynatır; (zaman, sonuç) listesi döndürür. sonuç: 1 doğru, -1 yanlış, 0 eşit."""
    c = df["close"].to_numpy()
    ts = df.index.as_unit("s").asi8
    hours = df.index.hour.to_numpy()
    days = df.index.normalize().to_numpy()
    cand = []
    for ev in evs:
        j = ev[scen]
        if j is None:
            continue
        d = ev["yon"] if scen != "S3" else -ev["yon"]
        cand.append((j, d, ev["spike"]))
    cand.sort()
    res, free = [], -1
    day, streak, count = None, 0, 0
    for j, d, spike in cand:
        k0, k1 = j + delay, j + delay + expiry
        if j < free or k1 >= len(c) or ts[k1] - ts[j] != (delay + expiry) * 60:
            continue
        if risk:
            if spike or hours[j] >= 21:
                continue
            if days[j] != day:
                day, streak, count = days[j], 0, 0
            if streak >= 2 or count >= 10:
                continue
        mv = c[k1] - c[k0]
        r = 0 if mv == 0 else (1 if np.sign(mv) == d else -1)
        res.append((df.index[j], r))
        free = k1
        if risk:
            count += 1
            streak = streak + 1 if r == -1 else (0 if r == 1 else streak)
    return res


def pval(w, n):
    z = max(abs(w - 0.5 * n) - 0.5, 0) / sqrt(0.25 * n) if n else 0
    return erfc(z / sqrt(2))


def plot_examples(frames, path, k=4):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    picks = []
    for pair, df in frames.items():
        evs = events(df)
        for scen in ("S1", "S2", "S3"):
            ex = [e for e in evs if e[scen] is not None and 60 < e["i"] < len(df) - 30 and not e["spike"]
                  and e["i"] % 97 == 0][-1:]
            for e in ex:
                picks.append((pair, df, e, scen))
        if len(picks) >= 6:
            break
    picks = picks[:6]
    fig, axs = plt.subplots(2, 3, figsize=(15, 8))
    names = {"S1": "S1 Momentum", "S2": "S2 Geri test", "S3": "S3 Sahte kırılım"}
    for ax, (pair, df, e, scen) in zip(axs.flat, picks):
        i = e["i"]
        s = df.iloc[i - 40: i + 18]
        x = np.arange(len(s))
        for xi, (o, h, l, c) in zip(x, s[["open", "high", "low", "close"]].to_numpy()):
            col = "#2e7d32" if c >= o else "#c62828"
            ax.vlines(xi, l, h, color=col, lw=0.8)
            ax.vlines(xi, min(o, c), max(o, c), color=col, lw=4)
        bi = 40
        lvl = e["seviye"]
        ax.axhline(lvl, color="#1565c0", ls="--", lw=1.2)
        ax.text(1, lvl, " direnç→destek" if e["yon"] == 1 else " destek→direnç", color="#1565c0", va="bottom", fontsize=8)
        ax.axvline(bi, color="#888", lw=0.6)
        j = e[scen] - i + bi
        d = e["yon"] if scen != "S3" else -e["yon"]
        y = s["close"].iloc[j]
        ax.annotate("CALL" if d == 1 else "PUT", (j, y), xytext=(8, 22 * d), textcoords="offset points",
                    arrowprops=dict(arrowstyle="<-", color="#ef6c00"), color="#ef6c00", fontsize=9, weight="bold")
        ax.set_ylim(s["low"].min(), s["high"].max())
        ax.axvspan(j + 1, j + 6, color="#ffe0b2", alpha=0.5)
        ax.set_title(f"{pair} {s.index[bi]:%d.%m %H:%M} UTC — {names[scen]}", fontsize=9)
        ax.set_xticks([])
        ax.tick_params(axis="y", labelsize=7)
    fig.suptitle("Kırılım → seviye çizimi → senaryo → giriş (turuncu alan: 5 dk vade)", fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=110)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--candles", default="candles")
    ap.add_argument("--split", default="2026-11-20")
    ap.add_argument("--payout", type=float, default=0.70)
    ap.add_argument("--stake", type=float, default=10)
    ap.add_argument("--plot", default=None)
    a = ap.parse_args()
    frames = {k: v for k, v in load_csv(sorted(glob.glob(f"{a.candles}/*.csv.gz"))).items() if k not in CLOSE_ONLY}
    split = pd.Timestamp(a.split, tz="UTC")
    rows = []
    nev = 0
    for pair, df in frames.items():
        evs = events(df)
        nev += len(evs)
        for scen in ("S1", "S2", "S3"):
            for e in (3, 5):
                for risk in (False, True):
                    for t, r in simulate(df, evs, scen, e, risk):
                        rows.append((scen, e, risk, pair, "seçim" if t < split else "sınav", r))
    r = pd.DataFrame(rows, columns=["senaryo", "vade", "risk", "parite", "donem", "sonuc"])
    be = 1 / (1 + a.payout)
    print(f"Kırılım + destek/direnç senaryoları — 7 parite, {nev} kırılım. Giriş 1 mum gecikmeli.\n"
          f"Kâr: işlem başı {a.stake:.0f} $, ödeme %{a.payout*100:.0f} (başa baş %{be*100:.1f}), eşitler iade.\n")
    names = {"S1": "S1 Momentum", "S2": "S2 Geri test", "S3": "S3 Sahte kırılım"}
    for donem in ("tümü", "seçim", "sınav"):
        q = r if donem == "tümü" else r[r.donem == donem]
        print(f"— {donem.upper()} " + ("(20 Eki–7 Ara)" if donem == "tümü" else ""))
        for (s, e, rk), g in q.groupby(["senaryo", "vade", "risk"]):
            w, l, z = (g.sonuc == 1).sum(), (g.sonuc == -1).sum(), (g.sonuc == 0).sum()
            n = w + l
            kar = (w * a.payout - l) * a.stake
            print(f"  {names[s]:17s} {e} dk {'risk yön.' if rk else 'risksiz  '}: {w:5d} doğru / {l:5d} yanlış "
                  f"(%{100*w/max(n,1):4.1f}) {z:4d} eşit · p={pval(w, n):.3f} · kâr {kar:+,.0f} $")
        print()
    if a.plot:
        plot_examples(frames, a.plot)
        print("Örnek çizim:", a.plot)


if __name__ == "__main__":
    main()
