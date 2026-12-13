# Okazje giełdowe

Osobisty system: codziennie rano wybiera z oferty XTB walory do kupienia i obserwacji,
z widełkami cenowymi i uzasadnieniem. Nie składa zleceń.

## Jak to działa

1. **ok. 5:45 (dni sesyjne), GitHub Actions** – `python -m okazje.run`:
   - ceny z Yahoo Finance (S&P 500 + lista GPW z `config.yaml` + lista obserwacyjna),
   - zakupy insiderów (Form 4) i czerwone flagi (NT 10-Q/10-K, 8-K pkt 4.02) z SEC EDGAR,
   - sygnały A–D, bramki ryzyka, widełki i wielkość pozycji,
   - wynik: `data/latest.json` i `data/daily/RRRR-MM-DD.json`.
2. **ok. 7:15, Claude** czyta `data/latest.json`, sprawdza przyczyny przecen i wezwania na GPW,
   pisze raport w wątku projektu. Zasady raportu: `RAPORT.md`.
3. **Ty** wpisujesz widełki jako alarmy cenowe i zlecenia z limitem w XTB.
4. **Dziennik**: `data/dziennik.csv` (transakcje), rozliczenie co tydzień.

Liczby liczy kod. AI wyjaśnia i ocenia przyczyny, ale nie zmienia liczb.

## Konfiguracja

- `config.yaml` – kapitał testowy, progi, uniwersum, lista obserwacyjna.
- Sekret `SEC_USER_AGENT` (Settings → Secrets → Actions): `"Imię Nazwisko email"` – wymóg SEC.

## Lokalnie

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
pytest -q
SEC_USER_AGENT="Imię Nazwisko email" python -m okazje.run
```

## Ograniczenia wersji darmowej

- Yahoo Finance jest nieoficjalne i bywa zawodne; błędy lądują w `bledy` w pliku wynikowym.
- Brak danych fundamentalnych GPW i komunikatów ESPI w skrypcie (wezwania sprawdza Claude rano).
- Progi są startowe (z badań), do kalibracji po ok. 3 miesiącach dziennika.
