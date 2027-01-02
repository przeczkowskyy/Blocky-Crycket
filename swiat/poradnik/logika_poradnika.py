# -*- coding: utf-8 -*-
"""Lustro w Pythonie czystej logiki zrodla/LogikaPoradnika.luau (poradnik v3 — film i prowadzenie za rękę, Karol 2.01.2027).

Poradnik to łańcuch kroków (D["kroki"]): krol → slime → kowal → slime2 → jajko → zagroda → drzewko → koniec → gotowe.
Każdy krok opisuje ta sama struktura D["etapy"] (cel, wydatek, dar, warunek końca, rada). Krok zmienia tylko zdarzenie
z tabeli D["przejscia"]; zdarzenie spoza tabeli nic nie zmienia. W profilu gracza leży wpis `pakiety.poradnik = {v, krok,
koniec…}` (Sygnaly/DanePakietu pakietu StanGracza); krok z łańcucha v2, którego już nie ma, zamienia tabela D["dawne"].
Przypadki wzorcowe liczy to lustro; serwer przy starcie i test offline sprawdzają, że LogikaPoradnika.luau daje to samo.

Kto dostaje poradnik (od 15.12.2026, D-280 — poradnik do wydania): każdy nowy gracz. Nie dostaje go: gracz w próbie gry
ze znacznikiem próby (chyba że próba poradnika sama to zezwoli), gracz, który poradnik ukończył albo pominął (SKIP
TUTORIAL był tylko w wersji 1365 — od D-282 poradnik jest obowiązkowy, a wpis „pominiety” zostaje tym graczom), i gracz
bez wpisu poradnika w profilu, który ma już postęp (poziom > D["weteran"]["poziom_maks"] albo wygranych
> D["weteran"]["wygrane_maks"]).
Ciche zabezpieczenie (D-282): czas w kroku (`sek`, w profilu) i limit kroku (D["samo"]) — limit_kroku, czy_samo. „Od nowa” (każde wejście od zera, mimo ukończenia) działa tylko w Studio i tylko dla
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


def _flagi(t):
    """Słownik flag z profilu: tylko klucze-napisy z wartością true."""
    return {k: True for k, v in t.items() if isinstance(k, str) and v is True} if isinstance(t, dict) else {}


def z_profilu(D, wpis):
    """Wpis profilu → stan {krok, koniec, pominiety, dary, sek, samo}. Brak wpisu, śmieci i nieznany krok = pierwszy krok;
    koniec albo pominięcie ⇒ krok „gotowe”. dary i samo: tylko klucze z wartością true (dar dany raz na profil; kroki
    zakończone przez ciche zabezpieczenie, D-282). sek: sekundy czasu w grze w bieżącym kroku (liczba ≥ 0, w dół).
    Krok z poradnika v2, którego w łańcuchu już nie ma → odpowiednik z D["dawne"] (licznik czasu kroku od zera)."""
    kroki = D["kroki"]
    st = {"krok": kroki[0], "koniec": False, "pominiety": False, "dary": {}, "sek": 0, "samo": {}}
    if not isinstance(wpis, dict):
        return st
    st["dary"] = _flagi(wpis.get("dary"))
    st["samo"] = _flagi(wpis.get("samo"))
    s = wpis.get("sek")
    if _liczba(s) and s >= 0:
        st["sek"] = int(math.floor(s))
    if wpis.get("koniec") is True or wpis.get("pominiety") is True:
        st["krok"], st["koniec"], st["sek"] = kroki[-1], True, 0
        st["pominiety"] = wpis.get("pominiety") is True
        return st
    k = wpis.get("krok")
    if isinstance(k, str) and k in kroki:
        st["krok"] = k
    elif isinstance(k, str) and isinstance(D["dawne"].get(k), str):
        st["krok"], st["sek"] = D["dawne"][k], 0
    return st


def do_profilu(D, st):
    s = st.get("sek")
    return {"v": D["wersja"], "krok": st["krok"], "koniec": st["koniec"] is True, "pominiety": st.get("pominiety") is True,
            "dary": {k: True for k, v in (st.get("dary") or {}).items() if v is True},
            "sek": int(math.floor(s)) if _liczba(s) and s >= 0 else 0,
            "samo": {k: True for k, v in (st.get("samo") or {}).items() if v is True}}


def pomin(D, st):
    """Stan „pominiety” (SKIP TUTORIAL z wersji 1365; od D-282 bez przycisku — tylko haczyk prób odtwarza taki profil):
    krok „gotowe”, koniec, pominiety; dary i samo zostają. Ukończony zostaje bez zmian."""
    if not isinstance(st, dict) or st.get("koniec") is True:
        return st
    return {"krok": D["kroki"][-1], "koniec": True, "pominiety": True, "dary": dict(st.get("dary") or {}), "sek": 0,
            "samo": dict(st.get("samo") or {})}


def limit_kroku(D, krok):
    """Ciche zabezpieczenie (D-282): po ilu sekundach czasu w grze krok kończy się sam. Kroki spoza łańcucha (i „gotowe”)
    → 0 (bez limitu)."""
    S = D["samo"]
    if not isinstance(krok, str) or krok not in D["przejscia"]:
        return 0
    v = S["limity"].get(krok)
    return v if _liczba(v) and v > 0 else S["limit_s"]


def czy_samo(D, krok, sek):
    """Czy krok ma się skończyć sam (czas w kroku ≥ limit kroku)."""
    lim = limit_kroku(D, krok)
    return lim > 0 and _liczba(sek) and sek >= lim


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
    """Numer kroku widoczny dla gracza (1…D["widoczne"], tabela D["numery"]); kroki bez numeru → 0."""
    n = D["numery"].get(krok) if isinstance(krok, str) else None
    return n if _liczba(n) else 0


def wydatek(D, krok):
    """Jedyny dozwolony wydatek kroku (D-292, 16.12.2026: pełna cena, bez bonu): {zrodlo, cel} albo None."""
    e = D["etapy"].get(krok) if isinstance(krok, str) else None
    b = e.get("wydatek") if isinstance(e, dict) else None
    return {"zrodlo": b["zrodlo"], "cel": b["cel"]} if isinstance(b, dict) else None


def koniec_z_atrybutu(war, napis, nazwa):
    """Warunek końca „atrybut_kontenera”: atrybut „<gracz>:…” po akcji. → "koniec", "ponow" (akcja bez sukcesu —
    akcja do powtórzenia) albo None (nie ten gracz). war: {sukces?, ponow?} — fragmenty napisu."""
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


def wezly_kupione(war, poziomy, klasowa):
    """Warunek „atrybut_gracza_wezly” (D-297, Karol 17.12.2026): każdy węzeł z war["wezly"] ma poziom >= 1 w poziomy
    ({id: poziom} z atrybutu SkillTree); „klasa” = pierwsza umiejętność klasy gracza (klasowa) — gdy gracz nie ma
    klasy (klasowa None), ten wpis się pomija."""
    if not isinstance(war, dict) or not isinstance(war.get("wezly"), list) or not isinstance(poziomy, dict):
        return False
    for w in war["wezly"]:
        if w == "klasa" and klasowa is None:
            continue
        i = klasowa if w == "klasa" else w
        n = poziomy.get(i) if isinstance(i, str) else None
        if not (_liczba(n) and n >= 1):
            return False
    return True


def trasa_biegu(B, os, skad, dokad):
    """Trasa biegu za królem (v3) w rzucie z góry: punkty [x, z] po punkcie startu. os = [x, z] markera Bramy Leśnej (albo
    nie-lista = prosto). B["osie"]: odcinki [od, do] studów od markera, na których biegnie się osią bramy (między filarami
    i przez bramę z pni, potem przez furtkę płotu na polanie). Na oś schodzi się i z niej zbacza po skosie, a poza tymi
    odcinkami biegnie się prosto."""
    if not isinstance(os, list):
        return [dokad]
    s = 1 if dokad[0] >= skad[0] else -1
    n, P = len(B["osie"]), []
    for i in range(n):
        o = B["osie"][i if s > 0 else n - 1 - i]
        pocz, kon = os[0] + (o[0] if s > 0 else o[1]), os[0] + (o[1] if s > 0 else o[0])
        if (skad[0] - kon) * s < 0 and (dokad[0] - pocz) * s > 0:
            if (skad[0] - pocz) * s < 0:
                P.append([pocz, os[1]])
            else:  # start w środku odcinka: po skosie na oś
                wej = skad[0] + s * abs(skad[1] - os[1])
                if (wej - kon) * s < 0 and (wej - dokad[0]) * s < 0:
                    P.append([wej, os[1]])
            if (dokad[0] - kon) * s > 0:
                P.append([kon, os[1]])
            else:  # cel w środku odcinka: po skosie z osi
                wyj = dokad[0] - s * abs(dokad[1] - os[1])
                if (wyj - (P[-1][0] if P else skad[0])) * s > 0:
                    P.append([wyj, os[1]])
    return P + [dokad]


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
                 {"krok": "slime2", "dary": "x"}, {"koniec": True, "dary": {"gemy": True}},
                 # zapisy z połowy poradnika v2 (13 kroków) → najbliższy krok v3, czas kroku od zera
                 {"v": 3, "krok": "ulepszenie", "sek": 200, "dary": {"rybki": True}}, {"v": 3, "krok": "mag", "sek": 12},
                 {"v": 3, "krok": "bizuteria"}, {"v": 3, "krok": "karczmarz", "dary": {"gemy": True}}, {"v": 3, "krok": "mistrz"},
                 {"krok": "kowal", "sek": 125.7, "samo": {"krol": True, "slime": 1}}, {"krok": "kowal", "sek": -4},
                 {"krok": "kowal", "sek": "9", "samo": "x"}, {"krok": "jajko", "koniec": True, "sek": 40, "samo": {"kowal": True}}):
        dodaj("zProfilu", [wpis], z_profilu(D, wpis))
    for st in ({"krok": "jajko", "koniec": False}, {"krok": "gotowe", "koniec": True},
               {"krok": "kowal", "koniec": False, "dary": {"skladniki": True, "x": False}},
               {"krok": "gotowe", "koniec": True, "pominiety": True, "dary": {}},
               {"krok": "kowal", "koniec": False, "sek": 61.9, "samo": {"slime": True, "x": False}},
               {"krok": "slime2", "koniec": False, "sek": -1}):
        dodaj("doProfilu", [st], do_profilu(D, st))
    for st in ({"krok": "slime2", "koniec": False, "pominiety": False, "dary": {"skladniki": True}},
               {"krok": "gotowe", "koniec": True, "pominiety": False, "dary": {}}, {"krok": "krol", "koniec": False},
               {"krok": "jajko", "koniec": False, "dary": {}, "sek": 70, "samo": {"kowal": True}}):
        dodaj("pomin", [st], pomin(D, st))
    for krok in D["kroki"] + ["nie_ma", None, 5]:
        dodaj("limitKroku", [krok], limit_kroku(D, krok))
    lim = D["samo"]["limit_s"]
    for krok, sek in (("kowal", 0), ("kowal", lim - 1), ("kowal", lim), ("kowal", lim + 500), ("slime", lim),
                      ("slime", D["samo"]["limity"]["slime"]), ("slime2", lim), ("slime2", D["samo"]["limity"]["slime2"]),
                      ("gotowe", 99999), ("nie_ma", 99999), ("kowal", None),
                      ("kowal", "999"), ("koniec", lim)):
        dodaj("czySamo", [krok, sek], czy_samo(D, krok, sek))
    for krok, z in (("krol", "brama_otwarta"), ("krol", "wygrana"), ("slime", "wygrana"), ("kowal", "wykucie"),
                    ("kowal", "zaklecie"), ("kowal", "wygrana"), ("slime2", "wygrana"), ("slime2", "wykucie"),
                    ("jajko", "wyklucie"), ("jajko", "wygrana"), ("zagroda", "plansza"), ("drzewko", "drzewko"),
                    ("drzewko", "plansza"), ("koniec", "pozegnanie"), ("gotowe", "pozegnanie"), ("mag", "zaklecie"),
                    ("nie_ma", "wygrana"), ("slime", None), ("slime", 5)):
        dodaj("nastepny", [krok, z], nastepny(D, krok, z))
    for krok in D["kroki"] + ["nie_ma"]:
        dodaj("numer", [krok], numer(D, krok))
        dodaj("wydatek", [krok], wydatek(D, krok))
    for ma in (0, 1, 2, 6, 9, -3, 2.5, None, "4"):
        dodaj("ileDolozyc", [ma], ile_dolozyc(D, ma))
    for napis, nazwa in (("Karol:miecz:rare", "Karol"), ("Karolina:x", "Karol"), ("Karol", "Karol"), ("x", ""),
                         (None, "Karol"), ("Gracz1:jajko_lesne:ognik:0z", "Gracz1")):
        dodaj("czyje", [napis, nazwa], czyje(napis, nazwa))
    # warunki ogólne (łańcuch v3 ich nie używa, silnik kroków je zna): akcja z pudłem, podpis pakietu, zmiana bez nil
    war = {"sukces": ":ok:", "ponow": ":pudlo:"}
    for napis, nazwa in (("Karol:u1:Strength:F>D:ok:1 rolek:0 rybek", "Karol"), ("Karol:u1:Strength:F>D:pudlo:1 rolek:0 rybek", "Karol"),
                         ("Inny:u1:Strength:F>D:ok:1 rolek:0 rybek", "Karol"), (None, "Karol")):
        dodaj("koniecZAtrybutu", [war, napis, nazwa], koniec_z_atrybutu(war, napis, nazwa))
    dodaj("koniecZAtrybutu", [D["etapy"]["kowal"]["koniec"], "Karol:miecz:rare:las:L4", "Karol"],
          koniec_z_atrybutu(D["etapy"]["kowal"]["koniec"], "Karol:miecz:rare:las:L4", "Karol"))
    for info in ({"gatunek": "lesny_slime", "wynik": "wygrana"}, {"gatunek": "lesny_slime", "wynik": "przegrana"},
                 {"gatunek": "cierniowy_wilk", "wynik": "wygrana"}, "x"):
        dodaj("wygranaSlime", [info], wygrana_slime(D, info))
    pola = ["sledzone", "odebrane"]
    for wpis in ({"sledzone": ["d_walki", "d_jajka"], "odebrane": {"d_drzewko": True, "x": False}},
                 {"sledzone": ["d_jajka", "d_walki"], "odebrane": {"d_drzewko": True}}, {"sledzone": []}, {}, "x", None,
                 {"sledzone": ["d_kostka", 5], "odebrane": []}):
        dodaj("podpisPakietu", [wpis, pola], podpis_pakietu(wpis, pola))
    war = {"bez_nil": True}
    for przed, stara, nowa in ((None, None, 1), (None, 1, 4), (1, 4, 4), (None, 4, None), (3, 3, 9)):
        dodaj("koniecZmiany", [war, przed, stara, nowa], koniec_zmiany(war, przed, stara, nowa))
    war = D["etapy"]["drzewko"]["koniec"]
    for przed, stara, nowa in ((None, None, "{}"), ("{}", "{}", "{}"), ("{}", "{}", "{a}")):
        dodaj("koniecZmiany", [war, przed, stara, nowa], koniec_zmiany(war, przed, stara, nowa))
    for poziomy, klasowa in (({}, "Player_Slash"), ({"Player_Slot1": 1}, "Player_Slash"),
                             ({"Player_Slot1": 1, "Player_Slash": 1}, "Player_Slash"),
                             ({"Player_Slot1": 1, "Player_Dive": 2}, "Player_Slash"),
                             ({"Player_Slot1": 1, "Player_Dive": 2}, "Player_Dive"), ({"Player_Slot1": 1}, None),
                             ({"Player_Slot1": 0, "Player_Fireball": 1}, "Player_Fireball"),
                             ({"Player_Slot1": "1", "Player_Slash": 1}, "Player_Slash"), ({"Player_Slot1": 1}, 5), ("x", "Player_Slash")):
        dodaj("wezlyKupione", [war, poziomy, klasowa], wezly_kupione(war, poziomy, klasowa))
    dodaj("wezlyKupione", ["x", {"Player_Slot1": 1}, None], wezly_kupione("x", {"Player_Slot1": 1}, None))
    # marker bramy w (50, 0): w prawo i w lewo przez bramę, start i cel w środku odcinka, start z boku osi, bez bramy
    B, os = D["bieg"], [50.0, 0.0]
    for skad, dokad in (([43.0, 0.0], [170.0, -5.0]), ([170.0, -5.0], [38.0, -21.0]), ([38.0, -21.0], [170.0, 6.0]),
                        ([170.0, 6.0], [120.0, 20.0]), ([20.0, 4.0], [30.0, -25.0]), ([60.0, 8.0], [170.0, 0.0]),
                        ([60.0, 8.0], [90.0, 3.0]), ([90.0, 3.0], [38.0, -21.0]), ([100.0, 9.0], [44.0, -9.0]),
                        ([104.0, 9.0], [170.0, 0.0])):
        dodaj("trasaBiegu", [B, os, skad, dokad], trasa_biegu(B, os, skad, dokad))
    dodaj("trasaBiegu", [B, False, [0.0, 0.0], [90.0, 3.0]], trasa_biegu(B, False, [0.0, 0.0], [90.0, 3.0]))
    return P
