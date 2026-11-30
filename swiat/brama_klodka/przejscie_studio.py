#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Przejście pieszo z miasteczka do Lasu (D-170, 29.11.2026) — łatka w Roblox Studio TYLKO tych części, które zmieniły się
w plikach map (bez pełnej przebudowy kontenerów: miasteczko to ok. 19 paczek, las ok. 19 i kasują całość):

    Workspace/MiasteczkoBazar ← swiat/miasteczko_bazar/czesci.json      (przerwa w niewidzialnej ścianie za bramą)
    Workspace/LasPas          ← swiat/las_pas/krotki/czesci.json        (korytarz przez ścianę zamykającą, dróżka)

    python -B swiat/brama_klodka/przejscie_studio.py --sucho      # bez Studio: co się zmieniło (wiersze, grupy)
    python -B swiat/brama_klodka/przejscie_studio.py --sprawdz    # Studio, tylko odczyt: czy Studio = wersja bazowa
    python -B swiat/brama_klodka/przejscie_studio.py              # łatka (Studio w Edit), punkty ChangeHistory
    python -B swiat/brama_klodka/przejscie_studio.py --cofnij     # łatka odwrotna (z nowej wersji z powrotem do bazowej)

Wersja bazowa = plik z ostatniego commitu (`git show <--baza, domyślnie HEAD>:<plik>`), nowa = plik w kopii roboczej.
Różnica to multizbiory wierszy (grupa, kształt, położenie, obrót, rozmiar, kolor, materiał, nazwa, cechy, tekstura).
Zanim cokolwiek zmieni: każda usuwana część MUSI stać w Studio dokładnie tak, jak w wersji bazowej (nazwa, grupa,
położenie i rozmiar co do 0,01 st) — inaczej to czyjaś praca w toku albo inna wersja mapy i narzędzie przerywa bez zmian.
Gdy wszystkie nowe części już stoją, a usuwanych nie ma — „już zastosowane”. Nic nie zapisuje ani nie publikuje,
Lighting nietknięty; modele grup (streaming, poziom szczegółów) zostają — wymieniane są tylko części.

Drugi krok — dwa moduły danych (podmiana samego Source istniejącej instancji, jak dawne swiat/trening_proba/wdroz_trening_afk.py — odłożone 30.11.2026):
prostokąt „gracz jest w Lesie” (pierwsze wejście → cutscenka D-077) zaczyna się za Bramą Leśną, nie na placu przed nią:
    swiat/las_pas_gra/zrodla/DanePasa.luau          → Workspace/LasPasGra/…/DanePasa
    swiat/cutscenka_biomu/zrodla/DaneCutscenki.luau → Workspace/CutscenkaBiomu/…/DaneCutscenki (+ atrybut Skrot kontenera)
Podmiana tylko wtedy, gdy Source w Studio = wersja bazowa (porównanie bez różnic końców wierszy i końcowych spacji);
inna treść = czyjaś praca → STOP bez zmian, a z --fragment podmiana samych linii tej zmiany (każda stara linia musi stać
w Studio dokładnie raz; reszta modułu i skrót zostają jak w Studio).
"""
import argparse
import json
import os
import subprocess
import sys
import time
from collections import Counter

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
MIEJSCE = 129485428021967
MAPY = [("MiasteczkoBazar", "swiat/miasteczko_bazar/czesci.json"),
        ("LasPas", "swiat/las_pas/krotki/czesci.json")]
MODULY = [("LasPasGra", "DanePasa", "swiat/las_pas_gra/zrodla/DanePasa.luau"),
          ("CutscenkaBiomu", "DaneCutscenki", "swiat/cutscenka_biomu/zrodla/DaneCutscenki.luau")]
KONIEC_LUAU = "]======]"

CZYTAJ_MODUL = r'''
if game:GetService("RunService"):IsRunning() then return "STOP: Studio jest w trybie Play" end
local f = workspace:FindFirstChild("__KORZEN__")
if not f or f:GetAttribute("Wygenerowane") ~= true then return "STOP: brak Workspace/__KORZEN__ z atrybutem Wygenerowane" end
local l = {}
for _, d in f:GetDescendants() do
	if d:IsA("ModuleScript") and d.Name == "__NAZWA__" then table.insert(l, d) end
end
if #l ~= 1 then return "STOP: modułów __NAZWA__ w __KORZEN__: " .. #l end
return l[1].Source
'''

PODMIEN_MODUL = r'''
local f = workspace:FindFirstChild("__KORZEN__")
local m
for _, d in f:GetDescendants() do
	if d:IsA("ModuleScript") and d.Name == "__NAZWA__" then m = d end
end
local CH = game:GetService("ChangeHistoryService")
CH:SetWaypoint("Przejście do Lasu: przed podmianą __NAZWA__")
m.Source = [======[__ZRODLO__]======]
if "__SKROT__" ~= "" then f:SetAttribute("Skrot", "__SKROT__") end
CH:SetWaypoint("Przejście do Lasu: po podmianie __NAZWA__")
return "OK"
'''


def norm(t):
    return "\n".join(w.rstrip() for w in t.replace("\r\n", "\n").replace("\r", "\n").split("\n")).rstrip() + "\n"


def linie_zmiany(stary, nowy):
    """Pary (stara linia, nowa linia) z podmian 1:1 między dwiema wersjami modułu (po norm)."""
    import difflib
    a, b = norm(stary).splitlines(), norm(nowy).splitlines()
    out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "replace" and i2 - i1 == j2 - j1:
            out += list(zip(a[i1:i2], b[j1:j2]))
        elif op != "equal":
            sys.exit("BŁĄD: zmiana modułu to nie same podmiany linii 1:1 — łatka fragmentu niemożliwa")
    return out


def tekst_bazowy(sciezka, rew):
    t = subprocess.run(["git", "show", "%s:%s" % (rew, sciezka)], cwd=REPO, capture_output=True)
    if t.returncode:
        sys.exit("BŁĄD: git show %s:%s" % (rew, sciezka))
    return t.stdout.decode("utf-8")

SPRAWDZ = r'''
if game.PlaceId ~= __MIEJSCE__ then return "STOP: inne miejsce" end
if game:GetService("RunService"):IsRunning() then return "STOP: Studio jest w trybie Play" end
local f = workspace:FindFirstChild("__KORZEN__")
if not f or f:GetAttribute("Wygenerowane") ~= true then return "STOP: brak Workspace/__KORZEN__ z atrybutem Wygenerowane" end
local USUN, DODAJ = __USUN__, __DODAJ__
local function znajdz(r, zajete)
	local cur = workspace
	for _, k in string.split(r[1], "/") do
		if k ~= "Workspace" then
			cur = cur and cur:FindFirstChild(k)
		end
	end
	if not cur then return nil end
	for _, d in cur:GetChildren() do
		if d:IsA("BasePart") and not zajete[d] and d.Name == r[2]
			and (d.Position - Vector3.new(r[3], r[4], r[5])).Magnitude < 0.02
			and (d.Size - Vector3.new(r[6], r[7], r[8])).Magnitude < 0.02 then
			return d
		end
	end
	return nil
end
local zajete, brak, jest = {}, {}, 0
for i, r in USUN do
	local d = znajdz(r, zajete)
	if d then zajete[d] = i else table.insert(brak, r[1] .. " | " .. r[2] .. string.format(" (%.2f, %.2f, %.2f)", r[3], r[4], r[5])) end
end
local zajeteN, nowe = {}, 0
for _, r in DODAJ do
	local d = znajdz(r, zajeteN)
	if d then zajeteN[d] = true; nowe += 1 end
end
local wynik = string.format("usuwane: %d/%d w Studio, nowe już stoją: %d/%d", #USUN - #brak, #USUN, nowe, #DODAJ)
	.. (#brak > 0 and ("\nBRAK: " .. table.concat(brak, "\nBRAK: ", 1, math.min(#brak, 12))) or "")
if __USUWAJ__ then
	-- usuwa tylko wtedy, gdy Studio = wersja bazowa: wszystkie usuwane stoją, żadnej nowej jeszcze nie ma
	if #brak > 0 or nowe > 0 then return "STOP: Studio różni się od wersji bazowej — bez zmian\n" .. wynik end
	game:GetService("ChangeHistoryService"):SetWaypoint("Przejście do Lasu: przed łatką __KORZEN__")
	for d in zajete do d:Destroy() end
	return "USUNIĘTO " .. tostring(#USUN)
end
return wynik
'''

KONIEC = r'''
game:GetService("ChangeHistoryService"):SetWaypoint("Przejście do Lasu: po łatce __KORZEN__")
return "OK"
'''


def wiersze(d):
    G = d["grupy"]
    tk = (d.get("tekstury") or {}).get("czesci")
    out = []
    for i, c in enumerate(d["czesci"]):
        r = list(c)
        r[1] = G[c[1]]
        r.append(int(tk[i]) if tk else 0)
        out.append(json.dumps(r, ensure_ascii=False))
    return out


def baza(sciezka, rew):
    t = subprocess.run(["git", "show", "%s:%s" % (rew, sciezka)], cwd=REPO, capture_output=True)
    if t.returncode:
        sys.exit("BŁĄD: git show %s:%s — %s" % (rew, sciezka, t.stderr.decode("utf-8", "replace")[:300]))
    return json.loads(t.stdout.decode("utf-8"))


def roznica(stary, nowy):
    a, b = Counter(wiersze(stary)), Counter(wiersze(nowy))
    return [json.loads(x) for x in (a - b).elements()], [json.loads(x) for x in (b - a).elements()]


def klucz(r):
    """[grupa, nazwa, x, y, z, sx, sy, sz] do wyszukania części w Studio."""
    return [r[1], r[14], r[2], r[3], r[4], r[8], r[9], r[10]]


def do_budowy(r, d):
    """Wiersz w formacie studio_buduj.PACZKA (grupa jako indeks w d["grupy"], kolizja, cień, tekstura)."""
    w = list(r[:15])
    w[1] = d["grupy"].index(r[1])
    fl = int(r[15]) if len(r) > 16 else 0
    w += [0 if fl & 1 else 1, 0 if fl & 2 else 1, int(r[-1])]
    return w


def main():
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Łatka przejścia do Lasu w Studio (tylko zmienione części)")
    ap.add_argument("--sucho", action="store_true")
    ap.add_argument("--sprawdz", action="store_true")
    ap.add_argument("--cofnij", action="store_true")
    ap.add_argument("--baza", default="HEAD")
    ap.add_argument("--studio", default=None)
    ap.add_argument("--fragment", action="store_true",
                    help="moduł w Studio ≠ wersja bazowa: podmień tylko jednoznaczne linie tej zmiany")
    a = ap.parse_args()
    plan = []
    for korzen, sciezka in MAPY:
        with open(os.path.join(REPO, sciezka), encoding="utf-8") as f:
            nowy = json.load(f)
        stary = baza(sciezka, a.baza)
        usun, dodaj = roznica(stary, nowy)
        if a.cofnij:
            usun, dodaj, nowy = dodaj, usun, stary
        grupy = Counter(r[1].split("/", 2)[-1] for r in usun + dodaj)
        print("%s: usuwane %d, nowe %d — grupy: %s" % (korzen, len(usun), len(dodaj),
                                                        ", ".join("%s %d" % kv for kv in sorted(grupy.items()))))
        if (nowy.get("tekstury") or {}).get("definicje") != (stary.get("tekstury") or {}).get("definicje"):
            sys.exit("BŁĄD: %s — zmieniły się definicje tekstur; to nie jest łatka, tylko pełna przebudowa" % korzen)
        if usun or dodaj:
            plan.append((korzen, nowy, usun, dodaj))
    moduly = []
    for korzen, nazwa, sciezka in MODULY:
        stary_t = tekst_bazowy(sciezka, a.baza)
        with open(os.path.join(REPO, sciezka), encoding="utf-8") as f:
            nowy_t = f.read()
        if a.cofnij:
            stary_t, nowy_t = nowy_t, stary_t
        if norm(stary_t) != norm(nowy_t):
            if KONIEC_LUAU in nowy_t:
                sys.exit("BŁĄD: %s zawiera %s" % (sciezka, KONIEC_LUAU))
            moduly.append((korzen, nazwa, stary_t, nowy_t))
        print("%s/%s: %s" % (korzen, nazwa, "do podmiany" if norm(stary_t) != norm(nowy_t) else "bez zmian"))
    if a.sucho or not (plan or moduly):
        return
    sys.path.insert(0, os.path.join(REPO, "tools"))
    sys.path.insert(0, os.path.join(REPO, "swiat", "test_walki_roblox"))
    import studio_buduj as SB  # noqa: E402
    from cel_studio import MIEJSCE as MIEJSCE_GRY, wybierz_studio  # noqa: E402
    from studio_mcp import StudioMCP, StudioError  # noqa: E402
    if MIEJSCE_GRY != MIEJSCE:
        sys.exit("BŁĄD: placeId w cel_studio.py ≠ %s" % MIEJSCE)
    try:
        with StudioMCP() as s:
            s.studios(wait=15)
            sid = wybierz_studio(s, a.studio)

            def wykonaj(kod):
                r = s.call("execute_luau", {"code": kod, "datamodel_type": "Edit", "studio_id": sid}, timeout=240)
                if r["is_error"]:
                    raise StudioError(r["text"][:3000])
                w = r["text"].strip()
                if w.startswith("STOP"):
                    sys.exit(w)
                return w

            for korzen, nowy, usun, dodaj in plan:
                kod = (SPRAWDZ.replace("__MIEJSCE__", str(MIEJSCE)).replace("__KORZEN__", korzen)
                       .replace("__USUN__", SB.luau([klucz(r) for r in usun]))
                       .replace("__DODAJ__", SB.luau([klucz(r) for r in dodaj])))
                w = wykonaj(kod.replace("__USUWAJ__", "false"))
                print("  %s — %s" % (korzen, w))
                stoja = int(w.split("usuwane: ")[1].split("/")[0])
                nowe_stoja = int(w.split("już stoją: ")[1].split("/")[0])
                if stoja == 0 and nowe_stoja == len(dodaj):
                    print("  %s: już zastosowane" % korzen)
                    continue
                if stoja != len(usun) or nowe_stoja:
                    sys.exit("STOP: %s w Studio różni się od wersji bazowej (%s) — nie nadpisuję (czyjaś praca albo inna "
                             "wersja mapy)" % (korzen, a.baza))
                if a.sprawdz:
                    continue
                t0 = time.time()
                n_us = wykonaj(kod.replace("__USUWAJ__", "true"))
                tk = nowy.get("tekstury") or {}
                wspolne = (SB.WSPOLNE.replace("__GRUPY__", SB.luau(nowy["grupy"])).replace("__MATERIALY__", SB.luau(nowy["materialy"]))
                           .replace("__WARIANTY__", SB.luau(tk["definicje"]) if tk.get("definicje") else "{}"))
                n_do = wykonaj(wspolne + SB.PACZKA.replace("__DANE__", SB.luau([do_budowy(r, nowy) for r in dodaj])))
                wykonaj(KONIEC.replace("__KORZEN__", korzen))
                print("  %s: usunięto %s, dodano %s (%.1f s)" % (korzen, n_us, n_do, time.time() - t0))
                w = wykonaj(SPRAWDZ.replace("__MIEJSCE__", str(MIEJSCE)).replace("__KORZEN__", korzen)
                            .replace("__USUN__", "{}").replace("__DODAJ__", SB.luau([klucz(r) for r in dodaj]))
                            .replace("__USUWAJ__", "false"))
                print("  %s po łatce — %s" % (korzen, w))
            for korzen, nazwa, stary_t, nowy_t in moduly:
                w = wykonaj(CZYTAJ_MODUL.replace("__KORZEN__", korzen).replace("__NAZWA__", nazwa))
                if norm(w) == norm(nowy_t):
                    print("  %s/%s: już podmieniony" % (korzen, nazwa))
                    continue
                skrot = ""
                if norm(w) != norm(stary_t):
                    # inna treść w Studio: najwyżej łatka samych linii tej zmiany (--fragment), każda stara linia musi
                    # stać w Studio dokładnie raz; reszta modułu (i skrót) zostaje taka, jaka jest w Studio
                    zmiany = linie_zmiany(stary_t, nowy_t)
                    linie_st = norm(w).split("\n")
                    ok = [(s_, n_) for s_, n_ in zmiany if linie_st.count(s_) == 1]
                    print("  %s/%s: Studio ≠ wersja bazowa (%s); linie tej zmiany: %d, w Studio jednoznaczne: %d" % (
                        korzen, nazwa, a.baza, len(zmiany), len(ok)))
                    for s_, n_ in zmiany:
                        print("      %s %r → %r" % ("+" if (s_, n_) in ok else "-", s_.strip(), n_.strip()))
                    if not a.fragment or not ok:
                        sys.exit("STOP: %s/%s w Studio różni się od wersji bazowej — nie nadpisuję (--fragment: tylko "
                                 "jednoznaczne linie tej zmiany)" % (korzen, nazwa))
                    if a.sprawdz:
                        continue
                    for s_, n_ in ok:
                        linie_st[linie_st.index(s_)] = n_
                    nowy_t = "\n".join(linie_st)
                elif a.sprawdz:
                    print("  %s/%s: Studio = wersja bazowa, można podmienić" % (korzen, nazwa))
                    continue
                elif korzen == "CutscenkaBiomu":
                    import re
                    m = re.search(r'skrot = "([0-9a-f]+)"', nowy_t)
                    skrot = m.group(1) if m else ""
                zrodlo = norm(nowy_t)
                kod = (PODMIEN_MODUL.replace("__KORZEN__", korzen).replace("__NAZWA__", nazwa).replace("__SKROT__", skrot))
                kod = kod.replace("__ZRODLO__", ("\n" + zrodlo) if zrodlo.startswith("\n") else zrodlo)
                print("  %s/%s: %s" % (korzen, nazwa, wykonaj(kod)))
                w = wykonaj(CZYTAJ_MODUL.replace("__KORZEN__", korzen).replace("__NAZWA__", nazwa))
                print("  %s/%s po podmianie: %s" % (korzen, nazwa, ("zgodny z łatką fragmentu" if skrot == "" and korzen == "CutscenkaBiomu"
                                                                     else "zgodny z repo") if norm(w) == norm(nowy_t) else "NIEZGODNY"))
    except StudioError as e:
        sys.exit("BŁĄD Studio: %s" % e)


if __name__ == "__main__":
    main()
