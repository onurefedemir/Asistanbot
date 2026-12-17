"""Büyük haber mumları: hangi koşulda 'girilebilir', hangisinde 'girilemez'? (10 Aralık 2026)

Veri: Dukascopy tick verisi (açıklama saatinin bir saatlik dosyası), orta fiyat, 1 dk mumlara çevrilir.
Olaylar (takvim gerektirmeden, sabit saatli açıklamalar):
  US   : her iş günü 8:30 ET (ABD veri saati: NFP, TÜFE, perakende, GSYH, başvurular...)  → USDJPY, USDCAD, USDCHF
  FOMC : Fed karar günleri 14:00 ET                                                → USDJPY, USDCAD, USDCHF
  BOC  : Kanada MB karar günleri 9:45 ET                                           → USDCAD
Ölçüm: tipik dakika = açıklamadan önceki 30 dakikanın |kapanış farkı| medyanı.
  ilk mum = açıklama dakikasının kapanışı − önceki dakikanın kapanışı; kat = |ilk mum| / tipik.
  Giriş ilk mumun kapanışında, ilk mumun yönünde; sonuç k = 1, 2, 3, 5 dk sonra (doğru / yanlış / eşit).
Önceden sabitlenen 'girilebilir' adayları (2025'te seçilir, 2026'da sınanır):
  kat sınıfı (5–10, 10–25, 25–50, ≥50), güçlü kapanış (kapanış mumun yön tarafındaki %25'lik dilimde),
  ters fitil (kapanış mumun ortasının gerisinde), dolar birliği (US/FOMC'de 3 paritenin hepsi aynı dolar yönünde),
  olay türü (US / FOMC / BOC).

    python -m binary.news_study --cache <klasör> --out olaylar.csv          # veri çek + ölç
    python -m binary.news_study --cache <klasör> --out olaylar.csv --report # yalnızca rapor
"""

from __future__ import annotations

import argparse
import datetime as dt
import lzma
import os
import struct
import time
import urllib.request
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

ET = ZoneInfo("America/New_York")
FOMC = ["2025-01-29", "2025-03-19", "2025-05-07", "2025-06-18", "2025-07-30", "2025-09-17", "2025-10-29", "2025-12-10",
        "2026-01-28", "2026-03-18", "2026-04-29", "2026-06-17", "2026-07-29", "2026-09-16", "2026-10-28", "2026-12-09"]
BOC = ["2025-01-29", "2025-03-12", "2025-04-16", "2025-06-04", "2025-07-30", "2025-09-17", "2025-10-29", "2025-12-10",
       "2026-01-28", "2026-03-11", "2026-04-15", "2026-06-03", "2026-07-15", "2026-09-09", "2026-10-28", "2026-12-09"]
USD_PAIRS = ["USDJPY", "USDCAD", "USDCHF"]


def fetch_hour(pair: str, t: dt.datetime, cache: str) -> bytes | None:
    path = os.path.join(cache, f"{pair}_{t:%Y%m%d%H}.bi5")
    if os.path.exists(path):
        b = open(path, "rb").read()
        return b if b else None
    url = f"https://datafeed.dukascopy.com/datafeed/{pair}/{t.year}/{t.month - 1:02d}/{t.day:02d}/{t.hour:02d}h_ticks.bi5"
    for k in range(15):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30) as r:
                b = r.read()
            open(path, "wb").write(b)
            time.sleep(0.1)
            return b if b else None
        except urllib.error.HTTPError as e:
            if e.code == 404:
                open(path, "wb").write(b"")
                return None
            time.sleep(min(1 + k, 6))
        except Exception:
            time.sleep(min(1 + k, 6))
    return None


def minutes(b: bytes, t: dt.datetime, pair: str) -> pd.Series:
    raw = lzma.decompress(b)
    n = len(raw) // 20
    scale = 1e3 if "JPY" in pair else 1e5
    rec = struct.unpack(">" + "IIIff" * n, raw[: n * 20])
    ms = np.array(rec[0::5])
    mid = (np.array(rec[1::5]) + np.array(rec[2::5])) / 2 / scale
    idx = pd.to_datetime(t.replace(tzinfo=dt.timezone.utc)) + pd.to_timedelta(ms, unit="ms")
    s = pd.Series(mid, index=idx)
    return s.resample("1min").agg(["first", "max", "min", "last"]).dropna()


# Büyük ABD günleri dışında, takvim kayması olan bilinen tarihler (tatil / 2025 hükümet kapanması).
US_EXTRA = {"2025-07-03", "2025-10-24", "2025-11-20", "2025-12-16", "2025-12-18"}


def big_us_day(d: dt.date) -> bool:
    """Hızlı yol: NFP (ayın ilk cuması, gün ≤ 10) ve CPI penceresi (ayın 10–15'i, hafta içi)."""
    return (d.weekday() == 4 and d.day <= 10) or 10 <= d.day <= 15 or d.isoformat() in US_EXTRA


def events(big_only: bool = False):
    out = []
    d = dt.date(2025, 1, 2)
    end = dt.date(2026, 12, 9)
    while d <= end:
        if d.weekday() < 5 and (not big_only or big_us_day(d)):
            out.append(("US", d, dt.time(8, 30), USD_PAIRS))
        ds = d.isoformat()
        if ds in FOMC:
            out.append(("FOMC", d, dt.time(14, 0), USD_PAIRS))
        if ds in BOC:
            out.append(("BOC", d, dt.time(9, 45), ["USDCAD"]))
        d += dt.timedelta(days=1)
    return out


def hours_for(t_utc: dt.datetime):
    """Ölçüm penceresi (açıklamadan 30 dk önce – 5 dk sonra) için gereken saat dosyaları."""
    h = t_utc.replace(minute=0)
    hs = [h]
    if t_utc.minute < 30:
        hs.insert(0, h - dt.timedelta(hours=1))
    if t_utc.minute + 5 >= 60:
        hs.append(h + dt.timedelta(hours=1))
    return hs


def measure_one(kind, d, tm, p, cache):
    t_utc = dt.datetime.combine(d, tm, ET).astimezone(dt.timezone.utc).replace(tzinfo=None)
    frames = []
    for h in hours_for(t_utc):
        b = fetch_hour(p, h, cache)
        if b:
            frames.append(minutes(b, h, p))
    if not frames:
        return None
    m = pd.concat(frames).sort_index()
    m = m[~m.index.duplicated()]
    T = pd.Timestamp(t_utc, tz="UTC")
    if T not in m.index or T - pd.Timedelta(minutes=1) not in m.index:
        return None
    pre = m.loc[T - pd.Timedelta(minutes=30): T - pd.Timedelta(minutes=1), "last"]
    typ = pre.diff().abs().median()
    if not typ or np.isnan(typ):
        return None
    c0 = m.at[T - pd.Timedelta(minutes=1), "last"]
    o, h, l, c = m.loc[T, ["first", "max", "min", "last"]]
    first = c - c0
    row = {"tur": kind, "tarih": d.isoformat(), "utc": f"{t_utc:%H:%M}", "parite": p,
           "pip": first / (0.01 if "JPY" in p else 0.0001), "kat": abs(first) / typ,
           "kapanis_konumu": (c - l) / (h - l) if h > l else 0.5}
    for k in (1, 2, 3, 5):
        Tk = T + pd.Timedelta(minutes=k)
        if Tk in m.index:
            mv = m.at[Tk, "last"] - c
            row[f"r{k}"] = int(np.sign(mv) * np.sign(first)) if mv != 0 else 0
    return row


def prefetch(jobs, cache, workers=6):
    """(parite, saat) dosyalarını paralel indir; sunucu isteklerin çoğunu yarıda kesiyor."""
    from concurrent.futures import ThreadPoolExecutor
    jobs = sorted(set(jobs))
    done = 0
    with ThreadPoolExecutor(workers) as ex:
        for _ in ex.map(lambda j: fetch_hour(j[0], j[1], cache), jobs):
            done += 1
            if done % 20 == 0:
                print(f"indirme {done}/{len(jobs)}", flush=True)


def utc_of(d, tm):
    return dt.datetime.combine(d, tm, ET).astimezone(dt.timezone.utc).replace(tzinfo=None)


def measure(cache: str, out_csv: str, big_only: bool = False):
    """1. geçiş: ABD 8:30 günlerinde yalnızca USDJPY (büyük günleri bulmak için), Fed/BoC tüm pariteler.
    2. geçiş: USDJPY'de ilk mumu ≥ 5 kat olan ABD günleri için USDCAD ve USDCHF."""
    rows = []
    ev = events(big_only)
    prefetch([(p, h) for kind, d, tm, pairs in ev for p in (["USDJPY"] if kind == "US" else pairs)
              for h in hours_for(utc_of(d, tm))], cache)
    for i, (kind, d, tm, pairs) in enumerate(ev):
        for p in (["USDJPY"] if kind == "US" else pairs):
            r = measure_one(kind, d, tm, p, cache)
            if r:
                rows.append(r)
        if i % 25 == 0:
            print(f"1. geçiş {i}/{len(ev)} olay, {len(rows)} ölçüm", flush=True)
            pd.DataFrame(rows).to_csv(out_csv, index=False)
    big = [r for r in rows if r["tur"] == "US" and r["kat"] >= 5]
    prefetch([(p, h) for r0 in big for p in ("USDCAD", "USDCHF")
              for h in hours_for(utc_of(dt.date.fromisoformat(r0["tarih"]), dt.time(8, 30)))], cache)
    for i, r0 in enumerate(big):
        d = dt.date.fromisoformat(r0["tarih"])
        for p in ("USDCAD", "USDCHF"):
            r = measure_one("US", d, dt.time(8, 30), p, cache)
            if r:
                rows.append(r)
        if i % 10 == 0:
            print(f"2. geçiş {i}/{len(big)} gün", flush=True)
            pd.DataFrame(rows).to_csv(out_csv, index=False)
    pd.DataFrame(rows).to_csv(out_csv, index=False)


def report(out_csv: str):
    x = pd.read_csv(out_csv)
    x = x[x["kat"] >= 5].copy()
    x["yil"] = x["tarih"].str[:4]
    x["kat_sinif"] = pd.cut(x["kat"], [5, 10, 25, 50, 1e9], labels=["5–10", "10–25", "25–50", "≥50"], right=False)
    up = x["pip"] > 0
    x["guclu"] = np.where(up, x["kapanis_konumu"] >= 0.75, x["kapanis_konumu"] <= 0.25)
    x["ters_fitil"] = np.where(up, x["kapanis_konumu"] < 0.5, x["kapanis_konumu"] > 0.5)
    usd = x[x["tur"].isin(["US", "FOMC"])].copy()
    usd["usd_yon"] = np.sign(usd["pip"])  # USDxxx: + = dolar güçlü
    agree = usd.groupby(["tarih", "tur"])["usd_yon"].agg(lambda s: len(s) == 3 and abs(s.sum()) == 3)
    x = x.merge(agree.rename("dolar_birligi").reset_index(), on=["tarih", "tur"], how="left")
    x["dolar_birligi"] = x["dolar_birligi"].fillna(False).astype(bool)

    def line(g, k):
        r = g[f"r{k}"].dropna()
        w, l, e = int((r == 1).sum()), int((r == -1).sum()), int((r == 0).sum())
        n = w + l
        return f"{w:3d} doğru / {l:3d} yanlış ({100 * w / max(n, 1):4.1f}%) {e} eşit"

    print(f"Büyük haber mumları — {x['tarih'].nunique()} gün, {len(x)} ölçüm (ilk mum ≥ 5 kat). "
          "Giriş ilk mum kapanışında, aynı yönde.\n")
    groups = [("Tümü", lambda d: d), ("Olay: ABD 8:30", lambda d: d[d.tur == "US"]),
              ("Olay: Fed", lambda d: d[d.tur == "FOMC"]), ("Olay: Kanada MB", lambda d: d[d.tur == "BOC"])]
    for lab in ["5–10", "10–25", "25–50", "≥50"]:
        groups.append((f"Kat {lab}", lambda d, lab=lab: d[d.kat_sinif == lab]))
    groups += [("Güçlü kapanış", lambda d: d[d.guclu]), ("Güçlü değil", lambda d: d[~d.guclu]),
               ("Ters fitil", lambda d: d[d.ters_fitil]), ("Dolar birliği (3 parite aynı)", lambda d: d[d.dolar_birligi]),
               ("Birlik yok", lambda d: d[~d.dolar_birligi & d.tur.isin(['US', 'FOMC'])]),
               ("≥25 kat + güçlü kapanış", lambda d: d[(d.kat >= 25) & d.guclu]),
               ("≥25 kat + birlik + güçlü", lambda d: d[(d.kat >= 25) & d.guclu & d.dolar_birligi])]
    for k in (2, 5):
        print(f"=== Vade {k} dk ===")
        print(f"  {'':34s} {'2025 (seçim)':38s} {'2026 (sınav)':38s}")
        for name, f in groups:
            a, b = f(x[x.yil == "2025"]), f(x[x.yil == "2026"])
            print(f"  {name:34s} {line(a, k):38s} {line(b, k)}")
        print()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--big", action="store_true", help="hızlı yol: yalnızca NFP/CPI günleri + Fed + BoC")
    a = ap.parse_args()
    os.makedirs(a.cache, exist_ok=True)
    if not a.report:
        measure(a.cache, a.out, a.big)
    report(a.out)


if __name__ == "__main__":
    main()
