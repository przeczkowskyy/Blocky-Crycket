# -*- coding: utf-8 -*-
"""Własny język brył rodziny Gór (wzór: Kamienny Pasterz, szkic 3).

Pustynia to BUDOWLA: równe ciosane płyty z fazą, symetria, zygzakowate rysy, twarz-maska z ciężką brwią.
Góry to SKAŁA: nic stąd nie korzysta z cegiełek Pustyni (`blok`, `pylon`, `rysa`, `slepia`, `brwi`).

    glaz     nieregularny głaz w fasetach (każdy inny, zależnie od ziarna)
    turnia   poszarpany szczyt z krzywym czubkiem i czapą śniegu o nierównej linii
    lupek    płyta łupka o nierównym obrysie — układana w warstwy i dachówki
    dachowka płyta łupka położona na obłej bryle jak łuska albo gont (grzbiet świstaka, płaty śniegu yeti)
    podmuch  cienki łuk wiatru ze śniegu wokół osi (zamiast wstęg piasku)
    sopel    sześciokątny sopel (stożek), nie kwadratowy kolec
    runa     świecąca spirala (znak wiatru i rogu) zamiast zygzakowatej rysy
    slepia   dwa świecące półksiężyce w czarnej wnęce kaptura, bez brwi i bez maski
"""
import math
import random

GRANIT = {"granit": "77738F", "granit_jasny": "A19DBE", "granit_ciemny": "4F4B66", "bazalt": "33303F", "szczelina": "15131F",
          "snieg": "F4F8FF", "snieg_cien": "C9DDF2", "mech": "4C7745", "mech_jasny": "7CAA5E", "mech_ciemny": "355539",
          "braz": "D0902C", "braz_ciemny": "8C5B1F", "drewno": "6E4C36", "drewno_jasne": "93694A",
          "lod": "6CCBFF", "lod_jasny": "E2F7FF", "sznur": "D8452E"}

KULISTY = ((-0.5, 0.60), (-0.2, 0.95), (0.16, 1.0), (0.5, 0.64))
LEZACY = ((-0.5, 0.90), (-0.12, 1.0), (0.5, 0.60))               # płaski spód: stopy, kamienie na ziemi


def _katy(r, boki):
    f0 = r.uniform(0, 360)
    return [math.radians(f0 + 360.0 * (j + r.uniform(-0.22, 0.22)) / boki) for j in range(boki)]


def glaz(p, nazwa, pos, size, kolor, ziarno=1, boki=6, rot=(0, 0, 0), mat="matowy", ostrosc=0.12, profil=KULISTY):
    """Nieregularny głaz: pos = środek, size = (X, Y, Z), ziarno = który kształt, profil = [(y −0,5…0,5, szerokość 0…1), …]."""
    r = random.Random(ziarno)
    katy, sx, sy, sz = _katy(r, boki), size[0] / 2.0, size[1], size[2] / 2.0
    kj = [1 + r.uniform(-ostrosc, ostrosc) for _ in katy]
    pier = []
    for i, (y, s) in enumerate(profil):
        dx, dz, brzeg = r.uniform(-0.5, 0.5) * ostrosc, r.uniform(-0.5, 0.5) * ostrosc, i in (0, len(profil) - 1)
        pier.append([((s * kj[j] * (1 + r.uniform(-0.4, 0.4) * ostrosc) * math.sin(a) + dx) * sx,
                      (y + (0 if brzeg else r.uniform(-0.5, 0.5) * ostrosc)) * sy,
                      (s * kj[j] * (1 + r.uniform(-0.4, 0.4) * ostrosc) * math.cos(a) + dz) * sz) for j, a in enumerate(katy)])
    p.loft(nazwa, pier, kolor, mat, pos, rot)


def turnia(p, nazwa, pos, szer, gl, wys, ziarno=1, czubek=(0.0, 0.0), kolor="granit", snieg=0.5, boki=5, rot=(0, 0, 0)):
    """Poszarpany szczyt: pos = środek podstawy, czubek = przesunięcie wierzchołka (x, z), snieg = od jakiej części
    wysokości leży czapa (None = bez śniegu). Linia śniegu jest nierówna, jak na prawdziwej grani."""
    r = random.Random(ziarno)
    katy = _katy(r, boki)
    kj = [1 + r.uniform(-0.16, 0.16) for _ in katy]

    def szer_na(t):
        return 1.0 - 0.9 * t ** 0.85

    def pkt(t, j, grubiej=1.0):
        s, a = szer_na(t) * kj[j] * grubiej, katy[j]
        return (szer / 2.0 * s * math.sin(a) + czubek[0] * t ** 1.4, wys * t, gl / 2.0 * s * math.cos(a) + czubek[1] * t ** 1.4)

    with p.uklad(pos=pos, obrot=rot):
        p.loft(nazwa, [[pkt(t, j) for j in range(boki)] for t in (0.0, 0.36, 0.7, 1.0)], kolor)
        if snieg is not None:
            dol = [snieg + (0.1 if j % 2 else -0.06) + r.uniform(-0.03, 0.03) for j in range(boki)]
            p.loft(nazwa + " snieg", [[pkt(dol[j], j, 1.08) for j in range(boki)],
                                      [pkt((dol[j] + 1) / 2.0, j, 1.16) for j in range(boki)],
                                      [pkt(1.03, j, 1.3) for j in range(boki)]], "snieg")


def lupek(p, nazwa, pos, size, kolor, ziarno=1, boki=6, rot=(0, 0, 0), skos=0.1, mat="matowy"):
    """Płyta łupka: size = (X, grubość, Z); obrys nierówny, krawędzie lekko podcięte."""
    r = random.Random(ziarno)
    plan = [(size[0] / 2.0 * k * math.sin(a), size[2] / 2.0 * k * math.cos(a))
            for a, k in ((a, 1 + r.uniform(-0.13, 0.13)) for a in _katy(r, boki))]
    g = size[1] / 2.0
    p.warstwy(nazwa, pos, plan, [(-g, 1.0 - skos), (-g * 0.2, 1.0), (g, 1.0 - skos * 0.6, r.uniform(-0.04, 0.04) * size[0], 0.0)], kolor, mat, rot)


def dachowka(p, nazwa, el, az, wzn, size, kolor, ziarno=1, uniesienie=16, wysun=0.0, boki=6):
    """Płyta łupka na elipsoidzie el = ((środek), (średnice)): az 0 = przód, 90 = lewy bok, 180 = tył; dolna krawędź
    odstaje o `uniesienie` stopni, więc rzędy zachodzą na siebie jak gont."""
    from swiat.pustynia_potwory.ksztalty import na_el               # sama geometria elipsoidy, nie bryła Pustyni
    pt, rot = na_el(el, az, wzn, wysun)
    with p.uklad(pos=pt, obrot=rot):
        lupek(p, nazwa, (0, 0, 0), size, kolor, ziarno, boki, rot=(90 - uniesienie, 0, 0))


def podmuch(p, nazwa, srodek, R, a0, a1, wznios=0.0, gr=0.11, kolor="snieg", ile=9):
    """Łuk wiatru wokół pionowej osi: od kąta a0 do a1 (stopnie), cienki na końcach, z lekkim wzniosem."""
    pk, pr = [], []
    for i in range(ile):
        t = i / (ile - 1.0)
        a = math.radians(a0 + (a1 - a0) * t)
        pk.append((srodek[0] + R * (1 + 0.08 * t) * math.sin(a), srodek[1] + wznios * t, srodek[2] + R * (1 + 0.08 * t) * math.cos(a)))
        pr.append(gr * (0.25 + 0.75 * math.sin(math.pi * t) ** 0.7))
    p.rura(nazwa, pk, pr, kolor, "matowy", segm=4, gest=1)


def sopel(p, nazwa, pos, gr, dl, kolor="lod", mat="polysk", rot=(0, 0, 0)):
    """Sześciokątny sopel wiszący w dół: pos = miejsce zaczepu (góra), gr = grubość u góry, dl = długość."""
    with p.uklad(pos=pos, obrot=rot):
        p.stozek(nazwa, (0, -dl / 2.0, 0), (gr, dl, gr), kolor, mat, rot=(180, 0, 0), segm=6, faza=0.0)


def czapa(p, nazwa, pos, size, kw=0.35, kolor="snieg"):
    """Płat śniegu leżący na bryle (miękka poducha)."""
    p.miekki(nazwa, pos, size, kolor, kw=kw, segm=3)


def runa(p, pos, rot, R, zwoje=1.7, gr=0.1, kolor="lod", ile=22):
    """Świecąca spirala wykuta w skale: pos = środek, rot = obrót, w którym +Z jest prostopadłe do ściany, R = promień."""
    with p.uklad(pos=pos, obrot=rot):
        pk = []
        for i in range(ile + 1):
            t = i / float(ile)
            a = 2 * math.pi * zwoje * t
            pk.append((R * (0.1 + 0.9 * t) * math.cos(a), R * (0.1 + 0.9 * t) * math.sin(a), 0.0))
        p.rura("Runa", pk, [gr * 0.6] + [gr] * (ile - 1) + [gr * 0.5], kolor, "swiecacy", segm=4, gest=1)


def slepia(p, x, y, z, r, kolor="lod", rdzen="lod_jasny", kat=19, powieka="szczelina", pow_szer=2.9, pow_gl=0.5):
    """Dwa świecące półksiężyce w mroku: krążek oka przycięty od góry powieką opadającą do środka. Na łbie bez wnęki
    powieka ma kolor łba i jest płytka (pow_gl), żeby nie sterczała jak brew."""
    for zn in (1, -1):
        p.kula("Oko", (zn * x, y, z), (2.3 * r, 1.3 * r, 0.3 * r), kolor, "swiecacy", segm=12, dokladnie=True)
        p.kula("Oko srodek", (zn * x * 0.88, y - 0.2 * r, z + 0.08 * r), (0.62 * r, 0.42 * r, 0.26 * r), rdzen, "swiecacy", segm=8, dokladnie=True)
        p.blok("Powieka", (zn * x, y + 0.52 * r, z + 0.06 * r), (pow_szer * r, 0.95 * r, pow_gl * r), powieka, "matowy", rot=(0, 0, zn * kat), faza=0.0)


def dzwon(p, nazwa, pos, sz=1.0, kolor="braz", ciemny="braz_ciemny", serce="lod"):
    """Dzwon z brązu: pos = środek wysokości, sz = skala (1 = wysokość 2 study)."""
    prof = [(0, -1.0), (1.3, -1.0), (1.34, -0.78), (1.0, -0.36), (0.86, 0.34), (0.64, 0.78), (0.3, 0.97), (0, 1.0)]
    p.toczony(nazwa, pos, [(r * sz, y * sz) for r, y in prof], kolor, "zwykly", segm=14)
    p.toczony(nazwa + " rant", (pos[0], pos[1] - 0.96 * sz, pos[2]), [(0, -0.1 * sz), (1.38 * sz, -0.1 * sz), (1.38 * sz, 0.1 * sz), (0, 0.1 * sz)],
              ciemny, "zwykly", segm=14)
    p.kula(nazwa + " serce", (pos[0], pos[1] - 1.2 * sz, pos[2]), (0.5 * sz, 0.5 * sz, 0.5 * sz), serce, "swiecacy", segm=8)
