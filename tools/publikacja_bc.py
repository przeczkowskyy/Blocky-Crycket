#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Wersja do wydania gry B&C z pakietów swiat/ (pytanie 90: Karol 25.11 „a” — zdjąć blokady pakiet po pakiecie).

Pakiety Karola w swiat/ działają dziś tylko w Studio: każdy skrypt zaczyna się od strażnika
`if not game:GetService("RunService"):IsStudio() then … end` (poza Studio moduł zwraca pustą tabelę, a serwer usuwa
kontener), a skrypty mają haczyki testowe (BindableFunction Sygnaly/Sterowanie*). Tryb `--publikacja` w zbuduj.py
pakietu buduje źródła bez strażnika i bez bloków prób; to narzędzie robi to dla wszystkich pakietów naraz.

Polecenia (lista i kolejność pakietów: tools/publikacja_bc.json — jedno miejsce):
    python -B tools/publikacja_bc.py --sprawdz          # offline: każdy pakiet `zbuduj.py --sucho --publikacja`
    python -B tools/publikacja_bc.py --wydanie          # Studio (Edit): wszystkie pakiety z --publikacja, znacznik Wydanie
    python -B tools/publikacja_bc.py --proby            # Studio (Edit): z powrotem wersja do prób (jak przed wydaniem)
    python -B tools/publikacja_bc.py --stan             # Studio: odczyt (Publikacja, strażniki, haczyki) — bez zmian
    … [--studio <id>] [--tylko pakiet,pakiet] [--z-panelem-admina]
Od 25.12.2026 (Karol: „mamy nadzieję, że nie mają Admin panelu”) --wydanie zdejmuje z miejsca pakiety z polem
usun_w_wydaniu (panel admina); --proby stawia je z powrotem. Wersja dla testerów z panelem: --wydanie --z-panelem-admina.

Nic tu nie publikuje i nie zapisuje miejsca: publikację (Plik → Opublikuj) robi człowiek po decyzji, tuż po --wydanie,
a zaraz po niej --proby. Znacznik `Wydanie` (data) na Workspace/StanGracza pozwala potwierdzić publikację
(notatka pamięci „publikacja gier z pakietów”: Updated w GetProductInfo ma przeskoczyć).

Biblioteka dla zbuduj.py pakietów (sys.path → tools/):
    import publikacja_bc as PUB
    PUB.dodaj_flage(ap)                                                # --publikacja
    zrodla = PUB.wydanie(zrodla, "stan_gracza", a.publikacja, tekst=3, nazwa=0)
    wykonaj(PUB.kod_kontenera("StanGracza", "stan_gracza", a.publikacja))   # po skryptach: atrybut i haczyki

Co robi wydanie ze źródłem (tylko kopia wysyłana do Studio — pliki w repo się nie zmieniają):
  1. zdejmuje strażnika Studio (pierwsza instrukcja `if not …IsStudio() then` … `end` w kolumnie 0; w bloku tylko
     return / Destroy / warn — inaczej BŁĄD);
  2. wycina bloki prób oznaczone w źródle wierszami `-- @proby` … `-- @/proby` (haczyki tylko testowe);
  3. sprawdza: brak `not …IsStudio()` w kodzie (wyłączenie poza Studio), brak znaczników, brak nazw haczyków
     testowych pakietu (poza komentarzami), składnia (parser tools/walka/luau_mini.py, gdy oryginał się parsuje).
Haczyki „gry” (Sygnaly/Sterowanie*, z których korzysta kod gry: src/ Pawła albo inne pakiety) zostają — opis w JSON.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(TU)
PLIK_DANYCH = os.path.join(TU, "publikacja_bc.json")
KONTENER_ZNACZNIKA = "StanGracza"
ATR_WYDANIA = "Wydanie"
ATR_PUBLIKACJI = "Publikacja"
ZNACZNIK_P = re.compile(r"^[ \t]*-- @proby\b")
ZNACZNIK_K = re.compile(r"^[ \t]*-- @/proby\b")
STRAZNIK = re.compile(r'^if not (?:game:GetService\("RunService"\)|RunService):IsStudio\(\) then[ \t]*$')
STRAZNIK_1 = re.compile(r'^if not (?:game:GetService\("RunService"\)|RunService):IsStudio\(\) then (.*) end[ \t]*$')
WNETRZE_STRAZNIKA = re.compile(r"^(return\b.*|(script|script\.Parent|kontener|script\.Parent\.Parent)(:Destroy\(\))?"
                               r"|\w+(\.\w+)*:Destroy\(\)|warn\(.*\)|print\(.*\)|)$")
WYLACZENIE = re.compile(r"\bnot\s+(?:game:GetService\(\s*\"RunService\"\s*\)|RunService|\w+)\s*:\s*IsStudio\s*\(\s*\)")
ZOSTAW = "-- (wydanie: bez strażnika Studio — tools/publikacja_bc.py)"
_DANE = None


class BladWydania(Exception):
    pass


# ------------------------------------------------------------------ dane

def dane():
    global _DANE
    if _DANE is None:
        with open(PLIK_DANYCH, encoding="utf-8") as f:
            _DANE = json.load(f)
    return _DANE


def wpis(pakiet):
    for p in dane()["pakiety"]:
        if p["pakiet"] == pakiet:
            return p
    raise BladWydania("pakietu %s nie ma w tools/publikacja_bc.json" % pakiet)


def haczyki_testowe(pakiet):
    return list(wpis(pakiet).get("haczyki_testowe", []))


# ------------------------------------------------------------------ źródła

def bez_komentarzy(tekst):
    """Kod bez komentarzy Luau (napisy zostają, wiersze zostają na swoich miejscach)."""
    w, i, n = [], 0, len(tekst)
    while i < n:
        c = tekst[i]
        if c == "-" and tekst.startswith("--", i):
            m = re.match(r"--\[(=*)\[", tekst[i:])
            if m:
                koniec = tekst.find("]" + m.group(1) + "]", i + len(m.group(0)))
                koniec = n if koniec < 0 else koniec + len(m.group(1)) + 2
                w.append("\n" * tekst.count("\n", i, koniec))
                i = koniec
            else:
                k = tekst.find("\n", i)
                i = n if k < 0 else k
            continue
        if c in "\"'`":
            j = i + 1
            while j < n and tekst[j] != c and tekst[j] != "\n":
                j += 2 if tekst[j] == "\\" else 1
            w.append(tekst[i:j + 1])
            i = j + 1
            continue
        if c == "[":
            m = re.match(r"\[(=*)\[", tekst[i:])
            if m:
                koniec = tekst.find("]" + m.group(1) + "]", i + len(m.group(0)))
                koniec = n if koniec < 0 else koniec + len(m.group(1)) + 2
                w.append(tekst[i:koniec])
                i = koniec
                continue
        w.append(c)
        i += 1
    return "".join(w)


def bez_straznika(tekst):
    """(tekst, czy_zdjety) — zdejmuje pierwszy strażnik Studio w kolumnie 0 (poza komentarzami)."""
    wiersze = tekst.split("\n")
    kod = bez_komentarzy(tekst).split("\n")
    for i, w in enumerate(kod):
        if STRAZNIK_1.match(w):
            if not WNETRZE_STRAZNIKA.match(STRAZNIK_1.match(w).group(1).strip()):
                raise BladWydania("strażnik w wierszu %d robi coś więcej niż return/Destroy" % (i + 1))
            return "\n".join(wiersze[:i] + [ZOSTAW] + wiersze[i + 1:]), True
        if STRAZNIK.match(w):
            # blok strażnika: krótki, kończy skrypt (`return` z jednym wcięciem); bywa w nim atrapa modułu
            for j in range(i + 1, min(i + 16, len(kod))):
                if kod[j].rstrip() == "end":
                    if not any(re.match(r"^\treturn\b", kod[k]) for k in range(i + 1, j)):
                        raise BladWydania("strażnik w wierszu %d nie kończy skryptu (`return`) — sprawdź ręcznie" % (i + 1))
                    return "\n".join(wiersze[:i] + [ZOSTAW] + wiersze[j + 1:]), True
            raise BladWydania("strażnik w wierszu %d bez `end` w kolumnie 0 w 15 wierszach" % (i + 1))
    return tekst, False


def bez_prob(tekst):
    """(tekst, ile_blokow) — wycina wiersze od `-- @proby` do `-- @/proby` włącznie."""
    wynik, ile, otwarty = [], 0, None
    for i, w in enumerate(tekst.split("\n")):
        if ZNACZNIK_P.match(w):
            if otwarty is not None:
                raise BladWydania("znacznik @proby w wierszu %d przed zamknięciem bloku z wiersza %d" % (i + 1, otwarty))
            otwarty = i + 1
            continue
        if ZNACZNIK_K.match(w):
            if otwarty is None:
                raise BladWydania("znacznik @/proby w wierszu %d bez początku" % (i + 1))
            otwarty = None
            ile += 1
            continue
        if otwarty is None:
            wynik.append(w)
    if otwarty is not None:
        raise BladWydania("blok @proby z wiersza %d bez zamknięcia" % otwarty)
    return "\n".join(wynik), ile


_PARSER = []


def _parser():
    if not _PARSER:
        try:  # po ścieżce, bez dopisywania tools/walka do sys.path (tam jest m.in. tempo.py)
            import importlib.util
            spec = importlib.util.spec_from_file_location("luau_mini_wydania", os.path.join(TU, "walka", "luau_mini.py"))
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            _PARSER.append(mod)
        except Exception:  # noqa: BLE001 — bez parsera kontrola składni jest pomijana
            _PARSER.append(None)
    return _PARSER[0]


def parsuje_sie(tekst, nazwa):
    LM = _parser()
    if LM is None:
        return None
    try:
        LM.Parser(tekst, nazwa, LM.Interpreter()).program()
        return True
    except Exception:  # noqa: BLE001
        return False


def problemy(tekst, nazwa, haczyki=()):
    """Lista problemów źródła po wydaniu (pusta = gotowe)."""
    kod = bez_komentarzy(tekst)
    w = []
    for nr, wiersz in enumerate(kod.split("\n"), 1):
        if WYLACZENIE.search(wiersz):
            w.append("%s:%d: wyłączenie poza Studio: %s" % (nazwa, nr, wiersz.strip()[:100]))
    for nr, wiersz in enumerate(tekst.split("\n"), 1):
        if ZNACZNIK_P.match(wiersz) or ZNACZNIK_K.match(wiersz):
            w.append("%s:%d: został znacznik bloku prób" % (nazwa, nr))
    for h in haczyki:
        n = h.split("/")[-1]
        for nr, wiersz in enumerate(kod.split("\n"), 1):
            if re.search(r"\b%s\b" % re.escape(n), wiersz):
                w.append("%s:%d: haczyk testowy %s w kodzie: %s" % (nazwa, nr, n, wiersz.strip()[:100]))
    return w


def wydanie_zrodla(tekst, nazwa, haczyki=(), skladnia=True):
    """(nowy tekst, opis) albo BladWydania."""
    t1, straz = bez_straznika(tekst)
    t2, bloki = bez_prob(t1)
    zle = problemy(t2, nazwa, haczyki)
    if zle:
        raise BladWydania("; ".join(zle))
    if skladnia and (straz or bloki) and parsuje_sie(tekst, nazwa) and parsuje_sie(t2, nazwa) is False:
        raise BladWydania("%s: po wycięciu źródło się nie parsuje" % nazwa)
    return t2, {"straznik": straz, "bloki": bloki}


def dodaj_flage(ap):
    ap.add_argument("--publikacja", action="store_true",
                    help="wersja do wydania: bez strażnika Studio i bez haczyków testowych (tools/publikacja_bc.py)")


def wydanie(zrodla, pakiet, publikacja, tekst=3, nazwa=0, skladnia=True):
    """Zwraca listę krotek z tekstem po wydaniu (bez --publikacja: bez zmian). Przy błędzie kończy program."""
    if not publikacja:
        return zrodla
    try:
        hz = haczyki_testowe(pakiet)
    except BladWydania as e:
        sys.exit("BŁĄD wydania: %s" % e)
    nowe, straz, bloki, bledy = [], 0, 0, []
    for z in zrodla:
        z = list(z)
        try:
            z[tekst], opis = wydanie_zrodla(z[tekst], str(z[nazwa]), hz, skladnia)
            straz += opis["straznik"]
            bloki += opis["bloki"]
        except BladWydania as e:
            bledy.append(str(e) if str(z[nazwa]) in str(e) else "%s: %s" % (z[nazwa], e))
        nowe.append(tuple(z))
    for b in bledy:
        print("  BŁĄD wydania:", b)
    if bledy:
        sys.exit("BŁĄD wydania %s: %d źródeł do poprawy (nic nie wysłano)" % (pakiet, len(bledy)))
    print("[wydanie] %s: %d źródeł, strażnik zdjęty w %d, wycięte bloki prób: %d, haczyki testowe poza wydaniem: %s — OK"
          % (pakiet, len(nowe), straz, bloki, ", ".join(hz) or "brak"))
    return nowe


def kod_kontenera(kontener, pakiet, publikacja):
    """Luau (tryb Edit): atrybut Publikacja i haczyki testowe (wydanie: usunięte; próby: przywrócone, gdy ich brak)."""
    hz = haczyki_testowe(pakiet)
    zakazane = wpis(pakiet).get("zakazane_w_wydaniu", {})
    return r'''
local f = workspace:FindFirstChild(%s)
if not f or f:GetAttribute("Wygenerowane") ~= true then
	return "STOP: brak kontenera %s"
end
local wydanie = %s
if wydanie then
	for a, v in game:GetService("HttpService"):JSONDecode(%s) do
		if f:GetAttribute(a) == v then
			return "STOP: w wydaniu nie może być atrybutu " .. a .. " = " .. tostring(v) .. " na " .. f.Name
		end
	end
end
local zmiany = {}
for _, sc in { %s } do
	local cz = string.split(sc, "/")
	local rodzic = f:FindFirstChild(cz[1])
	local o = rodzic and rodzic:FindFirstChild(cz[2])
	if wydanie and o then
		o:Destroy()
		table.insert(zmiany, "-" .. sc)
	elseif not wydanie and rodzic and not o then
		o = Instance.new("BindableFunction")
		o.Name = cz[2]
		o.Parent = rodzic
		table.insert(zmiany, "+" .. sc)
	end
end
f:SetAttribute("%s", if wydanie then true else nil)
game:GetService("ChangeHistoryService"):SetWaypoint(%s .. (if wydanie then ": wersja do wydania" else ": wersja do prób"))
return "Publikacja = " .. tostring(f:GetAttribute("%s")) .. "; haczyki testowe: " .. (if #zmiany > 0 then table.concat(zmiany, ", ") else "bez zmian")
''' % (json.dumps(kontener), kontener, "true" if publikacja else "false", json.dumps(json.dumps(zakazane)),
       ", ".join(json.dumps(h) for h in hz),
       ATR_PUBLIKACJI, json.dumps(kontener), ATR_PUBLIKACJI)


# ------------------------------------------------------------------ Studio (całość)

def _luau_stanu(kontenery):
    return r'''
local H = game:GetService("HttpService")
local w = {}
local wzory = { 'if not game:GetService("RunService"):IsStudio() then', "if not RunService:IsStudio() then" }
for _, n in { %s } do
	local k = workspace:FindFirstChild(n)
	if not k then
		w[n] = { brak = true }
		continue
	end
	local skrypty, zeStraznikiem, znaczniki = 0, 0, 0
	local scenki = {}
	for _, d in k:GetDescendants() do
		if d:IsA("LuaSourceContainer") then
			skrypty += 1
			local s = "\n" .. d.Source
			for _, wz in wzory do
				if string.find(s, "\n" .. wz, 1, true) then
					zeStraznikiem += 1
					if n == "TestWalki2" and d.Parent.Name == "Moduly" and string.match(d.Name, "^Scenka%%u") then
						table.insert(scenki, d.Name)
					end
					break
				end
			end
			if string.find(s, "\n-- @proby", 1, true) or string.find(s, "\t-- @proby", 1, true) then
				znaczniki += 1
			end
		end
	end
	local sy = k:FindFirstChild("Sygnaly")
	local hz = {}
	if sy then
		for _, o in sy:GetChildren() do
			if string.sub(o.Name, 1, 10) == "Sterowanie" then
				table.insert(hz, o.Name)
			end
		end
	end
	table.sort(hz)
	w[n] = { skrypty = skrypty, zeStraznikiem = zeStraznikiem, zeZnacznikami = znaczniki, scenkiZeStraznikiem = scenki,
		publikacja = k:GetAttribute("%s"), haczyki = hz, wydanie = k:GetAttribute("%s") }
end
return H:JSONEncode(w)
''' % (", ".join(json.dumps(k) for k in kontenery), ATR_PUBLIKACJI, ATR_WYDANIA)


def scenki_w_budowie(x):
    """Scenki umiejętności (TestWalki2/Moduly/Scenka<Nazwa>) wgrane do Studio, ale jeszcze nie w repo: druga osoba je
    właśnie robi. Zostają ze strażnikiem, a wczytywanie scenek w OdtwarzaczWalki2 (pcall) pomija je poza Studio
    i umiejętność gra dawny efekt — nie zatrzymują więc wydania. Scenka z repo ze strażnikiem to nadal błąd."""
    zrodla = os.path.join(REPO, "swiat", "test_walki2", "zrodla")
    return sorted(n for n in x.get("scenkiZeStraznikiem") or [] if not os.path.exists(os.path.join(zrodla, n + ".luau")))


def _studio(sid_arg):
    for p in (TU, os.path.join(REPO, "swiat", "test_walki_roblox")):
        if p not in sys.path:
            sys.path.insert(0, p)
    from studio_mcp import StudioMCP  # noqa: E402
    from cel_studio import MIEJSCE, wybierz_studio  # noqa: E402
    s = StudioMCP(timeout=240).__enter__()
    sid = wybierz_studio(s, sid_arg)
    return s, sid, MIEJSCE


def _wykonaj(s, sid, miejsce, kod):
    kod = ('if game.PlaceId ~= %d then return "STOP: inne miejsce (PlaceId " .. tostring(game.PlaceId) .. ")" end\n'
           % miejsce) + kod
    r = s.call("execute_luau", {"code": kod, "datamodel_type": "Edit", "studio_id": sid}, timeout=240)
    t = (r.get("text") or "").strip()
    if r.get("is_error") or t.startswith("STOP"):
        raise BladWydania("Studio: " + t[:600])
    return t


def _pakiety(tylko):
    P = dane()["pakiety"]
    if tylko:
        nazwy = [x for x in tylko.split(",") if x]
        brak = [n for n in nazwy if n not in [p["pakiet"] for p in P]]
        if brak:
            sys.exit("nie ma pakietów: %s" % ", ".join(brak))
        P = [p for p in P if p["pakiet"] in nazwy]
    return P


def _uruchom(p, argumenty, studio, limit):
    sk = os.path.join(REPO, "swiat", p["pakiet"], "zbuduj.py")
    cmd = [sys.executable, "-B", sk] + argumenty + (["--studio", studio] if studio and "--sucho" not in argumenty else [])
    t0 = time.time()
    # skrypty pakietów i ich podprocesy piszą polskie znaki i ⚙ — bez tego konsola Windows (cp1250) przerywa budowanie
    srodowisko = dict(os.environ, PYTHONIOENCODING="utf-8")
    r = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=limit,
                       env=srodowisko)
    return r.returncode, (r.stdout or "") + (r.stderr or ""), time.time() - t0


def sprawdz(tylko=""):
    """Offline: każdy pakiet `zbuduj.py --sucho --publikacja` (źródła po wydaniu, kontrola). Kod 0 = wszystko OK."""
    zle = 0
    for p in _pakiety(tylko):
        kod, wyj, t = _uruchom(p, ["--sucho", "--publikacja"], None, 900)
        wiersz = [w for w in wyj.splitlines() if w.startswith("[wydanie]")]
        ok = kod == 0 and wiersz and all(w.endswith("— OK") for w in wiersz)
        zle += 0 if ok else 1
        print("%-22s %s (%.0f s)%s" % (p["pakiet"], "OK" if ok else "BŁĄD (kod %s)" % kod, t,
                                       ("  " + " | ".join(x.split(": ", 1)[1] for x in wiersz)) if ok else ""))
        if not ok:
            for w in wyj.splitlines()[-15:]:
                print("    " + w)
    print("sprawdz: %s" % ("wszystkie pakiety gotowe do wydania" if not zle else "%d pakietów z błędami" % zle))
    return 1 if zle else 0


def stan(studio=None, tylko=""):
    P = _pakiety(tylko)
    s, sid, miejsce = _studio(studio)
    try:
        w = json.loads(_wykonaj(s, sid, miejsce, _luau_stanu([k for p in P for k in p["kontenery"]])))
        zle_plyty = plyty_krain(s, sid, miejsce)
    finally:
        s.__exit__(None, None, None)
    print("płyty krain: " + ("zgodne z danymi potworów" if not zle_plyty else "NIEZGODNE: " + "; ".join(zle_plyty)))
    for p in P:
        for k in p["kontenery"]:
            x = w.get(k, {})
            if x.get("brak"):
                print("%-22s %-20s BRAK KONTENERA" % (p["pakiet"], k))
                continue
            print("%-22s %-20s Publikacja=%-5s skryptów %3d, ze strażnikiem %3d, ze znacznikami prób %2d, haczyki: %s%s"
                  % (p["pakiet"], k, x.get("publikacja"), x.get("skrypty", 0), x.get("zeStraznikiem", 0),
                     x.get("zeZnacznikami", 0), ", ".join(x.get("haczyki") or []) or "-",
                     ("  Wydanie=" + x["wydanie"]) if x.get("wydanie") else ""))
    return w


def _plyty_z_danych():
    """[(plik, biom, ścieżka, [x, y, z, sx, sy, sz])] z DanePotworow*.luau krain (te z `plyta = false` pomija)."""
    import glob
    w = []
    for f in sorted(glob.glob(os.path.join(REPO, "swiat", "*_pas_gra", "zrodla", "DanePotworow*.luau"))):
        t = open(f, encoding="utf-8").read()
        n = re.search(r'biom = \{\s*nazwa = "(\w+)"', t)
        m = re.search(r'plyta = \{ sciezka = "([^"]+)", pozycja = \{ ([^}]+) \}, rozmiar = \{ ([^}]+) \}', t)
        if n and m:
            liczby = [float(x) for x in (m.group(2) + "," + m.group(3)).split(",") if x.strip()]
            w.append((os.path.basename(f), n.group(1), m.group(1), liczby))
    return w


def plyty_krain(s, sid, miejsce):
    """Serwer krainy nie stawia potworów, gdy płyta gruntu w Studio różni się od danych o ponad 0,5 (StanBiomu
    „zle_polozenie”). Mapa zmienia się w Studio osobno od danych — 23.12.2026 Dżungla została tak bez potworów."""
    zle = []
    for plik, biom, sciezka, dane_plyty in _plyty_z_danych():
        r = _wykonaj(s, sid, miejsce, (
            'local o = workspace:FindFirstChild("%s") for _, x in string.split("%s", "/") do o = o and o:FindFirstChild(x) end '
            'if not o then return "BRAK" end local p, r = o.Position, o.Size '
            'return string.format("%%.3f,%%.3f,%%.3f,%%.3f,%%.3f,%%.3f", p.X, p.Y, p.Z, r.X, r.Y, r.Z)')
            % (biom, sciezka)).strip()
        try:
            w_studio = [float(x) for x in r.split(",")]
        except ValueError:
            zle.append("%s: %s w Studio: %s" % (biom, sciezka, r[:80]))
            continue
        if len(w_studio) != 6 or any(abs(a - b) > 0.5 for a, b in zip(w_studio, dane_plyty)):
            zle.append("%s: płyta w Studio %s, dane %s (%s)" % (biom, w_studio, dane_plyty, plik))
    return zle


def _tryb_edit(studio):
    s, sid, _ = _studio(studio)
    try:
        st = s.call("get_studio_state", {"studio_id": sid})["text"]
    finally:
        s.__exit__(None, None, None)
    if "Current Studio Mode: Edit" not in st:
        sys.exit("Studio nie jest w trybie Edit (ktoś gra?) — nic nie zmieniam.\n" + st)


def buduj(publikacja, studio=None, tylko="", z_panelem=False):
    """--wydanie / --proby: wszystkie pakiety po kolei; przy pierwszym błędzie stop."""
    def usuwany(p):
        return bool(publikacja and p.get("usun_w_wydaniu") and not z_panelem)

    P = _pakiety(tylko)
    _tryb_edit(studio)
    if publikacja:
        s, sid, miejsce = _studio(studio)
        try:
            zle_plyty = plyty_krain(s, sid, miejsce)
        finally:
            s.__exit__(None, None, None)
        if zle_plyty:
            print("STOP: w tych krainach nie byłoby potworów — popraw mapę w Studio albo dane:")
            for x in zle_plyty:
                print("    " + x)
            return 1
    klucz = "wydanie" if publikacja else "proby"
    t0 = time.time()
    for p in P:
        argumenty = list(p["usun_w_wydaniu"]) if usuwany(p) else list(p[klucz]) + (["--publikacja"] if publikacja else [])
        kod, wyj, t = _uruchom(p, argumenty, studio, 1800)
        if kod != 0 and "placeId None" in wyj:  # lista okien Studio chwilowo bez placeId — jedna powtórka
            time.sleep(3)
            kod, wyj, t = _uruchom(p, argumenty, studio, 1800)
        ostatnie = [w for w in wyj.splitlines() if w.strip()][-1:] or [""]
        wiersz = [w for w in wyj.splitlines() if w.startswith("[wydanie]") or "Publikacja = " in w]
        print("%-22s %s (%.0f s) %s" % (p["pakiet"], "OK" if kod == 0 else "BŁĄD (kod %s)" % kod, t,
                                         " | ".join(x.strip()[:160] for x in wiersz) or ostatnie[0].strip()[:160]))
        if kod != 0:
            for w in wyj.splitlines()[-20:]:
                print("    " + w)
            print("PRZERWANO na %s. Miejsce jest w stanie mieszanym — po poprawce powtórz, albo wróć do prób: "
                  "python -B tools/publikacja_bc.py --proby" % p["pakiet"])
            return 1
    s, sid, miejsce = _studio(studio)
    try:
        if publikacja and not tylko:
            znak = time.strftime("%Y-%m-%d %H:%M") + " wydanie (tools/publikacja_bc.py)"
            print("znacznik:", _wykonaj(s, sid, miejsce, (
                'local k = workspace:FindFirstChild("%s") if not k then return "STOP: brak %s" end '
                'game:GetService("ChangeHistoryService"):SetWaypoint("Wydanie: przed znacznikiem") '
                'k:SetAttribute("%s", "%s") '
                'game:GetService("ChangeHistoryService"):SetWaypoint("Wydanie: znacznik") '
                'return "%s = " .. k:GetAttribute("%s")') % (KONTENER_ZNACZNIKA, KONTENER_ZNACZNIKA, ATR_WYDANIA, znak,
                                                             ATR_WYDANIA, ATR_WYDANIA)))
        elif not publikacja:
            print("znacznik:", _wykonaj(s, sid, miejsce, (
                'local k = workspace:FindFirstChild("%s") if k and k:GetAttribute("%s") ~= nil then '
                'k:SetAttribute("%s", nil) return "zdjęty" end return "nie było"')
                % (KONTENER_ZNACZNIKA, ATR_WYDANIA, ATR_WYDANIA)))
        w = json.loads(_wykonaj(s, sid, miejsce, _luau_stanu([k for p in P for k in p["kontenery"]])))
    finally:
        s.__exit__(None, None, None)
    zle = []
    for p in P:
        for k in p["kontenery"]:
            x = w.get(k, {})
            if usuwany(p):
                print("%s: %s" % (k, "zdjęty na czas wydania" if x.get("brak") else "DALEJ W MIEJSCU"))
                if not x.get("brak"):
                    zle.append("%s: miał być zdjęty na czas wydania" % k)
                continue
            testowe = [h.split("/")[-1] for h in p.get("haczyki_testowe", [])]
            if x.get("brak"):
                zle.append("%s: brak kontenera" % k)
            w_budowie = scenki_w_budowie(x) if publikacja else []
            if w_budowie:
                print("scenki w budowie (gra je pomija, gra dawny efekt): " + ", ".join(w_budowie))
            if x.get("brak"):
                pass
            elif publikacja and (x.get("publikacja") is not True or x.get("zeStraznikiem", 0) > len(w_budowie)
                                 or x.get("zeZnacznikami")
                                 or set(testowe) & set(x.get("haczyki") or [])):
                zle.append("%s: Publikacja=%s, ze strażnikiem %s, ze znacznikami %s, haczyki %s"
                           % (k, x.get("publikacja"), x.get("zeStraznikiem"), x.get("zeZnacznikami"), x.get("haczyki")))
            elif not publikacja and (x.get("publikacja") is not None or not set(testowe) <= set(x.get("haczyki") or [])):
                zle.append("%s: Publikacja=%s, haczyki %s" % (k, x.get("publikacja"), x.get("haczyki")))
    print("kontrola w Studio: %s (%.0f s)" % ("zgodne" if not zle else "NIEZGODNE: " + "; ".join(zle), time.time() - t0))
    return 1 if zle else 0


def main():
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Wersja do wydania gry B&C z pakietów swiat/ (bez publikacji)")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--sprawdz", action="store_true", help="offline: źródła wszystkich pakietów w trybie wydania")
    g.add_argument("--wydanie", action="store_true", help="Studio: wszystkie pakiety z --publikacja + znacznik Wydanie")
    g.add_argument("--proby", action="store_true", help="Studio: z powrotem wersja do prób")
    g.add_argument("--stan", action="store_true", help="Studio: tylko odczyt")
    ap.add_argument("--studio", default=None, help="studio_id (gdy otwartych jest kilka okien Studio)")
    ap.add_argument("--tylko", default="", help="pakiety po przecinku (domyślnie wszystkie z publikacja_bc.json)")
    ap.add_argument("--z-panelem-admina", action="store_true",
                    help="--wydanie: zostaw też pakiety, które zwykle są zdejmowane na czas wydania (panel admina)")
    a = ap.parse_args()
    try:
        if a.sprawdz:
            return sprawdz(a.tylko)
        if a.stan:
            stan(a.studio, a.tylko)
            return 0
        return buduj(a.wydanie, a.studio, a.tylko, a.z_panelem_admina)
    except BladWydania as e:
        print("BŁĄD:", e)
        return 2


if __name__ == "__main__":
    sys.exit(main())
