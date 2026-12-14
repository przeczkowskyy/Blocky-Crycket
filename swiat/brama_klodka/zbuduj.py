#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Buduje w Roblox Studio kontener Workspace/BramaKlodka — Brama Leśna z kłódką i kluczem (D-170): serwer (klucz, otwarcie,
zapis w profilu), klient (łańcuchy, kłódka, podpowiedź przytrzymaj E, wyskok z kluczem) i scenka kinowa.

    python -B swiat/brama_klodka/zbuduj.py --sucho       # bez Studio: dane, kontrola Luau, plan
    python -B swiat/brama_klodka/zbuduj.py               # buduje / odbudowuje kontener (Studio w trybie Edit)
    python -B swiat/brama_klodka/zbuduj.py --skrypty     # tylko moduły i skrypty (kontener zostaje)
    python -B swiat/brama_klodka/zbuduj.py --usun        # usuwa Workspace/BramaKlodka
    python -B swiat/brama_klodka/zbuduj.py --studio <studio_id>   # gdy otwartych jest kilka okien Studio
    python -B swiat/brama_klodka/zbuduj.py --publikacja --studio <id>   # bez strażnika Studio (do opublikowania gry)
    python -B swiat/brama_klodka/zbuduj.py --scenka-pawla [--usun-scenke-pawla]   # scenka króla Pawła w Studio:
                                     # porównanie z repo (sumy) i — po potwierdzeniu flagą — usunięcie obu skryptów

Model bramy (skrzydła osobno) to osobny krok: swiat/brama_klodka/przebuduj_brame.py (z swiat/miasteczko_bazar).

Co powstaje (tylko w Workspace/BramaKlodka z atrybutem Wygenerowane = true; cudzych obiektów budowa NIE zmienia):
  Moduly/DaneBramy, Moduly/LogikaBramy, Moduly/ScenkaBramy   ModuleScript
  Moduly/KrolBramy, Moduly/RigKrola                          ModuleScript — król i scenka „król daje klucz”
  Moduly/RigNpc, Moduly/LogikaNpc                            kopie z swiat/npc_gra/zrodla (składanie i ruch rigu NPC)
  atrybut ScenkaZawsze = false — od 14.12.2026 (Karol: „król do bram pojawia się za każdym razem, jak wchodzę do gry”)
  brama w Studio działa jak w grze: scenka króla raz, stan bramy z profilu; tryb próby (scenka przy każdym wejściu,
  bez zapisu w profilu, życzenie Pawła z 29.11) tylko z flagą --scenka-zawsze; poza Studio tryb próby się nie włącza
  SerwerBramy (RunContext = Server), KlientBramy (RunContext = Client)
  Zdalne/ZdarzeniaBramy          RemoteEvent (serwer → klient: klucz, scenka, odmowa; klient → serwer: otworz)
  Sygnaly/SterowanieSerwera, SterowanieKlienta   BindableFunction — haczyki testowe
Zasady (wspólne miejsce Team Create): KAŻDY wysyłany kod sprawdza game.PlaceId == 129485428021967 i tryb Edit; obiekt
o tej nazwie bez atrybutu Wygenerowane → STOP; punkty historii przed i po; nic nie jest zapisywane ani publikowane,
Lighting nietknięty. --sucho nie importuje studio_mcp ani cel_studio.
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
if not sys.path or sys.path[0] != TU:  # własny folder pierwszy (w repo jest kilka zbuduj.py i dane*.py)
    sys.path.insert(0, TU)
import dane as DANE  # noqa: E402

MIEJSCE = 129485428021967
KONTENER = DANE.USTAWIENIA["kontener"]
ZRODLO = "swiat/brama_klodka"
ZRODLA = os.path.join(TU, "zrodla")
STRAZNIK = 'if not game:GetService("RunService"):IsStudio() then'
LIMIT_ZRODLA = 199000

# (plik, klasa, ścieżka w kontenerze, RunContext); plik z „/” = ścieżka względem repozytorium (moduły innych pakietów)
SKRYPTY = [
    ("DaneBramy.luau", "ModuleScript", "Moduly/DaneBramy", None),
    ("LogikaBramy.luau", "ModuleScript", "Moduly/LogikaBramy", None),
    ("ScenkaBramy.luau", "ModuleScript", "Moduly/ScenkaBramy", None),
    ("RigKrola.luau", "ModuleScript", "Moduly/RigKrola", None),
    ("KotScenki.luau", "ModuleScript", "Moduly/KotScenki", None),
    ("KrolBramy.luau", "ModuleScript", "Moduly/KrolBramy", None),
    ("swiat/npc_gra/zrodla/LogikaNpc.luau", "ModuleScript", "Moduly/LogikaNpc", None),
    ("swiat/npc_gra/zrodla/RigNpc.luau", "ModuleScript", "Moduly/RigNpc", None),
    ("SerwerBramy.server.luau", "Script", "SerwerBramy", "Server"),
    ("KlientBramy.client.luau", "Script", "KlientBramy", "Client"),
]
FOLDERY = ["Moduly", "Zdalne", "Sygnaly"]
INNE = [
    ("RemoteEvent", "Zdalne/ZdarzeniaBramy"),
    ("BindableFunction", "Sygnaly/SterowanieSerwera"),
    ("BindableFunction", "Sygnaly/SterowanieKlienta"),
]

NAGLOWEK = ('if game.PlaceId ~= %d then return "STOP: inne miejsce (PlaceId " .. tostring(game.PlaceId) .. ")" end\n'
            'if game:GetService("RunService"):IsRunning() then return "STOP: Studio jest w trybie Play — buduję tylko w trybie Edit" end\n'
            % MIEJSCE)

START = r'''
local CH = game:GetService("ChangeHistoryService")
local nazwa = "__KONTENER__"
local stary = workspace:FindFirstChild(nazwa)
if stary and stary:GetAttribute("Wygenerowane") ~= true then
	return "STOP: w Workspace jest już obiekt '" .. nazwa .. "' bez atrybutu Wygenerowane — nie ruszam cudzej pracy"
end
CH:SetWaypoint("BramaKlodka: przed " .. (if __USUN__ then "usunięciem" else "budową"))
if stary then stary:Destroy() end
if __USUN__ then
	CH:SetWaypoint("BramaKlodka: usunięto")
	return "OK usunięto"
end
local f = Instance.new("Folder")
f.Name = nazwa
f:SetAttribute("Wygenerowane", true)
f:SetAttribute("Zrodlo", "__ZRODLO__")
f:SetAttribute("Zbudowano", "__CZAS__")
f:SetAttribute("Skrot", "__SKROT__")
f:SetAttribute("ScenkaZawsze", __PROBA__)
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
game:GetService("ChangeHistoryService"):SetWaypoint("BramaKlodka: __PUNKT__")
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


def bez_straznika(tekst):
    """--publikacja: usuwa blok strażnika Studio (pierwsza instrukcja `if not …IsStudio() then` … `end` w kolumnie 0)."""
    i = tekst.find(STRAZNIK)
    if i < 0:
        return tekst
    k = tekst.find("\nend\n", i)
    if k < 0:
        raise ValueError("strażnik bez `end` w kolumnie 0")
    return tekst[:i] + "-- (publikacja: bez strażnika Studio)\n" + tekst[k + 5:]


def zrodla_pakietu(publikacja=False):
    wynik, braki = [], []
    for plik, klasa, sciezka, kontekst in SKRYPTY:
        pelna = os.path.join(REPO, *plik.split("/")) if "/" in plik else os.path.join(ZRODLA, plik)
        if not os.path.isfile(pelna):
            braki.append(plik)
            continue
        tekst = wczytaj(pelna)
        if publikacja:
            tekst = bez_straznika(tekst)
        wynik.append((sciezka, klasa, kontekst, tekst, plik))
    if braki:
        sys.exit("BŁĄD: brak plików w zrodla/: " + ", ".join(braki))
    return wynik


def sprawdz_offline(zrodla, publikacja):
    ok, D = DANE.aktualny()
    print("dane.py --sprawdz: %s (skrót %s, przypadków wzorcowych %d)" % ("aktualny" if ok else "NIEAKTUALNY", D["skrot"], len(D["przypadki"])))
    if not ok:
        sys.exit("BŁĄD: zrodla/DaneBramy.luau nieaktualny — uruchom python -B swiat/brama_klodka/dane.py")
    for sciezka, klasa, kontekst, tekst, plik in zrodla:
        if len(tekst) > LIMIT_ZRODLA:
            sys.exit("BŁĄD: %s ma %d znaków (limit Source 200 000)" % (sciezka, len(tekst)))
        if kontekst and not publikacja and STRAZNIK not in tekst:
            sys.exit("BŁĄD: %s (%s) nie ma strażnika Studio na początku" % (sciezka, plik))
    return D


def kod_start(usun=False, czas="", skrot="", proba=True):
    return (START.replace("__KONTENER__", KONTENER).replace("__USUN__", "true" if usun else "false")
            .replace("__PROBA__", "true" if proba else "false")
            .replace("__ZRODLO__", ZRODLO).replace("__CZAS__", czas).replace("__SKROT__", skrot)
            .replace("__FOLDERY__", ", ".join(luau_napis(x) for x in FOLDERY))
            .replace("__INNE__", ", ".join("{%s, %s}" % (luau_napis(k), luau_napis(p)) for k, p in INNE)))


def kod_skryptu(sciezka, klasa, kontekst, tekst):
    kod = (SKRYPT.replace("__KONTENER__", KONTENER).replace("__SCIEZKA__", sciezka).replace("__KLASA__", klasa)
           .replace("__RUNCONTEXT__", "s.RunContext = Enum.RunContext.%s" % kontekst if kontekst else ""))
    return kod.replace("__ZRODLO__", dlugi_napis(tekst))


def main():
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Buduje kontener Workspace/BramaKlodka w Roblox Studio")
    ap.add_argument("--sucho", action="store_true", help="bez Studio: sprawdź dane i źródła, pokaż plan")
    ap.add_argument("--skrypty", action="store_true", help="tylko moduły i skrypty do istniejącego kontenera")
    ap.add_argument("--usun", action="store_true", help="usuń Workspace/BramaKlodka")
    ap.add_argument("--publikacja", action="store_true", help="bez strażnika Studio (do opublikowania gry)")
    ap.add_argument("--scenka-zawsze", action="store_true",
                    help="tryb próby w Studio: scenka króla przy każdym wejściu, stan bramy bez zapisu (dawny domyślny)")
    ap.add_argument("--studio", default=None, help="studio_id (gdy otwartych jest kilka okien Studio)")
    ap.add_argument("--scenka-pawla", action="store_true", help="tylko porównanie skryptów scenki Pawła (Studio vs repo)")
    ap.add_argument("--usun-scenke-pawla", action="store_true",
                    help="usuń w Studio KluczOdStraznika i KluczOdStraznikaClient, gdy są takie jak w repo (zgoda Pawła 29.11)")
    a = ap.parse_args()
    if a.scenka_pawla or a.usun_scenke_pawla:
        return scenka_pawla(a)

    zrodla, D = [], None
    if not a.usun:
        zrodla = zrodla_pakietu(a.publikacja)
        D = sprawdz_offline(zrodla, a.publikacja)
        zrodla = PUB.wydanie(zrodla, "brama_klodka", a.publikacja)
        print("Kontener: Workspace/%s · placeId %d · skryptów i modułów: %d%s" % (
            KONTENER, MIEJSCE, len(zrodla), " · PUBLIKACJA (bez strażnika Studio)" if a.publikacja else ""))
        for sciezka, klasa, kontekst, tekst, plik in zrodla:
            print("  %-26s → %s%s, zrodla/%s (%d znaków)" % (sciezka, klasa, " [RunContext=%s]" % kontekst if kontekst else "", plik, len(tekst)))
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
                sys.exit("Studio nie jest w trybie Edit — zatrzymaj Play i spróbuj ponownie.\n" + stan)

            def wykonaj(kod):
                r = s.call("execute_luau", {"code": NAGLOWEK + kod, "datamodel_type": "Edit", "studio_id": sid}, timeout=240)
                if r["is_error"]:
                    raise StudioError(r["text"][:3000])
                w = r["text"].strip()
                if w.startswith("STOP"):
                    print(w)
                    sys.exit(2)
                return w

            def skrypty():
                for sciezka, klasa, kontekst, tekst, plik in zrodla:
                    print("  skrypt:", wykonaj(kod_skryptu(sciezka, klasa, kontekst, tekst)))

            t0 = time.time()
            if a.skrypty:
                wykonaj('local f = workspace:FindFirstChild("%s") if not f or f:GetAttribute("Wygenerowane") ~= true '
                        'then return "STOP: brak kontenera — zbuduj całość" end '
                        'game:GetService("ChangeHistoryService"):SetWaypoint("%s: przed wymianą skryptów") '
                        'f:SetAttribute("Skrot", "%s") f:SetAttribute("ScenkaZawsze", %s) return "OK"'
                        % (KONTENER, KONTENER, D["skrot"], "true" if a.scenka_zawsze and not a.publikacja else "false"))
                skrypty()
                print("  wydanie:", wykonaj(PUB.kod_kontenera("BramaKlodka", "brama_klodka", a.publikacja)))
                print("gotowe: %s (%.0f s)" % (wykonaj(KONIEC.replace("__KONTENER__", KONTENER).replace("__PUNKT__", "skrypty wymienione")), time.time() - t0))
                return
            wynik = wykonaj(kod_start(a.usun, time.strftime("%Y-%m-%dT%H:%M:%S"), "" if a.usun else D["skrot"],
                                      proba=a.scenka_zawsze and not a.publikacja))
            print("start:", wynik)
            if a.usun:
                return
            skrypty()
            print("  wydanie:", wykonaj(PUB.kod_kontenera("BramaKlodka", "brama_klodka", a.publikacja)))
            print("gotowe: %s (%.0f s)" % (wykonaj(KONIEC.replace("__KONTENER__", KONTENER).replace("__PUNKT__", "zbudowano")), time.time() - t0))
    except StudioError as e:
        sys.exit("BŁĄD Studio: %s" % e)


# scenka króla Pawła z 29.11 (src/ → Studio przez Rojo albo ręcznie): Paweł zlecił przeniesienie do pakietu bramy.
# Usuwamy ją w Studio tylko wtedy, gdy źródła w Studio są identyczne z ostatnią wersją z repozytorium (suma SHA-256
# liczona po stronie Pythona z treści przysłanej ze Studio) — inaczej STOP, bo w Studio byłaby nowsza praca Pawła.
PAWEL = [
    ("ServerScriptService", "Server", "KluczOdStraznika", "src/server/KluczOdStraznika.server.luau"),
    ("StarterPlayer", "StarterPlayerScripts/Client", "KluczOdStraznikaClient", "src/client/KluczOdStraznikaClient.client.luau"),
]


def _git_wersja(sciezka):
    import subprocess
    r = subprocess.run(["git", "-C", REPO, "log", "--format=%H", "-n", "20", "--", sciezka], capture_output=True, text=True)
    wersje = []
    for sha in r.stdout.split():
        t = subprocess.run(["git", "-C", REPO, "show", "%s:%s" % (sha, sciezka)], capture_output=True)
        if t.returncode == 0:
            wersje.append(t.stdout.decode("utf-8", "replace").replace("\r\n", "\n"))
    return wersje


def scenka_pawla(a):
    import hashlib
    import json
    for _s in (os.path.join(REPO, "tools"), os.path.join(REPO, "swiat", "test_walki_roblox")):
        if _s not in sys.path:
            sys.path.insert(0, _s)
    from cel_studio import wybierz_studio  # noqa: E402
    from studio_mcp import StudioMCP, StudioError  # noqa: E402
    sha = lambda t: hashlib.sha256(t.replace("\r\n", "\n").encode("utf-8")).hexdigest()  # noqa: E731
    with StudioMCP() as s:
        s.studios(wait=15)
        sid = wybierz_studio(s, a.studio)
        if "Current Studio Mode: Edit" not in s.call("get_studio_state", {"studio_id": sid})["text"]:
            sys.exit("Studio nie jest w trybie Edit.")
        do_usuniecia = []
        for usluga, droga, nazwa, plik in PAWEL:
            kod = (NAGLOWEK + 'local o = game:GetService("%s") for _, n in string.split("%s", "/") do o = o and o:FindFirstChild(n) end '
                   'local sk = o and o:FindFirstChild("%s") if not sk then return "BRAK" end '
                   'return game:GetService("HttpService"):JSONEncode({ zrodlo = sk.Source, sciezka = sk:GetFullName() })'
                   % (usluga, droga, nazwa))
            r = s.call("execute_luau", {"code": kod, "datamodel_type": "Edit", "studio_id": sid}, timeout=60)
            w = (r["text"] or "").strip()
            if w.strip('"') == "BRAK":
                print("  %s: nie ma w Studio" % nazwa)
                continue
            if w.startswith("STOP"):
                sys.exit(w)
            try:
                dane = json.loads(w)
            except ValueError:
                dane = json.loads(json.loads(w))
            w_studio = sha(dane["zrodlo"])
            repo = [sha(t) for t in _git_wersja(plik)]
            zgodna = w_studio in repo
            print("  %s: %s — %s" % (dane["sciezka"], w_studio[:12], "jak w repo (wersja %d od końca)" % (repo.index(w_studio) + 1)
                                     if zgodna else "INNA niż wszystkie wersje w repo — nie ruszam"))
            if zgodna:
                do_usuniecia.append((usluga, droga, nazwa, w_studio))
        if not a.usun_scenke_pawla or not do_usuniecia:
            return
        for usluga, droga, nazwa, suma in do_usuniecia:
            kod = (NAGLOWEK + 'local CH = game:GetService("ChangeHistoryService") '
                   'local o = game:GetService("%s") for _, n in string.split("%s", "/") do o = o and o:FindFirstChild(n) end '
                   'local sk = o and o:FindFirstChild("%s") if not sk then return "BRAK" end '
                   'CH:SetWaypoint("BramaKlodka: przed usunięciem %s (scenka Pawła w pakiecie bramy)") sk:Destroy() '
                   'CH:SetWaypoint("BramaKlodka: usunięto %s") return "OK"' % (usluga, droga, nazwa, nazwa, nazwa))
            r = s.call("execute_luau", {"code": kod, "datamodel_type": "Edit", "studio_id": sid}, timeout=60)
            print("  usunięto %s: %s" % (nazwa, (r["text"] or "").strip()))


if __name__ == "__main__":
    main()
