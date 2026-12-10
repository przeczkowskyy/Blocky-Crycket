#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba w Play: gesty kota w scenkach bram z danych (KotScenki, 10.12.2026 — reszta blokady B4).

    python -B swiat/brama_klodka/testy/proba_klipow_kota.py --studio <id>

Jedna sesja Play ze znacznikiem próby (zapis gracza nietknięty). Sprawdza oba wdrożone moduły
(Workspace/BramaKlodka/Moduly/KotScenki i Workspace/BramyKrain/Moduly/KotScenki):
  G01 moduł się wczytuje, nie rejestruje sekwencji klatek, cztery klipy mają pozy 15 części
  G02 poza z danych = poza z prawdziwego Animatora (ta sama sekwencja klatek, przejście Cubic InOut) w chwilach między
      klatkami kluczowymi, z dokładnością do 3° — tylko w Studio, bo Animator potrzebuje tu KeyframeSequenceProvider
  G03 gest na żywym kocie gracza: „machanie” unosi prawą łapę, po końcu klipu łapa wraca do ruchu kota
  G04 klip w pętli („wisi”) trzyma łapy w górze, oddaj() go wygasza, pętla kroków się odłącza
  G05 konsola bez błędów KotScenki
Kod wyjścia 0 = wszystko OK.
"""
import argparse
import json
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(TU)))
for _s in (os.path.join(REPO, "swiat", "test_walki2", "testy"), os.path.join(REPO, "tools")):
    if _s not in sys.path:
        sys.path.insert(0, _s)
from sesja_play import SesjaPlay, log  # noqa: E402

# Położenie co do 0,003 studa. Obrót co do 3°: w klatkach kluczowych i w małych ruchach zgodność jest co do 0,06°,
# ale duże wymachy (ponad 150° między klatkami) Animator prowadzi po drodze odrobinę inaczej niż CFrame:Lerp — w próbie
# z 10.12.2026 najwięcej 1,9° w połowie wymachu („skok”), czego nie widać.
TOL_POZ, TOL_OBR = 0.003, 3.0  # studs, stopnie
KONTENERY = ["BramaKlodka", "BramyKrain"]

MODUL = r'''
local HS = game:GetService("HttpService")
local k = workspace:FindFirstChild("%s")
local m = k and k:FindFirstChild("Moduly") and k.Moduly:FindFirstChild("KotScenki")
if not m then return HS:JSONEncode({ jest = false }) end
local zrodlo = m.Source
local Kot = require(m)
local w = { jest = true, rejestruje = string.find(zrodlo, "RegisterKeyframeSequence", 1, true) ~= nil, klipy = {} }
for _, n in { "lapie", "skok", "wisi", "machanie" } do
	local czasy, petla = Kot.czasyKlipu(n)
	local poza = Kot.pozaKlipu(n, 0.1)
	local ile = 0
	if poza then for _ in poza do ile += 1 end end
	w.klipy[n] = { klatek = czasy and #czasy or 0, czesci = ile, petla = petla }
end
return HS:JSONEncode(w)
'''

POROWNANIE = r'''
local RS = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local KSP = game:GetService("KeyframeSequenceProvider")
local HS = game:GetService("HttpService")
local Kot = require(workspace:FindFirstChild("%s").Moduly.KotScenki)
local wzor = RS.KotyRasSwiat.Race_Human
local A = wzor:Clone()
A.Name = "ProbaGestowAnimator"
for _, d in A:GetDescendants() do
	if d:IsA("BasePart") then
		d.Anchored = d.Name == "HumanoidRootPart"
		d.CanCollide, d.CanQuery, d.CanTouch, d.Transparency = false, false, false, 1
	end
end
A:PivotTo(CFrame.new(0, 600, 0))
A.Parent = workspace
local ac = A:FindFirstChildOfClass("AnimationController")
local animator = ac:FindFirstChildOfClass("Animator") or Instance.new("Animator", ac)
local RODZIC = { LowerTorso = "HumanoidRootPart", UpperTorso = "LowerTorso", Head = "UpperTorso",
	RightUpperArm = "UpperTorso", RightLowerArm = "RightUpperArm", RightHand = "RightLowerArm",
	LeftUpperArm = "UpperTorso", LeftLowerArm = "LeftUpperArm", LeftHand = "LeftLowerArm",
	RightUpperLeg = "LowerTorso", RightLowerLeg = "RightUpperLeg", RightFoot = "RightLowerLeg",
	LeftUpperLeg = "LowerTorso", LeftLowerLeg = "LeftUpperLeg", LeftFoot = "LeftLowerLeg" }
local KOLEJNOSC = { "LowerTorso", "UpperTorso", "Head", "RightUpperArm", "RightLowerArm", "RightHand", "LeftUpperArm",
	"LeftLowerArm", "LeftHand", "RightUpperLeg", "RightLowerLeg", "RightFoot", "LeftUpperLeg", "LeftLowerLeg", "LeftFoot" }
local stawy = {}
for _, n in KOLEJNOSC do
	local cz = A:FindFirstChild(n)
	stawy[n] = cz and cz:FindFirstChildOfClass("Motor6D")
end
local function klatki(n) for _ = 1, n do RunService.PreSimulation:Wait() end end
local wynik = {}
for _, nazwa in { "lapie", "skok", "wisi", "machanie" } do
	local czasy, petla = Kot.czasyKlipu(nazwa)
	local ks = Instance.new("KeyframeSequence")
	ks.Name = "ProbaGestu_" .. nazwa
	ks.Loop = petla == true
	ks.Priority = Enum.AnimationPriority.Action4
	for _, t in czasy do
		local poza = Kot.pozaKlipu(nazwa, t)
		local kf = Instance.new("Keyframe")
		kf.Time = t
		local pozy = { HumanoidRootPart = Instance.new("Pose") }
		pozy.HumanoidRootPart.Name = "HumanoidRootPart"
		pozy.HumanoidRootPart.Weight = 0
		pozy.HumanoidRootPart.Parent = kf
		for _, n in KOLEJNOSC do
			local p = Instance.new("Pose")
			p.Name = n
			p.CFrame = poza[n]
			p.Weight = 1
			p.EasingStyle = Enum.PoseEasingStyle.Cubic
			p.EasingDirection = Enum.PoseEasingDirection.InOut
			p.Parent = pozy[RODZIC[n]]
			pozy[n] = p
		end
		kf.Parent = ks
	end
	local an = Instance.new("Animation")
	an.AnimationId = KSP:RegisterKeyframeSequence(ks)
	local tr = animator:LoadAnimation(an)
	tr:Play(0, 1, 0)
	klatki(2)
	local dl = czasy[#czasy]
	local w = { n = nazwa, dl = dl, dlA = tr.Length, p = 0, r = 0, por = 0, ruch = 0, brak = 0 }
	for _, u in { 0.07, 0.21, 0.33, 0.48, 0.62, 0.77, 0.9 } do
		local t = u * dl
		tr.TimePosition = t
		klatki(3)
		local poza = Kot.pozaKlipu(nazwa, t)
		for _, n in KOLEJNOSC do
			local staw = stawy[n]
			if staw then
				local ca, cb = staw.Transform, poza[n]
				w.p = math.max(w.p, (ca.Position - cb.Position).Magnitude)
				local _, kat = (ca.Rotation:Inverse() * cb.Rotation):ToAxisAngle()
				w.r = math.max(w.r, math.deg(math.abs(kat)))
				local _, k0 = cb.Rotation:ToAxisAngle()
				w.ruch = math.max(w.ruch, math.deg(math.abs(k0)))
				w.por += 1
			else
				w.brak += 1
			end
		end
	end
	tr:Stop(0)
	klatki(2)
	tr:Destroy()
	table.insert(wynik, w)
end
A:Destroy()
return HS:JSONEncode(wynik)
'''

ZYWY = r'''
local RunService = game:GetService("RunService")
local HS = game:GetService("HttpService")
local p = game:GetService("Players").LocalPlayer
local Kot = require(workspace:FindFirstChild("%s").Moduly.KotScenki)
local kot = Kot.kotGracza()
if not kot then return HS:JSONEncode({ kot = false }) end
local bark = kot.RightUpperArm:FindFirstChildOfClass("Motor6D")
local lewy = kot.LeftUpperArm:FindFirstChildOfClass("Motor6D")
local function kat(staw)
	RunService.RenderStepped:Wait() -- to, co za chwilę zostanie narysowane
	local _, k = staw.Transform:ToAxisAngle()
	return math.deg(math.abs(k))
end
local w = { kot = true, animate = p.Character:FindFirstChild("Animate") ~= nil and not p.Character.Animate.Disabled }
w.przed = kat(bark)
local r = Kot.ruch(nil)
r:graj("machanie", 0.15)
task.wait(0.5)
w.machanie = kat(bark)
w.animate_w_gescie = p.Character:FindFirstChild("Animate") ~= nil and not p.Character.Animate.Disabled
task.wait(1.1) -- klip ma 1,1 s, wygasa sam w 0,1 s
w.po_machaniu = kat(bark)
w.petla_po_machaniu = r.pol ~= nil
r:graj("wisi", 0.15)
task.wait(0.5)
w.wisi1, w.wisi1_lewa = kat(bark), kat(lewy)
task.wait(0.9) -- klip w pętli (0,44 s) gra dalej
w.wisi2 = kat(bark)
r:oddaj()
task.wait(0.5)
w.po_oddaniu = kat(bark)
w.petla_po_oddaniu = r.pol ~= nil
return HS:JSONEncode(w)
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--studio", default=None)
    a = ap.parse_args()
    lista = []

    def punkt(kod, ok, opis):
        lista.append((kod, ok))
        log("%-4s %s  %s" % (kod, "OK" if ok else "BŁĄD", opis))

    with SesjaPlay(studio=a.studio) as s:
        for kont in KONTENERY:
            m = json.loads(s.luau(MODUL % kont, "Client"))
            dobre = m.get("jest") and not m.get("rejestruje") and all(
                k["klatek"] >= 3 and k["czesci"] == 15 for k in m.get("klipy", {}).values()) and len(m.get("klipy", {})) == 4
            punkt("G01", bool(dobre), "%s: %s" % (kont, json.dumps(m, ensure_ascii=False)))
            if not m.get("jest"):
                continue
            w = json.loads(s.luau(POROWNANIE % kont, "Client", timeout=240))
            zle = [x for x in w if x["p"] > TOL_POZ or x["r"] > TOL_OBR or x["ruch"] < 20 or x["brak"] or abs(x["dl"] - x["dlA"]) > 0.02]
            for x in w:
                log("     %-9s dl %.2f / %.2f s  różnica: %.4f studa, %.3f°  (największy obrót %.0f°, porównań %d)"
                    % (x["n"], x["dl"], x["dlA"], x["p"], x["r"], x["ruch"], x["por"]))
            punkt("G02", len(w) == 4 and not zle, "%s: klipów %d, poza tolerancją (%.3f studa, %.2f°): %s"
                  % (kont, len(w), TOL_POZ, TOL_OBR, [x["n"] for x in zle]))
            z = json.loads(s.luau(ZYWY % kont, "Client", timeout=120))
            log("     żywy kot:", json.dumps(z, ensure_ascii=False))
            punkt("G03", bool(z.get("kot") and z["machanie"] > 100 and z["po_machaniu"] < 70 and z["animate_w_gescie"]
                              and not z["petla_po_machaniu"]),
                  "%s: prawa łapa przed %.0f°, w machaniu %.0f°, po klipie %.0f°; Animate włączony w geście: %s"
                  % (kont, z.get("przed", -1), z.get("machanie", -1), z.get("po_machaniu", -1), z.get("animate_w_gescie")))
            punkt("G04", bool(z.get("kot") and z["wisi1"] > 150 and z["wisi1_lewa"] > 150 and z["wisi2"] > 150
                              and z["po_oddaniu"] < 70 and not z["petla_po_oddaniu"]),
                  "%s: „wisi” łapy %.0f° / %.0f°, po 0,9 s %.0f°, po oddaj() %.0f°, pętla odłączona: %s"
                  % (kont, z.get("wisi1", -1), z.get("wisi1_lewa", -1), z.get("wisi2", -1), z.get("po_oddaniu", -1),
                     not z.get("petla_po_oddaniu")))
        kons = s.konsola()
        zle = [w for w in kons.splitlines() if "KotScenki" in w and ("error" in w.lower() or "Stack" in w or "attempt" in w)]
        punkt("G05", not zle, "konsola: %d wierszy z błędem KotScenki %s" % (len(zle), [w[:160] for w in zle[:3]]))
    ok = all(o for _, o in lista)
    log("WYNIK: %d/%d" % (sum(1 for _, o in lista if o), len(lista)))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
