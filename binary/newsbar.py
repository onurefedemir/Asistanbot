"""Haber dakikası mumları: açıklama dakikası ve sonraki 2 dakika (Yahoo 1 dk).

Kullanım:
    python3 -m binary.newsbar "2026-12-17 23:30 UTC" USDJPY EURJPY

Her parite için açıklamadan önceki dakika, açıklama dakikası ve sonraki iki
dakikanın kapanış farkını (pip) ve "tipik" dakikaya göre katını yazar. Tipik
hareket = açıklamadan önceki 60 dakikadaki |kapanış farkı| değerlerinin medyanı.
"""
from __future__ import annotations

import json
import statistics
import sys
import time
import urllib.request
from datetime import datetime, timezone

URL = "https://query1.finance.yahoo.com/v8/finance/chart/{sym}=X?interval=1m&range=5d"


def pip(pair: str) -> float:
    return 0.01 if pair.endswith("JPY") else 0.0001


def fetch(pair: str) -> dict[int, float]:
    last = None
    for k in range(5):
        try:
            req = urllib.request.Request(URL.format(sym=pair), headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                d = json.load(r)["chart"]["result"][0]
            ts = d["timestamp"]
            cl = d["indicators"]["quote"][0]["close"]
            return {t: c for t, c in zip(ts, cl) if c is not None}
        except Exception as e:  # ağ hatası: tekrar dene
            last = e
            time.sleep(1 + k)
    raise SystemExit(f"{pair}: veri alınamadı ({last})")


def main() -> None:
    when = sys.argv[1].replace(" UTC", "").strip()
    t0 = int(datetime.strptime(when, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc).timestamp())
    for pair in sys.argv[2:]:
        c = fetch(pair)
        p = pip(pair)
        prev = [c[t] - c[t - 60] for t in range(t0 - 3600, t0 - 60, 60) if t in c and t - 60 in c]
        typ = statistics.median(abs(x) / p for x in prev) if prev else float("nan")
        if not typ or typ != typ:
            typ = float("nan")
        print(f"{pair} tipik {typ:.2f}".rstrip("0").rstrip(".") + " pip")
        nxt = 0.0
        for off in (-1, 0, 1, 2):
            t = t0 + 60 * off
            if t in c and t - 60 in c:
                dp = (c[t] - c[t - 60]) / p
                hh = datetime.fromtimestamp(t, timezone.utc).strftime("%H:%M")
                print(f"  {hh}  kapanış farkı {dp:+.1f} pip  kat {abs(dp) / typ:.1f}")
                if off > 0:
                    nxt += dp
            else:
                hh = datetime.fromtimestamp(t, timezone.utc).strftime("%H:%M")
                print(f"  {hh}  mum yok")
        print(f"  sonraki 2 mum toplam {nxt:+.1f} pip")


if __name__ == "__main__":
    main()
