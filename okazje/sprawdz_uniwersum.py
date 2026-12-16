"""Kontrola listy walorów po zmianie config.yaml: python -m okazje.sprawdz_uniwersum

Pobiera notowania GPW i Europy i wypisuje symbole, dla których Yahoo nic nie zwraca
(zmiana tickera, wycofanie z obrotu), oraz ile walorów przechodzi próg płynności.
"""
from __future__ import annotations

import logging

import yaml

from . import ceny
from .run import KATALOG, zbuduj_uniwersum
from .sygnaly import plynny


def main() -> int:
    logging.basicConfig(level=logging.WARNING)
    cfg = yaml.safe_load((KATALOG / "config.yaml").read_text())
    cfg["uniwersum"] = {**cfg["uniwersum"], "usa": None, "usa_dodatkowe": []}
    cfg["lista_obserwacyjna"] = []
    lista = zbuduj_uniwersum(cfg, [])
    podsum, bledy = ceny.pobierz(lista)
    braki = [f"{ceny.symbol_yahoo(t, r)}" for t, r in lista if (t, r) not in podsum]
    for r in ("GPW", "EU"):
        wsz = [x for x in lista if x[1] == r]
        ok = [x for x in wsz if x in podsum]
        pl = [x for x in ok if plynny(podsum[x], ceny.WALUTA_RYNKU[r], cfg["progi"])]
        print(f"{r}: na liście {len(wsz)}, z notowaniami {len(ok)}, płynnych {len(pl)}")
        print(f"  niepłynne: {sorted(t for t, _ in set(ok) - set(pl))}")
    print(f"Bez notowań ({len(braki)}): {braki}")
    for b in bledy[:30]:
        print("  ", b)
    return 1 if braki else 0


if __name__ == "__main__":
    raise SystemExit(main())
