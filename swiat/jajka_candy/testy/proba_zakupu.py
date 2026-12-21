# -*- coding: utf-8 -*-
"""Próba prawdziwego zakupu jajka Candy Sky w Play (Studio), bez nagrywania: E przy jajku, 5 × spacja, ×1, ×2 i ×3.
Sprawdza liczbę stanowisk w scence, pobranie ryb, powrót kamery, HUD i prędkości gracza. Złoto i Double/Triple Hatch
ustawia tylko w Play (zapis w próbie jest wyłączony). Na końcu scenka widziana przez innego gracza (bez kina).

    python -B swiat/jajka_candy/testy/proba_zakupu.py
    python -B swiat/jajka_candy/testy/proba_zakupu.py --jajko jajko_gor     # inne jajko (21.12: Góry; sprawdza też czapę „Cap”)
"""
import os
import sys
import time

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TU)
from proba_scenki import MODEL, REPO, StudioMCP, wybierz_studio  # noqa: E402,F401

STAN = '''
local p = game.Players.LocalPlayer local g = p.PlayerGui local kam = workspace.CurrentCamera
local hum = p.Character.Humanoid
return string.format("kamera=%s podmiot=%s HUD=%s predkosc=%s fov=%.0f kino=%s", kam.CameraType.Name, tostring(kam.CameraSubject == hum),
	tostring(g:FindFirstChild("HUD") and g.HUD.Enabled), tostring(hum.WalkSpeed), kam.FieldOfView, tostring(g:FindFirstChild("KinoJajka") ~= nil))'''


POKAZ = {"jajko_gor": "jajko_gor:swistaczek,yeti_maluch"}   # krok „inny gracz”: jajko i pety z jego puli


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    jajko = sys.argv[sys.argv.index("--jajko") + 1] if "--jajko" in sys.argv else "jajko_lesne"
    zle = []
    with StudioMCP() as s:
        s.studios(wait=15)
        sid = wybierz_studio(s, None)

        def luau(kod, dm="Client", timeout=90):
            r = s.call("execute_luau", {"code": kod, "datamodel_type": dm, "studio_id": sid}, timeout=timeout)
            return ("BŁĄD " if r["is_error"] else "") + (r["text"] or "").strip()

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
            luau('''
local kam, t0 = workspace.CurrentCamera, os.clock() workspace:SetAttribute("DziennikKamery", "")
kam:GetPropertyChangedSignal("CameraType"):Connect(function()
	workspace:SetAttribute("DziennikKamery", workspace:GetAttribute("DziennikKamery") .. string.format("%.2f %s; ", os.clock() - t0, kam.CameraType.Name))
end) workspace:SetAttribute("ZeroKamery", t0) return "ok" ''')
            for ile in (1, 2, 3):
                print("×%d" % ile, luau(MODEL + '''
local p = game.Players:GetPlayers()[1] p:SetAttribute("Gold", 100000) p:SetAttribute("ST_EggMulti", %d)
local cf = model("%s"):GetPivot()
p.Character.HumanoidRootPart.CFrame = CFrame.lookAt(cf.Position + cf.LookVector * 7 + Vector3.new(0, 2, 0), cf.Position + Vector3.new(0, 2, 0))
return "gotowe" ''' % (ile - 1, jajko), "Server"), flush=True)
                czapa = MODEL + 'local c = model("%s"):FindFirstChild("Cap") return if c then string.format("%%.2f %%.2f", c.Transparency, c.Position.Y) else "brak"' % jajko
                luau('''local t0, od = os.clock(), os.clock()
while os.clock() - t0 < 50 and os.clock() - od < 5 do
	if workspace.CurrentCamera.CameraType ~= Enum.CameraType.Custom then od = os.clock() end task.wait(0.1) end return "ok" ''')
                przed = luau(STAN)
                czapa_przed = luau(czapa)          # po przeniesieniu gracza: jajko musi się najpierw doczytać u klienta
                print("   E o", luau('return string.format("%.2f", os.clock() - workspace:GetAttribute("ZeroKamery"))'))
                klawisze({"action": "keyPress", "key_code": "E"})
                time.sleep(2.5)
                w = luau('local n = 1 for _, c in workspace:GetChildren() do if c.Name == "JajkoObok" then n += 1 end end '
                         'return n .. " " .. tostring(game.Players.LocalPlayer.PlayerGui:FindFirstChild("KinoJajka") ~= nil)')
                akcje = []
                for _ in range(5):
                    akcje += [{"action": "keyPress", "key_code": "Space"}, {"action": "wait", "wait_time_ms": 700}]
                klawisze(*akcje)
                # uwaga: execute_luau po zakończeniu przywraca kamerę z chwili startu polecenia — jedno długie polecenie
                # zaczęte w trakcie scenki zostawiało graczowi kamerę Scriptable. Dlatego tu tylko krótkie odczyty
                t1 = time.time()
                while time.time() - t1 < 30 and luau(MODEL + 'return tostring(model("%s"):GetAttribute("Wyklucie"))' % jajko) == "true":
                    time.sleep(0.5)
                czas = time.time() - t1
                time.sleep(2)
                k = "koniec po %.1f s, zostało: " % czas + luau('''local zost = {}
for _, n in { "JajkoObok", "WyklucieFx", "PetZJajka", "Korzeń gniazda", "Mech" } do if workspace:FindFirstChild(n) then table.insert(zost, n) end end
return if #zost > 0 then table.concat(zost, ",") else "nic" ''')
                po = luau(STAN)
                czapa_po = luau(czapa)
                if czapa_po != czapa_przed:
                    print("   ŹLE czapa: przed %s, po %s" % (czapa_przed, czapa_po))
                    zle.append("czapa%d" % ile)
                elif czapa_po != "brak":
                    print("   czapa wróciła na miejsce:", czapa_po)
                ryby = luau('return tostring(game.Players:GetPlayers()[1]:GetAttribute("Gold"))', "Server")
                ok = w == "%d true" % ile and "nic" in k and po == przed and "kamera=Custom" in po and ryby not in ("100000", "nil")
                print("   %s: stanowiska/kino %s | %s | Gold %s\n      przed %s\n      po    %s" % ("OK" if ok else "ŹLE", w, k, ryby, przed, po), flush=True)
                print("      dziennik", luau('return workspace:GetAttribute("DziennikKamery")'))
                if not ok:
                    zle.append(ile)
            luau('workspace:SetAttribute("JajkoTestObcy", true) workspace:SetAttribute("JajkoTestPokazu", "") '
                 'workspace:SetAttribute("JajkoTestPokazu", "%s")' % POKAZ.get(jajko, "jajko_lesne:zoledziak,jelonek_gaju"))
            time.sleep(2)
            w = luau(STAN)
            print("INNY GRACZ w trakcie:", w, luau('return "kopia=" .. tostring(workspace:FindFirstChild("JajkoObok") ~= nil)'))
            if "kamera=Custom" not in w or "kino=false" not in w:
                zle.append("obcy")
            time.sleep(14)
            print("   po:", luau(STAN))
            for w in s.call("get_console_output", {"studio_id": sid}, timeout=60)["text"].splitlines():
                if any(x in w for x in ("WyklucieCandy", "JajkoKorowe", "PopisWyklucia")):
                    print("  KONSOLA", w[:300])
                    zle.append("konsola")
        finally:
            s.call("start_stop_play", {"is_start": False, "studio_id": sid}, timeout=90)
            print("Play zatrzymany. WYNIK:", "OK" if not zle else "ŹLE %s" % zle)


if __name__ == "__main__":
    main()
