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


def test_srednie_w_cieniu_bez_spolek_z_raportu(monkeypatch):
    from okazje.run import srednie_w_cieniu, zbuduj_uniwersum
    monkeypatch.setattr(ceny, "sklad_sp500", lambda: ["AAA", "BBB"])
    monkeypatch.setattr(ceny, "sklad_sp400", lambda: ["BBB", "CCC", "DDD", "EEE"])
    cfg = {"uniwersum": {"usa": "sp500", "usa_srednie": "sp400", "usa_dodatkowe": ["DDD"]},
           "lista_obserwacyjna": [{"ticker": "EEE", "cena": 1}]}
    assert srednie_w_cieniu(cfg, zbuduj_uniwersum(cfg, [])) == {("CCC", "USA")}
    cfg["uniwersum"]["usa_srednie_tryb"] = "raport"
    assert srednie_w_cieniu(cfg, zbuduj_uniwersum(cfg, [])) == set()


def test_run_srednie_tylko_w_cieniu(monkeypatch, tmp_path):
    """Przecena średniej spółki trafia do cien_srednich, a nie do kandydatów ani odrzuconych."""
    from okazje import kontekst, run
    fakty = {"kurs": 80.0, "zmiana_1s": -0.15, "zmiana_20s": -0.1, "obrot_20s": 5e7, "atr14": 2.0, "atr20": 2.0,
             "data_notowania": "2026-12-24", "od_szczytu_52t": -0.2}
    spokoj = {**fakty, "zmiana_1s": 0.0, "zmiana_20s": 0.0}
    monkeypatch.delenv("SEC_USER_AGENT", raising=False)
    monkeypatch.setattr(run, "KATALOG", tmp_path)
    monkeypatch.setattr(run.konfig, "wczytaj", lambda _: {
        "kapital": {"waluta": "PLN", "kwota_na_pomysl": 50, "ulamkowe_poza_gpw": True, "koszt_przewalutowania": 0.005,
                    "subkonta_walutowe": ["USD"], "min_zysk_netto": 0.02},
        "progi": {"przecena_1_sesja": -0.1, "przecena_20_sesji": -0.2, "plynnosc_min_usd": 1e6,
                  "insider_okno_dni": 30, "flagi_okno_dni": 90},
        "uniwersum": {"usa": "sp500", "usa_srednie": "sp400"}})
    monkeypatch.setattr(ceny, "sklad_sp500", lambda: ["DUZA"])
    monkeypatch.setattr(ceny, "sklad_sp400", lambda: ["SREDNIA", "WYNIKI"])
    monkeypatch.setattr(ceny, "kurs_pln", lambda _: 4.0)
    monkeypatch.setattr(ceny, "pobierz", lambda lista, **_: (
        {x: dict(fakty if x[0] in ("DUZA", "SREDNIA", "WYNIKI") else spokoj) for x in lista}, []))
    monkeypatch.setattr(kontekst, "dane_spolki", lambda s, z_historia=False: {
        "sektor": "", "branza": "", "data_wynikow": "", "finanse": {},
        "wyniki_przeszle": ["2026-12-24"] if s == "WYNIKI" else []})
    w = run.main()
    assert [k["ticker"] for k in w["kandydaci"]] == ["DUZA"]
    assert [(k["ticker"], k["poziom"]) for k in w["cien_srednich"]] == [("SREDNIA", "kup")]
    assert w["odrzucone_przeceny"] == [] and w["cien_plynnosci"] == []


def test_proba_srednich_porownuje_z_przecenami_z_usa():
    from okazje.ewaluacja import proba_srednich

    def w(t, r, data, typy=("C",)):
        return {"ticker": t, "rynek": r, "data": data, "poziom": "kup", "typy": list(typy), "status": "ocena",
                "okna": {"5": {"zwrot": 0.01, "przewaga": 0.0}, "20": None, "60": None}, "widelki": {"wynik": "w_toku"}}
    p = proba_srednich([w("LYB", "USA", "2026-12-29"), w("KTY", "GPW", "2026-12-29"), w("BG", "USA", "2026-12-29", ("B",)),
                        w("NVR", "USA", "2026-12-24")], [w("GAP", "USA", "2026-12-29")])
    assert p["A_sp500"]["sygnalow"] == 1 and p["B_sp400"]["sygnalow"] == 1
