#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba Play: postacie graczy przechodzą przez siebie (src/server/GraczeBezZderzen, 25.12.2026). Bez zrzutów.

    python -B tools/proba_zderzen.py [--studio <id>]

Studio ma jednego gracza, więc drugim jest kopia jego postaci (tylko w kopii gry na czas Play):
  z1) grupa kolizji „Gracze” jest, nie zderza się ze sobą, a z resztą świata tak;
  z2) wszystkie części postaci są w tej grupie, u serwera i u klienta;
  z3) dwie postacie postawione w tym samym punkcie zostają na miejscu i stoją na ziemi;
  z4) kontrola: ta sama próba z kopią w grupie Default (dawne zasady) rozsuwa postacie — próba naprawdę coś mierzy;
  z5) po odrodzeniu nowa postać też jest w grupie.
Kod 0 = wszystko dobrze.
"""
import argparse
import os
import sys
import time

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "tools", "studio"))
import film_walk_krain as F  # noqa: E402

GRUPA = ('return H:JSONEncode({ jest = workspace:IsCollisionGroupRegistered("Gracze"), '
         'ze_soba = workspace:CollisionGroupsAreCollidable("Gracze", "Gracze"), '
         'ze_swiatem = workspace:CollisionGroupsAreCollidable("Gracze", "Default") })')
CZESCI = ('local c = game:GetService("Players"):GetPlayers()[1].Character local n, zle = 0, {} '
          'for _, d in c:GetDescendants() do if d:IsA("BasePart") then n += 1 if d.CollisionGroup ~= "Gracze" then table.insert(zle, d.Name) end end end '
          'return H:JSONEncode({ czesci = n, zle = zle })')
# kopia postaci w tym samym punkcie; po 2 s mierzymy, o ile rozsunęły się w poziomie i czy gracz stoi na ziemi
DRUGI = ('local g = game:GetService("Players"):GetPlayers()[1] local c = g.Character local h = c:FindFirstChildOfClass("Humanoid") '
         'local r = c.HumanoidRootPart local start = r.Position local cf = c:GetPivot() '
         'c.Archivable = true local k = c:Clone() k.Name = "DrugiGraczProba" '
         'for _, d in k:GetDescendants() do if d:IsA("LuaSourceContainer") then d:Destroy() end end '
         'for _, d in k:GetDescendants() do if d:IsA("BasePart") then d.CollisionGroup = "%s" end end '
         'k:PivotTo(cf) k.Parent = workspace task.wait(2) '
         'local a, b = r.Position, k:FindFirstChild("HumanoidRootPart") and k.HumanoidRootPart.Position or start '
         'local function poz(u, v) return Vector3.new(u.X - v.X, 0, u.Z - v.Z).Magnitude end '
         'local w = { gracz = poz(a, start), drugi = poz(b, start), razem = poz(a, b), wys = a.Y - start.Y, ziemia = h.FloorMaterial.Name } '
         'k:Destroy() return H:JSONEncode(w)')
ODRODZ = ('local g = game:GetService("Players"):GetPlayers()[1] local stara = g.Character g:LoadCharacterAsync() '
          'local t0 = os.clock() while (g.Character == stara or not g.Character or not g.Character:FindFirstChild("HumanoidRootPart")) and os.clock() - t0 < 15 do task.wait(0.1) end '
          'task.wait(1.5) return tostring(g.Character ~= stara)')
WYNIKI = []


def punkt(nazwa, dobrze, opis):
    WYNIKI.append(bool(dobrze))
    F.log("%s %s: %s" % ("OK  " if dobrze else "ŹLE ", nazwa, opis))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--studio", default=None)
    a = ap.parse_args()
    with F.Film(os.path.join(os.environ.get("TEMP", "."), "proba_zderzen"), "zderzenia", a.studio, wierzch=False) as f:
        ser = lambda kod: f.js(kod, "Server")  # noqa: E731
        f.bez_poradnika()
        time.sleep(1.5)
        g = ser(GRUPA)
        punkt("z1 grupa kolizji", g.get("jest") and g.get("ze_soba") is False and g.get("ze_swiatem") is True, g)
        s, k = ser(CZESCI), f.js(CZESCI)
        punkt("z2 części postaci", s.get("czesci", 0) >= 6 and not s.get("zle") and not k.get("zle"), {"serwer": s, "klient": k})
        w = ser(DRUGI % "Gracze")
        punkt("z3 dwie postacie w jednym punkcie", w.get("razem", 99) < 0.5 and w.get("gracz", 99) < 0.5 and w.get("ziemia") != "Air" and abs(w.get("wys", 9)) < 0.5, w)
        w = ser(DRUGI % "Default")
        punkt("z4 kontrola: dawne zasady rozsuwają", w.get("razem", 0) > 0.8, w)
        nowa = f.luau(ODRODZ, "Server")
        s = ser(CZESCI)
        punkt("z5 po odrodzeniu", nowa == "true" and s.get("czesci", 0) >= 6 and not s.get("zle"), s)
    dobrych = sum(WYNIKI)
    print("\n%d z %d punktów OK" % (dobrych, len(WYNIKI)))
    return 0 if WYNIKI and dobrych == len(WYNIKI) else 1


if __name__ == "__main__":
    sys.exit(main())
