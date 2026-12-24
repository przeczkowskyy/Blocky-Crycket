# -*- coding: utf-8 -*-
"""KOTY KLAS W WALCE — wspólna część aktorów walki Kota-Wojownika i Kota-Zwiadowcy (D-207, etap 2 wariant A,
1.12.2026; plan swiat/postacie/KOTY_KLAS_PLAN.md). Status: propozycja.

Po sesji 30.11 („tylko koty”) każda klasa walczy kotem. Mag walczy Kotem-Magiem od 29.11; Rycerz i Zwiadowca walczyli
ciałem człowieka z klipami na ludzkim szkielecie. Tu powstają ich aktorzy na TYM SAMYM szkielecie co Kot-Mag (te same
kości, stawy i zaczepy — kot_mag._postac), więc w walce działa na nich przeniesienie brył rasy gracza
(swiat/test_walki2/zrodla/Aktorzy.luau, zRasa) i broń startowa ze świata (Weapon_<Klasa>_Kot w łapie).

  - szablon walki = ciało kota w stroju klasy (kot_klasy.rycerz() / zwiadowca(), plik Pawła tylko czytamy) + broń
    startowa klasy w proporcjach kota (bronie_startowe.kocia: kij z kamieniem, proca) na zaczepie kostura
    (KosturAttachment na kości StaffPivot, korekta chwytu Kota-Maga) — w upadku broń wypada z łapy jak kostur;
  - klipy liczone RAZ na postaci odniesienia: gołe ciało Kota-Maga + ta sama broń (stopy na ziemi, upadek broni
    na ziemię z jej własnej bryły) i kopiowane na szablon — jak klipy Kota-Maga (kot_mag.postac_odniesienia);
  - klipy są generowane kodem, z kluczem w KAŻDEJ klatce: pozy kluczowe i odwrotna kinematyka łap z kot_mag.py
    (_poza, _kostur, _lapka, _sekwencja), więc dane walki liczą się bez Blendera (próbki liniowe = dokładne);
  - wspólne klipy (radość, unik, trafienie, upadek) to klipy Kota-Maga (kot_mag.wiwat/unik/trafienie/upadek)
    policzone na tej postaci: zaczynają się i kończą w pozie spoczynku klasy; spoczynek i chód — oddech i kroki
    Kota-Maga na pozie bazowej klasy, klucz w każdej klatce. Plik kot_mag.py bez zmian (prywatna kopia modułu).

Klipy umiejętności: kot_wojownik.py, kot_zwiadowca.py. Kontrola liczbowa: `python -B swiat/postacie/kot_wojownik.py
--kontrola` (broń w głowie, uszach, tułowiu i nogach, łapa w głowie, broń pod ziemią). Klipy łuku (postawa łucznika,
3.12.2026): `python -B swiat/postacie/kot_zwiadowca.py --kontrola-luku [--rasy golas,czlowiek]` — każdy łuk gry
(pula Lv 1–10 i łuki gładkie Bagna i Dżungli z siatki, z cięciwą) na każdym ciele rasy, łapy, ziemia.
"""
import importlib.util
import math
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(TU)))


def _kot_mag():
    """Świeża, prywatna kopia modułu kot_mag (zmiany niżej nie dotykają innych użytkowników modułu)."""
    spec = importlib.util.spec_from_file_location("kot_mag_dla_walki_klas", os.path.join(TU, "kot_mag.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    # w upadku wypada tylko broń (kość StaffPivot); kapelusza nie ma — bez brył na HatPivot lot liczyłby się od
    # dna „nieskończoności” (kot_mag._dno_akcesorium)
    m.UPADEK_LOT = tuple(x for x in m.UPADEK_LOT if x[0] == "StaffPivot")
    return m


KM = _kot_mag()
PRZOD, GORA, DOL, TYL, BOK = (0, 0, 1), (0, 1, 0), (0, -1, 0), (0, 0, -1), (1, 0, 0)

# Kamień kija (1,37 studa) i widełki procy (±0,68) są szerokie w osi X broni, a kostur Kota-Maga jest wąski: przy
# kosturze pionowo z prawej strony głowy (pozy klipów Kota-Maga) szeroka bryła weszłaby w głowę. Dlatego „przód”
# broni (+Z) domyślnie w bok (oś X broni = przód–tył kota, bryła mija głowę): kij — w lewo (sznurek po obu stronach),
# proca — w prawo, na zewnątrz (skórka gumy jest na +Z, inaczej wchodziłaby w policzek); pozy z jawnym `przod` bez zmian.
PRZOD_BRONI = {"wojownik": BOK, "zwiadowca": (-1, 0, 0)}
_DOMYSLNY = [BOK]
_kostur_kota_maga = KM._kostur
# odchylenie osi broni na zewnątrz (w prawo) w klipach wspólnych z Kotem-Magiem (radość, unik, trafienie, upadek):
# kostur Kota-Maga stoi w nich pionowo tuż przy głowie, a miecze z puli (chwyt „miecz”: 20° do przodu i obrót 45°
# w łapie) i szerokie bronie wchodziły wtedy w głowę (D-222, 2.12.2026: kontrola --bron, do 0,37 studa)
ODCHYL_WSPOLNYCH = (-0.45, 0.0, 0.0)
_ODCHYL = [(0.0, 0.0, 0.0)]


def _kostur_bokiem(p, pz, cel, os, przod=None, biegun=(-1, -1, 0)):
    os = tuple(os[i] + _ODCHYL[0][i] for i in range(3))
    return _kostur_kota_maga(p, pz, cel, os, przod=_DOMYSLNY[0] if przod is None else przod, biegun=biegun)


KM._kostur = _kostur_bokiem

# broń startowa klasy (te same bryły co ReplicatedStorage.WyborKlasyModele.Weapon_<Klasa>_Kot, tools/studio/bronie_kot.py)
BRON = {"wojownik": "kij_z_kamieniem", "zwiadowca": "proca"}
# na zaczepie kostura z korektą chwytu Kota-Maga: oś broni (+Y) = oś +Y łapy, lico (+Z) = „przod” w _kostur
ZACZEP_BRONI, POS_BRONI, OBROT_BRONI = KM.KOREKTY_CHWYTU["RightGripAttachment"]

# oddech spoczynku Kota-Maga (kot_mag.idle) i kroki chodu (kot_mag.chod): (kość, kanał, amplituda, częstość, faza,
# środek) — tu dodawane do pozy bazowej klasy w każdej klatce
ODDECH = (("Tail", "obrot", (0, 12, 3), 1, 0.0, None), ("TailTip", "obrot", (0, 12, 8), 1, 0.3, None),
          ("UpperTorso", "obrot", (2.5, 0, 0), 1, 0.25, None), ("Head", "obrot", (2, 0, 5), 1, 0.1, None),
          ("LeftUpperArm", "obrot", (0, 0, 3), 1, 0.25, None), ("RightUpperArm", "obrot", (-2, 0, 0), 1, 0.25, None))
KROKI = (("LeftUpperLeg", "obrot", (14, 0, 0), 1, 0.0, None), ("RightUpperLeg", "obrot", (14, 0, 0), 1, 0.5, None),
         ("LeftLowerLeg", "obrot", (12, 0, 0), 1, 0.25, (12, 0, 0)),
         ("RightLowerLeg", "obrot", (12, 0, 0), 1, 0.75, (12, 0, 0)),
         ("LeftFoot", "obrot", (-10, 0, 0), 1, 0.1, None), ("RightFoot", "obrot", (-10, 0, 0), 1, 0.6, None),
         ("LowerTorso", "przes", (0, 0.06, 0), 2, 0.0, (0, 0.03, 0)), ("LowerTorso", "obrot", (0, 7, 3), 1, 0.0, None),
         ("UpperTorso", "obrot", (0, -9, -2), 1, 0.0, None),
         ("UpperTorso", "obrot", (4, 0, 0), 2, 0.1, (5, 0, 0)),
         ("LeftUpperArm", "obrot", (-24, 0, 0), 1, 0.0, None), ("RightUpperArm", "obrot", (-7, 0, 0), 1, 0.5, None),
         ("Head", "obrot", (3, 0, 0), 2, 0.35, None), ("Head", "obrot", (0, 4, 3), 1, 0.5, None),
         ("Tail", "obrot", (0, 16, 4), 1, 0.2, None), ("TailTip", "obrot", (0, 22, 10), 1, 0.05, None))


def bron(klasa):
    """Akcesorium broni startowej klasy w proporcjach kota (id „<broń>_kot”), z własną paletą broni."""
    from swiat.postacie import bronie_startowe as B
    return B.kocia(getattr(B, BRON[klasa])())


def zaloz_bron(p, klasa):
    p.zaloz(bron(klasa), zaczep=ZACZEP_BRONI, pos=POS_BRONI, obrot=OBROT_BRONI)
    return p


def odniesienie(id, nazwa, klasa):
    """Postać odniesienia klipów: gołe ciało Kota-Maga (bez klipów) + broń startowa klasy na zaczepie kostura."""
    p = KM._golas(id, nazwa)
    p.typ_ciala = KM.CIALO_TYP
    _DOMYSLNY[0] = PRZOD_BRONI[klasa]          # klipy tej klasy liczą się zaraz po tym wywołaniu
    return zaloz_bron(p, klasa)


def petla(k, pz, cykle, klatka=None):
    """Klip zapętlony z kluczem w każdej klatce: poza `pz` (wynik KM._poza) + suma drgań sinusoidalnych `cykle`.
    klatka(t, pf) — opcjonalnie ustawia w pozie klatki pf (słownik jak z KM._poza, t = 0…1) łapy odwrotną kinematyką
    (łuk w lewej łapie prowadzony środkiem chwytu, nie kątem barku)."""
    dl = k.dlugosc
    for f in range(dl + 1):
        t = f / float(dl)
        ob = {n: list(pz[n]["obrot"]) for n in KM.KOSCI}
        pr = list(pz["LowerTorso"]["przes"])
        for kosc, kanal, amp, cz, faza, srodek in cykle:
            s = math.sin(2 * math.pi * (cz * t + faza))
            cel = pr if kanal == "przes" else ob[kosc]
            for i in range(3):
                cel[i] += amp[i] * s + (srodek[i] if srodek else 0.0)
        if klatka:
            pf = {n: {"obrot": tuple(ob[n]) if n in ob else (0.0, 0.0, 0.0)} for n in KM.KOSCI + KM.NOSNE}
            pf["LowerTorso"]["przes"] = tuple(pr)
            klatka(t, pf)
            ob = {n: pf[n]["obrot"] for n in KM.KOSCI}
        for n in KM.KOSCI:
            k.klucz(f, n, obrot=tuple(round(v, 3) for v in ob[n]), wyg="liniowo")
        k.klucz(f, "LowerTorso", przes=tuple(round(v, 4) for v in pr), wyg="liniowo")
    return k


# --------------------------------------------------------------------- łuk w lewej łapie (D-222, 2.12.2026)
# Łuk od kowala trzyma LEWA łapa (chwyty.py: rodzaj „luk”, LeftGripAttachment z korektą kota) — tak jest w danych broni
# i w świecie, więc klipy łuku ustawiają LEWĄ łapę tak, żeby łuk stał pionowo przed kotem, plecami do celu, a prawa łapa
# (pusta — z łukiem nie ma procy) naciąga cięciwę. Obrót łuku w ramce dłoni jest stały (zaczep · korekta), więc
# z żądanego ułożenia łuku liczy się ułożenie dłoni i odwrotna kinematyka łapy (KM._reka).
def _r0_luku(p):
    from swiat.postacie import chwyty as CH
    zaczep, _pos, ob = CH.KOREKTY_KOTA["luk"]
    return KM.mnoz(KM.macierz_obrotu(*p.zaczepy[zaczep]["r"]), KM.macierz_obrotu(*ob))


def luk(p, pz, cel, os=(0.12, 1, 0), przod=PRZOD, biegun=(1, -1, 0)):
    """Lewa łapa z łukiem: nadgarstek w `cel` (od lewego barku, osie modelu), oś łuku (+Y modelu łuku, ramiona)
    wzdłuż `os`, lico łuku (+Z, ramiona wygięte ku łucznikowi, cięciwa z tyłu) w stronę `przod` (do celu)."""
    A = KM._n(os)
    F = KM._n(tuple(przod[i] - KM._sk(przod, A) * A[i] for i in range(3)))
    Rb = KM._kolumny(KM._kr(A, F), A, F)
    Rh = KM.mnoz(Rb, KM._tr(_r0_luku(p)))
    return KM._reka(p, pz, "Left", cel=cel, biegun=biegun, os=(Rh[0][1], Rh[1][1], Rh[2][1]),
                    przod=(Rh[0][2], Rh[1][2], Rh[2][2]))


def chwyt_luku_w_dloni(p):
    """Środek chwytu łuku (początek modelu łuku = korekta rodzaju „luk”) w układzie stawu lewej dłoni."""
    from swiat.postacie import chwyty as CH
    zaczep, pos, _ob = CH.KOREKTY_KOTA["luk"]
    z = p.zaczepy[zaczep]
    o = KM.razy_wektor(KM.macierz_obrotu(*z["r"]), pos)
    return tuple(z["p"][i] + o[i] for i in range(3))


def luk_w_chwycie(p, pz, chwyt, os=(0.0, 1, 0), przod=PRZOD, biegun=(1, -0.5, -0.3), od_barku=False):
    """Lewa łapa z łukiem ustawiona po ŚRODKU CHWYTU łuku (poprawka postawy łucznika, 3.12.2026): środek chwytu
    w punkcie `chwyt` (osie modelu; od_barku=True — od lewego barku, inaczej od początku modelu), oś łuku wzdłuż `os`,
    lico do `przod` (cięciwa po drugiej stronie). Korekta chwytu „luk” przesuwa łuk o ok. 0,33 studa od nadgarstka
    i obraca go względem dłoni — stąd nadgarstek liczony z łuku, a nie odwrotnie (KW.luk ustawia nadgarstek).
    biegun = kierunek łokcia. Gdy łapa nie sięga (bark → nadgarstek ponad 0,62), nadgarstek staje na granicy zasięgu."""
    A = KM._n(os)
    F = KM._n(tuple(przod[i] - KM._sk(przod, A) * A[i] for i in range(3)))
    Rh = KM.mnoz(KM._kolumny(KM._kr(A, F), A, F), KM._tr(_r0_luku(p)))
    g = KM.razy_wektor(Rh, chwyt_luku_w_dloni(p))
    bark = KM._fk(p, pz)["LeftUpperArm"][1]
    cel = tuple((bark[i] if od_barku else 0.0) + chwyt[i] - g[i] - bark[i] for i in range(3))
    return KM._reka(p, pz, "Left", cel=cel, biegun=biegun, os=(Rh[0][1], Rh[1][1], Rh[2][1]),
                    przod=(Rh[0][2], Rh[1][2], Rh[2][2]))


def prawa_lapka(p, pz, cel, palce=(0, -1, 0), wnetrze=BOK, biegun=(-1, -1, 0), swiat=False):
    """Prawa (pusta) łapka — lustro kot_mag._lapka: nadgarstek w `cel` (od prawego barku, osie modelu; swiat=True —
    od początku modelu), palce w stronę `palce`, wnętrze łapki `wnetrze`. Łuk trzyma lewa łapa, więc prawa naciąga."""
    if swiat:
        bark = KM._fk(p, pz)["RightUpperArm"][1]
        cel = tuple(cel[i] - bark[i] for i in range(3))
    return KM._reka(p, pz, "Right", cel=cel, biegun=biegun, os=tuple(-v for v in palce), przod=wnetrze)


def os_luku(p, kl, f):
    """(oś łuku, lico łuku, nadgarstek lewej łapy) w świecie modelu w klatce f klipu — do kontroli klipów łuku."""
    W = KM._fk(p, KM._poza_klatki(p, kl, f))
    R = KM.mnoz(W["LeftHand"][0], _r0_luku(p))
    return (R[0][1], R[1][1], R[2][1]), (R[0][2], R[1][2], R[2][2]), W["LeftHand"][1]


def z_lukiem(p, id_luku="zwiad_luk_z_wieszaka"):
    """Kopia postaci z łukiem od kowala na lewej łapie (chwyt modelu łuku jak w grze: chwyty.LUK_W_LAPIE), bez broni
    w prawej łapie — do kontroli przenikania klipów łuku."""
    import copy
    from swiat.postacie import bronie_klas as BK
    from swiat.postacie import chwyty as CH
    q = copy.deepcopy(p)
    q._bryly = None
    q.zalozone = [z for z in q.zalozone if z[1] != ZACZEP_BRONI]     # z łukiem nie ma procy w prawej łapie
    akc = {"zwiad_luk_z_wieszaka": BK.luk_z_wieszaka, "zwiad_luk_tropiciela": BK.luk_tropiciela}[id_luku]()
    zaczep, pos, ob = CH.LUK_W_LAPIE
    q.zaloz(akc, zaczep=zaczep, pos=pos, obrot=ob)
    return q


def spoczynek_i_chod(p, poza_bazowa, chod_dl=20, idle_dl=60, nazwy=("idle", "chod"), oddech=ODDECH, kroki=KROKI,
                     klatka_idle=None, klatka_chodu=None):
    """Spoczynek (pętla 2 s, oddech Kota-Maga) na pozie bazowej klasy i chód (pętla, kroki Kota-Maga) z tym samym
    trzymaniem broni; poza bazowa = funkcja (p, nogi_proste) -> wynik KM._poza z ustawionymi łapami. nazwy = nazwy
    klipów (spoczynek i chód z inną bronią, np. „idle_luk”, „chod_luk”); oddech, kroki = własne drgania; klatka_* =
    łapy w każdej klatce (petla, argument klatka)."""
    petla(p.klip(nazwy[0], idle_dl, petla=True), poza_bazowa(p, False), oddech, klatka_idle)
    petla(p.klip(nazwy[1], chod_dl, petla=True), poza_bazowa(p, True), kroki, klatka_chodu)


def baza(p, klip="idle"):
    """Poza z klatki 0 klipu (jak KM._baza, ale dla dowolnego klipu spoczynku, np. „idle_luk”)."""
    k = next(k for k in p.klipy if k.nazwa == klip)
    return {n: tuple(round(v, 3) for v in (k.wartosc(n, "obrot", 0) or (0, 0, 0))) for n in KM.KOSCI}


def wspolne(p):
    """Klipy Kota-Maga liczone na tej postaci (po spoczynku — biorą z niego pozę początku i końca); oś broni odchylona
    na zewnątrz o ODCHYL_WSPOLNYCH (z dala od głowy)."""
    _ODCHYL[0] = ODCHYL_WSPOLNYCH
    try:
        KM.wiwat(p)
        KM.unik(p)
        KM.trafienie(p)
        KM.upadek(p)
    finally:
        _ODCHYL[0] = (0.0, 0.0, 0.0)


def szablon(klasa, odn, id, nazwa):
    """Szablon walki: kot w stroju klasy (kot_klasy, plik Pawła) + broń startowa, klipy skopiowane z postaci
    odniesienia (stroje nie zmieniają ruchu)."""
    from swiat.postacie import kot_klasy as KK
    p = KK.rycerz() if klasa == "wojownik" else KK.zwiadowca()
    p.id, p.nazwa = id, nazwa
    p.klipy = []
    zaloz_bron(p, klasa)
    return KM.kopiuj_klipy(odn, p)


# ------------------------------------------------------------------------------------------------- kontrola
CIALO_BRONI = ("Head", "LeftEar", "RightEar", "UpperTorso", "LowerTorso", "LeftUpperLeg", "LeftLowerLeg", "LeftFoot",
               "RightUpperLeg", "RightLowerLeg", "RightFoot", "LeftUpperArm", "LeftLowerArm", "LeftHand", "Tail",
               "TailTip")
GLOWA = ("Head", "LeftEar", "RightEar")


def kontrola(p, margines=0.06, krok=0.15, klipy_=None, ziemia_od=None, cialo_broni=CIALO_BRONI):
    """Liczbowa kontrola klipów z kluczem w każdej klatce: broń (bryły na StaffPivot) w ciele (głowa, uszy, tułów,
    nogi, lewa łapa, ogon) głębiej niż `margines`, łapy w głowie i uszach, broń pod ziemią (> margines) poza
    upadkiem od klatki `ziemia_od` (broń leży na ziemi); cialo_broni = kości, w które broń nie może wejść (łuk
    w lewej łapie: bez lewej łapy). Zwraca {klip: [(klatka, co, w czym, głębokość)]}."""
    br = KM._bryly(p)
    bron_ = [(b, KM._siatka(b, krok)) for b in br if b["zrodlo"] != "cialo"]
    lapy = [(b, KM._siatka(b, krok)) for b in br if b["zrodlo"] == "cialo" and b["kosc"] in KM.KONCZYNY]
    cele = [b for b in br if b["zrodlo"] == "cialo" and not b["n"].startswith("Was")]
    # wstępny odsiew: skrzynka brył-celów każdej kości w układzie jej stawu (jak w kot_mag.kontrola)
    pudla, po_kosci = {}, {}
    for b in cele:
        po_kosci.setdefault(b["kosc"], []).append(b)
        mn, mx = pudla.setdefault(b["kosc"], ([1e9] * 3, [-1e9] * 3))
        for q in b["pkt"]:
            for i in range(3):
                mn[i], mx[i] = min(mn[i], q[i] - margines), max(mx[i], q[i] + margines)
    wynik = {}
    for kl in p.klipy:
        if klipy_ and kl.nazwa not in klipy_:
            continue
        bledy = []
        for f in range(kl.dlugosc + 1):
            W = KM._fk(p, KM._poza_klatki(p, kl, f))
            odw = {n: (KM._tr(W[n][0]), W[n][1]) for n in pudla}

            def glebokosc(s, kosci):
                gm, gdzie = 0.0, None
                for n in kosci:
                    if n not in pudla:
                        continue
                    Rt, tn = odw[n]
                    l = KM.razy_wektor(Rt, (s[0] - tn[0], s[1] - tn[1], s[2] - tn[2]))
                    mn, mx = pudla[n]
                    if any(l[i] < mn[i] or l[i] > mx[i] for i in range(3)):
                        continue
                    for b in po_kosci[n]:
                        g = KM._glebokosc_bryly(b, l)
                        if g > gm:
                            gm, gdzie = g, b["n"]
                return gm, gdzie
            najg = {}
            for zestaw, kosci, co in ((bron_, cialo_broni, "bron"), (lapy, GLOWA, "lapa")):
                for b, pkt in zestaw:
                    R, t = W[b["kosc"]]
                    for q in pkt:
                        s = KM.razy_wektor(R, q)
                        s = (s[0] + t[0], s[1] + t[1], s[2] + t[2])
                        if co == "bron" and s[1] < -margines and not (ziemia_od and kl.nazwa in ziemia_od
                                                                       and f >= ziemia_od[kl.nazwa]):
                            najg[(co, "ziemia")] = max(najg.get((co, "ziemia"), 0.0), round(-s[1], 3))
                        g, gdzie = glebokosc(s, kosci)
                        if g > margines:
                            klu = (co if co == "bron" else b["kosc"], gdzie)
                            najg[klu] = max(najg.get(klu, 0.0), round(g, 3))
            for (co, gdzie), g in sorted(najg.items()):
                bledy.append((f, co, gdzie, g))
        wynik[kl.nazwa] = bledy
    return wynik


def wypisz_kontrole(wynik):
    zle = 0
    for nazwa, bledy in wynik.items():
        klatki = sorted({x[0] for x in bledy})
        zle += len(klatki)
        print("%-18s %s" % (nazwa, "OK" if not bledy else "%d kl. z przenikaniem, najgłębiej %.2f: %s" % (
            len(klatki), max(x[3] for x in bledy), bledy[:5])))
    return zle


# --------------------------------------------------------------- kontrola klipów łuku (postawa łucznika, 3.12.2026)
KLIPY_LUKU = ("idle_luk", "chod_luk", "atak_luk", "strzal_luk")
LUKI_PULI = ("zwiad_luk_z_wieszaka", "zwiad_luk_tropiciela")
RASY_KONTROLI = ("golas", "czlowiek", "polbog", "goblin", "mroczny_elf", "elf", "ork")
# włosy i wąsy są miękkie (warkocze elfa wiszą przed barkami, boczne pasma u mrocznego elfa) — wypisywane osobno
MIEKKIE = ("Was", "Wlosy", "Warkocz", "Kosmyk", "Grzywka", "Kok", "Pasmo")


def _punkty_glb(sciezka, krok=0.05):
    """Wierzchołki siatki GLB (układ broni) + punkty co `krok` na długich krawędziach trójkątów (cięciwa łuku to
    długi walec — same wierzchołki to tylko jej końce)."""
    import json
    import struct
    import numpy as np
    with open(sciezka, "rb") as f:
        b = f.read()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n])
    bin0 = 20 + n + 8

    def dane(i, k):
        a = j["accessors"][i]
        bv = j["bufferViews"][a["bufferView"]]
        o = bin0 + bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        dt = np.dtype({5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}[a["componentType"]])
        return np.frombuffer(b[o:o + dt.itemsize * a["count"] * k], dtype=dt).reshape(-1, k)
    wyn = []
    for m in j["meshes"]:
        for pr in m["primitives"]:
            P = dane(pr["attributes"]["POSITION"], 3).astype(float)
            wyn.append(P)
            if "indices" in pr:
                I = dane(pr["indices"], 1).astype(int).reshape(-1, 3)
                for a_, b_ in ((0, 1), (1, 2), (2, 0)):
                    A, B = P[I[:, a_]], P[I[:, b_]]
                    L = np.linalg.norm(B - A, axis=1)
                    for A1, B1, L1 in zip(A[L > krok], B[L > krok], L[L > krok]):
                        t = np.linspace(0, 1, int(np.ceil(L1 / krok)) + 1)[1:-1, None]
                        wyn.append(A1 + (B1 - A1) * t)
    P = np.concatenate(wyn)
    _u, idx = np.unique(np.round(P / 0.03).astype(int), axis=0, return_index=True)
    return P[np.sort(idx)]


def _luk_na_postaci(p, id_):
    """(kość, punkty łuku w układzie stawu kości) — łuk puli (bryły bronie_klas) albo łuk gładki z siatki GLB
    (wynik/bronie_gladkie, korekta z bronie_gladkie: rodzaj „luk” albo własne pochylenie broni), jak w grze."""
    import numpy as np
    from swiat.postacie import chwyty as CH
    if id_ in LUKI_PULI:
        q = z_lukiem(p, id_)
        br = [b for b in KM._bryly(q) if b["zrodlo"] == id_]
        return br[0]["kosc"], np.concatenate([np.array(KM._siatka(b, 0.05)) for b in br])
    from swiat.postacie import bronie_gladkie as BG
    from swiat.postacie import pula_wojownika as PW
    zaczep, pos, ob = BG.korekta(id_)
    Rs, ts = PW._rama_korekty(p, zaczep, pos, ob)
    return p.zaczepy[zaczep]["kosc"], _punkty_glb(os.path.join(BG.WYNIK, id_ + ".glb")) @ Rs.T + ts


def kontrola_luku(modul, rasy=RASY_KONTROLI, luki=None, klipy_=KLIPY_LUKU, krok_klatek=1):
    """Klipy łuku Kota-Zwiadowcy klatka po klatce na ciałach ras ze świata (i gołym ciele odniesienia): każdy łuk gry
    (pula Lv 1–10 z bronie_klas i łuki gładkie Bagna i Dżungli z siatki GLB, z cięciwą) względem ciała (głowa, uszy,
    tułów, nogi, ogon, prawa łapa), najniższy punkt łuku nad ziemią, łapy (przedramię i dłoń) względem ciała. Zwraca
    {rasa: {klip: {"luk": (odstęp, bryła, łuk, klatka), "luk_miekkie": …, "ziemia": (y, łuk, klatka),
    "lapy": (odstęp, łapa→bryła, klatka), "lapy_miekkie": …}}}; odstęp < 0 = wchodzi. Miękkie = włosy i wąsy."""
    import copy
    import numpy as np
    from swiat.postacie import bronie_gladkie as BG
    from swiat.postacie import pula_wojownika as PW
    if luki is None:
        luki = [i for i in BG.AKTORZY if BG.AKTORZY[i]["chwyt"] == "luk"] + list(LUKI_PULI)
    odn = modul.odniesienie()
    lewa = ("LeftUpperArm", "LeftLowerArm", "LeftHand")
    prawa = ("RightUpperArm", "RightLowerArm", "RightHand")
    wynik = {}
    for rasa in rasy:
        if rasa == "golas":
            p = copy.deepcopy(odn)
            p.zalozone = []
        else:
            p = na_rasie(rasa, "zwiadowca", odn)
            p.zalozone = [z for z in p.zalozone if z[1] != ZACZEP_BRONI]
        p._bryly = None
        br = [b for b in KM._bryly(p) if b["zrodlo"] == "cialo"]
        lp = {i: _luk_na_postaci(p, i) for i in luki}
        lapy = {}
        for b in br:
            if b["kosc"] in ("LeftLowerArm", "LeftHand", "RightLowerArm", "RightHand"):
                lapy.setdefault(b["kosc"], []).append(np.array(KM._siatka(b, 0.05)))
        lapy = {k: np.concatenate(v) for k, v in lapy.items()}
        wynik[rasa] = {}
        for kl in p.klipy:
            if kl.nazwa not in klipy_:
                continue
            r = {"luk": (9.0, "", "", -1), "luk_miekkie": (9.0, "", "", -1), "ziemia": (9.0, "", -1),
                 "lapy": (9.0, "", -1), "lapy_miekkie": (9.0, "", -1)}
            for f in range(0, kl.dlugosc + 1, krok_klatek):
                W = {k: (np.asarray(v[0]), np.asarray(v[1])) for k, v in KM._fk(p, KM._poza_klatki(p, kl, f)).items()}

                def odstep(S, b):
                    Rk, tk = W[b["kosc"]]
                    return float(PW._odleglosc(b, (S - tk) @ Rk).min())
                for i, (kosc, P) in lp.items():
                    S = P @ W[kosc][0].T + W[kosc][1]
                    if S[:, 1].min() < r["ziemia"][0]:
                        r["ziemia"] = (round(float(S[:, 1].min()), 3), i, f)
                    for b in br:
                        if b["kosc"] in lewa:
                            continue
                        od = odstep(S, b)
                        klucz = "luk_miekkie" if b["n"].startswith(MIEKKIE) else "luk"
                        if od < r[klucz][0]:
                            r[klucz] = (round(od, 3), "%s (%s)" % (b["n"], b["kosc"]), i, f)
                for kosc, P in lapy.items():
                    S = P @ W[kosc][0].T + W[kosc][1]
                    for b in br:
                        if b["kosc"] in lewa + prawa or (kosc.startswith("Left") and b["kosc"].startswith("Right")):
                            continue
                        od = odstep(S, b)
                        klucz = "lapy_miekkie" if b["n"].startswith(MIEKKIE) else "lapy"
                        if od < r[klucz][0]:
                            r[klucz] = (round(od, 3), "%s→%s (%s)" % (kosc, b["n"], b["kosc"]), f)
            wynik[rasa][kl.nazwa] = r
    return wynik


def wypisz_kontrole_luku(wynik):
    for rasa, kl in wynik.items():
        print("=== ciało: %s" % rasa)
        for nazwa, r in kl.items():
            print("  %-10s łuk %+.2f %s %s kl.%d | włosy/wąsy %+.2f | ziemia %+.2f | łapy %+.2f %s kl.%d | "
                  "łapy-włosy %+.2f" % (nazwa, r["luk"][0], r["luk"][2], r["luk"][1], r["luk"][3],
                                        r["luk_miekkie"][0], r["ziemia"][0], r["lapy"][0], r["lapy"][1],
                                        r["lapy"][2], r["lapy_miekkie"][0]))


def chwile_sekundy(modul, p):
    """CHWILE modułu ({klip: klatka}) w sekundach — do opisu w README i raporcie."""
    fps = {k.nazwa: k.fps for k in p.klipy}
    return {k: round(v / float(fps[k]), 3) for k, v in modul.CHWILE.items()}


def glowna(modul):
    """Wspólne `python -B swiat/postacie/kot_<klasa>.py [--kontrola]` modułów klas."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = modul.zbuduj()[0]
    b, u = p.sprawdz()
    print(p.id, "części:", len(p.czesci), "kości:", len(p.kosci), "klipy:",
          ", ".join("%s %.2f s" % (k.nazwa, k.dlugosc / float(k.fps)) for k in p.klipy), "| błędy:", len(b))
    for x in b[:8]:
        print("  B", x)
    print("chwile (s):", chwile_sekundy(modul, p))
    if "--kontrola-luku" in sys.argv:          # klipy łuku Zwiadowcy: każdy łuk gry na każdym ciele rasy
        arg = sys.argv[1:]
        rasy = arg[arg.index("--rasy") + 1].split(",") if "--rasy" in arg else RASY_KONTROLI
        wypisz_kontrole_luku(kontrola_luku(modul, rasy=rasy))
        return
    if "--kontrola" in sys.argv:
        # --rasy czlowiek,elf — ciała kotów ras z świata (koty_wg_rzutow: większa głowa, włosy); pozostałe argumenty
        # bez „--” — wybrane klipy
        arg = sys.argv[1:]
        rasy = ["czlowiek"]
        if "--rasy" in arg:
            i = arg.index("--rasy")
            rasy = arg[i + 1].split(",")
            del arg[i:i + 2]
        bron_ = None
        if "--bron" in arg:        # --bron kot_rycerz_targowy_miecz — broń z puli (chwyt z chwyty.py) zamiast startowej
            i = arg.index("--bron")
            bron_ = arg[i + 1]
            del arg[i:i + 2]
        wybrane = [a for a in arg if not a.startswith("--")] or None
        zle = 0
        for r in rasy:
            print("=== ciało: kot rasy %s (świat) z bronią %s i klipami walki" % (r, bron_ or "startową"))
            zle += wypisz_kontrole(kontrola(na_rasie(r, modul.KLASA, modul.odniesienie(), bron_), klipy_=wybrane,
                                            ziemia_od={"upadek": KM.UPADEK_LOT[0][2]}))
        sys.exit(1 if zle or b else 0)


def bron_puli(id_):
    """(akcesorium, rodzaj chwytu) broni z puli Lv 1–10 po id: miecze Wojownika (pula_wojownika) albo bronie Maga
    i Zwiadowcy (bronie_klas)."""
    if id_.startswith("kot_rycerz_"):
        from swiat.postacie import pula_wojownika as PW
        zestaw = id_[len("kot_rycerz_"):-len("_miecz")]
        akc = PW.przedmioty(zestaw)[PW.RZECZY.index("miecz")].segmenty[0]["akc"]
        return akc, PW.CHWYT_BRONI[zestaw]
    from swiat.postacie import bronie_klas as BK
    wpis = next(b for b in BK.BRONIE if b[0] == id_)
    return next(a for a in BK.akcesoria() if a.id == id_), wpis[3]


def na_rasie(rasa, klasa, odn, bron_=None):
    """Kot rasy ze świata (swiat/postacie/koty_wg_rzutow.py — te bryły przenosi walka na aktora) z bronią klasy
    (albo bronią z puli `bron_` na korekcie kota jej rodzaju chwytu — jak w grze) i klipami walki: na nim kontrola
    przenikania (głowa kotów ras jest większa niż Kota-Maga, są włosy)."""
    from swiat.postacie import koty_wg_rzutow as KR
    p = KR.zbuduj_kota(rasa)
    p.klipy = []
    if bron_:
        from swiat.postacie import chwyty as CH
        akc, chwyt = bron_puli(bron_)
        zaczep, pos, ob = CH.KOREKTY_KOTA[chwyt]
        if zaczep != ZACZEP_BRONI:
            raise ValueError("broń %s (chwyt %s) nie jest w prawej łapie" % (bron_, chwyt))
        p.zaloz(akc, zaczep=zaczep, pos=pos, obrot=ob)
    else:
        zaloz_bron(p, klasa)
    return KM.kopiuj_klipy(odn, p)
