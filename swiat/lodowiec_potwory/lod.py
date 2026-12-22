# -*- coding: utf-8 -*-
"""Język brył rodziny Lodowca (SZKIC, propozycja): „zguby lodowca”.

Pustynia to budowla, Góry to skała. Lodowiec to RZECZ, KTÓRĄ LÓD POŁKNĄŁ I ODDAJE: ciemny albo kolorowy rdzeń
(mech, głaz, sprzęt wyprawy, futro), a na nim lód w ciętych blokach.

    bryla      cięty blok lodu: prawie pionowe ściany, skośny wierzch, jaśniejsza czapa (nie głaz i nie płatek śniegu)
    kra        płaska tafla o nierównym obrysie
    sloje      jasne pierścienie słojów lodu wokół słupa — znak krainy (Pustynia: zygzak, Góry: spirala)
    zorza      świecące oko: krążek i pierścień, z powieką
    sopel      sopel sześciokątny
    znacznik   pomarańczowa plakietka wyprawy, jeden żywy akcent na każdym potworze
"""
import math
import random

LOD = {"lod": "4FA6D6", "lod_jasny": "A6DDF0", "lod_ciemny": "2B6CA6", "szron": "E3F4FA", "glebia": "1D3E73",
       "kamien": "454B6C", "kamien_jasny": "6A7299", "kamien_ciemny": "2A2E48", "mrok": "141629",
       "mech": "5E9440", "mech_jasny": "93C254", "mech_ciemny": "39632F",
       "pom": "F5821F", "pom_ciemny": "B9561B", "stal": "4B5674", "stal_jasna": "93A0BF",
       "skora": "46558F", "skora_ciemna": "2C3666", "brzuch": "D5DFEC",
       "futro": "85503B", "futro_ciemne": "5A332A", "futro_jasne": "AB7150", "kiel": "F4E4C3", "kiel_ciemny": "CDAE80",
       "drewno": "8A5F3E", "zorza": "FF5FB0", "zorza_jasna": "FFD9EC", "mieta": "6FF2C0", "wisnia": "CF3B4A"}


def bryla(p, nazwa, pos, size, kolor="lod", ziarno=1, boki=5, rot=(0, 0, 0), skos=0.18, zwez=0.82, czapa="lod_jasny", mat="polysk"):
    """Cięty blok lodu: pos = środek podstawy, size = (X, wysokość, Z); skos = o ile opada wierzch (część wysokości)."""
    r = random.Random(ziarno)
    f0 = r.uniform(0, 360)
    katy = [math.radians(f0 + 360.0 * (j + r.uniform(-0.2, 0.2)) / boki) for j in range(boki)]
    kj = [1 + r.uniform(-0.1, 0.1) for _ in katy]
    kier = r.uniform(0, 2 * math.pi)

    def ring(t, s, dy=0.0):
        return [(size[0] / 2.0 * s * k * math.sin(a), size[1] * (t - skos * dy * (1 + math.cos(a - kier)) / 2.0), size[2] / 2.0 * s * k * math.cos(a))
                for a, k in zip(katy, kj)]
    with p.uklad(pos=pos, obrot=rot):
        p.loft(nazwa, [ring(0, 1.0), ring(0.5, 0.96 * (1 + zwez) / 2.0 + 0.04), ring(1.0, zwez, 1.0)], kolor, mat)
        if czapa:
            g = min(0.28, 0.12 * size[1]) / size[1]
            p.loft(nazwa + " czapa", [ring(1.0 - g, zwez * 1.05, 1.0), ring(1.0 + g, zwez * 0.98, 1.0)], czapa, "matowy")


def kra(p, nazwa, pos, size, kolor="lod_jasny", ziarno=1, boki=6, rot=(0, 0, 0), mat="matowy"):
    r = random.Random(ziarno)
    f0 = r.uniform(0, 360)
    plan = []
    for j in range(boki):
        a, k = math.radians(f0 + 360.0 * (j + r.uniform(-0.2, 0.2)) / boki), 1 + r.uniform(-0.12, 0.12)
        plan.append((size[0] / 2.0 * k * math.sin(a), size[2] / 2.0 * k * math.cos(a)))
    g = size[1] / 2.0
    p.warstwy(nazwa, pos, plan, [(-g, 0.9), (g * 0.3, 1.0), (g, 0.94)], kolor, mat, rot)


def sloje(p, srodek, promienie, gr=0.09, kolor="szron", sz=1.0):
    """Pierścienie słojów wokół pionowej osi: promienie = [(y, r), …]."""
    for y, r in promienie:
        p.rura("Sloj", [(srodek[0] + r * math.sin(a), srodek[1] + y, srodek[2] + r * sz * math.cos(a)) for a in [2 * math.pi * i / 12 for i in range(12)]],
               gr, kolor, "matowy", segm=4, gest=1, zamk=True)


def zorza(p, pos, r, rot=(0, 0, 0), powieka="kamien_ciemny", kat=16, zn=1, pierscien=None):
    """Świecące oko rodziny: różowy krążek z jasnym środkiem; powieka ścina górę do środka (groźnie)."""
    with p.uklad(pos=pos, obrot=rot):
        p.kula("Oko obwodka", (0, 0, -0.06 * r), (2.5 * r, 2.3 * r, 0.4 * r), "mrok", "matowy", segm=12, dokladnie=True)
        p.kula("Oko", (0, 0, 0.06 * r), (2.0 * r, 1.8 * r, 0.4 * r), "zorza", "swiecacy", segm=12, dokladnie=True)
        p.kula("Oko srodek", (-zn * 0.15 * r, -0.1 * r, 0.2 * r), (0.8 * r, 0.75 * r, 0.3 * r), "zorza_jasna", "swiecacy", segm=8, dokladnie=True)
        if pierscien:
            p.rura("Oko pierscien", [(1.4 * r * math.cos(a), 1.4 * r * math.sin(a), 0) for a in [2 * math.pi * i / 14 for i in range(14)]],
                   0.13 * r, pierscien, "swiecacy", segm=4, gest=1, zamk=True)
        if powieka:
            p.blok("Powieka", (0, 0.78 * r, 0.16 * r), (2.7 * r, 0.95 * r, 0.42 * r), powieka, "matowy", rot=(0, 0, zn * kat), faza=0.0)


def sopel(p, nazwa, pos, gr, dl, kolor="lod_jasny", rot=(0, 0, 0)):
    with p.uklad(pos=pos, obrot=rot):
        p.stozek(nazwa, (0, -dl / 2.0, 0), (gr, dl, gr), kolor, "polysk", rot=(180, 0, 0), segm=6, faza=0.0)


def znacznik(p, pos, rot=(0, 0, 0), sz=1.0):
    with p.uklad(pos=pos, obrot=rot, skala=sz):
        p.blok("Znacznik", (0, 0, 0), (0.62, 0.42, 0.1), "pom", "matowy", faza=0.1)
        p.blok("Znacznik pasek", (0, 0, 0.06), (0.4, 0.08, 0.04), "szron", "matowy", faza=0.0)


def lina(p, nazwa, a, b, gr, kolor, mat="matowy", segm=6):
    """Prosty pręt od a do b."""
    p.rura(nazwa, [a, tuple((a[i] + b[i]) / 2.0 for i in range(3)), b], gr, kolor, mat, segm=segm, gest=1)
