# -*- coding: utf-8 -*-
"""Figurki potworów i zbliżenie na płytkę krainy (D-206) — próba w Roblox Studio (tryb Play) dla Lasu, Bagna i Dżungli.
Sama włącza i wyłącza Play (przez tools/studio_mcp.py, więc ze znacznikiem próby: prawdziwy zapis gracza nietknięty);
niczego nie zapisuje w miejscu. Dopisana 1.12.2026 po uwadze Karola („nie na każdym biomie jest to przybliżenie mapy
i ikony dobre”): w Bagnie figurki tonęły w pomoście, w Dżungli stały w kolumnach ruin.

    python -B swiat/teleport_chmury/testy/proba_figurek.py <folder wyników POZA repo> [--studio <id>] [--bez-zrzutow]

  F01–F03 (las, bagno, dzungla): po wyborze krainy faza wyboru punktu; 5 figurek właściwych gatunków (nazwa modelu =
      gatunek z danych), Start z chorągiewką; spód figurki na krążku, krążek na gruncie z danych (y punktu) i widoczny
      (nic nad nim); w rdzeniu figurki żadnej części makiety; wysokość 1,4–5,2 st; przodem do kamery; nieodwiedzone szare,
      odwiedzone kolorowe; na ekranie figurki nie zachodzą na siebie; kadr kamery (odległość, nachylenie, przesunięcie
      względem krainy) jak w Lesie; zrzut
  F04–F06: wybór odwiedzonego punktu każdej krainy → postać ≤ 6 st od punktu lądowania, przejście sprzątnięte
  F07: Góry (bez punktów, zamknięte; do 18.12.2026 Pustynia — od D-302 otwiera ją Strażnik Dżungli) — tylko potrząśnięcie, wybór krain trwa, rezygnacja sprząta
"""
import io
import json
import math
import os
import sys
import time

TU = os.path.dirname(os.path.abspath(__file__))
PAKIET = os.path.dirname(TU)
REPO = os.path.dirname(os.path.dirname(PAKIET))
for _s in (os.path.join(REPO, "tools"), os.path.join(REPO, "swiat", "test_walki_roblox"), PAKIET):
    if _s not in sys.path:
        sys.path.insert(0, _s)

HRP = 'local hrp = game:GetService("Players"):GetPlayers()[1].Character.HumanoidRootPart '
J = ('local H = game:GetService("HttpService") local function J(v) local t = typeof(v) if t == "Vector3" then return { v.X, v.Y, v.Z } '
     'elseif t == "table" then local o = {} for a, b in v do o[tostring(a)] = J(b) end '
     'if #v > 0 then o = {} for i, b in ipairs(v) do o[i] = J(b) end end return o '
     'elseif t == "Instance" then return v:GetFullName() end return v end ')
SERWER = 'local k = workspace:FindFirstChild("TeleportChmury") local f = k.Sygnaly.SterowanieSerwera '
KLIENT = 'local k = workspace:FindFirstChild("TeleportChmury") local f = k.Sygnaly.SterowanieKlienta '

# pomiar u klienta w fazie wyboru punktu: __KRAINA__, __PUNKTY__ (JSON: id, u, y, gatunek, otwarty), __SZARY__
POMIAR = r'''
local kid = "__KRAINA__"
local PUNKTY = H:JSONDecode([=[__PUNKTY__]=])
local SZARY = Color3.fromHex("__SZARY__")
local T = workspace.TeleportChmury
local M = T:FindFirstChild("Makieta")
local P = M:GetPivot()
local kam = workspace.CurrentCamera
local folder = M:FindFirstChild("TeleportChmuryFlagi")
local kraina = M.Krainy:FindFirstChild(kid)
local kx = kraina:GetPivot()
local kxl = P:ToObjectSpace(kx)
local czesci = {}
for _, d in kraina:GetDescendants() do
	if d:IsA("BasePart") and d.Transparency < 0.95 then
		table.insert(czesci, d)
	end
end
local function wCzesci(pt: Vector3): string?
	for _, c in czesci do
		local lp = c.CFrame:PointToObjectSpace(pt)
		local h = c.Size / 2
		if math.abs(lp.X) <= h.X and math.abs(lp.Y) <= h.Y and math.abs(lp.Z) <= h.Z then
			return c.Name
		end
	end
	return nil
end
local wynik = { flagi = {}, kamera = {}, folder = folder ~= nil }
local cl = P:ToObjectSpace(kam.CFrame)
wynik.kamera = { poz = { cl.X - kxl.X, cl.Y - kxl.Y, cl.Z - kxl.Z }, patrz = { cl.LookVector.X, cl.LookVector.Y, cl.LookVector.Z },
	fov = kam.FieldOfView, vp = { kam.ViewportSize.X, kam.ViewportSize.Y } }
for _, p in PUNKTY do
	local m = folder and folder:FindFirstChild(p.id)
	local w = { id = p.id, jest = m ~= nil }
	if m then
		local mini = m:FindFirstChild("Potwor")
		local podst = m:FindFirstChild("Podstawa")
		w.flaga = m:FindFirstChild("Drzewce") ~= nil
		w.potwor = mini ~= nil
		if podst then
			local lp = P:ToObjectSpace(podst.CFrame)
			w.krazek_y = lp.Y - kxl.Y
			w.krazek_x = lp.X - kxl.X
			-- czy coś leży na krążku: punkty tuż nad jego wierzchem (krążek walca: oś X = pion)
			local gora = podst.Position + P.UpVector * (podst.Size.X / 2 + 0.06)
			local r = podst.Size.Y / 2 * 0.7
			local zakryty = {}
			for i = 0, 7 do
				local a = i * math.pi / 4
				local q = gora + P.RightVector * math.cos(a) * r + P.LookVector * math.sin(a) * r
				local n = wCzesci(q)
				if n then zakryty[n] = true end
			end
			w.krazek_zakryty = {}
			for n in zakryty do table.insert(w.krazek_zakryty, n) end
		end
		if mini then
			local cf, s = mini:GetBoundingBox()
			local lc = P:PointToObjectSpace(cf.Position)
			w.wzor = mini:GetAttribute("Gatunek") or ""
			w.wys, w.szer, w.gleb = s.Y, s.X, s.Z
			w.spod_y = lc.Y - s.Y / 2 - kxl.Y
			w.srodek = { lc.X - kxl.X, lc.Z - kxl.Z }
			-- rdzeń figurki (35 % szerokości, od 0,12 nad spodem): czy wchodzi w niego część makiety
			local kol = {}
			for i = -2, 2 do for j = -2, 2 do for k = 0, 4 do
				local q = cf * Vector3.new(i / 2 * s.X * 0.35, -s.Y / 2 + 0.12 + k / 4 * (s.Y - 0.2), j / 2 * s.Z * 0.35)
				local n = wCzesci(q)
				if n then kol[n] = true end
			end end end
			w.kolizje = {}
			for n in kol do table.insert(w.kolizje, n) end
			-- szarość: udział części w kolorze punktu zamkniętego
			local sz, wszystkie = 0, 0
			for _, d in mini:GetDescendants() do
				if d:IsA("BasePart") and d.Transparency < 0.95 then
					wszystkie += 1
					if d.Color == SZARY then sz += 1 end
				end
			end
			w.szare = wszystkie > 0 and sz / wszystkie or 0
			-- przodem do kamery: przód modelu (LookVector osi obrotu) a kierunek do kamery w poziomie
			local look = mini:GetPivot().LookVector
			local dok = kam.CFrame.Position - cf.Position
			local a2 = Vector3.new(look.X, 0, look.Z).Unit
			local b2 = Vector3.new(dok.X, 0, dok.Z).Unit
			w.przodem = a2:Dot(b2)
			-- ekran: prostokąt z 8 narożników ramki
			local x0, y0, x1, y1 = math.huge, math.huge, -math.huge, -math.huge
			local widac = true
			for _, sx in { -1, 1 } do for _, sy in { -1, 1 } do for _, sz2 in { -1, 1 } do
				local v, on = kam:WorldToViewportPoint((cf * CFrame.new(sx * s.X / 2, sy * s.Y / 2, sz2 * s.Z / 2)).Position)
				widac = widac and on
				x0, y0, x1, y1 = math.min(x0, v.X), math.min(y0, v.Y), math.max(x1, v.X), math.max(y1, v.Y)
			end end end
			w.ekran = { x0, y0, x1, y1 }
			w.widac = widac
		end
	end
	table.insert(wynik.flagi, w)
end
-- nazwy modeli figurek (klient nazywa je „Potwor”; gatunek rozpoznajemy po liczbie części i rozmiarze wzoru)
return H:JSONEncode(J(wynik))
'''

# gatunek figurki: porównanie liczby części figurki z szablonami w ReplicatedStorage (klient zmienia nazwę na „Potwor”)
GATUNKI = r'''
local kid = "__KRAINA__"
local szablony = game:GetService("ReplicatedStorage"):FindFirstChild("__SZABLONY__")
local M = workspace.TeleportChmury.Makieta
local folder = M:FindFirstChild("TeleportChmuryFlagi")
local function licz(m)
	local n = 0
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then n += 1 end
	end
	return n
end
local wzory = {}
if szablony then
	for _, w in szablony:GetChildren() do
		if w:IsA("Model") then
			local n = 0
			local nazwy = {}
			for _, d in w:GetDescendants() do
				if d:IsA("BasePart") then n += 1 nazwy[d.Name] = true end
			end
			wzory[w.Name] = { n = n, nazwy = nazwy }
		end
	end
end
local wynik = { szablony = szablony ~= nil, figurki = {} }
for _, m in (folder and folder:GetChildren() or {}) do
	local mini = m:FindFirstChild("Potwor")
	if mini then
		local najl, wsp = nil, -1
		local n = 0
		local nazwy = {}
		for _, d in mini:GetDescendants() do
			if d:IsA("BasePart") then n += 1 nazwy[d.Name] = true end
		end
		for g, w in wzory do
			local wspolne, razem = 0, 0
			for nm in w.nazwy do razem += 1 if nazwy[nm] then wspolne += 1 end end
			local ocena = wspolne / math.max(razem, 1) - math.abs(w.n - n) / math.max(w.n, 1)
			if ocena > wsp then najl, wsp = g, ocena end
		end
		wynik.figurki[m.Name] = { gatunek = najl, czesci = n }
	end
end
return H:JSONEncode(J(wynik))
'''


def main():
    argv = sys.argv[1:]
    if not argv or argv[0].startswith("--"):
        sys.exit(__doc__)
    wyj = os.path.abspath(argv[0])
    if os.path.normcase(wyj).startswith(os.path.normcase(REPO)):
        sys.exit("Folder wyników leży w repozytorium — podaj folder poza repo")
    studio = argv[argv.index("--studio") + 1] if "--studio" in argv else None
    zrzuty = "--bez-zrzutow" not in argv
    os.makedirs(wyj, exist_ok=True)
    import zbuduj  # noqa: E402
    import makieta  # noqa: E402
    with open(zbuduj.DANE_JSON, encoding="utf-8") as f:
        dane = json.load(f)
    PUNKTY, bledy = zbuduj.punkty_krain(dane)
    if bledy:
        sys.exit("dane punktów: " + "; ".join(bledy))
    czesci, info = makieta.zbuduj_czesci(dane)
    grunt, bl_fig, _ = zbuduj.figurki_na_plytkach(dane, czesci, info, PUNKTY)
    SZAB = {k["id"]: k["punkty"].get("szablony") for k in dane["krainy"] if k.get("punkty")}
    ZN = dane["punkty"]["znaczniki"]
    from cel_studio import wybierz_studio  # noqa: E402
    from studio_mcp import StudioMCP, StudioError  # noqa: E402
    from PIL import Image  # noqa: E402
    LISTA, OBRAZY, POMIARY = [], [], {}

    def log(*a):
        print(time.strftime("%H:%M:%S"), *a, flush=True)

    def punkt(kod, ok, opis):
        LISTA.append((kod, "OK" if ok is True else ("BŁĄD" if ok is False else "?"), opis))
        log("%s %s — %s" % (kod, LISTA[-1][1], opis))
        with open(os.path.join(wyj, "lista.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join("%s %-4s %s" % x for x in LISTA) + "\n")

    with StudioMCP(timeout=180) as s:
        sid = wybierz_studio(s, studio)

        def call(n, a=None, timeout=None):
            d = dict(a or {})
            d["studio_id"] = sid
            return s.call(n, d, timeout=timeout)

        def luau(kod, dm, timeout=120):
            r = call("execute_luau", {"code": kod, "datamodel_type": dm}, timeout=timeout)
            if r["is_error"]:
                raise StudioError(r["text"][:800])
            return r["text"].strip()

        def js(kod, dm, timeout=120):
            w = json.loads(luau(J + kod, dm, timeout))
            return {} if w == [] else w

        def arg(x):
            return "nil" if x is None else json.dumps(x)

        def serwer(polecenie, a=None, b=None, c=None):
            return js(SERWER + "return H:JSONEncode(J(f:Invoke(%s, %s, %s, %s)))" % (arg(polecenie), arg(a), arg(b), arg(c)), "Server")

        def klient(polecenie, a=None, b=None):
            return js(KLIENT + "return H:JSONEncode(J(f:Invoke(%s, %s, %s)))" % (arg(polecenie), arg(a), arg(b)), "Client")

        def czekaj_na(warunek, limit, co=0.4):
            t0 = time.time()
            while time.time() - t0 < limit:
                try:
                    w = warunek()
                except StudioError:
                    w = None
                if w:
                    return w
                time.sleep(co)
            return None

        def faza():
            return (klient("stan").get("biezacy") or {}).get("faza")

        def kamera_wolna(limit=30):
            return czekaj_na(lambda: (lambda st: st.get("kamera") == "Custom" and st.get("podmiotHumanoid"))(klient("stan")), limit, 0.5)

        def zrzut(nazwa, podpis):
            if not zrzuty:
                return None
            r = call("screen_capture", {"capture_id": "figurki_" + nazwa}, timeout=150)
            if r["is_error"] or not r.get("images"):
                log("zrzut %s: BŁĄD %s" % (nazwa, r["text"][:120]))
                return None
            im = Image.open(io.BytesIO(r["images"][0])).convert("RGB")
            sciezka = os.path.join(wyj, nazwa + ".png")
            im.save(sciezka)
            OBRAZY.append((sciezka, podpis))
            return sciezka

        def przestaw(x, z, y=4.0):
            luau(HRP + 'local p = Vector3.new(%f, %f, %f) hrp.Parent:PivotTo(CFrame.lookAt(p, p + Vector3.new(1, 0, 0))) '
                 'hrp.AssemblyLinearVelocity = Vector3.zero return "ok"' % (x, y, z), "Server")

        def pozycja():
            return js(HRP + 'return H:JSONEncode(J(hrp.Position))', "Server")

        log("Play:", call("start_stop_play", {"is_start": True})["text"][:60])
        try:
            czekaj_na(lambda: "Client" in call("get_studio_state")["text"] and luau(
                'local p = game:GetService("Players").LocalPlayer return tostring(p ~= nil and p.Character ~= nil)', "Client") == "true",
                90, 1.0)
            luau('local SG = game:GetService("StarterGui") for _, t in { Enum.CoreGuiType.PlayerList, Enum.CoreGuiType.Chat } do '
                 'pcall(function() SG:SetCoreGuiEnabled(t, false) end) end return "ok"', "Client")
            for _ in range(20):
                w = js('local p = game:GetService("Players").LocalPlayer local g = p.PlayerGui:FindFirstChild("ClassSelect") '
                       'return H:JSONEncode({ ekran = g ~= nil and g.Enabled, kamera = workspace.CurrentCamera.CameraType.Name })', "Client")
                if not w["ekran"] and w["kamera"] == "Custom":
                    break
                call("user_keyboard_input", {"datamodel_type": "Client", "actions": [{"action": "keyPress", "key_code": "Return"}]})
                time.sleep(1.5)
            for k in ("TeleportChmury", "LasPasGra", "BagnoPasGra", "DzunglaPasGra"):
                czekaj_na(lambda: luau('local k = workspace:FindFirstChild("%s") return tostring(k and k:GetAttribute("SerwerGotowy"))' % k,
                                       "Server") == "true", 60, 1.0)
            czekaj_na(lambda: luau('return tostring(workspace.TeleportChmury:GetAttribute("KlientGotowy"))', "Client") == "true", 60, 1.0)
            time.sleep(2)
            for k in ("LasPasGra", "BagnoPasGra"):
                luau('local k = workspace:FindFirstChild("%s") return tostring(k.Sygnaly.SterowaniePasa:Invoke("otworzBrame"))' % k, "Server")
            log("portal:", serwer("portal", "ustaw", "odblokowany"))   # D-205: świeży gracz ma Teleport zablokowany
            serwer("odblokuj", "bagno")
            serwer("odblokuj", "dzungla")
            serwer("zapomnij")
            log("cutscenki biomów oznaczone jako widziane:", luau(
                'local k = workspace:FindFirstChild("CutscenkaBiomu") local s = k and k:FindFirstChild("Sygnaly") '
                'local f = s and s:FindFirstChild("SterowanieCutscenki") local g = game:GetService("Players"):GetPlayers()[1] '
                'if not f or not g then return "brak" end '
                'for _, b in { "las", "bagno", "dzungla" } do f:Invoke("oznacz", g.Name, b) end return "ok"', "Server"))
            # odwiedzone: pierwsza strefa i Strażnik każdej krainy; pozostałe trzy figurki zostają szare
            OTWARTE = {}
            for kid, lst in PUNKTY.items():
                OTWARTE[kid] = {"start", lst[1]["id"], "straznik"}
                for pid in (lst[1]["id"], "straznik"):
                    serwer("odwiedz", kid, pid)
            kadr_lasu = None
            for nr, kid in enumerate(("las", "bagno", "dzungla"), 1):
                kod = "F%02d" % nr
                przestaw(1114, -700)
                time.sleep(1.2)
                kamera_wolna()
                czekaj_na(lambda: klient("otworz").get("ok"), 15, 1.0)
                czekaj_na(lambda: faza() == "wybor", 15)
                time.sleep(0.6)
                klient("wybierz", kid)
                f_ok = czekaj_na(lambda: faza() == "wybor_punktu", 8)
                time.sleep(1.0)
                pk = [{"id": p["id"], "u": p["u"], "y": grunt[kid][p["id"]], "gatunek": p.get("gatunek") or ""} for p in PUNKTY[kid]]
                m = js(POMIAR.replace("__KRAINA__", kid).replace("__PUNKTY__", json.dumps(pk)).replace("__SZARY__", ZN["kolor_zamkniety"]),
                       "Client")
                g = js(GATUNKI.replace("__KRAINA__", kid).replace("__SZABLONY__", SZAB[kid]), "Client")
                st = klient("stan").get("biezacy") or {}
                POMIARY[kid] = {"pomiar": m, "gatunki": g, "stan": {k: st.get(k) for k in ("faza", "flagi", "miniPotwory")}}
                zrzut("%s_zblizenie" % kid, "%s: zbliżenie, figurki (2 odwiedzone, 3 szare)" % kid)
                zle = []
                fl = {f["id"]: f for f in m.get("flagi", [])}
                for p in PUNKTY[kid]:
                    f = fl.get(p["id"]) or {}
                    if not f.get("jest"):
                        zle.append("%s: brak" % p["id"])
                        continue
                    if p["id"] == "start":
                        if not f.get("flaga"):
                            zle.append("start bez chorągiewki")
                        continue
                    if not f.get("potwor"):
                        zle.append("%s: chorągiewka zamiast figurki" % p["id"])
                        continue
                    gat = (g.get("figurki") or {}).get(p["id"], {}).get("gatunek")
                    if gat != p["gatunek"]:
                        zle.append("%s: gatunek %s zamiast %s" % (p["id"], gat, p["gatunek"]))
                    y0 = grunt[kid][p["id"]]   # względem wierzchu płytki (podniesionej razem z figurkami)
                    if abs(f["krazek_y"] - (y0 + 0.15)) > 0.06:
                        zle.append("%s: krążek na y %.2f zamiast %.2f" % (p["id"], f["krazek_y"], y0 + 0.15))
                    if abs(f["spod_y"] - (y0 + 0.3)) > 0.08:
                        zle.append("%s: spód figurki %.2f, krążek %.2f" % (p["id"], f["spod_y"], y0 + 0.3))
                    if f.get("krazek_zakryty"):
                        zle.append("%s: krążek przykryty: %s" % (p["id"], ",".join(f["krazek_zakryty"])))
                    if f.get("kolizje"):
                        zle.append("%s: w figurce %s" % (p["id"], ",".join(f["kolizje"])))
                    if not (1.4 <= f["wys"] <= 5.2):
                        zle.append("%s: wysokość %.2f" % (p["id"], f["wys"]))
                    if f.get("przodem", 0) < 0.1:   # obrot_stopnie 25: skrajna prawa figurka ok. 0,2
                        zle.append("%s: nie przodem do kamery (%.2f)" % (p["id"], f.get("przodem", 0)))
                    if not f.get("widac"):
                        zle.append("%s: poza kadrem" % p["id"])
                    otw = p["id"] in OTWARTE[kid]
                    if otw and f["szare"] > 0.5 or (not otw and f["szare"] < 0.95):
                        zle.append("%s: szarość %.2f przy %s" % (p["id"], f["szare"], "otwartym" if otw else "zamkniętym"))
                # nakładanie na ekranie (część wspólna prostokątów / mniejszy prostokąt)
                ek = [(f["id"], f["ekran"]) for f in m.get("flagi", []) if f.get("ekran")]
                for (a, ra), (b, rb) in zip(ek, ek[1:]):
                    sx = max(0, min(ra[2], rb[2]) - max(ra[0], rb[0]))
                    sy = max(0, min(ra[3], rb[3]) - max(ra[1], rb[1]))
                    mn = min((ra[2] - ra[0]) * (ra[3] - ra[1]), (rb[2] - rb[0]) * (rb[3] - rb[1]))
                    if mn > 0 and sx * sy / mn > 0.25:
                        zle.append("%s i %s zachodzą na siebie na ekranie (%.0f %%)" % (a, b, 100 * sx * sy / mn))
                kam = m.get("kamera") or {}
                kadr = kam.get("poz")
                if kid == "las":
                    kadr_lasu = kadr
                elif kadr_lasu and kadr:
                    d = math.dist(kadr, kadr_lasu)
                    if d > 1.0:
                        zle.append("kamera %.2f st od kadru Lasu (%s vs %s)" % (d, kadr, kadr_lasu))
                ile = sum(1 for f in m.get("flagi", []) if f.get("potwor"))
                punkt(kod, bool(f_ok) and st.get("miniPotwory") == 5 and ile == 5 and not zle,
                      "%s: faza %s, figurek %s/%s, kamera lok. %s; %s" % (
                          kid, st.get("faza"), ile, st.get("miniPotwory"),
                          [round(x, 2) for x in (kadr or [])], "wszystko OK" if not zle else "; ".join(zle)))
                # F04–F06: wybór odwiedzonej pierwszej strefy
                cel = PUNKTY[kid][1]
                klient("punkt", cel["id"])
                czekaj_na(lambda: klient("stan").get("trwa") is False, 20, 0.5)
                time.sleep(1.0)
                kamera_wolna(20)
                ks = klient("stan")
                poz = pozycja()
                odl = math.hypot(poz[0] - cel["poz"][0], poz[2] - cel["poz"][1])
                ost = ks.get("ostatnie") or {}
                punkt("F%02d" % (nr + 3), odl <= 6 and ost.get("wynik") == "wybrano %s/%s" % (kid, cel["id"])
                      and ks.get("sprzatanie") == 0 and not ks.get("wiazanie"),
                      "%s → %s (%s): wynik %s, odległość %.1f st, kamera %s, sprzątanie %s" % (
                          kid, cel["id"], cel["nazwa"], ost.get("wynik"), odl, ks.get("kamera"), ks.get("sprzatanie")))
                serwer("zeruj")
                time.sleep(3.2)
            # F07: Góry — zamknięte, bez punktów (Karol 18.12, zadanie: otwarcie Pustyni, D-302: Pustynia ma już punkty)
            przestaw(1114, -700)
            time.sleep(1.0)
            kamera_wolna()
            czekaj_na(lambda: klient("otworz").get("ok"), 15, 1.0)
            czekaj_na(lambda: faza() == "wybor", 15)
            time.sleep(0.5)
            od0 = (klient("stan").get("biezacy") or {}).get("odmowy", 0)
            w7 = klient("wybierz", "gory")
            time.sleep(0.7)
            st7 = klient("stan").get("biezacy") or {}
            klient("rezygnuj")
            czekaj_na(lambda: klient("stan").get("trwa") is False, 10, 0.5)
            ks7 = klient("stan")
            punkt("F07", w7.get("zamknieta") is True and st7.get("faza") == "wybor" and st7.get("odmowy", 0) == od0 + 1
                  and ks7.get("sprzatanie") == 0 and ks7.get("kamera") == "Custom",
                  "góry: %s, faza %s, odmowy %s → %s, po rezygnacji kamera %s, sprzątanie %s" % (
                      w7, st7.get("faza"), od0, st7.get("odmowy"), ks7.get("kamera"), ks7.get("sprzatanie")))
        finally:
            with open(os.path.join(wyj, "pomiary.json"), "w", encoding="utf-8") as f:
                json.dump(POMIARY, f, ensure_ascii=False, indent=1)
            log("Stop:", call("start_stop_play", {"is_start": False})["text"][:60])
            for _ in range(60):
                time.sleep(0.5)
                if "Current Studio Mode: Edit" in call("get_studio_state")["text"]:
                    break
    if OBRAZY:
        from proba_punktow import plansza  # noqa: E402
        plansza(OBRAZY, os.path.join(wyj, "plansza_figurek.jpg"))
    print("\n".join("%s %-4s %s" % x for x in LISTA))
    return 0 if all(x[1] == "OK" for x in LISTA) else 1


if __name__ == "__main__":
    sys.exit(main())
