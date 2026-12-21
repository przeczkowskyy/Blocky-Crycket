#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Wdraża źródła filmu (zrodla/*.luau) do osobnego miejsca filmowego w Studio i przygotowuje miejsce.

    python -B swiat/zapowiedz_film/wdroz.py [--studio <id>] [--plany] [--potwory] [--zapisz]

- każdy plik `zrodla/<Nazwa>.luau` staje się ModuleScriptem `ReplicatedStorage.FilmZapowiedz.<Nazwa>`;
- miejsce: bez postaci gracza (Players.CharacterAutoLoads = false), folder `Workspace.FilmZapowiedz` (atrybut
  `Wygenerowane`);
- `--plany` buduje plany zdjęciowe od nowa (moduł `Plany.zbuduj()` w trybie Edit);
- `--zapisz` zapisuje miejsce (plik lokalny `%LOCALAPPDATA%\\BlockyCrycket\\marketing\\film\\zapowiedz1.rbxlx`).
Miejsce filmowe to NIE jest wspólne miejsce gry (Team Create) — tu wolno zmieniać Lighting.
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
ZRODLA = os.path.join(TU, "zrodla")
# moduły gry używane w filmie bez zmian (rigi postaci z klocków i ich budowniczy) — wdrażane z oryginalnych plików
DODATKI = {
    "RigNpc": "swiat/npc_gra/zrodla/RigNpc.luau",
    "LogikaNpc": "swiat/npc_gra/zrodla/LogikaNpc.luau",
    "RigKrola": "swiat/brama_klodka/zrodla/RigKrola.luau",
    "RigMaga": "swiat/npc_gra/zrodla/rigi/Rig_mag.luau",
    "RigKowal": "swiat/kowal_proba/zrodla/RigKowal.luau",
    "RigPetow": "swiat/pety_proba/zrodla/RigPetow.luau",
    "LogikaPetow": "swiat/pety_proba/zrodla/LogikaPetow.luau",
    "RigPeta": "swiat/pety_proba/zrodla/rigi/Rig_lisciolis.luau",
    # potwory z gry (D-296: klockowe) grają klipami gry; kot w zbrojach gry (moduł zakładania z src/shared)
    "Klipy": "swiat/test_walki2/zrodla/Klipy.luau",
    "StrojeKotaSiatki": "src/shared/StrojeKotaSiatki.luau",
    # cios kota = klip ataku z gry (próbki pozy co 1/30 s), odtwarzany w filmie we własnym tempie
    "KlipAtakKota": "src/shared/KlipyKota/atak.luau",
}
# potwory z miejsca gry (Workspace/TestWalki2/Aktorzy, przeniesione narzędziem tools/marketing/modele_z_gry.py do
# ReplicatedStorage.FilmAktorzy); ich klipy: moduły DaneAktorow z swiat/test_walki2/zbuduj.py (te same co w grze)
POTWORY = ["lesny_slime", "muchomornik", "cierniowy_wilk", "lesny_troll", "straznik_lasu"]


def moduly_potworow():
    sys.path.insert(0, os.path.join(REPO, "swiat", "test_walki2"))
    import zbuduj  # noqa: E402
    moduly, _ = zbuduj.moduly_danych()
    wynik = {k: [] for k in POTWORY}
    for sciezka, zrodlo in moduly:
        for k in POTWORY:
            baza = "Moduly/DaneAktorow/" + k
            if sciezka == baza or sciezka.startswith(baza + "/"):
                wynik[k].append((sciezka[len(baza):].lstrip("/"), zrodlo))
    return wynik


def dlugi_napis(s):
    n = 0
    while ("]" + "=" * n + "]") in s:
        n += 1
    return "[" + "=" * n + "[" + s + "]" + "=" * n + "]"


def luau(kod, studio=None, dm="Edit", timeout=600):
    with tempfile.NamedTemporaryFile("w", suffix=".luau", delete=False, encoding="utf-8") as f:
        f.write(kod)
        p = f.name
    try:
        cmd = [sys.executable, "-B", os.path.join(REPO, "tools", "studio_mcp.py"), "luau", p, "--dm", dm]
        if studio:
            cmd += ["--studio", studio]
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
        return r.returncode, (r.stdout or "") + (r.stderr or "")
    finally:
        os.remove(p)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--studio")
    ap.add_argument("--plany", action="store_true")
    ap.add_argument("--zapisz", action="store_true")
    ap.add_argument("--potwory", action="store_true", help="wdróż też klipy potworów gry (DaneAktorow)")
    a = ap.parse_args()
    moduly = []
    for n in sorted(os.listdir(ZRODLA)):
        if n.endswith(".luau"):
            with open(os.path.join(ZRODLA, n), encoding="utf-8") as f:
                moduly.append((n[:-5], f.read()))
    for nazwa, sc in DODATKI.items():
        with open(os.path.join(REPO, sc), encoding="utf-8") as f:
            moduly.append((nazwa, f.read()))
    czesci = ["local RS = game:GetService('ReplicatedStorage')",
              "local f = RS:FindFirstChild('FilmZapowiedz') or Instance.new('Folder')",
              "f.Name = 'FilmZapowiedz'; f.Parent = RS",
              "local function m(n, s) local o = f:FindFirstChild(n); if o then o:Destroy() end; local x = Instance.new('ModuleScript'); x.Name = n; x.Source = s; x.Parent = f end"]
    for nazwa, zrodlo in moduly:
        czesci.append("m(%s, %s)" % (dlugi_napis(nazwa), dlugi_napis(zrodlo)))
    czesci += ["game:GetService('Players').CharacterAutoLoads = false",
               "local w = workspace:FindFirstChild('FilmZapowiedz') or Instance.new('Folder')",
               "w.Name = 'FilmZapowiedz'; w:SetAttribute('Wygenerowane', true); w.Parent = workspace",
               "return 'moduly: %d'" % len(moduly)]
    kod, wyj = luau("\n".join(czesci), a.studio)
    print(wyj.strip()[-400:])
    if kod != 0:
        return kod
    if a.potwory:
        for klucz, lista in moduly_potworow().items():
            kod_p = ["local f = game.ReplicatedStorage.FilmZapowiedz",
                     "local d = f:FindFirstChild('DaneAktorow') or Instance.new('Folder'); d.Name = 'DaneAktorow'; d.Parent = f",
                     "local o = d:FindFirstChild(%s); if o then o:Destroy() end" % dlugi_napis(klucz)]
            glowny = [z for n, z in lista if n == ""][0]
            kod_p.append("local g = Instance.new('ModuleScript'); g.Name = %s; g.Source = %s"
                         % (dlugi_napis(klucz), dlugi_napis(glowny)))
            for n, z in lista:
                if n:
                    kod_p.append("do local x = Instance.new('ModuleScript'); x.Name = %s; x.Source = %s; x.Parent = g end"
                                 % (dlugi_napis(n), dlugi_napis(z)))
            kod_p += ["g.Parent = d", "return 'dane %s: %d klipow'" % (klucz, len(lista) - 1)]
            kod, wyj = luau("\n".join(kod_p), a.studio)
            print(wyj.strip()[-200:])
            if kod != 0:
                return kod
    if a.plany:
        kod, wyj = luau("local P = require(game.ReplicatedStorage.FilmZapowiedz.Plany)\nreturn P.zbuduj()", a.studio, timeout=900)
        print(wyj.strip()[-600:])
        if kod != 0:
            return kod
    if a.zapisz:
        r = subprocess.run([sys.executable, "-B", os.path.join(REPO, "tools", "studio_mcp.py"), "call", "save_place"]
                           + (["--args", '{"studio_id": "%s"}' % a.studio] if a.studio else []),
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
        print((r.stdout or r.stderr).strip()[-200:])
    return 0


if __name__ == "__main__":
    sys.exit(main())
