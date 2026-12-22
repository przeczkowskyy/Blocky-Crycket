"""Próba poradnika v2 na ekranie telefonu (Device Simulator Studio) — zrzut i geometria każdego kroku.

    python -B swiat/poradnik/testy/proba_telefon.py <folder wyników poza repo> [--urzadzenie samsung_galaxy_a06]
                                                    [--studio <id>] [--tylko zagroda,drzewko]

Na symulowanym telefonie kliknięcia z narzędzia Studio nie trafiają w ekran telefonu (user_mouse_input działa na oknie
Studio, a VirtualInputManager z execute_luau nie ma uprawnień), więc ta próba NIE klika: kroki ustawia haczykiem
testowym poradnika (SterowanieProby "krok"), okna otwiera zdarzeniami gry (HUDButtonPressed, OknoMiejsca), a pierwszą
broń wykuwa haczykiem kuźni. Przy każdym kroku zapisuje zrzut i geometrię elementów poradnika (linijka celu,
strzałka, podpis i ramka na wskazanym przycisku, kursor w oknie petów, wyskok) i sprawdza: wszystko na ekranie, nic z poradnika nie
zasłania wskazanego przycisku, (do 17.12.2026 także plansza petów — usunięta; D-282: w rogu zasłaniała
dół okna petów — przy zagrodzie sprawdzane są wszystkie trzy karty przy otwartym oknie), napisy nie ucięte i nie
mniejsze niż ok. 11 px. SKIP TUTORIAL nie ma (D-282, poradnik obowiązkowy). Klikanie przechodzi próba na komputerze
(proba_play.py). Play jak w proba_play.py: znacznik próby (świeży gracz, bez prawdziwego zapisu), PoradnikWProbie na
czas próby; po Stop telefon wyłączony. D-280, 15.12.2026.
"""
import io
import json
import os
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
if TU not in sys.path:
    sys.path.insert(0, TU)
import proba_play as PP  # noqa: E402  (KOD, ścieżki narzędzi)

H, GR, PK, KOD, REPO = PP.H, PP.GR, PP.PK, PP.KOD, PP.REPO

GEOMETRIA = H + PK + r'''
local pg = game:GetService("Players").LocalPlayer.PlayerGui
local g = pg:FindFirstChild("Poradnik")
if not g then return H:JSONEncode({ brak = true }) end
local function wid(o)
	while o and not o:IsA("LayerCollector") do
		if o:IsA("GuiObject") and not o.Visible then return false end
		o = o.Parent
	end
	return o ~= nil and o.Enabled
end
local g0 = g.AbsolutePosition -- ekran z IgnoreGuiInset zaczyna się nad paskiem Robloxa (Y ujemne): liczymy od jego rogu
local function prost(o)
	if not o or not wid(o) then return nil end
	local a, s = o.AbsolutePosition - g0, o.AbsoluteSize
	return { math.floor(a.X), math.floor(a.Y), math.floor(s.X), math.floor(s.Y) }
end
local function napisy(o)
	local w = {}
	if not o or not wid(o) then return w end
	for _, d in o:GetDescendants() do
		if d:IsA("TextLabel") and d.Text ~= "" and wid(d) then
			table.insert(w, { t = d.Text, h = math.floor(d.TextBounds.Y), bw = math.floor(d.TextBounds.X), a = prost(d) })
		end
	end
	return w
end
local e = {}
for _, n in { "Cel", "Ramka", "WskazStrzalka", "WskazPodpis", "PokazPodpis", "Kursor", "Nagroda", "Brzeg", "Koniec" } do
	e[n] = prost(g:FindFirstChild(n))
end
local okna, guziki = {}, {}
local ekr = g.AbsoluteSize
for _, n in { "OknoKuzni", "OknoEnchantera", "OknoPetow", "SkillTree", "OknoQuestow", "MistrzGier3D" } do
	local o = pg:FindFirstChild(n)
	if o and o.Enabled then
		table.insert(okna, n)
		-- przyciski okna (bez teł na cały ekran i blokad na cały panel)
		for _, d in o:GetDescendants() do
			if d:IsA("GuiButton") and wid(d) then
				local s = d.AbsoluteSize
				if s.X > 8 and s.Y > 8 and s.X * s.Y < 0.25 * ekr.X * ekr.Y then
					table.insert(guziki, { n = d.Name, r = prost(d) })
				end
			end
		end
	end
end
return H:JSONEncode({ ekran = { math.floor(g.AbsoluteSize.X), math.floor(g.AbsoluteSize.Y) }, e = e,
	napisy = { cel = napisy(g:FindFirstChild("Cel")), podpis = napisy(g:FindFirstChild("WskazPodpis")),
		pokaz = napisy(g:FindFirstChild("PokazPodpis")), nagroda = napisy(g:FindFirstChild("Nagroda")) },
	okna = okna, guziki = guziki, pomin = g:FindFirstChild("Pomin", true) ~= nil,
	vp = { math.floor(workspace.CurrentCamera.ViewportSize.X), math.floor(workspace.CurrentCamera.ViewportSize.Y) } })
'''

ZAMKNIJ_OKNA = ('local pg = game:GetService("Players").LocalPlayer.PlayerGui local z = {} '
                'for _, n in { "OknoKuzni", "OknoEnchantera", "OknoPetow", "SkillTree", "OknoQuestow", "MistrzGier3D" } do '
                'local o = pg:FindFirstChild(n) if o and o.Enabled then o.Enabled = false table.insert(z, n) end end '
                'local kam = workspace.CurrentCamera if kam.CameraType ~= Enum.CameraType.Custom then kam.CameraType = Enum.CameraType.Custom end '
                'return table.concat(z, ",")')

KROK = H + GR + PK + 'return H:JSONEncode(P.Sygnaly.SterowanieProby:Invoke("krok", gracz, "%s") or {})'
WYKUJ = H + GR + ('local K = workspace:FindFirstChild("Kuznia") local S = K and K.Sygnaly:FindFirstChild("SterowanieSerwera") '
                  'if not S then return H:JSONEncode({ brak = true }) end '
                  'S:Invoke("daj_skladniki", gracz, { kula_slime = 4 }) S:Invoke("daj_tokeny", gracz, "las", 1) '
                  'local w = S:Invoke("wykuj_ziarno", gracz, 7, "las", "Weapon", { kula_slime = 4 }) '
                  'return H:JSONEncode({ ok = type(w) == "table" and w.ok, przedmiot = type(w) == "table" and w.przedmiot and w.przedmiot.id })')

# (krok, jak otworzyć okno: None | ("hud", nazwa) | ("miejsce", nazwa), czy wykuć broń przed krokiem)
PLAN = [
    ("kowal", ("hud", "Forge"), False),
    ("ulepszenie", ("hud", "Forge"), True),
    ("mag", ("hud", "Enchanter"), False),
    ("bizuteria", ("hud", "Enchanter"), False),
    ("jajko", None, False),
    ("zagroda", ("hud", "Pets"), False),
    ("drzewko", ("hud", "Skills"), False),
    ("karczmarz", ("miejsce", "tablica"), False),
    ("mistrz", ("miejsce", "mistrz_gier"), False),
]


def przeciecie(a, b):
    if not a or not b:
        return 0
    x = max(0, min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0]))
    y = max(0, min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1]))
    return x * y


def ocen(geo):
    """→ lista uwag (pusta = w porządku)."""
    uw = []
    if geo.get("brak"):
        return ["brak ekranu poradnika"]
    W, Hh = geo["ekran"]
    e = geo.get("e") or {}
    if not isinstance(e, dict):  # pusta tabela Luau przychodzi jako [] — nic z poradnika nie jest widoczne
        return ["nic z poradnika nie jest widoczne"]
    for n, r in e.items():
        if r and (r[0] < -2 or r[1] < -2 or r[0] + r[2] > W + 2 or r[1] + r[3] > Hh + 2) and n != "Brzeg":
            uw.append("%s poza ekranem %s" % (n, r))
    if geo.get("pomin"):
        uw.append("przycisk SKIP TUTORIAL jest na ekranie (D-282: ma go nie być)")
    cel = e.get("Ramka")
    if cel:
        for n in ("Cel", "WskazPodpis", "Nagroda"):
            p = przeciecie(cel, e.get(n))
            if p > 0.15 * cel[2] * cel[3]:
                uw.append("%s zasłania wskazany przycisk (%d%%)" % (n, round(100 * p / (cel[2] * cel[3]))))
        if e.get("WskazStrzalka") and przeciecie(e["WskazStrzalka"], cel) > 0.5 * cel[2] * cel[3]:
            uw.append("strzałka zasłania przycisk")
    for grupa, lista in (geo.get("napisy") if isinstance(geo.get("napisy"), dict) else {}).items():
        for t in lista:
            r = t.get("a")
            if r and (t.get("bw", 0) > r[2] + 3 or t.get("h", 0) > r[3] + 3):
                uw.append("%s: napis „%s” ucięty (%d×%d w %d×%d)" % (grupa, t["t"][:40], t.get("bw", 0), t.get("h", 0), r[2], r[3]))
            if t.get("h", 99) and t["h"] < 11:
                uw.append("%s: napis „%s” mały (%d px)" % (grupa, t["t"][:40], t["h"]))
    return uw


def main(argv):
    if not argv or argv[0].startswith("-"):
        sys.exit(__doc__)
    for st in (sys.stdout, sys.stderr):
        if hasattr(st, "reconfigure"):
            st.reconfigure(encoding="utf-8", errors="replace")
    wyj = os.path.abspath(argv[0])
    if os.path.normcase(wyj).startswith(os.path.normcase(REPO)):
        sys.exit("Folder wyników leży w repozytorium — podaj folder poza repo")
    urz = argv[argv.index("--urzadzenie") + 1] if "--urzadzenie" in argv else "samsung_galaxy_a06"
    studio = argv[argv.index("--studio") + 1] if "--studio" in argv else None
    tylko = argv[argv.index("--tylko") + 1].split(",") if "--tylko" in argv else None  # np. --tylko zagroda (zrzut „przed”)
    plan = [x for x in PLAN if not tylko or x[0] in tylko]
    os.makedirs(wyj, exist_ok=True)
    from cel_studio import wybierz_studio  # noqa: E402
    from studio_mcp import StudioMCP, StudioError  # noqa: E402

    WYN, LISTA, maski = {}, [], []

    def log(*a):
        print(time.strftime("%H:%M:%S"), *a, flush=True)

    def maskuj(t):
        t = json.dumps(t, ensure_ascii=False) if not isinstance(t, str) else t
        for m in maski:
            if m:
                t = t.replace(m, "<konto>")
        return t

    def zapisz(k, v):
        WYN[k] = v
        with open(os.path.join(wyj, "wyniki.json"), "w", encoding="utf-8") as f:
            f.write(maskuj(WYN))

    def punkt(kod, ok, opis):
        LISTA.append((kod, "OK" if ok else "BŁĄD", maskuj(opis)))
        log("%s %s — %s" % (kod, LISTA[-1][1], LISTA[-1][2]))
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

        def czekaj(f, limit, krok=0.4):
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
                r = call("screen_capture", {"capture_id": nazwa}, timeout=90)
                if r["is_error"] or not r.get("images"):
                    return None
                cel = os.path.join(wyj, nazwa + ".jpg")
                Image.open(io.BytesIO(r["images"][0])).convert("RGB").save(cel, quality=88)
                return cel
            except Exception as e:  # noqa: BLE001
                log("zrzut %s: %s" % (nazwa, e))
                return None

        def klient():
            return js(KOD["klient"], "Client")

        def sprawdz(kod, nazwa, opis_kroku):
            time.sleep(0.8)
            geo = js(GEOMETRIA, "Client")
            kl = klient()
            zrzut(nazwa)
            uw = ocen(geo)
            zapisz(nazwa, {"geometria": geo, "klient": {k: kl.get(k) for k in ("krok", "tekst", "numer", "oknoTekst", "okno",
                                                                                "pasek", "pokaz", "kamera", "zajety")}})
            wskaz = kl.get("oknoTekst") or kl.get("podpis") or ""
            punkt(kod, not uw, "%s: linijka „%s”, wskazuje „%s”, okna %s, ekran %s%s" % (
                opis_kroku, kl.get("tekst"), wskaz, geo.get("okna"), geo.get("ekran"),
                ("; UWAGI: " + "; ".join(uw)) if uw else ""))

        stan = call("get_studio_state")["text"]
        if "Current Studio Mode: Edit" not in stan:
            sys.exit("Studio nie jest w trybie Edit — nie zaczynam (może to czyjś Play)")
        log("telefon:", luau(('local svc = game:GetService("StudioDeviceSimulatorService") svc:SetDeviceAsync("%s") task.wait(0.3) '
                              'svc:SetOrientationAsync(Enum.ScreenOrientation.LandscapeLeft) task.wait(0.4) '
                              'return tostring(svc:GetDeviceAsync()) .. " " .. tostring(workspace.CurrentCamera.ViewportSize)') % urz, "Edit"))
        log("PoradnikWProbie:", luau(PK + 'if not P then return "brak kontenera" end '
                                         'game:GetService("ChangeHistoryService"):SetWaypoint("Poradnik: przed próbą telefonu") '
                                         'P:SetAttribute("PoradnikWProbie", true) P:SetAttribute("ZrzutyBezNaWierzchu", true) return "ok"', "Edit"))
        log("Play:", call("start_stop_play", {"is_start": True})["text"][:80])
        try:
            czekaj(lambda: "true" == luau('local p = game:GetService("Players").LocalPlayer return tostring(p ~= nil and p.Character ~= nil)', "Client"), 60)
            maski.extend([luau('return game:GetService("Players"):GetPlayers()[1].Name', "Server").strip('"'),
                          luau('return tostring(game:GetService("Players"):GetPlayers()[1].UserId)', "Server").strip('"')])
            for _ in range(12):
                w = js(KOD["wybor_stan"], "Client")
                if w.get("klasa") and w.get("rasa") and not w.get("ekran") and w.get("kamera") == "Custom":
                    break
                call("user_keyboard_input", {"datamodel_type": "Client", "actions": [{"action": "keyPress", "key_code": "Return"}]})
                time.sleep(1.6)
            w = js(KOD["wybor_stan"], "Client")
            if not (w.get("klasa") and w.get("rasa")) or w.get("ekran"):
                luau(KOD["wybor"], "Client")
                time.sleep(1.0)
                luau(KOD["zamknij_wybor"], "Client")
            luau(KOD["ukryj"], "Client")
            czekaj(lambda: (lambda v: v if v.get("aktywny") else None)(js(KOD["serwer"], "Server")), 60)
            czekaj(lambda: (lambda v: v if v.get("pasek") else None)(klient()), 25)
            # Karol 22.12 (zadanie: przegląd gry na telefonie): HUD poznaje telefon po dotyku, a symulator zgłasza klawiaturę —
            # bez tego atrybutu strzałki OPEN PETS / OPEN SKILLS były sprawdzane na układzie komputerowym
            log("HUD telefon:", luau('local h = game:GetService("Players").LocalPlayer.PlayerGui:FindFirstChild("HUD") '
                                     'if h then h:SetAttribute("TelefonProba", true) end return tostring(h ~= nil)', "Client"))
            time.sleep(0.5)
            sprawdz("T01", "t01_start_krol", "start (do króla)")
            # strażnik kamery „bez właściciela”: Custom i po 50 ms znów Scriptable w stojącym kadrze → poradnik oddaje kamerę
            st = js(H + PK + 'local k = workspace.CurrentCamera local n0 = P:GetAttribute("StrazKamery") or 0 '
                    'k.CameraType = Enum.CameraType.Scriptable task.wait(0.4) k.CameraType = Enum.CameraType.Custom task.wait(0.05) '
                    'k.CameraType = Enum.CameraType.Scriptable task.wait(1.5) '
                    'return H:JSONEncode({ typ = k.CameraType.Name, straz = (P:GetAttribute("StrazKamery") or 0) - n0 })', "Client")
            punkt("T00", st.get("typ") == "Custom" and st.get("straz") == 1,
                  "strażnik kamery: po powrocie Scriptable kamera %s, oddań %s" % (st.get("typ"), st.get("straz")))
            nr = 2
            for krok, okno, wykuj in plan:
                if wykuj:
                    log("wykucie haczykiem:", maskuj(js(WYKUJ, "Server")))
                r = js(KROK % krok, "Server")
                if not r.get("ok"):
                    punkt("T%02d" % nr, False, "krok %s: haczyk odmówił %s" % (krok, r))
                    nr += 1
                    continue
                czekaj(lambda: (lambda t: t if t.strip('"').startswith(krok + ":") else None)(luau(KOD["skok_klienta"], "Client")), 25, 0.3)
                time.sleep(1.4)
                sprawdz("T%02d" % nr, "t%02d_%s_swiat" % (nr, krok), "krok %s, świat" % krok)
                nr += 1
                if okno:
                    if okno[0] == "hud":
                        luau(KOD["hud"] % okno[1], "Client")
                    else:
                        luau(KOD["okno_miejsca"] % okno[1], "Client")
                    nazwa_okna = {"Forge": "OknoKuzni", "Enchanter": "OknoEnchantera", "Pets": "OknoPetow", "Skills": "SkillTree",
                                  "tablica": "OknoQuestow", "mistrz_gier": "MistrzGier3D"}[okno[1]]
                    if not czekaj(lambda: js(KOD["okna"], "Client").get(nazwa_okna), 3, 0.4):
                        # okno zamknięte wcześniej przez Enabled = false nie otwiera się zdarzeniem — włączamy je wprost
                        luau('local g = game:GetService("Players").LocalPlayer.PlayerGui:FindFirstChild("%s") '
                             'if g then g.Enabled = true end return "ok"' % nazwa_okna, "Client")
                    czekaj(lambda: (lambda k: k if k.get("oknoTekst") else None)(klient()), 8, 0.4)
                    time.sleep(1.0)
                    sprawdz("T%02d" % nr, "t%02d_%s_okno" % (nr, krok), "krok %s, okno" % krok)
                    nr += 1
                    if krok == "zagroda":
                        # Karol 17.12.2026: w oknie petów kursor przeciąga peta na EQUIPPED (zamiast planszy kart) —
                        # zrzut w połowie przeciągania
                        time.sleep(1.0)
                        sprawdz("T%02d" % nr, "t%02d_%s_okno_kursor" % (nr, krok), "krok %s, okno, kursor" % krok)
                        nr += 1
                    log("zamknięte:", luau(ZAMKNIJ_OKNA, "Client"))
                    time.sleep(1.0)
        finally:
            log("Stop:", call("start_stop_play", {"is_start": False})["text"][:80])
            czekaj(lambda: "Current Studio Mode: Edit" in call("get_studio_state")["text"], 40, 0.5)
            try:
                luau(PK + 'if P then P:SetAttribute("PoradnikWProbie", nil) P:SetAttribute("ZrzutyBezNaWierzchu", nil) end return "ok"', "Edit")
                luau('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return "ok"', "Edit")
            except Exception as e:  # noqa: BLE001
                log("sprzątanie:", e)
    bledy = [x for x in LISTA if x[1] != "OK"]
    log("WYNIK: %d/%d OK" % (len(LISTA) - len(bledy), len(LISTA)))
    sys.exit(1 if bledy else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
