#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sceny reklamy. Użycie: python -B sceny.py <polecenie> [argumenty]   (Play włączone poleceniem „play”)."""
import json
import math
import os
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rek  # noqa: E402
from rek import FW, G, H, K, KOD, P, U, W, log, stan  # noqa: E402

CZ = ("helm", "klata", "rekawice", "pas", "buty")


def zest(wzor, *bron):
    return list(bron) + ["%s_%s" % (wzor, c) for c in CZ]


STROJE = {
    "podworkowy": (["kot_rycerz_podworkowy_" + c for c in ("miecz", "helm", "zbroja", "rekawice", "pas", "buty")] + ["tarcza_wieko_beczki"], "common", "las"),
    "mleczarz": (["kot_rycerz_mleczarz_" + c for c in ("miecz", "helm", "zbroja", "rekawice", "pas", "buty")] + ["tarcza_dno_banki"], "rare", "las"),
    "giermek": (["kot_rycerz_giermek_" + c for c in ("miecz", "helm", "zbroja", "rekawice", "pas", "buty")] + ["tarcza_giermka"], "rare", "las"),
    "troll": (zest("las_epik_troll", "las_epik_troll"), "epic", "las"),
    "straznik": (zest("las_legenda_straznik", "las_legenda_straznik"), "legendary", "las"),
    "muchomor": (zest("bagno_muchomor", "bagno_miecz_z_huby", "tarcza_kapelusz_muchomora"), "epic", "bagno"),
    "topiel": (zest("legenda_krol_topieli", "legenda_krol_topieli", "tarcza_muszla_przyplywu"), "legendary", "bagno"),
    "ananas": (zest("dzungla_ananas", "dzungla_ananasowy", "tarcza_plaster_ananasa"), "epic", "dzungla"),
    "pirat": (zest("dzungla_pirat", "dzungla_pierzasta_szabla", "tarcza_kolo_sterowe"), "rare", "dzungla"),
    "klepsydra": (zest("pustynia_legenda_klepsydra", "pustynia_legenda_klepsydra", "tarcza_zegar_sloneczny"), "legendary", "pustynia"),
    "skarabeusz": (zest("pustynia_epik_skarabeusz", "pustynia_epik_skarabeusz", "tarcza_zwiniety_skarabeusz"), "epic", "pustynia"),
    "pasterz": (zest("gory_legenda_pasterz", "gory_legenda_pasterz", "tarcza_mur_kopczykow"), "legendary", "gory"),
    "smok": (zest("unique_smok", "unique_smok", "tarcza_skrzydlo_smoka"), "unique", "gory"),
}

# ---------------------------------------------------------------- plany kamery
S = [1, 0, 0, 0]


def pol(a, c=0.0):
    """a·S + c"""
    return [a, 0, 0, c]


PLANY = {
    # mały kot nisko na pierwszym planie, Strażnik nad nim; cios wyrzuca kota w stronę kamery
    "ko": {
        "start": [U(P(pol(-.5, -4.6), .8, 2.3), P(pol(.5), H(.52), -.3), P(pol(-.5, -4.0), .8, 2.1), P(pol(.5), H(.52), -.3), (70, 66), 2.0)],
        "wrog": [U(P(pol(-.5, -4.4), .8, 2.3), P(pol(.42), H(.46), -.3), P(pol(-.5, -3.6), .8, 2.1), P(pol(.40), H(.42), -.3), (68, 64), 1.6)],
        "gracz": [U(P(pol(-.5, -5.0), G(.55, 1.2), 3.0), P(pol(.5), H(.4), -.2), None, None, (64,), 1.5, sledz=["gracz", .5, .2, 10])],
        "koniec": [U(P(pol(-.5, -4.4), .8, 2.3), P(pol(.40), H(.42), -.3), P(pol(-.5, -5.6), 1.2, 3.4), P(pol(-.3), H(.2), -.2), (66, 66), 1.4)],
        "wstrzas": .5, "wjazd": 6, "trzymaj": True},
    # cios zza kota, upadek z góry (twarz kota), na końcu leżący kot i Strażnik nad nim
    "ko3": {
        "start": [U(P(pol(-.5, -5.6), 1.0, 2.9), P(pol(.42), H(.47), -.3), P(pol(-.5, -4.6), .9, 2.4), P(pol(.42), H(.46), -.3), (70, 66), 2.0)],
        "wrog": [U(P(pol(-.5, -5.8), 1.1, 3.0), P(pol(.42), H(.47), -.3), P(pol(-.5, -4.6), .9, 2.4), P(pol(.42), H(.45), -.3), (70, 64), 1.6)],
        "gracz": [U(P(pol(-.5, -5.0), G(.55, 1.2), 3.0), P(pol(.5), H(.4), -.2), None, None, (64,), 1.5, sledz=["gracz", .5, .2, 10])],
        "koniec": [U(P(pol(-.5, 5.4), 5.6, 1.2), P(pol(-.5, -.2), 1.9, -.5), P(pol(-.5, 3.8), 6.4, -.2), P(pol(-.5, -.5), .9, -1.5), (62, 58), 1.3)],
        "wynik": [U(P(pol(-.5, -7.4), 1.7, -1.6), P(pol(.05), 5.0, -.6), P(pol(-.5, -8.2), 1.5, -1.6), P(pol(.05), 5.6, -.6), (74, 70), 2.6)],
        "wynikPo": -.9,
        "wstrzas": .5, "wjazd": 6, "trzymaj": True},
    # to samo z boku, z dołu: kot i cały Strażnik w kadrze
    "ko2": {
        "start": [U(P(pol(-.5, -2.4), .7, 7.2), P(pol(.18), H(.42), 0), P(pol(-.5, -2.0), .7, 6.6), P(pol(.18), H(.42), 0), (72, 68), 2.0)],
        "wrog": [U(P(pol(-.5, -2.0), .7, 6.8), P(pol(.10), H(.36), 0), P(pol(-.5, -1.4), .7, 6.0), P(pol(.05), H(.32), 0), (70, 64), 1.6)],
        "gracz": [U(P(pol(-.5, -2.0), .8, 7.0), P(pol(.15), H(.38), 0), None, None, (70,), 1.5)],
        "koniec": [U(P(pol(-.5, -1.4), .7, 6.6), P(pol(-.3), H(.22), 0), P(pol(-.5, -2.4), .9, 7.0), P(pol(-.5, -1.0), 1.2, 0), (66, 60), 1.4)],
        "wstrzas": .45, "wjazd": 6, "trzymaj": True},
    # potwór wielkości kota: kamera za plecami kota, goni go w doskoku
    "las_a": {
        "start": [U(P(pol(-.5, -5.0), G(.52, .3), 3.0), P(pol(.45), H(.5), -.3), P(pol(-.5, -4.4), G(.5, .2), 2.7), P(pol(.45), H(.5), -.3), (56, 52), 1.6)],
        "gracz": [U(P(pol(-.5, -4.8), G(.5, .3), 3.0), P(pol(.5, -.8), H(.5), -.3), P(pol(-.5, -3.9), G(.45, .2), 2.6), P(pol(.5, -.4), H(.48), -.2), (60, 54), 1.2, sledz=["gracz", .85, .1, 9])],
        "wrog": [U(P(pol(-.5, -4.4), G(.5, .3), 3.0), P(pol(.25), H(.5), 0), None, None, (58,), 1.4)],
        "koniec": [U(P(pol(.5, -8.2), G(.45, .3), 3.4), P(pol(.5, -.6), H(.42), -.2), P(pol(.5, -7.4), G(.45, .2), 2.8), P(pol(.5, -.2), H(.40), -.2), (54, 48), 1.6)],
        "wstrzas": .30, "wjazd": 7},
    # z przodu, zza potwora: kot wpada w kadr i uderza, widać jego twarz
    "las_b": {
        "start": [U(P(pol(.5, 3.6), G(.62, .4), 5.4), P(pol(-.1), G(.5), 0), P(pol(.5, 3.0), G(.6, .3), 4.8), P(pol(-.1), G(.5), 0), (58, 54), 1.6)],
        "gracz": [U(P(pol(.5, 3.0), G(.55, .4), 6.2), P(pol(.5, -2.6), G(.5), .2), P(pol(.5, 2.4), G(.52, .3), 5.4), P(pol(.5, -2.2), G(.48), .2), (58, 54), 1.1)],
        "wrog": [U(P(pol(-.5, -2.8), G(.55, .4), 5.6), P(pol(-.05), H(.5), 0), None, None, (58,), 1.4, sledz=["wrog", .1, .45, 12])],
        "koniec": [U(P(pol(.5, 2.4), G(.5, .4), 5.8), P(pol(.5, -2.2), G(.45), .2), P(pol(.5, 1.6), G(.5, .3), 5.0), P(pol(.5, -2.2), G(.45), .2), (56, 52), 1.6)],
        "wstrzas": .30, "wjazd": 7},
    # wysoki potwór (troll): zza kota, trochę dalej i niżej, potwór góruje w kadrze
    "las_d": {
        "start": [U(P(pol(-.5, -5.4), G(.42, .2), 3.4), P(pol(.45), H(.5), -.4), P(pol(-.5, -4.8), G(.4, .1), 3.1), P(pol(.45), H(.5), -.4), (62, 58), 1.6)],
        "gracz": [U(P(pol(-.5, -5.2), G(.42, .2), 3.7), P(pol(.5, -.6), H(.46), -.4), P(pol(-.5, -4.4), G(.38, .1), 3.4), P(pol(.5, -.3), H(.45), -.3), (64, 58), 1.2, sledz=["gracz", .72, .1, 9])],
        "wrog": [U(P(pol(-.5, -4.8), G(.42, .2), 3.4), P(pol(.25), H(.5), 0), None, None, (62,), 1.4)],
        "koniec": [U(P(pol(.5, -9.0), G(.4, .2), 4.2), P(pol(.5, -.4), H(.42), -.3), P(pol(.5, -8.2), G(.38, .1), 3.8), P(pol(.5), H(.40), -.3), (58, 52), 1.6)],
        "wstrzas": .34, "wjazd": 7},
    # przód kota po ciosie: poza zwycięstwa
    "las_c": {
        "start": [U(P(pol(-.5, -5.0), G(.52, .3), 3.0), P(pol(.45), H(.5), -.3), P(pol(-.5, -4.4), G(.5, .2), 2.7), P(pol(.45), H(.5), -.3), (56, 52), 1.6)],
        "gracz": [U(P(pol(-.5, -4.8), G(.42, .1), -3.0), P(pol(.5, -.8), H(.5), .3), P(pol(-.5, -3.9), G(.4), -2.6), P(pol(.5, -.4), H(.48), .2), (60, 54), 1.2, sledz=["gracz", .85, .1, 9])],
        "wrog": [U(P(pol(-.5, -4.4), G(.5, .3), 3.0), P(pol(.25), H(.5), 0), None, None, (58,), 1.4)],
        "koniec": [U(P(pol(.5, -8.4), G(.4, .1), -3.4), P(pol(.5, -.6), H(.45), .2), P(pol(.5, -7.6), G(.4), -2.8), P(pol(.5, -.2), H(.42), .2), (54, 48), 1.6)],
        "wstrzas": .32, "wjazd": 7},
    # powrót do Strażnika: kot-bohater nisko od tyłu, środek kadru, Strażnik nad nim; po ciosie szerzej, żeby było widać burzę i rozpad
    "final": {
        "start": [U(P(pol(-.5, -7.0), 1.3, 1.6), P(pol(.5), H(.50), -.1), P(pol(-.5, -5.6), 1.1, 1.3), P(pol(.5), H(.50), -.1), (66, 62), 2.2)],
        "gracz": [U(P(pol(-.5, -6.6), G(.45, .6), 2.0), P(pol(.45), H(.44), -.1), P(pol(-.5, -5.0), G(.4, .4), 1.7), P(pol(.5), H(.46), -.1), (66, 60), 1.3, sledz=["gracz", .45, .1, 9])],
        "wrog": [U(P(pol(-.5, -6.0), 1.2, 2.0), P(pol(.42), H(.46), -.2), None, None, (66,), 1.6)],
        "koniec": [U(P(pol(-.5, -5.4), G(.45, .8), 3.4), P(pol(.45), H(.40), -.1), P(pol(-.5, -6.2), G(.5, 1.0), 4.0), P(pol(.45), H(.34), -.1), (64, 60), 2.4)],
        "wstrzas": .5, "wjazd": 7},
    # przód kota (kwestia „Remember me?”): Strażnik za kamerą, kot patrzy w obiektyw
    "final_twarz": {
        "start": [U(P(pol(-.5, 6.0), G(.42, .1), 1.7), P(pol(-.5), G(.60), .1), P(pol(-.5, 4.2), G(.50, .1), 1.0), P(pol(-.5), G(.68), .05), (50, 44), 3.2)],
        "wstrzas": .5, "wjazd": 7},
    # duży boss innej krainy
    "boss_a": {
        "start": [U(P(pol(-.5, -5.6), G(.4, .6), 3.2), P(pol(.5), H(.48), -.3), P(pol(-.5, -4.6), G(.4, .4), 2.8), P(pol(.5), H(.48), -.3), (66, 62), 2.0)],
        "gracz": [U(P(pol(-.5, -5.2), G(.5, .7), 3.4), P(pol(.45), H(.42), -.2), P(pol(-.5, -3.8), G(.45, .5), 3.0), P(pol(.48), H(.44), -.1), (64, 58), 1.2, sledz=["gracz", .55, .2, 10])],
        "wrog": [U(P(pol(-.5, -4.8), G(.3, .6), 3.4), P(pol(.35), H(.42), -.2), P(pol(-.5, -4.2), G(.3, .6), 3.0), P(pol(.30), H(.40), -.2), (66, 60), 1.4)],
        "koniec": [U(P(pol(-.5, -1.0), G(.5, 1.0), 7.2), P(pol(.3), H(.35), 0), None, None, (62, 58), 1.8)],
        "wstrzas": .4, "wjazd": 6},
    "boss_b": {
        "start": [U(P(pol(.5, 3.6), H(.8, 1.0), 4.4), P(pol(-.4), G(.4), 0), P(pol(.5, 3.0), H(.78, 1.0), 4.0), P(pol(-.4), G(.4), 0), (62, 58), 2.0)],
        "gracz": [U(P(pol(.0, -1.0), G(.4, .6), 7.0), P(pol(.25), H(.36), 0), P(pol(.05, -.6), G(.4, .4), 6.2), P(pol(.3), H(.38), 0), (66, 60), 1.2, sledz=["gracz", .15, .3, 12])],
        "wrog": [U(P(pol(-.5, -3.0), G(.4, .6), 5.6), P(pol(.1), H(.4), 0), None, None, (68, 62), 1.4)],
        "koniec": [U(P(pol(-.5, -1.0), G(.5, 1.0), 7.2), P(pol(.3), H(.35), 0), None, None, (62, 58), 1.8)],
        "wstrzas": .4, "wjazd": 6},
}



# ---------------------------------------------------------------- plany szerokie (26.12.2026, Karol: „walki za bardzo przybliżone”, inny kąt kamery)
def KM(fi, D, Y, cel, fov, D1=None, Y1=None, fov1=None, czas=1.6, sledz=0.0, **kw):
    """Kamera po okręgu wokół celu [studs od środka walki]: fi = 0 za plecami kota, 90 z boku, 180 z przodu; D odległość w poziomie, Y wysokość.
    D1, Y1, fov1 = koniec najazdu; sledz = jaka część ruchu kota przenosi się na kamerę."""
    def p(d, y):
        a = math.radians(fi)
        return P(round(cel[0] - d * math.cos(a), 3), y, round(cel[2] + d * math.sin(a), 3))
    if sledz:
        kw["sledz"] = ["gracz", sledz, sledz, 14]
    return U(p(D, Y), P(*cel), p(D1 or D, Y if Y1 is None else Y1), P(*cel), (fov, fov1 or fov), czas, **kw)


def atak(fi, D, D1, Y, Y1, cel, fov, sledz, czas=2.4, wstrzas=.28, wjazd=3):
    """Cios kota jednym ciągłym ujęciem: obaj w całości, powolny najazd, bez skoku kamery przy powaleniu."""
    daleko = KM(fi, D, Y, cel, fov)
    return {"start": [daleko], "wrog": [daleko], "gracz": [KM(fi, D, Y, cel, fov, D1=D1, Y1=Y1, czas=czas, sledz=sledz)], "koniec": [daleko],
            "ciag": True, "wstrzas": wstrzas, "wjazd": wjazd}


CEL_S = (.9, 4.7, 0)                                       # kot i cały Strażnik w pionowym kadrze
CEL_O = (.3, 4.8, 0)                                       # to samo, z zapasem na odrzut kota (ok. 4,3 studa do tyłu po ciosie Strażnika)
PLANY.update({
    # ten sam kadr przy przegranej na LV 7, przy powrocie i przy bloku na LV 999
    "s_ko": {"start": [KM(19, 21.6, 2.4, CEL_O, 64)], "gracz": [KM(19, 21.6, 2.4, CEL_O, 64)],
             "wrog": [KM(19, 21.6, 2.4, CEL_O, 64, D1=20.4, Y1=2.3, czas=3.2, sledz=.6)], "koniec": [KM(19, 20.6, 2.3, CEL_O, 64, sledz=.6)],
             "wynik": [KM(8, 20.4, 3.1, (-4.7, 4.6, 0), 65, D1=19.2, Y1=2.9, czas=3.0)], "wynikPo": -.9, "ciag": True, "wstrzas": .5, "wjazd": 4},   # zza leżącego kota
    # od pierwszej klatki do ciosu obaj mieszczą się w kadrze (policzone podglądem na modelach gry)
    "s_8": atak(42, 20.0, 16.6, 2.6, 2.3, (-.9, 2.0, 0), 50, .72),
    "s_12": atak(138, 21.2, 18.4, 5.4, 4.6, (.45, 2.0, 0), 50, .50),              # z przodu: widać pyszczek i zamach
    "s_61": atak(50, 19.6, 17.0, 2.8, 2.5, (-.25, 2.75, 0), 52, .55),
    "s_88": atak(28, 22.8, 20.6, 2.5, 2.3, (.8, 4.6, 0), 58, .42, wstrzas=.32),
    "s_powrot": {"start": [KM(19, 22.0, 2.5, CEL_O, 64, D1=20.6, Y1=2.3, czas=3.0)], "wrog": [KM(19, 20.6, 2.3, CEL_O, 64, sledz=.6)],
                 "gracz": [KM(25, 19.0, 2.3, CEL_S, 64, D1=17.4, czas=2.2, sledz=.22)],
                 "koniec": [KM(30, 21.4, 3.0, (-.4, 4.4, 0), 62, D1=20.0, Y1=2.8, czas=3.2)], "ciag": True, "wstrzas": .45, "wjazd": 5},
    "s_twarz": {"start": [U(P(pol(-.5, 9.0), 2.7, 2.6), P(pol(-.5), 2.25, .30), P(pol(-.5, 8.0), 2.6, 2.1), P(pol(-.5), 2.30, .30), (46, 44), 3.4)], "wstrzas": .5},
})

POKONANI = ["Lasu", "Bagna", "Dzungli", "Pustyni", "Gor"]
KONTENERY = {"las": "LasPasGra", "bagno": "BagnoPasGra", "dzungla": "DzunglaPasGra", "pustynia": "PustyniaPasGra", "gory": "GoryPasGra"}


def przygotuj(r, bez=("Lasu",)):
    r.bez_poradnika()
    for s in POKONANI:                                      # Strażnik Lasu dopiero po nagraniu klucza i bramy
        if s in bez:
            continue
        r.luau(KOD["gracz_ustaw"] % ("PokonalStraznika" + s, "true"), "Server")
    log("cutscenki oznaczone:", r.luau(KOD["cutscenki_oznacz"], "Server"))
    drz = {"Player_Root": 1, "Pets_Root": 1, "Player_Slot1": 1, "Player_Slot2": 1, "Player_Slash": 2, "Player_Crush": 2}
    r.luau(FW.DRZEWKO % json.dumps(drz), "Server")
    log("umiejętności:", r.luau(FW.SLOTY % ("Player_Slash", "Player_Crush")))
    for k, n in KONTENERY.items():
        log(k, r.js(KOD["kont_atr"] % (n, '"SerwerPasaGotowy","KlientPasaGotowy"'), "Server"))


def nic():
    return {"start": [], "wstrzas": 0}


def pol_kota(r):
    return json.loads(r.luau('local h = game:GetService("Players").LocalPlayer.Character.HumanoidRootPart '
                             'return game:GetService("HttpService"):JSONEncode({h.Position.X, h.Position.Y, h.Position.Z, h.CFrame.LookVector.X, h.CFrame.LookVector.Z})'))


KRAINA_PRZED = {"bagno": "LasPasGra", "dzungla": "BagnoPasGra", "pustynia": "DzunglaPasGra", "gory": "PustyniaPasGra"}


def za_kotem(r, odl=13, wys=5):
    p = pol_kota(r)
    r.luau(FW.KAMERA_ZA % (p[3], p[4], odl, wys))


def brama(r, id_="bagno", czas=36, skala=None, nazwa=None):
    """Klucz wypada ze Strażnika, kot podnosi, otwiera kłódkę, wrota, przelot: haczyk prób gry, bez walki; można powtarzać."""
    r.luau(KOD["cutscenki_zapomnij"].replace('"pustynia"', '"%s"' % id_), "Server")
    r.do_potwora(KRAINA_PRZED[id_], "straznik", 13)
    za_kotem(r)
    r.rez("opcje", {"czysto": True, "fovSkala": skala or "brak"})
    time.sleep(0.6)
    r.start(nazwa or "brama_" + id_)
    r.luau('return tostring(workspace.BramyKrain.Sygnaly.SterowanieKlienta:Invoke("sekwencja", "%s"))' % id_)
    time.sleep(czas)                                        # bez odpytywania: każde polecenie przywraca kamerę
    b = r.stop(id=id_)
    log("etapy:", r.luau('return tostring(workspace.BramyKrain:GetAttribute("BramaKrainyCzasy"))'))
    r.rez("opcje", {"czysto": False, "fovSkala": "brak"})
    return b


def przelot(r, id_, czas=17, skala=None, nazwa=None):
    r.rez("opcje", {"czysto": True, "fovSkala": skala or "brak"})
    r.start(nazwa or "przelot_" + id_)
    r.luau('local g = game:GetService("Players"):GetPlayers()[1] return tostring(workspace.CutscenkaBiomu.Sygnaly.SterowanieCutscenki:Invoke("odtworz", g.Name, "%s"))' % id_, "Server")
    time.sleep(czas)
    b = r.stop(id=id_)
    r.rez("opcje", {"czysto": False, "fovSkala": "brak"})
    return b


def kuznia(r, przedmiot="unique_smok", rz="Unique", tor=None, czas=9.5, fov=None, skala=None, slot="Weapon", rodzaj="Weapon", nazwa=None, **dane):
    """Prawdziwa scenka kowala z bębnem; kamera gry albo własna (tor w świecie). dane: pokaz, kam, kamWynik, dof, wysokosc (pomocnik.luau)."""
    r.luau('local m = workspace.KowalProba.Kuznia local cf = m:GetBoundingBox() local l = m:GetPivot().LookVector '
           'local h = game:GetService("Players"):GetPlayers()[1].Character local p = cf.Position + Vector3.new(l.X, 0, l.Z).Unit * 17 '
           'h:PivotTo(CFrame.lookAt(Vector3.new(p.X, 4.5, p.Z), Vector3.new(cf.X, 4.5, cf.Z))) return tostring(p)', "Server")
    time.sleep(3.0)
    r.rez("opcje", {"czysto": True, "fov": fov or "brak", "fovSkala": skala or "brak"})
    if tor:
        r.rez("tor", tor)
    r.start(nazwa or "kuznia_" + przedmiot)
    r.rez("kuznia", dict({"przedmiot": przedmiot, "slot": slot, "rodzaj": rodzaj, "rzadkosc": rz, "strona": "dol", "wysokosc": 0.17, "poWyniku": 5}, **dane))
    time.sleep(czas)
    b = r.stop(przedmiot=przedmiot)
    if tor:
        r.rez("tor")
    r.rez("opcje", {"czysto": False, "fov": "brak", "fovSkala": "brak"})
    log("kuźnia, błąd:", r.luau('return tostring(workspace.Reklama:GetAttribute("BladKuzni"))'))
    return b


def jajko(r, co="jajko_lesne:jelonek_gaju", czas=13, fov=None, tor=None, skala=None, nazwa="jajko"):
    r.czekaj(lambda: r.luau('return tostring(workspace.PetyProba:GetAttribute("KlientPetowGotowy"))') == "true", 60, 1.0)
    r.luau('local m = workspace.JajkoKorowePodglad:FindFirstChild("Jajko korowe") local h = game:GetService("Players"):GetPlayers()[1].Character.HumanoidRootPart '
           'local cf = m:GetPivot() local p = cf.Position - cf.LookVector * 9 + cf.RightVector * 16 + Vector3.new(0, 4, 0) '
           'h.CFrame = CFrame.lookAt(p, cf.Position + Vector3.new(0, 4, 0)) return "stoi"', "Server")          # kot z tyłu i z boku: nie wchodzi w kadr
    time.sleep(3.5)
    r.rez("opcje", {"czysto": True, "fov": fov or "brak", "fovSkala": skala or "brak"})
    if tor:
        r.rez("tor", tor)
    r.start(nazwa)
    r.luau('workspace:SetAttribute("JajkoTestPokazu", "") workspace:SetAttribute("JajkoTestPokazu", "%s") return "ok"' % co)
    akcje = [{"action": "wait", "wait_time_ms": 1500}]
    for _ in range(5):
        akcje += [{"action": "keyPress", "key_code": "Space"}, {"action": "wait", "wait_time_ms": 1000}]
    r.call("user_keyboard_input", {"datamodel_type": "Client", "actions": akcje}, timeout=90)
    time.sleep(max(0, czas - 6.5))
    b = r.stop(co=co)
    if tor:
        r.rez("tor")
    r.rez("opcje", {"czysto": False, "fov": "brak", "fovSkala": "brak"})
    return b


def awans(r, n, tor=None, czas=5.0):
    """Skok „LEVEL UP!” w lesie; kamera z przodu kota."""
    p = pol_kota(r)
    f = (p[3], p[4])
    b = (-f[1], f[0])
    r.rez("opcje", {"czysto": True})
    if tor is None:
        tor = dict(zaKotem=True, p0=[f[0] * 8.6 + b[0] * 1.6, .4, f[1] * 8.6 + b[1] * 1.6], p1=[f[0] * 7.0 + b[0] * .4, .1, f[1] * 7.0 + b[1] * .4],
                   c0=[0, 1.5, 0], c1=[0, 1.9, 0], fov0=62, fov1=60, czas=3.0)
    r.rez("tor", tor)
    time.sleep(0.4)
    r.start("awans")
    r.rez("tor", tor)
    r.poziom(n)
    time.sleep(czas)
    w = r.stop(poziom=n)
    r.rez("tor")
    r.rez("opcje", {"czysto": False})
    return w


def finał(r, nazwa="wielki", twarz=3.4, tyl=1.6, po=8.0, skalaD=0.74, plan_twarz="final_twarz", plan_walki="final", wybor=None, prob=9):
    """Powrót do Strażnika: czas sceny stoi na zbliżenie twarzy i na plecy kota, potem prawdziwy cios i rozpad."""
    kont = "LasPasGra"
    c = r.do_potwora(kont, "straznik", 14)
    if not c:
        return
    r.rez("opcje", {"fovDobicia": skalaD})
    r.rez("plan", PLANY[plan_twarz])
    for proba in range(prob if wybor else 4):
        r.luau((KOD["walcz"] % c["id"]).replace("PustyniaPasGra", kont))
        if r.czekaj(lambda: r.st().get("faza") == "odtwarzanie", 6, 0.1):
            if not wybor or wybor(r.st()):
                break
            log("  próba %d: inna kolejność ciosów, jeszcze raz" % (proba + 1))
            r.odtw('"zamknij"')
            r.czekaj(lambda: not r.js(KOD["klient_potworow"].replace("PustyniaPasGra", kont)).get("walka"), 20, 0.3)
        c = r.do_potwora(kont, "straznik", 13) or c
    r.czekaj(lambda: (r.st().get("tau") or 0) > 0.80, 6, 0.03)
    s = r.odtw('"wstrzymaj", true')
    log("  stoi na", s.get("tau"), "zwycięzca", s.get("zwyciezca"), "powalenie", s.get("tPokonany"), "zdarzeń", s.get("zdarzen"))
    r.start(nazwa)
    r.rez("plan", PLANY[plan_twarz])
    time.sleep(twarz)
    r.rez("plan", PLANY[plan_walki])
    time.sleep(tyl)
    r.odtw('"wstrzymaj", false')
    t0 = time.time()
    while time.time() - t0 < 26:
        s = r.st()
        if s.get("faza") != "odtwarzanie" or (s.get("tPokonany") and s.get("tau", 0) > s["tPokonany"] + po - 2) or time.time() - t0 > twarz + tyl + 18:
            break
        time.sleep(0.2)
    b = r.stop(poziom=r.luau('return tostring(game:GetService("Players").LocalPlayer:GetAttribute("Level"))'), scena=r.rez("scena"))
    r.odtw('"zamknij"')
    r.rez("opcje", {"fovDobicia": "brak"})
    time.sleep(1.5)
    return b


def gruz(r, plany, nazwa="gruz", czas=4.6, od_powalenia=1.78, twarz_tau=0.8, wznow=True):
    """Strażnik już leży: czas sceny stoi, a kamera pokazuje gruz i zwycięskiego kota (tło planszy końcowej). plany = lista ujęć „koniec”."""
    kont = "LasPasGra"
    c = r.do_potwora(kont, "straznik", 14)
    if not c:
        return
    r.rez("opcje", {"fovDobicia": 0.74})
    r.rez("plan", PLANY["final"])
    for proba in range(5):
        r.luau((KOD["walcz"] % c["id"]).replace("PustyniaPasGra", kont))
        if r.czekaj(lambda: r.st().get("faza") == "odtwarzanie", 6, 0.1):
            break
        c = r.do_potwora(kont, "straznik", 13) or c
    def lezy():
        x = r.st()
        return x.get("tPokonany") and x.get("tau", 0) > x["tPokonany"] + od_powalenia
    if not r.czekaj(lezy, 40, 0.02):
        log("nie doczekano się rozpadu", r.st())
    s = r.odtw('"wstrzymaj", true')
    r.rez("opcje", {"czysto": True})
    log("  stoi na", s.get("tau"), "powalenie", s.get("tPokonany"), "radość", s.get("tRadosc"), "zwycięzca", s.get("zwyciezca"))
    for i, u in enumerate(plany):
        pl = {"start": [u], "gracz": [u], "wrog": [u], "koniec": [u], "wstrzas": 0}
        r.rez("plan", pl)
        time.sleep(0.5)
        r.start(nazwa)
        r.rez("plan", dict(pl, nr=i))
        time.sleep(czas)
        r.stop(plan=i, ujecie=u)
    if wznow:
        r.rez("opcje", {"czysto": False})
        r.odtw('"wstrzymaj", false')
        r.odtw('"zamknij"')
    r.rez("opcje", {"fovDobicia": "brak"})


# ---------------------------------------------------------------- wersja 2: szerokie awanse, ostatnia scena, wszystko jednym poleceniem
KIERUNEK = """
local D, YK = %s, %s
local c = game:GetService("Players").LocalPlayer.Character local o = c.HumanoidRootPart.Position
local q = RaycastParams.new() q.FilterType = Enum.RaycastFilterType.Exclude q.FilterDescendantsInstances = { c }
local z = workspace:Raycast(o, Vector3.new(0, -14, 0), q) local gy = if z then z.Position.Y else o.Y - 3
local sl, spod = game:GetService("Lighting"):GetSunDirection(), Vector3.new(o.X, gy, o.Z)
local naj, w = -1e9, nil
local blisko = {} -- płoty i ozdoby, których promień nie widzi (CanQuery = false)
for _, k in workspace:GetChildren() do
	if k:IsA("Terrain") or k:IsA("Camera") or k == c then continue end
	for _, x in k:GetDescendants() do
		if x:IsA("BasePart") and not x.CanQuery and x.Transparency < 0.9 then
			local d, r = x.Position - spod, math.max(x.Size.X, x.Size.Y, x.Size.Z) / 2
			if math.abs(d.X) < D + 2 and math.abs(d.Z) < D + 2 and d.Y + r > 0.5 and d.Y - r < 6 then table.insert(blisko, x) end
		end
	end
end
for i = 0, 35 do
	local a = math.rad(i * 10) local f = Vector3.new(math.cos(a), 0, math.sin(a)) local b = Vector3.new(-f.Z, 0, f.X)
	local kam = spod + f * D + Vector3.new(0, YK, 0)
	local zle, dal = 0, 0
	for _, p in { { 0, 0.4 }, { 0, 2.2 }, { 0, 4.2 }, { -1.8, 2.5 }, { 1.8, 2.5 }, { 0, 6 }, { -2.6, 1 }, { 2.6, 1 } } do
		if workspace:Raycast(kam, spod + b * p[1] + Vector3.new(0, p[2], 0) - kam, q) then zle += 1 end
	end
	if workspace:Raycast(kam + Vector3.new(0, 3, 0), Vector3.new(0, -4.4, 0), q) then zle += 1 end
	local plot = 0
	for _, x in blisko do
		local v = Vector3.new(x.Position.X - spod.X, 0, x.Position.Z - spod.Z) local d = v:Dot(f)
		if d > 1 and d < D + 1 and math.abs(v:Dot(b)) < 2.4 + math.min(math.max(x.Size.X, x.Size.Z) / 2, 2.5) then plot += 1 end
	end
	zle += math.min(plot, 6)
	for _, p in { { -3, 3 }, { 3, 3 }, { 0, 5 } } do
		local s = spod + b * p[1] + Vector3.new(0, p[2], 0)
		local t = workspace:Raycast(s, (s - kam).Unit * 70, q) dal += if t then (t.Position - s).Magnitude else 70
	end
	local czapka = 0 -- grzyb albo pień tuż za głową wygląda jak dziwna czapka
	for _, p in { { 0, 4.7 }, { -0.9, 4.9 }, { 0.9, 4.9 }, { 0, 5.6 } } do
		local s = spod + b * p[1] + Vector3.new(0, p[2], 0)
		if workspace:Raycast(s, (s - kam).Unit * 42, q) then czapka += 1 end
	end
	local oc = -zle * 1000 - czapka * 60 + math.min(dal, 150) + 45 * f:Dot(Vector3.new(sl.X, 0, sl.Z).Unit)
	if oc > naj then naj = oc w = { o.X, o.Y, o.Z, gy, f.X, f.Z, zle, dal, f:Dot(sl) } end
end
return game:GetService("HttpService"):JSONEncode(w)
"""


def przodem(r, D=12.4, yk=2.0):
    """Obraca kota tam, gdzie z odległości D widać go w całości, z ładnym tłem i słońcem na pyszczku. Zwraca [x, y, z, ziemia, fx, fz, …]."""
    w = json.loads(r.luau(KIERUNEK % (D, yk)))
    r.luau('local h = game:GetService("Players"):GetPlayers()[1].Character.HumanoidRootPart local p = h.Position '
           'h.CFrame = CFrame.lookAt(p, p + Vector3.new(%.4f, 0, %.4f)) return "ok"' % (w[4], w[5]), "Server")
    time.sleep(0.9)
    log("  kot przodem: przeszkód %d, tło %d, słońce %.2f" % (w[6], w[7], w[8]))
    return w


def awans_szeroko(r, n, nazwa, D=12.4, D1=11.7, yk=2.0, cel=2.72, fov=50, czas=4.0):
    """Awans z kotem w całości: łapy przy ok. 3/4 wysokości kadru, nad głową miejsce na „LEVEL UP!” i poziom."""
    r.rez("opcje", {"czysto": True})
    r.rez("porzadki")
    teraz = int(float(r.luau('return tostring(game:GetService("Players").LocalPlayer:GetAttribute("Level") or 1)')))
    if teraz >= n:                                          # doświadczenie z walki już podniosło poziom: bierzemy następny (liczbę LV rysuje montaż)
        n = teraz + 1
    w = przodem(r, D, yk)
    f, gy = (w[4], w[5]), w[3] - w[1]
    tor = dict(zaKotem=True, p0=[f[0] * D, gy + yk, f[1] * D], p1=[f[0] * D1, gy + yk, f[1] * D1], c0=[0, gy + cel, 0], c1=[0, gy + cel, 0],
               fov0=fov, fov1=fov, czas=3.6, liniowo=True)
    r.rez("tor", tor)
    time.sleep(0.5)
    r.start(nazwa)
    r.rez("tor", tor)
    r.poziom(n)
    time.sleep(czas)
    b = r.stop(poziom=n, tor=tor)
    r.rez("tor")
    r.rez("opcje", {"czysto": False})
    return b


def zdjecie(r, nazwa):
    """Jedna klatka z silnika (bardzo krótkie nagranie), do sprawdzenia kadru przed nagraniem."""
    k = os.path.join(rek.NAGR, "_zdj")
    os.makedirs(k, exist_ok=True)
    n = rek.NagranieGry(r, os.path.join(k, nazwa + ".mp4"))
    time.sleep(0.45)
    n.stop()
    rek.klatka(os.path.join(k, nazwa + ".mp4"), os.path.join(k, nazwa + ".png"), "0.25")
    return os.path.join(k, nazwa + ".png")


def do_gruzu(r, po=1.78):
    """Walka ze Strażnikiem aż do rozsypania się; czas sceny zatrzymany."""
    kont = "LasPasGra"
    c = r.do_potwora(kont, "straznik", 14)
    if not c:
        return False
    r.rez("opcje", {"fovDobicia": 0.74})
    r.rez("plan", PLANY["s_powrot"])
    for _ in range(5):
        r.luau((KOD["walcz"] % c["id"]).replace("PustyniaPasGra", kont))
        if r.czekaj(lambda: r.st().get("faza") == "odtwarzanie", 6, 0.1):
            break
        c = r.do_potwora(kont, "straznik", 13) or c

    def lezy():
        x = r.st()
        return x.get("tPokonany") and x.get("tau", 0) > x["tPokonany"] + po
    ok = r.czekaj(lezy, 40, 0.02)
    s = r.odtw('"wstrzymaj", true')
    log("  stoi na", s.get("tau"), "powalenie", s.get("tPokonany"), "zwycięzca", s.get("zwyciezca"))
    return ok


def koniec(r, plik, v=0.45, stroj=("unique_smok",), klinga=None, probki=(), nazwa="r2_koniec", walka=True, scena=None, zamknij=True):
    """Ostatnia scena: Crycket tańczy i zaprasza do gry, obok gada głowa pokonanego Strażnika (klipy z taniec.py, nagranie v razy wolniej)."""
    r.rez("porzadki")                                       # także: jeden strój na kocie, zanim scena go ubierze
    if walka and not do_gruzu(r):
        return None
    r.rez("opcje", {"czysto": True})
    with open(plik, encoding="utf-8") as f:
        t = f.read()
    dl = json.loads(t)
    dl = dl["dl"] / dl["fps"]
    for i in range(0, len(t), 30000):
        r.rez("koniec", {"co": "dane", "nr": i // 30000, "tekst": t[i:i + 30000]})
    d = {"co": "przygotuj", "stroj": list(stroj)}
    if klinga is not None:
        d["klinga"] = klinga
    if scena:
        d["scena"] = scena
    log("  ostatnia scena:", r.rez("koniec", d))
    time.sleep(1.4)
    r.rez("porzadki")
    for s in probki:
        r.rez("koniec", {"co": "stoj", "s": s})
        time.sleep(0.25)
        log("  zdjęcie", zdjecie(r, "%s_%03d" % (nazwa, round(s * 100))))
    b = None
    if v:
        r.rez("koniec", {"co": "stoj", "s": 0})
        time.sleep(0.4)
        r.start(nazwa)
        r.rez("koniec", {"co": "graj", "v": v, "s": 0})
        time.sleep(dl / v + 0.5)
        b = r.stop(v=v, dl=dl)
    if zamknij:
        r.rez("koniec", {"co": "schowaj"})
        r.rez("opcje", {"czysto": False, "fovDobicia": "brak"})
        r.odtw('"wstrzymaj", false')
        r.odtw('"zamknij"')
        time.sleep(1.0)
    return b


POKAZ = dict(skala=3.0, y=1.15, kolysanie=20, tempo=1.7, faza=-1.2, obrot=[0, 24, 0], bezDymu=True, swiatlo=[70, 150, 255], jasnosc=1.0, zasieg=12,
             lampa=dict(kolor=[120, 190, 255], jasnosc=10, zasieg=16, kat=60, odl=4.0))
KUZNIA = dict(slot="Helmet", rodzaj="Helmet", czas=10.0, kam=dict(cofnij=5.4, gora=0.5, fov=50, cofnij1=4.6, czas=3.6),
              kamWynik=dict(cofnij=3.4, gora=0.35, fov=48, cofnij1=2.7, czas=2.6), dof=dict(dal=8.6, promien=2.6, tlo=0.35), pokaz=POKAZ)


def seria2(r, n, strojn, strefa, plan, po=2.0, ile=2):
    """Strój, awans w całości i cios szerokim ujęciem (kilka prób, żeby wybrać czysty cios)."""
    r.poziom(n - 1)
    time.sleep(2.6)
    if strojn:
        r.ubierz(*STROJE[strojn])
        time.sleep(1.4)
    r.do_potwora("LasPasGra", strefa, 24)
    time.sleep(1.2)
    awans_szeroko(r, n, "r2_awans%d" % n)
    for _ in range(ile):
        r.walka2("LasPasGra", strefa, "r2_lv%d" % n, PLANY[plan], po=po, od=-3.6)


def k_ko(r):
    r.poziom(7)
    time.sleep(2.4)
    ile = 0
    for _ in range(6):
        w = r.walka2("LasPasGra", "straznik", "r2_ko", PLANY["s_ko"], po=4.5, od=-3.6, wybor=lambda s: s.get("zwyciezca") == "wrog")
        ile += 1 if w else 0
        if ile >= 2:
            break


def umiejetnosci(r, *u):
    """Sloty umiejętności kota; bez nich bije zwykłym ciosem (czysty obraz na niskich poziomach)."""
    u = (list(u) + ["", ""])[:2]
    log("  umiejętności:", r.luau(FW.SLOTY % tuple(u)))


def k_praca(r):
    r.poziom(7)
    umiejetnosci(r)
    for _ in range(3):
        r.walka2("LasPasGra", "s1", "r2_praca", PLANY["s_8"], po=1.6, od=-3.2)
    r.do_potwora("LasPasGra", "s1", 24)
    time.sleep(1.2)
    awans_szeroko(r, 8, "r2_awans8")


def k_awans8(r):
    r.poziom(7)
    umiejetnosci(r)
    for strefa in ("s1", "w1"):                             # dwa miejsca, żeby wybrać czyste tło za głową
        r.do_potwora("LasPasGra", strefa, 24)
        time.sleep(1.2)
        awans_szeroko(r, 8, "r2_awans8")


def k_awans12(r):
    r.poziom(11)
    umiejetnosci(r)
    r.ubierz(*STROJE["podworkowy"])
    time.sleep(1.4)
    r.do_potwora("LasPasGra", "s1", 24)
    time.sleep(1.2)
    awans_szeroko(r, 12, "r2_awans12")


def k_walka61(r):
    r.poziom(60)
    time.sleep(2.6)
    r.ubierz(*STROJE["troll"])
    time.sleep(1.6)
    for _ in range(3):
        r.walka2("LasPasGra", "w1", "r2_lv61", PLANY["s_61"], po=2.0, od=-3.6)


def k_999(r):
    r.poziom(998)
    time.sleep(2.6)
    r.ubierz(*STROJE["smok"])
    time.sleep(1.6)
    r.do_potwora("LasPasGra", "straznik", 26)
    time.sleep(1.4)
    awans_szeroko(r, 999, "r2_awans999", D=13.2, D1=12.0, cel=2.85)


def k_awans999(r):
    """Sam awans smoczego kota w kilku miejscach, żeby wybrać czyste tło. Zaczyna od 990, bo gra kończy się na 1000 i dalej awansu nie ma."""
    r.poziom(990)
    time.sleep(2.6)
    r.ubierz(*STROJE["smok"])
    time.sleep(1.6)
    for strefa in ("s1", "t1", "s1", "w1"):
        r.do_potwora("LasPasGra", strefa, 24)
        time.sleep(1.2)
        awans_szeroko(r, 990, "r2_awans999", D=13.2, D1=12.0, cel=2.85)


def k_kuznia(r, przedmiot="unique_smok_helm"):
    r.rez("opcje", {"obrysy": False})
    r.rez("porzadki")
    kuznia(r, przedmiot, nazwa="r2_kuznia", **KUZNIA)
    r.rez("opcje", {"obrysy": True})
    r.rez("porzadki")


KROKI = {
    "ko": k_ko, "praca": k_praca,
    "lv12": lambda r: seria2(r, 12, "podworkowy", "s1", "s_12"),
    "lv61": lambda r: seria2(r, 61, "troll", "w1", "s_61"),
    "lv88": lambda r: seria2(r, 88, "straznik", "t1", "s_88"),
    "lv999": k_999, "awans8": k_awans8, "awans12": k_awans12, "walka61": k_walka61, "awans999": k_awans999,
    "powrot": lambda r: finał(r, "r2_powrot", plan_twarz="s_twarz", plan_walki="s_powrot", tyl=2.6, wybor=lambda s: s.get("zdarzen") == 2),   # blok, potem jeden cios
    "koniec": lambda r: koniec(r, stan().get("taniec") or os.path.join(os.path.dirname(rek.STAN), "taniec.json")),
    "kuznia": k_kuznia,
    "jajko": lambda r: jajko(r, czas=14, nazwa="r2_jajko"),
    "brama": lambda r: brama(r, "bagno", nazwa="r2_brama_bagno"),
    "dzungla": lambda r: przelot(r, "dzungla", nazwa="r2_przelot_dzungla"),
    "pustynia": lambda r: przelot(r, "pustynia", nazwa="r2_przelot_pustynia"),
}


def partia(r, kroki):
    """Kolejne nagrania bez dozoru: błąd jednego kroku nie przerywa reszty."""
    wynik = {}
    for k in kroki:
        t0 = time.time()
        log("=== krok", k)
        try:
            r.rez("porzadki")
            KROKI[k](r)
            wynik[k] = "ok %.0f s" % (time.time() - t0)
        except Exception as e:  # noqa: BLE001
            wynik[k] = "BŁĄD %s" % r.maska(str(e))[:160]
            if r.n:
                try:
                    r.stop()
                except Exception:  # noqa: BLE001
                    r.n = None
            for q in ('"wstrzymaj", false', '"zamknij"'):
                try:
                    r.odtw(q)
                except Exception:  # noqa: BLE001
                    pass
        log("=== %s: %s" % (k, wynik[k]))
    log("PARTIA", json.dumps(wynik, ensure_ascii=False))
    return wynik


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    co = a[0]
    if co == "okno":
        print(json.dumps(rek.okno_stan()))
        return
    if co == "ustaw":
        print(rek.okno_ustaw(*[int(x) for x in a[1:5]], spod="spod" in a), json.dumps(rek.okno_stan()))
        return
    if co == "zapamietaj":
        print(rek.okno_zapamietaj())
        return
    if co == "przywroc":
        rek.okno_przywroc()
        print(json.dumps(rek.okno_stan()))
        return
    if co == "f11":
        rek.klawisz_win(0x7A)
        time.sleep(1.2)
        print(json.dumps(rek.okno_stan()))
        return
    if co == "zrzut":                                   # zrzut okna: plik.png [z wycięciem]
        n = rek.Nagranie(os.path.join(rek.NAGR, "_zrzut.mp4"), stan().get("wyciecie") if len(a) > 2 else None)
        time.sleep(1.4)
        n.stop()
        rek.klatka(os.path.join(rek.NAGR, "_zrzut.mp4"), a[1], "0.6")
        print(open(os.path.join(rek.NAGR, "_zrzut.mp4.log"), encoding="utf-8").read()[:400])
        return
    if co == "wyciecie":
        stan(wyciecie=[int(x) for x in a[1:5]] if len(a) >= 5 else None)
        print(stan())
        return
    with rek.Rek() as r:
        if co == "tryb":
            print(r.maska(r.tryb())[:400])
        elif co == "play":
            r.play(*([x for x in a[1:3] if x != "poziom"] or []))
            import klik_play
            klik_play.klik(r)
            print(r.wstrzyknij(pion="poziom" not in a))
        elif co == "wstrzyknij":
            print(r.wstrzyknij())
        elif co == "stop":
            r.stop_play()
        elif co == "przygotuj":
            przygotuj(r)
        elif co == "brama":
            brama(r, *(a[1:2] or []), **({"skala": float(a[2])} if len(a) > 2 else {}))
        elif co == "przelot":
            przelot(r, a[1], **({"skala": float(a[2])} if len(a) > 2 else {}))
        elif co == "kuznia":
            kuznia(r, **(json.loads(a[1]) if len(a) > 1 else {}))
        elif co == "jajko":
            jajko(r, **(json.loads(a[1]) if len(a) > 1 else {}))
        elif co == "awans":
            awans(r, int(a[1]), **(json.loads(a[2]) if len(a) > 2 else {}))
        elif co == "final":
            finał(r, **(json.loads(a[1]) if len(a) > 1 else {}))
        elif co == "gruz":                              # gruz <poziom> <strój> <plik z planami.json> [czas]
            n = int(a[1])
            if n:
                r.poziom(n)
                r.ubierz(*STROJE[a[2]])
                time.sleep(2.0)
            with open(a[3], encoding="utf-8") as f:
                gruz(r, json.load(f), czas=float(a[4]) if len(a) > 4 else 4.6)
        elif co == "seria":                             # seria <poziom> <strój> <strefa> <plan>: strój, awans w stroju, walka
            n, st_, strefa, plan = int(a[1]), a[2], a[3], a[4]
            r.poziom(n - 1)
            time.sleep(2.6)
            r.ubierz(*STROJE[st_])
            time.sleep(1.2)
            r.do_potwora("LasPasGra", strefa, 24)
            time.sleep(1.2)
            awans(r, n, czas=3.6)
            print(r.walka2("LasPasGra", strefa, "lv%d" % n, PLANY[plan], po=2.0, od=-3.6))
        elif co == "partia":                            # partia <krok> <krok> …: nagrania wersji 2 (KROKI)
            partia(r, a[1:] or list(KROKI))
        elif co == "koniec":                            # koniec <dane tańca.json> [{"probki": [0.5, 3.0], "v": 0}]
            koniec(r, a[1], **(json.loads(a[2]) if len(a) > 2 else {}))
        elif co == "zdjecie":
            print(zdjecie(r, a[1]))
        elif co == "poziom":
            print(r.poziom(int(a[1])))
        elif co == "stroj":
            r.ubierz(*STROJE[a[1]])
        elif co == "luau":
            with open(a[1], encoding="utf-8") as f:
                print(r.maska(r.luau(f.read(), a[2] if len(a) > 2 else "Client")))
        elif co == "l":
            print(r.maska(r.luau(a[1], a[2] if len(a) > 2 else "Client")))
        elif co == "rez":
            print(r.maska(r.rez(a[1], json.loads(a[2]) if len(a) > 2 else None))[:3000])
        elif co == "walka":                             # walka <kraina> <strefa> <nazwa> <plan> [po] [maks]
            kr, strefa, nazwa, plan = a[1:5]
            po = float(a[5]) if len(a) > 5 else 2.2
            maks = float(a[6]) if len(a) > 6 and a[6] != "-" else None
            od = float(a[7]) if len(a) > 7 else None
            print((r.walka2(KONTENERY[kr], strefa, nazwa, PLANY[plan] if plan != "-" else None, po=po, maks=maks, od=od) or [None])[0])
        elif co == "gdzie":
            print(pol_kota(r))
        elif co == "konsola":
            t = r.call("get_console_output", {})["text"] or ""
            print(r.maska(t[-int(a[1]) if len(a) > 1 else -3000:]))
        else:
            print("nieznane polecenie", co)


if __name__ == "__main__":
    main()
