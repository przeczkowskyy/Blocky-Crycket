#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Buduje w Roblox Studio kontener Workspace/Kuznia — serwer kuźni (D-214, etap 1: składniki z potworów i wykuwanie).
Bez części w świecie (kuźnia i kowal stoją w Workspace/KowalProba). Status: propozycja (README.md).

    python -B swiat/kuznia/zbuduj.py --sucho      # bez Studio: dane, kontrola Luau, strażniki, plan budowy
    python -B swiat/kuznia/zbuduj.py              # buduje / odbudowuje kontener (Studio w trybie Edit)
    python -B swiat/kuznia/zbuduj.py --skrypty    # tylko moduły i skrypty do istniejącego kontenera
    python -B swiat/kuznia/zbuduj.py --usun       # usuwa Workspace/Kuznia (gra wraca do stanu sprzed pakietu)
    python -B swiat/kuznia/zbuduj.py --studio <studio_id>

Co powstaje (tylko w Workspace/Kuznia z atrybutem Wygenerowane = true; cudzych obiektów budowa NIE zmienia):
  Moduly/DaneKuzni (wygenerowany przez dane.py), Moduly/LogikaKuzni   ModuleScript
  SerwerKuzni (Script, RunContext = Server) — kuźnia i enchanter (etap 2)
  KlientScenekKuzni (Script, RunContext = Client) — scenki kowala i maga u graczy w pobliżu (etap 2)
  Sygnaly/SterowanieSerwera (BindableFunction — haczyki testowe)
W Play serwer sam tworzy ReplicatedStorage/Kuznia (RemoteFunction z dzieckiem Scenka) i ReplicatedStorage/Enchanter
(RemoteFunction); klient scenek składa efekty lokalnie (Workspace/KuzniaScenka_*, znika po scenie) — w trybie Edit nic poza
kontenerem. Zasady wspólnego miejsca jak w swiat/kowal_proba/zbuduj.py: placeId gry, tylko tryb Edit, tylko własny
kontener, punkty historii przed i po, bez zapisu, publikacji i Lighting. --sucho nie łączy się ze Studio.
"""
import argparse
import os
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
import importlib.util as _ilu  # noqa: E402 — --publikacja: wersja do wydania (tools/publikacja_bc.py)
_spec = _ilu.spec_from_file_location("publikacja_bc", os.path.join(REPO, "tools", "publikacja_bc.py"))
PUB = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(PUB)
if not sys.path or sys.path[0] != TU:
    sys.path.insert(0, TU)
import dane as DANE  # noqa: E402

MIEJSCE = 129485428021967
STRAZNIK = 'if not game:GetService("RunService"):IsStudio() then'
LIMIT_ZRODLA = 199000
ZRODLO = "swiat/kuznia"
ZRODLA = os.path.join(TU, "zrodla")
KONTENER = "Kuznia"

SKRYPTY = [
    ("DaneKuzni.luau", "ModuleScript", "Moduly/DaneKuzni", None),
    ("DaneKuzniPrzypadki.luau", "ModuleScript", "Moduly/DaneKuzniPrzypadki", None),
    ("DaneKuzniPrzypadki2.luau", "ModuleScript", "Moduly/DaneKuzniPrzypadki2", None),
    ("LogikaKuzni.luau", "ModuleScript", "Moduly/LogikaKuzni", None),
    ("SerwerKuzni.server.luau", "Script", "SerwerKuzni", "Server"),
    ("KlientScenekKuzni.client.luau", "Script", "KlientScenekKuzni", "Client"),
]
FOLDERY = ["Moduly", "Sygnaly"]
INNE = [("BindableFunction", "Sygnaly/SterowanieSerwera")]

NAGLOWEK_MIEJSCA = ('if game.PlaceId ~= __MIEJSCE__ then return "STOP: inne miejsce (PlaceId " .. tostring(game.PlaceId) .. ")" end\n'
                    'if game:GetService("RunService"):IsRunning() then return "STOP: Studio jest w trybie Play — buduję tylko w trybie Edit" end\n')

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
for _, n in { __FOLDERY__ } do
	local d = Instance.new("Folder")
	d.Name = n
	d.Parent = f
end
for _, w in { __INNE__ } do
	local czesci = string.split(w[2], "/")
	local o = Instance.new(w[1])
	o.Name = czesci[2]
	o.Parent = f:FindFirstChild(czesci[1])
end
f.Parent = workspace
return "OK"
'''

SKRYPT = r'''
local f = workspace:FindFirstChild("__KONTENER__")
if not f or f:GetAttribute("Wygenerowane") ~= true then
	return "STOP: brak kontenera"
end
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
game:GetService("ChangeHistoryService"):SetWaypoint("__KONTENER__: __PUNKT_HISTORII__")
local uwaga = if skrypty ~= __OCZEKIWANE__ then " | UWAGA: skryptów " .. skrypty .. " zamiast __OCZEKIWANE__" else ""
return "instancji: " .. razem .. ", skryptów: " .. skrypty .. ", Skrot = " .. tostring(f:GetAttribute("Skrot")) .. uwaga
'''


def wczytaj(sciezka):
    with open(sciezka, encoding="utf-8-sig") as f:
        return f.read().replace("\r\n", "\n")


def dlugi_napis(tekst):
    poziom = 3
    while ("]" + "=" * poziom + "]") in tekst or ("[" + "=" * poziom + "[") in tekst:
        poziom += 1
    return "[" + "=" * poziom + "[\n" + tekst + "]" + "=" * poziom + "]"


def _napis(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def zrodla_pakietu():
    wynik = []
    for plik, klasa, sciezka, kontekst in SKRYPTY:
        pelna = os.path.join(ZRODLA, plik)
        if not os.path.isfile(pelna):
            sys.exit("BŁĄD: brak pliku zrodla/%s" % plik)
        wynik.append((sciezka, klasa, kontekst, wczytaj(pelna), plik))
    return wynik


def sprawdz_offline(zrodla):
    ok, D = DANE.aktualny()
    print("dane.py --sprawdz: %s (skrót %s, przypadków %d)" % ("aktualne" if ok else "NIEAKTUALNE", D["skrot"],
                                                              len(D["przypadki"])))
    if not ok:
        sys.exit("BŁĄD: DaneKuzni.luau nieaktualny — uruchom python -B swiat/kuznia/dane.py")
    if D["kontener"] != KONTENER:
        sys.exit("BŁĄD: D.kontener (%s) ≠ %s" % (D["kontener"], KONTENER))
    sys.path.insert(0, os.path.join(TU, "testy"))
    import test_kuzni as TK  # noqa: E402
    bledy = []
    for sciezka, klasa, kontekst, tekst, plik in zrodla:
        bledy += TK.sprawdz_luau(tekst, plik)
        if len(tekst) > LIMIT_ZRODLA:
            bledy.append("%s ma %d znaków (limit Source 200 000)" % (plik, len(tekst)))
    print("kontrola Luau: %d plików, %s%s" % (len(zrodla), "OK" if not bledy else "BŁĘDY: %d" % len(bledy),
                                             " (z parserem luau_mini)" if TK.LM else " (bez parsera)"))
    if bledy:
        for b in bledy:
            print("  " + b)
        sys.exit("BŁĄD: kontrola Luau")
    return D


def kod_start(usun=False, czas="", skrot=""):
    return (START.replace("__KONTENER__", KONTENER).replace("__USUN__", "true" if usun else "false")
            .replace("__ZRODLO__", ZRODLO).replace("__CZAS__", czas).replace("__SKROT__", skrot)
            .replace("__FOLDERY__", ", ".join(_napis(x) for x in FOLDERY))
            .replace("__INNE__", ", ".join("{%s, %s}" % (_napis(k), _napis(p)) for k, p in INNE)))


def kod_skryptu(sciezka, klasa, kontekst, tekst):
    kod = (SKRYPT.replace("__KONTENER__", KONTENER).replace("__SCIEZKA__", sciezka).replace("__KLASA__", klasa)
           .replace("__RUNCONTEXT__", "s.RunContext = Enum.RunContext.%s" % kontekst if kontekst else ""))
    return kod.replace("__ZRODLO__", dlugi_napis(tekst))


def kod_konca(punkt_historii="zbudowano"):
    return (KONIEC.replace("__KONTENER__", KONTENER).replace("__OCZEKIWANE__", str(len(SKRYPTY)))
            .replace("__PUNKT_HISTORII__", punkt_historii))


def main():
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Buduje kontener Workspace/Kuznia w Roblox Studio")
    ap.add_argument("--sucho", action="store_true", help="bez Studio: sprawdź dane i źródła, pokaż plan")
    ap.add_argument("--skrypty", action="store_true", help="tylko moduły i skrypty do istniejącego kontenera")
    ap.add_argument("--usun", action="store_true", help="usuń Workspace/Kuznia")
    ap.add_argument("--studio", default=None, help="studio_id (gdy otwartych jest kilka okien Studio)")
    PUB.dodaj_flage(ap)
    a = ap.parse_args()

    if a.usun:
        zrodla, D = [], None
    else:
        zrodla = zrodla_pakietu()
        D = sprawdz_offline(zrodla)
        zrodla = PUB.wydanie(zrodla, "kuznia", a.publikacja, tekst=3, nazwa=0)
        print("Kontener: Workspace/%s · Skrot danych: %s · placeId %d" % (KONTENER, D["skrot"], MIEJSCE))
        for sciezka, klasa, kontekst, tekst, plik in zrodla:
            print("  %-28s → %s%s, zrodla/%s (%d znaków)" % (sciezka, klasa, " [RunContext=%s]" % kontekst if kontekst else "",
                                                           plik, len(tekst)))
        for klasa, sciezka in INNE:
            print("  %-28s → %s" % (sciezka, klasa))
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

            def wyslij_skrypty():
                for sciezka, klasa, kontekst, tekst, plik in zrodla:
                    print("  skrypt:", wykonaj(kod_skryptu(sciezka, klasa, kontekst, tekst)))

            t0 = time.time()
            if a.skrypty:
                wykonaj('local f = workspace:FindFirstChild("%s") if not f or f:GetAttribute("Wygenerowane") ~= true '
                        'then return "STOP: brak kontenera — zbuduj całość" end '
                        'game:GetService("ChangeHistoryService"):SetWaypoint("%s: przed wymianą skryptów") '
                        'f:SetAttribute("Skrot", "%s") return "OK"' % (KONTENER, KONTENER, D["skrot"]))
                wyslij_skrypty()
                print("  wydanie:", wykonaj(PUB.kod_kontenera("Kuznia", "kuznia", a.publikacja)))
                print("gotowe: %s (%.0f s)" % (wykonaj(kod_konca("skrypty wymienione")), time.time() - t0))
                return
            wynik = wykonaj(kod_start(a.usun, time.strftime("%Y-%m-%dT%H:%M:%S"), "" if a.usun else D["skrot"]))
            print("start:", wynik)
            if a.usun or wynik != "OK":
                return
            wyslij_skrypty()
            print("  wydanie:", wykonaj(PUB.kod_kontenera("Kuznia", "kuznia", a.publikacja)))
            print("gotowe: %s (%.0f s)" % (wykonaj(kod_konca()), time.time() - t0))
    except StudioError as e:
        sys.exit("BŁĄD Studio: %s" % e)


if __name__ == "__main__":
    main()
