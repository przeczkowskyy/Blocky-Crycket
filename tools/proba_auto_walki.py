#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba auto-walki w Play (D-287, 16.12.2026, agent Karola; D-291 tego samego dnia) — seria tylko z AUTO PASS,
warunki stopu, Strażnik, 5 własnych wygranych, tempo ×1–×4 z drzewka, pomijanie tylko z SKIP PASS, limit 99 sztuk.

    python -B tools/proba_auto_walki.py <folder wyników POZA repo> [--studio <id>] [--bez-filmu]
    python -B tools/proba_auto_walki.py <folder wyników POZA repo> --telefon [samsung_galaxy_a06]   (sam telefon)

Play przez tools/studio_mcp.py (znacznik próby D-110: świeży gracz w pamięci, prawdziwy zapis nietknięty). Studio musi
być w trybie Edit (cudzy Play — STOP). Przepustki AUTO PASS i SKIP PASS nie mają jeszcze Game Passa (D-288), więc
próba ustawia ich atrybuty (AutoPass, SkipPass) na serwerze. Gracz wybiera klasę, potem:
  A01 gotowość: ReplicatedStorage/AutoWalkaZdalna, ServerStorage/AutoWalka/Sprawdz; świeży gracz: seria wyłączona,
      AutoDostepna brak (zablokowana); przycisk AUTO w mieście schowany
  A02 zablokowana: „start” → odmowa „zablokowana”
  A03 drzewko (D-291): węzła AUTO FIGHT nie ma (kupno nic nie daje, AutoDostepna dalej brak także po Strażniku);
      SPEED ×3 przed ×2 nie do kupienia; ×2 przed Strażnikiem Bagna nie do kupienia (D-292), po nim kupiony za
      60 Diamentów → ST_BattleSpeed = 1
  A04 las: przeniesienie do Lasu — przycisk AUTO z kłódką, stuknięcie → dymek o AUTO PASS (zrzut a1); potem próba
      ustawia AutoPass → AutoDostepna = 0, kłódki nie ma
  A05 (od 19.12, D-303) bez warunku własnych wygranych: serwer publikuje AutoWymagane = 0 (do 18.12: odmowa
      „auto_nowy_gatunek” przy walce auto z gatunkiem bez 5 własnych wygranych)
  A06 (od 19.12) start serii i stop na prośbę gracza: AutoWalka false, powód „gracz” (do 18.12: seria bez gatunków
      stawała sama z powodem „nowe_gatunki”)
  A07 licznik wygranych: jedna prawdziwa walka (E przez haczyk) + 4 sygnały WynikWalki → AutoGatunki = lesny_slime
      (od 19.12 przy progu 0 serwer nie liczy wygranych — wystarczy AutoWymagane = 0);
      w tej walce: pasek tempa ×1 ×2 (bez ×3 ×4), przycisku SKIP nie ma, „czy” → „brak_przepustki”; po SkipPass
      „czy” nie odmawia już z braku przepustki (zrzut a2)
  A08 seria (bez limitu, ×4 po kupnie SPEED ×3 i ×4), start STUKNIĘCIEM przycisku AUTO: postać sama podchodzi, walki
      grają się do końca; pasek tempa ×1–×4, tempo walki 4; w trakcie pominięcie odrzucone („auto”), napis „AUTO n/∞”;
      po 3 walkach stop stuknięciem (powód „gracz”) (klatki filmu)
  A09 Strażnik: walka z flagą auto ze Strażnikiem → odmowa „auto_straznik” (bez względu na serię)
  A10 przegrana kończy serię („przegrana”; wynik walki podany sygnałem WynikWalki z auto = true)
  A11 pełny plecak: składniki wszystkich gatunków Lasu do limitu kuźni (99; od D-303 sam slime nie wystarcza — seria
      bije wtedy inne gatunki) → AutoPelne z lesny_slime, seria staje z powodem „pelny_plecak”
  A12 pełny plecak w zwykłej walce: wygrana ze slime przy 99 sztukach → PlecakPelny, karta wyniku „BAG FULL”, sztuk
      dalej 99 (zrzut a3)
  A13 konsola bez błędów auto-walki, drzewka, przepustek i pakietów walki
Telefon (--telefon): Device Simulator przed Play; przycisk AUTO w Lesie i pasek tempa ×1–×4 w walce — zrzuty t1, t2 i
geometria (na ekranie, cel dotyku). Film: klatki z A08 → film_serii.mp4 (ffmpeg). Nazwy kont w wynikach są maskowane.
"""
import io
import json
import os
import subprocess
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(TU)
for _s in (os.path.join(REPO, "swiat", "test_walki_roblox"), TU):
    if _s not in sys.path:
        sys.path.insert(0, _s)

H = 'local H = game:GetService("HttpService") '
GR = 'local g = game:GetService("Players"):GetPlayers()[1] '
LP = 'local lp = game:GetService("Players").LocalPlayer '
KP = 'local k = workspace:FindFirstChild("LasPasGra") '
ATR = ("AutoWalka", "AutoLicznik", "AutoLimit", "AutoPowod", "AutoDostepna", "AutoGatunki", "AutoPelne", "ST_AutoFight",
       "AutoWymagane", "PokonalStraznikaLasu", "AutoPass", "SkipPass", "ST_BattleSpeed", "PlecakPelny")
KOD = {
    "wybor_stan": (H + LP + 'local g = lp.PlayerGui:FindFirstChild("ClassSelect") '
                   'return H:JSONEncode({ ekran = g ~= nil and g.Enabled, klasa = lp:GetAttribute("Class") or false, '
                   'rasa = lp:GetAttribute("Race") or false, kamera = workspace.CurrentCamera.CameraType.Name })'),
    "wybor": ('local RS = game:GetService("ReplicatedStorage") RS:WaitForChild("ChooseClass"):FireServer("Warrior") '
              'task.wait(0.8) RS:WaitForChild("ChooseRace"):FireServer("Elf") task.wait(0.8) ' + LP +
              'local s = lp.PlayerGui:FindFirstChild("ClassSelect") if s then s.Enabled = false end '
              'local hud = lp.PlayerGui:FindFirstChild("HUD") if hud then hud.Enabled = true end return tostring(lp:GetAttribute("Class"))'),
    "ukryj": ('local SG = game:GetService("StarterGui") pcall(function() SG:SetCoreGuiEnabled(Enum.CoreGuiType.PlayerList, false) '
              'SG:SetCoreGuiEnabled(Enum.CoreGuiType.Chat, false) end) return "ok"'),
    "obiekty": (H + 'return H:JSONEncode({ zdalna = game.ReplicatedStorage:FindFirstChild("AutoWalkaZdalna") ~= nil, '
                'sprawdz = game.ServerStorage:FindFirstChild("AutoWalka") ~= nil and game.ServerStorage.AutoWalka:FindFirstChild("Sprawdz") ~= nil })'),
    "atrybuty": H + GR + 'local w = {} for _, a in { %s } do w[a] = g:GetAttribute(a) end return H:JSONEncode(w)' % ", ".join('"%s"' % a for a in ATR),
    # przycisk AUTO u klienta: widoczność, napis, środek na ekranie
    # 19.12.2026: w walce przycisk siedzi w oknie walki (D-292, MiejsceAuto) — wWalce = true, środek liczony tak samo
    "przycisk": (H + LP + 'local g = lp.PlayerGui:FindFirstChild("AutoWalka") local p = g and g:FindFirstChild("Przycisk") local wWalce = false '
                 'if g and not p then local sc = lp.PlayerGui:FindFirstChild("TestWalki2Cutscenka") local m = sc and sc:FindFirstChild("MiejsceAuto", true) '
                 'p = m and m:FindFirstChild("Przycisk") wWalce = p ~= nil end '
                 'local t = p and p:FindFirstChild("Tekst", true) local k = p and p:FindFirstChild("Klodka") '
                 'local w = { jest = g ~= nil, widac = g ~= nil and g.Enabled, napis = t and t.Text, klodka = k and k.Visible, wWalce = wWalce, '
                 'kraina = lp:GetAttribute("AutoKraina_LasPasGra") } '
                 'local d = g and g:FindFirstChild("Dymek", true) if d then w.dymek = d.Visible and d.Tekst.Text or false end '
                 'if p then local a, s = p.AbsolutePosition, p.AbsoluteSize w.srodek = { math.floor(a.X + s.X / 2), math.floor(a.Y + s.Y / 2) } '
                 'w.bok = s.X end return H:JSONEncode(w)'),
    "zdalna": H + 'local w = game.ReplicatedStorage.AutoWalkaZdalna:InvokeServer("%s", %s) return H:JSONEncode(w)',
    # co leży na wierzchu w punkcie (pierwsze 5 obiektów GUI) — czy przycisk AUTO w oknie walki da się stuknąć
    "nad": (H + LP + 'local o = lp.PlayerGui:GetGuiObjectsAtPosition(%d, %d) local w = {} for i = 1, math.min(#o, 5) do '
            'local n = o[i]:GetFullName() local a = string.find(n, "PlayerGui", 1, true) '
            'table.insert(w, if a then string.sub(n, a + 10) else n) end return H:JSONEncode(w)'),
    "kup": 'game.ReplicatedStorage.SkillTreeBuy:FireServer("%s") return "ok"',
    "drzewko": H + GR + ('return H:JSONEncode({ drzewko = g:GetAttribute("SkillTree"), st = g:GetAttribute("ST_AutoFight"), '
                         'tempo = g:GetAttribute("ST_BattleSpeed"), gemy = g:GetAttribute("Gems") })'),
    "ustaw": GR + 'g:SetAttribute("%s", %s) return "ok"',
    "do_lasu": (GR + 'g:SetAttribute("WidzialPrzelotLasu", true) local f = workspace.LasPasGra.Sygnaly.PrzeniesDoLasu '
                'local r = f:Invoke(g, { punkt = "las", przelotPo = 0 }) return tostring(type(r) == "table" and r.ok == true)'),
    "kamera": LP + 'return workspace.CurrentCamera.CameraType.Name',
    "test_bohater": KP + 'k:SetAttribute("TestBohater", true) return "ok"',
    "bohater": KP + 'return tostring(k.Sygnaly.SterowanieKlienta:Invoke("bohater", "wojownik", "%s"))',
    # najbliższy wolny potwór gatunku (albo Strażnik) i przestawienie postaci obok niego (serwer)
    "obok": (H + GR + KP + 'local hrp = g.Character.HumanoidRootPart local naj, d = nil, 1e9 '
             'for _, c in k.Stan:GetChildren() do local p = c:GetAttribute("Pozycja") '
             'local pasuje = if "%s" == "straznik" then c:GetAttribute("Straznik") == true else c:GetAttribute("Gatunek") == "%s" '
             'if pasuje and p and c:GetAttribute("Stan") ~= "zajety" and (p - hrp.Position).Magnitude < d then naj, d = c, (p - hrp.Position).Magnitude end end '
             'if not naj then return H:JSONEncode({ id = false }) end local p = naj:GetAttribute("Pozycja") '
             'g.Character:PivotTo(CFrame.new(p + Vector3.new(%s, 3, 0))) return H:JSONEncode({ id = naj.Name, d = d })'),
    "walcz": KP + 'k:SetAttribute("OstatniaOdmowa", nil) return tostring(k.Sygnaly.SterowanieKlienta:Invoke("%s", "%s"))',
    "odmowa": KP + 'return tostring(k:GetAttribute("OstatniaOdmowa"))',
    "stan_klienta": H + KP + 'local s = k.Sygnaly.SterowanieKlienta:Invoke("stan") return H:JSONEncode({ walka = s.walka, autoCel = s.autoCel, autoKraina = s.autoKraina })',
    "wynik": (GR + 'workspace.LasPasGra.Sygnaly.WynikWalki:Fire(g, { id = "proba_auto", strefa = "proba", gatunek = "%s", '
              'straznik = false, rzadki = false, wynik = "%s", poziom = 1, koniec = os.clock() + 1, auto = %s }) return "ok"'),
    "pominiecie": H + 'local f = workspace.TestWalki2.Zdalne.PominiecieWalki2 local w = f:InvokeServer("czy", "LasPasGra") return H:JSONEncode(w)',
    # składnik slime do limitu kuźni (99) haczykiem serwera kuźni (zapis i pamięć kuźni razem; najwyżej 64 na raz)
    # 19.12.2026 (D-303): bez progu własnych wygranych celem serii jest każdy gatunek w zasięgu — „pełny plecak” kończy serię
    # dopiero wtedy, gdy pełne są składniki wszystkich gatunków Lasu (sam slime: seria bije wilki i muchomory)
    "skladnik": (H + GR + KP + 'local D = require(workspace.Kuznia.Moduly.DaneKuzni) local f = workspace.Kuznia.Sygnaly.SterowanieSerwera '
                 'local ile, gat = {}, {} for _, c in k.Stan:GetChildren() do local x = c:GetAttribute("Gatunek") '
                 'if type(x) == "string" and c:GetAttribute("Straznik") ~= true and D.gatunki[x] and not gat[x] then gat[x] = true ile[D.gatunki[x]] = 64 end end '
                 'local id = D.gatunki.lesny_slime local w = f:Invoke("daj_skladniki", g, ile) w = f:Invoke("daj_skladniki", g, ile) '
                 'local lista = {} for x in gat do table.insert(lista, x) end table.sort(lista) '
                 'return H:JSONEncode({ zapis = type(w) == "table" and w.ok, sztuk = type(w) == "table" and w.skladniki and w.skladniki[id], '
                 'maks = D.skladnikMaks, gatunki = table.concat(lista, ",") })'),
    "serwer_walk": KP + 'return tostring(k:GetAttribute("SerwerLicznikWalk"))',
    "faza": H + 'local s = workspace.TestWalki2.Sygnaly.Sterowanie:Invoke("stan") return H:JSONEncode({ faza = type(s) == "table" and s.faza or false })',
    "zamknij": 'workspace.TestWalki2.Sygnaly.Sterowanie:Invoke("zamknij") return "ok"',
    "tempo": 'workspace.TestWalki2.Sygnaly.Sterowanie:Invoke("tempo", %d) return "ok"',
    # D-291: okno walki — widoczne pigułki tempa, przycisk SKIP, tempo sesji; kafel składnika na karcie wyniku
    "okno_walki": (H + LP + 'local g = lp.PlayerGui:FindFirstChild("TestWalki2Cutscenka") local w = { jest = g ~= nil and g.Enabled } '
                   'local function wid(o) while o and not o:IsA("LayerCollector") do if o:IsA("GuiObject") and not o.Visible then return false end o = o.Parent end return o ~= nil and o.Enabled end '
                   'if g then local t = g:FindFirstChild("Tempo", true) w.pasek = t ~= nil and wid(t) w.tempa = {} '
                   'if t then for n = 1, 4 do local b = t:FindFirstChild("Tempo" .. n) if b and wid(b) then table.insert(w.tempa, n) '
                   'local a, r = b.AbsolutePosition, b.AbsoluteSize w["t" .. n] = { math.floor(a.X), math.floor(a.Y), math.floor(r.X), math.floor(r.Y) } end end end '
                   'local p = g:FindFirstChild("Pomin", true) w.skip = p ~= nil and wid(p) '
                   'local k = g:FindFirstChild("Kafel_skladnik", true) if k then local pd = k:FindFirstChild("Podpis") '
                   'w.kafel = { widac = wid(k), podpis = pd and pd.Text, pelny = k:GetAttribute("PlecakPelny"), wartosc = k:GetAttribute("Wartosc") } end end '
                   'local s = workspace.TestWalki2.Sygnaly.Sterowanie:Invoke("stan") if type(s) == "table" then w.tempo = s.tempo w.faza = s.faza '
                   'w.powod = s.powodPominiecia end local v = workspace.CurrentCamera.ViewportSize w.ekran = { math.floor(v.X), math.floor(v.Y) } '
                   'return H:JSONEncode(w)'),
    "sztuk_slime": (H + GR + 'local D = require(workspace.Kuznia.Moduly.DaneKuzni) '
                    'local w = workspace.Kuznia.Sygnaly.SterowanieSerwera:Invoke("stan", g) '
                    'return H:JSONEncode({ sztuk = type(w) == "table" and w.dane and w.dane.skladniki[D.gatunki.lesny_slime] or 0 })'),
}


def main():
    argv = sys.argv[1:]
    if not argv or argv[0].startswith("--"):
        sys.exit(__doc__)
    for st in (sys.stdout, sys.stderr):
        if hasattr(st, "reconfigure"):
            st.reconfigure(encoding="utf-8", errors="replace")
    wyj = os.path.abspath(argv[0])
    if os.path.normcase(wyj).startswith(os.path.normcase(REPO)):
        sys.exit("Folder wyników leży w repozytorium — podaj folder poza repo")
    studio = argv[argv.index("--studio") + 1] if "--studio" in argv else None
    film = "--bez-filmu" not in argv
    telefon = None
    if "--telefon" in argv:
        i = argv.index("--telefon")
        telefon = argv[i + 1] if i + 1 < len(argv) and not argv[i + 1].startswith("--") else "samsung_galaxy_a06"
        film = False
    os.makedirs(wyj, exist_ok=True)
    kl_dir = os.path.join(wyj, "klatki")
    os.makedirs(kl_dir, exist_ok=True)
    from cel_studio import wybierz_studio  # noqa: E402
    from studio_mcp import StudioMCP, StudioError  # noqa: E402

    WYNIKI, LISTA, maski = {}, [], []

    def maskuj(t):
        t = json.dumps(t, ensure_ascii=False) if not isinstance(t, str) else t
        for m in maski:
            if m:
                t = t.replace(m, "<konto>")
        return t

    def zapisz(k, v):
        WYNIKI[k] = v
        with open(os.path.join(wyj, "wyniki.json"), "w", encoding="utf-8") as f:
            f.write(maskuj(WYNIKI))

    def punkt(kod, ok, opis):
        LISTA.append((kod, "OK" if ok else "BŁĄD", maskuj(opis)))
        print(time.strftime("%H:%M:%S"), "%s %s — %s" % (kod, LISTA[-1][1], LISTA[-1][2]), flush=True)
        with open(os.path.join(wyj, "lista.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join("%s %-4s %s" % x for x in LISTA) + "\n")

    with StudioMCP(timeout=180) as s:
        sid = wybierz_studio(s, studio)

        def call(n, a=None, timeout=None):
            d = dict(a or {})
            d["studio_id"] = sid
            return s.call(n, d, timeout=timeout)

        def luau(kod, dm):
            r = call("execute_luau", {"code": kod, "datamodel_type": dm}, timeout=120)
            if r["is_error"]:
                raise StudioError(r["text"][:800])
            return (r["text"] or "").strip()

        def js(kod, dm):
            t = luau(kod, dm)
            try:
                v = json.loads(t)
                return json.loads(v) if isinstance(v, str) else v
            except ValueError:
                return {"surowe": t[:300]}

        def zrzut(nazwa, katalog=None):
            try:
                from PIL import Image
                r = call("screen_capture", {"capture_id": nazwa}, timeout=90)
                if r["is_error"] or not r.get("images"):
                    return None
                cel = os.path.join(katalog or wyj, nazwa + ".jpg")
                Image.open(io.BytesIO(r["images"][0])).convert("RGB").save(cel, quality=86)
                return cel
            except Exception as e:  # noqa: BLE001
                print("zrzut %s: %s" % (nazwa, e))
                return None

        def klik(xy):
            call("user_mouse_input", {"datamodel_type": "Client", "actions": [
                {"action": "moveTo", "x": xy[0], "y": xy[1]}, {"action": "wait", "wait_time_ms": 120},
                {"action": "mouseButtonClick", "mouse_button": "left"}]})

        def czekaj(f, limit, krok=0.5):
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

        def atr():
            return js(KOD["atrybuty"], "Server")

        def zdalna(polecenie, powod=None):
            time.sleep(0.45)  # serwer: najwyżej jedna prośba na 0,4 s
            return js(KOD["zdalna"] % (polecenie, json.dumps(powod) if powod else "nil"), "Client")

        def przycisk():
            return js(KOD["przycisk"], "Client")

        def obok(gatunek, dx=4):
            return js(KOD["obok"] % (gatunek, gatunek, dx), "Server")

        def odmowa_auto(gatunek, dx=4):
            cel = obok(gatunek, dx)
            time.sleep(1.0)
            if not cel.get("id"):
                return cel, "brak potwora"
            # po walce bywa odpoczynek (klient wtedy nie prosi serwera) — ponawiamy do 40 s
            w = None
            for _ in range(8):
                luau(KOD["walcz"] % ("walcz_auto", cel["id"]), "Client")
                w = czekaj(lambda: (lambda o: o if o != "nil" else None)(luau(KOD["odmowa"], "Client")), 5, 0.4)
                if w:
                    break
            return cel, w

        if "Current Studio Mode: Edit" not in call("get_studio_state")["text"]:
            sys.exit("Studio nie jest w trybie Edit — nie zaczynam (może to czyjś Play)")

        def wybierz_klase():
            for _ in range(12):
                w = js(KOD["wybor_stan"], "Client")
                if w.get("klasa") and w.get("rasa") and not w.get("ekran") and w.get("kamera") == "Custom":
                    break
                call("user_keyboard_input", {"datamodel_type": "Client", "actions": [{"action": "keyPress", "key_code": "Return"}]})
                time.sleep(1.6)
            w = js(KOD["wybor_stan"], "Client")
            if not (w.get("klasa") and w.get("rasa")) or w.get("ekran"):
                print("klasa (zdalnie):", luau(KOD["wybor"], "Client"), flush=True)
            print("wybór:", js(KOD["wybor_stan"], "Client"), flush=True)
            luau(KOD["ukryj"], "Client")

        def na_ekranie(r, ekran):
            return bool(r) and bool(ekran) and r[0] >= 0 and r[1] >= 0 and r[0] + r[2] <= ekran[0] and r[1] + r[3] <= ekran[1]

        if telefon:
            # D-291: przycisk AUTO i pasek tempa ×1–×4 na telefonie (Device Simulator; kliknięcia narzędzia nie trafiają
            # w ekran telefonu, więc tylko haczyki i zrzuty)
            print("telefon:", luau(('local svc = game:GetService("StudioDeviceSimulatorService") svc:SetDeviceAsync("%s") task.wait(0.3) '
                                    'svc:SetOrientationAsync(Enum.ScreenOrientation.LandscapeLeft) task.wait(0.4) '
                                    'return tostring(svc:GetDeviceAsync()) .. " " .. tostring(workspace.CurrentCamera.ViewportSize)') % telefon,
                                   "Edit"), flush=True)
            print("Play:", call("start_stop_play", {"is_start": True})["text"][:80], flush=True)
            try:
                czekaj(lambda: "true" == luau(LP + 'return tostring(lp ~= nil and lp.Character ~= nil)', "Client"), 90)
                maski.extend([luau('return game:GetService("Players"):GetPlayers()[1].Name', "Server").strip('"'),
                              luau('return tostring(game:GetService("Players"):GetPlayers()[1].UserId)', "Server").strip('"')])
                wybierz_klase()
                time.sleep(2.0)
                luau(KOD["ustaw"] % ("Gems", "5000"), "Server")
                # D-292: tempa później — ×2 po Strażniku Bagna, ×3 po Strażniku Dżungli, ×4 od poziomu 40
                for atr_, war in (("PokonalStraznikaBagna", "true"), ("PokonalStraznikaDzungli", "true"), ("Level", "40")):
                    luau(KOD["ustaw"] % (atr_, war), "Server")
                time.sleep(1.0)
                for wezel in ("Player_Root", "Player_Speed2", "Player_Speed3", "Player_Speed4"):
                    luau(KOD["kup"] % wezel, "Client")
                    time.sleep(0.7)
                luau(KOD["ustaw"] % ("AutoPass", "true"), "Server")
                print("do lasu:", luau(KOD["do_lasu"], "Server"), flush=True)
                czekaj(lambda: luau(KOD["kamera"], "Client") == "Custom", 40, 1.0)
                time.sleep(2.5)
                luau(KOD["test_bohater"], "Server")
                time.sleep(0.5)
                luau(KOD["bohater"] % "10", "Client")
                p1 = czekaj(lambda: (lambda p: p if p.get("widac") else None)(przycisk()), 15, 0.5) or przycisk()
                ekran = js(KOD["okno_walki"], "Client").get("ekran")
                zrzut("t1_auto_w_lesie_telefon")
                d1 = js(KOD["drzewko"], "Server")
                zapisz("T01", {"przycisk": p1, "ekran": ekran, "drzewko": d1})
                sr = p1.get("srodek") or [-1, -1]
                punkt("T01", p1.get("widac") and not p1.get("klodka") and (p1.get("bok") or 0) >= 44 and bool(ekran)
                      and 0 <= sr[0] <= ekran[0] and 0 <= sr[1] <= ekran[1] and d1.get("tempo") == 3,
                      "telefon %s, ekran %s: AUTO widać %s, napis %s, bok %s px, środek %s; ST_BattleSpeed %s" % (
                          telefon, ekran, p1.get("widac"), p1.get("napis"), p1.get("bok"), sr, d1.get("tempo")))
                cel = obok("lesny_slime")
                time.sleep(1.0)
                o2, p2 = {}, {}
                if cel.get("id"):
                    luau(KOD["walcz"] % ("walcz", cel["id"]), "Client")
                    czekaj(lambda: js(KOD["stan_klienta"], "Client").get("walka") is True, 15, 0.4)
                    czekaj(lambda: js(KOD["okno_walki"], "Client").get("faza") == "odtwarzanie", 20, 0.4)
                    luau(KOD["tempo"] % 4, "Client")
                    time.sleep(1.5)
                    o2 = js(KOD["okno_walki"], "Client")
                    p2 = przycisk()
                    zrzut("t2_tempo_w_walce_telefon")
                    czekaj(lambda: js(KOD["faza"], "Client").get("faza") in ("wynik", "brak", "koniec"), 120, 1.0)
                    time.sleep(1.0)
                    luau(KOD["zamknij"], "Client")
                zapisz("T02", {"okno": o2, "przycisk": p2})
                ek = o2.get("ekran")
                rozm = [o2.get("t%d" % n) for n in (1, 2, 3, 4)]
                punkt("T02", o2.get("tempa") == [1, 2, 3, 4] and o2.get("tempo") == 4
                      and all(na_ekranie(r, ek) and min(r[2], r[3]) >= 30 for r in rozm) and p2.get("widac"),
                      "walka na telefonie: tempa %s, tempo %s, pigułki (x, y, szer, wys) %s, ekran %s; AUTO w walce widać %s, bok %s" % (
                          o2.get("tempa"), o2.get("tempo"), rozm, ek, p2.get("widac"), p2.get("bok")))
            finally:
                print("Stop:", call("start_stop_play", {"is_start": False})["text"][:80], flush=True)
                czekaj(lambda: "Current Studio Mode: Edit" in call("get_studio_state")["text"], 40, 0.5)
                print("telefon off:", luau('local svc = game:GetService("StudioDeviceSimulatorService") '
                                           'pcall(function() svc:StopSimulationAsync() end) return "ok"', "Edit"), flush=True)
            bledy = [x for x in LISTA if x[1] != "OK"]
            print("WYNIK: %d/%d OK" % (len(LISTA) - len(bledy), len(LISTA)))
            sys.exit(1 if bledy else 0)

        print("Play:", call("start_stop_play", {"is_start": True})["text"][:80], flush=True)
        klatki = []
        try:
            czekaj(lambda: "true" == luau(LP + 'return tostring(lp ~= nil and lp.Character ~= nil)', "Client"), 90)
            maski.extend([luau('return game:GetService("Players"):GetPlayers()[1].Name', "Server").strip('"'),
                          luau('return tostring(game:GetService("Players"):GetPlayers()[1].UserId)', "Server").strip('"')])
            wybierz_klase()
            time.sleep(3.0)
            # 19.12.2026: konto w Studio (twórca gry) „posiada” AUTO PASS i SKIP PASS — UserOwnsGamePassAsync zwraca true
            # (src/server/Przepustki), więc A01–A04 i A07 widziały odblokowaną serię; próba zaczyna od gracza bez przepustek
            luau(KOD["ustaw"] % ("AutoPass", "false"), "Server")
            luau(KOD["ustaw"] % ("SkipPass", "false"), "Server")
            time.sleep(1.0)

            # A01 gotowość
            ob = js(KOD["obiekty"], "Server")
            a0 = atr()
            p0 = przycisk()
            zapisz("A01", {"obiekty": ob, "atrybuty": a0, "przycisk": p0})
            punkt("A01", ob.get("zdalna") and ob.get("sprawdz") and a0.get("AutoWalka") is False and a0.get("AutoDostepna") is None
                  and p0.get("jest") and not p0.get("widac"),
                  "zdalna %s, Sprawdz %s; AutoWalka %s, AutoDostepna %s; przycisk jest %s, widać w mieście %s" % (
                      ob.get("zdalna"), ob.get("sprawdz"), a0.get("AutoWalka"), a0.get("AutoDostepna"), p0.get("jest"), p0.get("widac")))

            # A02 zablokowana
            w2 = zdalna("start")
            punkt("A02", w2.get("ok") is False and w2.get("powod") == "zablokowana", "start bez odblokowania → %s" % w2)

            # A03 drzewko (D-291): AUTO FIGHT wypadł, tempo ×2 → ×3 → ×4
            luau(KOD["ustaw"] % ("Gems", "5000"), "Server")
            luau(KOD["ustaw"] % ("PokonalStraznikaLasu", "true"), "Server")
            time.sleep(0.5)
            luau(KOD["kup"] % "Player_Root", "Client")
            time.sleep(0.6)
            luau(KOD["kup"] % "Player_AutoFight", "Client")
            time.sleep(0.6)
            luau(KOD["kup"] % "Player_Speed3", "Client")
            time.sleep(0.8)
            # D-292 (Karol 16.12): ×2 dopiero po Strażniku Bagna — bez niego zakup nic nie daje
            luau(KOD["kup"] % "Player_Speed2", "Client")
            time.sleep(0.8)
            d1 = js(KOD["drzewko"], "Server")
            luau(KOD["ustaw"] % ("PokonalStraznikaBagna", "true"), "Server")
            time.sleep(0.5)
            luau(KOD["kup"] % "Player_Speed2", "Client")
            time.sleep(1.0)
            d2 = js(KOD["drzewko"], "Server")
            a3 = atr()
            zapisz("A03", {"przed": d1, "po": d2, "atrybuty": a3})
            drz1, drz2 = d1.get("drzewko") or "", d2.get("drzewko") or ""
            punkt("A03", "AutoFight" not in drz2 and d2.get("st") is None and a3.get("AutoDostepna") is None
                  and "Player_Speed3" not in drz1 and "Player_Speed2" not in drz1 and d1.get("tempo") is None
                  and "Player_Speed2" in drz2 and d2.get("tempo") == 1 and (d1.get("gemy") or 0) - (d2.get("gemy") or 0) == 60,
                  "AUTO FIGHT w drzewku %s, ST_AutoFight %s, AutoDostepna po Strażniku %s; ×3 przed ×2 kupiony %s; "
                  "×2 przed Strażnikiem Bagna kupiony %s; ×2 kupiony %s, ST_BattleSpeed %s, koszt %s Diamentów" % (
                      "AutoFight" in drz2, d2.get("st"), a3.get("AutoDostepna"), "Player_Speed3" in drz1, "Player_Speed2" in drz1,
                      "Player_Speed2" in drz2,
                      d2.get("tempo"), (d1.get("gemy") or 0) - (d2.get("gemy") or 0)))

            # A04 las: kłódka i dymek o AUTO PASS, potem przepustka (atrybut próby)
            print("do lasu:", luau(KOD["do_lasu"], "Server"), flush=True)
            czekaj(lambda: luau(KOD["kamera"], "Client") == "Custom", 40, 1.0)
            time.sleep(2.5)
            luau(KOD["test_bohater"], "Server")
            time.sleep(0.5)
            print("bohater:", luau(KOD["bohater"] % "10", "Client"), flush=True)
            p4 = czekaj(lambda: (lambda p: p if p.get("widac") else None)(przycisk()), 15, 0.5) or przycisk()
            time.sleep(1.2)  # 23.12.2026: przycisk po wejściu do krainy odsuwa się jeszcze od zębatki opcji
            p4 = przycisk()
            if p4.get("srodek"):
                klik(p4["srodek"])
            p4b = czekaj(lambda: (lambda p: p if p.get("dymek") else None)(przycisk()), 4, 0.25) or przycisk()
            zrzut("a1_klodka_auto_pass")
            luau(KOD["ustaw"] % ("AutoPass", "true"), "Server")
            time.sleep(0.8)
            a4 = atr()
            p4c = przycisk()
            zapisz("A04", {"przed": p4, "dymek": p4b, "po_przepustce": p4c, "atrybuty": a4})
            punkt("A04", p4.get("widac") and p4.get("kraina") is True and p4.get("klodka") is True
                  and "AUTO PASS" in str(p4b.get("dymek") or "") and (p4.get("bok") or 0) >= 64
                  and a4.get("AutoDostepna") == 0 and not p4c.get("klodka"),
                  "w Lesie: przycisk widać %s, kłódka %s, bok %s px; dymek „%s”; z AUTO PASS: AutoDostepna %s, kłódka %s" % (
                      p4.get("widac"), p4.get("klodka"), p4.get("bok"), p4b.get("dymek"), a4.get("AutoDostepna"), p4c.get("klodka")))

            # A05 (19.12, D-303): z AUTO PASS bez warunku własnych wygranych — serwer mówi klientowi AutoWymagane = 0
            # (dymek „Beat this monster 5 times yourself first” znika); A06 start serii i stop na prośbę gracza
            a5 = atr()
            zapisz("A05", a5)
            punkt("A05", a5.get("AutoWymagane") == 0,
                  "AutoWymagane %s (0 = auto-walka od pierwszej walki z gatunkiem)" % a5.get("AutoWymagane"))
            w5 = zdalna("start")
            w6 = zdalna("stop")
            a6 = czekaj(lambda: (lambda a: a if a.get("AutoWalka") is False else None)(atr()), 10, 0.5) or atr()
            zapisz("A06", {"start": w5, "stop": w6, "atrybuty": a6})
            punkt("A06", w5.get("ok") is True and w5.get("limit") == 0 and a6.get("AutoWalka") is False
                  and a6.get("AutoPowod") == "gracz",
                  "start %s (limit %s), stop %s: AutoWalka %s, powód %s" % (
                      w5.get("ok"), w5.get("limit"), w6.get("ok"), a6.get("AutoWalka"), a6.get("AutoPowod")))

            # A07 5 własnych wygranych (1 prawdziwa + 4 sygnały); w prawdziwej walce tempo ×1 ×2 i pomijanie bez SKIP PASS
            time.sleep(2.0)
            cel7 = obok("lesny_slime")
            time.sleep(1.0)
            prawdziwa, okno7, czy7, czy7b = None, {}, None, None
            if cel7.get("id"):
                licznik0 = luau(KOD["serwer_walk"], "Client")
                luau(KOD["walcz"] % ("walcz", cel7["id"]), "Client")
                czekaj(lambda: js(KOD["stan_klienta"], "Client").get("walka") is True, 15, 0.4)
                okno7 = czekaj(lambda: (lambda o: o if o.get("faza") == "odtwarzanie" and o.get("powod") not in (None, "czekam") else None)(
                    js(KOD["okno_walki"], "Client")), 20, 0.4) or js(KOD["okno_walki"], "Client")
                czy7 = js(KOD["pominiecie"], "Client")
                zrzut("a2_tempo_x2_bez_skip")
                luau(KOD["tempo"] % 4, "Client")  # ×4 nieodblokowane — zostaje ×1
                time.sleep(0.3)
                okno7["po_x4"] = js(KOD["okno_walki"], "Client").get("tempo")
                luau(KOD["tempo"] % 2, "Client")
                time.sleep(0.3)
                okno7["po_x2"] = js(KOD["okno_walki"], "Client").get("tempo")
                luau(KOD["ustaw"] % ("SkipPass", "true"), "Server")
                time.sleep(0.4)
                czy7b = js(KOD["pominiecie"], "Client")
                # zwykła walka (bez serii): okno wyniku czeka na gracza — zamykamy je jak gracz
                czekaj(lambda: js(KOD["faza"], "Client").get("faza") in ("wynik", "brak", "koniec"), 150, 1.0)
                time.sleep(1.0)
                luau(KOD["zamknij"], "Client")
                czekaj(lambda: js(KOD["stan_klienta"], "Client").get("walka") is False, 20, 0.5)
                prawdziwa = {"cel": cel7.get("id"), "licznik_przed": licznik0, "odmowa": luau(KOD["odmowa"], "Client")}
            time.sleep(2.5)
            for _ in range(3):
                luau(KOD["wynik"] % ("lesny_slime", "wygrana", "false"), "Server")
                time.sleep(0.3)
            a7a = atr()
            luau(KOD["wynik"] % ("lesny_slime", "wygrana", "false"), "Server")
            time.sleep(0.6)
            a7b = atr()
            zapisz("A07", {"prawdziwa": prawdziwa, "okno": okno7, "czy_bez_pass": czy7, "czy_z_pass": czy7b, "po_4": a7a, "po_5": a7b})
            # 19.12 (D-303): próg 0 — slime jest w AutoGatunki już po pierwszej wygranej (a7a też go ma)
            punkt("A07", prawdziwa is not None and ("lesny_slime" in (a7b.get("AutoGatunki") or "") or a7b.get("AutoWymagane") == 0)
                  and okno7.get("tempa") == [1, 2] and okno7.get("skip") is False and okno7.get("powod") == "brak_przepustki"
                  and okno7.get("po_x4") == 1 and okno7.get("po_x2") == 2
                  and isinstance(czy7, dict) and czy7.get("powod") == "brak_przepustki"
                  and isinstance(czy7b, dict) and czy7b.get("powod") != "brak_przepustki",
                  "prawdziwa walka %s; tempa w oknie %s, SKIP widać %s, powód %s; prośba ×4 → tempo %s, ×2 → %s; "
                  "„czy” bez SKIP PASS %s, z SKIP PASS %s; po 4 wygranych AutoGatunki „%s”, po 5 „%s” (AutoWymagane %s)" % (
                      prawdziwa, okno7.get("tempa"), okno7.get("skip"), okno7.get("powod"), okno7.get("po_x4"), okno7.get("po_x2"),
                      czy7, czy7b,
                      a7a.get("AutoGatunki"), a7b.get("AutoGatunki"), a7b.get("AutoWymagane")))

            # A08 seria bez limitu przy ×4: SPEED ×3 i ×4, start stuknięciem, stop stuknięciem po 3 walkach
            # D-292: ×3 po Strażniku Dżungli, ×4 od poziomu 40
            luau(KOD["ustaw"] % ("PokonalStraznikaDzungli", "true"), "Server")
            luau(KOD["ustaw"] % ("Level", "40"), "Server")
            time.sleep(1.0)
            luau(KOD["kup"] % "Player_Speed3", "Client")
            time.sleep(0.8)
            luau(KOD["kup"] % "Player_Speed4", "Client")
            time.sleep(1.0)
            d8 = js(KOD["drzewko"], "Server")
            luau(KOD["tempo"] % 4, "Client")
            obok("lesny_slime", 14)
            time.sleep(1.5)
            p8 = przycisk()
            stukniec8 = 0
            for _ in range(2):
                if p8.get("srodek"):
                    klik(p8["srodek"])
                    stukniec8 += 1
                if czekaj(lambda: atr().get("AutoWalka") is True, 3, 0.3):
                    break
                p8 = przycisk()
            napisy, pomin, okno8, n_kl, t0 = set(), None, {}, 0, time.time()
            # 19.12.2026: przy ×4 przycisk co kilka sekund przeskakuje między bokiem ekranu a oknem walki — stuknięcie stopu
            # idzie, gdy stoi z boku, i powtarza się (najwyżej 4 razy co 2,5 s), dopóki seria nie stanie
            stopy8, nastepny_stop8, nad8 = 0, 0.0, None
            a8 = atr()
            while time.time() - t0 < 360:
                a8 = atr()
                if a8.get("AutoWalka") is False and t0 + 3 < time.time():
                    break
                if (a8.get("AutoLicznik") or 0) >= 3 and stopy8 < 4 and time.time() >= nastepny_stop8:
                    p = przycisk()
                    if p.get("wWalce") and nad8 is None and p.get("srodek"):
                        nad8 = js(KOD["nad"] % tuple(p["srodek"]), "Client")
                    if p.get("srodek") and not p.get("wWalce"):
                        klik(p["srodek"])
                        stopy8 += 1
                        nastepny_stop8 = time.time() + 2.5
                p = przycisk()
                if p.get("napis"):
                    napisy.add(p["napis"])
                st = js(KOD["stan_klienta"], "Client")
                if st.get("walka") and (pomin is None or pomin.get("powod") == "za_szybko"):
                    pomin = js(KOD["pominiecie"], "Client")  # „za_szybko” = tuż po pytaniu odtwarzacza: jeszcze raz
                if st.get("walka") and not okno8.get("tempa"):
                    o = js(KOD["okno_walki"], "Client")
                    if o.get("faza") == "odtwarzanie":
                        okno8 = o
                if film:
                    n_kl += 1
                    k = zrzut("k_%04d" % n_kl, kl_dir)
                    if k:
                        klatki.append(k)
                else:
                    time.sleep(1.0)
            time.sleep(1.5)
            p8b = przycisk()
            zrzut("a4_koniec_serii")
            if atr().get("AutoWalka") is True:
                zdalna("stop")  # dalsze punkty (Strażnik, przegrana) nie mogą zależeć od serii, której stuknięcie nie zatrzymało
            zapisz("A08", {"drzewko": d8, "atrybuty": a8, "napisy": sorted(napisy), "pominiecie": pomin, "okno": okno8, "stukniec": stukniec8, "stukniec_stopu": stopy8, "nad_przyciskiem_w_walce": nad8,
                           "klatki": n_kl, "czas_s": round(time.time() - t0, 1)})
            punkt("A08", d8.get("tempo") == 3 and a8.get("AutoWalka") is False and a8.get("AutoPowod") == "gracz"
                  and (a8.get("AutoLicznik") or 0) >= 3 and a8.get("AutoLimit") == 0
                  and any(x.startswith("AUTO ") and x.endswith("/∞") for x in napisy)
                  and okno8.get("tempa") == [1, 2, 3, 4] and okno8.get("tempo") == 4
                  and isinstance(pomin, dict) and pomin.get("ok") is False and pomin.get("powod") == "auto",
                  "ST_BattleSpeed %s; seria: walk %s (limit %s), powód %s, %.0f s; tempa %s, tempo walki %s; napisy %s; "
                  "pominięcie w serii %s; klatek %d; po serii napis %s; stuknięć startu %d, stopu %d; na wierzchu w walce %s" % (
                      d8.get("tempo"), a8.get("AutoLicznik"), a8.get("AutoLimit"), a8.get("AutoPowod"), time.time() - t0,
                      okno8.get("tempa"), okno8.get("tempo"), sorted(napisy)[:4], pomin, n_kl, p8b.get("napis"), stukniec8, stopy8, (nad8 or [])[:3]))

            # A09 Strażnik
            cel9, odm9 = odmowa_auto("straznik", 9)
            zapisz("A09", {"cel": cel9, "odmowa": odm9})
            punkt("A09", odm9 == "auto_straznik", "walka auto ze Strażnikiem %s → odmowa %s" % (cel9.get("id"), odm9))

            # A10 przegrana kończy serię
            obok("lesny_slime", 30)
            time.sleep(1.5)
            w10 = zdalna("start")
            luau(KOD["wynik"] % ("lesny_slime", "przegrana", "true"), "Server")
            a10 = czekaj(lambda: (lambda a: a if a.get("AutoWalka") is False else None)(atr()), 8, 0.5) or atr()
            zapisz("A10", {"start": w10, "atrybuty": a10})
            punkt("A10", w10.get("ok") is True and a10.get("AutoWalka") is False and a10.get("AutoPowod") == "przegrana",
                  "start %s; po przegranej AutoWalka %s, powód %s" % (w10.get("ok"), a10.get("AutoWalka"), a10.get("AutoPowod")))

            # A11 pełny plecak (limit kuźni 99)
            sk = js(KOD["skladnik"], "Server")
            time.sleep(0.8)
            w11 = zdalna("start")
            a11a = atr()
            a11 = czekaj(lambda: (lambda a: a if a.get("AutoWalka") is False else None)(atr()), 30, 1.0) or atr()
            zapisz("A11", {"skladnik": sk, "start": w11, "po_starcie": a11a, "koniec": a11})
            punkt("A11", sk.get("maks") == 99 and sk.get("sztuk") == 99 and "lesny_slime" in (a11a.get("AutoPelne") or "")
                  and a11.get("AutoWalka") is False and a11.get("AutoPowod") == "pelny_plecak" and a11.get("AutoLicznik") == 0,
                  "składniki pełne (%s); AutoPelne „%s”; seria: AutoWalka %s, powód %s, walk %s" % (
                      sk, a11a.get("AutoPelne"), a11.get("AutoWalka"), a11.get("AutoPowod"), a11.get("AutoLicznik")))

            if atr().get("AutoWalka") is True:
                zdalna("stop")
            # A12 pełny plecak w zwykłej walce: BAG FULL na karcie wyniku, sztuk dalej 99
            time.sleep(2.0)
            cel12 = obok("lesny_slime", 5)
            time.sleep(1.0)
            okno12, sz12 = {}, {}
            if cel12.get("id"):
                luau(KOD["walcz"] % ("walcz", cel12["id"]), "Client")
                czekaj(lambda: js(KOD["stan_klienta"], "Client").get("walka") is True, 15, 0.4)
                okno12 = czekaj(lambda: (lambda o: o if o.get("faza") in ("wynik", "brak", "koniec") else None)(
                    js(KOD["okno_walki"], "Client")), 120, 1.0) or {}
                time.sleep(1.5)
                okno12 = js(KOD["okno_walki"], "Client")
                zrzut("a3_bag_full")
                sz12 = js(KOD["sztuk_slime"], "Server")
                luau(KOD["zamknij"], "Client")
                czekaj(lambda: js(KOD["stan_klienta"], "Client").get("walka") is False, 20, 0.5)
            a12 = atr()
            kaf = okno12.get("kafel") or {}
            zapisz("A12", {"cel": cel12, "okno": okno12, "sztuk": sz12, "atrybuty": a12})
            punkt("A12", bool(a12.get("PlecakPelny")) and kaf.get("widac") is True and kaf.get("podpis") == "BAG FULL"
                  and kaf.get("pelny") is True and sz12.get("sztuk") == 99,
                  "walka ze slime %s: faza %s; PlecakPelny %s; kafel %s; sztuk po walce %s" % (
                      cel12.get("id"), okno12.get("faza"), a12.get("PlecakPelny"), kaf, sz12.get("sztuk")))
        finally:
            kons = ""
            try:
                kons = call("get_console_output")["text"] or ""
            except Exception:  # noqa: BLE001
                pass
            klucze = ("[AutoWalka]", "AutoWalka", "KlientPotworow", "SerwerPotworow", "SkillTree", "OdtwarzaczWalki2", "SerwerWalki2",
                      "InterfejsWalki2", "Przepustki", "SerwerKuzni", "SerwerStanu")
            zle = [l for l in kons.splitlines() if any(x in l for x in klucze)
                   and any(x in l.lower() for x in ("error", "stack", "błąd", "attempt to", "nil value"))]
            seria = [l for l in kons.splitlines() if "[AutoWalka]" in l][:20]
            zapisz("konsola", {"bledy": zle[:40], "seria": seria})
            punkt("A13", not zle, "konsola: %d wpisów z błędem; wpisy serii: %s" % (len(zle), seria[:6]))
            print("Stop:", call("start_stop_play", {"is_start": False})["text"][:80], flush=True)
            czekaj(lambda: "Current Studio Mode: Edit" in call("get_studio_state")["text"], 40, 0.5)
    if film and klatki:
        mp4 = os.path.join(wyj, "film_serii.mp4")
        lista = os.path.join(kl_dir, "lista.txt")
        with open(lista, "w", encoding="utf-8") as f:
            for k in klatki:
                f.write("file '%s'\nduration 0.25\n" % k.replace("\\", "/"))
        r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lista,
                            "-vf", "scale=1280:-2,format=yuv420p", "-r", "24", "-c:v", "libx264", "-crf", "26", mp4],
                           capture_output=True, text=True)
        print("film:", mp4 if r.returncode == 0 else ("ffmpeg: " + (r.stderr or "")[:300]), flush=True)
    bledy = [x for x in LISTA if x[1] != "OK"]
    print("WYNIK: %d/%d OK" % (len(LISTA) - len(bledy), len(LISTA)))
    sys.exit(1 if bledy else 0)


if __name__ == "__main__":
    main()
