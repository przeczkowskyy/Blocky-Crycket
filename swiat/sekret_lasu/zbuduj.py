#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Buduje w Roblox Studio kontener Workspace/SekretLasu — sekret Lasu (playtest Pawła 13.12, #3b; pytanie 218).
Status: propozycja (próba do obejrzenia przez Karola i Pawła).

    python -B swiat/sekret_lasu/zbuduj.py --sucho      # bez Studio: dane, Luau, testy, plan budowy
    python -B swiat/sekret_lasu/zbuduj.py              # buduje / odbudowuje Workspace/SekretLasu (tryb Edit)
    python -B swiat/sekret_lasu/zbuduj.py --skrypty    # tylko moduły, skrypty i zdalne (bez części)
    python -B swiat/sekret_lasu/zbuduj.py --usun       # usuwa Workspace/SekretLasu
    … [--studio <studio_id>] [--publikacja]

Co gracz widzi: za Kamieniem Powrotu pasa Lasu (od strony przeciwnej niż ścieżka) leży mały kamyk z fioletowym znakiem.
Kto obejdzie głaz, widzi podpowiedź „???”; przytrzymanie E (1,5 s) przenosi na sekretną polankę w chmurach (y 400).
Na polance skrzynia (raz na gracza) daje sztukę biżuterii Forest Spirit Totem (Rare, ikona już wgrana) i kartę
„SECRET FOUND!”; Kamień Powrotu polanki („Back to the forest”) wraca za głaz w lesie.

Kontener (atrybut Wygenerowane = true; jedyne, co ten skrypt rusza):
  Moduly/DaneSekretu (wygenerowany przez dane.py), Moduly/LogikaSekretu, SerwerSekretu (Script, Server),
  KlientSekretu (Script, Client), Zdalne/ZdarzeniaSekretu (RemoteEvent), Sygnaly/SterowanieSekretu (haczyk prób),
  Kamyk (Model, Atomic: kamień, wierzch, mech, znak, cień + podpowiedź „???”),
  Polanka (Model, Atomic: wyspa, ścieżka, skrzynia z podpowiedzią, Kamień Powrotu polanki, drzewa, grzyby, kwiatki,
  lampiony, niewidzialny płotek).
Nagrodę daje biżuteria: Workspace/Bizuteria/Sygnaly/Dar ("sztuka", gracz, { id, kraina }) — haczyk dopisuje
swiat/bizuteria (SerwerBizuterii); bez niego skrzynia zostaje zamknięta z komunikatem, a flaga gracza nie powstaje.
Flaga „SekretSkrzyniaLasu” (atrybut gracza) jest w profilu dzięki przedrostkowi „Sekret” w swiat/stan_gracza/dane.py
(D.zapis.atrybuty_prefiksy) — po zmianie trzeba też `python -B swiat/stan_gracza/zbuduj.py --skrypty`.

Zasady wspólnego miejsca Team Create jak w swiat/las_pas_gra/zbuduj.py: placeId gry w KAŻDYM wysyłanym kodzie, tylko
tryb Edit, tylko własny kontener (obiekt o tej nazwie bez atrybutu Wygenerowane → STOP), punkty historii przed i po,
bez zapisu miejsca, publikacji i zmian Lighting. Kamyk stoi obok mapy Karola (Workspace/LasPas) — mapy nie ruszamy.
"""
import argparse
import importlib.util
import json
import os
import subprocess
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))


def _modul(nazwa, sciezka):
    spec = importlib.util.spec_from_file_location(nazwa, sciezka)
    m = importlib.util.module_from_spec(spec)
    sys.modules[nazwa] = m
    spec.loader.exec_module(m)
    return m


PUB = _modul("publikacja_bc", os.path.join(REPO, "tools", "publikacja_bc.py"))
DANE = _modul("dane_sekretu", os.path.join(TU, "dane.py"))
ZB_LASU = _modul("zbuduj_las_potwory", os.path.join(REPO, "swiat", "las_potwory", "zbuduj.py"))
SLP = _modul("sprawdz_luau_pasa", os.path.join(REPO, "swiat", "las_pas_gra", "sprawdz_luau_pasa.py"))

PAKIET = "sekret_lasu"
KONTENER = DANE.KONTENER
ZRODLO = "swiat/sekret_lasu"
ZRODLA = os.path.join(TU, "zrodla")
SKRYPTY = [
    ("DaneSekretu.luau", "ModuleScript", "Moduly/DaneSekretu", None),
    ("LogikaSekretu.luau", "ModuleScript", "Moduly/LogikaSekretu", None),
    ("SerwerSekretu.server.luau", "Script", "SerwerSekretu", "Server"),
    ("KlientSekretu.client.luau", "Script", "KlientSekretu", "Client"),
]
FOLDERY = ["Moduly", "Zdalne", "Sygnaly"]
INNE = [("RemoteEvent", "Zdalne/ZdarzeniaSekretu"), ("BindableFunction", "Sygnaly/SterowanieSekretu")]

# tylko odczyt: mapa i Kamień Powrotu na miejscu, wolne miejsce na polankę
SPRAWDZ = r'''
local uwagi = {}
local mapa = workspace:FindFirstChild("LasPas")
local kp = mapa and mapa:FindFirstChild("Punkty") and mapa.Punkty:FindFirstChild("KamienPowrotu")
local glaz = kp and kp:FindFirstChild("Głaz", true)
if not glaz or not glaz:IsA("BasePart") then
	table.insert(uwagi, "brak Workspace/LasPas/Punkty/KamienPowrotu/Głaz (kamyk stanie i tak — sprawdź mapę)")
else
	local d = (glaz.Position - Vector3.new(__GLAZ__)).Magnitude
	table.insert(uwagi, string.format("Głaz w miejscu: (%.2f, %.2f, %.2f), odchyłka od danych %.2f st", glaz.Position.X,
		glaz.Position.Y, glaz.Position.Z, d))
	if d > 1 then
		table.insert(uwagi, "UWAGA: Głaz przesunięty o ponad 1 st — przelicz dane.py (mapa krótkiego pasa)")
	end
end
local op = OverlapParams.new()
local wlasny = workspace:FindFirstChild("__KONTENER__")
if wlasny then
	op.FilterType = Enum.RaycastFilterType.Exclude
	op.FilterDescendantsInstances = { wlasny }
end
local obce = workspace:GetPartBoundsInBox(CFrame.new(__SRODEK__), Vector3.new(60, 60, 60), op)
table.insert(uwagi, "obcych części w miejscu polanki: " .. #obce)
if not workspace:FindFirstChild("Bizuteria") then
	table.insert(uwagi, "brak Workspace/Bizuteria (skrzynia nie da nagrody)")
end
return table.concat(uwagi, " | ")
'''

START = r'''
local CH = game:GetService("ChangeHistoryService")
local nazwa = "__KONTENER__"
local stare = {}
for _, d in workspace:GetChildren() do
	if d.Name == nazwa then
		if d:GetAttribute("Wygenerowane") ~= true then
			return "STOP: w Workspace jest obiekt '" .. nazwa .. "' bez atrybutu Wygenerowane — nie ruszam cudzej pracy"
		end
		table.insert(stare, d)
	end
end
if __USUN__ then
	if #stare == 0 then
		return "USUNIETO (kontenera nie było)"
	end
	CH:SetWaypoint(nazwa .. ": przed usunięciem")
	for _, d in stare do d:Destroy() end
	CH:SetWaypoint(nazwa .. ": usunięto")
	return "USUNIETO"
end
CH:SetWaypoint(nazwa .. ": przed budową")
for _, d in stare do d:Destroy() end
local f = Instance.new("Folder")
f.Name = nazwa
f:SetAttribute("Wygenerowane", true)
f:SetAttribute("Zrodlo", "__ZRODLO__")
f:SetAttribute("Zbudowano", "__CZAS__")
f:SetAttribute("Skrot", "__SKROT__")
f.Parent = workspace
return "OK"
'''

CZESCI = r'''
local HS = game:GetService("HttpService")
local f = workspace:FindFirstChild("__KONTENER__")
if not f or f:GetAttribute("Wygenerowane") ~= true then
	return "STOP: brak kontenera"
end
for _, n in { "Kamyk", "Polanka" } do
	local s = f:FindFirstChild(n)
	if s then s:Destroy() end
end
local modele = {}
local function model(sciezka)
	local rodzic = f
	local dotad = ""
	for i, n in string.split(sciezka, "/") do
		dotad = if i == 1 then n else dotad .. "/" .. n
		local m = modele[dotad]
		if not m then
			m = Instance.new("Model")
			m.Name = n
			if i == 1 then
				m.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
				m:SetAttribute("Wygenerowane", true)
			end
			m.Parent = rodzic
			modele[dotad] = m
		end
		rodzic = m
	end
	return rodzic
end
local n = 0
for _, c in HS:JSONDecode(__CZESCI__) do
	local p = Instance.new("Part")
	p.Name = c.n
	p.Shape = Enum.PartType[c.k]
	p.Anchored = true
	p.Size = Vector3.new(c.s[1], c.s[2], c.s[3])
	p.CFrame = CFrame.new(c.p[1], c.p[2], c.p[3]) * CFrame.fromOrientation(math.rad(c.r[1]), math.rad(c.r[2]), math.rad(c.r[3]))
	p.Color = Color3.fromHex(c.c)
	p.Material = Enum.Material[c.m]
	p.CanCollide = c.kol
	p.CanQuery = c.kol
	p.CanTouch = false
	p.Transparency = c.prz
	p.CastShadow = c.kol and c.prz < 0.5
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = model(c.g)
	n += 1
end
local function czesc(sciezka, nazwa)
	local m = modele[sciezka]
	local p = m and m:FindFirstChild(nazwa)
	assert(p and p:IsA("BasePart"), "brak części " .. sciezka .. "/" .. nazwa)
	return p
end
-- podpowiedzi E (w Edit wyłączone; włącza je SerwerSekretu w Play)
local function podpowiedz(rodzic, w)
	local a = Instance.new("Attachment")
	a.Name = "Uchwyt" .. w.nazwa
	a.Parent = rodzic
	a.WorldPosition = Vector3.new(w.punkt[1], w.punkt[2], w.punkt[3])
	local pp = Instance.new("ProximityPrompt")
	pp.Name = w.nazwa
	pp.ActionText = w.tekst
	pp.ObjectText = w.obiekt
	pp.HoldDuration = w.trzymaj
	pp.MaxActivationDistance = w.zasieg
	pp.RequiresLineOfSight = w.widok
	pp.KeyboardKeyCode = Enum.KeyCode.E
	pp.GamepadKeyCode = Enum.KeyCode.ButtonX
	pp.ClickablePrompt = true
	pp.Enabled = false
	pp.Parent = a
	return pp
end
local P = HS:JSONDecode(__PODPOWIEDZI__)
podpowiedz(czesc("Kamyk", "Kamien"), P.kamyk)
podpowiedz(czesc("Polanka/Skrzynia", "Skrzynia"), P.skrzynia)
podpowiedz(czesc("Polanka/KamienPowrotu", "Głaz"), P.powrot)
-- światło i iskierki (bez nowych tekstur — domyślna iskra emitera)
local function iskry(rodzic, kolor, ile, rozmiar)
	local e = Instance.new("ParticleEmitter")
	e.Name = "Iskry"
	e.Color = ColorSequence.new(Color3.fromHex(kolor))
	e.LightEmission = 1
	e.Rate = ile
	e.Lifetime = NumberRange.new(1.2, 2.2)
	e.Speed = NumberRange.new(0.4, 1.2)
	e.SpreadAngle = Vector2.new(180, 180)
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, rozmiar), NumberSequenceKeypoint.new(1, 0) })
	e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.1), NumberSequenceKeypoint.new(1, 1) })
	e.Parent = rodzic
end
local function swiatlo(rodzic, kolor, jasnosc, zasieg)
	local l = Instance.new("PointLight")
	l.Color = Color3.fromHex(kolor)
	l.Brightness = jasnosc
	l.Range = zasieg
	l.Shadows = false
	l.Parent = rodzic
end
iskry(czesc("Kamyk", "Znak"), "B78CFF", 1.2, 0.18)
iskry(czesc("Polanka/Skrzynia", "Zamek klejnot"), "FFD24A", 5, 0.3)
swiatlo(czesc("Polanka/Skrzynia", "Skrzynia"), "FFE2A0", 1.4, 12)
for _, d in modele["Polanka"]:GetChildren() do
	if d:IsA("BasePart") and string.find(d.Name, "klosz", 1, true) then
		swiatlo(d, "FFE9A8", 1, 9)
	end
end
return "OK (części: " .. n .. ")"
'''

KONIEC = r'''
local f = workspace:FindFirstChild("__KONTENER__")
if not f then return "STOP: brak kontenera" end
local razem, skrypty, czesci, podp = 0, 0, 0, 0
for _, d in f:GetDescendants() do
	razem += 1
	if d:IsA("LuaSourceContainer") then skrypty += 1 end
	if d:IsA("BasePart") then czesci += 1 end
	if d:IsA("ProximityPrompt") then podp += 1 end
end
game:GetService("ChangeHistoryService"):SetWaypoint("__KONTENER__: zbudowano")
return "instancji: " .. razem .. ", skryptów: " .. skrypty .. ", części: " .. czesci .. ", podpowiedzi E: " .. podp
	.. ", Skrot = " .. tostring(f:GetAttribute("Skrot"))
'''


def zrodla_pakietu():
    """Lista (ścieżka w kontenerze, klasa, RunContext, źródło, plik)."""
    w = []
    for plik, klasa, sciezka, kontekst in SKRYPTY:
        w.append((sciezka, klasa, kontekst, ZB_LASU.wczytaj(os.path.join(ZRODLA, plik)), plik))
    return w


def sprawdz_offline(zrodla):
    """--sucho i każda budowa: dane aktualne, Luau czysty, strażniki, rozmiary, testy pakietu."""
    r = subprocess.run([sys.executable, "-B", os.path.join(TU, "dane.py"), "--sprawdz"], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    print("dane.py --sprawdz:", (r.stdout.strip().splitlines() or ["?"])[-1])
    if r.returncode != 0:
        sys.exit("BŁĄD: DaneSekretu.luau nieaktualny — uruchom python -B swiat/sekret_lasu/dane.py")
    pliki = [os.path.join(ZRODLA, p) for p, _, _, _ in SKRYPTY]
    bledy, parser = SLP.sprawdz_pliki(pliki, wypisz=print)
    print("kontrola Luau: %d plików, %s%s" % (len(pliki), "OK" if not bledy else "BŁĘDY: %d" % len(bledy),
                                              " (z parserem luau_mini)" if parser else ""))
    if bledy:
        for b in bledy:
            print("  " + b)
        sys.exit("BŁĄD: kontrola Luau")
    for sciezka, klasa, kontekst, tekst, plik in zrodla:
        if not ZB_LASU.sprawdz_luau.pierwsza_instrukcja(tekst).startswith(ZB_LASU.STRAZNIK):
            sys.exit("BŁĄD: %s nie zaczyna się od strażnika Studio" % plik)
        if len(tekst) > ZB_LASU.LIMIT_ZRODLA:
            sys.exit("BŁĄD: %s ma %d znaków (limit Source)" % (plik, len(tekst)))
    r = subprocess.run([sys.executable, "-B", os.path.join(TU, "testy", "test_sekretu.py")], capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    print("testy:", (r.stderr.strip().splitlines() or ["?"])[-1])
    if r.returncode != 0:
        print(r.stderr[-3000:])
        sys.exit("BŁĄD: testy sekretu")


def _w(v):
    return ", ".join("%g" % x for x in v)


def podpowiedzi(D):
    return {
        "kamyk": {"nazwa": D["kamyk"]["podpowiedz"], "punkt": D["kamyk"]["punkt"], "tekst": D["kamyk"]["tekst"],
                  "obiekt": D["kamyk"]["obiekt"], "trzymaj": D["kamyk"]["trzymaj"], "zasieg": D["kamyk"]["zasieg"],
                  # 15.12 (próba Play): bez RequiresLineOfSight — tuż za kamykiem (z −735) stoi niewidzialna ściana
                  # pasa, kamera gracza za głazem wypada za nią i promień z kamery nigdy nie dochodził; z przodu głazu
                  # „???” i tak nie widać, bo pilnuje tego zasięg (test 2b)
                  "widok": False},
        "skrzynia": {"nazwa": D["skrzynia"]["podpowiedz"], "punkt": D["skrzynia"]["punkt"], "tekst": D["skrzynia"]["tekst"],
                     "obiekt": D["skrzynia"]["obiekt"], "trzymaj": D["skrzynia"]["trzymaj"],
                     "zasieg": D["skrzynia"]["zasieg"], "widok": False},
        "powrot": {"nazwa": D["kamienPolanki"]["podpowiedz"], "punkt": D["kamienPolanki"]["punkt"],
                   "tekst": D["kamienPolanki"]["tekst"], "obiekt": D["kamienPolanki"]["obiekt"],
                   "trzymaj": D["kamienPolanki"]["trzymaj"], "zasieg": D["kamienPolanki"]["zasieg"], "widok": False},
    }


def czesci_kod(D):
    czesci = DANE.czesci_kamyka() + DANE.czesci_polanki()
    return (CZESCI.replace("__KONTENER__", KONTENER)
            .replace("__CZESCI__", ZB_LASU.dlugi_napis(json.dumps(czesci, ensure_ascii=False)))
            .replace("__PODPOWIEDZI__", ZB_LASU.dlugi_napis(json.dumps(podpowiedzi(D), ensure_ascii=False))))


def main():
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Buduje kontener Workspace/%s w Roblox Studio" % KONTENER)
    ap.add_argument("--sucho", action="store_true", help="bez Studio: dane, Luau, testy, plan")
    ap.add_argument("--skrypty", action="store_true", help="tylko moduły, skrypty i zdalne")
    ap.add_argument("--usun", action="store_true", help="usuń Workspace/%s" % KONTENER)
    ap.add_argument("--studio", default=None, help="studio_id (gdy otwartych jest kilka okien Studio)")
    PUB.dodaj_flage(ap)
    a = ap.parse_args()

    D = DANE.dane()
    zrodla = []
    if not a.usun:
        zrodla = zrodla_pakietu()
        sprawdz_offline(zrodla)
        zrodla = PUB.wydanie(zrodla, PAKIET, a.publikacja)
        P = DANE.punkty()
        print("Kontener: Workspace/%s · Skrot danych: %s" % (KONTENER, D["skrot"]))
        for sciezka, klasa, kontekst, tekst, plik in zrodla:
            print("  %-34s → %s %s%s (%d znaków)" % (plik, klasa, sciezka,
                                                    " [RunContext=%s]" % kontekst if kontekst else "", len(tekst)))
        for klasa, sciezka in INNE:
            print("  %-34s → %s %s" % ("(nowa instancja)", klasa, sciezka))
        print("  kamyk „???” @ (%s), głaz Kamienia Powrotu @ (%s)" % (_w(P["kamyk"]), _w(P["glaz"])))
        print("  polanka @ (%s), skrzynia @ (%s), przybycie @ (%s), powrót do lasu @ (%s)"
              % (_w(DANE.SRODEK), _w(P["skrzynia"]), _w(P["cel"]["punkt"]), _w(P["powrot"]["punkt"])))
        print("  części: kamyk %d, polanka %d; nagroda %s (%s, %s) przez Workspace/%s/Sygnaly/%s; flaga gracza %s"
              % (len(DANE.czesci_kamyka()), len(DANE.czesci_polanki()), D["przedmiot"]["nazwa"], D["przedmiot"]["id"],
                 D["przedmiot"]["rzadkosc"], D["dar"]["kontener"], D["dar"]["sygnal"], D["flaga"]))
    if a.sucho:
        print("sucho: OK (Studio nieużywane)")
        return

    for _s in (os.path.join(REPO, "tools"), os.path.join(REPO, "swiat", "test_walki_roblox")):
        if _s not in sys.path:
            sys.path.insert(0, _s)
    from cel_studio import MIEJSCE, wybierz_studio  # noqa: E402
    from studio_mcp import StudioMCP, StudioError  # noqa: E402
    try:
        with StudioMCP() as s:
            sid = wybierz_studio(s, a.studio)
            stan = s.call("get_studio_state", {"studio_id": sid})["text"]
            if "Current Studio Mode: Edit" not in stan:
                sys.exit("Studio nie jest w trybie Edit — zatrzymaj Play i spróbuj ponownie.\n" + stan)

            def wykonaj(kod):
                kod = ZB_LASU.NAGLOWEK_MIEJSCA.replace("__MIEJSCE__", str(MIEJSCE)) + kod
                r = s.call("execute_luau", {"code": kod, "datamodel_type": "Edit", "studio_id": sid}, timeout=240)
                if r["is_error"]:
                    raise StudioError(r["text"][:3000])
                w = r["text"].strip()
                if w.startswith("STOP"):
                    print(w)
                    sys.exit(2)
                return w

            def wyslij_skrypt(sciezka, klasa, kontekst, tekst):
                kod = (ZB_LASU.SKRYPT.replace("__KONTENER__", KONTENER).replace("__SCIEZKA__", sciezka)
                       .replace("__KLASA__", klasa)
                       .replace("__RUNCONTEXT__", "s.RunContext = Enum.RunContext.%s" % kontekst if kontekst else ""))
                return wykonaj(kod.replace("__ZRODLO__", ZB_LASU.dlugi_napis(tekst)))

            t0 = time.time()
            inne_kod = (ZB_LASU.INNE_KOD.replace("__KONTENER__", KONTENER).replace("__SKROT__", D["skrot"])
                        .replace("__FOLDERY__", ", ".join(ZB_LASU.luau_napis(x) for x in FOLDERY))
                        .replace("__INNE__", ", ".join("{%s, %s}" % (ZB_LASU.luau_napis(k), ZB_LASU.luau_napis(p))
                                                        for k, p in INNE)))
            if not a.usun:
                print("w miejscu (tylko odczyt):", wykonaj(SPRAWDZ.replace("__KONTENER__", KONTENER)
                                                           .replace("__GLAZ__", _w(DANE.punkty()["glaz"]))
                                                           .replace("__SRODEK__", _w(DANE.SRODEK))))
            if a.skrypty:
                wykonaj('local f = workspace:FindFirstChild("%s") if not f or f:GetAttribute("Wygenerowane") ~= true '
                        'then return "STOP: brak kontenera — zbuduj całość" end '
                        'game:GetService("ChangeHistoryService"):SetWaypoint("%s: przed wymianą skryptów") return "OK"'
                        % (KONTENER, KONTENER))
            else:
                w = wykonaj(START.replace("__KONTENER__", KONTENER).replace("__USUN__", "true" if a.usun else "false")
                            .replace("__ZRODLO__", ZRODLO).replace("__SKROT__", D["skrot"])
                            .replace("__CZAS__", time.strftime("%Y-%m-%dT%H:%M:%S")))
                print("start:", w)
                if a.usun or w != "OK":
                    return
            print("  zdalne i haczyki:", wykonaj(inne_kod))
            if not a.skrypty:
                print("  części:", wykonaj(czesci_kod(D)))
            for sciezka, klasa, kontekst, tekst, plik in zrodla:
                print("  skrypt:", wyslij_skrypt(sciezka, klasa, kontekst, tekst))
            print("  wydanie:", wykonaj(PUB.kod_kontenera(KONTENER, PAKIET, a.publikacja)))
            print("gotowe: %s (%.0f s)" % (wykonaj(KONIEC.replace("__KONTENER__", KONTENER)), time.time() - t0))
    except StudioError as e:
        sys.exit("BŁĄD Studio: %s" % e)


if __name__ == "__main__":
    main()
