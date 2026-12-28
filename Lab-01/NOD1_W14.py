# Ramki danych w bibliotece pandas

# Laboratorium 1, wariant 14. Adrian Dudek, grupa 1B. Analiza wydatków na opiekę zdrowotną w USA w 2016 r. przypisanych modyfikowalnym czynnikom ryzyka.

# Skrypt i plik CSV umieść w tym samym katalogu. Wymagane pakiety: pandas i matplotlib.

# 1. Import biblioteki pandas

# Skrót pd pozwala wywoływać funkcje biblioteki, np. pd.read_csv().

import pandas as pd
from pathlib import Path

# 2. Ramka danych ze słownika

# Klucze słownika stają się nazwami kolumn. Wartości odpowiadają kodom płci z pliku IHME.

slownik = {"sex_id": [1, 2, 3], "sex": ["Male", "Female", "Both"]}
plec = pd.DataFrame(slownik)
print(plec)

# 3. Wczytanie i zapis danych z pliku CSV

# Zmienna df przechowuje pełny zbiór. Kopia w katalogu wyniki nie zawiera dodatkowej kolumny z indeksem.

katalog = Path(__file__).resolve().parent
plik = katalog / "IHME_USA_RISK_SPENDING_2016_Y2020M09D29.CSV"
df = pd.read_csv(plik)
wyniki = katalog / "wyniki"
wyniki.mkdir(exist_ok=True)
df.to_csv(wyniki / "kopia.csv", index=False)
print("Wczytano", len(df), "wierszy.")

# 4. Ramka danych z listy list

# Każda lista wewnętrzna opisuje jeden wiersz. Kolejność odpowiada rosnącemu wiekowi.

grupy = [[158, "<20 years"], [170, "20 to 44"], [171, "45 to 64"],
         [154, "65 plus"], [22, "All Ages"]]
wiek = pd.DataFrame(grupy, columns=["age_group_id", "age_group_name"])
print(wiek)

# 5. Transpozycja

# Po użyciu .T dwie kolumny ramki stają się dwoma wierszami.

print(wiek.T)

# Pierwsze i ostatnie rekordy

# Każdy blok przedstawia dziesięć tych samych indeksów w kolejnych zestawach kolumn. Wartości finansowe są na tym etapie w skali pliku źródłowego.

# 6. Pierwszych 10 wierszy


print(df.head(10).to_string(line_width=100))

# 7. Ostatnich 10 wierszy


print(df.tail(10).to_string(line_width=100))

# Struktura i statystyki opisowe


# 8. Informacje o ramce

# Metoda info() podaje nazwy kolumn, typy danych oraz liczbę niepustych wartości.

df.info()

# 9. Liczba wierszy i kolumn


wiersze, kolumny = df.shape
print("Wiersze =", wiersze, "  Kolumny =", kolumny)

# 10. Statystyki kolumn liczbowych

# Kolumna unique zawiera liczbę różnych wartości. Średnie identyfikatorów są wynikiem technicznym. Do interpretacji wydatków służą mean, lower i upper.

liczby = df.select_dtypes(include="number")
opis = liczby.describe().T
opis.insert(1, "unique", liczby.nunique())
print(opis.round(2).to_string())

# 11. Statystyki kolumn tekstowych

# Pola top i freq wskazują jedną z najczęstszych wartości i liczbę jej wystąpień. Przy remisie pandas pokazuje tylko jedną wartość.

tekst = df.select_dtypes(exclude="number")
print(tekst.describe().T.to_string())

# Braki i wybór obserwacji


# 12. Usunięcie wierszy z brakami

# Sprawdzam także duplikaty. Jeśli nie występują braki, dropna() zachowuje wszystkie wiersze.

print("Puste pola =", df.isna().sum().sum())
print("Powtórzone wiersze =", df.duplicated().sum())
czyste = df.dropna().copy()
print("Usunięte wiersze =", len(df) - len(czyste))

# 13. Wybór kolumn i wierszy według nazw i pozycji

# W loc podaję etykiety, a w iloc numery pozycji. Zakres 0:3 w iloc kończy się przed pozycją 3.

print(czyste["sex"].head(3).tolist())
print(czyste[["sex", "age_group_name"]].head(3))
print(czyste.loc[0:2, ["sex", "age_group_name", "mean"]])
print(czyste.iloc[0:3, [4, 6, 12]])

# 14. Jeden warunek

# Wybieram wyłącznie oszacowania dla wszystkich przyczyn łącznie.

razem = czyste[czyste["cause_name"] == "All causes"].copy()
print("Liczba rekordów dla wszystkich przyczyn =", len(razem))
print(razem[["risk_name", "sex", "age_group_name", "mean"]].head(3))

# 15. Kilka warunków jednocześnie

# Filtry Both oraz All Ages pozwalają porównywać czynniki dla tej samej populacji. Każdy z 19 czynników powinien wystąpić dokładnie raz.

kraj = razem[(razem["sex"] == "Both") &
             (razem["age_group_name"] == "All Ages")].copy()
assert kraj["risk_name"].is_unique and len(kraj) == 19
print("Liczba czynników =", len(kraj))
print(kraj[["risk_name", "mean", "lower", "upper"]].head().round(2))

# Wyszukiwanie tekstu i zmiana kolumn


# 16. Nazwy zawierające słowo High

# Szukam pełnego słowa bez rozróżniania małych i wielkich liter.

maska = kraj["risk_name"].str.contains(r"\bHigh\b", case=False, na=False)
print(kraj.loc[maska, ["risk_name", "mean"]].round(2))

# 17. Nazwy bez słowa High

# Znak ~ odwraca warunek logiczny.

print(kraj.loc[~maska, ["risk_name", "mean"]].round(2))

# 18. Nowa kolumna z istniejących danych

# Odejmuję dolną granicę przedziału niepewności od górnej. Operacje wykonuję na kopii.

edycja = kraj[["risk_name", "mean", "lower", "upper"]].copy()
edycja["rozpietosc"] = edycja["upper"] - edycja["lower"]
print(edycja.head(3).round(2).to_string(index=False))

# 19. Usunięcie kolumny


edycja = edycja.drop(columns="rozpietosc")
print(edycja.columns.tolist())

# 20. Zmiana nazwy kolumny


edycja = edycja.rename(columns={"risk_name": "czynnik"})
print(edycja.columns.tolist())

# 21. Zapis wybranych danych na dysku


edycja.to_csv(wyniki / "czynniki_usa.csv", index=False, encoding="utf-8-sig")
print("Zapisane wiersze =", len(edycja))

# Skala kwot i liczebności

# W polu metric zapisano walutę i rok. Skalę ustalam na podstawie publikacji Bolnicka i współautorów. Dla wysokiego BMI liczbie 238 503,4055 w CSV odpowiada 238,5 mld USD. Kwoty w pliku są zatem wyrażone w mln USD. Aby uzyskać mld USD, dzielę przez 1000.

# 22. Średnia, minimum i maksimum jednej kolumny

# Wybieram kolumnę mean dla 19 czynników. To porównanie oszacowań krajowych. Średnia nie oznacza wydatku przypadającego na jedną osobę.

kraj["mld_usd"] = kraj["mean"] / 1000
print(kraj["mld_usd"].agg(["mean", "min", "max", "median"]).round(3))

# 23. Liczba wierszy


print("Cały plik =", len(df))
print("Zestawienie krajowe =", len(kraj))

# 24. Unikatowe wartości w kolumnie


print(df["age_group_name"].unique().tolist())
print(df["sex"].unique().tolist())

# 25. Liczba rekordów dla każdej wartości

# Both oznacza oszacowanie łączne. W grupach Male i Female występują także oddzielne oszacowania dla tych samych czynników.

print(df["sex"].value_counts())
print(df["age_group_name"].value_counts())

# 26. Sortowanie rosnące i malejące

# W obu przypadkach wyświetlam po trzy pierwsze wiersze posortowanej ramki.

pola = ["risk_name", "mld_usd"]
rosnaco = kraj.sort_values("mld_usd")
malejaco = kraj.sort_values("mld_usd", ascending=False)
print(rosnaco[pola].head(3).round(3))
print(malejaco[pola].head(3).round(3))

# Ranking czynników ryzyka


# 27. Dziesięć największych i dziesięć najmniejszych wartości

# W zestawieniu znajduje się 19 czynników, więc dziesiąta pozycja obu list jest wspólna. Odpowiada medianie.

print("Największe oszacowania w mld USD")
print(kraj.nlargest(10, "mld_usd")[pola].round(3).to_string(index=False))
print("Najmniejsze oszacowania w mld USD")
print(kraj.nsmallest(10, "mld_usd")[pola].round(3).to_string(index=False))

# 28. Dziesięć największych wartości po zastosowaniu warunków

# Powtarzam ranking dla kobiet w wieku co najmniej 65 lat. Wartości krajowe dla wszystkich grup wieku pozostają w oddzielnej ramce.

kobiety65 = razem[(razem["sex"] == "Female") &
                  (razem["age_group_name"] == "65 plus")].copy()
kobiety65["mld_usd"] = kobiety65["mean"] / 1000
print(kobiety65.nlargest(10, "mld_usd")[pola].round(3).to_string(index=False))

# Grupowanie i indeks wielopoziomowy


# 29. Średnie wszystkich kolumn liczbowych w grupach

# Pomijam podsumowania Both i All Ages. W każdej grupie płci i wieku obliczam średnią z dostępnych wierszy. Pola identyfikacyjne pozostają wyłącznie dla ilustracji metody mean().

grupy_wieku = razem[(razem["sex"] != "Both") &
                    (razem["age_group_name"] != "All Ages")].copy()
grupy_wieku["mld_usd"] = grupy_wieku["mean"] / 1000
klucz = ["sex", "age_group_name"]
srednie = grupy_wieku.groupby(klucz).mean(numeric_only=True)
print(srednie.round(2).to_string())

# 30. Różne funkcje dla poszczególnych kolumn

# Kolumny mają teraz dwa poziomy. Pierwszy podaje nazwę pola, a drugi nazwę funkcji. Liczność wskazuje, dla ilu czynników w danej grupie dostępne jest oszacowanie.

stat = grupy_wieku.groupby(klucz).agg({
    "lower": ["mean"], "upper": ["mean"],
    "risk_id": ["count"], "mean": ["mean", "median"]
})
print(stat.round(2))

# 31. Nazwy poziomów indeksu i kolumn


print("Wiersze =", stat.index.names)
print("Kolumny =", stat.columns.tolist())

# 32. Sortowanie indeksu złożonego

# Wiersze sortuję według poziomu sex, a kolumny według nazwy zmiennej.

posortowane = stat.sort_index(level="sex", ascending=False)
posortowane = posortowane.sort_index(axis=1, level=0)
print(posortowane.round(2))

# Tabele przestawne


# 33. Tabela przestawna dla wysokiego BMI

# Dla każdej pary wieku i płci istnieje jedno oszacowanie. Ustawiam wiersze od najmłodszej do najstarszej grupy. Kwoty podaję w mld USD.

bmi = grupy_wieku[grupy_wieku["risk_name"] == "High body-mass index"]
tabela = bmi.pivot_table(index="age_group_name", columns="sex",
                         values="mld_usd", aggfunc="mean")
kolejnosc = ["<20 years", "20 to 44", "45 to 64", "65 plus"]
tabela = tabela.reindex(kolejnosc)
print(tabela.round(3))

# 34. Etykiety osi tabeli


print("Indeks =", tabela.index.tolist())
print("Kolumny =", tabela.columns.tolist())

# 35. Tabela przestawna z indeksem złożonym

# Porównuję dwa czynniki według grupy wieku i płci. Indeks każdej obserwacji składa się z nazwy czynnika i przedziału wieku.

dwa = grupy_wieku[grupy_wieku["risk_name"].isin(
    ["High body-mass index", "Tobacco"]
)]
zlozona = dwa.pivot_table(index=["risk_name", "age_group_name"],
                          columns="sex", values="mld_usd", aggfunc="mean")
print(zlozona.round(3))
print(zlozona.index)

# Wydatki przypisane wysokiemu BMI


# 36. Import modułu pyplot


import matplotlib.pyplot as plt

# 37. Wyświetlanie wykresów w notatniku

# Polecenie IPython wyświetla wykresy pod komórkami z kodem.

# Dyrektywa %matplotlib inline dotyczy tylko Jupytera. W skrypcie używam plt.show().

# 38. Wykres na podstawie tabeli przestawnej

# Każda para słupków odpowiada jednemu wierszowi tabeli z zadania 33.

ax = tabela.plot.bar(figsize=(8, 4), color=["#1d4e89", "#098679"], width=0.76)
ax.set_xticks(range(4), ["Poniżej 20 lat", "20–44 lata", "45–64 lata", "65 lat i więcej"],
              rotation=0)
ax.set_xlabel("")
ax.set_ylabel("Wydatki w mld USD")
ax.set_ylim(0, 70)
ax.legend(["Kobiety", "Mężczyźni"], frameon=False, loc="upper left")
ax.set_axisbelow(True)
ax.grid(axis="y", alpha=0.22)
ax.spines[["top", "right"]].set_visible(False)
for slupki in ax.containers:
    etykiety = [f"{v:.2f}".replace(".", ",") for v in slupki.datavalues]
    ax.bar_label(slupki, labels=etykiety, padding=3, fontsize=9)
plt.tight_layout()
plt.savefig(wyniki / "bmi.png", dpi=200)
plt.show()

# W USA w 2016 r. najwyższe oszacowanie dla kobiet wystąpiło w grupie od 65 lat (60,17 mld USD), a dla mężczyzn w wieku 45–64 lat (53,53 mld USD). Wykres przedstawia kwoty dla całych grup, więc nie pozwala określić kosztu na osobę.

# Rozkład oszacowań krajowych


# 39. Histogram wartości jednej kolumny

# Na osi poziomej odkładam wartość oszacowania, a na pionowej liczbę czynników w danym przedziale. Każdy z 19 czynników wchodzi do histogramu tylko raz.

fig, ax = plt.subplots(figsize=(8, 3.9))
liczebnosci, granice, slupki = ax.hist(
    kraj["mld_usd"], bins=[0, 50, 100, 150, 200, 250],
    color="#1d4e89", edgecolor="white", linewidth=1.5
)
ax.set_xlabel("Wydatki przypisane jednemu czynnikowi (mld USD)")
ax.set_ylabel("Liczba czynników")
ax.set_xticks(granice)
ax.set_xlim(0, 250)
ax.set_ylim(0, 16)
ax.set_axisbelow(True)
ax.grid(axis="y", alpha=0.22)
ax.spines[["top", "right"]].set_visible(False)
ax.bar_label(slupki, fmt="%.0f", padding=3)
plt.tight_layout()
plt.savefig(wyniki / "histogram.png", dpi=200)
plt.show()

# Dla 14 z 19 czynników oszacowanie było niższe niż 50 mld USD. Pozostałe pięć przekroczyło 100 mld USD. To wyjaśnia, dlaczego średnia (61,04 mld USD) jest wyższa od mediany (33,60 mld USD).

# Łączenie ramek i obliczenia


# 40. Łączenie za pomocą merge i concat

# Dwa kody risk_id opisują po dwa czynniki. Dlatego łączę oszacowania krajowe z danymi dla kobiet według risk_name. Parametr validate sprawdza, czy klucz jest unikatowy po obu stronach. Następnie concat układa pod sobą wiersze z dwóch grup.

ile_nazw = df.groupby("risk_id")["risk_name"].nunique()
print("Kody z kilkoma nazwami =", ile_nazw[ile_nazw > 1].index.tolist())
panie = razem[(razem["sex"] == "Female") &
              (razem["age_group_name"] == "All Ages")].copy()
panie["kobiety_mld"] = panie["mean"] / 1000
polaczone = kraj[pola].merge(panie[["risk_name", "kobiety_mld"]],
                            on="risk_name", how="left", validate="one_to_one")
assert polaczone["kobiety_mld"].notna().all()
print(polaczone.head(4).round(3))
kobiety = grupy_wieku[grupy_wieku["sex"] == "Female"]
mezczyzni = grupy_wieku[grupy_wieku["sex"] == "Male"]
obie_grupy = pd.concat([kobiety, mezczyzni], ignore_index=True)
assert len(obie_grupy) == len(grupy_wieku)
print("Wiersze po concat =", len(kobiety), "+", len(mezczyzni), "=", len(obie_grupy))
print(obie_grupy["sex"].value_counts())

# 41. Nowe kolumny z działań matematycznych

# Przeliczam granice 95-procentowego przedziału niepewności na mld USD i obliczam jego szerokość.

kraj["dol_mld"] = kraj["lower"] / 1000
kraj["gora_mld"] = kraj["upper"] / 1000
kraj["szerokosc_mld"] = kraj["gora_mld"] - kraj["dol_mld"]
kol = pola + ["dol_mld", "gora_mld", "szerokosc_mld"]
ranking = kraj.nlargest(19, "mld_usd")[kol].copy()
print(ranking.head(5).round(2).to_string(index=False))

# 42. Dodanie kolumny za pomocą funkcji lambda

# Prosty warunek zwraca tak dla oszacowań od 100 mld USD. Próg służy wyłącznie do podziału danych w tym przykładzie.

ranking["od_100_mld"] = ranking["mld_usd"].apply(
    lambda kwota: "tak" if kwota >= 100 else "nie"
)
print(ranking["od_100_mld"].value_counts())
ranking.to_csv(wyniki / "ranking.csv", index=False, encoding="utf-8-sig")

# Odczyt danych partiami


# 43. Wczytywanie dużych plików z argumentem chunksize

# W każdej partii zliczam rekordy według płci. Łączę tylko małe zestawienia liczebności. Na końcu porównuję je z wynikiem z pełnej ramki. Rozmiar 250 pozwala pokazać działanie pętli na tym pliku.

czesci = []
for numer, fragment in enumerate(pd.read_csv(plik, chunksize=250), start=1):
    print("Część", numer, "ma", len(fragment), "wierszy.")
    czesci.append(fragment.groupby("sex").size())

liczby_z_czesci = pd.concat(czesci).groupby(level=0).sum()
print(liczby_z_czesci)
assert liczby_z_czesci.equals(df.groupby("sex").size())
print("Liczebności są zgodne z wynikiem dla całego pliku.")

# Wnioski

# Po zastosowaniu filtrów All causes, Both i All Ages pozostało 19 oszacowań krajowych. Najwyższe dotyczyło wysokiego BMI (238,50 mld USD), a kolejne wysokiego ciśnienia skurczowego (179,90 mld USD). Wartości nie sumują się do całkowitych wydatków, ponieważ ten sam wydatek może być przypisany kilku czynnikom.

# W danych wejściowych nie było pustych pól. Dla części kombinacji płci, wieku i czynnika ryzyka brakuje jednak całych rekordów. Na przykład w grupie poniżej 20 lat dla kobiet dostępnych jest 15 czynników, a dla mężczyzn 14. Nie zastępuję brakujących obserwacji zerami.

# Źródła

# IHME i Vitality Institute (2020). United States Health-Care Spending Attributable to Modifiable Risk Factors 2016. https://doi.org/10.6069/J9J5-FG76

# Bolnick H.J. i in. (2020). Health-care spending attributable to modifiable risk factors in the USA. The Lancet Public Health, 5, e525–e535. https://doi.org/10.1016/S2468-2667(20)30203-6

# Nauka o danych I, instrukcja do laboratorium 1, s. 3 i 5–8. Przykłady z ćwiczeń 15, 16 i 17 dotyczących biblioteki pandas.
