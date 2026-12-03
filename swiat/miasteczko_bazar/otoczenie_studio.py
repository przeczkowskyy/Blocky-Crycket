#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Wdrożenie otoczenia mapy (swiat/miasteczko_bazar/otoczenie.py) w Roblox Studio — osobny kontener
Workspace/OtoczenieMapy; miasteczka, krain, ich dalekiego tła ani cudzych scen nie dotyka.

    python -B swiat/miasteczko_bazar/otoczenie_studio.py --sucho      # bez Studio: co by zbudował
    python -B swiat/miasteczko_bazar/otoczenie_studio.py --sprawdz    # Studio, tylko odczyt: czy Studio = plik
    python -B swiat/miasteczko_bazar/otoczenie_studio.py              # budowa / odbudowa (Studio w Edit)
    python -B swiat/miasteczko_bazar/otoczenie_studio.py --usun       # usunięcie kontenera

Zanim cokolwiek zmieni (wspólne miejsce Team Create): właściwe miejsce, Studio w Edit, kontener albo go nie ma, albo
ma atrybut Wygenerowane (inaczej cudza rzecz → STOP). Budowa: tools/studio_buduj.py (punkt ChangeHistory przed i po,
kasuje tylko kontener z atrybutem Wygenerowane), potem modele dostają ModelStreamingMode = Persistent — otoczenie stoi
dalej niż promień streamingu (1024 st), więc bez tego telefon gracza by go nie dostał — i kontrola: Studio = plik
(każda część: nazwa, położenie i rozmiar co do 0,02 st, kolor). Lighting nietknięty, nic nie zapisuje ani nie publikuje.
"""
import argparse
import json
import os
import subprocess
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path.insert(0, os.path.join(REPO, "tools"))

from studio_mcp import StudioMCP, first_studio_id  # noqa: E402

MIEJSCE = 129485428021967
KORZEN = "OtoczenieMapy"
PLIK = os.path.join(TU, "otoczenie", "czesci.json")

STAN = r'''
if game.PlaceId ~= __MIEJSCE__ then return "STOP: inne miejsce" end
if game:GetService("RunService"):IsRunning() then return "STOP: Studio jest w trybie Play" end
local f = workspace:FindFirstChild("__KORZEN__")
if not f then return "BRAK" end
if f:GetAttribute("Wygenerowane") ~= true then return "STOP: Workspace/__KORZEN__ bez atrybutu Wygenerowane — nie ruszam" end
return "JEST"
'''

ZGODNOSC = r'''
local f = workspace:FindFirstChild("__KORZEN__")
if not f then return "BRAK" end
local W = __WIERSZE__
local czesci = {}
for _, d in f:GetDescendants() do if d:IsA("BasePart") then table.insert(czesci, d) end end
if #czesci ~= #W then return "INNA: w Studio " .. #czesci .. " części, w pliku " .. #W end
local zajete, brak = {}, 0
for _, r in W do
	local znal = false
	for _, d in czesci do
		if not zajete[d] and d.Name == r[1] and (d.Position - Vector3.new(r[2], r[3], r[4])).Magnitude < 0.02
			and (d.Size - Vector3.new(r[5], r[6], r[7])).Magnitude < 0.02 and string.upper(d.Color:ToHex()) == r[8] then
			zajete[d] = true
			znal = true
			break
		end
	end
	if not znal then brak += 1 end
end
local modele, trwale = 0, 0
for _, d in f:GetDescendants() do
	if d:IsA("Model") then
		modele += 1
		if d.ModelStreamingMode == Enum.ModelStreamingMode.Persistent then trwale += 1 end
	end
end
if brak > 0 then return "INNA: brak " .. brak .. " z " .. #W .. " części pliku" end
return string.format("ZGODNA (%d części, modeli %d, Persistent %d)", #W, modele, trwale)
'''

TRWALE = r'''
local CH = game:GetService("ChangeHistoryService")
local f = workspace:FindFirstChild("__KORZEN__")
if not f or f:GetAttribute("Wygenerowane") ~= true then return "STOP: brak kontenera z atrybutem Wygenerowane" end
CH:SetWaypoint("Otoczenie mapy: przed Persistent")
local n = 0
for _, d in f:GetDescendants() do
	if d:IsA("Model") and d.ModelStreamingMode ~= Enum.ModelStreamingMode.Persistent then
		d.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
		n += 1
	end
end
CH:SetWaypoint("Otoczenie mapy: po Persistent")
return "Persistent ustawione teraz: " .. n
'''


def wiersze(d):
    return [[c[14], c[2], c[3], c[4], c[8], c[9], c[10], c[11].upper()] for c in d["czesci"]]


def luau(v):
    return json.dumps(v, ensure_ascii=False).replace("[", "{").replace("]", "}")


def main():
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Otoczenie mapy w Studio (osobny kontener OtoczenieMapy)")
    ap.add_argument("--sucho", action="store_true")
    ap.add_argument("--sprawdz", action="store_true")
    ap.add_argument("--usun", action="store_true")
    a = ap.parse_args()
    with open(PLIK, encoding="utf-8") as f:
        d = json.load(f)
    print("Workspace/%s: %d części w pliku" % (KORZEN, len(d["czesci"])))
    if a.sucho:
        return 0
    zgodnosc = ZGODNOSC.replace("__KORZEN__", KORZEN).replace("__WIERSZE__", luau(wiersze(d)))
    with StudioMCP() as s:
        sid = first_studio_id(s)
        if not sid:
            print("Roblox Studio nie jest podłączone")
            return 1

        def wykonaj(kod):
            r = s.call("execute_luau", {"code": kod, "datamodel_type": "Edit", "studio_id": sid}, timeout=180)
            if r["is_error"]:
                raise RuntimeError(r["text"])
            return r["text"].strip()

        stan = wykonaj(STAN.replace("__MIEJSCE__", str(MIEJSCE)).replace("__KORZEN__", KORZEN))
        print("stan:", stan)
        if stan.startswith("STOP"):
            return 1
        if a.sprawdz:
            if stan == "JEST":
                print("zgodność:", wykonaj(zgodnosc))
            return 0
    # budowa / usunięcie — narzędziem wspólnym (punkty ChangeHistory, tylko kontener z atrybutem Wygenerowane)
    wywolanie = [sys.executable, "-B", os.path.join(REPO, "tools", "studio_buduj.py"), PLIK, "--paczka", "120"]
    if a.usun:
        wywolanie.append("--usun")
    r = subprocess.run(wywolanie, cwd=REPO)
    if r.returncode:
        print("studio_buduj zakończył się kodem", r.returncode)
        return 1
    if a.usun:
        return 0
    with StudioMCP() as s:
        sid = first_studio_id(s)
        r = s.call("execute_luau", {"code": TRWALE.replace("__KORZEN__", KORZEN), "datamodel_type": "Edit", "studio_id": sid},
                   timeout=120)
        print(r["text"].strip())
        r = s.call("execute_luau", {"code": zgodnosc, "datamodel_type": "Edit", "studio_id": sid}, timeout=180)
        wynik = r["text"].strip()
        print("zgodność:", wynik)
        return 0 if wynik.startswith("ZGODNA") else 1


if __name__ == "__main__":
    sys.exit(main())
