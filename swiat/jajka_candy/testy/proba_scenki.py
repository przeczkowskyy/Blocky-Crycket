# -*- coding: utf-8 -*-
"""Próba scenki wyklucia Candy Sky w Play (Studio): film każdego przypadku i kontrola konsoli. Sama włącza i wyłącza
Play, nic nie kupuje (atrybut JajkoTestPokazu), niczego nie zapisuje ani nie publikuje.

    python -B swiat/jajka_candy/testy/proba_scenki.py <folder wyników POZA repo> [przypadek …] [--stare] [--obcy] [--kliki] [--w-tle]
Przypadki: nazwa=id_jajka:pet[,pet[,pet]]; bez podania — PRZYPADKI niżej. --stare: znacznik Candy na obecnych modelach
tylko u klienta w Play (próba kodu przed wgraniem modeli). --obcy: wersja, którą widzi inny gracz (bez kina). --w-tle: okna Studio nie wyciąga na wierzch.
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
for _s in (os.path.join(REPO, "tools"), os.path.join(REPO, "swiat", "test_walki_roblox")):
    sys.path.insert(0, _s)
from cel_studio import wybierz_studio  # noqa: E402
from studio_mcp import StudioMCP  # noqa: E402

PRZYPADKI = ["las_legenda=jajko_lesne:jelonek_gaju", "las_zwykly=jajko_lesne:zoledziak",
             "las_x3=jajko_lesne:zoledziak,jelonek_gaju,swietlikowka", "bagno_epic=jajko_bagienne:ognik",
             "dzungla_x2=jajko_dzungli:ananasik,tukanik", "dzungla_legenda=jajko_dzungli:jaguarek"]
MODEL = '''
local function model(id)
	if id == "jajko_lesne" then return workspace.JajkoKorowePodglad:FindFirstChild("Jajko korowe") end
	for _, m in workspace.JajkaBiomowPodglad:GetChildren() do if m:GetAttribute("JajkoId") == id then return m end end
end
'''


def bez_ruchu():
    class Wejscie(ctypes.Structure):
        _fields_ = [("rozmiar", ctypes.c_uint), ("czas", ctypes.c_uint)]
    w = Wejscie(8, 0)
    ctypes.windll.user32.GetLastInputInfo(ctypes.byref(w))
    return (ctypes.windll.kernel32.GetTickCount() - w.czas) / 1000


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    arg = [a for a in sys.argv[1:] if not a.startswith("--")]
    out, lista = os.path.abspath(arg[0]), arg[1:] or PRZYPADKI
    stare, obcy = "--stare" in sys.argv, "--obcy" in sys.argv
    if out.startswith(REPO):
        sys.exit("folder wyników ma leżeć poza repo")
    os.makedirs(out, exist_ok=True)
    with StudioMCP() as s:
        s.studios(wait=15)
        sid = wybierz_studio(s, None)

        def luau(kod, dm="Client", timeout=90):
            r = s.call("execute_luau", {"code": kod, "datamodel_type": dm, "studio_id": sid}, timeout=timeout)
            if r["is_error"]:
                print("  błąd luau:", r["text"][:600])
            return (r["text"] or "").strip()

        def klawisze(*akcje):
            s.call("user_keyboard_input", {"studio_id": sid, "datamodel_type": "Client", "actions": list(akcje)}, timeout=90)

        if "Current Studio Mode: Edit" not in s.call("get_studio_state", {"studio_id": sid})["text"]:
            sys.exit("Studio nie jest w Edit — nie przerywam cudzego Play")
        s.call("start_stop_play", {"is_start": True, "studio_id": sid}, timeout=90)
        try:
            t0 = time.time()
            while time.time() - t0 < 70 and luau('return tostring(workspace.PetyProba:GetAttribute("KlientPetowGotowy"))') != "true":
                time.sleep(1)
            for _ in range(25):
                if luau('local g = game.Players.LocalPlayer.PlayerGui:FindFirstChild("ClassSelect") '
                        'return tostring(g ~= nil and g.Enabled) .. " " .. workspace.CurrentCamera.CameraType.Name') == "false Custom":
                    break
                klawisze({"action": "keyPress", "key_code": "Return"})
                time.sleep(1.5)
            luau('for _, t in { Enum.CoreGuiType.PlayerList, Enum.CoreGuiType.Chat } do pcall(function() game.StarterGui:SetCoreGuiEnabled(t, false) end) end')
            if bez_ruchu() > 120 and "--w-tle" not in sys.argv:
                subprocess.run([sys.executable, "-B", os.path.join(REPO, "tools", "studio_okno.py"), "--na-wierzch"], capture_output=True)
                time.sleep(1.5)
            else:
                print("ktoś pracuje przy komputerze — nagrywam w tle, film mniej płynny")
            # dziennik typu kamery: kto i kiedy zostawił ją jako Scriptable (po scence ma wracać do postaci)
            luau('''
local kam, t0 = workspace.CurrentCamera, os.clock()
workspace:SetAttribute("DziennikKamery", "")
kam:GetPropertyChangedSignal("CameraType"):Connect(function()
	local cb = workspace:FindFirstChild("CutscenkaBiomu")
	workspace:SetAttribute("DziennikKamery", workspace:GetAttribute("DziennikKamery") .. string.format("%.2f %s kino=%s przelot=%s; ", os.clock() - t0,
		kam.CameraType.Name, tostring(game.Players.LocalPlayer.PlayerGui:FindFirstChild("KinoJajka") ~= nil), tostring(cb and cb:GetAttribute("KlientTrwa"))))
end) return "ok" ''')
            for p in lista:
                nazwa, co = p.split("=")
                jid = co.split(":")[0]
                print(nazwa, luau(MODEL + '''
local m = model("%s") local h = game.Players:GetPlayers()[1].Character.HumanoidRootPart
local cf = m:GetPivot()
h.CFrame = CFrame.lookAt(cf.Position + cf.LookVector * 9 + Vector3.new(0, 4, 0), cf.Position + Vector3.new(0, 4, 0))
return "stoi" ''' % jid, "Server"), flush=True)
                # przelot dla nowego gracza (Strażnik Gaju) zabiera kamerę — czekam, aż 6 s z rzędu będzie zwykła
                print("  spokojna kamera:", luau('''
local t0, od = os.clock(), os.clock()
while os.clock() - t0 < 60 and os.clock() - od < 6 do
	if workspace.CurrentCamera.CameraType ~= Enum.CameraType.Custom then od = os.clock() end
	task.wait(0.1)
end
return if os.clock() - od >= 6 then "tak" else "NIE (60 s)" '''), flush=True)
                if stare:
                    luau(MODEL + '''
local m = model("%s") if not m:GetAttribute("Candy") then m:SetAttribute("Candy", true)
local r = m.Parent m.Parent = nil task.wait(1.6) m.Parent = r task.wait(2.5) end return "ok" ''' % jid)
                luau('workspace:SetAttribute("JajkoTestObcy", %s)' % ("true" if obcy else "nil"))
                r = s.call("video_capture", {"is_start": True, "datamodel_type": "Client", "studio_id": sid}, timeout=60)
                if r["is_error"]:
                    print("  nagranie nie ruszyło:", r["text"][:300])
                luau('workspace:SetAttribute("JajkoTestPokazu", "") workspace:SetAttribute("JajkoTestPokazu", "%s")' % co)
                akcje = [{"action": "wait", "wait_time_ms": 1500}]
                for _ in range(5):
                    akcje += [{"action": "keyPress", "key_code": "Space"}, {"action": "wait", "wait_time_ms": 1000}]
                if "--kliki" in sys.argv:  # niecierpliwy gracz: klika dalej po wybuchu, końcówka ma przyspieszyć, a nie zgubić popis
                    akcje += [{"action": "wait", "wait_time_ms": 2500}, {"action": "keyPress", "key_code": "Space"}]
                if not obcy:
                    klawisze(*akcje)
                # pomiar biegnie w tle, a Python czeka: execute_luau po zakończeniu przywraca kamerę z chwili startu
                # polecenia, więc polecenie rozciągnięte przez koniec scenki zostawiało kamerę Scriptable
                luau(MODEL + '''
workspace:SetAttribute("PomiarScenki", nil)
task.spawn(function()
	local m = model("%s") local t0, n, naj = os.clock(), 0, 0
	while os.clock() - t0 < 30 and (m:GetAttribute("Wyklucie") or os.clock() - t0 < 0.5) do
		local dt = game:GetService("RunService").RenderStepped:Wait() n += 1 naj = math.max(naj, dt)
	end
	local ile = os.clock() - t0
	task.wait(0.8)
	local zost = {}
	for _, n2 in { "JajkoObok", "WyklucieFx", "PetZJajka", "Korzeń gniazda" } do if workspace:FindFirstChild(n2) then table.insert(zost, n2) end end
	workspace:SetAttribute("PomiarScenki", string.format("koniec po %%.1f s, %%.0f kl./s, najdłuższa klatka %%.0f ms, kamera %%s, zostało: %%s", ile,
		n / math.max(0.1, ile), naj * 1000, workspace.CurrentCamera.CameraType.Name, if #zost > 0 then table.concat(zost, ",") else "nic"))
end) return "ok" ''' % jid)
                t0, w = time.time(), "nil"
                while w == "nil" and time.time() - t0 < 35:
                    time.sleep(1)
                    w = luau('return tostring(workspace:GetAttribute("PomiarScenki"))')
                print("  ", w, flush=True)
                r = s.call("video_capture", {"is_start": False, "datamodel_type": "Client", "studio_id": sid}, timeout=300)
                try:
                    shutil.copyfile(json.loads(r["text"])["artifacts"]["video"], os.path.join(out, nazwa + ".mp4"))
                except (ValueError, KeyError, OSError) as ex:
                    print("  film nie wyszedł:", ex, r["text"][:300])
            print("KAMERA:", luau('return workspace:GetAttribute("DziennikKamery")'))
            kons = s.call("get_console_output", {"studio_id": sid}, timeout=60)["text"]
            print("KONSOLA:")
            for w in kons.splitlines():
                if any(k in w for k in ("WyklucieCandy", "WyklucieSceny", "JajkoKorowe", "PopisWyklucia", "EfektyPetow")):
                    print("  ", w[:300])
        finally:
            s.call("start_stop_play", {"is_start": False, "studio_id": sid}, timeout=90)
            print("Play zatrzymany")


if __name__ == "__main__":
    main()
