#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba w Play: scena „król daje klucz” gra raz. Dwa wejścia do gry na MAGAZYNIE PRÓBY (nigdy na zapisie człowieka).

    python -B tools/studio/proba_zapisu_krola.py <folder wyników poza repo> --studio <id>

Paweł 22.12.2026: „Utrwalić zapisy, żeby cutscena z królem się nie powtarzała”. Wejście 1: scena gra do otwarcia bramy,
a rekord w magazynie próby ma otwartą bramę najpóźniej ok. 25 s później, zanim gracz wyjdzie (zapis pilny). Wejście 2:
brama otwarta, króla nie ma, scena nie rusza także przy samej bramie. Rekord próby kasowany na początku i na końcu.
"""
import argparse
import json
import os
import sys
import time

sys.dont_write_bytecode = True
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for s in (os.path.join(REPO, "swiat", "stan_gracza"), os.path.join(REPO, "tools"), os.path.dirname(os.path.abspath(__file__))):
    sys.path.insert(0, s)
import dane as DANE  # noqa: E402
import zapis_prob as ZP  # noqa: E402
import zbuduj as ZB  # noqa: E402
from proba_uwag_karola import Komputer  # noqa: E402
from studio_mcp import StudioMCP  # noqa: E402

D = DANE.aktualny()[1]
MAGAZYN = D["zapis"]["magazyn"] + D["zapis"]["przyrostek_studio"] + D["zapis"]["proba"]["przyrostek"]
REKORD = ('local g=game:GetService("Players"):GetPlayers()[1] local v=game:GetService("DataStoreService"):GetDataStore("%s"):GetAsync("%s"..g.UserId) '
          'local p=v and (v.profil or v) return game:GetService("HttpService"):JSONEncode({b=p and p.pakiety and p.pakiety.brama_lesna or false})'
          % (MAGAZYN, D["zapis"]["klucz"]))
STAN = '''local g=game:GetService("Players").LocalPlayer local K=workspace:FindFirstChild("BramaKlodka") local k=K.Sygnaly.SterowanieKlienta:Invoke("krol")
local z=workspace:FindFirstChild("StanGracza") return game:GetService("HttpService"):JSONEncode({gotowa=g:GetAttribute("BramaGotowa"),klucz=g:GetAttribute("BramaKlucz"),otwarta=g:GetAttribute("BramaOtwarta"),
widzial=g:GetAttribute("BramaKrolWidzial"),krol=k,start=K:GetAttribute("KrolScenaStart"),etap=K:GetAttribute("KrolScena"),zapis=z and z:GetAttribute("ZapisStan"),proba=K:GetAttribute("TrybProby"),odnowa=g:GetAttribute("BramaOdNowa")})'''
# postać 9 studów od króla (albo od bramy), scena rusza sama
PODEJDZ = '''local D=require(workspace.BramaKlodka.Moduly.DaneBramy) local S=require(workspace.BramaKlodka.Moduly.ScenkaBramy) local b=S.brama(D)
local r=game:GetService("Players").LocalPlayer.Character.HumanoidRootPart local m=workspace.BramaKlodka.Sygnaly.SterowanieKlienta:Invoke("krol").miejsce
local cel=m and Vector3.new(m[1],m[2],m[3]) or b.srodek
local d=Vector3.new(r.Position.X-cel.X,0,r.Position.Z-cel.Z) d=d.Magnitude>1 and d.Unit or Vector3.zAxis local p=cel+d*9 r.CFrame=CFrame.lookAt(Vector3.new(p.X,r.Position.Y+1,p.Z),Vector3.new(cel.X,r.Position.Y+1,cel.Z))
return string.format("%.0f %.0f %.0f",p.X,p.Y,p.Z)'''


def edit(studio, kod):
    with StudioMCP(timeout=90) as m:
        return ZP._luau(lambda n, d, t: m.call(n, d, timeout=t), kod, {"studio_id": studio})


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("folder")
    ap.add_argument("--studio", required=True)
    a = ap.parse_args()
    kasuj = ZB.NAGLOWEK_MIEJSCA.replace("__MIEJSCE__", str(ZB.MIEJSCE)) + ZB.kod_zapisu(D, kasuj=True, proba=True)
    wyniki = []
    print("rekord próby:", edit(a.studio, kasuj)[:160])
    try:
        for wejscie in (1, 2):
            print("magazyn próby:", edit(a.studio, ZP.kod_magazynu()))
            with Komputer(a.folder, a.studio) as t:
                t.wyniki = wyniki

                def stan():
                    return json.loads(t.lu(STAN))
                for _ in range(25):
                    s = stan()
                    if s.get("gotowa"):
                        break
                    time.sleep(1)
                t.punkt("wejście %d: zapis na magazynie próby, bez trybu od nowa" % wejscie,
                        "magazyn próby" in str(s["zapis"]) and not s["proba"] and not s.get("odnowa"), s["zapis"])
                if wejscie == 1:
                    t.punkt("nowy gracz: brama zamknięta", not s.get("otwarta") and not s.get("klucz"), s)
                for _ in range(3 if wejscie == 1 else 2):
                    print("   podejście:", t.lu(PODEJDZ)[:120])
                    time.sleep(4)
                    if stan().get("start"):
                        break
                if wejscie == 1:
                    t0 = time.time()
                    while time.time() - t0 < 70 and not stan().get("otwarta"):
                        time.sleep(1)
                    s = stan()
                    t.punkt("scena króla otworzyła bramę", s.get("otwarta") and s.get("start"), s.get("etap"))
                    t.zrzut("krol_wejscie1")
                    t0, r = time.time(), None
                    while time.time() - t0 < 30:
                        r = json.loads(t.lu(REKORD, "Server"))["b"]
                        if r and r.get("otwarta"):
                            break
                        time.sleep(1.5)
                    t.punkt("otwarta brama w zapisie jeszcze w trakcie gry", r and r.get("otwarta"), "%.0f s, %s" % (time.time() - t0, r))
                else:
                    s = stan()
                    t.punkt("po ponownym wejściu brama otwarta z zapisu", s.get("otwarta") and s.get("widzial"), s)
                    t.punkt("króla nie ma i scena nie rusza", not s.get("start") and not s.get("etap"), s.get("krol"))
                    t.zrzut("krol_wejscie2")
            time.sleep(8)  # zapis wyjścia i zwolnienie sesji przed drugim wejściem
    finally:
        print("sprzątanie:", edit(a.studio, kasuj)[:160])
    print("WYNIK: %d/%d" % (sum(wyniki), len(wyniki)))
    return 0 if wyniki and all(wyniki) else 1


if __name__ == "__main__":
    sys.exit(main())
