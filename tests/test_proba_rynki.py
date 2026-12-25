import numpy as np
import pandas as pd
import pytest

from okazje import ceny, proba, proba_rynki as pr


def _losowe(ziarno, n=500):
    los = np.random.default_rng(ziarno)
    c = 100 * np.exp(np.cumsum(los.normal(0, 0.035, n)))
    o = c * np.exp(los.normal(0, 0.01, n))
    return pd.DataFrame({"Open": o, "High": np.maximum(o, c) * 1.01, "Low": np.minimum(o, c) * 0.99, "Close": c,
                         "Volume": 1e6}, index=pd.bdate_range("2024-01-01", periods=n))


def test_te_same_sygnaly_co_proba():
    spy = _losowe(0)
    spy[["Open", "High", "Low", "Close"]] = 100.0
    plyn = {v: {"USA": 1e6} for v in ("v1", "v2")}
    progi = proba.PROGI_V1
    ile = 0
    for z in range(1, 6):
        df = _losowe(z)
        nasze = pr.sygnaly_waloru("AAA", df, spy["Close"], spy)
        wzor = [s for s in proba.przebieg({("AAA", "USA"): df}, {"USA": spy["Close"]}, spy, progi, plyn, {},
                                          df.index[0], df.index[-1]) if s["wersja"] == "v2" and "odrzucony" not in s]
        wzor = [(s["data"], w["zwrot"]) for s in wzor for w in s["warianty"] if w["wariant"] == "nowa" and "zwrot" in w]
        assert [(str(s["dzien"].date()), s["zwrot"]) for s in nasze] == wzor
        ile += len(wzor)
    assert ile > 5


def test_koszty_waluta_i_podatek():
    sub = ["EUR", "USD"]
    assert pr.koszty("CW", 100e6, sub, 0.005) == pytest.approx(0.001)
    assert pr.koszty("SAP.DE", 100e6, sub, 0.005) == pytest.approx(0.001)
    assert pr.koszty("HSBA.L", 100e6, sub, 0.005) == pytest.approx(0.001 + 0.005 + 0.01)
    assert pr.koszty("NESN.SW", 10e6, sub, 0.005) == pytest.approx(0.003 + 0.01)


def test_uszkodzone_notowania_londynu():
    df = _losowe(1)
    assert not pr.uszkodzone(df)
    df.iloc[200, df.columns.get_loc("Close")] /= 100
    assert pr.uszkodzone(df)


def test_uniwersum_z_mid_cap(monkeypatch):
    from okazje.run import zbuduj_uniwersum
    monkeypatch.setattr(ceny, "sklad_sp500", lambda: ["AAA", "BBB"])
    monkeypatch.setattr(ceny, "sklad_sp400", lambda: ["BBB", "CCC"])
    cfg = {"uniwersum": {"usa": "sp500", "usa_srednie": "sp400"}}
    assert zbuduj_uniwersum(cfg, []) == [("AAA", "USA"), ("BBB", "USA"), ("CCC", "USA")]

    def awaria():
        raise ValueError("strona zmieniona")
    monkeypatch.setattr(ceny, "sklad_sp400", awaria)
    bledy = []
    assert len(zbuduj_uniwersum(cfg, bledy)) == 2 and "MidCap" in bledy[0]


def test_daty_wynikow_ponawia_po_pustej_odpowiedzi(monkeypatch):
    import yfinance as yf
    proby = {}

    class Ticker:
        def __init__(self, s):
            self.s = s

        def get_earnings_dates(self, limit):
            proby[self.s] = proby.get(self.s, 0) + 1
            if self.s == "NIE" or proby[self.s] < 2:
                return None
            return pd.DataFrame({"x": [1]}, index=pd.DatetimeIndex(["2025-02-03 16:00"], tz="America/New_York"))

    monkeypatch.setattr(yf, "Ticker", Ticker)
    assert pr._daty_wynikow(["AAA", "NIE"], przerwa=0, odpoczynek=0) == {"AAA": [pd.Timestamp("2025-02-03")], "NIE": []}
    assert proby["NIE"] == 3  # kończy, gdy kolejne podejście nic nie dodało
