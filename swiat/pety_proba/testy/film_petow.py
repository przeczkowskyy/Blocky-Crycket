# -*- coding: utf-8 -*-
"""Filmy petów z Play: każdy pet osobno — spoczynek, psota albo popis, radość, marsz. Sama włącza i wyłącza Play (przez
tools/studio_mcp.py — znacznik próby chroni prawdziwy zapis gracza), niczego nie zapisuje ani nie publikuje.

    python -B swiat/pety_proba/testy/film_petow.py <folder wyników POZA repo> las|bagno|dzungla [pet …]
    … --wyklucie    moduł PopisWyklucia: pet zeskakuje z wysokości skorupy na ziemię i robi popis (sprawdza też czasy)

Wynik: <folder>/<pet>.mp4 (surowe nagranie Studio) i <pet>.json (kiedy zaczął się który klip, klatki na sekundę).
"""
import ctypes
import json
import os
import shutil
import subprocess
import sys
import time

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(TU)))
for _s in (TU, os.path.join(REPO, "tools"), os.path.join(REPO, "swiat", "test_walki_roblox")):
    sys.path.insert(0, _s)
from cel_studio import wybierz_studio  # noqa: E402
from proba_efektow import JAJKA  # noqa: E402
from studio_mcp import StudioMCP  # noqa: E402

PRZYGOTUJ = r'''
local lp = game.Players.LocalPlayer
local h = (lp.Character or lp.CharacterAdded:Wait()):WaitForChild("HumanoidRootPart")
workspace.PetyProba:SetAttribute("TestKameraProby", true)
pcall(function() game:GetService("StarterGui"):SetCoreGuiEnabled(Enum.CoreGuiType.All, false) end)
local r = workspace:Raycast(h.Position, Vector3.new(0, -30, 0))
local p = Vector3.new(h.Position.X, r and r.Position.Y or h.Position.Y - 3, h.Position.Z - 12)
h.CFrame = h.CFrame + Vector3.new(0, 0, -44) -- postać za kamerą
h.Anchored = true
-- mapa musi się wczytać (streaming): liczba obiektów stoi w miejscu przez 3 s
local ile, od, start = -1, os.clock(), os.clock()
while os.clock() - start < 40 do
	local n = #workspace:GetDescendants()
	if n ~= ile then ile, od = n, os.clock() end
	if os.clock() - od > 3 and workspace:Raycast(p + Vector3.new(0, 3, 0), Vector3.new(0, 0, 90)) then break end
	task.wait(0.25)
end
-- stała pora dnia tylko u tego klienta w Play: słońce pada na pety z przodu, bez cienia budynków w marszu
local L = game:GetService("Lighting")
local pora, ocena = L.ClockTime, -1
for g = 7, 17, 0.25 do
	L.ClockTime = g
	local k, wolne = L:GetSunDirection(), 0
	for dx = 2, -14, -2 do
		for _, dy in { 0.5, 4 } do
			if not workspace:Raycast(p + Vector3.new(dx, dy, 0), k * 400) then wolne += 1 end
		end
	end
	local o = wolne * 10 - k.Z * 10 + math.min(k.Y, 0.7) * 5
	if k.Y > 0.3 and o > ocena then pora, ocena = g, o end
end
game:GetService("RunService"):BindToRenderStep("FilmPetow", Enum.RenderPriority.Last.Value, function()
	for _, g in lp.PlayerGui:GetChildren() do
		if g:IsA("ScreenGui") and g.Enabled then g.Enabled = false end
	end
	L.ClockTime = pora
	local k = lp:GetAttribute("ProbaKam")
	if k then
		workspace.CurrentCamera.CameraType = Enum.CameraType.Scriptable
		workspace.CurrentCamera.CFrame = k
		workspace.CurrentCamera.FieldOfView = 38
	end
end)
return string.format("%.3f,%.3f,%.3f,%.2f,%.1f", p.X, p.Y, p.Z, pora, ocena)
'''

USTAW = r'''
local ID, P = "%(id)s", Vector3.new(%(x)f, %(y)f, %(z)f)
local S = workspace.PetyProba.Sygnaly.SterowanieKlienta
S:Invoke("pokaz_usun")
S:Invoke("pokaz", ID, P)
local m for _, d in workspace:GetDescendants() do if d.Name == "Pokaz " .. ID and d:IsA("Model") then m = d end end
if not m then return "brak modelu" end
-- wysokość samego modelu: bez części efektów i niewidzialnych
local dol, gora = P.Y, P.Y
for _, c in m:GetDescendants() do
	if c:IsA("BasePart") and c.Transparency < 0.9 and not c:FindFirstAncestorWhichIsA("Folder") == false then gora = math.max(gora, c.Position.Y + c.Size.Y / 2) end
end
if gora - dol < 1.5 or gora - dol > 9 then gora = dol + 4 end
local H = gora - dol
local lp = game.Players.LocalPlayer
lp:SetAttribute("FilmH", H)
lp:SetAttribute("ProbaKam", CFrame.lookAt(P + Vector3.new(-H * 0.65, H * 1.3, -H * 3.1), P + Vector3.new(0, H * 0.75, 0)))
return string.format("%%.2f", H)
'''

GRAJ = r'''
local ID, P = "%(id)s", Vector3.new(%(x)f, %(y)f, %(z)f)
local HS = game:GetService("HttpService")
local RS = game:GetService("RunService")
local lp = game.Players.LocalPlayer
local S = workspace.PetyProba.Sygnaly.SterowanieKlienta
local Rig = require(workspace.PetyProba.Moduly.RigPetow)
local dane = require(workspace.PetyProba.Moduly.Rigi["Rig_" .. ID])
local H = lp:GetAttribute("FilmH")
local m for _, d in workspace:GetDescendants() do if d.Name == "Pokaz " .. ID and d:IsA("Model") then m = d end end
local t0, n, zn = os.clock(), 0, {}
local function czekaj(s) local t = os.clock() while os.clock() - t < s do RS.RenderStepped:Wait() n += 1 end end
local function dl(k) local ok, v = pcall(Rig.dlugosc, dane, k) return ok and v > 0 and v or 2 end
local function znak(k) table.insert(zn, { k, os.clock() - t0 }) end
znak("spoczynek") czekaj(1.6)
local gest = dane.klipy.popis and "popis" or "psota"
znak(gest) S:Invoke("pokaz_graj", ID, gest) czekaj(dl(gest) + (gest == "popis" and 2.2 or 0.7))
znak("radosc") S:Invoke("pokaz_graj", ID, "radosc") czekaj(dl("radosc") + 0.6)
-- marsz w bok, kamera jedzie obok
znak("chod") S:Invoke("pokaz_graj", ID, "chod")
local korzen = m.PrimaryPart
local baza = korzen.CFrame
local ust = CFrame.new(P):ToObjectSpace(baza)
local D, T = 12, 2.6 -- dalej w tę stronę stoi ściana
local t = os.clock()
while os.clock() - t < T do
	local u = (os.clock() - t) / T
	local q = P + Vector3.new(-D * u, 0, 0)
	korzen.CFrame = CFrame.lookAt(q, q + Vector3.new(-1, 0, -0.25)) * ust
	lp:SetAttribute("ProbaKam", CFrame.lookAt(q + Vector3.new(-H * 0.5, H * 1.25, -H * 3.1), q + Vector3.new(H * 0.2, H * 0.65, 0)))
	RS.RenderStepped:Wait() n += 1
end
znak("koniec")
return HS:JSONEncode({ znaki = zn, fps = n / (os.clock() - t0), gest = gest })
'''


# zeskok i popis po wykluciu (Moduly/PopisWyklucia) — ten sam moduł, który woła scenka jajka
WYKLUCIE = r'''
local ID, P = "%(id)s", Vector3.new(%(x)f, %(y)f, %(z)f)
local HS, RS = game:GetService("HttpService"), game:GetService("RunService")
local lp = game.Players.LocalPlayer
local M = workspace.PetyProba.Moduly
local Rig, Popis, dane = require(M.RigPetow), require(M.PopisWyklucia), require(M.Rigi["Rig_" .. ID])
workspace.PetyProba.Sygnaly.SterowanieKlienta:Invoke("pokaz_usun")
local H = lp:GetAttribute("FilmH")
lp:SetAttribute("ProbaKam", CFrame.lookAt(P + Vector3.new(-H * 0.65, H * 1.5, -H * 4.1), P + Vector3.new(0, H * 0.95, 0)))
local m, u = Rig.zbuduj(dane, 1.2, "Proba wyklucia")
m.Parent = workspace
local w = { stany = {} }
local t0 = os.clock()
local p = Popis.nowy({ u = u, pet = ID, ziemia = CFrame.new(P), skad = CFrame.new(P + Vector3.new(0, 4.5, 4)),
	naUderzenie = function() w.uderzenie = os.clock() - t0 end })
w.czas, w.plan, w.klip, w.dymek = p.czas, p.uderzenieOd, p.klip, p.dymek
local ost, n = nil, 0
while os.clock() - t0 < p.czas + 0.8 do
	local dt = RS.RenderStepped:Wait()
	local ok, s = pcall(Popis.krok, p, dt)
	if not ok then w.blad = tostring(s) break end
	if s ~= ost then ost = s table.insert(w.stany, { s, os.clock() - t0, u.klip }) end
	n += 1
end
w.wKadrzeKoniec = u.klip
Popis.zgas(p)
w.efektZgaszony = m:FindFirstChild("EfektRzadkosci") == nil
w.fps = n / (os.clock() - t0)
m:Destroy()
return HS:JSONEncode(w)
'''


def bez_ruchu():
    """Ile sekund nikt nie ruszał myszy ani klawiatury (Windows)."""
    class Wejscie(ctypes.Structure):
        _fields_ = [("rozmiar", ctypes.c_uint), ("czas", ctypes.c_uint)]
    w = Wejscie(8, 0)
    ctypes.windll.user32.GetLastInputInfo(ctypes.byref(w))
    return (ctypes.windll.kernel32.GetTickCount() - w.czas) / 1000


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    wyklucie = "--wyklucie" in sys.argv
    arg = [a for a in sys.argv[1:] if a != "--wyklucie"]
    out, pety = arg[0], JAJKA[arg[1]][1]
    if len(arg) > 2:
        pety = [p for p in pety if p in arg[2:]]
    os.makedirs(out, exist_ok=True)
    with StudioMCP() as s:
        s.studios(wait=15)
        sid = wybierz_studio(s, None)

        def luau(kod, timeout=60):
            r = s.call("execute_luau", {"code": kod, "datamodel_type": "Client", "studio_id": sid}, timeout=timeout)
            if r["is_error"]:
                print("  błąd luau:", r["text"][:400])
            return r["text"].strip()

        if "Current Studio Mode: Edit" not in s.call("get_studio_state", {"studio_id": sid})["text"]:
            sys.exit("Studio nie jest w Edit — nie przerywam cudzego Play")
        s.call("start_stop_play", {"is_start": True, "studio_id": sid}, timeout=90)
        try:
            t0 = time.time()
            while time.time() - t0 < 60 and luau('return tostring(workspace.PetyProba:GetAttribute("KlientPetowGotowy"))') != "true":
                time.sleep(1)
            for _ in range(25):        # ekran wyboru klasy zamykamy jak gracz
                if luau('local g = game.Players.LocalPlayer.PlayerGui:FindFirstChild("ClassSelect") '
                        'return tostring(g ~= nil and g.Enabled) .. " " .. workspace.CurrentCamera.CameraType.Name') == "false Custom":
                    break
                s.call("user_keyboard_input", {"studio_id": sid, "datamodel_type": "Client",
                                               "actions": [{"action": "keyPress", "key_code": "Return"}]}, timeout=40)
                time.sleep(1.5)
            time.sleep(2)
            x, y, z, pora, ocena = (float(v) for v in luau(PRZYGOTUJ, timeout=90).split(","))
            print("pora dnia do filmu:", pora, "ocena:", ocena)
            # okno w tle rysuje ok. 15 kl./s; na wierzch tylko, gdy przy komputerze nikt nie pracuje
            if bez_ruchu() > 120:
                subprocess.run([sys.executable, "-B", os.path.join(REPO, "tools", "studio_okno.py"), "--na-wierzch"],
                               capture_output=True)
                time.sleep(1.5)
            else:
                print("ktoś pracuje przy komputerze — nagrywam w tle, film będzie mniej płynny")
            for pid in pety:
                m = {"id": pid, "x": x, "y": y, "z": z}
                print(pid, "wysokość:", luau(USTAW % m), flush=True)
                time.sleep(1.5)
                r = s.call("video_capture", {"is_start": True, "datamodel_type": "Client", "studio_id": sid}, timeout=60)
                if r["is_error"]:
                    print("  nagranie nie ruszyło:", r["text"][:300])
                    continue
                w = luau((WYKLUCIE if wyklucie else GRAJ) % m, timeout=90)
                r = s.call("video_capture", {"is_start": False, "datamodel_type": "Client", "studio_id": sid}, timeout=300)
                try:
                    shutil.copyfile(json.loads(r["text"])["artifacts"]["video"], os.path.join(out, pid + ".mp4"))
                    with open(os.path.join(out, pid + ".json"), "w", encoding="utf-8") as f:
                        f.write(w)
                    print("  ", w, flush=True)
                except (ValueError, KeyError, OSError) as ex:
                    print("  film nie wyszedł:", ex, r["text"][:300], w[:200])
        finally:
            s.call("start_stop_play", {"is_start": False, "studio_id": sid}, timeout=90)
            print("Play zatrzymany")


if __name__ == "__main__":
    main()
