#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Panel admina: Workspace/PanelAdmina — przymierzalnia na kocie gracza i nowa gra / przywrócenie zapisu.

Zlecenie Karola 5.12.2026: „panel adminowski, lekki, gdzie będę miał przymierzalnię — przymierzyć każdą broń do ręki,
każdy element zbroi… Do tego mini przycisk albo opcję, żeby zresetować cały zapis albo stworzyć nowy save”.
Status: propozycja (narzędzie twórców). Opis: swiat/panel_admina/README.md.

    python -B swiat/panel_admina/zbuduj.py --sucho        # bez Studio: kontrola Luau, plan budowy
    python -B swiat/panel_admina/zbuduj.py                # buduje / odbudowuje kontener (Studio, tryb Edit)
    python -B swiat/panel_admina/zbuduj.py --skrypty      # tylko moduł, skrypty i atrybuty (kontener zostaje)
    python -B swiat/panel_admina/zbuduj.py --usun         # usuwa Workspace/PanelAdmina (panel znika)
    python -B swiat/panel_admina/zbuduj.py --publikacja   # wersja do wydania (bez strażnika Studio i haczyka testowego)
    … [--studio <studio_id>]

Co powstaje (tylko w Workspace/PanelAdmina z atrybutem Wygenerowane = true; cudzych instancji budowa NIE zmienia):
  Moduly/LogikaPanelu, LogikaTestow, SerwerTestow, KlientTestow (ModuleScript), SerwerPanelu (Script, Server), KlientPanelu (Script, Client),
  Zdalne/PanelAdmina (RemoteFunction), Sygnaly/SterowanieKlienta (BindableFunction — haczyk testowy, w wydaniu usunięty).
Atrybuty kontenera: ustawienia.json (LimitZapytanS, LimitZapisuS, MaksPrzymiarki, SlowoPotwierdzenia, …) oraz Admini —
UserId adminów: lista z ustawienia.json + konto zalogowane w Studio, które buduje pakiet + to, co już było w miejscu
(odbudowa niczego nie gubi). Właściciel miejsca jest adminem zawsze (serwer, game.CreatorId).

Zasady (wspólne miejsce Team Create): okno wybiera swiat/test_walki_roblox/cel_studio.py; KAŻDY wysyłany kod sprawdza
game.PlaceId i tryb Edit; punkty historii przed i po; nic nie jest zapisywane ani publikowane; Lighting nietknięty.
--sucho nie importuje studio_mcp ani cel_studio.
"""
import argparse
import hashlib
import json
import os
import re
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
import importlib.util as _ilu  # noqa: E402


def _modul(nazwa, sciezka):
    if nazwa in sys.modules:
        return sys.modules[nazwa]
    spec = _ilu.spec_from_file_location(nazwa, sciezka)
    m = _ilu.module_from_spec(spec)
    sys.modules[nazwa] = m
    spec.loader.exec_module(m)
    return m


PUB = _modul("publikacja_bc", os.path.join(REPO, "tools", "publikacja_bc.py"))
SL = _modul("sprawdz_luau_las_potwory", os.path.join(REPO, "swiat", "las_potwory", "sprawdz_luau.py"))  # tylko odczyt

MIEJSCE = 129485428021967  # placeId miejsca gry (to samo co swiat/test_walki_roblox/cel_studio.py)
PAKIET = "panel_admina"
ZRODLO = "swiat/panel_admina"
ZRODLA = os.path.join(TU, "zrodla")
LIMIT_ZRODLA = 199000

with open(os.path.join(TU, "ustawienia.json"), encoding="utf-8") as _f:
    U = json.load(_f)
KONTENER = U["kontener"]
ATRYBUTY = {
    "TesterPoziom": U["tester_gor"]["poziom"], "TesterRybki": U["tester_gor"]["rybki"],
    "TesterStraznicy": ",".join(U["tester_gor"]["straznicy"]), "TesterKraina": U["tester_gor"]["kraina_sprzetu"],
    "AtrybutPrzymiarki": U["atrybut_przymiarki"], "LimitZapytanS": U["limit_zapytan_s"],
    "LimitZapisuS": U["limit_zapisu_s"], "MaksPrzymiarki": U["maks_przymiarki"],
    "SlowoPotwierdzenia": U["slowo_potwierdzenia"], "WszyscyWStudio": U["wszyscy_w_studio"],
    "RangaGrupyMin": U["ranga_grupy_min"], "TekstWyjscia": U["tekst_wyjscia"],
    "TekstWyjsciaStudio": U["tekst_wyjscia_studio"],
}
ADMINI = [int(x) for x in U["admini"]]

# (plik, klasa, ścieżka w kontenerze, RunContext)
ZRODLA_PAKIETU = [
    ("LogikaPanelu.luau", "ModuleScript", "Moduly/LogikaPanelu", None),
    # narzędzia testowe (24.12.2026): strażnik Studio w środku, w opublikowanej grze nikt ich nie wczytuje
    ("LogikaTestow.luau", "ModuleScript", "Moduly/LogikaTestow", None),
    ("SerwerTestow.luau", "ModuleScript", "Moduly/SerwerTestow", None),
    ("KlientTestow.luau", "ModuleScript", "Moduly/KlientTestow", None),
    ("SerwerPanelu.server.luau", "Script", "SerwerPanelu", "Server"),
    ("KlientPanelu.client.luau", "Script", "KlientPanelu", "Client"),
]
CZYSTE = ("LogikaPanelu.luau", "LogikaTestow.luau")  # moduły bez game, workspace i czasu (sprawdza je test bez Studio)
FOLDERY = ["Moduly", "Zdalne", "Sygnaly"]
INNE = [("RemoteFunction", "Zdalne/PanelAdmina"), ("BindableFunction", "Sygnaly/SterowanieKlienta")]

# kontrola Luau (własna, ponad wspólne reguły 1–4): bez zasobów i usług spoza potrzeb panelu; logika czysta
ZAKAZANE = ["loadstring", "getfenv", "setfenv", "InvokeClient", "InsertService", "MarketplaceService",
            "DataStoreService", "HttpService", "http://", "https://", "Lighting", "rbxassetid://"]
CZYSTA = ["game", "workspace", "Instance", "task", "os.", "require", "script", "print", "warn"]

NAGLOWEK_MIEJSCA = ('if game.PlaceId ~= __MIEJSCE__ then return "STOP: inne miejsce (PlaceId " .. tostring(game.PlaceId) .. ")" end\n'
                    'if game:GetService("RunService"):IsRunning() then return "STOP: Studio jest w trybie Play — buduję tylko w trybie Edit" end\n')

START = r'''
local CH = game:GetService("ChangeHistoryService")
local H = game:GetService("HttpService")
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
-- admini: to, co już jest w miejscu + lista z ustawień + konto zalogowane w Studio (kto buduje)
local admini, byli = {}, {}
local function dodaj(v)
	local n = tonumber(v)
	if n and n > 0 and n == math.floor(n) and not byli[n] then
		byli[n] = true
		table.insert(admini, string.format("%d", n))
	end
end
for _, d in stare do
	for x in string.gmatch(tostring(d:GetAttribute("Admini") or ""), "[^,]+") do dodaj(x) end
end
for _, x in H:JSONDecode(__ADMINI__) do dodaj(x) end
local okU, uid = pcall(function() return game:GetService("StudioService"):GetUserId() end)
if okU then dodaj(uid) end
local f = stare[1]
if __SKRYPTY__ and f then
	CH:SetWaypoint(nazwa .. ": przed wgraniem skryptów")
	for i = 2, #stare do stare[i]:Destroy() end
else
	CH:SetWaypoint(nazwa .. ": przed budową")
	for _, d in stare do d:Destroy() end
	f = Instance.new("Folder")
	f.Name = nazwa
	f:SetAttribute("Wygenerowane", true)
end
f:SetAttribute("Zrodlo", "__ZRODLO__")
f:SetAttribute("Zbudowano", "__CZAS__")
f:SetAttribute("Skrot", "__SKROT__")
f:SetAttribute("Admini", table.concat(admini, ","))
for a, v in H:JSONDecode(__ATRYBUTY__) do
	f:SetAttribute(a, v)
end
for _, n in { __FOLDERY__ } do
	if not f:FindFirstChild(n) then
		local d = Instance.new("Folder")
		d.Name = n
		d.Parent = f
	end
end
for _, w in { __INNE__ } do
	local czesci = string.split(w[2], "/")
	local rodzic = f:FindFirstChild(czesci[1])
	if not rodzic:FindFirstChild(czesci[2]) then
		local o = Instance.new(w[1])
		o.Name = czesci[2]
		o.Parent = rodzic
	end
end
f.Parent = workspace
return "OK (admini: " .. #admini .. ", konto Studio: " .. (if okU then "tak" else "nie") .. ")"
'''

SKRYPT = r'''
local f = workspace:FindFirstChild("__KONTENER__")
if not f or f:GetAttribute("Wygenerowane") ~= true then return "STOP: brak kontenera" end
local sciezka = string.split("__SCIEZKA__", "/")
local rodzic = f
for i = 1, #sciezka - 1 do
	rodzic = rodzic:FindFirstChild(sciezka[i])
	if not rodzic then return "STOP: brak folderu " .. sciezka[i] end
end
local stary = rodzic:FindFirstChild(sciezka[#sciezka])
if stary then stary:Destroy() end
local s = Instance.new("__KLASA__")
s.Name = sciezka[#sciezka]
__RUNCONTEXT__
s.Source = __ZRODLO__
s.Parent = rodzic
return "OK " .. s:GetFullName() .. " (" .. #s.Source .. " znaków)"
'''

KONIEC = r'''
local f = workspace:FindFirstChild("__KONTENER__")
if not f then return "STOP: brak kontenera" end
local razem, skrypty = 0, 0
for _, d in f:GetDescendants() do
	razem += 1
	if d:IsA("LuaSourceContainer") then skrypty += 1 end
end
game:GetService("ChangeHistoryService"):SetWaypoint("__KONTENER__: zbudowano")
return "instancji: " .. razem .. ", skryptów: " .. skrypty .. ", Skrot = " .. tostring(f:GetAttribute("Skrot"))
'''


def wczytaj(sciezka):
    with open(sciezka, encoding="utf-8-sig") as f:
        return f.read().replace("\r\n", "\n")


def dlugi_napis(tekst):
    poziom = 3
    while ("]" + "=" * poziom + "]") in tekst or ("[" + "=" * poziom + "[") in tekst:
        poziom += 1
    return "[" + "=" * poziom + "[\n" + tekst + "]" + "=" * poziom + "]"


def _napis(x):
    return json.dumps(x, ensure_ascii=False)


def zrodla_pakietu():
    wynik, braki = [], []
    for plik, klasa, sciezka, kontekst in ZRODLA_PAKIETU:
        pelna = os.path.join(ZRODLA, plik)
        if not os.path.isfile(pelna):
            braki.append(plik)
            continue
        wynik.append((sciezka, klasa, kontekst, wczytaj(pelna), plik))
    if braki:
        print("BŁĄD: brak plików w zrodla/: " + ", ".join(braki))
        sys.exit(2)
    return wynik


def skrot(zrodla):
    h = hashlib.sha1(json.dumps([ATRYBUTY, ADMINI], sort_keys=True).encode("utf-8"))
    for z in zrodla:
        h.update(z[3].encode("utf-8"))
    return h.hexdigest()[:12]


def _parser():
    sciezka = os.path.join(REPO, "tools", "walka")
    if not os.path.isfile(os.path.join(sciezka, "luau_mini.py")):
        return None
    if sciezka not in sys.path:
        sys.path.insert(0, sciezka)
    try:
        import luau_mini  # noqa: E402
    except Exception:  # noqa: BLE001
        return None
    return luau_mini


def sprawdz_luau(tekst, nazwa, lm=None, czysta=False):
    """Lista błędów: bilans bloków, strażnik Studio jako pierwsza instrukcja skryptów (logika: bez strażnika, czysta),
    zakazane słowa i globalne wait/spawn/delay, `not …:IsStudio()` poza strażnikiem, składnia (luau_mini)."""
    bez_kom, bez_kom_nap = SL.rozbierz(tekst)
    bledy = SL.bilans(bez_kom_nap, nazwa)
    if not czysta:
        bledy += SL.straznik(tekst, nazwa)
    for z in ZAKAZANE:
        if z in bez_kom:
            bledy.append("%s: zakazane „%s”" % (nazwa, z))
    for w in ("wait", "spawn", "delay"):
        for m in re.finditer(r"(?<![.:\w])%s\s*\(" % w, bez_kom_nap):
            bledy.append("%s:%d: globalne `%s(` — użyj task.%s" % (nazwa, bez_kom_nap.count("\n", 0, m.start()) + 1, w, w))
    if czysta:
        for z in CZYSTA:
            if re.search(r"(?<![\w.])%s" % re.escape(z), bez_kom_nap):
                bledy.append("%s: logika ma być czysta — bez „%s”" % (nazwa, z))
    if lm is not None:
        try:
            lm.Parser(tekst, nazwa, lm.Interpreter()).program()
        except lm.BladSkladni as e:
            bledy.append("%s: składnia (luau_mini): %s" % (nazwa, e))
    return bledy


def sprawdz_offline(zrodla, wypisz=True):
    lm = _parser()
    bledy = []
    for sciezka, klasa, kontekst, tekst, plik in zrodla:
        bledy += sprawdz_luau(tekst, "zrodla/" + plik, lm, czysta=(plik in CZYSTE))
        if len(tekst) > LIMIT_ZRODLA:
            bledy.append("%s ma %d znaków (limit Source 200 000)" % (plik, len(tekst)))
        # wydanie: po zdjęciu strażnika nic nie może wyłączać panelu poza Studio
        try:
            PUB.wydanie_zrodla(tekst, plik, PUB.haczyki_testowe(PAKIET))
        except PUB.BladWydania as e:
            bledy.append("wydanie %s: %s" % (plik, e))
    if wypisz:
        print("kontrola Luau: %d plików, %s%s" % (len(zrodla), "OK" if not bledy else "BŁĘDY: %d" % len(bledy),
                                                 " (z parserem luau_mini)" if lm else " (bez parsera)"))
        for b in bledy:
            print("  " + b)
    return bledy


def kod_start(usun=False, skrypty=False, czas="", skr=""):
    return (START.replace("__KONTENER__", KONTENER).replace("__USUN__", "true" if usun else "false")
            .replace("__SKRYPTY__", "true" if skrypty else "false")
            .replace("__ZRODLO__", ZRODLO).replace("__CZAS__", czas).replace("__SKROT__", skr)
            .replace("__ATRYBUTY__", _napis(json.dumps(ATRYBUTY, ensure_ascii=False)))
            .replace("__ADMINI__", _napis(json.dumps(ADMINI)))
            .replace("__FOLDERY__", ", ".join(_napis(x) for x in FOLDERY))
            .replace("__INNE__", ", ".join("{%s, %s}" % (_napis(k), _napis(p)) for k, p in INNE)))


def kod_skryptu(sciezka, klasa, kontekst, tekst):
    kod = (SKRYPT.replace("__KONTENER__", KONTENER).replace("__SCIEZKA__", sciezka).replace("__KLASA__", klasa)
           .replace("__RUNCONTEXT__", "s.RunContext = Enum.RunContext.%s" % kontekst if kontekst else ""))
    return kod.replace("__ZRODLO__", dlugi_napis(tekst))


def kod_konca():
    return KONIEC.replace("__KONTENER__", KONTENER)


def wszystkie_kody():
    """Kod wysyłany do Studio (bez skryptów) — do --sucho i do testu parsowania."""
    return {"start": kod_start(czas="x", skr="x"), "skrypty": kod_start(skrypty=True, czas="x", skr="x"),
            "usun": kod_start(True), "koniec": kod_konca()}


def main():
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Panel admina: Workspace/PanelAdmina")
    ap.add_argument("--sucho", action="store_true", help="bez Studio: sprawdź źródła, pokaż plan")
    ap.add_argument("--skrypty", action="store_true", help="tylko moduł, skrypty i atrybuty (kontener zostaje)")
    ap.add_argument("--usun", action="store_true", help="usuń Workspace/PanelAdmina")
    ap.add_argument("--studio", default=None, help="studio_id (gdy otwartych jest kilka okien Studio)")
    PUB.dodaj_flage(ap)
    a = ap.parse_args()

    zrodla, skr = [], ""
    if not a.usun:
        zrodla = zrodla_pakietu()
        if sprawdz_offline(zrodla):
            sys.exit("BŁĄD: kontrola Luau")
        skr = skrot(zrodla)
        zrodla = PUB.wydanie(zrodla, PAKIET, a.publikacja, tekst=3, nazwa=0)
        print("Kontener: Workspace/%s · Skrot: %s · placeId %d · admini z ustawień: %d" % (KONTENER, skr, MIEJSCE,
                                                                                         len(ADMINI)))
        print("  atrybuty: %s" % json.dumps(ATRYBUTY, ensure_ascii=False))
        for klasa, sciezka in INNE:
            print("  %-26s → %s" % (sciezka, klasa))
        for sciezka, klasa, kontekst, tekst, plik in zrodla:
            print("  %-26s → %s%s, zrodla/%s (%d znaków)" % (sciezka, klasa, " [RunContext=%s]" % kontekst if kontekst else "",
                                                           plik, len(tekst)))
        kody = wszystkie_kody()
        print("  kod wysyłany do Studio: %s" % ", ".join("%s %d zn." % (k, len(v)) for k, v in kody.items()))
    if a.sucho:
        print("sucho: OK (Studio nieużywane)")
        return

    for _s in (os.path.join(REPO, "tools"), os.path.join(REPO, "swiat", "test_walki_roblox")):
        if _s not in sys.path:
            sys.path.insert(0, _s)
    from cel_studio import MIEJSCE as MIEJSCE_GRY, wybierz_studio  # noqa: E402
    from studio_mcp import StudioMCP, StudioError  # noqa: E402
    if MIEJSCE_GRY != MIEJSCE:
        sys.exit("BŁĄD: placeId w cel_studio.py (%s) ≠ %s — przerywam" % (MIEJSCE_GRY, MIEJSCE))
    try:
        with StudioMCP() as s:
            s.studios(wait=15)
            sid = wybierz_studio(s, a.studio)
            stan = s.call("get_studio_state", {"studio_id": sid})["text"]
            if "Current Studio Mode: Edit" not in stan:
                sys.exit("Studio nie jest w trybie Edit — zatrzymaj Play i spróbuj ponownie.\n" + stan)

            def wykonaj(kod):
                kod = NAGLOWEK_MIEJSCA.replace("__MIEJSCE__", str(MIEJSCE)) + kod
                r = s.call("execute_luau", {"code": kod, "datamodel_type": "Edit", "studio_id": sid}, timeout=240)
                if r["is_error"]:
                    raise StudioError(r["text"][:3000])
                w = r["text"].strip()
                if w.startswith("STOP"):
                    print(w)
                    sys.exit(2)
                return w

            t0 = time.time()
            wynik = wykonaj(kod_start(a.usun, a.skrypty, time.strftime("%Y-%m-%dT%H:%M:%S"), skr))
            print("start:", wynik)
            if a.usun or not wynik.startswith("OK"):
                return
            for sciezka, klasa, kontekst, tekst, plik in zrodla:
                print("  skrypt:", wykonaj(kod_skryptu(sciezka, klasa, kontekst, tekst)))
            print("  wydanie:", wykonaj(PUB.kod_kontenera(KONTENER, PAKIET, a.publikacja)))
            print("gotowe: %s (%.0f s)" % (wykonaj(kod_konca()), time.time() - t0))
    except StudioError as e:
        sys.exit("BŁĄD Studio: %s" % e)


if __name__ == "__main__":
    main()
