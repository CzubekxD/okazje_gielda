# Okazje giełdowe

Osobisty system, który codziennie wybiera z oferty XTB walory warte kupna lub obserwacji i sprawdza, czy te wybory wypadają lepiej niż zwykły ETF na S&P 500.

## Sygnały

**Kandydat**:
Walor, który danego dnia trafił do porannego raportu, z poziomem, widełkami i powodami.
_Unikaj_: okazja (jako nazwa obiektu), typ

**Typ sygnału**:
Powód, dla którego walor został kandydatem (A–D, np. C = przecena).
_Unikaj_: sygnał (gdy chodzi o rodzaj powodu)

**Poziom**:
Etykieta kandydata mówiąca, co z nim zrobić: kup, obserwuj, obserwuj_ryzyko albo budzik.
_Unikaj_: ocena, rekomendacja

**Spadek ponad rynek**:
Zmiana kursu walora minus zmiana indeksu jego rynku (SPY, WIG, Euro Stoxx 50) w tym samym czasie; to od niej zależy typ C, a nie od surowego spadku.
_Unikaj_: przecena (gdy chodzi o liczbę)

**Bramka wiadomości**:
Reguła, która nie dopuszcza do typu C spadku z wiadomością firmową (wyniki, raport 8-K); rozstrzyga ją kod na danych, LLM może tylko skomentować.
_Unikaj_: filtr newsów, klasyfikacja przyczyny

**Informacja insiderska**:
Typ B pokazywany tylko jako informacja (kto kupił i po jakiej cenie), nigdy z poziomem kup.

**Widełki**:
Strefa zakupu, poziom wyjścia i cel podane w raporcie dla kandydata.
_Unikaj_: stop, TP, zakres

## Ewaluacja

**Sygnał**:
Pierwsze pojawienie się walora jako kandydata; kolejne dni na liście to ten sam sygnał, a nowy powstaje dopiero po 20 sesjach nieobecności.
_Unikaj_: alert, rekomendacja

**Wersja reguł**:
Numer zestawu reguł, według którego powstał sygnał; sygnały z różnych wersji oceniamy osobno.
_Unikaj_: wersja systemu

**Wariant**:
Inna reguła wejścia lub wyjścia liczona równolegle dla tych samych sygnałów na wirtualnych pieniądzach, żeby porównać ją z regułą główną.
_Unikaj_: test A/B (jako nazwa obiektu), strategia

**Benchmark**:
SPY przeliczony na walutę sygnału; to, co miałby Mati, wkładając te same pieniądze tego samego dnia w ETF na S&P 500.
_Unikaj_: rynek, indeks

**Przewaga**:
Zwrot sygnału minus zwrot benchmarku w tym samym oknie, w punktach procentowych.
_Unikaj_: alfa, nadwyżka

**Okno**:
Stała liczba sesji po sygnale (5, 20 lub 60), w której mierzymy zwrot; cena wejścia to otwarcie sesji po raporcie.
_Unikaj_: horyzont, okres

**Wynik widełek**:
Co pierwsze padło po sygnale w ciągu 60 sesji: cel, poziom wyjścia czy nic.

**Portfel systemu**:
Hipotetyczny portfel, w którym każdy sygnał dostaje 50 zł.
_Unikaj_: portfel wirtualny, papierowy

**Decyzja**:
Prawdziwy zakup Matiego zapisany w dzienniku, porównywany z benchmarkiem osobno od portfela systemu.
_Unikaj_: transakcja (gdy chodzi o ocenę), trade

**Zakup poza systemem**:
Zakup z własnego pomysłu, spoza raportu; nie trafia do dziennika ani do ewaluacji.
_Unikaj_: fun portfel
