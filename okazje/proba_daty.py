"""Jednorazowe pobranie historii dat wiadomości do testu zysku do ryzyka (25.12.2026).

Uruchomienie w Actions: python -m okazje.proba_daty -> data/proba/daty_wiadomosci.json
Daty wyników z Yahoo (cały świat) i raporty 8-K z EDGAR (USA), żeby dało się odtworzyć bramkę wiadomości na historii.
"""
from __future__ import annotations

import csv
import io
import json
import os
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests
import yfinance as yf

from . import ceny, konfig
from .sygnaly import PUNKTY_8K_WIADOMOSC

KATALOG = Path(__file__).resolve().parent.parent
SKLAD = "https://raw.githubusercontent.com/datasets/s-and-p-500-companies/main/data/constituents.csv"
OD = "2010-06-01"


def wyniki(symbol: str) -> tuple[str, list[str]]:
    for proba in range(3):
        try:
            df = yf.Ticker(symbol).get_earnings_dates(limit=100)
            if df is not None and len(df):
                return symbol, sorted({str(x) for x in df.index})
        except Exception as e:  # noqa: BLE001
            print(symbol, repr(e)[:150])
        time.sleep(2 * (proba + 1))
    return symbol, []


def raporty_8k(symbol: str, cik: str, naglowki: dict) -> tuple[str, list[list[str]]]:
    baza = "https://data.sec.gov/submissions/"

    def pobierz(nazwa: str) -> dict:
        for proba in range(4):
            r = requests.get(baza + nazwa, headers=naglowki, timeout=30)
            time.sleep(0.4)
            if r.ok:
                return r.json()
            time.sleep(3 * (proba + 1))
        r.raise_for_status()
        return {}

    glowny = pobierz(f"CIK{int(cik):010d}.json")["filings"]
    czesci = [glowny["recent"]] + [pobierz(p["name"]) for p in glowny["files"] if p["filingTo"] >= OD]
    wynik = []
    for c in czesci:
        for forma, data, godzina, punkty in zip(c["form"], c["filingDate"], c["acceptanceDateTime"], c["items"]):
            if forma == "8-K" and data >= OD and {p.strip() for p in punkty.split(",")} & PUNKTY_8K_WIADOMOSC:
                wynik.append([data, godzina, punkty])
    return symbol, sorted(wynik)


def main() -> None:
    cfg = konfig.wczytaj(KATALOG)["uniwersum"]
    sklad = list(csv.DictReader(io.StringIO(requests.get(SKLAD, timeout=30).text)))
    usa = {w["Symbol"].replace(".", "-"): w["CIK"] for w in sklad}
    symbole = list(usa) + [ceny.symbol_yahoo(str(t).upper(), "GPW") for t in cfg["gpw"]] + [str(t) for t in cfg["europa"]]
    with ThreadPoolExecutor(4) as pula:
        daty = dict(pula.map(wyniki, symbole))
    raporty, bledy = {}, []
    naglowki = {"User-Agent": os.environ["SEC_USER_AGENT"]}

    def bezpiecznie(para):
        try:
            return raporty_8k(*para, naglowki)
        except Exception as e:  # noqa: BLE001
            bledy.append(f"{para[0]}: {type(e).__name__}")
            return para[0], None

    with ThreadPoolExecutor(3) as pula:
        raporty = dict(pula.map(bezpiecznie, usa.items()))
    print("bez dat wyników:", sum(not v for v in daty.values()), "błędy 8-K:", bledy)
    out = KATALOG / "data" / "proba" / "daty_wiadomosci.json"
    out.write_text(json.dumps({"wyniki": daty, "raporty_8k": raporty}, ensure_ascii=False))


if __name__ == "__main__":
    main()
