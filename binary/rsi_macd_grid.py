"""RSI + MACD gösterge birleşimleri: hangisi ne kadar doğru yön sinyali veriyor?

Tüm pariteler (RSI ve MACD yalnızca kapanışla hesaplandığı için kapanış-yalnız
pariteler de dahil), 1 dk mumlar, RSI 14, MACD 12/26/9. Giriş sinyalden 1 mum
sonra (gerçekçi), vadeler 1/3/5 dk, işlemler örtüşmez, eşitler sayılmaz.

Birleşimler sonuçlara bakılmadan sabitlendi (8 Aralık 2026):
  K1 MACD kesişimi                       : histogram + olunca CALL, - olunca PUT
  K2 RSI 50 kesişimi                     : RSI 50'yi yukarı keserse CALL, aşağı PUT
  K3 MACD kesişimi + RSI 50 teyidi       : K1 ve RSI aynı tarafta (CALL'da > 50)
  K4 Aşırı bölge + MACD kesişimi (temel) : son 5 mumda RSI < 30 iken yukarı kesişim CALL (70 / PUT)
  K5 RSI 30/70 dönüşü                    : RSI 30'u yukarı geçerse CALL, 70'i aşağı geçerse PUT
  K6 RSI 30/70 dönüşü + MACD yönü        : K5 ve histogram yükseliyorsa CALL (düşüyorsa PUT)
  K7 MACD sıfır kesişimi + RSI 50 teyidi : MACD çizgisi 0'ı yukarı keser ve RSI > 50 ise CALL
  K8 İkisi birlikte (3 mum içinde)       : MACD kesişimi ve RSI 50 kesişimi aynı yönde, 3 mum içinde

Kullanım:
    python -m binary.rsi_macd_grid --candles candles
"""

from __future__ import annotations

import argparse
import glob

import numpy as np
import pandas as pd

from . import backtest
from .user_trend import load_csv


def indicators(c: pd.Series):
    d = c.diff()
    up = d.clip(lower=0).ewm(alpha=1 / 14, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / 14, adjust=False).mean()
    rsi = 100 - 100 / (1 + up / dn)
    macd = c.ewm(span=12, adjust=False).mean() - c.ewm(span=26, adjust=False).mean()
    hist = macd - macd.ewm(span=9, adjust=False).mean()
    return rsi, macd, hist


def _cross(s: pd.Series, level: float):
    return ((s > level) & (s.shift() <= level)).to_numpy(), ((s < level) & (s.shift() >= level)).to_numpy()


def combos(df: pd.DataFrame) -> dict[str, np.ndarray]:
    rsi, macd, hist = indicators(df["close"])
    r = rsi.to_numpy()
    mu, md = _cross(hist, 0)
    ru, rd = _cross(rsi, 50)
    zu, zd = _cross(macd, 0)
    o_up, o_dn = _cross(rsi, 30)[0], _cross(rsi, 70)[1]
    hrise = (hist.diff() > 0).to_numpy()
    lo5, hi5 = (rsi.rolling(5).min() < 30).to_numpy(), (rsi.rolling(5).max() > 70).to_numpy()

    def sig(call, put):
        return np.where(call, 1, np.where(put, -1, 0))

    def recent(x, k=3):
        return pd.Series(x).rolling(k, min_periods=1).max().to_numpy().astype(bool)

    return {
        "K1 MACD kesişimi": sig(mu, md),
        "K2 RSI 50 kesişimi": sig(ru, rd),
        "K3 MACD kesişimi + RSI 50 teyidi": sig(mu & (r > 50), md & (r < 50)),
        "K4 Aşırı bölge + MACD kesişimi": sig(mu & lo5, md & hi5),
        "K5 RSI 30/70 dönüşü": sig(o_up, o_dn),
        "K6 RSI 30/70 dönüşü + MACD yönü": sig(o_up & hrise, o_dn & ~hrise),
        "K7 MACD sıfır kesişimi + RSI 50": sig(zu & (r > 50), zd & (r < 50)),
        "K8 İkisi birlikte (3 mum içinde)": sig((mu & recent(ru)) | (ru & recent(mu)), (md & recent(rd)) | (rd & recent(md))),
    }


def run(frames: dict[str, pd.DataFrame], expiries=(1, 3, 5), delay: int = 1, since=None, until=None) -> pd.DataFrame:
    rows = []
    for pair, df in frames.items():
        sigs = combos(df)
        keep = np.ones(len(df), bool)
        if since is not None:
            keep &= df.index >= since
        if until is not None:
            keep &= df.index < until
        for name, s in sigs.items():
            for e in expiries:
                t = backtest.trades(df[keep], s[keep], e, delay=delay)
                rows.append({"kombinasyon": name, "vade": e, "parite": pair,
                             "dogru": int((t == 1).sum()), "yanlis": int((t == -1).sum()), "esit": int((t == 0).sum())})
    return pd.DataFrame(rows)


def summarize(r: pd.DataFrame, by) -> pd.DataFrame:
    g = r.groupby(by, sort=False)[["dogru", "yanlis", "esit"]].sum().reset_index()
    n = g["dogru"] + g["yanlis"]
    g["oran"] = (100 * g["dogru"] / n).round(1)
    # İki yönlü yazı-tura testi (%50'den fark var mı?)
    z = (g["dogru"] - 0.5 * n).abs().sub(0.5).clip(lower=0) / np.sqrt(0.25 * n)
    from math import erfc, sqrt
    g["p_50"] = [round(erfc(v / sqrt(2)), 4) for v in z]
    return g


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--candles", default="candles")
    ap.add_argument("--split", default="2026-11-20", help="ilk yarı / ikinci yarı ayrımı (tutarlılık kontrolü)")
    ap.add_argument("--csv", default=None, help="parite bazlı tüm sonuçları buraya yaz")
    a = ap.parse_args()
    frames = load_csv(sorted(glob.glob(f"{a.candles}/*.csv.gz")))
    r = run(frames)
    if a.csv:
        r.to_csv(a.csv, index=False)
    n_tests = r.groupby(["kombinasyon", "vade", "parite"]).ngroups
    first = {k: v.index[0] for k, v in frames.items()}
    last = {k: v.index[-1] for k, v in frames.items()}
    print(f"RSI + MACD birleşimleri — {len(frames)} parite, {min(first.values()):%d.%m} – {max(last.values()):%d.%m.%Y}, "
          f"giriş 1 mum gecikmeli\nDoğru = vade sonunda fiyat sinyal yönünde. Yazı-tura = %50. "
          f"{n_tests} parite×kombinasyon×vade testi → Bonferroni eşiği p < {0.05 / n_tests:.5f}\n")
    pd.set_option("display.width", 200)
    print("TÜM PARİTELER BİRLİKTE")
    print(summarize(r, ["kombinasyon", "vade"]).to_string(index=False))
    s = pd.Timestamp(a.split, tz="UTC")
    a1 = summarize(run(frames, since=None, until=s), ["kombinasyon", "vade"])
    a2 = summarize(run(frames, since=s), ["kombinasyon", "vade"])
    m = a1[["kombinasyon", "vade", "oran"]].merge(a2[["kombinasyon", "vade", "oran"]], on=["kombinasyon", "vade"],
                                                    suffixes=(f" <{a.split}", f" ≥{a.split}"))
    print(f"\nTUTARLILIK (aynı birleşim iki dönemde de aynı tarafta mı?)")
    print(m.to_string(index=False))
    pp = summarize(r, ["kombinasyon", "vade", "parite"])
    pp = pp[(pp["dogru"] + pp["yanlis"]) >= 100].sort_values("oran", ascending=False)
    print("\nPARİTE BAZINDA EN YÜKSEK 10 (en az 100 işlem)")
    print(pp.head(10).to_string(index=False))
    print("\nPARİTE BAZINDA EN DÜŞÜK 5")
    print(pp.tail(5).to_string(index=False))


if __name__ == "__main__":
    main()
