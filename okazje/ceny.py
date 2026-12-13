"""Pobieranie notowań z Yahoo Finance (yfinance). Darmowe, nieoficjalne, bywa zawodne."""
from __future__ import annotations

import io
import logging

import pandas as pd
import requests
import yfinance as yf

from .wskazniki import podsumuj

log = logging.getLogger(__name__)
WIKI_SP500 = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"


def sklad_sp500() -> list[str]:
    html = requests.get(WIKI_SP500, headers={"User-Agent": "Mozilla/5.0 okazje-gieldowe"}, timeout=30).text
    tabela = pd.read_html(io.StringIO(html))[0]
    return [s.replace(".", "-") for s in tabela["Symbol"].astype(str)]


def symbol_yahoo(ticker: str, rynek: str) -> str:
    return f"{ticker}.WA" if rynek == "GPW" else ticker


def pobierz(tickery: list[tuple[str, str]], okres: str = "13mo") -> tuple[dict, list[str]]:
    """Zwraca ({(ticker, rynek): podsumowanie}, [błędy]). tickery = [(ticker, rynek)]."""
    symbole = {symbol_yahoo(t, r): (t, r) for t, r in tickery}
    wyniki, bledy = {}, []
    lista = list(symbole)
    for i in range(0, len(lista), 100):
        paczka = lista[i : i + 100]
        try:
            dane = yf.download(paczka, period=okres, interval="1d", group_by="ticker",
                               auto_adjust=False, progress=False, threads=True)
        except Exception as e:  # noqa: BLE001
            bledy.append(f"yfinance paczka {i}: {e}")
            continue
        for sym in paczka:
            try:
                df = dane[sym] if len(paczka) > 1 else dane
                df = df.dropna(subset=["Close"])
                if len(df) < 30:
                    bledy.append(f"{sym}: za mało notowań ({len(df)})")
                    continue
                wyniki[symbole[sym]] = podsumuj(df)
            except Exception as e:  # noqa: BLE001
                bledy.append(f"{sym}: {e}")
    return wyniki, bledy


def kurs_usdpln() -> float:
    df = yf.download("USDPLN=X", period="5d", progress=False, auto_adjust=False)
    return float(df["Close"].dropna().iloc[-1].squeeze())
