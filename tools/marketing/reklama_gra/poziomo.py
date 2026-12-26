#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Poziomy film ze zwykłej rozgrywki na stronę gry (kamera i ekran gry, bez naszej reżyserii): poziomo.py <scena>…"""
import json, os, sys, time
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rek
import sceny as S
from rek import FW, KOD, log


def czysty_hud(r):
    """Zostaje ekran gracza; znikają tylko rzeczy próby (przycisk ADM, tablice z nazwą konta)."""
    r.rez("opcje", {"czysto": False, "pasy": False, "fov": "brak", "fovSkala": "brak"})
    r.rez("bezImienia")


def bieg(r, strefa="s1", czas=3.4, nazwa="h_bieg", odl=46, bok=0):
    c = r.potwor("LasPasGra", strefa)
    p = r.js((KOD["pozycja_potwora"] % c["id"]).replace("PustyniaPasGra", "LasPasGra"), "Server")
    r.przenies(p[0] - odl, p[1] + 3.2, p[2] + bok)
    time.sleep(1.4)
    S.za_kotem(r, 15, 6)
    czysty_hud(r)
    time.sleep(0.5)
    r.start(nazwa)
    r.luau('local h = game:GetService("Players").LocalPlayer.Character.Humanoid task.spawn(function() for _ = 1, 40 do h:MoveTo(Vector3.new(%f, %f, %f)) task.wait(0.12) end end) return "idzie"' % (p[0] - 6, p[1], p[2]))
    time.sleep(czas)
    r.stop(strefa=strefa)


def walka(r, strefa, nazwa, po=2.6, od=None, maks=None):
    czysty_hud(r)
    print((r.walka2("LasPasGra", strefa, nazwa, None, po=po, od=od, maks=maks) or [None])[0])


def awans(r, n, nazwa="h_awans", czas=3.2):
    czysty_hud(r)
    S.za_kotem(r, -11, 3.4)
    time.sleep(0.4)
    r.start(nazwa)
    r.poziom(n)
    time.sleep(czas)
    r.stop(poziom=n)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    with rek.Rek() as r:
        for a in sys.argv[1:]:
            q = a.split(":")
            log("==", a)
            if q[0] == "poziom":
                print(r.poziom(int(q[1])))
            elif q[0] == "stroj":
                r.ubierz(*S.STROJE[q[1]])
                time.sleep(1.5)
            elif q[0] == "bieg":
                bieg(r, *(q[1:2] or ["s1"]))
            elif q[0] == "walka":
                walka(r, q[1], q[2], po=float(q[3]) if len(q) > 3 else 2.6, od=float(q[4]) if len(q) > 4 and q[4] != "-" else None, maks=float(q[5]) if len(q) > 5 else None)
            elif q[0] == "awans":
                awans(r, int(q[1]))
            elif q[0] == "czekaj":
                time.sleep(float(q[1]))


if __name__ == "__main__":
    main()
