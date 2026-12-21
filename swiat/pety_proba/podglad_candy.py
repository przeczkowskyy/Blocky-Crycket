#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Podgląd petów w Studio w trybie Edit (bez Play): Workspace/PetyLasuCandyPodglad.

Buduje rigi z zrodla/rigi na wspólnej podłodze i ustawia dowolną klatkę dowolnego klipu (przez C0 stawów, bo
Motor6D.Transform nie działa w Edit). Nie dotyka Workspace/PetyProba. Użycie:

    python -B swiat/pety_proba/podglad_candy.py                       # zbuduj podgląd, pozy spoczynku
    python -B swiat/pety_proba/podglad_candy.py --jajko bagno          # inna piątka: las (domyślnie) | bagno | dzungla | pustynia | gory
    python -B swiat/pety_proba/podglad_candy.py --poza popis:0.42      # ten sam klip u wszystkich (kto go nie ma: spoczynek)
    python -B swiat/pety_proba/podglad_candy.py --pasek swietlikowka:popis   # jeden pet, 8 klatek klipu obok siebie
    python -B swiat/pety_proba/podglad_candy.py --efekt jelonek_gaju:popis   # żywe efekty (EfektyPetow) w Edit
    python -B swiat/pety_proba/podglad_candy.py --usun
"""
import argparse
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
for _s in (os.path.join(REPO, "tools"), os.path.join(REPO, "swiat", "test_walki_roblox")):
    sys.path.insert(0, _s)
from cel_studio import MIEJSCE, wybierz_studio  # noqa: E402
from studio_mcp import StudioMCP  # noqa: E402

NAZWA = "PetyLasuCandyPodglad"
JAJKA = {
    "las": ["zoledziak", "mchowy_slimak", "lisciolis", "swietlikowka", "jelonek_gaju"],
    "bagno": ["palkus", "nenufarek", "wazeczka", "ognik", "perlowa_wydra"],
    "dzungla": ["ananasik", "leniwczyk", "tukanik", "posazek", "jaguarek"],
    "pustynia": ["kaktusik", "fenek", "wielbladek", "skarabeusz", "sfinksik"],
    "gory": ["swistaczek", "owieczka_chmurka", "pandka", "irbis", "yeti_maluch"],
}
SRODEK = (1400, 300, -466)
MODULY = [("RigPetow", "RigPetow.luau"), ("EfektyPetow", "EfektyPetow.luau"), ("DanePetow", "DanePetow.luau")]

GLOWA = """if game.PlaceId ~= %d then return "STOP: inne miejsce" end
if game:GetService("RunService"):IsRunning() then return "STOP: Play" end
""" % MIEJSCE

START = GLOWA + """
local CH = game:GetService("ChangeHistoryService")
for _, d in workspace:GetChildren() do
	if d.Name == "%(n)s" then
		if d:GetAttribute("Wygenerowane") ~= true then return "STOP: cudzy obiekt" end
		d:Destroy()
	end
end
if %(usun)s then return "USUNIETO" end
CH:SetWaypoint("%(n)s: przed")
local f = Instance.new("Folder")
f.Name = "%(n)s"
f:SetAttribute("Wygenerowane", true)
f:SetAttribute("Zrodlo", "swiat/pety_proba/podglad_candy.py")
local m = Instance.new("Folder") m.Name = "Moduly" m.Parent = f
local p = Instance.new("Part")
p.Name = "Podloga" p.Anchored = true p.Size = Vector3.new(70, 1, 26)
p.CFrame = CFrame.new(%(x)s, %(y)s - 0.5, %(z)s)
p.Color = Color3.fromHex("A6E36B") p.Material = Enum.Material.SmoothPlastic
p.Parent = f
f.Parent = workspace
return "OK"
"""

MODUL = GLOWA + """
local m = Instance.new("ModuleScript")
m.Name = "%(n)s"
m.Source = %(s)s
m.Parent = workspace.%(k)s.Moduly
return "OK"
"""

POSTAW = GLOWA + """
local f = workspace.%(k)s
local R = require(f.Moduly.RigPetow)
local w = {}
for _, z in { %(lista)s } do
	local dane = require(f.Moduly["Rig_" .. z[1]])
	local klip = if dane.klipy[z[2]] then z[2] else "spoczynek"
	local model, u = R.zbuduj(dane, %(skala)s, z[1] .. "_" .. tostring(z[4]))
	R.graj(u, klip, 1)
	R.krok(u, z[3] * R.dlugosc(dane, klip) * 0.9999)
	for _, m in u.motory do
		m.C0 = m.C0 * m.Transform
		m.Transform = CFrame.identity
	end
	R.ustaw(u, CFrame.new(%(x)s + z[4], %(y)s, %(z)s) * CFrame.Angles(0, math.rad(%(obrot)s), 0))
	model.Parent = f
	table.insert(w, z[1] .. ":" .. klip .. " " .. #R.czesci(u))
end
return table.concat(w, " | ")
"""

# efekty na żywo w Edit: każdy egzemplarz zamiera w podanej chwili względem uderzenia popisu (TimeScale = 0)
EFEKT = GLOWA + """
local f = workspace.%(k)s
local R = require(f.Moduly.RigPetow)
local E = require(f.Moduly.EfektyPetow)
local D = require(f.Moduly.DanePetow)
local dane = require(f.Moduly["Rig_%(pet)s"])
local ust = D.efekty_rzadkosci.pety["%(pet)s"]
local lista = {}
local dl = R.dlugosc(dane, "popis")
local hit = dl * ust.uderzenie
for i, chwila in { %(chwile)s } do
	local model, u = R.zbuduj(dane, %(skala)s, "%(pet)s_" .. i)
	local ziemia = CFrame.new(%(x)s - (i - (%(ile)s + 1) / 2) * %(odstep)s, %(y)s, %(z)s) * CFrame.Angles(0, math.rad(%(obrot)s), 0)
	R.ustaw(u, ziemia)
	model.Parent = f
	local baza = {}
	for j, m in u.motory do baza[j] = m.C0 end
	local e = E.nowy(ust.motyw, u, dane.wysokosc * %(skala)s)
	if not e then return "STOP: brak motywu " .. tostring(ust.motyw) end
	R.graj(u, "%(klip)s", 1, "spoczynek")
	table.insert(lista, { u = u, e = e, baza = baza, ziemia = ziemia, chwila = chwila, stop = false })
end
local t0 = os.clock()
local rozbieg = 1.6
local poprz = t0
local RS = game:GetService("RunService")
local klatek = 0
while true do
	RS.Heartbeat:Wait()
	klatek += 1
	local teraz = os.clock()
	local dt = teraz - poprz
	poprz = teraz
	local czynne = 0
	for _, o in lista do
		if not o.stop then
			czynne += 1
			local t = teraz - t0 - rozbieg
			local od = t - hit
			if t >= 0 then R.krok(o.u, dt) else R.krok(o.u, 0) end
			for j, m in o.u.motory do
				m.C0 = o.baza[j] * m.Transform
			end
			if "%(klip)s" == "chod" then
				o.ziemia *= CFrame.new(0, 0, -5 * dt)
				R.ustaw(o.u, o.ziemia)
			end
			E.krok(o.e, { teraz = teraz, ziemia = o.ziemia, od = if "%(klip)s" == "popis" and od >= 0 then od else math.huge,
				przed = if "%(klip)s" == "popis" and t >= 0 and od < 0 then -od else nil, chod = "%(klip)s" == "chod" })
			if od >= o.chwila then
				o.stop = true
				for _, d in o.u.model:GetDescendants() do
					if d:IsA("ParticleEmitter") then d.TimeScale = 0 elseif d:IsA("Trail") then d.Lifetime = 20 end
				end
			end
		end
	end
	if czynne == 0 or teraz - t0 > 12 then break end
end
local cz, em = 0, 0
for _, d in lista[1].u.model:GetDescendants() do
	if d:IsA("ParticleEmitter") then em += 1 elseif d:IsA("BasePart") then cz += 1 end
end
return string.format("uderzenie %%.2f s z %%.2f, klatek %%d, emiterów %%d, części %%d", hit, dl, klatek, em, cz)
"""


def napis(t):
    n = 3
    while "]" + "=" * n + "]" in t:
        n += 1
    return "[" + "=" * n + "[\n" + t + "]" + "=" * n + "]"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--poza", default="spoczynek:0")
    ap.add_argument("--jajko", default="las", choices=sorted(JAJKA))
    ap.add_argument("--pasek")
    ap.add_argument("--klatki", type=int, default=8)
    ap.add_argument("--efekt")
    ap.add_argument("--chwile", default="-0.35,0.06,0.3,0.8,1.6", help="sekundy względem uderzenia popisu")
    ap.add_argument("--skala", type=float, default=1.3)
    ap.add_argument("--obrot", type=float, default=0.0, help="0 = przodem do −Z")
    ap.add_argument("--odstep", type=float, default=4.6)
    ap.add_argument("--usun", action="store_true")
    ap.add_argument("--studio")
    a = ap.parse_args()
    x, y, z = SRODEK
    PETY = [(a.pasek or a.efekt).split(":")[0]] if a.pasek or a.efekt else JAJKA[a.jajko]
    if a.pasek:
        pet, klip = a.pasek.split(":")
        n = a.klatki
        lista = [(pet, klip, i / (n - 1), -(i - (n - 1) / 2) * 5.5) for i in range(n)]
    else:
        klip, t = a.poza.split(":")
        lista = [(p, klip, float(t), -(i - 2) * a.odstep) for i, p in enumerate(PETY)]
    with StudioMCP() as s:
        s.studios(wait=15)
        sid = wybierz_studio(s, a.studio)

        def luau(kod):
            r = s.call("execute_luau", {"code": kod, "datamodel_type": "Edit", "studio_id": sid}, timeout=240)
            if r["is_error"] or r["text"].strip().startswith("STOP"):
                sys.exit("BŁĄD: " + r["text"][:2500])
            return r["text"].strip()

        print(luau(START % dict(n=NAZWA, usun="true" if a.usun else "false", x=x, y=y, z=z)))
        if a.usun:
            return
        pliki = [(n, p) for n, p in MODULY] + [("Rig_" + p, "rigi/Rig_%s.luau" % p) for p in PETY]
        for n, p in pliki:
            sciezka = os.path.join(TU, "zrodla", p)
            if os.path.isfile(sciezka):
                with open(sciezka, encoding="utf-8-sig") as f:
                    luau(MODUL % dict(n=n, k=NAZWA, s=napis(f.read())))
        if a.efekt:
            pet, klip = a.efekt.split(":")
            ch = [float(v) for v in a.chwile.split(",")]
            print(luau(EFEKT % dict(k=NAZWA, pet=pet, klip=klip, chwile=", ".join(map(str, ch)), ile=len(ch), x=x, y=y, z=z,
                                    skala=a.skala, odstep=a.odstep, obrot=a.obrot)))
            return
        tekst = ", ".join('{ "%s", "%s", %.4f, %.3f }' % w for w in lista)
        print(luau(POSTAW % dict(k=NAZWA, lista=tekst, x=x, y=y, z=z, skala=a.skala, obrot=a.obrot)))


if __name__ == "__main__":
    main()
