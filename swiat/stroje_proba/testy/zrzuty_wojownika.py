#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Zrzuty w Play: zestawy Wojownika na kocie w świecie i poprawione nakrycie głowy Zwiadowcy (2.12.2026, najwyżej 4).

    python -B swiat/stroje_proba/testy/zrzuty_wojownika.py [--wyj <folder>] [--bez-okna]

Zasada Karola (2.12, ok. 21:40): w nocy, gdy nikogo nie ma przy komputerze, wolno wysunąć okno Studio na wierzch.
Warunek: brak ruchu klawiatury i myszy od co najmniej 10 minut (GetLastInputInfo) TUŻ przed wysunięciem — inaczej
nic nie wysuwamy i kończymy kodem 2. Przed wysunięciem zaciemnienie ekranu (tools/ekran_zaciemnienie.py --do 07:30,
osobny proces — zostaje), potem tools/studio_okno.py --na-wierzch, zrzuty, na koniec okno Studio zminimalizowane.
Play przez SesjaPlay (znacznik próby — zapis gracza nietknięty, Play zatrzymany w finally); strój jak w próbie:
kowal „daj” + Sklep „zaloz” (Wojownik), atrybut StrojKotaProba (nakrycie Zwiadowcy).
"""
import argparse
import ctypes
import os
import subprocess
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(TU)))
sys.path.insert(0, os.path.join(REPO, "swiat", "test_walki2", "testy"))
sys.path.insert(0, os.path.join(REPO, "tools"))
from sesja_play import SesjaPlay, log  # noqa: E402

GRACZ = 'local g = game:GetService("Players"):GetPlayers()[1] local H = game:GetService("HttpService") '
UJECIA = (  # (plik, klasa, rasa, zestaw Wojownika albo None, przymiarka StrojKotaProba)
    ("1_wojownik_czlowiek_giermek.jpg", "Warrior", "Human", "giermek", None),
    ("2_wojownik_elf_targowy.jpg", "Warrior", "Elf", "targowy", None),
    ("3_wojownik_goblin_kuchenny.jpg", "Warrior", "Goblin", "kuchenny", None),
    ("4_zwiadowca_czlowiek_kaptur_tropiciela.jpg", "Scout", "Human", None, "tropiciel"),
)
KAMERA = r'''
local P = game:GetService("Players").LocalPlayer
local l = workspace:FindFirstChild("KotyRasSwiatLokalne")
local kot = l and l:FindFirstChild(P.Name)
local hrp = kot and kot:FindFirstChild("HumanoidRootPart")
if not hrp then return "" end
local c = hrp.CFrame
local cel = c.Position + Vector3.new(0, 0.9, 0)
local oko = cel + c.LookVector * 5.2 + c.RightVector * 2.6 + Vector3.new(0, 1.1, 0)
return string.format("%f,%f,%f;%f,%f,%f", oko.X, oko.Y, oko.Z, cel.X, cel.Y, cel.Z)
'''


def bezczynnosc():
    class L(ctypes.Structure):
        _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]
    li = L()
    li.cbSize = ctypes.sizeof(L)
    ctypes.windll.user32.GetLastInputInfo(ctypes.byref(li))
    return (ctypes.windll.kernel32.GetTickCount() - li.dwTime) / 1000.0


def minimalizuj_studio():
    import studio_okno as SO
    for h, tytul, _min in SO.okna_studio():
        ctypes.windll.user32.ShowWindow(h, 6)   # SW_MINIMIZE
        log("zminimalizowane:", tytul[:60])


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--wyj", default=os.path.join(TU, "..", "klatki", "zrzuty_wojownika"))
    ap.add_argument("--bez-okna", action="store_true", help="nie wysuwaj okna (zrzuty mogą wyjść czarne)")
    a = ap.parse_args()
    os.makedirs(a.wyj, exist_ok=True)
    wysuniete = False
    if not a.bez_okna:
        b = bezczynnosc()
        log("bezczynność klawiatury i myszy: %.0f s" % b)
        if b < 600:
            log("ktoś używa komputera (mniej niż 10 min bez ruchu) — nie wysuwam okna Studio")
            return 2
        subprocess.Popen([sys.executable, "-B", os.path.join(REPO, "tools", "ekran_zaciemnienie.py"), "--do", "07:30"],
                         creationflags=0x00000008 | 0x00000200 if os.name == "nt" else 0)   # DETACHED, NEW_GROUP
        time.sleep(3)
        r = subprocess.run([sys.executable, "-B", os.path.join(REPO, "tools", "studio_okno.py"), "--na-wierzch"])
        wysuniete = r.returncode == 0
        log("okno Studio na wierzchu:", wysuniete)
    zrobione = []
    try:
        with SesjaPlay(None, timeout=240) as sp:
            for plik, klasa, rasa, zestaw, proba in UJECIA:
                sp.luau(GRACZ + 'g:SetAttribute("StrojKotaProba", %s) g:SetAttribute("Class", "%s") g:SetAttribute("Race", "%s") '
                        'return "ok"' % ('"%s"' % proba if proba else "nil", klasa, rasa), "Server")
                time.sleep(1.0)
                if zestaw:
                    for r in ("helm", "zbroja", "pas", "rekawice", "buty"):
                        i = "kot_rycerz_%s_%s" % (zestaw, r)
                        sp.luau(GRACZ + 'workspace.KowalProba.Sygnaly.SterowanieSerwera:Invoke("daj", g, "%s") '
                                'workspace.KowalProba.Sygnaly.Sklep:Invoke("zaloz", g, "%s") return "ok"' % (i, i), "Server")
                        time.sleep(0.3)
                time.sleep(2.0)
                k = sp.luau(KAMERA).strip().strip('"')
                if not k:
                    log("brak kota gracza — pomijam", plik)
                    continue
                oko, cel = ([float(v) for v in x.split(",")] for x in k.split(";"))
                im = sp.zrzut(oko, cel)
                im.save(os.path.join(a.wyj, plik), quality=88)
                zrobione.append(plik)
                log("zrzut:", plik, im.size)
            sp.luau(GRACZ + 'g:SetAttribute("StrojKotaProba", nil) return "ok"', "Server")
    finally:
        if wysuniete:
            minimalizuj_studio()
    log("gotowe:", zrobione)
    return 0 if zrobione else 1


if __name__ == "__main__":
    sys.exit(main())
