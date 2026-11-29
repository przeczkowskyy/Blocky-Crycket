#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Źródła skryptów w Roblox Studio ↔ pliki w repozytorium: porównanie i wdrożenie pojedynczych skryptów do WŁASNEGO,
wygenerowanego kontenera (atrybut Wygenerowane = true), bez przebudowy całego pakietu.

Po co (29.11.2026): polecenia z Telegrama biegną w sesji, która może uruchamiać tylko narzędzia z `tools/` i `panel/`
(skrypty `swiat/<pakiet>/zbuduj.py` są tam zablokowane), a wdrożenie poprawki w module scenki to ta sama operacja, którą
robi `zbuduj.py --skrypty`: ustawienie `Source` jednego ModuleScript/Script w kontenerze pakietu.

    python tools/studio_zrodla.py porownaj --kontener BramaKlodka --skrypt swiat/brama_klodka/zrodla/ScenkaBramy.luau=Moduly/ScenkaBramy
    python tools/studio_zrodla.py wdroz --kontener BramaKlodka --skrypt <plik>=<ścieżka w kontenerze>[:Klasa[:RunContext]] [...]
                                        [--wymus] [--studio <id>] [--bez-kontroli]

Zasady (wspólne miejsce Team Create): kod sprawdza game.PlaceId (tools/cel_studio.py) i tryb Edit; kontener bez atrybutu
Wygenerowane → STOP; przed wdrożeniem porównuje źródło w Studio z plikiem roboczym i z ostatnim commitem (`git show HEAD:…`):
  • Studio = plik roboczy → „już wdrożone”, nic nie robi;
  • Studio = ostatni commit → wdraża (to nasza poprzednia wersja);
  • Studio inne niż oba → NIE nadpisuje (ktoś zmienił skrypt w Studio); nadpisze tylko z --wymus.
Istniejący skrypt dostaje nowe Source (klasa i RunContext zostają); brakujący powstaje z Klasa:RunContext z mapowania
(domyślnie ModuleScript). Po wdrożeniu kontrola składni: `loadstring(Source)` w Studio (bez wykonania). Punkty historii
przed i po. Nic nie jest zapisywane ani publikowane; `Lighting` nietknięty.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(TU)
if TU not in sys.path:
    sys.path.insert(0, TU)
_WR = os.path.join(REPO, "swiat", "test_walki_roblox")
if _WR not in sys.path:
    sys.path.insert(0, _WR)

NAGLOWEK = ('if game.PlaceId ~= %d then return "STOP: inne miejsce (PlaceId " .. tostring(game.PlaceId) .. ")" end\n'
            'if game:GetService("RunService"):IsRunning() then return "STOP: Studio jest w trybie Play — wdrażam tylko w trybie Edit" end\n')

ODCZYT = r'''
local H = game:GetService("HttpService")
local f = workspace:FindFirstChild("__KONTENER__")
if not f then return H:JSONEncode({ blad = "brak kontenera" }) end
if f:GetAttribute("Wygenerowane") ~= true then return H:JSONEncode({ blad = "kontener bez atrybutu Wygenerowane — cudza praca" }) end
local o = f
for _, n in string.split("__SCIEZKA__", "/") do
	o = o and o:FindFirstChild(n)
end
if not o then return H:JSONEncode({ jest = false }) end
if not o:IsA("LuaSourceContainer") then return H:JSONEncode({ blad = "to nie skrypt: " .. o.ClassName }) end
local rc = nil
pcall(function() rc = o.RunContext.Name end)
return H:JSONEncode({ jest = true, klasa = o.ClassName, runContext = rc, zrodlo = o.Source })
'''

WDROZ = r'''
local CH = game:GetService("ChangeHistoryService")
local f = workspace:FindFirstChild("__KONTENER__")
if not f or f:GetAttribute("Wygenerowane") ~= true then return "STOP: brak kontenera albo bez atrybutu Wygenerowane" end
local sciezka = string.split("__SCIEZKA__", "/")
local rodzic = f
for i = 1, #sciezka - 1 do
	rodzic = rodzic:FindFirstChild(sciezka[i])
	if not rodzic then return "STOP: brak folderu " .. sciezka[i] end
end
CH:SetWaypoint("__KONTENER__: przed wdrożeniem " .. sciezka[#sciezka])
local s = rodzic:FindFirstChild(sciezka[#sciezka])
local nowy = false
if not s then
	s = Instance.new("__KLASA__")
	s.Name = sciezka[#sciezka]
	__RUNCONTEXT__
	nowy = true
end
s.Source = __ZRODLO__
if nowy then s.Parent = rodzic end
local kompilacja = "brak loadstring"
local okL, wynikL = pcall(function()
	local fn, err = loadstring(s.Source, "=" .. s.Name)
	return if fn then "OK" else ("BŁĄD SKŁADNI: " .. tostring(err))
end)
if okL then kompilacja = wynikL else kompilacja = "kontrola niedostępna (" .. tostring(wynikL) .. ")" end
CH:SetWaypoint("__KONTENER__: wdrożono " .. sciezka[#sciezka])
return (if nowy then "NOWY " else "OK ") .. s:GetFullName() .. " (" .. #s.Source .. " znaków) · składnia: " .. kompilacja
'''


def wczytaj(sciezka):
    with open(sciezka, encoding="utf-8-sig") as f:
        return f.read().replace("\r\n", "\n")


def z_commitu(plik_rel):
    try:
        out = subprocess.run(["git", "show", "HEAD:" + plik_rel.replace("\\", "/")], cwd=REPO, capture_output=True, check=False)
        if out.returncode != 0:
            return None
        return out.stdout.decode("utf-8-sig", "replace").replace("\r\n", "\n")
    except OSError:
        return None


def dlugi_napis(tekst):
    poziom = 3
    while ("]" + "=" * poziom + "]") in tekst or ("[" + "=" * poziom + "[") in tekst:
        poziom += 1
    return "[" + "=" * poziom + "[\n" + tekst + "]" + "=" * poziom + "]"


def sha(t):
    return hashlib.sha256(t.encode("utf-8")).hexdigest()[:12]


def mapowanie(wpis):
    """'plik=Moduly/X[:Klasa[:RunContext]]' → (plik_rel, sciezka, klasa, runcontext)."""
    if "=" not in wpis:
        sys.exit("BŁĄD: --skrypt wymaga postaci plik=ścieżka/w/kontenerze[:Klasa[:RunContext]]: %s" % wpis)
    plik, reszta = wpis.split("=", 1)
    czesci = reszta.split(":")
    sciezka = czesci[0]
    klasa = czesci[1] if len(czesci) > 1 and czesci[1] else "ModuleScript"
    rc = czesci[2] if len(czesci) > 2 and czesci[2] else None
    return plik.replace("\\", "/"), sciezka, klasa, rc


def main():
    for st in (sys.stdout, sys.stderr):
        if hasattr(st, "reconfigure"):
            st.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Źródła skryptów w Studio ↔ repozytorium (porównanie, wdrożenie)")
    ap.add_argument("tryb", choices=["porownaj", "wdroz"])
    ap.add_argument("--kontener", required=True, help="nazwa kontenera w Workspace (z atrybutem Wygenerowane)")
    ap.add_argument("--skrypt", action="append", required=True, help="plik=ścieżka/w/kontenerze[:Klasa[:RunContext]]")
    ap.add_argument("--wymus", action="store_true", help="nadpisz także, gdy źródło w Studio różni się od pliku i od commitu")
    ap.add_argument("--bez-kontroli", action="store_true", help="nie porównuj z Studio przed wdrożeniem")
    ap.add_argument("--studio", default=None)
    a = ap.parse_args()

    from cel_studio import MIEJSCE, wybierz_studio  # noqa: E402
    from studio_mcp import StudioMCP, StudioError  # noqa: E402
    naglowek = NAGLOWEK % MIEJSCE
    lista = [mapowanie(w) for w in a.skrypt]
    for plik, _, _, _ in lista:
        if not os.path.isfile(os.path.join(REPO, plik)):
            sys.exit("BŁĄD: nie ma pliku %s" % plik)
    kod_wyjscia = 0
    try:
        with StudioMCP() as s:
            s.studios(wait=15)
            sid = wybierz_studio(s, a.studio)
            stan = s.call("get_studio_state", {"studio_id": sid})["text"]
            if "Current Studio Mode: Edit" not in stan:
                sys.exit("Studio nie jest w trybie Edit — zatrzymaj Play i spróbuj ponownie.\n" + stan)

            def wykonaj(kod, timeout=240):
                r = s.call("execute_luau", {"code": naglowek + kod, "datamodel_type": "Edit", "studio_id": sid}, timeout=timeout)
                if r["is_error"]:
                    raise StudioError(r["text"][:3000])
                return r["text"].strip()

            for plik, sciezka, klasa, rc in lista:
                roboczy = wczytaj(os.path.join(REPO, plik))
                commit = z_commitu(plik)
                odp = wykonaj(ODCZYT.replace("__KONTENER__", a.kontener).replace("__SCIEZKA__", sciezka))
                try:
                    st_ = json.loads(odp)
                    if isinstance(st_, str):
                        st_ = json.loads(st_)
                except ValueError:
                    sys.exit("BŁĄD: odczyt %s: %s" % (sciezka, odp[:300]))
                if st_.get("blad"):
                    sys.exit("STOP: %s/%s: %s" % (a.kontener, sciezka, st_["blad"]))
                if not st_.get("jest"):
                    ocena = "BRAK w Studio"
                else:
                    zs = st_.get("zrodlo") or ""
                    if zs == roboczy:
                        ocena = "Studio = plik roboczy (już wdrożone)"
                    elif commit is not None and zs == commit:
                        ocena = "Studio = ostatni commit (nasza poprzednia wersja)"
                    else:
                        ocena = "Studio INNE niż plik i commit (sha %s; plik %s, commit %s)" % (
                            sha(zs), sha(roboczy), sha(commit) if commit is not None else "—")
                print("%-44s → %s/%s [%s%s]: %s" % (plik, a.kontener, sciezka, st_.get("klasa") or klasa,
                                                      (" " + st_["runContext"]) if st_.get("runContext") else "", ocena))
                if a.tryb != "wdroz":
                    continue
                if "już wdrożone" in ocena:
                    continue
                if ocena.startswith("Studio INNE") and not (a.wymus or a.bez_kontroli):
                    print("   POMINIĘTE: źródło w Studio nie jest ani plikiem roboczym, ani ostatnim commitem — użyj --wymus, gdy to na pewno nasz skrypt")
                    kod_wyjscia = 3
                    continue
                kod = (WDROZ.replace("__KONTENER__", a.kontener).replace("__SCIEZKA__", sciezka).replace("__KLASA__", klasa)
                       .replace("__RUNCONTEXT__", ("s.RunContext = Enum.RunContext.%s" % rc) if rc else "")
                       .replace("__ZRODLO__", dlugi_napis(roboczy)))
                w = wykonaj(kod)
                print("   " + w)
                if w.startswith("STOP"):
                    kod_wyjscia = 2
                elif "BŁĄD SKŁADNI" in w:
                    kod_wyjscia = 4
    except StudioError as e:
        sys.exit("BŁĄD Studio: %s" % e)
    sys.exit(kod_wyjscia)


if __name__ == "__main__":
    main()
