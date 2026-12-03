#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pakiet nieba B&C: chmury w ruchu (Workspace/NieboRuch) i podmiana ścian Lighting.NieboKreskowka.

Rozmowa Karola i Pawła z przewodnikiem 2.12.2026 („chmury mają się ruszać i lepiej wyglądać; obrys jest za gruby”).
Ruch = powolny obrót skyboxa wokół pionu przez Sky.SkyboxOrientation po stronie klienta (zrodla/KlientNieba.client.luau):
bez części i bez serwera, więc nic nie zasłania rozgrywki ani kamery, a na telefonie kosztuje jedną właściwość na klatkę.

    python -B swiat/niebo/zbuduj.py --sucho      # bez Studio: kontrola Luau, strażnik, wydanie, plan budowy
    python -B swiat/niebo/zbuduj.py              # buduje / odbudowuje Workspace/NieboRuch (Studio w trybie Edit)
    python -B swiat/niebo/zbuduj.py --usun       # usuwa Workspace/NieboRuch (niebo znów stoi)
    python -B swiat/niebo/zbuduj.py --sciany     # Lighting.NieboKreskowka: ściany z rejestru assets/processed/Niebo/obrazy.json
    python -B swiat/niebo/zbuduj.py --publikacja # wersja do wydania (bez strażnika Studio i haczyka testowego)
    … [--studio <studio_id>]

Co powstaje (tylko w Workspace/NieboRuch z atrybutem Wygenerowane = true; cudzych instancji budowa NIE zmienia):
  KlientNieba (Script, RunContext = Client)
  Sygnaly/SterowanieKlienta                      BindableFunction — haczyk testowy klienta (w wydaniu usunięty)
Atrybuty kontenera: Wygenerowane, Zrodlo, Zbudowano, Skrot, StopniNaSekunde (0,6), NazwaNieba; klient ustawia
KlientNiebaGotowy (tylko u siebie).
--sciany zmienia w Lighting WYŁĄCZNIE sześć właściwości Skybox* nieba NieboKreskowka (z punktami historii przed i po);
nic innego w Lighting. Wartości sprzed zmiany wypisuje (cofnięcie: stare numery są w rejestrze, pole historia).

Zasady (wspólne miejsce Team Create): okno wybiera swiat/test_walki_roblox/cel_studio.py (jedno okno albo --studio,
zawsze placeId gry); KAŻDY wysyłany kod sprawdza game.PlaceId i tryb Edit; punkty historii przed i po; nic nie jest
zapisywane ani publikowane. --sucho nie importuje studio_mcp ani cel_studio.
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
import importlib.util as _ilu  # noqa: E402 — --publikacja: wersja do wydania (tools/publikacja_bc.py)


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
KONTENER = "NieboRuch"
PAKIET = "niebo"
ZRODLO = "swiat/niebo"
ZRODLA = os.path.join(TU, "zrodla")
NAZWA_NIEBA = "NieboKreskowka"
REJESTR = os.path.join(REPO, "assets", "processed", "Niebo", "obrazy.json")
STRAZNIK = 'if not game:GetService("RunService"):IsStudio() then'
LIMIT_ZRODLA = 199000
# prędkość obrotu: 0,6° na sekundę = pełny obrót w 10 minut; chmura przy horyzoncie przechodzi ekran telefonu
# (ok. 100° w poziomie) w niecałe 3 minuty — widać, że płynie, ale nie ciągnie wzroku od gry
ATRYBUTY = {"StopniNaSekunde": 0.6, "NazwaNieba": NAZWA_NIEBA}

SKRYPTY = [
    ("KlientNieba.client.luau", "Script", "KlientNieba", "Client"),
]
FOLDERY = ["Sygnaly"]
INNE = [("BindableFunction", "Sygnaly/SterowanieKlienta")]

# kontrola Luau (własna: sprawdz_luau lasu zabrania Lighting, a ten skrypt właśnie obraca niebo)
ZAKAZANE = ["loadstring", "getfenv", "setfenv", "FireServer", "InvokeServer", "InvokeClient", "rbxassetid://",
            "InsertService", "MarketplaceService", "DataStoreService", "http://", "https://", "Instance.new"]
ZAKAZANE_WYWOLANIA = ["wait", "spawn", "delay"]
WLASCIWOSCI = {"SkyboxOrientation", "OnInvoke"}       # jedyne właściwości (z wielkiej litery), które skrypt przypisuje
SET_ATTRIBUTE = {"kontener"}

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
for a, v in game:GetService("HttpService"):JSONDecode(__ATRYBUTY__) do
	f:SetAttribute(a, v)
end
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

SCIANY = r'''
local HS = game:GetService("HttpService")
local n = game:GetService("Lighting"):FindFirstChild("__NIEBO__")
if not n or not n:IsA("Sky") then return "STOP: brak Lighting.__NIEBO__ (Sky)" end
local nowe = HS:JSONDecode(__NOWE__)
local stare, zmiany = {}, 0
for p, v in nowe do
	stare[p] = n[p]
	if n[p] ~= v then zmiany += 1 end
end
if zmiany == 0 or __TYLKO_ODCZYT__ then
	return HS:JSONEncode({ zmiany = zmiany, stare = stare, zastosowano = false })
end
local CH = game:GetService("ChangeHistoryService")
CH:SetWaypoint("__NIEBO__: przed podmianą ścian (swiat/niebo)")
for p, v in nowe do n[p] = v end
CH:SetWaypoint("__NIEBO__: nowe ściany (swiat/niebo)")
return HS:JSONEncode({ zmiany = zmiany, stare = stare, zastosowano = true })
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
    for plik, klasa, sciezka, kontekst in SKRYPTY:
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
    h = hashlib.sha1(json.dumps(ATRYBUTY, sort_keys=True).encode("utf-8"))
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


def sprawdz_luau(tekst, nazwa, lm=None):
    """Lista błędów: bilans bloków, strażnik Studio jako pierwsza instrukcja, zakazane wywołania, przypisania tylko
    do SkyboxOrientation / OnInvoke, SetAttribute tylko na własnym kontenerze, składnia (luau_mini, gdy jest)."""
    bez_kom, bez_kom_nap = SL.rozbierz(tekst)
    bledy = SL.bilans(bez_kom_nap, nazwa) + SL.straznik(tekst, nazwa)
    for z in ZAKAZANE:
        if z in bez_kom:
            bledy.append("%s: zakazane „%s”" % (nazwa, z))
    for w in ZAKAZANE_WYWOLANIA:
        for m in re.finditer(r"(?<![.:\w])%s\s*\(" % w, bez_kom_nap):
            bledy.append("%s:%d: globalne `%s(` — użyj task.%s" % (nazwa, bez_kom_nap.count("\n", 0, m.start()) + 1, w, w))
    for m in re.finditer(r"\.([A-Z]\w*)\s*=(?!=)", bez_kom_nap):
        if m.group(1) not in WLASCIWOSCI:
            bledy.append("%s:%d: przypisanie .%s — wolno tylko %s" % (nazwa, bez_kom_nap.count("\n", 0, m.start()) + 1,
                                                                    m.group(1), sorted(WLASCIWOSCI)))
    for m in re.finditer(r"([\w.]+):SetAttribute\(", bez_kom):
        if m.group(1) not in SET_ATTRIBUTE:
            bledy.append("%s: SetAttribute na %s — wolno tylko %s" % (nazwa, m.group(1), sorted(SET_ATTRIBUTE)))
    if re.search(r":Destroy\(\)", bez_kom):
        bledy.append("%s: :Destroy() — skrypt nieba niczego nie usuwa" % nazwa)
    if lm is not None:
        try:
            lm.Parser(tekst, nazwa, lm.Interpreter()).program()
        except lm.BladSkladni as e:
            bledy.append("%s: składnia (luau_mini): %s" % (nazwa, e))
    return bledy


def sprawdz_offline(zrodla):
    lm = _parser()
    bledy = []
    for sciezka, klasa, kontekst, tekst, plik in zrodla:
        bledy += sprawdz_luau(tekst, "zrodla/" + plik, lm)
        if len(tekst) > LIMIT_ZRODLA:
            bledy.append("%s ma %d znaków (limit Source 200 000)" % (plik, len(tekst)))
    print("kontrola Luau: %d plików, %s%s" % (len(zrodla), "OK" if not bledy else "BŁĘDY: %d" % len(bledy),
                                             " (z parserem luau_mini)" if lm else " (bez parsera)"))
    if bledy:
        for b in bledy:
            print("  " + b)
        sys.exit("BŁĄD: kontrola Luau")


def kod_start(usun=False, czas="", skr=""):
    return (START.replace("__KONTENER__", KONTENER).replace("__USUN__", "true" if usun else "false")
            .replace("__ZRODLO__", ZRODLO).replace("__CZAS__", czas).replace("__SKROT__", skr)
            .replace("__ATRYBUTY__", _napis(json.dumps(ATRYBUTY, ensure_ascii=False)))
            .replace("__FOLDERY__", ", ".join(_napis(x) for x in FOLDERY))
            .replace("__INNE__", ", ".join("{%s, %s}" % (_napis(k), _napis(p)) for k, p in INNE)))


def kod_skryptu(sciezka, klasa, kontekst, tekst):
    kod = (SKRYPT.replace("__KONTENER__", KONTENER).replace("__SCIEZKA__", sciezka).replace("__KLASA__", klasa)
           .replace("__RUNCONTEXT__", "s.RunContext = Enum.RunContext.%s" % kontekst if kontekst else ""))
    return kod.replace("__ZRODLO__", dlugi_napis(tekst))


def kod_konca():
    return KONIEC.replace("__KONTENER__", KONTENER)


def sciany_z_rejestru():
    """{właściwość Sky: "rbxassetid://<obraz>"} według przypisania ROBLOX z generatora (Lf ← Niebo_Rt, Rt ← Niebo_Lf).
    Każda ściana musi mieć numer obrazu wgrany z bieżącego pliku (wgrany_sha256 = sha256 pliku) i moderację Approved."""
    gen = _modul("niebo_kreskowka", os.path.join(TU, "niebo_kreskowka.py"))
    with open(REJESTR, encoding="utf-8") as f:
        rej = json.load(f)["obrazy"]
    nowe, bledy = {}, []
    for wlasciwosc, klucz in gen.ROBLOX.items():
        w = rej.get(klucz)
        if not w or not w.get("obraz"):
            bledy.append("%s: brak numeru obrazu w rejestrze" % klucz)
            continue
        plik = os.path.join(REPO, w["plik"])
        with open(plik, "rb") as f:
            biezacy = hashlib.sha256(f.read()).hexdigest()
        if w.get("wgrany_sha256") != biezacy:
            bledy.append("%s: plik zmieniony po wgraniu (wgraj ponownie tools/wgraj_obrazy.py)" % klucz)
        if w.get("moderacja") not in (None, "Approved"):
            bledy.append("%s: moderacja %s" % (klucz, w.get("moderacja")))
        nowe[wlasciwosc] = "rbxassetid://%s" % w["obraz"]
    return nowe, bledy


def kod_scian(nowe, tylko_odczyt=False):
    return (SCIANY.replace("__NIEBO__", NAZWA_NIEBA).replace("__NOWE__", _napis(json.dumps(nowe)))
            .replace("__TYLKO_ODCZYT__", "true" if tylko_odczyt else "false"))


def wszystkie_kody():
    """Kod wysyłany do Studio (bez skryptów) — do --sucho i do testu parsowania."""
    return {"start": kod_start(czas="x", skr="x"), "usun": kod_start(True), "koniec": kod_konca(),
            "sciany": kod_scian({"SkyboxFt": "rbxassetid://1"})}


def main():
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Pakiet nieba: Workspace/NieboRuch i ściany Lighting.NieboKreskowka")
    ap.add_argument("--sucho", action="store_true", help="bez Studio: sprawdź źródła, pokaż plan")
    ap.add_argument("--usun", action="store_true", help="usuń Workspace/NieboRuch")
    ap.add_argument("--sciany", action="store_true", help="podmień ściany Lighting.NieboKreskowka (z rejestru)")
    ap.add_argument("--studio", default=None, help="studio_id (gdy otwartych jest kilka okien Studio)")
    PUB.dodaj_flage(ap)
    a = ap.parse_args()

    zrodla, skr, nowe = [], "", {}
    if a.sciany:
        nowe, bledy = sciany_z_rejestru()
        for wl, v in nowe.items():
            print("  %-10s ← %s" % (wl, v))
        if bledy:
            for b in bledy:
                print("  BŁĄD:", b)
            sys.exit("BŁĄD: rejestr ścian niegotowy — nic nie wysłano")
    elif not a.usun:
        zrodla = zrodla_pakietu()
        sprawdz_offline(zrodla)
        skr = skrot(zrodla)
        zrodla = PUB.wydanie(zrodla, PAKIET, a.publikacja, tekst=3, nazwa=0)
        print("Kontener: Workspace/%s · Skrot: %s · placeId %d · atrybuty %s" % (KONTENER, skr, MIEJSCE,
                                                                                json.dumps(ATRYBUTY, ensure_ascii=False)))
        print("  %-26s → %s" % ("Folder", ", ".join(FOLDERY)))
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

    # --- dopiero tutaj Studio (--sucho niczego z tego nie importuje)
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

            if a.sciany:
                print("ściany:", wykonaj(kod_scian(nowe)))
                return
            t0 = time.time()
            wynik = wykonaj(kod_start(a.usun, time.strftime("%Y-%m-%dT%H:%M:%S"), skr))
            print("start:", wynik)
            if a.usun or wynik != "OK":
                return
            for sciezka, klasa, kontekst, tekst, plik in zrodla:
                print("  skrypt:", wykonaj(kod_skryptu(sciezka, klasa, kontekst, tekst)))
            print("  wydanie:", wykonaj(PUB.kod_kontenera(KONTENER, PAKIET, a.publikacja)))
            print("gotowe: %s (%.0f s)" % (wykonaj(kod_konca()), time.time() - t0))
    except StudioError as e:
        sys.exit("BŁĄD Studio: %s" % e)


if __name__ == "__main__":
    main()
