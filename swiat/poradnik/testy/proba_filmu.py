#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba filmu otwarcia u nowego gracza (src/client/FilmWstepuClient, FilmWstepu). Film bywa wyłączony dla graczy;
próba włącza go sobie atrybutem „WProbie” i zdejmuje go na końcu.

    python -B swiat/poradnik/testy/proba_filmu.py <folder wyników POZA repo> [--studio <id>] [--tryb calosc|skip|brak]
                                                     [--urzadzenie samsung_galaxy_a06] [--przerwa 1.5]

Play przez tools/studio_mcp.py (znacznik próby: świeży gracz, bez prawdziwego zapisu), jeden tryb = jeden Play (2–3 min).
--przerwa: ile sekund gracz ogląda ekran wyboru, zanim kliknie PLAY (mało = obrazy filmu mają najmniej czasu).
F01 film rusza najpóźniej 1,5 s po PLAY (bez długiej czerni) · F02 w czasie filmu nie widać żadnego okna gry ·
F03 film dobiega końca bez braków (tryb skip: przycisk SKIP kończy go od razu; brak: gra zaczyna się bez filmu) ·
F04 kamera, podpowiedzi „E” i HUD wracają, obrazy na zapas znikają · F05 poradnik rusza (krok króla) ·
F06 konsola bez ostrzeżeń filmu. Zrzuty: film_*.jpg, po_filmie.jpg (mogą pokazywać nazwę konta).
"""
import io
import json
import os
import re
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(TU)))
for _s in (TU, os.path.join(REPO, "swiat", "test_walki_roblox"), os.path.join(REPO, "tools")):
    if _s not in sys.path:
        sys.path.insert(0, _s)
from proba_play import KOD  # noqa: E402
from proba_startu import EKRAN, MIEJSCE  # noqa: E402

FILM = 'local C = game:GetService("Players").LocalPlayer.PlayerScripts.Client.FilmWstepuClient.Sterowanie '
SKRYPT = 'local x = game:GetService("StarterPlayer").StarterPlayerScripts.Client.FilmWstepuClient local P = workspace.Poradnik '
# co było na ekranie w każdej narysowanej klatce; zapisuje się tylko zmiana
DZIENNIK = '''if _G.FilmLog then return "juz" end
local lp = game:GetService("Players").LocalPlayer local pg = lp:WaitForChild("PlayerGui")
local d = { t0 = os.clock(), z = {}, najdluzsza = 0 } _G.FilmLog = d
local ost, PPS, RunService = {}, game:GetService("ProximityPromptService"), game:GetService("RunService")
local function wpis(k, v) if ost[k] ~= v then ost[k] = v table.insert(d.z, { math.floor((os.clock() - d.t0) * 1000) / 1000, k, v }) end end
RunService.RenderStepped:Connect(function(dt) if workspace:FindFirstChild("FilmWstepu") then d.najdluzsza = math.max(d.najdluzsza, dt) end end)
RunService.PreAnimation:Connect(function()
	local cs, bk, cz = pg:FindFirstChild("ClassSelect"), pg:FindFirstChild("BramaKino"), pg:FindFirstChild("BramaFilmZaslona")
	local f = cz and cz:FindFirstChildWhichIsA("Frame")
	wpis("wybor", cs ~= nil and cs.Enabled) wpis("rasa", lp:GetAttribute("Race") or false) wpis("film", workspace:FindFirstChild("FilmWstepu") ~= nil)
	wpis("czern", (f ~= nil and f.BackgroundTransparency < 0.02) or (bk ~= nil and bk.DisplayOrder == 101)) wpis("podpowiedzi", PPS.Enabled)
	wpis("kamera", workspace.CurrentCamera.CameraType.Name)
	local o = {} for _, g in pg:GetChildren() do if g:IsA("ScreenGui") and g.Enabled and not string.find(g.Name, "Brama", 1, true) then table.insert(o, g.Name) end end
	table.sort(o) wpis("okna", if #o == 0 then "-" elseif #o > 5 then #o .. " okien" else table.concat(o, ","))
end) return "ok"'''


def main():
    argv = sys.argv[1:]
    if not argv or argv[0].startswith("--"):
        sys.exit(__doc__)
    wyj = os.path.abspath(argv[0])
    if os.path.splitdrive(wyj)[0].lower() == os.path.splitdrive(REPO)[0].lower() and os.path.commonpath([wyj, REPO]) == REPO:
        sys.exit("Folder wyników leży w repozytorium — podaj folder poza repo")

    def opcja(nazwa, domyslnie=None):
        return argv[argv.index(nazwa) + 1] if nazwa in argv else domyslnie
    tryb, urz, przerwa = opcja("--tryb", "calosc"), opcja("--urzadzenie"), float(opcja("--przerwa", "1.5"))
    if tryb not in ("calosc", "skip", "brak"):
        sys.exit("--tryb calosc | skip | brak")
    os.makedirs(wyj, exist_ok=True)
    from cel_studio import wybierz_studio  # noqa: E402
    from studio_mcp import StudioMCP  # noqa: E402
    lista = []

    def punkt(kod, ok, opis):
        lista.append("%s %-4s %s" % (kod, "OK" if ok else "BŁĄD", opis))
        print(lista[-1], flush=True)

    with StudioMCP(timeout=180) as s:
        sid = wybierz_studio(s, opcja("--studio"))

        def call(n, a=None, timeout=90):
            d = dict(a or {})
            d["studio_id"] = sid
            return s.call(n, d, timeout=timeout)

        def luau(kod, dm="Client"):
            return re.sub(r"Players\.[A-Za-z0-9_]+", "Players.<gracz>", call("execute_luau", {"code": kod, "datamodel_type": dm}).get("text") or "").strip()

        def js(kod, dm="Client"):
            try:
                v = json.loads(luau(kod, dm))
                return json.loads(v) if isinstance(v, str) else v
            except ValueError:
                return {}

        def czekaj(f, limit, krok=0.25):
            t0 = time.time()
            while time.time() - t0 < limit:
                w = f()
                if w:
                    return w
                time.sleep(krok)
            return None

        def czas():
            return float(luau(FILM + 'return tostring(C:Invoke("czas"))').strip('"') or -1)

        def zrzut(nazwa):
            r = call("screen_capture", {"capture_id": nazwa, "datamodel_type": "Client"})
            if r.get("images"):
                from PIL import Image
                Image.open(io.BytesIO(r["images"][0])).convert("RGB").save(os.path.join(wyj, nazwa + ".jpg"), quality=88)

        def klik(gui, nazwa):
            m = js(MIEJSCE % (gui, nazwa))
            if len(m) == 4:
                call("user_mouse_input", {"datamodel_type": "Client", "actions": [
                    {"action": "moveTo", "x": m[0], "y": m[1]}, {"action": "wait", "wait_time_ms": 120},
                    {"action": "mouseButtonClick", "mouse_button": "left"}]})
            return len(m) == 4

        if "Current Studio Mode: Edit" not in call("get_studio_state").get("text", ""):
            sys.exit("Studio nie jest w trybie Edit — nie zaczynam (może to czyjś Play)")
        try:
            if urz:
                luau(('local v = game:GetService("StudioDeviceSimulatorService") v:SetDeviceAsync("%s") task.wait(0.3) '
                      'v:SetOrientationAsync(Enum.ScreenOrientation.LandscapeLeft) task.wait(0.4) return "ok"') % urz, "Edit")
            luau(SKRYPT + 'x:SetAttribute("WProbie", true) P:SetAttribute("PoradnikWProbie", true) P:SetAttribute("ZrzutyBezNaWierzchu", true) return "ok"', "Edit")
            call("start_stop_play", {"is_start": True})
            czekaj(lambda: "true" in luau('local p = game:GetService("Players").LocalPlayer return tostring(p ~= nil and p.Character ~= nil)'), 60, 0.5)
            luau(DZIENNIK)
            if not czekaj(lambda: js(EKRAN).get("wlaczony"), 90):
                sys.exit("ekran wyboru postaci się nie pokazał")
            time.sleep(przerwa)
            if tryb == "brak":  # film traci model króla (tylko w tym Play)
                luau('workspace.BramaKlodka.Moduly.RigKrola.Name = "Schowany" return "ok"')
            for _ in range(2):
                klik("ClassSelect", "PlayButton")
                if czekaj(lambda: js(KOD["wybor_stan"]).get("rasa"), 4):
                    break
            if tryb == "brak":
                czekaj(lambda: "true" in luau('return tostring(game:GetService("Players").LocalPlayer.PlayerGui:FindFirstChild("BramaKino") == nil)'), 12)
            else:
                czekaj(lambda: czas() >= 0, 10, 0.1)
                for i, cel in enumerate((0.4, 2.5) if tryb == "skip" else (0.4, 3, 8, 13, 17, 21, 25, 29, 33)):
                    czekaj(lambda: czas() >= cel or czas() < 0, 12, 0.1)
                    zrzut("film_%02d" % i)
                if tryb == "skip":
                    klik("BramaFilmWstepu", "Skip")
                czekaj(lambda: czas() < 0, 45)
            skok = czekaj(lambda: (lambda t: t if t.startswith("krol:") else None)(luau(KOD["skok_klienta"]).strip('"')), 15)
            time.sleep(1)
            zrzut("po_filmie")
            d = js('local d = _G.FilmLog local pg = game:GetService("Players").LocalPlayer.PlayerGui return game:GetService("HttpService"):JSONEncode({ z = d.z, '
                   'najdluzsza = math.floor(d.najdluzsza * 1000), zapas = pg:FindFirstChild("FilmObrazy") ~= nil, hud = pg.HUD.Enabled, '
                   'podpowiedzi = game:GetService("ProximityPromptService").Enabled })')
            wynik = js(FILM + 'return game:GetService("HttpService"):JSONEncode(C:Invoke("ostatnie") or {})')
            with io.open(os.path.join(wyj, "dziennik_%s.json" % tryb), "w", encoding="utf-8") as f:
                json.dump({"dziennik": d, "wynik": wynik}, f, ensure_ascii=False, indent=0)
            z = d.get("z") or []

            def kiedy(k, v, od=0.0):
                return next((x[0] for x in z if x[1] == k and x[2] == v and x[0] >= od), None)
            play = next((x[0] for x in z if x[1] == "rasa" and x[2]), 0)
            start, koniec = kiedy("film", True, play), kiedy("film", False, play)
            if tryb == "brak":
                swiat = kiedy("czern", False, play)
                punkt("F03", start is None and swiat is not None and swiat - play < 6, "bez filmu gra rusza %.1f s po PLAY" % ((swiat or 0) - play))
            else:
                obraz = kiedy("czern", False, start or 0)
                punkt("F01", bool(start and obraz) and obraz - play < 1.5, "pierwszy obraz %.2f s po PLAY" % ((obraz or 0) - play))
                okna = sorted({x[2] for x in z if x[1] == "okna" and start and koniec and start + 0.05 <= x[0] < koniec} - {"-"})
                punkt("F02", bool(start) and not okna, "okna gry w czasie filmu: %s (kamerę oddano w trakcie %s raz/y)" % (okna or "żadne", wynik.get("oddanaKamera")))
                punkt("F03", wynik.get("wynik") == ("pominiety" if tryb == "skip" else "koniec") and not wynik.get("braki"),
                      "wynik „%s”, braki %s, trwał %.1f s, najdłuższa klatka %s ms" % (wynik.get("wynik"), wynik.get("braki"), (koniec or 0) - (start or 0), d.get("najdluzsza")))
            st = js(KOD["wybor_stan"])
            punkt("F04", st.get("kamera") == "Custom" and d.get("hud") and d.get("podpowiedzi") and not d.get("zapas"),
                  "kamera %s, HUD %s, podpowiedzi %s, obrazy na zapas zostały: %s" % (st.get("kamera"), d.get("hud"), d.get("podpowiedzi"), d.get("zapas")))
            punkt("F05", skok == "krol:ok", "poradnik: %s" % skok)
            zle = [x for x in (call("get_console_output").get("text") or "").splitlines() if "[FilmWstepu]" in x and not (tryb == "brak" and "bez filmu" in x)]
            punkt("F06", not zle, "ostrzeżenia filmu: %s" % (len(zle) or "brak"))
        finally:
            call("start_stop_play", {"is_start": False})
            time.sleep(2)
            luau(SKRYPT + 'x:SetAttribute("WProbie", nil) P:SetAttribute("PoradnikWProbie", nil) P:SetAttribute("ZrzutyBezNaWierzchu", nil) return "ok"', "Edit")
            if urz:
                luau('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return "ok"', "Edit")
    zlych = sum("BŁĄD" in x for x in lista)
    print("Wynik: %d z %d punktów OK" % (len(lista) - zlych, len(lista)))
    sys.exit(1 if zlych or not lista else 0)


if __name__ == "__main__":
    main()
