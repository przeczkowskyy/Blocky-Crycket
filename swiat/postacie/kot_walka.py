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
--kontrola` (broń w głowie, uszach, tułowiu i nogach, łapa w głowie, broń pod ziemią).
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


def _kostur_bokiem(p, pz, cel, os, przod=None, biegun=(-1, -1, 0)):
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


def petla(k, pz, cykle):
    """Klip zapętlony z kluczem w każdej klatce: poza `pz` (wynik KM._poza) + suma drgań sinusoidalnych `cykle`."""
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
        for n in KM.KOSCI:
            k.klucz(f, n, obrot=tuple(round(v, 3) for v in ob[n]), wyg="liniowo")
        k.klucz(f, "LowerTorso", przes=tuple(round(v, 4) for v in pr), wyg="liniowo")
    return k


def spoczynek_i_chod(p, poza_bazowa, chod_dl=20, idle_dl=60):
    """Spoczynek (pętla 2 s, oddech Kota-Maga) na pozie bazowej klasy i chód (pętla, kroki Kota-Maga) z tym samym
    trzymaniem broni; poza bazowa = funkcja (p, nogi_proste) -> wynik KM._poza z ustawionymi łapami."""
    petla(p.klip("idle", idle_dl, petla=True), poza_bazowa(p, False), ODDECH)
    petla(p.klip("chod", chod_dl, petla=True), poza_bazowa(p, True), KROKI)


def wspolne(p):
    """Klipy Kota-Maga liczone na tej postaci (po spoczynku — biorą z niego pozę początku i końca)."""
    KM.wiwat(p)
    KM.unik(p)
    KM.trafienie(p)
    KM.upadek(p)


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


def kontrola(p, margines=0.06, krok=0.15, klipy_=None, ziemia_od=None):
    """Liczbowa kontrola klipów z kluczem w każdej klatce: broń (bryły na StaffPivot) w ciele (głowa, uszy, tułów,
    nogi, lewa łapa, ogon) głębiej niż `margines`, łapy w głowie i uszach, broń pod ziemią (> margines) poza
    upadkiem od klatki `ziemia_od` (broń leży na ziemi). Zwraca {klip: [(klatka, co, w czym, głębokość)]}."""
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
            for zestaw, kosci, co in ((bron_, CIALO_BRONI, "bron"), (lapy, GLOWA, "lapa")):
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
    if "--kontrola" in sys.argv:
        # --rasy czlowiek,elf — ciała kotów ras z świata (koty_wg_rzutow: większa głowa, włosy); pozostałe argumenty
        # bez „--” — wybrane klipy
        arg = sys.argv[1:]
        rasy = ["czlowiek"]
        if "--rasy" in arg:
            i = arg.index("--rasy")
            rasy = arg[i + 1].split(",")
            del arg[i:i + 2]
        wybrane = [a for a in arg if not a.startswith("--")] or None
        zle = 0
        for r in rasy:
            print("=== ciało: kot rasy %s (świat) z bronią i klipami walki" % r)
            zle += wypisz_kontrole(kontrola(na_rasie(r, modul.KLASA, modul.odniesienie()), klipy_=wybrane,
                                            ziemia_od={"upadek": KM.UPADEK_LOT[0][2]}))
        sys.exit(1 if zle or b else 0)


def na_rasie(rasa, klasa, odn):
    """Kot rasy ze świata (swiat/postacie/koty_wg_rzutow.py — te bryły przenosi walka na aktora) z bronią klasy
    i klipami walki: na nim kontrola przenikania (głowa kotów ras jest większa niż Kota-Maga, są włosy)."""
    from swiat.postacie import koty_wg_rzutow as KR
    p = KR.zbuduj_kota(rasa)
    p.klipy = []
    zaloz_bron(p, klasa)
    return KM.kopiuj_klipy(odn, p)
