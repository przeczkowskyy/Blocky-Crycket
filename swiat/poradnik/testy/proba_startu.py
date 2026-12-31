#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba startu gry i skracania animacji w Play (Karol 30.12.2026: „Przygotuj te poprawki, również ze skipowaniem animacji”).

    python -B swiat/poradnik/testy/proba_startu.py <folder wyników POZA repo> [--studio <id>] [--tylko-start]
                                                      [--urzadzenie samsung_galaxy_a06]   # ekran telefonu (Device Simulator)

Play przez tools/studio_mcp.py (znacznik próby: świeży gracz, bez prawdziwego zapisu). Punkty:
S01 klasa i rasa na jednym ekranie (tytuł, karta klasy, panel ras, strzałki; nic na siebie nie zachodzi) ·
S02 dotknięcie rasy i strzałki klasy zmienia koty (rasa u wszystkich trzech, strój i broń zostają) ·
S03 jedno PLAY: klasa i rasa ustawione, kamera wraca · S04 gracz stoi ok. 16 st od króla, scenka nie rusza sama ·
S05 SKIP przy pierwszym oglądaniu scenki króla → brama otwarta, krok „slime” ·
S06 kuźnia: pierwszy raz w poradniku bez SKIP, drugi raz dotknięcie skraca · S07 zaklinanie: Spacja skraca ·
S08 sakwa: przycisk SKIP · S09 konsola bez błędów naszych skryptów.
"""
import io
import json
import math
import os
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(TU)))
for _s in (TU, os.path.join(REPO, "swiat", "test_walki_roblox"), os.path.join(REPO, "tools")):
    if _s not in sys.path:
        sys.path.insert(0, _s)
from proba_play import GR, H, KOD, PK  # noqa: E402

LP = 'local lp = game:GetService("Players").LocalPlayer local pg = lp.PlayerGui '
WID = ('local function wid(o) while o and not o:IsA("LayerCollector") do if o:IsA("GuiObject") and not o.Visible then return false end '
       'o = o.Parent end return o ~= nil and o.Enabled end ')
MIEJSCE = H + LP + WID + ('local g = pg:FindFirstChild("%s") if not g then return "[]" end for _, d in g:GetDescendants() do '
                          'if d.Name == "%s" and d:IsA("GuiObject") and wid(d) and d.AbsoluteSize.X > 4 then local a, s = d.AbsolutePosition, d.AbsoluteSize '
                          'return H:JSONEncode({ math.floor(a.X + s.X / 2), math.floor(a.Y + s.Y / 2), math.floor(s.X), math.floor(s.Y) }) end end return "[]"')
EKRAN = H + LP + ('local g = pg:FindFirstChild("ClassSelect") if not g then return "{}" end '
                  'local function r(n) local o = g:FindFirstChild(n) if not o or not o.Visible then return false end local a, s = o.AbsolutePosition, o.AbsoluteSize '
                  'return { math.floor(a.X), math.floor(a.Y), math.floor(s.X), math.floor(s.Y) } end '
                  'local koty = {} local f = workspace:FindFirstChild("WyborKlasyLokalne") if f then for _, m in f:GetChildren() do '
                  'table.insert(koty, { m:GetAttribute("RasaPokazu") or "?", m:FindFirstChild("StrojKota") ~= nil, '
                  'm:FindFirstChildWhichIsA("Model") ~= nil, math.floor((m:GetPivot().Position - workspace.CurrentCamera.CFrame.Position).Magnitude * 10) / 10 }) end end '
                  'return H:JSONEncode({ wlaczony = g.Enabled, tytul = g.TitlePlank.Title.Text, karta = r("StatsCard"), rasy = r("RacePanel"), '
                  'lewa = r("ArrowLeft"), prawa = r("ArrowRight"), play = r("PlayButton"), klasa = g.StatsCard.ClassTitle.Text, '
                  'rasa = g.RacePanel.RaceName.Text, napis = g.PlayButton.Label.Text, okno = { g.AbsoluteSize.X, g.AbsoluteSize.Y }, koty = koty })')
# dziennik scenek losowania: start / wynik / koniec, pojawienie się napisu skracania i karty z OK (czas od startu)
DZIENNIK = LP + WID + '''
if _G.SkrotLog then return "juz" end
local d = { n = {} } _G.SkrotLog = d
local ev = game:GetService("ReplicatedStorage"):WaitForChild("ScenkaLosowania", 10)
if not ev then return "brak zdarzenia" end
ev.Event:Connect(function(co, rodzaj)
	if co == "start" then d.t0 = os.clock() d.biez = { rodzaj = rodzaj } table.insert(d.n, d.biez) end
	if d.biez and co ~= "start" then d.biez[co] = os.clock() - d.t0 end
end)
game:GetService("RunService").Heartbeat:Connect(function()
	local b = d.biez if not b or b.karta then return end
	for _, n in { "OknoKuzni", "OknoEnchantera", "SakwaEkran" } do local g = pg:FindFirstChild(n)
		if g then for _, o in g:GetDescendants() do
			if not b.skip and (o.Name == "Skrot" or o.Name == "Skip") and o:IsA("GuiButton") and wid(o) then b.skip = os.clock() - d.t0 end
			if o:IsA("TextLabel") and (o.Text == "OK" or o.Text == "CONTINUE") and o.Parent:IsA("GuiButton") and wid(o.Parent) then b.karta = os.clock() - d.t0 end
		end end
	end
end)
return "ok"'''


def main():
    argv = sys.argv[1:]
    if not argv or argv[0].startswith("--"):
        sys.exit(__doc__)
    wyj = os.path.abspath(argv[0])
    if os.path.commonpath([wyj, REPO]) == REPO:
        sys.exit("Folder wyników leży w repozytorium — podaj folder poza repo")
    studio = argv[argv.index("--studio") + 1] if "--studio" in argv else None
    os.makedirs(wyj, exist_ok=True)
    from cel_studio import wybierz_studio  # noqa: E402
    from studio_mcp import StudioError, StudioMCP  # noqa: E402
    lista, wyniki, maski = [], {}, []

    def maskuj(t):
        for m in maski:
            t = t.replace(m, "<konto>") if m else t
        return t

    def zapisz(k, v):
        wyniki[k] = v
        with open(os.path.join(wyj, "wyniki.json"), "w", encoding="utf-8") as f:
            f.write(maskuj(json.dumps(wyniki, ensure_ascii=False, indent=1)))

    def punkt(kod, ok, opis):
        lista.append("%s %-4s %s" % (kod, "OK" if ok else "BŁĄD", maskuj(opis)))
        print(lista[-1], flush=True)
        with open(os.path.join(wyj, "lista.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(lista) + "\n")

    with StudioMCP(timeout=180) as s:
        sid = wybierz_studio(s, studio)

        def call(n, a=None, timeout=None):
            d = dict(a or {})
            d["studio_id"] = sid
            return s.call(n, d, timeout=timeout)

        def luau(kod, dm="Client"):
            r = call("execute_luau", {"code": kod, "datamodel_type": dm}, timeout=120)
            if r["is_error"]:
                raise StudioError(r["text"][:600])
            return (r["text"] or "").strip()

        def js(kod, dm="Client"):
            try:
                v = json.loads(luau(kod, dm))
                return json.loads(v) if isinstance(v, str) else v
            except ValueError:
                return {}

        def czekaj(f, limit, krok=0.3):
            t0 = time.time()
            while time.time() - t0 < limit:
                try:
                    w = f()
                    if w:
                        return w
                except StudioError:
                    pass
                time.sleep(krok)
            return None

        def zrzut(nazwa):
            try:
                from PIL import Image
                r = call("screen_capture", {"capture_id": nazwa}, timeout=60)
                if r["is_error"] or not r.get("images"):
                    print("  zrzut %s: %s" % (nazwa, (r.get("text") or "brak obrazu")[:120]), flush=True)
                    return
                Image.open(io.BytesIO(r["images"][0])).convert("RGB").save(os.path.join(wyj, nazwa + ".jpg"), quality=90)
            except Exception as e:  # noqa: BLE001
                print("  zrzut %s: %s" % (nazwa, e), flush=True)

        def klik(x, y):
            call("user_mouse_input", {"datamodel_type": "Client", "actions": [
                {"action": "moveTo", "x": int(x), "y": int(y)}, {"action": "wait", "wait_time_ms": 80},
                {"action": "mouseButtonClick", "mouse_button": "left"}]})

        def klawisz(k):
            call("user_keyboard_input", {"datamodel_type": "Client", "actions": [{"action": "keyPress", "key_code": k}]})

        przes = {"x": 0, "y": 0}  # różnica między punktem kliknięcia a pozycją w grze (pasek Robloxa, margines wycięcia telefonu)

        def zmierz(x, y):
            """Kliknięcie w neutralne miejsce: gra zapisuje, gdzie je dostała."""
            luau('_G.ProbaKlik = nil if not _G.ProbaKlikLog then _G.ProbaKlikLog = true game:GetService("UserInputService").InputBegan:Connect(function(i) '
                 'local t = i.UserInputType.Name if t == "Touch" or t == "MouseButton1" then _G.ProbaKlik = { i.Position.X, i.Position.Y } end end) end return "ok"')
            klik(x, y)
            t = czekaj(lambda: js(H + 'return H:JSONEncode(_G.ProbaKlik or {})') or None, 3, 0.2) or []
            if len(t) == 2:
                przes.update(x=round(x - t[0]), y=round(y - t[1]))
            print("  przesunięcie kliknięć:", przes, flush=True)

        def nacisnij(gui, nazwa, sprawdz, czas=2.5):
            """Kliknięcie w środek elementu; gdy nic się nie stało — jeszcze raz."""
            m = js(MIEJSCE % (gui, nazwa))
            if len(m) != 4:
                return False
            for _ in range(2):
                klik(m[0] + przes["x"], m[1] + przes["y"])
                if sprawdz is None or czekaj(sprawdz, czas, 0.2):
                    return True
            return False

        if "Current Studio Mode: Edit" not in call("get_studio_state")["text"]:
            sys.exit("Studio nie jest w trybie Edit — nie zaczynam (może to czyjś Play)")
        urz = argv[argv.index("--urzadzenie") + 1] if "--urzadzenie" in argv else None
        if urz:
            print("  telefon:", luau(('local svc = game:GetService("StudioDeviceSimulatorService") svc:SetDeviceAsync("%s") task.wait(0.3) '
                                      'svc:SetOrientationAsync(Enum.ScreenOrientation.LandscapeLeft) task.wait(0.4) '
                                      'return tostring(svc:GetDeviceAsync()) .. " " .. tostring(workspace.CurrentCamera.ViewportSize)') % urz, "Edit"), flush=True)
        luau(PK + 'game:GetService("ChangeHistoryService"):SetWaypoint("Start gry: przed próbą") P:SetAttribute("PoradnikWProbie", true) return "ok"', "Edit")
        call("start_stop_play", {"is_start": True})
        try:
            czekaj(lambda: luau('local p = game:GetService("Players").LocalPlayer return tostring(p ~= nil and p.Character ~= nil)') == "true", 60)
            maski.append(luau('return game:GetService("Players"):GetPlayers()[1].Name', "Server").strip('"'))
            maski.append(luau('return tostring(game:GetService("Players"):GetPlayers()[1].UserId)', "Server").strip('"'))
            luau(KOD["etapy_log"])
            # ---------------------------------------------------------- ekran wyboru
            e = czekaj(lambda: (lambda w: w if w.get("wlaczony") else None)(js(EKRAN)), 90) or {}
            time.sleep(1.8)
            e = js(EKRAN)
            zapisz("ekran", e)
            zrzut("s01_ekran")
            zmierz(int((e.get("okno") or [1200, 700])[0] / 2), 90 if not urz else 45)  # tabliczka z tytułem

            def zachodza(a, b):
                return bool(a and b and a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3])
            pary = [(x, y) for x, y in (("karta", "lewa"), ("rasy", "prawa"), ("karta", "play"), ("rasy", "play")) if zachodza(e.get(x), e.get(y))]
            punkt("S01", e.get("tytul") == "CHOOSE YOUR HERO" and bool(e.get("karta") and e.get("rasy") and e.get("lewa")) and not pary
                  and e.get("napis") == "PLAY", "tytuł „%s”, klasa %s, rasa %s, przycisk %s, zachodzą na siebie: %s" % (
                      e.get("tytul"), e.get("klasa"), e.get("rasa"), e.get("napis"), pary or "nic"))
            r_ok = nacisnij("ClassSelect", "RaceElf", lambda: js(EKRAN).get("rasa") != e.get("rasa"))
            time.sleep(1.0)
            zrzut("s02_elf")
            k_ok = nacisnij("ClassSelect", "ArrowRight", lambda: js(EKRAN).get("klasa") != e.get("klasa"))
            time.sleep(1.2)
            e2 = js(EKRAN)
            zapisz("ekran_po", e2)
            zrzut("s02_elf_inna_klasa")
            koty = e2.get("koty") or []
            punkt("S02", r_ok and k_ok and len(koty) == 3 and all(k[0] == "Elf" and k[1] for k in koty),
                  "rasa → %s, klasa → %s, koty (rasa, strój): %s" % (e2.get("rasa"), e2.get("klasa"), [(k[0], k[1]) for k in koty]))
            t0 = time.time()
            nacisnij("ClassSelect", "PlayButton", lambda: js(KOD["wybor_stan"]).get("kamera") == "Custom", 5)
            st = czekaj(lambda: (lambda w: w if w.get("klasa") and w.get("rasa") and w.get("kamera") == "Custom" else None)(js(KOD["wybor_stan"])), 6) \
                or js(KOD["wybor_stan"])
            punkt("S03", st.get("rasa") == "Elf" and bool(st.get("klasa")) and not st.get("ekran") and st.get("kamera") == "Custom",
                  "po jednym PLAY: klasa %s, rasa %s, ekran %s, kamera %s (%.1f s z obsługą próby)" % (
                      st.get("klasa"), st.get("rasa"), st.get("ekran"), st.get("kamera"), time.time() - t0))
            # ---------------------------------------------------------- król
            sk = czekaj(lambda: (lambda t: t if t.startswith("krol:") else None)(luau(KOD["skok_klienta"]).strip('"')), 30) or "brak"
            time.sleep(1.2)
            zrzut("s04_przy_krolu")
            sama = bool(czekaj(lambda: luau(KOD["etapy_czytaj"]).strip('"') or None, 4))
            kr = js(KOD["krol"])
            m = kr.get("miejsce") or [0, 0, 0]
            m = [m.get("X", 0), m.get("Y", 0), m.get("Z", 0)] if isinstance(m, dict) else m
            p = js(KOD["poz"], "Server")
            o = math.hypot(p[0] - m[0], p[2] - m[2]) if len(p) == 3 else 999
            punkt("S04", sk == "krol:ok" and 12 < o < 20 and not sama,
                  "przeniesienie %s, %.1f st od króla, scenka ruszyła sama: %s" % (sk, o, sama))
            # gracz robi kilka kroków do króla (MoveTo jak dotknięcie gałki)
            luau(GR + 'gracz.Character:FindFirstChildOfClass("Humanoid"):MoveTo(Vector3.new(%f, %f, %f)) return "ok"' % (m[0], m[1], m[2]), "Server")
            pr = czekaj(lambda: (lambda w: w if w.get("widac") else None)(
                js(H + 'return H:JSONEncode(workspace.BramaKlodka.Sygnaly.SterowanieKlienta:Invoke("krolPrzycisk") or {})')), 15, 0.2) or {}
            zrzut("s05_skip_krola")
            t0 = time.time()
            luau('return tostring(workspace.BramaKlodka.Sygnaly.SterowanieKlienta:Invoke("krolPomin"))')
            sv = czekaj(lambda: (lambda w: w if w.get("krok") == "slime" and w.get("otwarta") else None)(js(KOD["serwer"], "Server")), 15) or js(KOD["serwer"], "Server")
            punkt("S05", bool(pr.get("widac")) and sv.get("krok") == "slime" and bool(sv.get("otwarta")),
                  "SKIP przy pierwszym oglądaniu: %s; po nim krok %s, brama otwarta %s (%.1f s)" % (
                      bool(pr.get("widac")), sv.get("krok"), sv.get("otwarta"), time.time() - t0))
            time.sleep(2)
            zrzut("s05_po_skip")
            if "--tylko-start" in argv:
                return
            # ---------------------------------------------------------- kuźnia, mag, sakwa (poradnik zdjęty haczykiem)
            js(KOD["proby_serwer"] % "pomin", "Server")
            time.sleep(1.5)
            print("  dziennik:", luau(DZIENNIK), flush=True)
            luau(H + GR + '''local S = workspace.StanGracza.Sygnaly.SterowanieSerwera
S:Invoke("przyznaj", gracz, { zloto = 5000, doswiadczenie = 1000000 })
local K = workspace.Kuznia.Sygnaly.SterowanieSerwera
K:Invoke("daj_skladniki", gracz, { kula_slime = 12, mech_trolla = 12 }) K:Invoke("daj_tokeny", gracz, "las", 3)
local E = workspace.KowalProba.Kuznia.E gracz.Character:PivotTo(CFrame.new(E.Position + Vector3.new(0, 3, 5))) return "ok"''', "Server")
            time.sleep(2.5)

            def log_scenek():
                return js(H + 'return H:JSONEncode(_G.SkrotLog and _G.SkrotLog.n or {})')

            def zamknij_karte():
                ok = js(KOD["ok"])
                if isinstance(ok, list) and len(ok) == 2:
                    for _ in range(2):
                        klik(ok[0] + przes["x"], ok[1] + przes["y"])
                        if czekaj(lambda: not js(KOD["ok"]), 1.5, 0.2):
                            break

            def scenka(okno, przyciski, skrot, nazwa):
                """Otwiera scenkę przyciskiem okna, po ok. 1 s skraca (skrot()) i czeka na kartę. → wpis dziennika."""
                ile = len(log_scenek())
                for g, n, razy in przyciski:
                    for _ in range(razy):
                        nacisnij(g, n, None)
                        time.sleep(0.25)
                if not czekaj(lambda: len(log_scenek()) > ile, 5, 0.1):
                    print("  %s: scenka nie ruszyła" % nazwa, flush=True)
                    zrzut(nazwa + "_nie_ruszyla")
                    return {}
                time.sleep(0.9)
                zrzut(nazwa + "_scenka")
                if skrot:
                    skrot()
                w = czekaj(lambda: (lambda n: n if n.get("karta") else None)(log_scenek()[-1]), 20, 0.2) or log_scenek()[-1]
                time.sleep(0.8)
                zrzut(nazwa + "_karta")
                zamknij_karte()
                time.sleep(1.0)
                return w
            srodek = [int(v / 2) for v in (e.get("okno") or [1200, 700])]
            luau(LP + 'lp:SetAttribute("PoradnikTrwa", true) return "ok"')  # tylko u klienta: jak pierwszy raz w poradniku
            luau(KOD["hud"] % "Forge")
            time.sleep(1.5)
            zrzut("s06_okno")
            kafel = luau(LP + 'local l = pg.OknoKuzni:FindFirstChild("Lup", true) for _, d in l:GetChildren() do if d:IsA("GuiButton") then '
                              'd.Name = "ProbaKafel" return "ok" end end return "brak"').strip('"')
            FORGE = [("OknoKuzni", "ProbaKafel", 4), ("OknoKuzni", "Forge", 1)]
            a = scenka("OknoKuzni", FORGE, None, "s06_pierwsza")
            luau(LP + 'local l = pg.OknoKuzni:FindFirstChild("Lup", true) for _, d in l:GetChildren() do if d:IsA("GuiButton") then d.Name = "ProbaKafel" break end end return "ok"')
            b = scenka("OknoKuzni", FORGE, lambda: klik(*srodek), "s06_druga")
            zapisz("kuznia", {"kafel": kafel, "pierwsza": a, "druga": b})
            punkt("S06", bool(a.get("karta")) and not a.get("skip") and bool(b.get("skip") and b.get("karta")) and b["karta"] < a["karta"] - 1.5,
                  "pierwsza: karta po %s s, skracanie %s; druga: napis po %s s, karta po %s s" % (
                      a.get("karta") and round(a["karta"], 1), bool(a.get("skip")), b.get("skip") and round(b["skip"], 1), b.get("karta") and round(b["karta"], 1)))
            luau(LP + 'lp:SetAttribute("PoradnikTrwa", nil) for _, n in { "OknoKuzni" } do local g = pg:FindFirstChild(n) if g then g.Enabled = false end end return "ok"')
            luau(GR + 'local P = workspace.MiasteczkoBazar.SklepMagiczny._Interakcja["Punkt E sklep_magiczny"] '
                      'gracz.Character:PivotTo(CFrame.new(P.Position + Vector3.new(0, 3, 0))) return "ok"', "Server")
            time.sleep(2.5)
            luau(KOD["hud"] % "Enchanter")
            time.sleep(1.8)
            zrzut("s07_okno")
            luau(LP + 'local l = pg.OknoEnchantera:FindFirstChild("Przedmioty", true) for _, d in l:GetChildren() do if d:IsA("GuiButton") then '
                      'd.Name = "ProbaBron" break end end return "ok"')  # broń na stół, dopiero potem ENCHANT
            c = scenka("OknoEnchantera", [("OknoEnchantera", "ProbaBron", 1), ("OknoEnchantera", "Enchant", 1)], lambda: klawisz("Space"), "s07")
            zapisz("zaklinanie", c)
            punkt("S07", bool(c.get("skip") and c.get("karta")) and c["karta"] < 4.2, "napis po %s s, karta po %s s" % (
                c.get("skip") and round(c["skip"], 1), c.get("karta") and round(c["karta"], 1)))
            luau('game:GetService("ReplicatedStorage").OknoMiejsca:Fire("bizuteria") return "ok"')
            time.sleep(1.8)
            d = scenka("OknoEnchantera", [("OknoEnchantera", "X1", 1)],
                       lambda: nacisnij("SakwaEkran", "Skip", lambda: len(js(MIEJSCE % ("SakwaEkran", "Skip"))) != 4, 0.6), "s08")
            zapisz("sakwa", d)
            punkt("S08", bool(d.get("skip") and d.get("karta")) and d["karta"] < 5.5, "SKIP po %s s, karta po %s s" % (
                d.get("skip") and round(d["skip"], 1), d.get("karta") and round(d["karta"], 1)))
            zapisz("dziennik", log_scenek())
        finally:
            try:
                kons = call("get_console_output")["text"] or ""
                NASZE = ("ClassSelect", "OknaLosowania", "OknoKuzni", "OknoEnchantera", "ScenkaSakwy", "StronaBizuterii", "KrolBramy",
                         "KlientBramy", "Poradnik", "KinoLosowania", "KlientScenekKuzni")
                zle = [w for w in kons.splitlines() if any(n in w for n in NASZE) and any(x in w.lower() for x in ("error", "attempt", "stack", "expected"))]
                punkt("S09", not zle, "konsola: %d wpisów z błędem %s" % (len(zle), zle[:3]))
                with open(os.path.join(wyj, "konsola.txt"), "w", encoding="utf-8") as f:
                    f.write(maskuj(kons))
            finally:
                call("start_stop_play", {"is_start": False})
                time.sleep(2)
                try:
                    luau(PK + 'P:SetAttribute("PoradnikWProbie", nil) return "ok"', "Edit")
                    if urz:
                        luau('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return "ok"', "Edit")
                except StudioError as x:
                    print("  uwaga: nie zdjąłem PoradnikWProbie: %s" % x, flush=True)


if __name__ == "__main__":
    main()
