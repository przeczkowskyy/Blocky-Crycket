#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kody promocyjne CatCraftii: lista w DataStore zmieniana bez publikacji gry (Karol 2.01.2027, zadanie: kody z filmów).

    python -B tools/kody_gry.py lista                                       # co jest na liście
    python -B tools/kody_gry.py dodaj PRZYKLAD1 --rybki 500 --diamenty 10 --miejsce --wygasa "2027-01-31 23:59"
    python -B tools/kody_gry.py wylacz PRZYKLAD1                            # od teraz „Code expired”
    python -B tools/kody_gry.py wyniki                                      # użycia kodów i zajęte miejsca z setki
    … --zapisz          naprawdę zapisz (bez tego dodaj i wylacz tylko pokazują, co zrobią)
    … --magazyn-proby   magazyny prób (przyrostek _Studio) — te czyta gra uruchomiona w Studio; bez tego: prawdziwa gra
    … --studio <id>     okno Studio (domyślnie jedyne otwarte okno z CatCraftią)

Działa na otwartym Studio w trybie Edit (most tools/studio_mcp.py) i tylko przy włączonym Game Settings → Security →
„Enable Studio Access to API Services”. Dotyka wyłącznie magazynów z src/server/KodyGry.luau (KodyGry, KodyMiejsca) —
nigdy zapisów graczy; z KodyMiejsca tylko liczy klucze. Serwery gry biorą zmianę po ok. minucie (do 80 s).

Repozytorium jest PUBLICZNE: kod podaje się w wierszu poleceń. Nie wpisuj go do pliku w repo, raportu ani do sejfu,
dopóki nie jest ogłoszony. „dodaj” z istniejącym kodem podmienia jego wpis (kto już go użył, drugi raz nie dostanie).
"""
import argparse
import datetime
import json
import os
import re
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
if TU not in sys.path:
    sys.path.insert(0, TU)
MODUL = os.path.join(os.path.dirname(TU), "src", "server", "KodyGry.luau")

POCZATEK = r'''
local HS = game:GetService("HttpService")
if game:GetService("RunService"):IsRunning() then return "BLAD: Studio w trybie Play — zatrzymaj grę" end
local A = HS:JSONDecode([==[__ARGUMENTY__]==])
local DSS = game:GetService("DataStoreService")
local M = DSS:GetDataStore(A.magazyn)
local function koniec(ok, w)
	return if ok then HS:JSONEncode(w) else "BLAD: " .. tostring(w)
end
'''
LUAU = {
    "okno": r'''
local sv = game:GetService("ServerScriptService"):FindFirstChild("Server")
return if workspace:FindFirstChild("StanGracza") and sv and sv:FindFirstChild("Opcje") then "TAK" else "NIE"
''',
    "lista": POCZATEK + r'''
return koniec(pcall(function()
	return { lista = M:GetAsync(A.klucz_listy) }
end))
''',
    # wpis = nil (brak pola) → wyłączenie: termin ważności na teraz
    "zmien": POCZATEK + r'''
return koniec(pcall(function()
	local bylo = nil
	local function zmien(stara)
		local w = if stara == nil then { kody = {} } else stara
		if type(w) ~= "table" or type(w.kody) ~= "table" then
			error("rekord listy jest zepsuty — nie ruszam")
		end
		bylo = w.kody[A.kod]
		if A.wpis then
			w.kody[A.kod] = A.wpis
		elseif bylo then
			local n = {}
			for k, v in pairs(bylo) do
				n[k] = v
			end
			n.wygasa = os.time()
			w.kody[A.kod] = n
		else
			error("nie ma takiego kodu na liście")
		end
		w.zmieniono = os.time()
		return w
	end
	local nowa = nil
	if A.zapisz then
		nowa = M:UpdateAsync(A.klucz_listy, zmien)
	else
		nowa = zmien(M:GetAsync(A.klucz_listy))
	end
	return { bylo = bylo, jest = nowa.kody[A.kod], zapisano = A.zapisz == true }
end))
''',
    "wyniki": POCZATEK + r'''
return koniec(pcall(function()
	local zajete = 0
	local strony = DSS:GetDataStore(A.magazyn_miejsc):ListKeysAsync(A.klucz_miejsca, 100)
	while true do
		zajete += #strony:GetCurrentPage()
		if strony.IsFinished then
			break
		end
		strony:AdvanceToNextPageAsync()
	end
	return { uzycia = M:GetAsync(A.klucz_uzyc), licznik = M:GetAsync(A.klucz_licznika), zajete = zajete }
end))
''',
}


def zasady():
    """Nazwy magazynów, klucze i granice prosto z modułu gry — jedno miejsce."""
    with open(MODUL, encoding="utf-8-sig") as f:
        t = f.read()
    w = dict(re.findall(r'^K\.(\w+) = "([^"]*)"', t, re.M))
    w.update({k: int(v) for k, v in re.findall(r"^K\.(\w+) = (\d+)\b", t, re.M)})
    g = re.search(r"^K\.Granice = \{ rybki = (\d+), diamenty = (\d+) \}", t, re.M)
    w["rybki"], w["diamenty"] = int(g.group(1)), int(g.group(2))
    return w


def czysty_kod(tekst, maks):
    k = re.sub(r"\s+", "", tekst).upper()
    if not re.fullmatch(r"[A-Z0-9_-]{1,%d}" % maks, k):
        raise SystemExit("Kod może mieć tylko litery A–Z, cyfry, „_” i „-”, najwyżej %d znaków." % maks)
    return k


def argumenty(Z, proba=False, **inne):
    p = Z["PrzyrostekStudio"] if proba else ""
    return dict(inne, magazyn=Z["Magazyn"] + p, magazyn_miejsc=Z["MagazynMiejsc"] + p, klucz_listy=Z["KluczListy"],
                klucz_licznika=Z["KluczLicznika"], klucz_uzyc=Z["KluczUzyc"], klucz_miejsca=Z["KluczMiejsca"])


def skrypt(nazwa, arg):
    return LUAU[nazwa].replace("__ARGUMENTY__", json.dumps(arg))


def data(unix):
    return datetime.datetime.fromtimestamp(unix).strftime("%Y-%m-%d %H:%M") if unix else "bez terminu"


def opis(w):
    if not w:
        return "(nie ma)"
    return "%d Rybek, %d Diamentów, numer miejsca: %s, ważny do: %s" % (
        w.get("rybki") or 0, w.get("diamenty") or 0, "tak" if w.get("miejsce") else "nie", data(w.get("wygasa")))


def uruchom(s, studio, kod):
    r = s.call("execute_luau", {"code": kod, "datamodel_type": "Edit", "studio_id": studio})
    t = (r["text"] or "").strip()
    if r["is_error"] or t.startswith("BLAD"):
        raise SystemExit("Nie udało się: %s\nPrzy błędzie dostępu: Studio → Game Settings → Security → „Enable Studio "
                         "Access to API Services” (włącza człowiek)." % t[:400])
    return t


def okno(s, podane):
    """Okno z CatCraftią: magazyny należą do gry otwartej w oknie, więc nie zgadujemy przy kilku otwartych grach."""
    kandydaci = [podane] if podane else [x.get("id") or x.get("studio_id") for x in s.studios() if isinstance(x, dict)]
    dobre = []
    for sid in kandydaci:
        r = s.call("execute_luau", {"code": LUAU["okno"], "datamodel_type": "Edit", "studio_id": sid}) if sid else None
        if r and not r["is_error"] and (r["text"] or "").strip() == "TAK":
            dobre.append(sid)
    if len(dobre) != 1:
        raise SystemExit("Potrzebne dokładnie jedno okno Studio z CatCraftią w trybie Edit (znalezione: %d) — "
                         "wybierz przez --studio." % len(dobre))
    return dobre[0]


def main(argv=None):
    for st in (sys.stdout, sys.stderr):
        if hasattr(st, "reconfigure"):
            st.reconfigure(encoding="utf-8", errors="replace")
    Z = zasady()
    wspolne = argparse.ArgumentParser(add_help=False)
    wspolne.add_argument("--studio")
    wspolne.add_argument("--magazyn-proby", action="store_true")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="co", required=True)
    sub.add_parser("lista", parents=[wspolne])
    sub.add_parser("wyniki", parents=[wspolne])
    p = sub.add_parser("dodaj", parents=[wspolne])
    p.add_argument("kod")
    p.add_argument("--rybki", type=int, default=0)
    p.add_argument("--diamenty", type=int, default=0)
    p.add_argument("--miejsce", action="store_true", help="kod daje numer miejsca 1–100")
    p.add_argument("--wygasa", help="RRRR-MM-DD GG:MM, czas tego komputera; bez tego kod nie wygasa")
    p.add_argument("--zapisz", action="store_true")
    p = sub.add_parser("wylacz", parents=[wspolne])
    p.add_argument("kod")
    p.add_argument("--zapisz", action="store_true")
    a = ap.parse_args(argv)

    arg = argumenty(Z, a.magazyn_proby)
    if a.co in ("dodaj", "wylacz"):
        arg["kod"], arg["zapisz"] = czysty_kod(a.kod, Z["KodMaks"]), a.zapisz
    if a.co == "dodaj":
        for n in ("rybki", "diamenty"):
            if not 0 <= getattr(a, n) <= Z[n]:
                raise SystemExit("--%s: od 0 do %d (granica z src/server/KodyGry.luau)" % (n, Z[n]))
        if not (a.rybki or a.diamenty or a.miejsce):
            raise SystemExit("Kod nic nie daje: podaj --rybki, --diamenty albo --miejsce.")
        arg["wpis"] = {"rybki": a.rybki, "diamenty": a.diamenty, "miejsce": a.miejsce}
        if a.wygasa:
            try:
                termin = int(datetime.datetime.strptime(a.wygasa, "%Y-%m-%d %H:%M").timestamp())
            except ValueError:
                raise SystemExit('--wygasa w postaci "RRRR-MM-DD GG:MM"')
            if termin <= datetime.datetime.now().timestamp():
                raise SystemExit("--wygasa jest w przeszłości.")
            arg["wpis"]["wygasa"] = termin

    from studio_mcp import StudioError, StudioMCP
    try:
        with StudioMCP() as s:
            w = json.loads(uruchom(s, okno(s, a.studio), skrypt("zmien" if a.co in ("dodaj", "wylacz") else a.co, arg)))
    except StudioError as e:
        raise SystemExit("BŁĄD: %s" % e)
    print("Magazyn: %s (%s)" % (arg["magazyn"], "próby w Studio" if a.magazyn_proby else "prawdziwa gra"))
    if a.co == "lista":
        kody = (w.get("lista") or {}).get("kody") or {}
        teraz = datetime.datetime.now().timestamp()
        for k, v in sorted(kody.items()):
            print("  %-24s %s%s" % (k, opis(v), "  [wygasł]" if v.get("wygasa") and v["wygasa"] <= teraz else ""))
        print("Kodów: %d" % len(kody))
    elif a.co == "wyniki":
        for k, n in sorted((w.get("uzycia") or {}).items(), key=lambda x: -x[1]):
            print("  %-24s %d" % (k, n))
        print("Zajęte miejsca: %d; ostatni nadany numer: %d z %d (1–%d zarezerwowane)" % (
            w["zajete"], w.get("licznik") or Z["Zarezerwowane"], Z["Miejsc"], Z["Zarezerwowane"]))
        print("Użycia dochodzą z serwerów co ok. 5 minut; kod czekający na koniec poradnika liczy się przy wypłacie.")
    else:
        print("Było:  %s\n%s %s" % (opis(w.get("bylo")), "Jest: " if w["zapisano"] else "Będzie:", opis(w["jest"])))
        print("Zapisane — serwery gry wezmą zmianę w ok. minutę." if w["zapisano"]
              else "NA SUCHO: nic nie zapisano. Powtórz z --zapisz.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
