"""Parite bazlı Pocket ödemesine göre yeniden sayım + 5 yeni gösterge testi.

Kullanıcı isteği (15 Aralık 2026): başa baş eşiği sabit %58,8 yerine her paritenin kendi
ödemesinden hesaplanır. Ödemeler 14 Ara 07:42 TSİ Pocket demo ekranından tek bir okumadır
(dakikada değişir); başa baş = 1 / (1 + ödeme).

Sayılan kurallar (yalnızca Pocket'ta açık 7 OTC olmayan parite):
  - RSI+MACD temel ve düzeltmeler (F2a, F3a, F3c): 29 Kas sonrası, 5 dk, 1 mum gecikme
  - Kural v3 (kullanıcının grafik okuması): sinyal mumu kapanışı, 3 mum
  - Gece sıçraması tersine (ön kayıtlı aday): 9 Ara sonrası ve tüm geçmiş, 5 dk
  - 5 yeni gösterge (sonuçlara bakılmadan sabitlendi, 15 Ara 2026), dönüş anında sinyal:
      Supertrend (10, 3)       5 dk : yön yukarı dönerse CALL, aşağı dönerse PUT
      Heikin Ashi              3 dk : HA mum rengi kırmızıdan yeşile dönerse CALL, tersi PUT
      Fisher Transform (10)    3 dk : Fisher kendi bir önceki değerini (tetik) yukarı keserse CALL
      Hull MA (21)             5 dk : HMA eğimi aşağıdan yukarıya dönerse CALL, tersi PUT
      Ichimoku (9, 26)         5 dk : Tenkan Kijun'u yukarı keserse CALL, aşağı keserse PUT
    Giriş 1 mum gecikmeli, işlemler örtüşmez, eşitler sayılmaz. Seçim < 2026-11-20 ≤ sınav.

Kullanım:
    python -m binary.payout_recount --candles <klasör> --spikes <spikes.csv>
"""

from __future__ import annotations

import argparse
import glob
from math import erfc, sqrt

import numpy as np
import pandas as pd

from . import backtest, rollover_fade, rsi_macd, user_reading
from .user_trend import load_csv

# 14 Ara 2026 07:42 TSİ Pocket demo ödemeleri (kullanıcının okuması)
PAYOUT = {"USDJPY": 0.64, "USDCHF": 0.58, "USDCAD": 0.58, "AUDCAD": 0.58,
          "EURJPY": 0.78, "GBPJPY": 0.53, "EURGBP": 0.59}
SPLIT = pd.Timestamp("2026-11-20", tz="UTC")


def be(pair: str) -> float:
    return backtest.breakeven(PAYOUT[pair])


def p_above(w: int, n: int, p0: float) -> float:
    """Tek yönlü: isabet p0'dan büyük mü (normal yaklaşım)."""
    if n == 0:
        return 1.0
    z = (w - n * p0 - 0.5) / sqrt(n * p0 * (1 - p0))
    return 0.5 * erfc(z / sqrt(2))


# ---------------- göstergeler ----------------
def _atr(df, n):
    h, l, c = df["high"], df["low"], df["close"]
    tr = pd.concat([h - l, (h - c.shift()).abs(), (l - c.shift()).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1 / n, adjust=False).mean()


def supertrend(df, n=10, m=3.0):
    h, l, c = (df[k].to_numpy() for k in ("high", "low", "close"))
    atr = _atr(df, n).to_numpy()
    hl2 = (h + l) / 2
    ub, lb = hl2 + m * atr, hl2 - m * atr
    fu, fl = ub.copy(), lb.copy()
    d = np.ones(len(c), int)
    for i in range(1, len(c)):
        fu[i] = ub[i] if (ub[i] < fu[i - 1] or c[i - 1] > fu[i - 1]) else fu[i - 1]
        fl[i] = lb[i] if (lb[i] > fl[i - 1] or c[i - 1] < fl[i - 1]) else fl[i - 1]
        d[i] = 1 if c[i] > fu[i - 1] else (-1 if c[i] < fl[i - 1] else d[i - 1])
    s = np.zeros(len(c), int)
    s[1:] = np.where(d[1:] != d[:-1], d[1:], 0)
    s[: n + 1] = 0
    return s


def heikin_ashi(df):
    o, h, l, c = (df[k].to_numpy() for k in ("open", "high", "low", "close"))
    hc = (o + h + l + c) / 4
    ho = np.empty_like(hc)
    ho[0] = (o[0] + c[0]) / 2
    for i in range(1, len(hc)):
        ho[i] = (ho[i - 1] + hc[i - 1]) / 2
    col = np.sign(hc - ho)
    s = np.zeros(len(c), int)
    s[1:] = np.where((col[1:] != col[:-1]) & (col[1:] != 0) & (col[:-1] != 0), col[1:], 0)
    return s


def fisher(df, n=10):
    hh = df["high"].rolling(n).max().to_numpy()
    ll = df["low"].rolling(n).min().to_numpy()
    mid = ((df["high"] + df["low"]) / 2).to_numpy()
    v = np.zeros(len(mid))
    f = np.zeros(len(mid))
    for i in range(n, len(mid)):
        rng = hh[i] - ll[i]
        x = 0.33 * 2 * ((mid[i] - ll[i]) / rng - 0.5) + 0.67 * v[i - 1] if rng > 0 else v[i - 1]
        v[i] = min(max(x, -0.999), 0.999)
        f[i] = 0.5 * np.log((1 + v[i]) / (1 - v[i])) + 0.5 * f[i - 1]
    trig = np.roll(f, 1)
    up = (f > trig) & (np.roll(f, 1) <= np.roll(trig, 1))
    dn = (f < trig) & (np.roll(f, 1) >= np.roll(trig, 1))
    s = np.where(up, 1, np.where(dn, -1, 0))
    s[: n + 2] = 0
    return s


def _wma(x: pd.Series, n: int):
    w = np.arange(1, n + 1)
    return x.rolling(n).apply(lambda a: np.dot(a, w) / w.sum(), raw=True)


def hull(df, n=21):
    c = df["close"]
    hma = _wma(2 * _wma(c, n // 2) - _wma(c, n), int(sqrt(n)))
    sl = np.sign(hma.diff()).to_numpy()
    s = np.zeros(len(c), int)
    s[1:] = np.where((sl[1:] != sl[:-1]) & (sl[1:] != 0) & (sl[:-1] != 0), sl[1:], 0)
    s[np.isnan(hma.to_numpy())] = 0
    return s


def ichimoku(df, t=9, k=26):
    h, l = df["high"], df["low"]
    tenkan = (h.rolling(t).max() + l.rolling(t).min()) / 2
    kijun = (h.rolling(k).max() + l.rolling(k).min()) / 2
    d = np.sign(tenkan - kijun).to_numpy()
    s = np.zeros(len(d), int)
    s[1:] = np.where((d[1:] != d[:-1]) & (d[1:] != 0), d[1:], 0)
    s[: k + 1] = 0
    return s


NEW = {"Supertrend (10,3)": (supertrend, 5), "Heikin Ashi": (heikin_ashi, 3), "Fisher Transform (10)": (fisher, 3),
       "Hull MA (21)": (hull, 5), "Ichimoku (9,26)": (ichimoku, 5)}


# ---------------- sayım ----------------
def row(kural, donem, pair, res):
    w, y, e = int((res == 1).sum()), int((res == -1).sum()), int((res == 0).sum())
    n = w + y
    b = be(pair)
    return {"kural": kural, "donem": donem, "parite": pair, "dogru": w, "yanlis": y, "esit": e,
            "oran": round(100 * w / n, 1) if n else np.nan, "basabas": round(100 * b, 1),
            "kar_1$": round(w * PAYOUT[pair] - y, 2), "p": round(p_above(w, n, b), 4)}


def count_all(frames, spikes):
    rows = []
    since_lab = pd.Timestamp("2026-11-29", tz="UTC")
    for p, df in frames.items():
        # 5 yeni gösterge: seçim / sınav
        for name, (fn, exp) in NEW.items():
            s = fn(df)
            for donem, m in (("seçim", df.index < SPLIT), ("sınav", df.index >= SPLIT)):
                rows.append(row(name, donem, p, backtest.trades(df[m], s[m], exp, delay=1)))
        # RSI+MACD temel ve düzeltmeler
        keep = df.index >= since_lab
        for k, s in rsi_macd.signals(df).items():
            rows.append(row(f"Lab {k}", "29 Kas+", p, backtest.trades(df[keep], np.asarray(s)[keep], 5, delay=1)))
    # Kural v3
    v3 = user_reading.evaluate(frames)
    for p, g in v3.groupby("pair"):
        rows.append(row("Kural v3 (3 mum)", "tümü", p, g["r3"].to_numpy()))
    # Gece sıçraması tersine
    for donem, since in (("9 Ara+", pd.Timestamp("2026-12-09", tz="UTC")), ("tüm geçmiş", None)):
        t = rollover_fade.trades(frames, spikes, since=since)
        for p, g in t.groupby("parite"):
            if p in PAYOUT:
                rows.append(row("Gece sıçraması tersine", donem, p, g["sonuc"].to_numpy()))
    return pd.DataFrame(rows)


def main():
    import warnings
    warnings.simplefilter("ignore")
    ap = argparse.ArgumentParser()
    ap.add_argument("--candles", default="candles")
    ap.add_argument("--spikes", required=True)
    ap.add_argument("--csv", default=None)
    a = ap.parse_args()
    frames = {p: d for p, d in load_csv(sorted(glob.glob(f"{a.candles}/*.csv.gz"))).items() if p in PAYOUT}
    r = count_all(frames, pd.read_csv(a.spikes))
    if a.csv:
        r.to_csv(a.csv, index=False)
    pd.set_option("display.width", 220)
    pd.set_option("display.max_rows", 500)
    print("Başa baş (14 Ara Pocket ödemesi): " + ", ".join(f"{p} %{100 * be(p):.1f}" for p in PAYOUT))
    tot = r.groupby(["kural", "donem"], sort=False)[["dogru", "yanlis", "esit", "kar_1$"]].sum().reset_index()
    n = tot["dogru"] + tot["yanlis"]
    tot["oran"] = (100 * tot["dogru"] / n).round(1)
    # parite eşiklerinin işlem ağırlıklı ortalaması
    r["_n"] = r["dogru"] + r["yanlis"]
    wb = r.groupby(["kural", "donem"], sort=False).apply(lambda g: (g["basabas"] * g["_n"]).sum() / max(1, g["_n"].sum()))
    tot["basabas_ort"] = wb.round(1).to_numpy()
    print("\nKURAL TOPLAMLARI (her işlem kendi paritesinin ödemesiyle)")
    print(tot.to_string(index=False))
    print("\nPARİTE BAZLI (başa başın üstünde ve ≥ 30 işlem olanlar)")
    pp = r[(r["_n"] >= 30) & (r["oran"] > r["basabas"])].sort_values("p")
    print(pp.drop(columns="_n").to_string(index=False) if len(pp) else "  yok")
    print(f"\nToplam {len(r)} parite×kural×dönem testi → Bonferroni eşiği p < {0.05 / len(r):.5f}")


if __name__ == "__main__":
    main()
