#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba w Play: klipy kota w świecie z danych (src/shared/KlipyKota) i sprzątanie AnimSaves poza Studio.

    python -B tools/studio/klipy_kota_proba_play.py --studio <id>

Dwie krótkie sesje Play ze znacznikiem próby (zapis gracza nietknięty):
  sesja 1 (AnimSaves na miejscu):
    K01 kot gracza stoi w świecie na drodze z danych (bez Animatora i bez AnimSaves w klonie)
    K02 każdy klip: poza z danych = poza z prawdziwego Animatora (KeyframeSequenceProvider) w sześciu chwilach klipu
    K03 kot rusza się: spoczynek (ogon), chód i bieg (nogi)
  sesja 2 (atrybut Workspace.BezAnimSaves = true — jak w opublikowanej grze):
    K04 serwer usunął AnimSaves; ReplicatedStorage ma ok. 20 tys. obiektów zamiast ok. 110 tys. (próg 30 tys.)
    K05 kot dalej stoi i rusza się (spoczynek, bieg)
    K06 konsola bez błędów KlipyKota / KotRasySwiat
Kod wyjścia 0 = wszystko OK.

    --film <katalog>   w sesji 2 nagrywa kota (spoczynek, chód po okręgu, bieg, skok) narzędziem video_capture i zapisuje
                       <katalog>/kot_ruch_surowy.mp4; okno Studio idzie na wierzch, więc tylko gdy człowieka nie ma przy
                       komputerze. Przed dołączeniem do raportu obejrzeć klatki (bez nazwy konta).
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
for _s in (os.path.join(REPO, "swiat", "test_walki2", "testy"), os.path.join(REPO, "tools")):
    if _s not in sys.path:
        sys.path.insert(0, _s)
from sesja_play import SesjaPlay, log  # noqa: E402
from studio_mcp import StudioMCP, first_studio_id  # noqa: E402

TOL_POZ, TOL_OBR = 0.003, 0.25  # studs, stopnie

KOT = r'''
local HS = game:GetService("HttpService")
local p = game:GetService("Players").LocalPlayer
local lok = workspace:FindFirstChild("KotyRasSwiatLokalne")
local m = nil
for _ = 1, 60 do
	m = lok and lok:FindFirstChild(p.Name)
	if m then break end
	task.wait(0.25)
end
if not m then return HS:JSONEncode({ kot = false, rasa = p:GetAttribute("Race"), klasa = p:GetAttribute("Class") }) end
local ac = m:FindFirstChildOfClass("AnimationController")
local KK = require(game:GetService("ReplicatedStorage").Shared.KlipyKota)
return HS:JSONEncode({ kot = true, animsaves = m:FindFirstChild("AnimSaves") ~= nil,
	animator = ac ~= nil and ac:FindFirstChildOfClass("Animator") ~= nil, gotowe = KK.gotowe(),
	rasa = p:GetAttribute("Race"), klasa = p:GetAttribute("Class") })
'''

POROWNANIE = r'''
local RS = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local KSP = game:GetService("KeyframeSequenceProvider")
local HS = game:GetService("HttpService")
local KK = require(RS.Shared.KlipyKota)
local wzor = RS.KotyRasSwiat.Race_Human
if not wzor:FindFirstChild("AnimSaves") then return HS:JSONEncode({ stop = "wzór bez AnimSaves" }) end
local A, B = wzor:Clone(), wzor:Clone()
A.Name, B.Name = "ProbaKlipowAnimator", "ProbaKlipowDane"
for _, m in { A, B } do
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = d.Name == "HumanoidRootPart"
			d.CanCollide, d.CanQuery, d.CanTouch, d.Transparency = false, false, false, 1
		end
	end
end
A:PivotTo(CFrame.new(0, 600, 0))
B:PivotTo(CFrame.new(30, 600, 0))
A.Parent, B.Parent = workspace, workspace
local ac = A:FindFirstChildOfClass("AnimationController")
local animator = ac:FindFirstChildOfClass("Animator") or Instance.new("Animator", ac)
local o = KK.nowy(B)
local function stawy(m)
	local t = {}
	for _, c in m:GetChildren() do
		if c:IsA("BasePart") then
			local j = c:FindFirstChildOfClass("Motor6D")
			if j then t[c.Name] = j end
		end
	end
	return t
end
local sa, sb = stawy(A), stawy(B)
local wynik = {}
local function klatki(n) for _ = 1, n do RunService.PreSimulation:Wait() end end
for _, ks in A.AnimSaves:GetChildren() do
	if ks:IsA("KeyframeSequence") then
		local an = Instance.new("Animation")
		an.AnimationId = KSP:RegisterKeyframeSequence(ks)
		local tr = animator:LoadAnimation(an)
		local tor = o:tor(ks.Name)
		local w = { n = ks.Name, tor = tor ~= nil, p = 0, r = 0, por = 0, ruch = 0 }
		if tor then
			tr:Play(0, 1, 0)
			tor:Play(0)
			tor:AdjustSpeed(0)
			klatki(2)
			w.dl, w.dlA = tor.Length, tr.Length
			for _, u in { 0, 0.13, 0.37, 0.5, 0.71, 0.93 } do
				local t = u * tor.Length
				tr.TimePosition = t
				tor.TimePosition = t
				klatki(3)
				for nazwa, ja in sa do
					local ca, cb = ja.Transform, sb[nazwa].Transform
					w.p = math.max(w.p, (ca.Position - cb.Position).Magnitude)
					local _, kat = (ca.Rotation:Inverse() * cb.Rotation):ToAxisAngle()
					w.r = math.max(w.r, math.deg(math.abs(kat)))
					local _, k0 = ca.Rotation:ToAxisAngle()
					w.ruch = math.max(w.ruch, math.deg(math.abs(k0)), ca.Position.Magnitude * 100)
					w.por += 1
				end
			end
			tr:Stop(0)
			tor:Stop(0)
			klatki(2)
		end
		table.insert(wynik, w)
		tr:Destroy()
	end
end
A:Destroy()
B:Destroy()
return HS:JSONEncode(wynik)
'''

# ruch: kąt stawu próbkowany przez chwilę; tryb "idle" stoi, "chod" / "bieg" idzie przed siebie (MoveTo)
RUCH = r'''
local HS = game:GetService("HttpService")
local RunService = game:GetService("RunService")
local p = game:GetService("Players").LocalPlayer
local char = p.Character
local hum = char:FindFirstChildOfClass("Humanoid")
local hrp = char.HumanoidRootPart
local m = workspace.KotyRasSwiatLokalne:FindFirstChild(p.Name)
if not m then return HS:JSONEncode({ kot = false }) end
local tryb, kosc = "%s", "%s"
local staw = m:FindFirstChild(kosc):FindFirstChildOfClass("Motor6D")
local v0 = hum.WalkSpeed
if tryb ~= "idle" then
	hum.WalkSpeed = if tryb == "chod" then 6 else 16
	hum:MoveTo(hrp.Position + hrp.CFrame.LookVector * 40)
	task.wait(0.6)
end
local mn, mx = math.huge, -math.huge
local start = hrp.Position
for _ = 1, 70 do
	RunService.PostSimulation:Wait()
	local os_, kat = staw.Transform:ToAxisAngle()
	local x = kat * (if os_.X + os_.Y + os_.Z < 0 then -1 else 1)
	mn, mx = math.min(mn, x), math.max(mx, x)
end
local droga = (hrp.Position - start).Magnitude
if tryb ~= "idle" then
	hum:MoveTo(hrp.Position)
	hum.WalkSpeed = v0
end
return HS:JSONEncode({ kot = true, rozrzut = math.deg(mx - mn), droga = droga })
'''

LICZBA_RS = r'''
local RS = game:GetService("ReplicatedStorage")
local zapisy = 0
for _, n in { "KotyRasSwiat", "WyborKlasyModele" } do
	local f = RS:FindFirstChild(n)
	if f then
		for _, m in f:GetChildren() do
			if m:FindFirstChild("AnimSaves") then zapisy += 1 end
		end
	end
end
return game:GetService("HttpService"):JSONEncode({ razem = #RS:GetDescendants(), zapisy = zapisy })
'''


# film: kot chodzi po okręgu wokół kamery (kamera w środku, obraca się za kotem — zawsze widok z boku, 8 studów)
FILM = r'''
local RunService = game:GetService("RunService")
local p = game:GetService("Players").LocalPlayer
local char = p.Character
local hum = char:FindFirstChildOfClass("Humanoid")
local hrp = char.HumanoidRootPart
local cam = workspace.CurrentCamera
local typ0, v0, fov0 = cam.CameraType, hum.WalkSpeed, cam.FieldOfView
local R = 8
local srodek = hrp.Position + hrp.CFrame.RightVector * R
local idzie = false
cam.CameraType = Enum.CameraType.Scriptable
cam.FieldOfView = 55
local pol = RunService.RenderStepped:Connect(function()
	local poz = hrp.Position
	local promien = Vector3.new(poz.X - srodek.X, 0, poz.Z - srodek.Z)
	local d = promien.Magnitude
	if d < 0.1 then return end
	local n = promien / d
	cam.CFrame = CFrame.lookAt(Vector3.new(srodek.X, poz.Y + 1.2, srodek.Z), poz + Vector3.new(0, 0.3, 0))
	if idzie then
		local styczna = Vector3.new(-n.Z, 0, n.X)
		hum:Move(styczna + n * math.clamp((R - d) * 0.4, -0.6, 0.6), false)
	else
		hum:Move(Vector3.zero, false)
	end
end)
task.wait(2.2)
hum.WalkSpeed = 6
idzie = true
task.wait(4)
hum.WalkSpeed = 16
task.wait(2)
hum.Jump = true
task.wait(2.4)
idzie = false
task.wait(1.8)
pol:Disconnect()
hum:Move(Vector3.zero, false)
cam.CameraType = typ0
cam.FieldOfView = fov0
hum.WalkSpeed = v0
return "ok"
'''


def nagraj(s, katalog):
    os.makedirs(katalog, exist_ok=True)
    subprocess.run([sys.executable, "-B", os.path.join(REPO, "tools", "studio_okno.py"), "--na-wierzch"], capture_output=True)
    time.sleep(1.5)
    r = s.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
    if r.get("is_error"):
        log("film: start nie wyszedł:", (r.get("text") or "")[:160])
        return
    try:
        log("film: ruch", s.luau(FILM, "Client", timeout=120))
    finally:
        r = s.call("video_capture", {"is_start": False, "datamodel_type": "Client"}, timeout=300)
    try:
        surowy = os.path.join(katalog, "kot_ruch_surowy.mp4")
        shutil.copyfile(json.loads(r["text"])["artifacts"]["video"], surowy)
        log("film: surowy", surowy)
    except (ValueError, KeyError, OSError) as ex:
        log("film: nie wyszedł:", ex, (r.get("text") or "")[:160])


def atrybut(sid, wartosc):
    with StudioMCP() as s:
        r = s.call("execute_luau", {"studio_id": sid or first_studio_id(s), "datamodel_type": "Edit",
                                    "code": "workspace:SetAttribute('BezAnimSaves', %s) return tostring(workspace:GetAttribute('BezAnimSaves'))" % wartosc})
        return r["text"].strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--studio", default=None)
    ap.add_argument("--sesja", default="obie", choices=["obie", "1", "2"])
    ap.add_argument("--film", default=None, help="katalog na surowy film z sesji 2 (okno Studio idzie na wierzch)")
    a = ap.parse_args()
    lista = []

    def punkt(kod, ok, opis):
        lista.append((kod, ok))
        log("%-4s %s  %s" % (kod, "OK" if ok else "BŁĄD", opis))

    def ruch(s, tryb, kosc):
        return json.loads(s.luau(RUCH % (tryb, kosc), "Client"))

    if a.sesja in ("obie", "1"):
      with SesjaPlay(studio=a.studio) as s:
        k = json.loads(s.luau(KOT, "Client"))
        punkt("K01", k.get("kot") and k.get("gotowe") and not k.get("animsaves") and not k.get("animator"),
              "kot w świecie na drodze z danych: %s" % json.dumps(k, ensure_ascii=False))
        w = json.loads(s.luau(POROWNANIE, "Client", timeout=240))
        if isinstance(w, dict):
            punkt("K02", False, "porównanie nie ruszyło: %s" % w)
        else:
            zle = [x for x in w if not x["tor"] or x["p"] > TOL_POZ or x["r"] > TOL_OBR or x["ruch"] < 1.0]
            for x in w:
                log("     %-14s dl %.3f / %.3f s  różnica: %.4f studa, %.3f°  (największy obrót klipu %.1f°, porównań %d)"
                    % (x["n"], x.get("dl") or 0, x.get("dlA") or 0, x["p"], x["r"], x["ruch"], x["por"]))
            punkt("K02", len(w) >= 14 and not zle, "klipów %d, poza tolerancją (%.3f studa, %.2f°): %s"
                  % (len(w), TOL_POZ, TOL_OBR, [x["n"] for x in zle]))
        i = ruch(s, "idle", "Tail")
        c = ruch(s, "chod", "RightUpperLeg")
        b = ruch(s, "bieg", "RightUpperLeg")
        punkt("K03", i["rozrzut"] > 1 and c["rozrzut"] > 15 and c["droga"] > 2 and b["rozrzut"] > 25 and b["droga"] > 5,
              "ruch stawów: spoczynek ogon %.1f°, chód noga %.1f° (droga %.1f), bieg noga %.1f° (droga %.1f)"
              % (i["rozrzut"], c["rozrzut"], c["droga"], b["rozrzut"], b["droga"]))

    if a.sesja == "1":
        log("WYNIK: %d/%d" % (sum(1 for _, o in lista if o), len(lista)))
        return 0 if all(o for _, o in lista) else 1
    log("atrybut BezAnimSaves:", atrybut(a.studio, "true"))
    try:
        with SesjaPlay(studio=a.studio) as s:
            n = json.loads(s.luau(LICZBA_RS, "Server"))
            nk = json.loads(s.luau(LICZBA_RS, "Client"))
            punkt("K04", n["zapisy"] == 0 and nk["zapisy"] == 0 and n["razem"] < 30000,
                  "po sprzątaniu: serwer %d obiektów w ReplicatedStorage (AnimSaves: %d), klient %d (AnimSaves: %d)"
                  % (n["razem"], n["zapisy"], nk["razem"], nk["zapisy"]))
            k = json.loads(s.luau(KOT, "Client"))
            i = ruch(s, "idle", "Tail")
            b = ruch(s, "bieg", "RightUpperLeg")
            punkt("K05", k.get("kot") and i["rozrzut"] > 1 and b["rozrzut"] > 25 and b["droga"] > 5,
                  "kot po sprzątaniu: stoi %s, spoczynek ogon %.1f°, bieg noga %.1f° (droga %.1f)"
                  % (k.get("kot"), i["rozrzut"], b["rozrzut"], b["droga"]))
            kons = s.konsola()
            zle = [w for w in kons.splitlines() if ("KlipyKota" in w or "KotRasySwiat" in w or "KotyKlatki" in w)
                   and ("error" in w.lower() or "warn" in w.lower() or "nie wczyta" in w or "nie dał" in w)]
            log("     konsola:", [w[:140] for w in kons.splitlines() if "KotyKlatkiPorzadki" in w][:2])
            punkt("K06", not zle, "konsola: %d wierszy z błędem albo ostrzeżeniem klipów %s" % (len(zle), [w[:160] for w in zle[:3]]))
            if a.film:
                nagraj(s, a.film)
    finally:
        log("atrybut BezAnimSaves:", atrybut(a.studio, "nil"))
    ok = all(o for _, o in lista)
    log("WYNIK: %d/%d" % (sum(1 for _, o in lista if o), len(lista)))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
