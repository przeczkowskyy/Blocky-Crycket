#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Lustro w Pythonie czystej logiki kuźni (zrodla/LogikaKuzni.luau) — te same funkcje i ta sama arytmetyka, żeby
przypadki wzorcowe z dane.py i losowe wywołania w testach dawały w obu językach identyczne wyniki (D-214).

D = słownik danych z dane.py (to samo, co trafia do DaneKuzni.luau). „dane” = tabela pakietu „kuznia” w profilu
StanGracza (Sygnaly/DanePakietu):
    { wersja, skladniki = {id: n}, egzemplarze = [ {uid, id, rzadkosc, statystyki, kraina, kiedy, zaklecie?} ],
      zalozone = {slot: uid}, odkryte = {id: True}, wykuc, bezEpika, bezLegendy, nastepny, bilansTokenow = {kraina: n} }
Funkcje zmieniające zwracają NOWĄ tabelę (serwer podmienia swoją po udanym zapisie). Losy podaje serwer (Random):
losy[1] rzadkość, losy[2] przedmiot z puli, losy[2 + i] rzut i-tej statystyki z D["statystyki"], losy[3 + len] dodatkowa,
losy[6 + 2·len] skok na następny szczebel puli (D-283; numeracja od 1 jak w Luau).
"""
import json
import math

NIL = "<nil>"


def kopia(v):
    return json.loads(json.dumps(v))


def _calkowita(v, lo, hi=None):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or v != v or math.isinf(v) or math.floor(v) != v or v < lo:
        return False
    return hi is None or v <= hi


def _liczba(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and v == v and not math.isinf(v)


def zaokr4(v):
    return math.floor(v * 10000 + 0.5) / 10000


def nowe(D):
    # Karol 18.12 (zadanie: statystyki ×10): skalaStatystyk = skala, w której są liczby egzemplarzy (D["skalaStatystyk"])
    return {"wersja": D["wersjaDanych"], "skladniki": {}, "egzemplarze": [], "zalozone": {}, "odkryte": {},
            "wykuc": 0, "bezEpika": 0, "bezLegendy": 0, "nastepny": 1, "bilansTokenow": {},
            "skalaStatystyk": D["skalaStatystyk"]}   # Karol 20.12 (zadanie: D-309 litość Legendary): bezLegendy


def mnoznik_skali(D, v):
    """Karol 18.12 (statystyki ×10): ile razy pomnożyć liczby egzemplarzy zapisu `v` — zapis bez pola skalaStatystyk
    (sprzed skali) = skala 1; zapis w bieżącej skali = 1 (nic się nie mnoży drugi raz)."""
    s = v.get("skalaStatystyk") if isinstance(v, dict) else None
    if not _liczba(s) or s <= 0:
        s = 1
    return D["skalaStatystyk"] / s


def _skaluj(s, v, mn):
    """Liczba statystyki egzemplarza × mnożnik skali (tarcza — ułamek bloku — bez zmian), do całości jak w Luau."""
    if mn == 1 or s == "tarcza":
        return v
    return math.floor(v * mn + 0.5)


def _czysty_egzemplarz(D, e, mn=1):
    if not isinstance(e, dict):
        return None
    uid, pid, r, k = e.get("uid"), e.get("id"), e.get("rzadkosc"), e.get("kraina")
    if not isinstance(uid, str) or len(uid) < 1 or len(uid) > 16:
        return None
    if isinstance(pid, str) and pid not in D["przedmioty"] and isinstance(D.get("zamienniki"), dict):
        pid = D["zamienniki"].get(pid)          # 6.12.2026: dawne id → zamiennik z puli (lustro LogikaKuzni.luau)
    if not isinstance(pid, str) or pid not in D["przedmioty"]:
        return None
    if not isinstance(r, str) or r not in D["rzadkosci"]["kolejnosc"]:
        return None
    if not isinstance(k, str) or k not in D["krainy"]:
        return None
    st = {}
    s0 = e.get("statystyki")
    if isinstance(s0, dict):
        for s in D["statystyki"]:
            v = s0.get(s)
            if _liczba(v) and abs(v) <= 100000:
                st[s] = _skaluj(s, v, mn)
    w = {"uid": uid, "id": pid, "rzadkosc": r, "statystyki": st, "kraina": k,
         "kiedy": e["kiedy"] if _liczba(e.get("kiedy")) else 0}
    z = e.get("zaklecie")
    if isinstance(z, dict) and isinstance(z.get("id"), str) and isinstance(z.get("rzadkosc"), str):
        w["zaklecie"] = {"id": z["id"], "rzadkosc": z["rzadkosc"]}
    # oceny statystyk (D-245, 7.12.2026): tylko znane oceny statystyk, które egzemplarz ma; dod = statystyka dodatkowa
    o0 = e.get("oceny")
    if isinstance(o0, dict):
        oc = {s: o0[s] for s in D["statystyki"]
              if s in st and isinstance(o0.get(s), str) and indeks_oceny(D, o0[s]) is not None}
        if oc:
            w["oceny"] = oc
    d0 = e.get("dod")
    if isinstance(d0, str) and d0 in st and d0 in D["dodatkowa"]["statystyki"]:
        w["dod"] = d0
    # bazy statystyk egzemplarza (Paweł 10.12.2026: statystyki dodatkowe losowane przy wykuciu)
    b0 = e.get("bazy")
    if isinstance(b0, dict):
        bz = {s: _skaluj(s, b0[s], mn) for s in D["statystyki"]
              if s in st and _liczba(b0.get(s)) and b0[s] != 0 and abs(b0[s]) <= 100000}
        if bz:
            w["bazy"] = bz
    rr = e.get("rozrzut")  # rozrzut ciosu wykutej broni (D-269)
    if _liczba(rr) and 0 <= rr <= 0.5:
        w["rozrzut"] = rr
    # dawne ulepszanie mnożnikami (3.12.2026): liczba udanych ulepszeń i łączny mnożnik — tylko poprawne wartości
    u, m = e.get("ulepszen"), e.get("mnoznik")
    if _liczba(u) and u == math.floor(u) and 0 < u <= 1000:
        w["ulepszen"] = u
    if _liczba(m) and 1 < m <= 1000000:
        w["mnoznik"] = m
    return w


def czyste(D, v):
    w = nowe(D)
    if not isinstance(v, dict):
        return w
    s = v.get("skladniki")
    if isinstance(s, dict):
        for S in D["skladniki"]:
            n = s.get(S["id"])
            # D-291 (Karol 16.12.2026, limit 99 sztuk): więcej z dawnego zapisu = przycięte do limitu, nie wyrzucone
            if _calkowita(n, 1):
                w["skladniki"][S["id"]] = min(n, D["skladnikMaks"])
    uidy = {}
    mn = mnoznik_skali(D, v)
    lista = v.get("egzemplarze")
    if isinstance(lista, list):
        for e in lista:
            c = _czysty_egzemplarz(D, e, mn)
            if c is not None and c["uid"] not in uidy and len(w["egzemplarze"]) < D["egzemplarzeMaks"]:
                uidy[c["uid"]] = c
                w["egzemplarze"].append(c)
    z = v.get("zalozone")
    if isinstance(z, dict):
        for slot in D["sloty"]:
            uid = z.get(slot)
            e = uidy.get(uid) if isinstance(uid, str) else None
            if e is not None and D["przedmioty"][e["id"]]["slot"] == slot:
                w["zalozone"][slot] = uid
    o = v.get("odkryte")
    if isinstance(o, dict):
        for pid, x in o.items():
            if isinstance(pid, str) and pid in D["przedmioty"] and x is True:
                w["odkryte"][pid] = True
    for pole in ("wykuc", "bezEpika", "bezLegendy"):   # Karol 20.12 (zadanie: D-309 litość Legendary): + bezLegendy
        if _calkowita(v.get(pole), 0, 1000000000):
            w[pole] = v[pole]
    if _calkowita(v.get("nastepny"), 1, 1000000000):
        w["nastepny"] = v["nastepny"]
    b = v.get("bilansTokenow")
    if isinstance(b, dict):
        for k in D["kolejnoscKrain"]:
            n = b.get(k)
            if _calkowita(n, -1000000) and n <= 1000000 and n != 0:
                w["bilansTokenow"][k] = n
    return w


# ------------------------------------------------------------------------------------------------ łup i składniki
def lup_skladnikow(D, gatunek, wynik, los):
    if wynik != "wygrana" or not isinstance(gatunek, str):
        return None, 0
    sid = D["gatunki"].get(gatunek)
    if sid is None:
        return None, 0
    G = D["lup"][D["skladnikPoId"][sid]["ranga"]]
    # Paweł 5.12.2026: losowa liczba sztuk z przedziału min–max (równe szanse); bez przedziału — dawny wzór
    if _liczba(G.get("min")) and _liczba(G.get("max")) and G["max"] >= G["min"]:
        return sid, min(G["max"], G["min"] + math.floor(los * (G["max"] - G["min"] + 1)))
    ile = G["sztuk"] + (1 if los < G["szansaDrugiej"] else 0)
    return sid, ile


def dodaj_skladniki(D, dane, wsad):
    w = kopia(dane)
    for S in D["skladniki"]:
        n = wsad.get(S["id"]) if isinstance(wsad, dict) else None
        if _calkowita(n, 1):
            w["skladniki"][S["id"]] = min(D["skladnikMaks"], w["skladniki"].get(S["id"], 0) + n)
    return w


def tokeny_dostepne(D, atrybuty, dane):
    w = {}
    for k in D["kolejnoscKrain"]:
        a = atrybuty.get(k) if isinstance(atrybuty, dict) else None
        a = math.floor(a) if _liczba(a) else 0
        w[k] = max(0, a + dane["bilansTokenow"].get(k, 0))
    return w


# ------------------------------------------------------------------------------------------------ wsad i szczęście
def sprawdz_wsad(D, wsad):
    G = D["granice"]
    if not isinstance(wsad, dict):
        return False, "zly_wsad", 0
    kluczy, razem = 0, 0
    for k, n in wsad.items():
        kluczy += 1
        if kluczy > 32:
            return False, "zly_wsad", 0
        if not isinstance(k, str) or k not in D["skladnikPoId"]:
            return False, "nieznany_skladnik", 0
        if isinstance(n, bool) or not isinstance(n, (int, float)) or n != n or (not math.isinf(n) and math.floor(n) != n) or n < 1:
            return False, "zla_liczba", 0
        if n > G["stos"]:
            return False, "za_duzy_stos", 0
        razem += n
    if razem < G["min"]:
        return False, "za_malo", razem
    if razem > G["max"]:
        return False, "za_duzo", razem
    if kluczy > G["sloty"]:
        return False, "za_duzo_slotow", razem
    return True, "ok", razem


# D-283 (Karol 15.12.2026): składniki nie dają szczęścia. Najlepszy składnik wsadu (dalsza kraina, potem dalsza
# pozycja w krainie: zwykłe potwory po kolei stref, rzadki, Strażnik) wskazuje KRAINĘ wykucia i SZCZEBEL w puli tej
# krainy; więcej sztuk we wsadzie (także słabszych) daje szansę na następny szczebel. Szanse rzadkości są stałe
# (D["szanse"]["stale"]), podnosi je premia z drzewka gracza i — od D-323 (Paweł 22.12.2026) — rzadkie składniki
# i składniki Strażnika z krainy wykucia (premia_skladnikow; tylko Legendary).
def najlepszy_skladnik(D, wsad):
    best = None
    for S in D["skladniki"]:
        n = wsad.get(S["id"]) if isinstance(wsad, dict) else None
        if _liczba(n) and n >= 1:
            if best is None or D["krainy"][S["kraina"]]["nr"] > D["krainy"][best["kraina"]]["nr"] or (
                    S["kraina"] == best["kraina"] and S["pozycja"] > best["pozycja"]):
                best = S
    return best


def kraina_wykucia(D, kraina, wsad):
    """Kraina wykucia = kraina najlepszego składnika (token i koszt tej krainy). Podana kraina musi się z nią zgadzać."""
    if kraina is not None and (not isinstance(kraina, str) or kraina not in D["krainy"]):
        return None
    S = najlepszy_skladnik(D, wsad)
    if S is None:
        return None
    if kraina is not None and kraina != S["kraina"]:
        return None
    return S["kraina"]


def szanse_stale(D, premia):
    """Stałe szanse rzadkości (procenty) + premia z drzewka: {rzadkość: punkty procentowe} (najwyżej
    D.szanse.drzewko.maks na rzadkość), zabrane z pierwszej rzadkości (Common). Bez premii — sama tabela."""
    T = D["szanse"]["stale"]
    K = D["rzadkosci"]["kolejnosc"]
    w = {r: T.get(r, 0) for r in K}
    if isinstance(premia, dict):
        maks = D["szanse"]["drzewko"]["maks"]
        dodane = 0
        for r in K[1:]:
            p = premia.get(r)
            if _liczba(p) and p > 0:
                p = min(p, maks)
                w[r] = w[r] + p
                dodane = dodane + p
        w[K[0]] = max(0, w[K[0]] - dodane)
    suma = 0
    for r in K:
        suma = suma + w[r]
    return {r: w[r] * 100 / suma for r in K}


def premia_skladnikow(D, kraina, wsad):
    """D-323: punkty procentowe Legendary za lepsze składniki — D.szanse.skladniki.naSztuke[ranga] za sztukę, tylko
    składniki z krainy wykucia, razem najwyżej maks."""
    P = D["szanse"].get("skladniki")
    if P is None or not isinstance(wsad, dict):
        return 0
    suma = 0
    for S in D["skladniki"]:
        n = wsad.get(S["id"])
        if S["kraina"] == kraina and _liczba(n) and n >= 1:
            suma = suma + n * P["naSztuke"].get(S["ranga"], 0)
    return min(suma, P["maks"])


def premia_ilosci(D, wsad):
    """Paweł 23.12.2026: punkty procentowe za każdą sztukę wsadu ponad D.szanse.ilosc.od — {rzadkość: punkty} albo None."""
    P = D["szanse"].get("ilosc")
    if P is None or not isinstance(wsad, dict):
        return None
    razem = 0
    for S in D["skladniki"]:
        n = wsad.get(S["id"])
        if _liczba(n) and n >= 1:
            razem = razem + n
    ponad = razem - P["od"]
    if ponad <= 0:
        return None
    return {r: ponad * v for r, v in P["naSztuke"].items()}


def premia_razem(D, premia, kraina, wsad):
    """Premia z drzewka + premia za liczbę i rangę składników: {rzadkość: punkty} albo None, gdy wszystkich brak."""
    pkt = premia_skladnikow(D, kraina, wsad)
    il = premia_ilosci(D, wsad)
    if pkt <= 0 and il is None:
        return premia
    w = dict(premia) if isinstance(premia, dict) else {}

    def dodaj(r, ile):
        p = w.get(r)
        w[r] = (p if _liczba(p) and p > 0 else 0) + ile
    if pkt > 0:
        dodaj(D["szanse"]["skladniki"]["rzadkosc"], pkt)
    for r in D["rzadkosci"]["kolejnosc"]:
        if il is not None and r in il:
            dodaj(r, il[r])
    return w


def premia_legendary(D, kraina, wsad):
    """Ile punktów Legendary daje sam wsad (ranga + liczba składników) — napis „LEGENDARY +x%!” w oknie."""
    il = premia_ilosci(D, wsad)
    return premia_skladnikow(D, kraina, wsad) + (il.get(D["szanse"]["skladniki"]["rzadkosc"], 0) if il else 0)


def szansa_wyzej(D, razem):
    """Szansa (procent) na następny szczebel puli: za każdą sztukę ponad odSztuk + naSztuke, najwyżej maks."""
    W = D["drabina"]["wyzej"]
    return max(0, min(W["maks"], (razem - W["odSztuk"]) * W["naSztuke"]))


def ranga(D, r):
    return D["rzadkosci"]["kolejnosc"].index(r) + 1


def gwarancja(D, dane):
    O = D["ochrona"]
    if dane["wykuc"] == 0 and O["pierwszeWykucie"] is not None:
        return O["pierwszeWykucie"]
    if dane["bezEpika"] >= O["bezEpikaMaks"]:
        return O["gwarancjaPoLimicie"]
    return None


def szanse_z_gwarancja(D, s, gw):
    w = dict(s)
    if gw is None:
        return w
    przed = 0
    for r in D["rzadkosci"]["kolejnosc"]:
        if r == gw:
            w[r] = s[r] + przed
            break
        przed = przed + s[r]
        w[r] = 0
    return w


# Karol 20.12 (zadanie: D-309 litość Legendary): UKRYTA litość — tylko rzut serwera (plan), okno pokazuje bazę.
def litosc(D, dane):
    """Punkty procentowe litości dla najbliższego wykucia: wykucie nr i = bezLegendy + 1 od ostatniego Legendary albo
    Unique; max(0, i − od) × naWykucie. Brak litości w danych albo licznika w zapisie = 0."""
    Li = D["ochrona"].get("litosc")
    if Li is None or not isinstance(dane, dict):
        return 0
    n = dane.get("bezLegendy")
    if not _liczba(n):
        n = 0
    return max(0, n + 1 - Li["od"]) * Li["naWykucie"]


def szanse_z_litoscia(D, s, punkty):
    """Szanse + punkty litości dla rzadkości litości, zabrane po kolei z listy zabiera (Common, potem Rare, Epic);
    gdy niższe rzadkości się skończą, litość rośnie tylko o to, co zabrano."""
    w = dict(s)
    Li = D["ochrona"].get("litosc")
    if Li is None or not _liczba(punkty) or punkty <= 0:
        return w
    zostalo = punkty
    for r in Li["zabiera"]:
        z = min(w.get(r, 0), zostalo)
        w[r] = w.get(r, 0) - z
        zostalo = zostalo - z
    w[Li["rzadkosc"]] = w[Li["rzadkosc"]] + (punkty - zostalo)
    return w


def losuj_rzadkosc(D, szanse, los):
    x = los * 100
    acc = 0
    ostatnia = None
    for r in D["rzadkosci"]["kolejnosc"]:
        p = szanse.get(r, 0)
        if p > 0:
            ostatnia = r
            acc = acc + p
            if x < acc:
                return r
    return ostatnia or D["rzadkosci"]["kolejnosc"][0]


def pula(D, klasa, slot, kraina):
    K = D["pule"].get(klasa)
    S = K and K.get(slot)
    return list(S.get(kraina, [])) if S else []


STOPIEN_KOLEJ = {"zwykly": 1, "rzadki": 2, "epicki": 3, "legendary": 4, "unique": 5}   # D-285: + rzadki (Rare)


def drabina(D, p, grupa):
    """Szczeble puli `p` dla grupy stopni (D-283): przedmioty o stopniu z `grupa` (None = wszystkie), od najsłabszego
    (poziom, stopień, kolejność w puli); przedmioty o tym samym poziomie i stopniu (np. trzy sety Bagna L11) to jeden
    szczebel — wybór między nimi losowy."""
    lista = []
    for i in range(len(p)):
        P = D["przedmioty"][p[i]]
        if grupa is None or P["stopien"] in grupa:
            lista.append((P["poziom"], STOPIEN_KOLEJ.get(P["stopien"], 9), i, p[i]))
    lista.sort()
    w = []
    for poz, st, _i, pid in lista:
        if w and w[-1]["poziom"] == poz and w[-1]["stopien"] == st:
            w[-1]["przedmioty"].append(pid)
        else:
            w.append({"poziom": poz, "stopien": st, "przedmioty": [pid]})
    return [s["przedmioty"] for s in w]


def szczebel(D, n, pozycja):
    """Pozycja składnika w krainie (1 … D.pozycji) → szczebel 1 … n: równo po drabinie, w dół (najwyższy szczebel
    tylko z najlepszego składnika — Strażnika — albo ze skoku „więcej sztuk”)."""
    P = D["pozycji"]
    if n <= 1 or P <= 1:
        return 1
    return min(n, 1 + math.floor((pozycja - 1) * (n - 1) / (P - 1)))


def cel_w_puli(D, p, r, pozycja, razem, poziom):
    """Gdzie w puli `p` celuje wsad przy rzadkości `r` (Q166 b / D-230: stopnie wg rzadkości; D-283: szczebel ze
    składnika, poziom gracza jako górna granica). Grupy stopni D.stopnieRzadkosci[r] próbowane po kolei — wygrywa
    pierwsza z szczeblem, który gracz już założy (poziom przedmiotu ≤ poziom gracza); gdy żadna — najniższy szczebel
    pierwszej niepustej grupy; gdy wszystkie puste — cała pula. → {drabina, szczebel, nastepny?, szansaWyzej}."""
    lim = D["drabina"]["limitPoziomu"] and not (r == "unique" and D["drabina"]["uniqueBezLimitu"])
    pierwsza = None
    for grupa in D["stopnieRzadkosci"].get(r, []):
        dr = drabina(D, p, grupa)
        if dr:
            if pierwsza is None:
                pierwsza = dr
            dozw = len(dr)
            if lim:
                dozw = 0
                for s in dr:
                    if D["przedmioty"][s[0]]["poziom"] <= poziom:
                        dozw = dozw + 1
            if dozw > 0:
                return _cel(D, dr, dozw, pozycja, razem)
    if pierwsza is None:
        pierwsza = drabina(D, p, None)
    return _cel(D, pierwsza, 1, pozycja, razem)


def _cel(D, dr, dozw, pozycja, razem):
    s = szczebel(D, len(dr), pozycja)
    w = {"drabina": dr, "szczebel": min(s, dozw), "szansaWyzej": 0}
    if s + 1 <= dozw:
        w["nastepny"] = s + 1
        w["szansaWyzej"] = szansa_wyzej(D, razem)
    return w


def podglad(D, klasa, slot, kraina, wsad, poziom):
    """Okno (D-283): co wskazuje wsad przy rzucie Common — przedmiot szczebla (pierwszy z szczebla i ile ich tam jest),
    następny przedmiot i szansa na niego (procent). None, gdy wsad, kraina albo pula nie pasują."""
    ok, _powod, razem = sprawdz_wsad(D, wsad)
    if not ok:
        return None
    k = kraina_wykucia(D, kraina, wsad)
    p = pula(D, klasa, slot, k) if k is not None else []
    if not p:
        return None
    S = najlepszy_skladnik(D, wsad)
    c = cel_w_puli(D, p, D["rzadkosci"]["kolejnosc"][0], S["pozycja"], razem, poziom)
    sz = c["drabina"][c["szczebel"] - 1]
    w = {"kraina": k, "skladnik": S["id"], "pozycja": S["pozycja"], "przedmiot": sz[0], "ile": len(sz),
         "szczebel": c["szczebel"], "szczebli": len(c["drabina"]), "szansaWyzej": c["szansaWyzej"]}
    if c.get("nastepny") is not None:
        w["nastepny"] = c["drabina"][c["nastepny"] - 1][0]
    return w


# ------------------------------------------------------------------------------------------------ oceny statystyk
# D-245 (Paweł 7.12.2026): każda statystyka egzemplarza ma ocenę z D["oceny"]["kolejnosc"] (F … SSS); wartość
# = baza przedmiotu × mnożnik rzadkości × mnożnik oceny. Lustro LogikaKuzni.luau — ta sama kolejność działań.
def indeks_oceny(D, o):
    K = D["oceny"]["kolejnosc"]
    for i in range(len(K)):
        if K[i] == o:
            return i + 1
    return None


def baza_stat(D, pid, s, bazy=None):
    if bazy is not None:
        return bazy.get(s)
    return D["przedmioty"][pid]["baza"].get(s)


def wartosc_oceny(D, pid, r, kraina, s, o, dod, bazy=None):
    R = D["rzadkosci"][r]
    G = D["oceny"]["mnoznik"][o]
    naj = D["rzut"]["najmniej"]
    v = 0
    b = baza_stat(D, pid, s, bazy)
    if b is not None and b != 0:
        if s == "tarcza":
            pp = b * 100
            v = max(naj, math.floor(pp * R["mnoznik"] * G + 0.5)) / 100
        else:
            v = max(naj, math.floor(b * R["mnoznik"] * G + 0.5))
    if dod:
        v = v + max(naj, math.floor(D["dodatkowa"]["wartosc"][kraina] * R["mnoznikDodatkowej"] * G + 0.5))
    return v


def ocena_z_losu(D, los):
    K = D["oceny"]["kolejnosc"]
    W = D["oceny"]["wagiWykucia"]
    suma = 0
    for o in K:
        suma = suma + W[o]
    x = los * suma
    dotad = 0
    for o in K:
        dotad = dotad + W[o]
        if x < dotad:
            return o
    return K[-1]


def _jest_dodatkowa(D, e, s):
    if e.get("dod") is not None:
        return e["dod"] == s
    b = baza_stat(D, e["id"], s, e.get("bazy"))
    return b is None or b == 0


def ocena_statystyki(D, e, s):
    """Ocena zapisana albo — u egzemplarzy sprzed ocen — najwyższa, której wartość nie przekracza wartości egzemplarza."""
    o = (e.get("oceny") or {}).get(s)
    if o is not None:
        return o
    K = D["oceny"]["kolejnosc"]
    v = e["statystyki"][s]
    dod = _jest_dodatkowa(D, e, s)
    w = K[0]
    for o in K[1:]:
        if wartosc_oceny(D, e["id"], e["rzadkosc"], e["kraina"], s, o, dod, e.get("bazy")) <= v:
            w = o
    return w


def oceny_egzemplarza(D, e):
    return {s: ocena_statystyki(D, e, s) for s in D["statystyki"] if e["statystyki"].get(s) is not None}


def rzut_statystyk(D, pid, r, kraina, losy):
    """Statystyki nowego egzemplarza → {statystyki, oceny, dod?}: ocena każdej statystyki z losu, wartość z oceny."""
    P = D["przedmioty"][pid]
    R = D["rzadkosci"][r]
    w, oc = {}, {}
    n = len(D["statystyki"])
    lista = D["dodatkowa"]["statystyki"]
    dod = None
    if R["dodatkowe"] > 0:
        dod = lista[min(len(lista), math.floor(losy[3 + n - 1] * len(lista)) + 1) - 1]
    # Paweł 10.12.2026: KTÓRE statystyki dodatkowe da przedmiot, losuje się przy wykuciu (bazy ze wzoru, bez powtórzeń)
    bazy = None
    if D["oceny"].get("losoweStatystyki"):
        bazy, wartosci = {}, []
        for s in D["statystyki"]:
            b = P["baza"].get(s)
            if b is not None and b != 0:
                if s in lista:
                    wartosci.append(b)
                else:
                    bazy[s] = b
        wolne = [s for s in lista if s != dod]  # bez powtórzeń, także ze statystyką dodatkową (Paweł 10.12.2026)
        for j in range(1, len(wartosci) + 1):
            if not wolne:
                bazy[dod] = bazy.get(dod, 0) + wartosci[j - 1]  # wzór z kompletem statystyk: nadmiar do dodatkowej
                continue
            x = losy[4 + n + j - 1] if 4 + n + j - 1 < len(losy) else 0  # brak losu = 0 (jak w Luau)
            k = min(len(wolne), math.floor(x * len(wolne)) + 1)
            bazy[wolne[k - 1]] = wartosci[j - 1]
            del wolne[k - 1]
    # D-269: własny rozrzut ciosu wykutej broni (losy[5 + 2n])
    rozrzut = None
    RB = D["oceny"].get("rozrzutBroni")
    if RB is not None and P["slot"] == "Weapon":
        ix = 5 + 2 * n - 1
        x = losy[ix] if ix < len(losy) else 0
        rozrzut = math.floor((RB["min"] + (RB["max"] - RB["min"]) * x) * 100 + 0.5) / 100
    for i in range(1, n + 1):
        s = D["statystyki"][i - 1]
        b = baza_stat(D, pid, s, bazy)
        ma = b is not None and b != 0
        if ma or s == dod:
            ix = 2 + i - 1 if ma else 4 + n - 1
            o = ocena_z_losu(D, losy[ix] if ix < len(losy) else 0)
            oc[s] = o
            w[s] = wartosc_oceny(D, pid, r, kraina, s, o, s == dod, bazy)
    wynik = {"statystyki": w, "oceny": oc}
    if dod is not None:
        wynik["dod"] = dod
    if bazy is not None:
        wynik["bazy"] = bazy
    if rozrzut is not None:
        wynik["rozrzut"] = rozrzut
    return wynik


# ------------------------------------------------------------------------------------------------ wykucie
def ocena(D, dane, kraina, wsad, premia=None):
    ok, powod, razem = sprawdz_wsad(D, wsad)
    if not ok:
        return False, powod
    k = kraina_wykucia(D, kraina, wsad)
    if k is None:
        return False, "zla_kraina"
    S = najlepszy_skladnik(D, wsad)
    gw = gwarancja(D, dane)
    w = {"kraina": k, "skladnik": S["id"], "pozycja": S["pozycja"], "razem": razem,
         "szansaWyzej": szansa_wyzej(D, razem), "koszt": D["koszty"]["wykucie"][k],
         "premiaSkladnikow": premia_skladnikow(D, k, wsad), "premiaLegendary": premia_legendary(D, k, wsad),
         "szanse": szanse_z_gwarancja(D, szanse_stale(D, premia_razem(D, premia, k, wsad)), gw)}
    if gw is not None:
        w["gwarancja"] = gw
    return True, w


def plan(D, dane, klasa, kraina, slot, wsad, tokeny, poziom=1, premia=None):
    if not isinstance(klasa, str) or klasa not in D["pule"]:
        return False, "zla_klasa"
    ok, o = ocena(D, dane, kraina, wsad, premia)
    if not ok:
        return False, o
    if not isinstance(slot, str) or slot not in D["sloty"]:
        return False, "zly_slot"
    for S in D["skladniki"]:
        n = wsad.get(S["id"])
        if n is not None and n > dane["skladniki"].get(S["id"], 0):
            return False, "brak_skladnikow"
    k = o["kraina"]
    if tokeny.get(k, 0) < D["granice"]["tokenNaWykucie"]:
        return False, "brak_tokenu"
    p = pula(D, klasa, slot, k)
    if len(p) == 0:
        return False, "pusta_pula"
    if len(dane["egzemplarze"]) >= D["egzemplarzeMaks"]:
        return False, "pelno"
    o["slot"] = slot
    o["pula"] = p
    o["poziom"] = poziom if _liczba(poziom) else 1
    # Karol 20.12 (zadanie: D-309 litość Legendary): rzut idzie z ukrytą litością (ocena — okno — zostaje przy bazie);
    # gwarancja ochrony nakłada się po litości
    lit = litosc(D, dane)
    if lit > 0:
        o["szanse"] = szanse_z_gwarancja(D, szanse_z_litoscia(D, szanse_stale(D, premia_razem(D, premia, k, wsad)), lit), o.get("gwarancja"))
    return True, o


def wykonaj(D, dane, pl, wsad, losy, kiedy):
    w = kopia(dane)
    for S in D["skladniki"]:
        n = wsad.get(S["id"])
        if n is not None:
            zost = w["skladniki"].get(S["id"], 0) - n
            if zost > 0:
                w["skladniki"][S["id"]] = zost
            else:
                w["skladniki"].pop(S["id"], None)
    k = pl["kraina"]
    b = w["bilansTokenow"].get(k, 0) - D["granice"]["tokenNaWykucie"]
    if b != 0:
        w["bilansTokenow"][k] = b
    else:
        w["bilansTokenow"].pop(k, None)
    r = losuj_rzadkosc(D, pl["szanse"], losy[0])
    # D-283: szczebel ze składnika, skok na następny szczebel (los 6 + 2n; brak losu = bez skoku), przedmiot z szczebla
    c = cel_w_puli(D, pl["pula"], r, pl["pozycja"], pl["razem"], pl["poziom"])
    ix = 5 + 2 * len(D["statystyki"])
    s = c["szczebel"]
    if c.get("nastepny") is not None and ix < len(losy) and losy[ix] * 100 < c["szansaWyzej"]:
        s = c["nastepny"]
    p = c["drabina"][s - 1]
    pid = p[min(len(p), math.floor(losy[1] * len(p)) + 1) - 1]
    rz = rzut_statystyk(D, pid, r, k, losy)
    e = {"uid": "K%d" % w["nastepny"], "id": pid, "rzadkosc": r, "statystyki": rz["statystyki"],
         "oceny": rz["oceny"], "kraina": k, "kiedy": kiedy}
    if rz.get("dod") is not None:
        e["dod"] = rz["dod"]
    if rz.get("bazy") is not None:
        e["bazy"] = rz["bazy"]
    if rz.get("rozrzut") is not None:
        e["rozrzut"] = rz["rozrzut"]
    w["nastepny"] += 1
    w["egzemplarze"].append(e)
    nowy = not w["odkryte"].get(pid, False)
    w["odkryte"][pid] = True
    w["wykuc"] += 1
    if ranga(D, r) >= ranga(D, D["ochrona"]["gwarancjaPoLimicie"]):
        w["bezEpika"] = 0
    else:
        w["bezEpika"] += 1
    # Karol 20.12 (zadanie: D-309 litość Legendary): licznik litości zeruje Legendary albo Unique
    Li = D["ochrona"].get("litosc")
    if Li is not None:
        if ranga(D, r) >= ranga(D, Li["rzadkosc"]):
            w["bezLegendy"] = 0
        else:
            w["bezLegendy"] = w.get("bezLegendy", 0) + 1
    return w, e, nowy


# ------------------------------------------------------------------------------------------------ zakładanie i walka
def egzemplarz(dane, uid):
    for e in dane["egzemplarze"]:
        if e["uid"] == uid:
            return e
    return None


def zaloz(D, dane, klasa, poziom, uid):
    if not isinstance(uid, str):
        return False, "nie_masz"
    e = egzemplarz(dane, uid)
    if e is None:
        return False, "nie_masz"
    P = D["przedmioty"][e["id"]]
    if P["klasa"] != klasa:
        return False, "zla_klasa"
    # Paweł 8.12 (pytanie 189, pkt 8; D-255): bez wymogu poziomu — każdy przedmiot swojej klasy da się założyć
    w = kopia(dane)
    w["zalozone"][P["slot"]] = uid
    return True, w


def zdejmij(D, dane, cel):
    w = kopia(dane)
    bylo = False
    for slot in D["sloty"]:
        uid = w["zalozone"].get(slot)
        if uid is not None and (uid == cel or slot == cel):
            del w["zalozone"][slot]
            bylo = True
    if not bylo:
        return False, "nie_zalozony"
    return True, w


BOJOWE = ("bron", "pancerz")


def mod(D, dane, klasa, kowal_sloty, kowal_bez_tarczy, blok):
    suma = {}
    for slot in D["sloty"]:
        uid = dane["zalozone"].get(slot)
        e = egzemplarz(dane, uid) if uid is not None else None
        P = D["przedmioty"].get(e["id"]) if e is not None else None
        if P is not None and P["klasa"] == klasa and P["slot"] == slot:
            ks = kowal_sloty.get(slot) or {}
            for s in D["statystyki"]:
                v = e["statystyki"].get(s)
                if v is not None:
                    suma[s] = suma.get(s, 0) + v
                v = ks.get(s)
                if v is not None:
                    suma[s] = suma.get(s, 0) - v
            if slot == "OffHand" and kowal_bez_tarczy:
                suma["tarcza"] = suma.get("tarcza", 0) + blok
    w, st, jest = {}, {}, False
    for s in D["statystyki"]:
        v = suma.get(s, 0)
        if s == "tarcza":
            v = zaokr4(v)
            if v != 0:
                w[s] = v
        elif s in BOJOWE:
            if v != 0:
                w[s] = v
        elif v != 0:
            st[s] = v
            jest = True
    if jest:
        w["statystyki"] = st
    # zaklęcie założonej broni-egzemplarza (enchanter, etap 2) → pole `zaklecie` wpisu (silnik: bron.zaklecie)
    E = D["enchanter"]
    for slot in E["sloty"]:
        uid = dane["zalozone"].get(slot)
        e = egzemplarz(dane, uid) if uid is not None else None
        P = D["przedmioty"].get(e["id"]) if e is not None else None
        z = e.get("zaklecie") if e is not None else None
        if "zaklecie" not in w and P is not None and P["klasa"] == klasa and P["slot"] == slot and z is not None \
                and z["id"] in E["pula"]:
            w["zaklecie"] = z["id"]
    # D-269: ocena obrażeń założonej broni mnoży cały cios, broń ma własny rozrzut (lustro LogikaKuzni.luau)
    uid = dane["zalozone"].get("Weapon")
    e = egzemplarz(dane, uid) if uid is not None else None
    P = D["przedmioty"].get(e["id"]) if e is not None else None
    if P is not None and P["klasa"] == klasa and P["slot"] == "Weapon":
        MC = D["oceny"].get("mnoznikCiosu")
        if MC is not None and e["statystyki"].get("bron") is not None:
            m = MC.get(ocena_statystyki(D, e, "bron"))
            if m is not None and m != 1:
                w["mnoznik_broni"] = m
        if e.get("rozrzut") is not None:
            w["rozrzut_broni"] = e["rozrzut"]
    return w


# ------------------------------------------------------------------------------------------------ enchanter
def plan_zaklecia(D, dane, uid):
    """Czy egzemplarz `uid` gracza można zakląć: istnieje, jest bronią (D.enchanter.sloty). Koszt według krainy
    egzemplarza (D.koszty.zaklecie)."""
    if not isinstance(uid, str):
        return False, "nie_masz"
    e = egzemplarz(dane, uid)
    if e is None:
        return False, "nie_masz"
    if D["przedmioty"][e["id"]]["slot"] not in D["enchanter"]["sloty"]:
        return False, "tylko_bron"
    w = {"uid": uid, "kraina": e["kraina"], "koszt": D["koszty"]["zaklecie"][e["kraina"]]}
    if e.get("zaklecie") is not None:
        w["poprzednie"] = kopia(e["zaklecie"])
    return True, w


def losuj_zaklecie(D, losy):
    """losy[1] rzadkość ze stałej tabeli D.enchanter.szanse, losy[2] zaklęcie z puli (zaklęcia znane silnikowi)."""
    E = D["enchanter"]
    r = losuj_rzadkosc(D, E["szanse"], losy[0])
    p = E["pula"]
    return {"id": p[min(len(p), math.floor(losy[1] * len(p)) + 1) - 1], "rzadkosc": r}


def zaklnij(D, dane, uid, losy):
    """Nowe zaklęcie egzemplarza `uid` (zastępuje poprzednie) → nowe dane, zaklęcie, poprzednie | nil."""
    w = kopia(dane)
    z = losuj_zaklecie(D, losy)
    poprzednie = None
    for e in w["egzemplarze"]:
        if e["uid"] == uid:
            poprzednie = e.get("zaklecie")
            e["zaklecie"] = dict(z)
            return w, z, poprzednie
    return w, None, None


def szansa_zaklecia(D, r):
    """Rzadkość zaklęcia → szansa zadziałania przy trafieniu (projekt; silnik dziś liczy stałą szansę zaklęcia)."""
    return D["enchanter"]["szansaZadzialania"].get(r, 0) if isinstance(r, str) else 0


def koszt_rolki(D, e, podstawowa=False):
    """Cena jednej rolki koła dla egzemplarza `e`: kraina × rzadkość (Karol 1.01.2027: „im większe rarity w upgraderze,
    tym droższe”). podstawowa=True (poradnik) → sama cena krainy."""
    G = D["oceny"]
    return G["kosztRolki"][e["kraina"]] * (1 if podstawowa is True else G["mnoznikRolki"][e["rzadkosc"]])


def plan_ulepszenia(D, dane, uid, stat, cel, podstawowa=False):
    """Czy statystykę `stat` egzemplarza `uid` można podnieść do oceny `cel` → (True, plan) | (False, powód).
    Losowanie idzie od oceny startowej (D.oceny.start: „F” albo „obecna”) po jednym stopniu; każda rolka kosztuje
    koszt_rolki(kraina, rzadkość) Rybek, pierwsze pudło kończy próbę bez zmian. plan = {uid, stat, cel, obecna, kroki, szanse,
    szansa (łączna), kosztRolki, kosztMaks, teraz, potem}."""
    G = D["oceny"]
    if not isinstance(uid, str):
        return False, "nie_masz"
    e = egzemplarz(dane, uid)
    if e is None:
        return False, "nie_masz"
    if not isinstance(stat, str) or e["statystyki"].get(stat) is None:
        return False, "zla_statystyka"
    ic = indeks_oceny(D, cel) if isinstance(cel, str) else None
    if ic is None:
        return False, "zla_ocena"
    obecna = ocena_statystyki(D, e, stat)
    io = indeks_oceny(D, obecna)
    if io >= len(G["kolejnosc"]):
        return False, "ocena_maks"
    if ic <= io:
        return False, "ocena_nie_wyzsza"
    i0 = io if G["start"] == "obecna" else indeks_oceny(D, G["start"])
    kroki, szanse = [], []
    laczna = 1
    for i in range(i0, ic):
        o = G["kolejnosc"][i - 1]
        kroki.append(o)
        szanse.append(G["szansaAwansu"][o])
        laczna = laczna * G["szansaAwansu"][o]
    rolka = koszt_rolki(D, e, podstawowa)
    teraz = e["statystyki"][stat]
    potem = wartosc_oceny(D, e["id"], e["rzadkosc"], e["kraina"], stat, cel, _jest_dodatkowa(D, e, stat), e.get("bazy"))
    if potem < teraz:
        potem = teraz
    return True, {"uid": uid, "stat": stat, "cel": cel, "obecna": obecna, "kroki": kroki, "szanse": szanse,
                  "szansa": zaokr4(laczna), "kosztRolki": rolka, "kosztMaks": rolka * len(kroki), "teraz": teraz,
                  "potem": potem}


def ulepsz(D, dane, pl, losy):
    """Rolka i trafiona, gdy losy[i] < szanse[i]; pierwsze pudło kończy próbę bez zmian w egzemplarzu. Komplet
    trafień: ocena = cel, wartość z oceny (nigdy niższa niż dotąd), ulepszeń + 1. → nowe dane, sukces, przebieg."""
    w = kopia(dane)
    K = D["oceny"]["kolejnosc"]
    przebieg = []
    sukces = True
    i = 0
    while sukces and i < len(pl["kroki"]):
        traf = losy[i] < pl["szanse"][i]
        przebieg.append({"z": pl["kroki"][i], "na": K[indeks_oceny(D, pl["kroki"][i])], "szansa": pl["szanse"][i],
                         "los": losy[i], "trafiona": traf})
        if not traf:
            sukces = False
        i += 1
    if not sukces:
        return w, False, przebieg
    for e in w["egzemplarze"]:
        if e["uid"] == pl["uid"]:
            oc = oceny_egzemplarza(D, e)
            oc[pl["stat"]] = pl["cel"]
            e["oceny"] = oc
            e["statystyki"] = dict(e["statystyki"])
            e["statystyki"][pl["stat"]] = pl["potem"]
            e["ulepszen"] = e.get("ulepszen", 0) + 1
            return w, True, przebieg
    return w, False, przebieg


# ------------------------------------------------------------------------------------------------ sprzedaż (D-277)
# Paweł 15.12.2026: cennik B — cena = koszt wykucia krainy × udział rzadkości × średni mnożnik ocen statystyk
# (+ udział ceny zaklęcia krainy, gdy broń ma zaklęcie), w dół, najmniej D.sprzedaz.najmniej. Liczy tylko serwer.
def cena_sprzedazy(D, e):
    SP = D["sprzedaz"]
    if D["przedmioty"][e["id"]].get("sklep") is not None:
        return SP["najmniej"]  # D-333: część setu za Robuxy — cena stała, oceny ani zaklęcie jej nie podnoszą
    oc = oceny_egzemplarza(D, e)
    suma, n = 0, 0
    for s in D["statystyki"]:
        o = oc.get(s)
        if o is not None:
            suma = suma + SP["mnoznikOcen"][o]
            n = n + 1
    m = suma / n if n > 0 else 1
    cena = D["koszty"]["wykucie"][e["kraina"]] * SP["udzial"][e["rzadkosc"]] * m
    if e.get("zaklecie") is not None:
        cena = cena + D["koszty"]["zaklecie"][e["kraina"]] * SP["udzialZaklecia"]
    return max(SP["najmniej"], int(math.floor(cena + 1e-6)))


def nadaj_set(D, dane, sid, kiedy):
    """D-333 (Paweł 24.12.2026): legendarny set za Robuxy — lustro L.nadajSet. Dokłada części setu `sid`, których gracz
    jeszcze nie dostał: część ze stałym uid w plecaku albo już odkryta (dostał ją i sprzedał) nie wraca. Pełny plecak
    przerywa w tym miejscu, resztę dokłada następne wywołanie. → nowe dane, ile dołożono, ile brakuje."""
    w = kopia(dane)
    S = D.get("setySklepu", {}).get(sid) if isinstance(sid, str) else None
    if S is None:
        return w, 0, 0
    nowe, brak = 0, 0
    for C in S["przedmioty"]:
        P = D["przedmioty"][C["id"]]
        if w["odkryte"].get(C["id"]) is not True and egzemplarz(w, C["uid"]) is None:
            if len(w["egzemplarze"]) >= D["egzemplarzeMaks"]:
                brak = brak + 1
            else:
                st, oc, bz = {}, {}, {}
                for s in D["statystyki"]:
                    b = P["baza"].get(s)
                    if b is not None and b != 0:
                        bz[s] = b
                        oc[s] = S["ocena"]
                        st[s] = wartosc_oceny(D, C["id"], S["rzadkosc"], S["kraina"], s, S["ocena"], False, bz)
                e = {"uid": C["uid"], "id": C["id"], "rzadkosc": S["rzadkosc"], "kraina": S["kraina"], "kiedy": kiedy,
                     "statystyki": st, "oceny": oc, "bazy": bz}
                if P["slot"] == "Weapon":
                    RB = D["oceny"]["rozrzutBroni"]
                    e["rozrzut"] = math.floor((RB["min"] + RB["max"]) / 2 * 100 + 0.5) / 100
                w["egzemplarze"].append(e)
                w["odkryte"][C["id"]] = True
                nowe = nowe + 1
    return w, nowe, brak


def potwierdz_sprzedaz(D, e):
    """Czy sprzedaż egzemplarza wymaga potwierdzenia gracza: rzadkość od potwierdzOd (Epic), zaklęcie albo
    ocena którejś statystyki od potwierdzOcenaOd (S)."""
    SP = D["sprzedaz"]
    if ranga(D, e["rzadkosc"]) >= ranga(D, SP["potwierdzOd"]):
        return True
    if e.get("zaklecie") is not None:
        return True
    prog = indeks_oceny(D, SP["potwierdzOcenaOd"])
    oc = oceny_egzemplarza(D, e)
    for s in D["statystyki"]:
        o = oc.get(s)
        if o is not None and indeks_oceny(D, o) >= prog:
            return True
    return False


def sprzedaz(D, dane, klasa, uidy, potwierdzam, broni_kowala):
    """Sprzedaż listy egzemplarzy → {dane, sprzedane = [uid], odmowy = {uid: powód}, suma}. Kolejność listy
    rozstrzyga: kolejne uid ponad maksNaRaz albo ponad kwotaMaks → „za_duzo”. Powody: nie_masz, zalozony, potwierdz
    (bez potwierdzam == True), ostatnia_bron (po sprzedaży gracz nie miałby żadnej broni swojej klasy — liczą się
    egzemplarze kuźni i broni_kowala = bronie klasy w pakiecie kowala). Nie-napisy i powtórzone uid pomija."""
    SP = D["sprzedaz"]
    sprzedane, odmowy, juz = [], {}, {}
    suma, n = 0, 0
    if not isinstance(uidy, list):
        return {"dane": kopia(dane), "sprzedane": sprzedane, "odmowy": odmowy, "suma": 0}
    zostaje = broni_kowala if _calkowita(broni_kowala, 0) else 0
    for e in dane["egzemplarze"]:
        P = D["przedmioty"][e["id"]]
        if P["klasa"] == klasa and P["slot"] == SP["slotBroni"]:
            zostaje = zostaje + 1
    skladniki_zbyte = {}
    for uid in uidy:
        if isinstance(uid, str) and uid not in juz:
            juz[uid] = True
            n = n + 1
            e = egzemplarz(dane, uid)
            sid = id_skladnika_sprzedazy(uid)
            if n > SP["maksNaRaz"]:
                odmowy[uid] = "za_duzo"
            elif sid is not None:
                # Karol 16.12 (D-292): „materiały też można sprzedać” — „skladnik:<id>” sprzedaje cały stos
                ile = dane["skladniki"].get(sid)
                c = cena_skladnika(D, sid)
                if not _calkowita(ile, 1) or c is None:
                    odmowy[uid] = "nie_masz"
                elif suma + c * ile > SP["kwotaMaks"]:
                    odmowy[uid] = "za_duzo"
                else:
                    suma = suma + c * ile
                    sprzedane.append(uid)
                    skladniki_zbyte[sid] = True
            elif e is None:
                odmowy[uid] = "nie_masz"
            else:
                P = D["przedmioty"][e["id"]]
                bron = P["klasa"] == klasa and P["slot"] == SP["slotBroni"]
                if dane["zalozone"].get(P["slot"]) == uid:
                    odmowy[uid] = "zalozony"
                elif potwierdzam is not True and potwierdz_sprzedaz(D, e):
                    odmowy[uid] = "potwierdz"
                elif bron and zostaje <= 1:
                    odmowy[uid] = "ostatnia_bron"
                else:
                    c = cena_sprzedazy(D, e)
                    if suma + c > SP["kwotaMaks"]:
                        odmowy[uid] = "za_duzo"
                    else:
                        suma = suma + c
                        sprzedane.append(uid)
                        if bron:
                            zostaje = zostaje - 1
    zbyte = {uid: True for uid in sprzedane}
    w = kopia(dane)
    w["egzemplarze"] = [e for e in w["egzemplarze"] if e["uid"] not in zbyte]  # odkryte i licznik uid zostają
    for sid in skladniki_zbyte:
        w["skladniki"].pop(sid, None)
    return {"dane": w, "sprzedane": sprzedane, "odmowy": odmowy, "suma": suma}


# Karol 16.12 (D-292): sprzedaż składników z ekwipunku — lustro L.idSkladnikaSprzedazy / L.cenaSkladnika
UDZIAL_SKLADNIKA = {"zwykly": 0.02, "rzadki": 0.05, "straznik": 0.25}


def id_skladnika_sprzedazy(uid):
    if isinstance(uid, str) and uid.startswith("skladnik:"):
        return uid[9:]
    return None


def cena_skladnika(D, sid):
    udzialy = D.get("sprzedaz", {}).get("udzialSkladnika") or UDZIAL_SKLADNIKA
    for S in D["skladniki"]:
        if S["id"] == sid:
            koszt = D["koszty"]["wykucie"].get(S["kraina"], 0)
            u = udzialy.get(S["ranga"], udzialy.get("zwykly", 0))
            return max(1, int(koszt * u + 1e-6))
    return None
