# -*- coding: utf-8 -*-
"""Próba modeli, klipów i efektów petów jednego jajka w Play (moduł EfektyPetow). Sama włącza i wyłącza Play (przez
tools/studio_mcp.py — znacznik próby chroni prawdziwy zapis gracza), niczego nie zapisuje ani nie publikuje.

    python -B swiat/pety_proba/testy/proba_efektow.py <folder wyników POZA repo> [las|bagno|dzungla|pustynia|gory] [--studio <id>]

1. pięć petów obok siebie (haczyk "pokaz"): seria zrzutów, w niej popisy epickiego i legendarnego oraz psoty;
2. epicki i legendarny kupione haczykiem, ustawione jako aktywne, marsz postacią: ślad kwiatów, smugi;
3. konsola: błędy z PetyProba; licznik klatek z petami i bez (tylko orientacyjnie, Studio).
"""
import os
import re
import sys
import time

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(TU)))
for _s in (os.path.join(REPO, "tools"), os.path.join(REPO, "swiat", "test_walki_roblox")):
    sys.path.insert(0, _s)
from cel_studio import wybierz_studio  # noqa: E402
from studio_mcp import StudioMCP  # noqa: E402

# pula jajka od najczęstszego: czwarty = epicki, piąty = legendarny (oba idą w marszu za graczem)
JAJKA = {
    "las": ("jajko_lesne", ["zoledziak", "mchowy_slimak", "lisciolis", "swietlikowka", "jelonek_gaju"]),
    "bagno": ("jajko_bagienne", ["palkus", "nenufarek", "wazeczka", "ognik", "perlowa_wydra"]),
    "dzungla": ("jajko_dzungli", ["ananasik", "leniwczyk", "tukanik", "posazek", "jaguarek"]),
    "pustynia": ("jajko_pustyni", ["kaktusik", "fenek", "wielbladek", "skarabeusz", "sfinksik"]),
    "gory": ("jajko_gor", ["swistaczek", "owieczka_chmurka", "pandka", "irbis", "yeti_maluch"]),   # 21.12.2026
}
FPS = ('local n, t0 = 0, os.clock() while os.clock() - t0 < 2 do game:GetService("RunService").RenderStepped:Wait() n += 1 end '
       'return string.format("%.0f", n / 2)')


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    argi = sys.argv[1:]
    studio = None
    if "--studio" in argi:                     # gdy otwartych jest kilka okien Studio
        i = argi.index("--studio")
        studio = argi[i + 1]
        del argi[i:i + 2]
    out = argi[0]
    jajko, PETY = JAJKA[argi[1] if len(argi) > 1 else "las"]
    os.makedirs(out, exist_ok=True)
    with StudioMCP() as s:
        s.studios(wait=15)
        sid = wybierz_studio(s, studio)

        def luau(kod, dm):
            r = s.call("execute_luau", {"code": kod, "datamodel_type": dm, "studio_id": sid}, timeout=60)
            if r["is_error"]:
                print("  błąd luau:", r["text"][:400])
            return r["text"].strip()

        def klient(argi):
            return luau("local w = workspace.PetyProba.Sygnaly.SterowanieKlienta:Invoke(%s) return typeof(w) == 'table' "
                        "and game:GetService('HttpService'):JSONEncode(w) or tostring(w)" % argi, "Client")

        def serwer(argi):
            return luau("local w = workspace.PetyProba.Sygnaly.SterowanieSerwera:Invoke(%s) return typeof(w) == 'table' "
                        "and game:GetService('HttpService'):JSONEncode(w) or tostring(w)" % argi, "Server")

        def zrzut(nazwa, kam, cel):
            luau('game.Players.LocalPlayer:SetAttribute("ProbaKam", CFrame.lookAt(Vector3.new(%f,%f,%f), Vector3.new(%f,%f,%f))) return "ok"'
                 % (*kam, *cel), "Client")
            r = s.call("screen_capture", {"studio_id": sid, "capture_id": nazwa, "camera_position": kam, "look_at_position": cel})
            if r["images"]:
                with open(os.path.join(out, nazwa + ".jpg"), "wb") as f:
                    f.write(r["images"][0])

        stan = s.call("get_studio_state", {"studio_id": sid})["text"]
        if "Current Studio Mode: Edit" not in stan:
            sys.exit("Studio nie jest w Edit — nie przerywam cudzego Play")
        s.call("start_stop_play", {"is_start": True, "studio_id": sid}, timeout=90)
        try:
            t0 = time.time()
            while time.time() - t0 < 60:
                if luau('return tostring(workspace.PetyProba:GetAttribute("KlientPetowGotowy"))', "Client") == "true":
                    break
                time.sleep(1)
            # ekran wyboru klasy trzyma kamerę daleko (efekty chowają się wtedy dalej niż `zasieg`) — zamykamy go jak gracz
            stan_ekranu = "?"
            for _ in range(25):
                stan_ekranu = luau('local g = game.Players.LocalPlayer.PlayerGui:FindFirstChild("ClassSelect") '
                                   'return tostring(g ~= nil and g.Enabled) .. " " .. workspace.CurrentCamera.CameraType.Name .. " " '
                                   '.. tostring(game:GetService("ProximityPromptService").Enabled)', "Client")
                if stan_ekranu == "false Custom true":
                    break
                s.call("user_keyboard_input", {"studio_id": sid, "datamodel_type": "Client",
                                               "actions": [{"action": "keyPress", "key_code": "Return"}]}, timeout=40)
                time.sleep(1.5)
            print("ekran wyboru klasy / kamera / E:", stan_ekranu)
            time.sleep(3)
            # kamera gracza stoi przy petach (Scriptable co klatkę), żeby efekty widziały prawdziwą odległość
            poz = luau('workspace.PetyProba:SetAttribute("TestKameraProby", true) local lp = game.Players.LocalPlayer local c = lp.Character or lp.CharacterAdded:Wait() '
                       'local h = c:WaitForChild("HumanoidRootPart") '
                       'game:GetService("RunService").RenderStepped:Connect(function() for _, g in lp.PlayerGui:GetChildren() do '
                       'if g:IsA("ScreenGui") and g.Name ~= "HUD" and g.Enabled then g.Enabled = false end end '
                       'local k = lp:GetAttribute("ProbaKam") if k then workspace.CurrentCamera.CameraType = Enum.CameraType.Scriptable '
                       'workspace.CurrentCamera.CFrame = k end end) '
                       'local r = workspace:Raycast(h.Position, Vector3.new(0, -30, 0)) '
                       'return string.format("%.2f,%.2f,%.2f", h.Position.X, r and r.Position.Y or h.Position.Y - 3, h.Position.Z)', "Client")
            print("postać:", poz)
            x, y, z = (float(v) for v in poz.split(","))
            print("fps bez petów:", luau(FPS, "Client"))
            for i, p in enumerate(PETY):
                klient('"pokaz", "%s", Vector3.new(%f, %f, %f)' % (p, x - (i - 2) * 5.5, y, z - 12))
            print("fps z pięcioma:", luau(FPS, "Client"))
            luau('game.Players.LocalPlayer:SetAttribute("ProbaKam", CFrame.lookAt(Vector3.new(%f,%f,%f), Vector3.new(%f,%f,%f))) return "ok"'
                 % (x - 5, y + 6, z - 27, x - 5, y + 2.2, z - 12), "Client")
            time.sleep(1.5)
            for k in range(16):
                zrzut("pokaz_%02d" % k, [x - 5, y + 6, z - 27], [x - 5, y + 2.2, z - 12])
            print("stan:", klient('"stan"')[:900])
            klient('"pokaz_usun"')
            luau('game.Players:GetPlayers()[1]:SetAttribute("Gold", 100000) return "ok"', "Server")
            for pid, r in ((PETY[3], None), (PETY[4], 0.9999)):
                if r is None:      # epicki = przedostatni w puli: szukamy losu, który ją daje
                    for r in (0.97, 0.95, 0.98, 0.93, 0.99):
                        w = serwer('"kup", nil, "%s", %f' % (jajko, r))
                        serwer('"zwolnij"')
                        if pid in w:
                            break
                else:
                    w = serwer('"kup", nil, "%s", %f' % (jajko, r))
                    serwer('"zwolnij"')
                print(pid, "kup:", w[:160], "| wybierz:", serwer('"wybierz", nil, "%s", true' % pid)[:80])
                time.sleep(6)
                print("  przy graczu:", luau(
                    'local p = game.Players.LocalPlayer local w = {} for k, v in p:GetAttributes() do if k:find("Pet") or k:find("Blok") '
                    'or k:find("Tren") then table.insert(w, k .. "=" .. tostring(v)) end end '
                    'local h = p.PlayerGui:FindFirstChild("HUD") table.insert(w, "HUD=" .. tostring(h and h.Enabled)) '
                    'table.insert(w, "proba=" .. tostring(workspace.PetyProba:GetAttribute("TestKameraProby"))) return table.concat(w, " ")',
                    "Client"), "|", re.sub(r'"zagroda".*?\}', "", klient('"stan"'))[:420])
                kier = 1 if pid == PETY[3] else -1
                luau('task.spawn(function() local h = game.Players.LocalPlayer.Character.Humanoid local r = h.RootPart.Position '
                     'local t = os.clock() while os.clock() - t < 7 do h:Move(Vector3.new(' + str(kier) + ', 0, 0)) '
                     'game:GetService("RunService").RenderStepped:Wait() end end) return "ok"', "Client")
                for k in range(5):
                    p = luau('local p = game.Players.LocalPlayer.Character.HumanoidRootPart.Position '
                             'return string.format("%.2f,%.2f,%.2f", p.X, p.Y, p.Z)', "Client")
                    a, b, c = (float(v) for v in p.split(","))
                    zrzut("marsz_%s_%d" % (pid, k), [a - kier * 4, b + 4, c - 13], [a - kier * 4, b - 1, c])
                time.sleep(3)
            kon = s.call("get_console_output", {"studio_id": sid})["text"]
            with open(os.path.join(out, "konsola.txt"), "w", encoding="utf-8") as f:
                f.write(kon)
            zle = [w for w in kon.splitlines() if "PetyProba" in w and ("rror" in w or "efekt" in w or "attempt" in w)]
            print("konsola, linie błędów PetyProba:", zle[:10] or "brak")
        finally:
            s.call("start_stop_play", {"is_start": False, "studio_id": sid}, timeout=90)
            print("Play zatrzymany")


if __name__ == "__main__":
    main()
