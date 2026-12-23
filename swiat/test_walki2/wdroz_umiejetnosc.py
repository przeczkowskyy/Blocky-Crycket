#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Wgrywa do Studio jedną przebudowaną umiejętność (tylko Edit), bez ruszania cudzych plików.

    python -B swiat/test_walki2/wdroz_umiejetnosc.py ScenkaTroll --aktor lesny_troll            # co się zmieni (nic nie wgrywa)
    python -B swiat/test_walki2/wdroz_umiejetnosc.py ScenkaTroll --aktor lesny_troll --wdroz --czekaj 600
    python -B swiat/test_walki2/wdroz_umiejetnosc.py --porownaj                                 # wspólne pliki i scenki: Studio a HEAD

  Scenka<Nazwa>    plik zrodla/Scenka<Nazwa>.luau → Workspace/TestWalki2/Moduly (nowy moduł powstaje sam)
  --aktor klucz    klipy tego aktora (dane/<klucz>.json) i JEGO wiersz TabelaAktorow; wiersze innych aktorów zostają
                   takie, jakie są w Studio, więc cudza praca w toku nie wejdzie razem z twoją
  --wspolne nazwa  wspólny plik (Choreografie, OdtwarzaczWalki2, Efekty3D…): tylko po uzgodnieniu z innymi sesjami
  --czekaj s       gdy ktoś testuje w Play albo trwa publikacja, próbuje co 15 s przez tyle sekund
Potwory Pustyni i Gór trzymają klipy u siebie: swiat/<kraina>_potwory/do_gry/wdroz.py klipy <id> (i walka).

Zanim nadpisze moduł, sprawdza, że w Studio stoi wersja z HEAD albo ta, którą samo wgrało (atrybut Wdrozone). Inna = ktoś
zmienił ją w Studio: wypisuje to i kończy (--mimo-roznic tylko po uzgodnieniu). Kody wyjścia: 0 dobrze, 2 zajęte, 3 różnice.
"""
import argparse
import difflib
import importlib.util
import os
import re
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
for _s in (REPO, os.path.join(REPO, "tools"), TU):
    if _s not in sys.path:
        sys.path.insert(0, _s)
_spec = importlib.util.spec_from_file_location("zbuduj_tw2", os.path.join(TU, "zbuduj.py"))
Z = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(Z)
A, SC = Z.A, Z.SC
from studio_mcp import StudioError, StudioMCP  # noqa: E402

WSPOLNE = ("Choreografie", "Efekty3D", "ScenkiWalki", "ScenkiDrzewka", "OdtwarzaczWalki2")
PROLOG = r'''
if game.PlaceId ~= __MIEJSCE__ then return "STOP: inne miejsce" end
if game:GetService("RunService"):IsRunning() then return "ZAJETE: ktoś testuje w Play" end
local pp = workspace:FindFirstChild("PetyProba")
if pp and pp:GetAttribute("Publikacja") then return "ZAJETE: trwa wydanie (PetyProba/Publikacja)" end
local f = workspace:FindFirstChild("TestWalki2")
if not f or f:GetAttribute("Wygenerowane") ~= true then return "STOP: brak kontenera TestWalki2" end
local function znajdz(sc)
	local o = f
	for _, n in string.split(sc, "/") do
		o = o and o:FindFirstChild(n)
	end
	return o
end
-- skrót treści: dwa liczniki po bajtach i długość (to samo liczy Python)
local function skrot(s)
	local a, b = 7, 11
	for i = 1, #s, 4096 do
		for _, c in { string.byte(s, i, math.min(i + 4095, #s)) } do
			a = (a * 31 + c) % 4294967296
			b = (b * 131 + c) % 4294967291
		end
	end
	return string.format("%d:%d:%d", #s, a, b)
end
'''
WGRAJ = r'''
local CH = game:GetService("ChangeHistoryService")
CH:SetWaypoint("Umiejętność __OPIS__: przed")
local w = {}
local function ustaw(sc, t)
	local o = znajdz(sc)
	if not o then
		local czesci = string.split(sc, "/")
		local nazwa = table.remove(czesci)
		local rodzic = znajdz(table.concat(czesci, "/"))
		if not rodzic then
			table.insert(w, sc .. " BRAK RODZICA")
			return
		end
		o = Instance.new("ModuleScript")
		o.Name = nazwa
		o.Source = t
		o.Parent = rodzic
	end
	o.Source = t
	o:SetAttribute("Wdrozone", skrot(t))
	table.insert(w, sc .. (if o.Source == t then " ok" else " ROZNE") .. (if loadstring(o.Source) then "" else " SKLADNIA"))
end
__ZADANIA__
local scenki = {}
for _, m in f.Moduly:GetChildren() do
	if string.match(m.Name, "^Scenka%u") then
		table.insert(scenki, m.Name)
	end
end
table.sort(scenki)
f.Moduly:SetAttribute("Scenki", table.concat(scenki, ","))
CH:SetWaypoint("Umiejętność __OPIS__: po")
return table.concat(w, "\n")
'''


class Zajete(Exception):
    pass


def skrot(t):
    a, b = 7, 11
    d = t.encode("utf-8")
    for c in d:
        a = (a * 31 + c) % 4294967296
        b = (b * 131 + c) % 4294967291
    return "%d:%d:%d" % (len(d), a, b)


def z_head(sciezka):
    """Tekst pliku z HEAD albo None (plik nowy)."""
    r = subprocess.run(["git", "-C", REPO, "show", "HEAD:" + sciezka], capture_output=True)
    return r.stdout.decode("utf-8-sig").replace("\r\n", "\n") if r.returncode == 0 else None


def moduly_aktora(klucz, dane=None):
    """{ścieżka: źródło} modułów jednego aktora i jego wiersz tabeli; dane = folder z innymi dane/*.json."""
    stare = A.AKTORZY_GRY, A.DANE
    A.AKTORZY_GRY = [w for w in stare[0] if w["klucz"] == klucz]
    A.DANE = dane or stare[1]
    try:
        m = Z.moduly_danych()[0]
    finally:
        A.AKTORZY_GRY, A.DANE = stare
    return dict(m[1:]), wiersz(m[0][1], klucz)[2]


def wiersz(tabela, klucz):
    """(początek, koniec, tekst) wiersza aktora w źródle TabelaAktorow."""
    m = re.search(r"[{,]%s=\{" % re.escape(klucz), tabela[tabela.index("aktorzy={"):])
    if not m:
        raise SystemExit("w TabelaAktorow nie ma aktora " + klucz)
    p = tabela.index("aktorzy={") + m.start() + 1
    k = p + len(klucz) + 2
    k += len(SC.blok(tabela, k)) + 1
    return p, k, tabela[p:k]


def pola(w):
    return re.split(r",(?=[a-zA-Z]\w*=)", w)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scenki", nargs="*")
    ap.add_argument("--aktor", action="append", default=[])
    ap.add_argument("--wspolne", action="append", default=[], choices=WSPOLNE)
    ap.add_argument("--wdroz", action="store_true")
    ap.add_argument("--porownaj", action="store_true")
    ap.add_argument("--mimo-roznic", action="store_true")
    ap.add_argument("--czekaj", type=int, default=0)
    ap.add_argument("--studio", default=None)
    a = ap.parse_args()
    if a.porownaj:
        a.scenki, a.wspolne = SC.nazwy(), list(WSPOLNE)
    znani = {w["klucz"] for w in A.AKTORZY_GRY}
    for n in a.scenki:
        if n not in SC.nazwy():
            raise SystemExit("nie ma pliku zrodla/%s.luau (nazwa ma być Scenka<Nazwa>; są: %s)" % (n, ", ".join(SC.nazwy())))
    for k in a.aktor:
        if k not in znani:
            raise SystemExit("%s nie jest w tabeli TestWalki2 (Pustynia i Góry: swiat/<kraina>_potwory/do_gry/wdroz.py)" % k)
    if not (a.scenki or a.aktor or a.wspolne):
        ap.error("podaj Scenka<Nazwa>, --aktor albo --porownaj")

    # nowe źródła i wersje z HEAD: {ścieżka w kontenerze: (tekst, tekst z HEAD albo None)}
    nowe = {}
    for n in list(a.wspolne) + list(a.scenki):
        nowe["Moduly/" + n] = (Z.wczytaj(os.path.join(TU, "zrodla", n + ".luau")), z_head("swiat/test_walki2/zrodla/%s.luau" % n))
    wiersze = {}
    for k in a.aktor:
        m, wiersze[k] = moduly_aktora(k)
        plik = A.plik_danych(next(w for w in A.AKTORZY_GRY if w["klucz"] == k)) + ".json"
        dawne, tekst = {}, z_head("swiat/test_walki2/dane/" + plik)
        if tekst:
            with tempfile.TemporaryDirectory() as d:
                with open(os.path.join(d, plik), "w", encoding="utf-8") as f:
                    f.write(tekst)
                dawne = moduly_aktora(k, d)[0]
        nowe.update({sc: (t, dawne.get(sc)) for sc, t in m.items()})
    for sc, (t, _h) in nowe.items():
        if not Z.bez_komentarzy_na_poczatku(t).startswith(Z.STRAZNIK):
            raise SystemExit("%s: brak strażnika Studio na początku pliku (wzór: ScenkaMuchomor.luau)" % sc)

    koniec = time.time() + a.czekaj
    while True:
        try:
            return praca(a, nowe, wiersze)
        except Zajete as e:
            if time.time() > koniec:
                print(e)
                return 2
            print("%s — czekam" % e, flush=True)
            time.sleep(15)


def praca(a, nowe, wiersze):
    with StudioMCP() as s:
        sid = Z.wybierz_studio(s, a.studio)

        def luau(kod):
            stan = s.call("get_studio_state", {"studio_id": sid})["text"]
            if "Current Studio Mode: Edit" not in stan:
                raise Zajete("Studio jest w Play")
            r = s.call("execute_luau", {"code": PROLOG.replace("__MIEJSCE__", str(Z.MIEJSCE)) + kod, "datamodel_type": "Edit", "studio_id": sid}, timeout=240)
            if r["is_error"]:
                raise StudioError(r["text"][:3000])
            if r["text"].startswith("ZAJETE"):
                raise Zajete(r["text"].strip())
            if r["text"].startswith("STOP"):
                raise SystemExit(r["text"].strip())
            return r["text"].replace("\r\n", "\n")

        def zrodlo(sc):
            """Źródło modułu ze Studio w kawałkach (wynik narzędzia ma limit długości)."""
            od, w = 1, []
            while True:
                o = luau('local s = znajdz("%s").Source return "<<" .. string.sub(s, %d, %d) .. ">>" .. #s' % (sc, od, od + 59999))
                w.append(o[o.index("<<") + 2:o.rindex(">>")])
                od += 60000
                if od > int(o[o.rindex(">>") + 2:].split()[0]):
                    return "".join(w)

        o = luau("local w = {} for _, sc in { %s } do local o = znajdz(sc) table.insert(w, sc .. \" \" .. (if o then skrot(o.Source) .. \" \" .. tostring(o:GetAttribute(\"Wdrozone\")) else \"brak brak\")) end return table.concat(w, \"\\n\")"
                 % ", ".join('"%s"' % x for x in nowe))
        stan = {x.split()[0]: x.split()[1:3] for x in o.strip().split("\n") if x.startswith("Moduly/")}
        zadania, rozne = [], []
        for sc, (t, head) in nowe.items():
            w_studio, nasze = stan[sc]
            if w_studio == skrot(t):
                opis = "bez zmian"
            elif w_studio == "brak":
                opis = "nowy moduł"
            elif head is not None and w_studio == skrot(head):
                opis = "do wgrania (w Studio wersja z HEAD)"
            elif w_studio == nasze:
                opis = "do wgrania (w Studio wcześniejsza próba tego narzędzia)"
            else:
                opis = "INNA WERSJA W STUDIO niż w HEAD"
                rozne.append(sc)
            if opis != "bez zmian":
                zadania.append((sc, t))
            if opis != "bez zmian" or "/DaneAktorow/" not in sc:
                print("  %-46s %s" % (sc, opis))
        if wiersze:
            tabela = zrodlo("Moduly/TabelaAktorow")
            for k, nowy in wiersze.items():
                p, q, stary = wiersz(tabela, k)
                if stary == nowy:
                    print("  TabelaAktorow, wiersz %-20s bez zmian" % k)
                    continue
                print("  TabelaAktorow, wiersz %s:" % k)
                for x in difflib.unified_diff(pola(stary), pola(nowy), lineterm="", n=0):
                    if x[:2] not in ("--", "++", "@@"):
                        print("     ", x[:160])
                tabela = tabela[:p] + nowy + tabela[q:]
            if not zadania or tabela != zrodlo("Moduly/TabelaAktorow"):
                zadania.append(("Moduly/TabelaAktorow", tabela))
        if rozne:
            for sc in rozne[:3]:
                print("różnice Studio ↔ HEAD, %s:" % sc)
                for x in list(difflib.unified_diff((nowe[sc][1] or "").split("\n"), zrodlo(sc).split("\n"), "HEAD", "Studio", lineterm="", n=0))[:14]:
                    print("     ", x[:170])
            if a.wdroz and not a.mimo_roznic:
                print("STOP: ktoś zmienił te moduły w Studio — uzgodnij, nic nie wgrałem")
                return 3
        if not a.wdroz or a.porownaj:
            print("do wgrania: %d (--wdroz)" % len(zadania) if zadania else "Studio ma już te wersje")
            return 3 if rozne else 0
        if not zadania:
            print("Studio ma już te wersje")
            return 0
        opis = re.sub(r"\W+", " ", " ".join(a.scenki + a.aktor + a.wspolne))[:60]
        w = luau(WGRAJ.replace("__OPIS__", opis).replace("__ZADANIA__", "\n".join("ustaw(\"%s\", %s)" % (sc, Z.dlugi_napis(t)) for sc, t in zadania)))
        print(w.strip())
        zle = [x for x in w.split("\n") if x.endswith(("ROZNE", "SKLADNIA", "RODZICA"))]
        print("wgrane: %d modułów%s" % (len(zadania), ", BŁĘDY: %d" % len(zle) if zle else ""))
        return 1 if zle else 0


if __name__ == "__main__":
    sys.exit(main())
