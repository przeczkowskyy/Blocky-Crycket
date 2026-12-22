# Pety Lodowca — efekty i dane do wpięcia

Status: **propozycja (22.12.2026)**, budowa po otwarciu Gór (D-322). Gra tych petów nie widzi.

| Plik | Co |
|---|---|
| `motywy.luau` | efekty popisu: `banka` (Narwhal Calf, epicki), `zorza` (Little Mammoth, legendarny) |
| `wpis_petow.json` | pięć petów, jajko, robocza cena i kolory do `swiat/pety_proba/ustawienia.json` |
| `zloz.py` | sprawdza, czy to pasuje do dzisiejszych plików; `--wpisz` dopisuje do gry **dopiero przy budowie** |
| `swiat_peta.py`, `podglad_motywu.py` | podgląd popisu z efektem bez Studia (`arkusz`, `film`) |
| `testy/test_motywow.py` | test: liczba części i cząstek, nic nie zostaje po popisie i marszu |

Modele i klipy: `swiat/postacie/pety_lodowca_candy.py`. Jajko i scenka: `swiat/jajka_candy/*lodowiec*`.
Podgląd nie pokazuje cząsteczek, słupa światła i wstęg.
