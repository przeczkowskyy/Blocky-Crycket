# -*- coding: utf-8 -*-
"""Czysta logika biżuterii (D-271) — lustro zrodla/LogikaBizuterii.luau (te same wyniki dla tych samych losów).

Dane gracza (pakiet `bizuteria` w profilu): {
  egzemplarze = [ {uid, id, kraina, oceny = {STAT: ocena}, plus, kiedy} ],   # każda sztuka najwyżej raz (duplikaty łączą się)
  zalozone = {Amulet: uid, Ring: uid, Trinket: uid}, odkryte = {id: true}, darmowe = n, otwarc, nastepny }
Statystyki NIE są zapisywane — liczy je `wartosci` z katalogu, krainy, ocen i plusa (zmiana balansu działa od razu).
D-281 (Paweł 15.12.2026): jedna sakwa — pula to sztuki odblokowanych krain (`odblokowane`), cena = najwyższa cena
odblokowanej krainy (`cenaSakwy`), darmowe sakwy to jedna liczba (stary zapis {kraina: n} sumuje `czyste`).
"""
import math


def _floor(x):
    return int(math.floor(x))


def kopia(t):
    if isinstance(t, dict):
        return {k: kopia(v) for k, v in t.items()}
    if isinstance(t, list):
        return [kopia(v) for v in t]
    return t


def nowe(D):
    return {"egzemplarze": [], "zalozone": {}, "odkryte": {}, "darmowe": 0, "otwarc": 0, "nastepny": 1}


def _liczba(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and v == v and abs(v) != float("inf")


def czyste(D, v):
    """Profil z zapisu → poprawne dane (złe wpisy wypadają)."""
    w = nowe(D)
    if not isinstance(v, dict):
        return w
    uidy = {}
    ids = {}
    for e in v.get("egzemplarze") or []:
        if not isinstance(e, dict):
            continue
        uid, pid, k = e.get("uid"), e.get("id"), e.get("kraina")
        if not isinstance(uid, str) or not (1 <= len(uid) <= 16) or uid in uidy:
            continue
        if not isinstance(pid, str) or pid not in D["przedmioty"] or pid in ids:
            continue
        if not isinstance(k, str) or k not in D["krainy"]:
            continue
        P = D["przedmioty"][pid]
        oc = {}
        src = e.get("oceny") if isinstance(e.get("oceny"), dict) else {}
        for s in P["stat"]:
            o = src.get(s)
            oc[s] = o if isinstance(o, str) and o in D["oceny"]["mnoznik"] else D["oceny"]["kolejnosc"][0]
        plus = e.get("plus")
        plus = int(plus) if _liczba(plus) and plus == math.floor(plus) and 0 <= plus <= D["laczenie"]["maks"] else 0
        kiedy = e.get("kiedy") if _liczba(e.get("kiedy")) else 0
        w["egzemplarze"].append({"uid": uid, "id": pid, "kraina": k, "oceny": oc, "plus": plus, "kiedy": kiedy})
        uidy[uid] = True
        ids[pid] = True
        if len(w["egzemplarze"]) >= D["limity"]["egzemplarzeMaks"]:
            break
    zal = v.get("zalozone") if isinstance(v.get("zalozone"), dict) else {}
    for slot in D["sloty"]:
        uid = zal.get(slot)
        e = egzemplarz(w, uid) if isinstance(uid, str) else None
        if e is not None and D["przedmioty"][e["id"]]["typ"] == slot:
            w["zalozone"][slot] = uid
    odk = v.get("odkryte") if isinstance(v.get("odkryte"), dict) else {}
    for pid in D["kolejnoscPrzedmiotow"]:
        if odk.get(pid) is True or pid in ids:
            w["odkryte"][pid] = True
    # D-281: jedna liczba; stary zapis (sakwy krain {kraina: n}) — suma
    dar = v.get("darmowe")
    stare = [dar.get(k) for k in D["kolejnoscKrain"]] if isinstance(dar, dict) else [dar]
    suma = 0
    for n in stare:
        if _liczba(n) and n == math.floor(n) and n > 0:
            suma = suma + int(n)
    w["darmowe"] = int(min(suma, D["limity"]["darmoweMaks"]))
    for pole in ("otwarc", "nastepny"):
        n = v.get(pole)
        if _liczba(n) and n == math.floor(n) and n >= 0:
            w[pole] = int(n)
    w["nastepny"] = max(1, w["nastepny"])
    return w


def egzemplarz(dane, uid):
    for e in dane["egzemplarze"]:
        if e["uid"] == uid:
            return e
    return None


def egzemplarzId(dane, pid):
    for e in dane["egzemplarze"]:
        if e["id"] == pid:
            return e
    return None


def ocenaZLosu(D, los):
    K, W = D["oceny"]["kolejnosc"], D["oceny"]["wagi"]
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


def losujRzadkosc(D, los):
    K, S = D["rzadkosci"]["kolejnosc"], D["rzadkosci"]["szanse"]
    x = los * 100
    dotad = 0
    for r in K:
        dotad = dotad + S[r]
        if x < dotad:
            return r
    return K[0]


def losujPrzedmiot(D, r, los, kraina):
    # Karol 18.12 (zadanie: biżuteria Pustyni): pula sztuk zależy od krainy (D.pule[kraina][rzadkość]) — Pustynia ma
    # własne sztuki, Las / Bagno / Dżungla wspólne
    lista = D["pule"][kraina][r]
    return lista[min(len(lista), _floor(los * len(lista)) + 1) - 1]


def wartosci(D, e):
    """→ [ {s, wartosc, plus, ocena} ] w kolejności statystyk przedmiotu."""
    P = D["przedmioty"][e["id"]]
    K = D["krainy"][e["kraina"]]
    r = P["rzadkosc"]
    out = []
    for i, s in enumerate(P["stat"]):
        if i == 0:
            v0 = K["baza"] * D["rzadkosci"]["mnoznik"][r]
        else:
            v0 = K["dodatkowa"] * D["rzadkosci"]["mnoznikDodatkowej"][r]
        o = e["oceny"][s]
        v = max(1, _floor(v0 * D["oceny"]["mnoznik"][o] + 0.5))
        plus = 0
        if e["plus"] > 0:
            # Karol 18.12 (statystyki ×10): „co najmniej +1” = dawny punkt = +skala (balans bez zmian)
            plus = max(D["skalaStatystyk"], _floor(v0 * (D["laczenie"]["procentNaPoziom"] * e["plus"]) + 0.5))
        out.append({"s": s, "wartosc": v, "plus": plus, "ocena": o})
    return out


def wynikEgzemplarza(D, e):
    """Siła egzemplarza do porównania przy łączeniu: kraina, potem suma ocen."""
    ki = D["kolejnoscKrain"].index(e["kraina"]) + 1
    suma = 0
    for s in D["przedmioty"][e["id"]]["stat"]:
        suma = suma + D["oceny"]["kolejnosc"].index(e["oceny"][s]) + 1
    return ki * 1000 + suma


def odblokowane(D, atrybuty):
    """D-281: krainy w puli sakwy (kolejność krain). atrybuty = {nazwa: wartość} atrybutów gracza; kraina bez pola
    `atrybut` jest otwarta od początku, reszta, gdy atrybut == True (PokonalStraznika…, jak teleport)."""
    out = []
    for k in D["kolejnoscKrain"]:
        a = D["krainy"][k].get("atrybut")
        if a is None or (isinstance(atrybuty, dict) and atrybuty.get(a) is True):
            out.append(k)
    if not out:
        out.append(D["kolejnoscKrain"][0])
    return out


def cenaSakwy(D, krainy):
    """Cena jednej sakwy = najwyższa cena spośród krain w puli (D-281, robocze)."""
    c = 0
    for k in krainy:
        c = max(c, D["krainy"][k]["cena"])
    return c


def losujKraine(D, krainy, los):
    """Kraina sztuki z puli, z wagą D.krainy[k].waga (brak = 1)."""
    suma = 0
    for k in krainy:
        suma = suma + D["krainy"][k].get("waga", 1)
    x = los * suma
    dotad = 0
    for k in krainy:
        dotad = dotad + D["krainy"][k].get("waga", 1)
        if x < dotad:
            return k
    return krainy[-1]


def koszt(D, krainy, ile):
    return cenaSakwy(D, krainy) * D["otwarcia"]["placone"][str(ile)]


def otworz(D, dane, krainy, ile, losy, kiedy):
    """Otwiera `ile` sakiew (D-281: jedna sakwa, pula = krainy). losy: 6 liczb 0..1 na sakwę (rzadkość, przedmiot,
    3 oceny, kraina). → (nowe dane, wyniki, zwrot) — zwrot = Rybki za duplikaty po +5 (odejmowane od ceny)."""
    w = kopia(dane)
    cena = cenaSakwy(D, krainy)
    rz = []
    for i in range(ile):
        rz.append(losujRzadkosc(D, losy[6 * i]))
    gw = D["otwarcia"]["gwarancja"].get(str(ile))
    if gw is not None:
        prog = D["rzadkosci"]["kolejnosc"].index(gw)
        if all(D["rzadkosci"]["kolejnosc"].index(r) < prog for r in rz):
            rz[ile - 1] = gw
    wyniki = []
    zwrot = 0
    LACZ = D["laczenie"]
    for i in range(ile):
        kraina = losujKraine(D, krainy, losy[6 * i + 5])   # kraina przed sztuką: ta sama liczba losu, inna kolejność
        pid = losujPrzedmiot(D, rz[i], losy[6 * i + 1], kraina)
        P = D["przedmioty"][pid]
        oc = {}
        for j, s in enumerate(P["stat"]):
            oc[s] = ocenaZLosu(D, losy[6 * i + 2 + j])
        nowy = {"uid": "b%d" % w["nastepny"], "id": pid, "kraina": kraina, "oceny": oc, "plus": 0, "kiedy": kiedy}
        stary = egzemplarzId(w, pid)
        wyn = {"id": pid, "rzadkosc": rz[i], "kraina": kraina, "oceny": dict(oc), "nowy": stary is None,
               "polaczono": False, "zwrot": 0}
        if stary is None:
            if len(w["egzemplarze"]) >= D["limity"]["egzemplarzeMaks"]:
                wyn["zwrot"] = _floor(cena * LACZ["zwrotPoMaks"])
            else:
                w["egzemplarze"].append(nowy)
                w["nastepny"] = w["nastepny"] + 1
                wyn["uid"] = nowy["uid"]
                wyn["plus"] = 0
        elif stary["plus"] >= LACZ["maks"]:
            if wynikEgzemplarza(D, nowy) > wynikEgzemplarza(D, stary):
                stary["kraina"], stary["oceny"] = nowy["kraina"], nowy["oceny"]
            wyn["zwrot"] = _floor(cena * LACZ["zwrotPoMaks"])
            wyn["uid"] = stary["uid"]
            wyn["plus"] = stary["plus"]
        else:
            if wynikEgzemplarza(D, nowy) > wynikEgzemplarza(D, stary):
                stary["kraina"], stary["oceny"] = nowy["kraina"], nowy["oceny"]
            stary["plus"] = stary["plus"] + 1
            wyn["polaczono"] = True
            wyn["uid"] = stary["uid"]
            wyn["plus"] = stary["plus"]
        zwrot = zwrot + wyn["zwrot"]
        w["odkryte"][pid] = True
        wyniki.append(wyn)
    w["otwarc"] = w["otwarc"] + ile
    return w, wyniki, zwrot


def uzyjDarmowej(D, dane):
    n = dane["darmowe"]
    if n < 1:
        return False, "brak_darmowej"
    w = kopia(dane)
    w["darmowe"] = n - 1
    return True, w


def dodajDarmowa(D, dane):
    w = kopia(dane)
    w["darmowe"] = min(D["limity"]["darmoweMaks"], w["darmowe"] + 1)
    return w


def zaloz(D, dane, uid):
    e = egzemplarz(dane, uid) if isinstance(uid, str) else None
    if e is None:
        return False, "nie_masz"
    w = kopia(dane)
    w["zalozone"][D["przedmioty"][e["id"]]["typ"]] = uid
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


def mod(D, dane):
    """Wpis Modyfikatory źródła bizuteria: statystyki założonych sztuk (z plusem) + premie do łupu + premie ⚙ silnika
    walki (Karol 21.12: pole premie — modyfikatory silnika z dane.py, sumowane po slotach)."""
    st, lup, premie = {}, {}, {}
    for slot in D["sloty"]:
        uid = dane["zalozone"].get(slot)
        e = egzemplarz(dane, uid) if uid is not None else None
        if e is not None and D["przedmioty"][e["id"]]["typ"] == slot:
            for x in wartosci(D, e):
                a = D["statystyki"][x["s"]]
                st[a] = st.get(a, 0) + x["wartosc"] + x["plus"]
            pr = D["przedmioty"][e["id"]].get("premia")
            if pr and pr.get("lup"):
                for k in ("zloto", "doswiadczenie"):
                    if k in pr["lup"]:
                        lup[k] = lup.get(k, 0) + pr["lup"][k]
            if pr and pr.get("premie"):
                for k, v in pr["premie"].items():
                    premie[k] = premie.get(k, 0) + v
    w = {}
    if st:
        w["statystyki"] = st
    if lup:
        w["lup"] = lup
    if premie:
        w["premie"] = premie
    return w


# ------------------------------------------------------------------------------------------------ sprzedaż (D-277)
def cenaSprzedazy(D, e):
    """Cennik B (Paweł 15.12.2026): cena sakwy krainy egzemplarza × udział rzadkości sztuki × średni mnożnik ocen
    statystyk × (1 + procentPlusa × plus), w dół, najmniej D.sprzedaz.najmniej."""
    SP = D["sprzedaz"]
    P = D["przedmioty"][e["id"]]
    suma, n = 0, 0
    for s in P["stat"]:
        suma = suma + SP["mnoznikOcen"][e["oceny"][s]]
        n = n + 1
    m = suma / n if n > 0 else 1
    cena = D["krainy"][e["kraina"]]["cena"] * SP["udzial"][P["rzadkosc"]] * m * (1 + SP["procentPlusa"] * e["plus"])
    return max(SP["najmniej"], _floor(cena + 1e-6))


def potwierdzSprzedaz(D, e):
    """Potwierdzenie gracza: rzadkość sztuki od potwierdzOd (Epic), plus od potwierdzPlusOd albo ocena od S."""
    SP = D["sprzedaz"]
    K = D["rzadkosci"]["kolejnosc"]
    P = D["przedmioty"][e["id"]]
    if K.index(P["rzadkosc"]) >= K.index(SP["potwierdzOd"]):
        return True
    if e["plus"] >= SP["potwierdzPlusOd"]:
        return True
    O = D["oceny"]["kolejnosc"]
    prog = O.index(SP["potwierdzOcenaOd"])
    for s in P["stat"]:
        if O.index(e["oceny"][s]) >= prog:
            return True
    return False


def sprzedaz(D, dane, uidy, potwierdzam):
    """→ {dane, sprzedane = [uid], odmowy = {uid: powód}, suma}. Powody: za_duzo (ponad maksNaRaz uid albo kwotaMaks),
    nie_masz, zalozony, potwierdz. Nie-napisy i powtórzone uid pomija; odkryte i licznik uid zostają."""
    SP = D["sprzedaz"]
    sprzedane, odmowy, juz = [], {}, {}
    suma, n = 0, 0
    if not isinstance(uidy, list):
        return {"dane": kopia(dane), "sprzedane": sprzedane, "odmowy": odmowy, "suma": 0}
    zal = {}
    for slot in D["sloty"]:
        u = dane["zalozone"].get(slot)
        if u is not None:
            zal[u] = True
    for uid in uidy:
        if isinstance(uid, str) and uid not in juz:
            juz[uid] = True
            n = n + 1
            e = egzemplarz(dane, uid)
            if n > SP["maksNaRaz"]:
                odmowy[uid] = "za_duzo"
            elif e is None:
                odmowy[uid] = "nie_masz"
            elif zal.get(uid):
                odmowy[uid] = "zalozony"
            elif potwierdzam is not True and potwierdzSprzedaz(D, e):
                odmowy[uid] = "potwierdz"
            else:
                c = cenaSprzedazy(D, e)
                if suma + c > SP["kwotaMaks"]:
                    odmowy[uid] = "za_duzo"
                else:
                    suma = suma + c
                    sprzedane.append(uid)
    zbyte = {u: True for u in sprzedane}
    w = kopia(dane)
    w["egzemplarze"] = [e for e in w["egzemplarze"] if e["uid"] not in zbyte]
    return {"dane": w, "sprzedane": sprzedane, "odmowy": odmowy, "suma": suma}


# ------------------------------------------------------------------ ulepszanie ocen na kole (D-292, Karol 16.12.2026)
# U maga, w takim samym oknie jak UPGRADE u kowala (swiat/kuznia: planUlepszenia / ulepsz, D-245, D-270): gracz wybiera
# sztukę, statystykę i ocenę docelową; koło losuje od oceny startowej (D.oceny.start — dziś „obecna”) po jednym stopniu
# z szansą D.oceny.szansaAwansu[ocena]; każda rolka kosztuje kosztRolki(kraina × rzadkość) Rybek; pierwsze pudło
# kończy próbę bez zmian w sztuce. Liczby koła wspólne z kuźnią (dane.py bierze je z swiat/kuznia/ustawienia.json).
def _zaokr4(x):
    return _floor(x * 10000 + 0.5) / 10000


def _wartoscStat(D, e, s, o):
    """Wartość statystyki `s` sztuki `e` przy ocenie `o`, razem z premią z łączenia (jak w wartosci)."""
    x = {"id": e["id"], "kraina": e["kraina"], "plus": e["plus"], "oceny": dict(e["oceny"])}
    x["oceny"][s] = o
    for w in wartosci(D, x):
        if w["s"] == s:
            return w["wartosc"] + w["plus"]
    return 0


def kosztRolki(D, e):
    """Cena jednej rolki koła: kraina × rzadkość sztuki (Karol 1.01.2027: „im większe rarity w upgraderze, tym droższe”)."""
    G = D["oceny"]
    return G["kosztRolki"][e["kraina"]] * G["mnoznikRolki"][D["przedmioty"][e["id"]]["rzadkosc"]]


def planUlepszenia(D, dane, uid, stat, cel):
    """→ (True, plan) | (False, powód). plan = {uid, stat, cel, obecna, kroki, szanse, szansa, kosztRolki, kosztMaks,
    teraz, potem}."""
    G = D["oceny"]
    K = G["kolejnosc"]
    if not isinstance(uid, str):
        return False, "nie_masz"
    e = egzemplarz(dane, uid)
    if e is None:
        return False, "nie_masz"
    if not isinstance(stat, str) or stat not in e["oceny"]:
        return False, "zla_statystyka"
    if not isinstance(cel, str) or cel not in K:
        return False, "zla_ocena"
    ic = K.index(cel) + 1
    obecna = e["oceny"][stat]
    io = K.index(obecna) + 1
    if io >= len(K):
        return False, "ocena_maks"
    if ic <= io:
        return False, "ocena_nie_wyzsza"
    i0 = io if G["start"] == "obecna" else K.index(G["start"]) + 1
    kroki, szanse, laczna = [], [], 1
    for i in range(i0, ic):
        o = K[i - 1]
        kroki.append(o)
        szanse.append(G["szansaAwansu"][o])
        laczna = laczna * G["szansaAwansu"][o]
    rolka = kosztRolki(D, e)
    teraz = _wartoscStat(D, e, stat, obecna)
    potem = max(teraz, _wartoscStat(D, e, stat, cel))
    return True, {"uid": uid, "stat": stat, "cel": cel, "obecna": obecna, "kroki": kroki, "szanse": szanse,
                  "szansa": _zaokr4(laczna), "kosztRolki": rolka, "kosztMaks": rolka * len(kroki), "teraz": teraz,
                  "potem": potem}


def ulepsz(D, dane, pl, losy):
    """Rolka trafiona, gdy losy[i] < szanse[i]; pierwsze pudło kończy próbę bez zmian w sztuce.
    → (nowe dane, sukces, przebieg = [ {z, na, szansa, los, trafiona} ] — tyle wpisów, ile rolek się odbyło)."""
    w = kopia(dane)
    K = D["oceny"]["kolejnosc"]
    przebieg = []
    sukces = True
    i = 0
    while sukces and i < len(pl["kroki"]):
        traf = losy[i] < pl["szanse"][i]
        z = pl["kroki"][i]
        przebieg.append({"z": z, "na": K[K.index(z) + 1], "szansa": pl["szanse"][i], "los": losy[i], "trafiona": traf})
        if not traf:
            sukces = False
        i += 1
    if not sukces:
        return w, False, przebieg
    for e in w["egzemplarze"]:
        if e["uid"] == pl["uid"]:
            e["oceny"][pl["stat"]] = pl["cel"]
            return w, True, przebieg
    return w, False, przebieg
