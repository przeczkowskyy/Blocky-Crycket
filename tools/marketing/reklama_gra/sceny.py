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


def brama(r, id_="bagno", czas=36, skala=None):
    """Klucz wypada ze Strażnika, kot podnosi, otwiera kłódkę, wrota, przelot: haczyk prób gry, bez walki; można powtarzać."""
    r.luau(KOD["cutscenki_zapomnij"].replace('"pustynia"', '"%s"' % id_), "Server")
    r.do_potwora(KRAINA_PRZED[id_], "straznik", 13)
    za_kotem(r)
    r.rez("opcje", {"czysto": True, "fovSkala": skala or "brak"})
    time.sleep(0.6)
    r.start("brama_" + id_)
    r.luau('return tostring(workspace.BramyKrain.Sygnaly.SterowanieKlienta:Invoke("sekwencja", "%s"))' % id_)
    time.sleep(czas)                                        # bez odpytywania: każde polecenie przywraca kamerę
    b = r.stop(id=id_)
    log("etapy:", r.luau('return tostring(workspace.BramyKrain:GetAttribute("BramaKrainyCzasy"))'))
    r.rez("opcje", {"czysto": False, "fovSkala": "brak"})
    return b


def przelot(r, id_, czas=17, skala=None):
    r.rez("opcje", {"czysto": True, "fovSkala": skala or "brak"})
    r.start("przelot_" + id_)
    r.luau('local g = game:GetService("Players"):GetPlayers()[1] return tostring(workspace.CutscenkaBiomu.Sygnaly.SterowanieCutscenki:Invoke("odtworz", g.Name, "%s"))' % id_, "Server")
    time.sleep(czas)
    b = r.stop(id=id_)
    r.rez("opcje", {"czysto": False, "fovSkala": "brak"})
    return b


def kuznia(r, przedmiot="unique_smok", rz="Unique", tor=None, czas=9.5, fov=None, skala=None):
    """Prawdziwa scenka kowala z bębnem; kamera gry albo własna (tor w świecie)."""
    r.luau('local m = workspace.KowalProba.Kuznia local cf = m:GetBoundingBox() local l = m:GetPivot().LookVector '
           'local h = game:GetService("Players"):GetPlayers()[1].Character local p = cf.Position + Vector3.new(l.X, 0, l.Z).Unit * 17 '
           'h:PivotTo(CFrame.lookAt(Vector3.new(p.X, 4.5, p.Z), Vector3.new(cf.X, 4.5, cf.Z))) return tostring(p)', "Server")
    time.sleep(3.0)
    r.rez("opcje", {"czysto": True, "fov": fov or "brak", "fovSkala": skala or "brak"})
    if tor:
        r.rez("tor", tor)
    r.start("kuznia_" + przedmiot)
    r.rez("kuznia", {"przedmiot": przedmiot, "slot": "Weapon", "rzadkosc": rz, "strona": "dol", "wysokosc": 0.17, "poWyniku": 5})
    time.sleep(czas)
    b = r.stop(przedmiot=przedmiot)
    if tor:
        r.rez("tor")
    r.rez("opcje", {"czysto": False, "fov": "brak", "fovSkala": "brak"})
    log("kuźnia, błąd:", r.luau('return tostring(workspace.Reklama:GetAttribute("BladKuzni"))'))
    return b


def jajko(r, co="jajko_lesne:jelonek_gaju", czas=13, fov=None, tor=None, skala=None):
    r.czekaj(lambda: r.luau('return tostring(workspace.PetyProba:GetAttribute("KlientPetowGotowy"))') == "true", 60, 1.0)
    r.luau('local m = workspace.JajkoKorowePodglad:FindFirstChild("Jajko korowe") local h = game:GetService("Players"):GetPlayers()[1].Character.HumanoidRootPart '
           'local cf = m:GetPivot() h.CFrame = CFrame.lookAt(cf.Position + cf.LookVector * 9 + Vector3.new(0, 4, 0), cf.Position + Vector3.new(0, 4, 0)) return "stoi"', "Server")
    time.sleep(3.5)
    r.rez("opcje", {"czysto": True, "fov": fov or "brak", "fovSkala": skala or "brak"})
    if tor:
        r.rez("tor", tor)
    r.start("jajko")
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


def finał(r, nazwa="wielki", twarz=3.4, tyl=1.6, po=8.0, skalaD=0.74):
    """Powrót do Strażnika: czas sceny stoi na zbliżenie twarzy i na plecy kota, potem prawdziwy cios i rozpad."""
    kont = "LasPasGra"
    c = r.do_potwora(kont, "straznik", 14)
    if not c:
        return
    r.rez("opcje", {"fovDobicia": skalaD})
    r.rez("plan", PLANY["final_twarz"])
    for proba in range(4):
        r.luau((KOD["walcz"] % c["id"]).replace("PustyniaPasGra", kont))
        if r.czekaj(lambda: r.st().get("faza") == "odtwarzanie", 6, 0.1):
            break
        c = r.do_potwora(kont, "straznik", 13) or c
    r.czekaj(lambda: (r.st().get("tau") or 0) > 0.80, 6, 0.03)
    s = r.odtw('"wstrzymaj", true')
    log("  stoi na", s.get("tau"), "zwycięzca", s.get("zwyciezca"), "powalenie", s.get("tPokonany"), "zdarzeń", s.get("zdarzen"))
    r.start(nazwa)
    r.rez("plan", PLANY["final_twarz"])
    time.sleep(twarz)
    r.rez("plan", PLANY["final"])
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


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    co = a[0]
    if co == "okno":
        print(json.dumps(rek.okno_stan()))
        return
    if co == "ustaw":
        print(rek.okno_ustaw(*[int(x) for x in a[1:5]]), json.dumps(rek.okno_stan()))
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
