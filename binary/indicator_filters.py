"""RSI+MACD sinyallerini başka göstergelerle ayıklama denemesi (8 Aralık 2026).

Temel sinyaller (rsi_macd_grid'deki K1–K8) her filtreyle birleştirilir. Filtreler sonuca bakılmadan sabitlendi:
  BB dışı        : kapanış Bollinger (20, 2) bandının dışında, sinyalin tersi tarafta (CALL'da alt bandın altında)
  BB içi         : kapanış bandın içinde
  Stoch uç       : Stokastik %K (14,3) CALL'da < 20, PUT'ta > 80
  Stoch kesişim  : %K, %D'yi sinyal yönünde kesmiş (son 3 mumda)
  EMA50 yönünde  : kapanış EMA50'nin sinyal tarafında (CALL'da üstünde)
  EMA50 tersinde : kapanış EMA50'nin karşı tarafında
  EMA 50/200 trend yönünde
  ADX < 20 (yatay piyasa) / ADX > 25 (trend)
  ATR düşük / ATR yüksek  : ATR14, son 240 mumun medyanının altında / 1,5 katının üstünde
  CCI uç         : CCI(20) CALL'da < −100, PUT'ta > 100
  Williams %R uç : CALL'da < −80, PUT'ta > −20
  Seans Londra (07–12 UTC) / New York (12–17) / Asya (00–07)
  Mum yönü teyit : sinyal mumu sinyal yönünde kapanmış
  Fitil teyit    : CALL'da alt fitil, PUT'ta üst fitil gövdeden uzun

Yalnızca açılış/yüksek/düşük verisi olan 7 parite (EURUSD, GBPUSD, AUDUSD yalnızca kapanış → hariç).
Giriş 1 mum gecikmeli, vade 3 ve 5 dk. Seçim dönemi < --split, sınav dönemi ≥ --split.
Seçim döneminde en iyi --top birleşim (en az 150 işlem) seçilir ve sınav döneminde sayılır.

    python -m binary.indicator_filters --candles candles
"""

from __future__ import annotations

import argparse
import glob
from math import erfc, sqrt

import numpy as np
import pandas as pd

from . import backtest
from .rsi_macd_grid import combos
from .user_trend import load_csv

CLOSE_ONLY = {"EURUSD", "GBPUSD", "AUDUSD"}


def filters(df: pd.DataFrame) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """Her filtre için (CALL'a izin, PUT'a izin) maskesi."""
    o, h, l, c = (df[k] for k in ("open", "high", "low", "close"))
    ma, sd = c.rolling(20).mean(), c.rolling(20).std()
    up, lo = ma + 2 * sd, ma - 2 * sd
    ll, hh = l.rolling(14).min(), h.rolling(14).max()
    k = (100 * (c - ll) / (hh - ll)).rolling(3).mean()
    d = k.rolling(3).mean()
    kx_up = ((k > d) & (k.shift() <= d.shift())).rolling(3, min_periods=1).max().astype(bool)
    kx_dn = ((k < d) & (k.shift() >= d.shift())).rolling(3, min_periods=1).max().astype(bool)
    e50, e200 = c.ewm(span=50, adjust=False).mean(), c.ewm(span=200, adjust=False).mean()
    tr = pd.concat([h - l, (h - c.shift()).abs(), (l - c.shift()).abs()], axis=1).max(axis=1)
    atr = tr.ewm(alpha=1 / 14, adjust=False).mean()
    pdm = (h.diff()).where((h.diff() > -l.diff()) & (h.diff() > 0), 0.0)
    ndm = (-l.diff()).where((-l.diff() > h.diff()) & (-l.diff() > 0), 0.0)
    pdi = 100 * pdm.ewm(alpha=1 / 14, adjust=False).mean() / atr
    ndi = 100 * ndm.ewm(alpha=1 / 14, adjust=False).mean() / atr
    adx = (100 * (pdi - ndi).abs() / (pdi + ndi)).ewm(alpha=1 / 14, adjust=False).mean()
    atr_med = atr.rolling(240).median()
    tp = (h + l + c) / 3
    cci = (tp - tp.rolling(20).mean()) / (0.015 * tp.rolling(20).apply(lambda x: np.abs(x - x.mean()).mean(), raw=True))
    wr = -100 * (hh - c) / (hh - l.rolling(14).min())
    hr = df.index.hour
    body = (c - o).abs()
    both = lambda m: (np.asarray(m), np.asarray(m))  # noqa: E731
    f = {
        "BB dışı": (c < lo, c > up),
        "BB içi": both((c >= lo) & (c <= up)),
        "Stoch uç": (k < 20, k > 80),
        "Stoch kesişim": (kx_up, kx_dn),
        "EMA50 yönünde": (c > e50, c < e50),
        "EMA50 tersinde": (c < e50, c > e50),
        "EMA50/200 trend yönünde": (e50 > e200, e50 < e200),
        "ADX < 20": both(adx < 20),
        "ADX > 25": both(adx > 25),
        "ATR düşük": both(atr < atr_med),
        "ATR yüksek": both(atr > 1.5 * atr_med),
        "CCI uç": (cci < -100, cci > 100),
        "Williams %R uç": (wr < -80, wr > -20),
        "Seans Londra": both((hr >= 7) & (hr < 12)),
        "Seans New York": both((hr >= 12) & (hr < 17)),
        "Seans Asya": both(hr < 7),
        "Mum yönü teyit": (c > o, c < o),
        "Fitil teyit": (np.minimum(o, c) - l > body, h - np.maximum(o, c) > body),
    }
    return {n: (np.asarray(a, bool), np.asarray(b, bool)) for n, (a, b) in f.items()}


def count(frames, split, expiries=(3, 5), delay=1):
    """Dönem başına (seçim, sınav) doğru/yanlış sayıları."""
    out = []
    for pair, df in frames.items():
        if pair in CLOSE_ONLY:
            continue
        base = combos(df)
        flt = {"(filtresiz)": (np.ones(len(df), bool), np.ones(len(df), bool)), **filters(df)}
        m1 = df.index < split
        for bn, s in base.items():
            for fn, (ca, pa) in flt.items():
                sig = np.where((s == 1) & ca, 1, np.where((s == -1) & pa, -1, 0))
                for e in expiries:
                    for donem, m in (("secim", m1), ("sinav", ~m1)):
                        t = backtest.trades(df[m], sig[m], e, delay=delay)
                        out.append({"temel": bn, "filtre": fn, "vade": e, "parite": pair, "donem": donem,
                                    "dogru": int((t == 1).sum()), "yanlis": int((t == -1).sum())})
    return pd.DataFrame(out)


def pval(w, n):
    z = max(abs(w - 0.5 * n) - 0.5, 0) / sqrt(0.25 * n) if n else 0
    return erfc(z / sqrt(2))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--candles", default="candles")
    ap.add_argument("--split", default="2026-11-20")
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--min", type=int, default=150)
    ap.add_argument("--csv", default=None)
    a = ap.parse_args()
    frames = load_csv(sorted(glob.glob(f"{a.candles}/*.csv.gz")))
    split = pd.Timestamp(a.split, tz="UTC")
    r = count(frames, split)
    if a.csv:
        r.to_csv(a.csv, index=False)
    g = r.groupby(["temel", "filtre", "vade", "donem"])[["dogru", "yanlis"]].sum().unstack("donem")
    g.columns = [f"{x}_{y}" for x, y in g.columns]
    g = g.reset_index()
    for d in ("secim", "sinav"):
        n = g[f"dogru_{d}"] + g[f"yanlis_{d}"]
        g[f"oran_{d}"] = (100 * g[f"dogru_{d}"] / n).round(1)
    n_tests = len(g)
    ok = g[(g["dogru_secim"] + g["yanlis_secim"]) >= a.min]
    print(f"Gösterge filtreleri — 7 parite (OHLC), giriş 1 mum gecikmeli, vade 3/5 dk.\n"
          f"Seçim dönemi < {a.split}, sınav dönemi ≥ {a.split}. {n_tests} birleşim denendi.\n")
    pd.set_option("display.width", 220)
    print("Filtresiz temel sinyaller (karşılaştırma için):")
    print(g[g.filtre == "(filtresiz)"][["temel", "vade", "dogru_secim", "yanlis_secim", "oran_secim",
                                         "dogru_sinav", "yanlis_sinav", "oran_sinav"]].to_string(index=False))
    top = ok.sort_values("oran_secim", ascending=False).head(a.top).copy()
    top["p_sinav"] = [round(pval(w, w + l), 4) for w, l in zip(top["dogru_sinav"], top["yanlis_sinav"])]
    print(f"\nSEÇİM DÖNEMİNİN EN İYİ {a.top} BİRLEŞİMİ → SINAV DÖNEMİNDE NE OLDU (sınav eşiği p < {0.05 / a.top:.3f}):")
    print(top[["temel", "filtre", "vade", "dogru_secim", "yanlis_secim", "oran_secim",
               "dogru_sinav", "yanlis_sinav", "oran_sinav", "p_sinav"]].to_string(index=False))
    fl = r.groupby(["filtre", "donem"])[["dogru", "yanlis"]].sum().unstack("donem")
    fl.columns = [f"{x}_{y}" for x, y in fl.columns]
    for d in ("secim", "sinav"):
        fl[f"oran_{d}"] = (100 * fl[f"dogru_{d}"] / (fl[f"dogru_{d}"] + fl[f"yanlis_{d}"])).round(1)
    print("\nHER FİLTRE (tüm temel sinyaller ve vadeler birlikte):")
    print(fl.sort_values("oran_secim", ascending=False).to_string())


if __name__ == "__main__":
    main()
