# -*- coding: utf-8 -*-
"""KLUCZE BRAM KRAIN — klucz, kłódka i ogniwo łańcucha dla Bramy Leśnej, Bagiennej i Dżunglowej (9 modeli) oraz klucz
Bramy Pustyni (17.12, bez arkusza: pierścień słońca z klepsydrą Strażnika; kłódka i ogniwo Pustyni jeszcze z klocków).
Status: propozycja. Wzór wyglądu: arkusze Pawła z 29.11.2026, assets/refs/klucze/ (opis w CZYTAJ.md):
  Las     — klucz z gałązki z sękami, główka-żołądź w rozwidleniu, złota obrączka, dwa zęby ze złotymi okuciami;
            kłódka-żołądź (brązowa łupina, złota czapeczka, srebrny pałąk, złota tarczka-liść z dziurką);
            ciemne stalowe ogniwa z kępkami mchu;
  Bagno   — omszały ciemnozielony trzon, główka-liść lilii z wycięciem i latarenką z turkusowym ognikiem (tylko
            z przodu), pałki wodne i liście przywiązane pnączem, wyszczerbione zęby z kapiącym turkusowym szlamem;
            kłódka-żaba z ciemnego żelaza (wyłupiaste oczy, uśmiech, dziurka w pysku, mech na pałąku);
            zardzewiałe ogniwa ze zwisającym zielonym szlamem;
  Dżungla — złota kanciasta głowa bożka z turkusowymi oczami i pióropuszem z trzech piór (twarz tylko z przodu),
            trzon z popękanego kamienia opleciony lianą, złoty koniec z zębami jak schodki piramidy; kamienna
            kłódka ze złotym pałąkiem, oplecionym złotym wężem, turkusowy klejnot nad dziurką; złote ogniwa z zygzakiem.

Układy (1 jednostka = 1 stud, Y w górę, przód +Z — konwencje biblioteki):
  - KLUCZ = akcesorium na zaczepie dłoni (RightGripAttachment, jak bronie): (0, 0, 0) = środek chwytu na trzonie,
    główka w +Y, czubek (koniec wchodzący w zamek) w −Y na wysokości KLUCZ_CZUBEK, zęby ku +X, lico (twarz bożka,
    latarenka, żołądź) ku +Z. Długość ok. 2,3 studa — czytelny z daleka i w łapie kota (komiksowo duży).
  - KŁÓDKA: (0, 0, 0) = dziurka na przedniej ściance (przód +Z), pałąk w +Y. Ok. 1,7 × 2,6 studa.
  - OGNIWO: (0, 0, 0) = środek ogniwa, ogniwo leży w płaszczyźnie XY, dłuższe w Y (OGNIWO_DL), grubość pręta
    OGNIWO_GR — scenka bramy układa je co OGNIWO_KROK, na przemian obrócone o 90° wokół Y.
Do gry: przebuduj.py (GLB/FBX, ikony, plansze) → klucze_bram_roblox.py (zasoby Model, ReplicatedStorage/KluczeBram).

    python -B swiat/postacie/klucze_bram.py                      # lista: bryły, części Roblox, wymiary
    python -B swiat/postacie/przebuduj.py klucze_bram --bez-filmow  # GLB/FBX, ikony, plansza porównania
    python -B swiat/postacie/klucze_bram.py --plansza <plik.png>  # plansza arkusz → modele (po przebudowie)
"""
import math
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if __package__ in (None, ""):
    sys.path.insert(0, REPO)

from swiat.postacie.biblioteka.postac import Akcesorium  # noqa: E402

ID = "klucze_bram"
FILMY = []
WYNIK = os.path.join(TU, "wynik", ID)
KRAINY = ("las", "bagno", "dzungla")          # krainy z arkuszami (plansza porównania); Pustynia ma na razie sam klucz
ARKUSZE = {"las": "klucz_las_arkusz.png", "bagno": "klucz_bagno_arkusz.jpg", "dzungla": "klucz_dzungla_arkusz.jpg"}
NAZWY = {"las": "Forest", "bagno": "Swamp", "dzungla": "Jungle"}
KLUCZ_CZUBEK = -1.05          # y czubka klucza (koniec wchodzący w dziurkę)
OGNIWO_DL, OGNIWO_SZ, OGNIWO_GR = 0.95, 0.6, 0.16
OGNIWO_KROK = OGNIWO_DL - 2 * OGNIWO_GR + 0.02    # odstęp środków kolejnych ogniw w łańcuchu

PALETA = {
    # Las
    "kora": "8A5A2E", "kora_ciemna": "5C3A1C", "kora_jasna": "B07A45", "zoladz": "E9B23A", "zoladz_jasny": "F8D46A",
    "czapka": "B07A2A", "czapka_ciemna": "84571C", "lisc": "7CC055", "lisc_ciemny": "4E9A3A", "zloto": "F2C230",
    "zloto_ciemne": "C38E1C", "srebro": "B9C3D0", "srebro_cien": "7F8A9A", "lupina": "8E5A30", "lupina_ciemna": "6A3E1E",
    "stal_ciemna": "4A4F5C", "stal_jasna": "6E7484", "mech": "6DB547", "mech_ciemny": "3F8A33", "tusz": "1B1625",
    # Bagno
    "lilia": "3E9A4A", "lilia_jasna": "62C060", "lilia_ciemna": "2A6E36", "trzon_bagno": "2F4A3A", "trzon_bagno_j": "466A50",
    "zelazo": "3A4040", "zelazo_j": "596262", "ognik": "47F0D8", "ognik_jasny": "C8FFF6", "palka": "7A4A2A",
    "trzcina": "5FA84A", "szlam": "4FD9C0", "rdza": "7A4A32", "rdza_j": "9A6440", "szlam_ziel": "6CC04A",
    "oko": "F0E6C0",
    # Dżungla
    "zloto_b": "F2C230", "zloto_b_ciemne": "C99520", "zloto_b_jasne": "FFE27A", "turkus": "3FE7E2",
    "kamien": "D8C49A", "kamien_cien": "B09A6E", "kamien_ciemny": "8A7650", "liana": "4FA83E", "liana_ciemna": "2E7A2A",
    "pioro_cz": "D9422E", "pioro_po": "F08C2A", "pioro_zo": "F6B23A",
    # Pustynia (bez arkusza Pawła — motyw słońca Little Sphinx i klepsydry Strażnika, Paweł 17.12)
    "piaskowiec": "D9A35E", "piaskowiec_cien": "B07A3E", "piaskowiec_jasny": "F2CF94", "szklo_p": "8FF0E8",
    "piasek_zloty": "FFC94A",
}


# --------------------------------------------------------------------------- pomocnicze
def _kierunek(p0, p1):
    """(długość, obrót) bryły, której oś +Y biegnie od p0 do p1 (jak bronie_klas._kierunek)."""
    d = [p1[i] - p0[i] for i in range(3)]
    dl = math.sqrt(sum(v * v for v in d))
    if abs(d[2]) < 1e-9:
        return dl, (0.0, 0.0, -math.degrees(math.atan2(d[0], d[1])))
    a = math.degrees(math.acos(max(-1.0, min(1.0, d[1] / dl))))
    b = math.degrees(math.atan2(d[0], d[2]))
    return dl, (a, b, 0.0)


def _pret(a, nazwa, p0, p1, gr, kolor, mat="matowy", ksztalt="walec", glab=None, segm=6, staw=False, zapas=0.0):
    dl, rot = _kierunek(p0, p1)
    s = [(p0[i] + p1[i]) / 2 for i in range(3)]
    if ksztalt == "walec":
        a.walec(nazwa, s, (gr, dl + 2 * zapas, gr), kolor, mat, rot=rot, segm=segm, faza=0.0)
    else:
        a.blok(nazwa, s, (gr, dl + 2 * zapas, glab if glab is not None else gr), kolor, mat, rot=rot, faza=0.0)
    if staw:
        a.kula(nazwa + " staw", p1, (gr, gr, gr), kolor, mat, segm=segm)


def _luk(a, nazwa, srodek, r, kat0, kat1, n, gr, kolor, mat="metal", z=0.0, ksztalt="walec", glab=None):
    """Łuk w płaszczyźnie XY (kąty w stopniach od +X przeciwnie do zegara) z n odcinków, kule w zgięciach."""
    pkt = []
    for i in range(n + 1):
        f = math.radians(kat0 + (kat1 - kat0) * i / n)
        pkt.append((srodek[0] + r * math.cos(f), srodek[1] + r * math.sin(f), z))
    for i in range(n):
        _pret(a, "%s %d" % (nazwa, i), pkt[i], pkt[i + 1], gr, kolor, mat, ksztalt=ksztalt, glab=glab,
              staw=(i < n - 1 and ksztalt == "walec"), zapas=0.01)
    return pkt


def _ogniwo_ksztalt(a, nazwa, kolor, mat="metal", dl=OGNIWO_DL, sz=OGNIWO_SZ, gr=OGNIWO_GR):
    """Owalne ogniwo w płaszczyźnie XY: dwa proste boki i dwa półokręgi."""
    r = (sz - gr) / 2
    h = dl / 2 - gr / 2 - r
    for zn in (1, -1):
        a.walec("%s bok %+d" % (nazwa, zn), (zn * r, 0, 0), (gr, 2 * h + 0.02, gr), kolor, mat, segm=8, faza=0.0)
    _luk(a, nazwa + " gora", (0, h, 0), r, 0, 180, 5, gr, kolor, mat)
    _luk(a, nazwa + " dol", (0, -h, 0), r, 180, 360, 5, gr, kolor, mat)
    return r, h


def _akc(id_, nazwa, zaczep, ikona_obrot):
    typ = "Bron" if zaczep == "RightGripAttachment" else "Inne"
    return Akcesorium(id_, nazwa, zaczep=zaczep, typ=typ, paleta=PALETA, ikona_obrot=ikona_obrot, przymierz=False)


def _zeby_klucza(a, kolor, mat, okucie=None, mat_ok="metal", y0=-0.82, schodki=False, szlam=None):
    """Zęby ku +X przy dolnym końcu trzonu (y0 = środek zębów)."""
    if schodki:                                          # Dżungla: trzy stopnie piramidy
        for i, (x, h) in enumerate(((0.2, 0.5), (0.36, 0.34), (0.52, 0.18))):
            a.blok("Zab stopien %d" % i, (x, y0 - 0.1 + h / 2 - 0.15, 0), (0.17, h, 0.2), kolor, mat, faza=0.02)
        return
    for i, y in enumerate((y0 + 0.13, y0 - 0.13)):
        a.blok("Zab %d" % i, (0.25, y, 0), (0.36, 0.16, 0.18), kolor, mat, faza=0.03)
        if okucie:
            a.blok("Zab okucie %d" % i, (0.45, y, 0), (0.1, 0.2, 0.22), okucie, mat_ok, faza=0.02)
        if szlam:
            a.kula("Szlam %d" % i, (0.33 - 0.1 * i, y - 0.12, 0.04), (0.08, 0.18, 0.08), szlam, "poswiata", segm=6)
            a.kula("Szlam kropla %d" % i, (0.33 - 0.1 * i, y - 0.25, 0.04), (0.07, 0.08, 0.07), szlam, "poswiata",
                   segm=6)
    a.blok("Zab lacznik", (0.12, y0, 0), (0.12, 0.42, 0.18), kolor, mat, faza=0.02)


# --------------------------------------------------------------------------- LAS
def klucz_las():
    a = _akc("klucz_las", "Forest Gate Key", "RightGripAttachment", (0, 0, -35))
    # trzon z gałązki: lekko krzywy, z sękiem i ułamaną gałązką po lewej
    pkt = [(0.0, KLUCZ_CZUBEK, 0.0), (0.02, -0.4, 0.0), (-0.02, 0.15, 0.01), (0.0, 0.62, 0.0)]
    for i in range(len(pkt) - 1):
        _pret(a, "Galaz %d" % i, pkt[i], pkt[i + 1], 0.24, "kora", staw=i < len(pkt) - 2, zapas=0.01)
    a.walec("Galaz ciecie", (0.0, KLUCZ_CZUBEK - 0.01, 0.0), (0.2, 0.03, 0.2), "kora_jasna", "matowy", segm=6, faza=0.0)
    for i, y in enumerate((-0.55, 0.0, 0.4)):
        a.walec("Kora slad %d" % i, (0.0, y, 0.0), (0.25, 0.04, 0.25), "kora_ciemna", "matowy", rot=(0, 30 * i, 6 - 6 * i),
                segm=6, faza=0.0)
    _pret(a, "Galazka", (-0.06, 0.3, 0.0), (-0.24, 0.46, 0.0), 0.11, "kora", staw=False)
    a.walec("Galazka ciecie", (-0.25, 0.47, 0.0), (0.09, 0.03, 0.09), "kora_jasna", "matowy", rot=(0, 0, 48), segm=6,
            faza=0.0)
    a.kula("Sek", (0.12, -0.1, 0.04), (0.1, 0.14, 0.1), "kora_ciemna", "matowy", segm=6)
    _zeby_klucza(a, "kora", "matowy", okucie="zloto", y0=-0.78)
    # złota obrączka i rozwidlenie trzymające żołądź
    a.walec("Obraczka", (0.0, 0.62, 0.0), (0.34, 0.1, 0.34), "zloto", "metal", segm=8, faza=0.0)
    a.walec("Obraczka rant", (0.0, 0.56, 0.0), (0.3, 0.04, 0.3), "zloto_ciemne", "metal", segm=8, faza=0.0)
    for zn in (1, -1):
        _pret(a, "Widelki %+d" % zn, (zn * 0.05, 0.66, 0.0), (zn * 0.3, 0.92, 0.0), 0.15, "kora", staw=True, zapas=0.01)
        _pret(a, "Widelki gora %+d" % zn, (zn * 0.3, 0.92, 0.0), (zn * 0.27, 1.14, 0.03), 0.13, "kora")
    # żołądź: łupina, czapeczka z kratką, ogonek i listek
    a.kula("Zoladz", (0.0, 0.98, 0.0), (0.58, 0.7, 0.56), "zoladz", "polysk", segm=12)
    a.kula("Zoladz blysk", (-0.12, 1.0, 0.25), (0.12, 0.2, 0.07), "zoladz_jasny", "polysk", segm=6)
    a.kula("Zoladz czubek", (0.0, 0.64, 0.0), (0.09, 0.09, 0.09), "czapka_ciemna", "matowy", segm=6)
    a.kula("Czapka", (0.0, 1.32, 0.0), (0.66, 0.3, 0.64), "czapka", "matowy", segm=12)
    for i in range(3):
        a.walec("Czapka kratka %d" % i, (0.0, 1.27 + 0.06 * i, 0.0), (0.66 - 0.1 * i, 0.03, 0.64 - 0.1 * i),
                "czapka_ciemna", "matowy", segm=12, faza=0.0)
    a.walec("Ogonek", (0.0, 1.5, 0.0), (0.07, 0.16, 0.07), "kora_ciemna", "matowy", segm=6, faza=0.0)
    with a.uklad(pos=(0.04, 1.54, 0.0), obrot=(0, 0, -55)):
        a.kula("Listek", (0.0, 0.13, 0.0), (0.12, 0.28, 0.05), "lisc", "matowy", segm=6)
        a.blok("Listek zylka", (0.0, 0.13, 0.026), (0.025, 0.24, 0.02), "lisc_ciemny", "matowy", faza=0.0)
    return a


def klodka_las():
    a = _akc("klodka_las", "Forest Padlock", "KlodkaAttachment", (0, 25, 0))
    # łupina żołędzia (dziurka na przedniej ściance: z = 0)
    a.kula("Lupina", (0.0, -0.35, -0.5), (1.5, 1.45, 1.02), "lupina", "matowy", segm=12)
    a.kula("Lupina czubek", (0.0, -1.05, -0.5), (0.18, 0.18, 0.18), "lupina_ciemna", "matowy", segm=6)
    for i, kat in enumerate((-50, -20, 20, 50)):
        with a.uklad(pos=(0.0, -0.35, -0.5), obrot=(0, kat, 0)):
            a.blok("Lupina slad %d" % i, (0.0, -0.1, 0.49), (0.03, 0.9, 0.03), "lupina_ciemna", "matowy", faza=0.0)
    # czapeczka ze złota z kratką i ogonkiem
    a.kula("Czapka", (0.0, 0.38, -0.5), (1.72, 0.84, 1.2), "zloto", "metal", segm=12)
    a.walec("Czapka rant", (0.0, 0.18, -0.5), (1.66, 0.12, 1.16), "zloto_ciemne", "metal", segm=12, faza=0.0)
    a.walec("Czapka ogonek", (0.0, 0.86, -0.5), (0.18, 0.2, 0.18), "zloto_ciemne", "metal", segm=8, faza=0.0)
    a.kula("Czapka blysk", (-0.4, 0.55, 0.0), (0.26, 0.12, 0.06), "zoladz_jasny", "polysk", segm=6)
    # srebrny pałąk
    for zn in (1, -1):
        a.walec("Palak bok %+d" % zn, (zn * 0.42, 1.02, -0.5), (0.2, 0.42, 0.2), "srebro", "metal", segm=8, faza=0.0)
    _luk(a, "Palak luk", (0.0, 1.23, 0.0), 0.42, 0, 180, 6, 0.2, "srebro", "metal", z=-0.5)
    # złota tarczka w kształcie liścia z dziurką
    a.kula("Tarczka", (0.0, -0.32, 0.0), (0.56, 0.82, 0.1), "zloto", "metal", segm=8)
    a.blok("Tarczka zylka", (0.0, -0.06, 0.05), (0.03, 0.2, 0.02), "zloto_ciemne", "metal", faza=0.0)
    a.blok("Tarczka zylka dol", (0.0, -0.62, 0.05), (0.03, 0.16, 0.02), "zloto_ciemne", "metal", faza=0.0)
    a.walec("Dziurka", (0.0, 0.0 - 0.18, 0.04), (0.17, 0.06, 0.17), "tusz", "matowy", rot=(90, 0, 0), segm=8, faza=0.0)
    a.blok("Dziurka szpara", (0.0, -0.33, 0.04), (0.09, 0.22, 0.06), "tusz", "matowy", faza=0.0)
    return a


def ogniwo_las():
    a = _akc("ogniwo_las", "Forest Chain Link", "OgniwoAttachment", (20, 30, 0))
    _ogniwo_ksztalt(a, "Ogniwo", "stal_ciemna")
    a.kula("Mech 0", (0.22, 0.2, 0.06), (0.16, 0.12, 0.12), "mech", "matowy", segm=6)
    a.kula("Mech 1", (-0.2, -0.24, 0.05), (0.14, 0.1, 0.12), "mech_ciemny", "matowy", segm=6)
    a.kula("Blysk", (-0.22, 0.12, 0.07), (0.05, 0.14, 0.04), "stal_jasna", "metal", segm=6)
    return a


# --------------------------------------------------------------------------- BAGNO
def klucz_bagno():
    a = _akc("klucz_bagno", "Swamp Gate Key", "RightGripAttachment", (0, 0, -35))
    a.walec("Trzon", (0.0, (KLUCZ_CZUBEK + 0.62) / 2, 0.0), (0.22, 0.62 - KLUCZ_CZUBEK, 0.22), "trzon_bagno", "matowy",
            segm=8, faza=0.0)
    for i, (y, x) in enumerate(((-0.55, 0.08), (-0.1, -0.09), (0.32, 0.07))):
        a.kula("Mech %d" % i, (x, y, 0.08), (0.14, 0.2, 0.08), "trzon_bagno_j", "matowy", segm=6)
    _zeby_klucza(a, "trzon_bagno", "matowy", y0=-0.8, szlam="szlam")
    a.blok("Zab wyszczerbienie", (0.32, -0.8, 0.0), (0.1, 0.1, 0.2), "trzon_bagno_j", "matowy", faza=0.0)
    # pnącze i pałki wodne z liśćmi po bokach
    for i, y in enumerate((-0.32, 0.36)):
        a.walec("Pnacze %d" % i, (0.0, y, 0.0), (0.27, 0.07, 0.27), "lilia", "matowy", rot=(0, 0, 12 - 24 * i), segm=8,
                faza=0.0)
    _pret(a, "Pnacze skos", (-0.12, -0.3, 0.12), (0.12, 0.34, 0.12), 0.05, "lilia")
    for zn in (1, -1):
        _pret(a, "Palka lodyga %+d" % zn, (zn * 0.06, -0.35, 0.02), (zn * 0.3, 0.32, 0.02), 0.04, "trzcina")
        a.kula("Palka %+d" % zn, (zn * 0.33, 0.42, 0.02), (0.1, 0.3, 0.1), "palka", "matowy", segm=6,
               rot=(0, 0, -zn * 18))
        with a.uklad(pos=(zn * 0.08, -0.32, 0.03), obrot=(0, 0, -zn * 52)):
            a.kula("Lisc %+d" % zn, (0.0, 0.16, 0.0), (0.06, 0.34, 0.05), "trzcina", "matowy", segm=6)
    # główka: liść lilii (płaski krąg z wycięciem od dołu) i latarenka z ognikiem z przodu
    with a.uklad(pos=(0.0, 1.06, 0.0)):
        a.walec("Lilia", (0.0, 0.0, 0.0), (0.96, 0.1, 0.96), "lilia", "polysk", rot=(90, 0, 0), segm=16, faza=0.0)
        a.walec("Lilia tyl", (0.0, 0.0, -0.055), (0.9, 0.02, 0.9), "lilia_ciemna", "matowy", rot=(90, 0, 0), segm=16,
                faza=0.0)
        a.klin("Lilia wyciecie", (0.0, -0.36, 0.0), (0.12, 0.26, 0.13), "trzon_bagno", "matowy", rot=(0, 0, 0), faza=0.0)
        for i in range(6):
            with a.uklad(obrot=(0, 0, 30 + i * 60)):
                a.blok("Lilia zylka %d" % i, (0.0, 0.22, 0.055), (0.03, 0.32, 0.02), "lilia_jasna", "matowy", faza=0.0)
        a.kula("Lilia blysk", (-0.25, 0.22, 0.058), (0.14, 0.08, 0.02), "lilia_jasna", "polysk", segm=6)
        with a.uklad(pos=(0.0, 0.02, 0.15)):
            a.blok("Latarnia kolko", (0.0, 0.28, 0.0), (0.04, 0.1, 0.1), "zelazo", "metal", faza=0.0)
            a.ostroslup("Latarnia daszek", (0.0, 0.18, 0.0), (0.26, 0.1, 0.26), "zelazo", "metal", gora=(0.06, 0.06),
                        faza=0.0)
            a.blok("Latarnia gora", (0.0, 0.12, 0.0), (0.26, 0.05, 0.26), "zelazo", "metal", faza=0.0)
            for i, (x, z) in enumerate(((0.11, 0.11), (-0.11, 0.11), (0.11, -0.11), (-0.11, -0.11))):
                a.blok("Latarnia slupek %d" % i, (x, -0.04, z), (0.04, 0.3, 0.04), "zelazo", "metal", faza=0.0)
            a.blok("Szybka", (0.0, -0.04, 0.0), (0.2, 0.28, 0.2), "ognik", "poswiata", faza=0.0)
            a.kula("Ognik", (0.0, -0.04, 0.0), (0.17, 0.22, 0.17), "ognik_jasny", "swiecacy", segm=8)
            a.blok("Latarnia podstawa", (0.0, -0.21, 0.0), (0.26, 0.06, 0.26), "zelazo", "metal", faza=0.0)
    return a


def klodka_bagno():
    a = _akc("klodka_bagno", "Swamp Padlock", "KlodkaAttachment", (0, 25, 0))
    # żaba z żelaza: korpus, oczy na czubku, szeroki uśmiech, dziurka w pysku
    a.kula("Zaba", (0.0, -0.3, -0.5), (1.62, 1.3, 1.02), "zelazo", "metal", segm=12)
    a.kula("Zaba brzuch", (0.0, -0.62, -0.18), (1.0, 0.62, 0.5), "zelazo_j", "metal", segm=10)
    for zn in (1, -1):
        a.kula("Oko %+d" % zn, (zn * 0.42, 0.3, -0.3), (0.5, 0.5, 0.46), "zelazo", "metal", segm=10)
        a.kula("Oko bialko %+d" % zn, (zn * 0.42, 0.32, -0.08), (0.34, 0.34, 0.1), "oko", "polysk", segm=8)
        a.kula("Oko zrenica %+d" % zn, (zn * 0.4, 0.3, -0.02), (0.16, 0.2, 0.06), "tusz", "polysk", segm=6)
        a.kula("Oko blysk %+d" % zn, (zn * 0.36, 0.38, 0.01), (0.06, 0.06, 0.02), "oko", "polysk", segm=6)
        a.kula("Nozdrze %+d" % zn, (zn * 0.12, 0.0, 0.0), (0.06, 0.05, 0.04), "tusz", "matowy", segm=6)
        a.kula("Lapka %+d" % zn, (zn * 0.62, -0.92, -0.2), (0.38, 0.18, 0.32), "zelazo", "metal", segm=8)
    for i, (x, y, kat) in enumerate(((-0.32, -0.14, -16), (0.0, -0.2, 0), (0.32, -0.14, 16))):
        a.blok("Usmiech %d" % i, (x, y, 0.0), (0.36, 0.05, 0.05), "tusz", "matowy", rot=(0, 0, kat), faza=0.0)
    a.walec("Dziurka", (0.0, -0.42, 0.0), (0.16, 0.06, 0.16), "tusz", "matowy", rot=(90, 0, 0), segm=8, faza=0.0)
    a.blok("Dziurka szpara", (0.0, -0.55, 0.0), (0.08, 0.2, 0.06), "tusz", "matowy", faza=0.0)
    # pałąk z mchem
    for zn in (1, -1):
        a.walec("Palak bok %+d" % zn, (zn * 0.42, 0.82, -0.62), (0.2, 0.5, 0.2), "zelazo", "metal", segm=8, faza=0.0)
    _luk(a, "Palak luk", (0.0, 1.06, 0.0), 0.42, 0, 180, 6, 0.2, "zelazo", "metal", z=-0.62)
    for i, (x, y) in enumerate(((-0.3, 1.38), (0.12, 1.5), (0.4, 1.2))):
        a.kula("Mech %d" % i, (x, y, -0.5), (0.2, 0.12, 0.2), "mech", "matowy", segm=6)
    a.kula("Mech glowa", (-0.5, 0.05, -0.1), (0.3, 0.12, 0.2), "mech", "matowy", segm=6)
    return a


def ogniwo_bagno():
    a = _akc("ogniwo_bagno", "Swamp Chain Link", "OgniwoAttachment", (20, 30, 0))
    _ogniwo_ksztalt(a, "Ogniwo", "rdza")
    a.kula("Rdza plama", (0.22, 0.1, 0.06), (0.1, 0.2, 0.08), "rdza_j", "matowy", segm=6)
    for i, (x, dl) in enumerate(((-0.2, 0.32), (0.12, 0.22))):
        a.kula("Szlam %d" % i, (x, -0.38 - dl / 2, 0.02), (0.1, dl, 0.08), "szlam_ziel", "poswiata", segm=6)
        a.kula("Szlam kropla %d" % i, (x, -0.42 - dl, 0.02), (0.08, 0.09, 0.08), "szlam_ziel", "poswiata", segm=6)
    return a


# --------------------------------------------------------------------------- DŻUNGLA
def klucz_dzungla():
    a = _akc("klucz_dzungla", "Jungle Gate Key", "RightGripAttachment", (0, -20, -35))
    # złoty koniec z zębami-schodkami
    a.blok("Koniec", (0.0, (KLUCZ_CZUBEK - 0.36) / 2, 0.0), (0.26, -0.36 - KLUCZ_CZUBEK, 0.26), "zloto_b", "metal",
           faza=0.03)
    _zeby_klucza(a, "zloto_b", "metal", y0=-0.82, schodki=True)
    # kamienny trzon z pęknięciami, kamienne obręcze, liana na skos
    a.blok("Obrecz dol", (0.0, -0.36, 0.0), (0.36, 0.14, 0.36), "kamien_cien", "matowy", faza=0.03)
    a.blok("Trzon", (0.0, 0.12, 0.0), (0.26, 0.84, 0.26), "kamien", "matowy", faza=0.03)
    for i, (x, y, kat) in enumerate(((0.05, 0.0, 20), (-0.04, 0.32, -30))):
        a.blok("Pekniecie %d" % i, (x, y, 0.135), (0.025, 0.16, 0.02), "kamien_ciemny", "matowy", rot=(0, 0, kat),
               faza=0.0)
    a.blok("Obrecz gora", (0.0, 0.58, 0.0), (0.36, 0.12, 0.36), "kamien_cien", "matowy", faza=0.03)
    for i, (y0, y1) in enumerate(((-0.24, 0.12), (0.12, 0.46))):
        zn = 1 if i % 2 == 0 else -1
        _pret(a, "Liana %d" % i, (zn * 0.15, y0, 0.15), (-zn * 0.15, y1, 0.15), 0.06, "liana", zapas=0.02)
        _pret(a, "Liana tyl %d" % i, (-zn * 0.15, y0 + 0.06, -0.15), (zn * 0.15, y1 + 0.06, -0.15), 0.06, "liana_ciemna",
              zapas=0.02)
    a.kula("Liana listek", (0.17, 0.32, 0.12), (0.06, 0.16, 0.05), "liana", "matowy", rot=(0, 0, -40), segm=6)
    # szyja i złota głowa bożka (twarz tylko z przodu)
    a.blok("Szyja", (0.0, 0.7, 0.0), (0.32, 0.12, 0.3), "zloto_b_ciemne", "metal", faza=0.02)
    with a.uklad(pos=(0.0, 1.06, 0.0)):
        a.blok("Glowa", (0.0, 0.0, 0.0), (0.72, 0.62, 0.48), "zloto_b", "metal", faza=0.06)
        for zn in (1, -1):
            a.blok("Ucho %+d" % zn, (zn * 0.42, 0.0, -0.02), (0.14, 0.32, 0.22), "zloto_b_ciemne", "metal", faza=0.03)
            a.blok("Oko oprawa %+d" % zn, (zn * 0.17, 0.07, 0.245), (0.22, 0.16, 0.03), "zloto_b_ciemne", "metal",
                   faza=0.0)
            a.blok("Oko %+d" % zn, (zn * 0.17, 0.07, 0.262), (0.15, 0.1, 0.03), "turkus", "swiecacy", faza=0.0)
        a.blok("Brwi", (0.0, 0.19, 0.25), (0.6, 0.07, 0.04), "zloto_b_ciemne", "metal", faza=0.0)
        a.blok("Nos", (0.0, -0.04, 0.27), (0.12, 0.2, 0.08), "zloto_b_ciemne", "metal", faza=0.02)
        a.blok("Usta", (0.0, -0.19, 0.255), (0.34, 0.08, 0.04), "zloto_b_ciemne", "metal", faza=0.0)
        a.blok("Broda", (0.0, -0.27, 0.22), (0.4, 0.07, 0.06), "zloto_b_jasne", "metal", faza=0.0)
        a.blok("Blysk", (-0.24, 0.24, 0.245), (0.12, 0.05, 0.02), "zloto_b_jasne", "polysk", faza=0.0)
        # pióropusz z trzech piór
        for i, (kat, kol, dl) in enumerate(((22, "pioro_cz", 0.5), (0, "pioro_po", 0.58), (-22, "pioro_cz", 0.5))):
            with a.uklad(pos=(0.0, 0.28, -0.02), obrot=(0, 0, kat)):
                a.kula("Pioro %d" % i, (0.0, dl / 2, 0.0), (0.2, dl, 0.06), kol, "matowy", segm=8)
                a.blok("Pioro stosina %d" % i, (0.0, dl / 2 - 0.04, 0.03), (0.025, dl * 0.8, 0.02), "pioro_zo", "matowy",
                       faza=0.0)
    return a


def klucz_pustynia():
    """Pustynia (Paweł 17.12: „model klucza Pustyni, który dropi Guardian”), bez arkusza: główka — złoty pierścień słońca
    z dwunastoma promykami na przemian długimi i krótkimi (jak pierścień za głową Little Sphinx), w środku klepsydra
    Strażnika (turkusowe szkło, złoty piasek, złote denka); trzon z piaskowca ze złotymi obręczami i turkusowym paskiem;
    zęby — złoty ząb z turkusowym oczkiem i złota piramidka."""
    a = _akc("klucz_pustynia", "Desert Gate Key", "RightGripAttachment", (0, -20, -35))
    # koniec i zęby
    a.blok("Koniec", (0.0, (KLUCZ_CZUBEK - 0.36) / 2, 0.0), (0.26, -0.36 - KLUCZ_CZUBEK, 0.26), "piaskowiec", "matowy",
           faza=0.03)
    a.blok("Zab lacznik", (0.12, -0.8, 0), (0.12, 0.44, 0.18), "zloto_b", "metal", faza=0.02)
    a.blok("Zab", (0.27, -0.66, 0), (0.34, 0.17, 0.18), "zloto_b", "metal", faza=0.03)
    a.blok("Zab oczko", (0.33, -0.66, 0.092), (0.1, 0.09, 0.02), "turkus", "swiecacy", rot=(0, 0, 45), faza=0.0)
    a.ostroslup("Zab piramida", (0.34, -0.94, 0), (0.24, 0.3, 0.2), "zloto_b", "metal", rot=(0, 0, -90))
    a.blok("Zab piramida cien", (0.2, -0.94, 0), (0.06, 0.26, 0.2), "zloto_b_ciemne", "metal", faza=0.0)
    # trzon z piaskowca
    a.walec("Obrecz dol", (0.0, -0.36, 0.0), (0.36, 0.12, 0.36), "zloto_b", "metal", segm=12, faza=0.02)
    a.walec("Trzon", (0.0, 0.12, 0.0), (0.25, 0.86, 0.25), "piaskowiec", "matowy", segm=12, faza=0.03)
    a.walec("Pasek", (0.0, 0.1, 0.0), (0.27, 0.06, 0.27), "turkus", "swiecacy", segm=12, faza=0.0)
    for i, y in enumerate((-0.12, 0.32)):
        a.walec("Rowek %d" % i, (0.0, y, 0.0), (0.265, 0.035, 0.265), "piaskowiec_cien", "matowy", segm=12, faza=0.0)
    a.blok("Blysk trzonu", (-0.07, 0.18, 0.115), (0.04, 0.5, 0.03), "piaskowiec_jasny", "matowy", faza=0.0)
    a.walec("Obrecz gora", (0.0, 0.58, 0.0), (0.36, 0.12, 0.36), "zloto_b", "metal", segm=12, faza=0.02)
    a.walec("Szyja", (0.0, 0.67, 0.0), (0.2, 0.1, 0.2), "zloto_b_ciemne", "metal", segm=12, faza=0.0)
    # główka: pierścień słońca z promykami i klepsydra w środku
    with a.uklad(pos=(0.0, 1.13, 0.0)):
        R = 0.42
        _luk(a, "Pierscien", (0.0, 0.0), R, -90, 270, 16, 0.14, "zloto_b", "metal")
        for i in range(12):
            f = 360.0 * i / 12 - 90
            dl = 0.24 if i % 2 == 0 else 0.15               # ostre promyki — Paweł 17.12: „fajnie wyglądają”
            r0 = R + 0.04 + dl / 2
            x, y = r0 * math.cos(math.radians(f)), r0 * math.sin(math.radians(f))
            if i == 0:                                    # dół: promyk zasłania szyja
                continue
            a.ostroslup("Promyk %d" % i, (x, y, 0.0),
                        (0.13 if i % 2 == 0 else 0.1, dl, 0.08), "zloto_b" if i % 2 == 0 else "piasek_zloty", "metal",
                        rot=(0, 0, f - 90))
        # klepsydra
        for zn in (1, -1):
            a.blok("Denko %+d" % zn, (0.0, zn * 0.27, 0.0), (0.34, 0.06, 0.2), "zloto_b", "metal", faza=0.015)
            a.walec("Slupek %+d" % zn, (zn * 0.15, 0.0, 0.0), (0.045, 0.5, 0.045), "zloto_b_ciemne", "metal", segm=6,
                    faza=0.0)
            a.stozek("Banka %+d" % zn, (0.0, zn * 0.12, 0.0), (0.22, 0.24, 0.16), "szklo_p", "poswiata",
                     rot=(0, 0, 0 if zn < 0 else 180), gora=0.18, segm=10)
        a.stozek("Piasek dol", (0.0, -0.2, 0.0), (0.17, 0.1, 0.12), "piasek_zloty", "matowy", gora=0.25, segm=10)
        a.stozek("Piasek gora", (0.0, 0.08, 0.0), (0.09, 0.06, 0.07), "piasek_zloty", "matowy", rot=(0, 0, 180),
                 gora=0.3, segm=8)
        a.walec("Struzka", (0.0, -0.02, 0.0), (0.025, 0.2, 0.025), "piasek_zloty", "matowy", segm=6, faza=0.0)
        a.kula("Blysk", (-0.24, 0.26, 0.06), (0.1, 0.05, 0.03), "zloto_b_jasne", "polysk", segm=6)
    return a


def klodka_dzungla():
    a = _akc("klodka_dzungla", "Jungle Padlock", "KlodkaAttachment", (0, 25, 0))
    a.blok("Blok", (0.0, -0.32, -0.5), (1.6, 1.4, 1.0), "kamien", "matowy", faza=0.1)
    a.blok("Blok cien", (0.0, -1.0, -0.5), (1.5, 0.08, 0.92), "kamien_cien", "matowy", faza=0.0)
    for i, (x, y, kat) in enumerate(((-0.55, 0.05, 30), (0.6, -0.7, -25), (-0.4, -0.75, 70))):
        a.blok("Pekniecie %d" % i, (x, y, 0.005), (0.03, 0.22, 0.02), "kamien_ciemny", "matowy", rot=(0, 0, kat), faza=0.0)
    # złoty pałąk
    for zn in (1, -1):
        a.walec("Palak bok %+d" % zn, (zn * 0.45, 0.62, -0.5), (0.22, 0.5, 0.22), "zloto_b", "metal", segm=8, faza=0.0)
    _luk(a, "Palak luk", (0.0, 0.87, 0.0), 0.45, 0, 180, 6, 0.22, "zloto_b", "metal", z=-0.5)
    # klejnot w złotej oprawie nad dziurką i dziurka
    a.blok("Oprawa", (0.0, 0.16, 0.02), (0.36, 0.36, 0.06), "zloto_b", "metal", rot=(0, 0, 45), faza=0.02)
    a.blok("Klejnot", (0.0, 0.16, 0.06), (0.22, 0.22, 0.06), "turkus", "swiecacy", rot=(0, 0, 45), faza=0.02)
    a.walec("Dziurka", (0.0, -0.22, 0.01), (0.17, 0.06, 0.17), "tusz", "matowy", rot=(90, 0, 0), segm=8, faza=0.0)
    a.blok("Dziurka szpara", (0.0, -0.36, 0.01), (0.09, 0.22, 0.06), "tusz", "matowy", faza=0.0)
    # złoty wąż: owinięty dołem i bokiem bloku, łeb w lewym górnym rogu z przodu
    pkt = [(0.55, -0.9, 0.06), (0.0, -1.0, 0.08), (-0.6, -0.86, 0.06), (-0.84, -0.4, -0.2), (-0.84, 0.0, -0.6),
           (-0.6, 0.22, -1.05), (0.0, 0.3, -1.06), (0.62, 0.2, -1.05), (0.84, -0.2, -0.6), (0.84, -0.55, -0.1),
           (0.55, -0.9, 0.06)]
    for i in range(len(pkt) - 1):
        _pret(a, "Waz %d" % i, pkt[i], pkt[i + 1], 0.17, "zloto_b", "metal", staw=True, zapas=0.01)
    _pret(a, "Waz szyja", (-0.6, -0.86, 0.06), (-0.62, -0.2, 0.08), 0.15, "zloto_b", "metal", staw=True)
    _pret(a, "Waz szyja 2", (-0.62, -0.2, 0.08), (-0.5, 0.12, 0.1), 0.14, "zloto_b", "metal", staw=True)
    a.kula("Waz leb", (-0.44, 0.2, 0.12), (0.3, 0.2, 0.26), "zloto_b", "metal", segm=8)
    for zn in (1, -1):
        a.kula("Waz oko %+d" % zn, (-0.44 + zn * 0.08, 0.27, 0.22), (0.05, 0.05, 0.04), "tusz", "polysk", segm=6)
    a.blok("Waz jezyk", (-0.36, 0.14, 0.26), (0.03, 0.03, 0.12), "pioro_cz", "matowy", faza=0.0)
    a.kula("Waz blysk", (-0.2, -0.95, 0.15), (0.12, 0.05, 0.04), "zloto_b_jasne", "polysk", segm=6)
    return a


def ogniwo_dzungla():
    a = _akc("ogniwo_dzungla", "Jungle Chain Link", "OgniwoAttachment", (20, 30, 0))
    r, h = _ogniwo_ksztalt(a, "Ogniwo", "zloto_b")
    for zn in (1, -1):                                   # zygzak wytłoczony na bokach (z przodu)
        for i in range(3):
            y = -h + 0.1 + i * (2 * h - 0.2) / 2
            a.blok("Zygzak %+d %d" % (zn, i), (zn * r, y, OGNIWO_GR / 2), (0.05, 0.14, 0.02), "zloto_b_ciemne", "metal",
                   rot=(0, 0, 35 if i % 2 else -35), faza=0.0)
    a.kula("Blysk", (-r, 0.1, OGNIWO_GR / 2 + 0.005), (0.04, 0.16, 0.02), "zloto_b_jasne", "polysk", segm=6)
    return a


BUDOWNICZE = {"klucz_las": klucz_las, "klodka_las": klodka_las, "ogniwo_las": ogniwo_las,
              "klucz_bagno": klucz_bagno, "klodka_bagno": klodka_bagno, "ogniwo_bagno": ogniwo_bagno,
              "klucz_dzungla": klucz_dzungla, "klodka_dzungla": klodka_dzungla, "ogniwo_dzungla": ogniwo_dzungla,
              "klucz_pustynia": klucz_pustynia}
MODELE = tuple(BUDOWNICZE)


def akcesoria():
    return [BUDOWNICZE[i]() for i in MODELE]


def zbuduj():
    """Dla przebuduj.py: dziewięć modeli (GLB/FBX, ikony)."""
    return akcesoria()


# --------------------------------------------------------------------------- plansza (po przebudowie, bez Blendera)
def plansza_porownania(cel_png, wynik=None, szer=2100):
    """Trzy wiersze (Las, Bagno, Dżungla): arkusz Pawła → ikony modeli z Blendera (klucz, kłódka, ogniwo)."""
    from PIL import Image, ImageDraw, ImageFont
    wynik = wynik or WYNIK
    try:
        fn = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 22)
        fb = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 28)
    except OSError:
        fn = fb = ImageFont.load_default()
    H = 420
    im = Image.new("RGB", (szer, 3 * H + 70), "#1d1729")
    dr = ImageDraw.Draw(im)
    dr.text((16, 16), "Klucze, kłódki i ogniwa bram — arkusz Pawła (Higgsfield) → modele 3D (Blender), propozycja",
            font=fb, fill="#ffffff")
    for r, kraina in enumerate(KRAINY):
        y0 = 66 + r * H
        dr.rounded_rectangle((8, y0, szer - 8, y0 + H - 10), radius=14, fill="#2c2540")
        ark = os.path.join(REPO, "assets", "refs", "klucze", ARKUSZE[kraina])
        x = 20
        if os.path.isfile(ark):
            ob = Image.open(ark).convert("RGB")
            ob.thumbnail((700, H - 40), Image.LANCZOS)
            im.paste(ob, (x, y0 + 15))
            x += ob.width + 30
        dr.text((x, y0 + 14), "→", font=fb, fill="#d9d0ee")
        x += 50
        for co in ("klucz", "klodka", "ogniwo"):
            p = os.path.join(wynik, "ikony", "%s_%s_ikona.png" % (co, kraina))
            if not os.path.isfile(p):
                continue
            ob = Image.open(p).convert("RGBA")
            ob.thumbnail((H - 70, H - 70), Image.LANCZOS)
            im.paste(ob, (x, y0 + 15), ob)
            t = "%s %s" % (NAZWY[kraina], {"klucz": "Key", "klodka": "Padlock", "ogniwo": "Chain"}[co])
            dr.text((x + (H - 70 - dr.textlength(t, font=fn)) // 2, y0 + H - 50), t, font=fn, fill="#ffffff")
            x += H - 50
    im.save(cel_png)
    return cel_png


def po_przebudowie(cel):
    plansza_porownania(os.path.join(cel, ID + "_porownanie.jpg"), cel)
    return [ID + "_porownanie.jpg"]


SLABOSCI = [
    "Propozycja według arkuszy Pawła z 29.11.2026 (assets/refs/klucze/) — bryły z biblioteki (walce, kule, klocki), "
    "bez rzeźbienia; kratka czapeczki żołędzia i kratka łuski to pierścienie, nie wzór na powierzchni.",
    "Wycięcie liścia lilii jest ciemnym klinem (biblioteka nie odejmuje brył).",
    "Ognik latarenki, szlam i oczy bożka to materiał świecący — w Roblox emisja z GLB może nie przejść (wtedy pomaga "
    "PointLight w scenie bramy).",
]


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if "--plansza" in sys.argv:
        print(plansza_porownania(sys.argv[sys.argv.index("--plansza") + 1]))
        raise SystemExit(0)
    from swiat.postacie.biblioteka.postac import pudelko
    from swiat.postacie.biblioteka.roblox_klocki import rozloz
    for _a in akcesoria():
        _pud = pudelko(_a.czesci_w())
        _b, _u = _a.sprawdz()
        print("%-16s %-20s bryły %3d  części %3d  %s … %s%s" % (
            _a.id, _a.nazwa, len(_a.czesci), sum(len(rozloz(c)) for c in _a.czesci),
            [round(v, 2) for v in _pud[0]], [round(v, 2) for v in _pud[1]], ("  BŁĘDY: %s" % _b) if _b else ""))
        for _x in _u[:3]:
            print("    uwaga:", _x)
