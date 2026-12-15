# -*- coding: utf-8 -*-
"""Lustro w Pythonie czystej logiki zrodla/LogikaPoradnika.luau (poradnik v2 — przebieg Karola z 14.12.2026).

Poradnik to łańcuch kroków (D["kroki"]): krol → slime → kowal → ulepszenie → mag → bizuteria → jajko → zagroda →
drzewko → karczmarz → mistrz → koniec → gotowe (karczmarz i mistrz gier — druga runda 14.12.2026). Każdy krok opisuje ta sama struktura D["etapy"] (cel, bon, dar, warunek końca, rada). Krok
zmienia tylko zdarzenie z tabeli D["przejscia"]; zdarzenie spoza tabeli nic nie zmienia. W profilu gracza leży wpis `pakiety.poradnik = {v, krok, koniec}`
(Sygnaly/DanePakietu pakietu StanGracza). Przypadki wzorcowe liczy to lustro; serwer przy starcie i test offline
sprawdzają, że LogikaPoradnika.luau daje to samo.

Kto dostaje poradnik (od 15.12.2026, D-280 — poradnik do wydania): każdy nowy gracz. Nie dostaje go: gracz w próbie gry
ze znacznikiem próby (chyba że próba poradnika sama to zezwoli), gracz, który poradnik ukończył albo pominął (SKIP
TUTORIAL), i gracz bez wpisu poradnika w profilu, który ma już postęp (poziom > D["weteran"]["poziom_maks"] albo wygranych
> D["weteran"]["wygrane_maks"]). „Od nowa” (każde wejście od zera, mimo ukończenia) działa tylko w Studio i tylko dla
konta z atrybutu kontenera (numer ustawia zbuduj.py w Studio — nie ma go w repozytorium).
"""
import math


def _liczba(v):
    return (not isinstance(v, bool)) and isinstance(v, (int, float)) and v == v and abs(v) != float("inf")


def czy_uruchomic(D, info):
    """info: studio, user_id, dla (konto „od nowa”), proba_do (znacznik próby StanGracza), teraz (os.time), w_probie
    (zezwolenie próby poradnika), od_nowa, koniec, pominiety, nowy (brak wpisu poradnika w profilu), poziom, wygrane
    → [ok, powód]. Powód przy ok: "ok" albo "od_nowa"."""
    if not isinstance(info, dict):
        return [False, "zle_dane"]
    pd, teraz = info.get("proba_do"), info.get("teraz")
    if _liczba(pd) and _liczba(teraz) and teraz < pd and info.get("w_probie") is not True:
        return [False, "proba_gry"]
    dla = info.get("dla")
    if (info.get("od_nowa") is True and info.get("studio") is True and _liczba(dla) and dla > 0
            and info.get("user_id") == dla):
        return [True, "od_nowa"]
    if info.get("koniec") is True:
        return [False, "ukonczony"]
    if info.get("pominiety") is True:
        return [False, "pominiety"]
    W = D["weteran"]
    if info.get("nowy") is True:
        poz, wyg = info.get("poziom"), info.get("wygrane")
        if (_liczba(poz) and poz > W["poziom_maks"]) or (_liczba(wyg) and wyg > W["wygrane_maks"]):
            return [False, "weteran"]
    return [True, "ok"]


def z_profilu(D, wpis):
    """Wpis profilu → stan {krok, koniec, pominiety, dary}. Brak wpisu, śmieci i nieznany krok = pierwszy krok; koniec
    albo pominięcie ⇒ krok „gotowe”. dary: tylko klucze z wartością true (dar dany raz na profil)."""
    kroki = D["kroki"]
    st = {"krok": kroki[0], "koniec": False, "pominiety": False, "dary": {}}
    if not isinstance(wpis, dict):
        return st
    dary = wpis.get("dary")
    if isinstance(dary, dict):
        st["dary"] = {k: True for k, v in dary.items() if isinstance(k, str) and v is True}
    if wpis.get("koniec") is True or wpis.get("pominiety") is True:
        st["krok"], st["koniec"] = kroki[-1], True
        st["pominiety"] = wpis.get("pominiety") is True
        return st
    k = wpis.get("krok")
    if isinstance(k, str) and k in kroki:
        st["krok"] = k
    return st


def do_profilu(D, st):
    return {"v": D["wersja"], "krok": st["krok"], "koniec": st["koniec"] is True, "pominiety": st.get("pominiety") is True,
            "dary": {k: True for k, v in (st.get("dary") or {}).items() if v is True}}


def pomin(D, st):
    """SKIP TUTORIAL: stan po pominięciu (krok „gotowe”, koniec, pominiety; dary zostają). Ukończony zostaje bez zmian."""
    if not isinstance(st, dict) or st.get("koniec") is True:
        return st
    return {"krok": D["kroki"][-1], "koniec": True, "pominiety": True, "dary": dict(st.get("dary") or {})}


def nastepny(D, krok, zdarzenie):
    """Krok po zdarzeniu (tabela D["przejscia"]); zdarzenie spoza tabeli → ten sam krok."""
    if not isinstance(krok, str):
        return krok
    p = D["przejscia"].get(krok)
    if not isinstance(p, dict) or not isinstance(zdarzenie, str):
        return krok
    n = p.get(zdarzenie)
    return n if isinstance(n, str) else krok


def numer(D, krok):
    """Numer kroku widoczny dla gracza (1…D["widoczne"]); kroki poza listą widocznych → 0."""
    for i, k in enumerate(D["kroki"][:D["widoczne"]]):
        if k == krok:
            return i + 1
    return 0


def bon(D, krok):
    """Darmowa akcja kroku: {zrodlo, cel} albo None."""
    e = D["etapy"].get(krok) if isinstance(krok, str) else None
    b = e.get("bon") if isinstance(e, dict) else None
    return {"zrodlo": b["zrodlo"], "cel": b["cel"]} if isinstance(b, dict) else None


def koniec_z_atrybutu(war, napis, nazwa):
    """Warunek końca „atrybut_kontenera”: atrybut „<gracz>:…” po akcji. → "koniec", "ponow" (akcja bez sukcesu —
    bon wraca) albo None (nie ten gracz). war: {sukces?, ponow?} — fragmenty napisu."""
    if not isinstance(war, dict) or not czyje(napis, nazwa):
        return None
    b = napis.encode("utf-8")
    if isinstance(war.get("ponow"), str) and war["ponow"].encode("utf-8") in b:
        return "ponow"
    if isinstance(war.get("sukces"), str) and war["sukces"].encode("utf-8") not in b:
        return None
    return "koniec"


def ile_dolozyc(D, ma):
    """Ile składników dołożyć po wygranej, żeby gracz miał ich D["kuznia"]["ile_skladnika"] (nie mniej, nie odbieramy)."""
    cel = D["kuznia"]["ile_skladnika"]
    if not _liczba(ma) or ma < 0:
        ma = 0
    return max(0, cel - int(math.floor(ma)))


def czyje(napis, nazwa):
    """Atrybut „<nazwa gracza>:…” (OstatnieWykucie, OstatnieZaklecie, OstatniZakup) — czy dotyczy tego gracza."""
    if not isinstance(napis, str) or not isinstance(nazwa, str) or nazwa == "":
        return False
    b, n = napis.encode("utf-8"), (nazwa + ":").encode("utf-8")
    return b[:len(n)] == n


def wygrana_slime(D, info):
    """Wynik walki z sygnału WynikWalki: wygrana z gatunkiem kroku „slime”."""
    W = D["walka"]
    return isinstance(info, dict) and info.get("gatunek") == W["gatunek"] and info.get("wynik") == W["wygrana"]


def podpis_pakietu(wpis, pola):
    """Podpis pól pakietu profilu (warunek końca „pakiet”, np. questy: śledzone i odebrane): lista → jej napisy, słownik →
    klucze z wartością true; posortowane. Zmiana podpisu = gracz coś zrobił w oknie (TRACK, UNTRACK, CLAIM). Brak pakietu
    = pusty pakiet (pierwszy zapis pustej listy to nie zmiana)."""
    if not isinstance(pola, list):
        return ""
    if not isinstance(wpis, dict):
        wpis = {}
    czesci = []
    for pole in pola:
        v = wpis.get(pole) if isinstance(pole, str) else None
        el = []
        if isinstance(v, list):
            el = [x for x in v if isinstance(x, str)]
        elif isinstance(v, dict):
            el = [k for k, x in v.items() if isinstance(k, str) and x is True]
        czesci.append("%s=%s" % (pole, ",".join(sorted(el, key=lambda t: t.encode("utf-8")))))
    return ";".join(czesci)


def koniec_zmiany(war, przed, stara, nowa):
    """Warunek „atrybut_gracza_zmiana”: zwykle wartość inna niż przy wejściu w krok (przed); z „bez_nil” — tylko zmiana
    jednej wartości na inną (nil → 1 przy pierwszym otwarciu planszy mistrza gier to nie rzut)."""
    if isinstance(war, dict) and war.get("bez_nil") is True:
        return stara is not None and nowa is not None and nowa != stara
    return nowa != przed


def przypadki(D):
    """Przypadki wzorcowe: {f, a: [argumenty po D], w: wynik}. None w wyniku → False (jak u innych pakietów)."""
    def nil(v):
        return False if v is None else v
    P = []

    def dodaj(f, a, w):
        P.append({"f": f, "a": a, "w": nil(w)})

    baza = {"studio": False, "user_id": 42, "dla": None, "proba_do": None, "teraz": 1000, "w_probie": False, "koniec": False,
            "pominiety": False, "od_nowa": False, "nowy": True, "poziom": 1, "wygrane": 0}
    for zm in ({}, {"studio": True}, {"proba_do": 1500}, {"proba_do": 900}, {"proba_do": 1500, "w_probie": True},
               {"koniec": True}, {"pominiety": True}, {"poziom": 2}, {"wygrane": 1}, {"poziom": 7, "nowy": False},
               {"wygrane": 3, "nowy": False}, {"poziom": "5"}, {"poziom": None, "wygrane": None},
               {"koniec": True, "od_nowa": True}, {"koniec": True, "od_nowa": True, "studio": True},
               {"koniec": True, "od_nowa": True, "studio": True, "dla": 42},
               {"poziom": 9, "od_nowa": True, "studio": True, "dla": 42},
               {"koniec": True, "od_nowa": True, "studio": True, "dla": 7},
               {"od_nowa": True, "studio": True, "dla": 42, "proba_do": 1500},
               {"pominiety": True, "od_nowa": True, "studio": True, "dla": "42"}):
        info = dict(baza, **zm)
        dodaj("czyUruchomic", [{k: v for k, v in info.items() if v is not None}], czy_uruchomic(D, info))
    dodaj("czyUruchomic", ["x"], czy_uruchomic(D, "x"))
    for wpis in (None, {}, {"krok": "kowal"}, {"krok": "nie_ma"}, {"krok": 5}, {"krok": "mag", "koniec": True}, "x",
                 {"krok": "gotowe"}, {"krok": "jajko", "pominiety": True}, {"krok": "slime", "dary": {"skladniki": True, "x": 1}},
                 {"krok": "mag", "dary": "x"}, {"koniec": True, "dary": {"gemy": True}}):
        dodaj("zProfilu", [wpis], z_profilu(D, wpis))
    for st in ({"krok": "jajko", "koniec": False}, {"krok": "gotowe", "koniec": True},
               {"krok": "kowal", "koniec": False, "dary": {"skladniki": True, "x": False}},
               {"krok": "gotowe", "koniec": True, "pominiety": True, "dary": {}}):
        dodaj("doProfilu", [st], do_profilu(D, st))
    for st in ({"krok": "mag", "koniec": False, "pominiety": False, "dary": {"skladniki": True}},
               {"krok": "gotowe", "koniec": True, "pominiety": False, "dary": {}}, {"krok": "krol", "koniec": False}):
        dodaj("pomin", [st], pomin(D, st))
    for krok, z in (("krol", "brama_otwarta"), ("krol", "wygrana"), ("slime", "wygrana"), ("kowal", "wykucie"),
                    ("kowal", "zaklecie"), ("ulepszenie", "ulepszenie"), ("ulepszenie", "pominiety"), ("mag", "zaklecie"),
                    ("mag", "pominiety"), ("bizuteria", "sakwa"), ("jajko", "wyklucie"), ("zagroda", "plansza"),
                    ("drzewko", "drzewko"), ("drzewko", "plansza"), ("karczmarz", "quest"), ("karczmarz", "rzut"),
                    ("mistrz", "rzut"), ("mistrz", "quest"), ("koniec", "pozegnanie"), ("gotowe", "pozegnanie"),
                    ("nie_ma", "wygrana"), ("slime", None), ("slime", 5)):
        dodaj("nastepny", [krok, z], nastepny(D, krok, z))
    for krok in D["kroki"] + ["nie_ma"]:
        dodaj("numer", [krok], numer(D, krok))
        dodaj("bon", [krok], bon(D, krok))
    for ma in (0, 1, 2, 6, 9, -3, 2.5, None, "4"):
        dodaj("ileDolozyc", [ma], ile_dolozyc(D, ma))
    for napis, nazwa in (("Karol:miecz:rare", "Karol"), ("Karolina:x", "Karol"), ("Karol", "Karol"), ("x", ""),
                         (None, "Karol"), ("Gracz1:jajko_lesne:ognik:0z", "Gracz1")):
        dodaj("czyje", [napis, nazwa], czyje(napis, nazwa))
    war = D["etapy"]["ulepszenie"]["koniec"]
    for napis, nazwa in (("Karol:u1:Strength:F>D:ok:1 rolek:0 rybek", "Karol"), ("Karol:u1:Strength:F>D:pudlo:1 rolek:0 rybek", "Karol"),
                         ("Inny:u1:Strength:F>D:ok:1 rolek:0 rybek", "Karol"), (None, "Karol")):
        dodaj("koniecZAtrybutu", [war, napis, nazwa], koniec_z_atrybutu(war, napis, nazwa))
    dodaj("koniecZAtrybutu", [D["etapy"]["kowal"]["koniec"], "Karol:miecz:rare:las:L4", "Karol"],
          koniec_z_atrybutu(D["etapy"]["kowal"]["koniec"], "Karol:miecz:rare:las:L4", "Karol"))
    for info in ({"gatunek": "lesny_slime", "wynik": "wygrana"}, {"gatunek": "lesny_slime", "wynik": "przegrana"},
                 {"gatunek": "cierniowy_wilk", "wynik": "wygrana"}, "x"):
        dodaj("wygranaSlime", [info], wygrana_slime(D, info))
    pola = D["etapy"]["karczmarz"]["koniec"]["pola"]
    for wpis in ({"sledzone": ["d_walki", "d_jajka"], "odebrane": {"d_drzewko": True, "x": False}},
                 {"sledzone": ["d_jajka", "d_walki"], "odebrane": {"d_drzewko": True}}, {"sledzone": []}, {}, "x", None,
                 {"sledzone": ["d_kostka", 5], "odebrane": []}):
        dodaj("podpisPakietu", [wpis, pola], podpis_pakietu(wpis, pola))
    war = D["etapy"]["mistrz"]["koniec"]
    for przed, stara, nowa in ((None, None, 1), (None, 1, 4), (1, 4, 4), (None, 4, None), (3, 3, 9)):
        dodaj("koniecZmiany", [war, przed, stara, nowa], koniec_zmiany(war, przed, stara, nowa))
    war = D["etapy"]["drzewko"]["koniec"]
    for przed, stara, nowa in ((None, None, "{}"), ("{}", "{}", "{}"), ("{}", "{}", "{a}")):
        dodaj("koniecZmiany", [war, przed, stara, nowa], koniec_zmiany(war, przed, stara, nowa))
    return P
