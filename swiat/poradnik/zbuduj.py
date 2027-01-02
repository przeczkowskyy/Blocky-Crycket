#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Buduje w Roblox Studio kontener Workspace/Poradnik — poradnik v3 (prowadzenie za rękę, Karol 2.01.2027).
Od 15.12.2026 (D-280) do wydania: poradnik dostaje każdy nowy gracz; konto, na którym otwarte jest Studio przy budowie,
dostaje tylko „od nowa” w Studio (PoradnikOdNowa).

    python -B swiat/poradnik/zbuduj.py --sucho        # bez Studio: dane, źródła, plan budowy
    python -B swiat/poradnik/zbuduj.py                # buduje / odbudowuje kontener (Studio w trybie Edit)
    python -B swiat/poradnik/zbuduj.py --skrypty      # tylko moduły i skrypty (atrybuty kontenera zostają)
    python -B swiat/poradnik/zbuduj.py --od-nowa      # + PoradnikOdNowa = true (każde wejście od zera; domyślne przy 1. budowie)
    python -B swiat/poradnik/zbuduj.py --bez-od-nowa  # PoradnikOdNowa = false (postęp z profilu, poradnik raz)
    python -B swiat/poradnik/zbuduj.py --usun         # usuwa Workspace/Poradnik (gra wraca do stanu sprzed pakietu)
    python -B swiat/poradnik/zbuduj.py --studio <studio_id>
    python -B swiat/poradnik/zbuduj.py --skrypty --publikacja   # wersja do wydania (robi to tools/publikacja_bc.py)

Co powstaje (tylko Workspace/Poradnik z atrybutem Wygenerowane = true; cudzych obiektów budowa NIE zmienia):
  Moduly/DanePoradnika, Moduly/LogikaPoradnika      ModuleScript (DanePoradnika wygenerowany przez dane.py)
  Moduly/Prowadzenie                                ModuleScript (v3: bieg za królem, przelot przez miasteczko; u gracza)
  Moduly/RigKrola, Moduly/RigNpc, Moduly/LogikaNpc  kopie z swiat/brama_klodka i swiat/npc_gra (król przy celach)
  SerwerPoradnika (RunContext = Server), KlientPoradnika (RunContext = Client)
  Zdalne/ZdarzeniaPoradnika (RemoteEvent), Sygnaly/SterowanieProby i SterowanieProbyKlienta (BindableFunction — próby;
  w wydaniu usunięte)
Atrybuty kontenera: Wygenerowane, Zrodlo, Zbudowano, Skrot, PoradnikOdNowa i OdNowaDlaGracza — numer konta zalogowanego
w Studio (StudioService:GetUserId() w Luau wysłanym przez MCP, który działa jak wtyczka); dawny TylkoDlaGracza budowa
zdejmuje. Numer NIE przechodzi przez ten skrypt: Luau ustawia atrybut i odpowiada tylko „konto ustawione: tak/nie” — nie
ma go w repozytorium ani w logach. --publikacja (tools/publikacja_bc.json): źródła bez strażnika Studio i bez bloków
prób, bez haczyków testowych, bez numeru konta (atrybut zdjęty; --skrypty bez --publikacja ustawia go z powrotem).

Zasady (wspólne miejsce Team Create): KAŻDY wysyłany kod sprawdza game.PlaceId i tryb Edit; obiekt o tej nazwie bez
atrybutu Wygenerowane → STOP; punkty historii przed i po; nic nie jest zapisywane ani publikowane, Lighting nietknięty.
"""
import argparse
import importlib.util
import os
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if not sys.path or sys.path[0] != TU:
    sys.path.insert(0, TU)
import dane as DANE  # noqa: E402


def _modul(nazwa, sciezka):
    spec = importlib.util.spec_from_file_location(nazwa, sciezka)
    m = importlib.util.module_from_spec(spec)
    sys.modules[nazwa] = m
    spec.loader.exec_module(m)
    return m


PUB = _modul("publikacja_bc", os.path.join(REPO, "tools", "publikacja_bc.py"))
PRZ = DANE.USTAWIENIA["proby"]

MIEJSCE = 129485428021967
KONTENER = DANE.USTAWIENIA["kontener"]
ZRODLO = "swiat/poradnik"
ZRODLA = os.path.join(TU, "zrodla")
STRAZNIK = 'if not game:GetService("RunService"):IsStudio() then'
LIMIT_ZRODLA = 199000

# (plik, klasa, ścieżka w kontenerze, RunContext); plik z „/” = ścieżka względem repozytorium (moduły innych pakietów)
SKRYPTY = [
    ("DanePoradnika.luau", "ModuleScript", "Moduly/DanePoradnika", None),
    ("LogikaPoradnika.luau", "ModuleScript", "Moduly/LogikaPoradnika", None),
    ("Prowadzenie.luau", "ModuleScript", "Moduly/Prowadzenie", None),  # v3: bieg za królem i przelot (u gracza)
    ("swiat/brama_klodka/zrodla/RigKrola.luau", "ModuleScript", "Moduly/RigKrola", None),
    ("swiat/npc_gra/zrodla/LogikaNpc.luau", "ModuleScript", "Moduly/LogikaNpc", None),
    ("swiat/npc_gra/zrodla/RigNpc.luau", "ModuleScript", "Moduly/RigNpc", None),
    ("SerwerPoradnika.server.luau", "Script", "SerwerPoradnika", "Server"),
    ("KlientPoradnika.client.luau", "Script", "KlientPoradnika", "Client"),
    ("KrolPortalu.client.luau", "Script", "KrolPortalu", "Client"),  # D-292: król przy gnieździe portalu
]
FOLDERY = ["Moduly", "Zdalne", "Sygnaly"]
INNE = [
    ("RemoteEvent", "Zdalne/ZdarzeniaPoradnika"),
    ("BindableFunction", "Sygnaly/" + PRZ["serwer"]),
    ("BindableFunction", "Sygnaly/" + PRZ["klient"]),
]

NAGLOWEK = ('if game.PlaceId ~= %d then return "STOP: inne miejsce (PlaceId " .. tostring(game.PlaceId) .. ")" end\n'
            'if game:GetService("RunService"):IsRunning() then return "STOP: Studio jest w trybie Play — buduję tylko w trybie Edit" end\n'
            % MIEJSCE)

# konto: numer zostaje w Studio (atrybut), odpowiedź mówi tylko „tak/nie”
KONTO = r'''
local okK, konto = pcall(function() return game:GetService("StudioService"):GetUserId() end)
if okK and type(konto) == "number" and konto > 0 then
	f:SetAttribute("__ATR_KONTA__", konto)
end
local ustawione = type(f:GetAttribute("__ATR_KONTA__")) == "number"
f:SetAttribute("__ATR_STAREGO__", nil)
'''
# wydanie: bez numeru konta w opublikowanym miejscu („od nowa” i tak działa tylko w Studio)
KONTO_WYDANIE = r'''
f:SetAttribute("__ATR_KONTA__", nil)
f:SetAttribute("__ATR_STAREGO__", nil)
local ustawione = false
'''

START = r'''
local CH = game:GetService("ChangeHistoryService")
local nazwa = "__KONTENER__"
local stary = workspace:FindFirstChild(nazwa)
if stary and stary:GetAttribute("Wygenerowane") ~= true then
	return "STOP: w Workspace jest już obiekt '" .. nazwa .. "' bez atrybutu Wygenerowane — nie ruszam cudzej pracy"
end
local odNowa = __OD_NOWA__
if odNowa == nil then
	if stary then odNowa = stary:GetAttribute("__ATR_OD_NOWA__") else odNowa = true end
end
CH:SetWaypoint(nazwa .. ": przed " .. (if __USUN__ then "usunięciem" else "budową"))
if stary then stary:Destroy() end
if __USUN__ then
	CH:SetWaypoint(nazwa .. ": usunięto")
	return "OK usunięto"
end
local f = Instance.new("Folder")
f.Name = nazwa
f:SetAttribute("Wygenerowane", true)
f:SetAttribute("Zrodlo", "__ZRODLO__")
f:SetAttribute("Zbudowano", "__CZAS__")
f:SetAttribute("Skrot", "__SKROT__")
f:SetAttribute("__ATR_OD_NOWA__", odNowa == true)
for _, n in { __FOLDERY__ } do
	local d = Instance.new("Folder")
	d.Name = n
	d.Parent = f
end
for _, w in { __INNE__ } do
	local o = Instance.new(w[1])
	local sciezka = string.split(w[2], "/")
	o.Name = sciezka[#sciezka]
	o.Parent = f:FindFirstChild(sciezka[1])
end
__KONTO__
f.Parent = workspace
return "OK (konto ustawione: " .. (if ustawione then "tak" else "NIE") .. ", od nowa: " .. tostring(odNowa == true) .. ")"
'''

ATRYBUTY = r'''
local f = workspace:FindFirstChild("__KONTENER__")
if not f or f:GetAttribute("Wygenerowane") ~= true then return "STOP: brak kontenera — zbuduj całość" end
game:GetService("ChangeHistoryService"):SetWaypoint("__KONTENER__: przed wymianą skryptów")
f:SetAttribute("Skrot", "__SKROT__")
f:SetAttribute("Zbudowano", "__CZAS__")
if __OD_NOWA__ ~= nil then f:SetAttribute("__ATR_OD_NOWA__", __OD_NOWA__) end
__KONTO__
return "OK (konto ustawione: " .. (if ustawione then "tak" else "NIE") .. ", od nowa: " .. tostring(f:GetAttribute("__ATR_OD_NOWA__")) .. ")"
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
game:GetService("ChangeHistoryService"):SetWaypoint("__KONTENER__: __PUNKT__")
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


def luau_napis(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def zrodla_pakietu():
    wynik, braki = [], []
    for plik, klasa, sciezka, kontekst in SKRYPTY:
        pelna = os.path.join(REPO, *plik.split("/")) if "/" in plik else os.path.join(ZRODLA, plik)
        if not os.path.isfile(pelna):
            braki.append(plik)
            continue
        wynik.append((sciezka, klasa, kontekst, wczytaj(pelna), plik))
    if braki:
        sys.exit("BŁĄD: brak plików: " + ", ".join(braki))
    return wynik


def sprawdz_offline(zrodla):
    ok, D = DANE.aktualny()
    print("dane.py --sprawdz: %s (skrót %s, przypadków wzorcowych %d)" % ("aktualny" if ok else "NIEAKTUALNY", D["skrot"],
                                                                         len(D["przypadki"])))
    if not ok:
        sys.exit("BŁĄD: zrodla/DanePoradnika.luau nieaktualny — uruchom python -B swiat/poradnik/dane.py")
    for sciezka, klasa, kontekst, tekst, plik in zrodla:
        if len(tekst) > LIMIT_ZRODLA:
            sys.exit("BŁĄD: %s ma %d znaków (limit Source 200 000)" % (sciezka, len(tekst)))
        if kontekst and STRAZNIK not in tekst.split("]]", 1)[-1].lstrip()[:len(STRAZNIK) + 2]:
            sys.exit("BŁĄD: %s (%s) nie zaczyna się od strażnika Studio" % (sciezka, plik))
    return D


def podstaw(kod, D, usun=False, od_nowa=None, czas="", skrot="", publikacja=False):
    A = D["atrybuty"]
    on = "nil" if od_nowa is None else ("true" if od_nowa else "false")
    return (kod.replace("__KONTO__", KONTO_WYDANIE if publikacja else KONTO).replace("__KONTENER__", KONTENER)
            .replace("__USUN__", "true" if usun else "false")
            .replace("__OD_NOWA__", on).replace("__ATR_OD_NOWA__", A["od_nowa"]).replace("__ATR_KONTA__", A["konto"])
            .replace("__ATR_STAREGO__", A["stare_konto"])
            .replace("__ZRODLO__", ZRODLO).replace("__CZAS__", czas).replace("__SKROT__", skrot)
            .replace("__FOLDERY__", ", ".join(luau_napis(x) for x in FOLDERY))
            .replace("__INNE__", ", ".join("{%s, %s}" % (luau_napis(k), luau_napis(p)) for k, p in INNE)))


def kod_skryptu(sciezka, klasa, kontekst, tekst):
    kod = (SKRYPT.replace("__KONTENER__", KONTENER).replace("__SCIEZKA__", sciezka).replace("__KLASA__", klasa)
           .replace("__RUNCONTEXT__", "s.RunContext = Enum.RunContext.%s" % kontekst if kontekst else ""))
    return kod.replace("__ZRODLO__", dlugi_napis(tekst))


def wszystkie_kody(D):
    """Kod wysyłany do Studio (bez skryptów) — do testu parsowania."""
    return {"start": podstaw(START, D, czas="x", skrot="x"), "usun": podstaw(START, D, usun=True),
            "atrybuty": podstaw(ATRYBUTY, D, od_nowa=True, czas="x", skrot="x"),
            "atrybuty_wydanie": podstaw(ATRYBUTY, D, czas="x", skrot="x", publikacja=True),
            "wydanie": PUB.kod_kontenera(KONTENER, "poradnik", True),
            "koniec": KONIEC.replace("__KONTENER__", KONTENER).replace("__PUNKT__", "zbudowano")}


def main():
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Buduje kontener Workspace/Poradnik w Roblox Studio (poradnik v2)")
    ap.add_argument("--sucho", action="store_true", help="bez Studio: sprawdź dane i źródła, pokaż plan")
    ap.add_argument("--skrypty", action="store_true", help="tylko moduły i skrypty do istniejącego kontenera")
    ap.add_argument("--usun", action="store_true", help="usuń Workspace/Poradnik")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--od-nowa", action="store_true", help="PoradnikOdNowa = true (każde wejście od zera)")
    g.add_argument("--bez-od-nowa", action="store_true", help="PoradnikOdNowa = false (postęp z profilu)")
    PUB.dodaj_flage(ap)
    ap.add_argument("--studio", default=None, help="studio_id (gdy otwartych jest kilka okien Studio)")
    a = ap.parse_args()
    od_nowa = True if a.od_nowa else (False if a.bez_od_nowa else None)

    zrodla, D = [], DANE.dane_z_przypadkami()
    if not a.usun:
        zrodla = zrodla_pakietu()
        D = sprawdz_offline(zrodla)  # strażnik Studio sprawdzany w oryginale, przed wersją do wydania
        zrodla = PUB.wydanie(zrodla, "poradnik", a.publikacja, tekst=3, nazwa=4)
        print("Kontener: Workspace/%s · placeId %d · skryptów i modułów: %d" % (KONTENER, MIEJSCE, len(zrodla)))
        for sciezka, klasa, kontekst, tekst, plik in zrodla:
            print("  %-26s → %s%s, %s (%d znaków)" % (sciezka, klasa, " [RunContext=%s]" % kontekst if kontekst else "", plik, len(tekst)))
        for klasa, sciezka in INNE:
            print("  %-26s → %s" % (sciezka, klasa))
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
                sys.exit("Studio nie jest w trybie Edit — zatrzymaj Play i spróbuj ponownie.")

            def wykonaj(kod):
                r = s.call("execute_luau", {"code": NAGLOWEK + kod, "datamodel_type": "Edit", "studio_id": sid}, timeout=240)
                if r["is_error"]:
                    raise StudioError(r["text"][:3000])
                w = r["text"].strip()
                if w.startswith("STOP"):
                    print(w)
                    sys.exit(2)
                return w

            t0 = time.time()
            czas = time.strftime("%Y-%m-%dT%H:%M:%S")
            if a.skrypty:
                print("atrybuty:", wykonaj(podstaw(ATRYBUTY, D, od_nowa=od_nowa, czas=czas, skrot=D["skrot"],
                                                   publikacja=a.publikacja)))
            else:
                print("start:", wykonaj(podstaw(START, D, usun=a.usun, od_nowa=od_nowa, czas=czas,
                                                skrot="" if a.usun else D["skrot"], publikacja=a.publikacja)))
                if a.usun:
                    return
            for sciezka, klasa, kontekst, tekst, plik in zrodla:
                print("  skrypt:", wykonaj(kod_skryptu(sciezka, klasa, kontekst, tekst)))
            print("  wydanie:", wykonaj(PUB.kod_kontenera(KONTENER, "poradnik", a.publikacja)))
            print("gotowe: %s (%.0f s)" % (wykonaj(KONIEC.replace("__KONTENER__", KONTENER).replace(
                "__PUNKT__", "skrypty wymienione" if a.skrypty else "zbudowano")), time.time() - t0))
    except StudioError as e:
        sys.exit("BŁĄD Studio: %s" % e)


if __name__ == "__main__":
    main()
