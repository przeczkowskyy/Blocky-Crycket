# -*- coding: utf-8 -*-
"""Test dźwięku pojedynków w grze Crycket 11, bez Studio.

    python swiat/strzaly_dzwiek/test_gry.py <luau.exe> [Dzwiek.luau]

1. Prawdziwe Czas.luau, Tempo.luau i plan z Dzwiek.luau liczy luau.exe, dla każdej pary strzał + obrona i obu wyników.
2. Dla każdego z trzech źródeł (tory, poprzednie nagranie KOTKI, dźwięki wbudowane) wycinam z pliku OGG to, co zagra klient, i sprawdzam, czy każda chwila sceny ma swój dźwięk, czy okrzyki są całe,
   czy nie ma dziur i ile torów gra naraz. Kończy się kodem 1, gdy coś nie pasuje (np. po zmianie Tempo.luau bez nowego nagrania).
"""
import json
import pathlib
import subprocess
import sys
import tempfile

import numpy as np

import gra
import miks
from miks import SR

TU = pathlib.Path(__file__).resolve().parent
ZR = TU.parents[1] / "Crycket11" / "zrodla"
ATAKI, OBRONY = ("dzwiek", "zycia", "smok", "czas", "klebek", "zwykly"), ("twierdza", "fala", "tytan", "zwykla")
ODTWARZACZE, ROZRUCH = 5, 0.16
KOTKI = TU.parents[1] / "assets" / "audio" / "arkusz" / "kotki_komplet.ogg"
SZTUCZNE = """
local PUSTE = setmetatable({}, { __index = function() return function() return setmetatable({}, { __index = function() return function() end end }) end end })
local game = { GetService = function() return PUSTE end }
local Instance = { new = function() return setmetatable({}, { __index = function() return function() end end }) end }
local TweenInfo, Enum = { new = function() end }, { EasingStyle = {}, EasingDirection = {} }
local task = { delay = function() end }
"""
GLOWNA = """
local function liczba(x) return if type(x) == "number" then string.format("%.4f", x) elseif type(x) == "string" then '"' .. x .. '"' else "null" end
local function spis(l, pola)
	local w = {}
	for _, x in l do
		local q = {}
		for _, p in pola do table.insert(q, '"' .. p .. '":' .. liczba(x[p])) end
		table.insert(w, "{" .. table.concat(q, ",") .. "}")
	end
	return "[" .. table.concat(w, ",") .. "]"
end
for _, a in ATAKI do for _, o in OBRONY do for _, gol in { false, true } do for _, zr in { "tory", "kotki", "wbudowane" } do
	local C = CZAS(gol, a[2], o[2])
	local T = TEMPO(C)
	local k, s = D.plan(a[1], o[1], gol, T, zr)
	local g = T.gra
	print(string.format('{"atak":"%s","obrona":"%s","gol":%s,"zrodlo":"%s","szybko":%s,"KL":%.4f,"U1":%.4f,"KON":%.4f,"ZD":%.4f,"PEK":%.4f,"WYNIK":%.4f,"NAPIS":%.4f,"KONIEC":%.4f,"k":%s,"s":%s}', a[1], o[1], tostring(gol), zr,
		tostring(T.SZYBKO), g(C.KL), T.LOT[1], T.LOT[2], g(C.ZD), g(C.PEK), T.BRAMKA, T.NAPIS, T.KONIEC, spis(k, { "od", "do_", "z", "nazwa", "sila", "wej", "wyj" }), spis(s, { "g", "co", "sila" })))
end end end end
"""


def czyt(*p):
    return ZR.joinpath(*p).read_text(encoding="utf-8")


def plany(luau, dzwiek):
    kl = czyt("pojedynek", "Wspolne", "Klocki.luau")
    kl = kl[kl.index("local function klucze("):]
    kl = kl[:kl.index("\nend\n") + 5]

    def styl(rodzaj, lista, plik):
        return "{ %s }" % ", ".join('{ "%s", %s }' % (i, str("PROSTY = true" in czyt("pojedynek", rodzaj, i, plik)).lower()) for i in lista)
    kod = (SZTUCZNE + kl + "\nlocal KLOCKI = { klucze = klucze }\nlocal function CZAS(gol, pa, po)\nlocal script = { Parent = { Name = if gol then 'Gol' else 'Obrona', StylAtaku = { PROSTY = pa }, StylObrony = { PROSTY = po } } }\n"
           "local function require(x) return x end\n" + czyt("pojedynek", "Wspolne", "Czas.luau") + "\nend\nlocal function TEMPO(C)\nlocal script = { Parent = { Klocki = KLOCKI, Czas = C } }\nlocal function require(x) return x end\n"
           + czyt("pojedynek", "Wspolne", "Tempo.luau") + "\nend\nlocal D = (function()\n" + pathlib.Path(dzwiek).read_text(encoding="utf-8") + "\nend)()\n"
           + f"local ATAKI = {styl('Ataki', ATAKI, 'StylAtaku.luau')}\nlocal OBRONY = {styl('Obrony', OBRONY, 'StylObrony.luau')}\n" + GLOWNA)
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d) / "plan.luau"
        p.write_text(kod, encoding="utf-8", newline="\n")
        r = subprocess.run([luau, str(p)], capture_output=True, text=True, encoding="utf-8")
    if r.returncode or r.stderr.strip():
        sys.exit("luau: " + (r.stderr or r.stdout)[-1500:])
    return [json.loads(x) for x in r.stdout.splitlines()]


def nagranie(sciezka):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(sciezka), "-f", "s16le", "-ar", str(SR), "-ac", "2", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(b, "<i2").reshape(-1, 2) / 32768


def okrzyki():
    """tor → (początek, koniec) słów, liczone z samych głosów"""
    out = {}
    for n, (lista, wielkie, kon, _) in gra.tory().items():
        gl = [z for z in lista if z[3].get("glos")]
        if gl:
            e = miks.obwiednia(miks.suma(14.0, gl, wielkie).mean(1), 0.02)
            i = np.flatnonzero(e > 0.08 * e.max())
            out[n] = (i[0] / SR, i[-1] / SR)
    return out


def main():
    luau, dzwiek = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else ZR / "klient" / "Dzwiek.luau"
    pliki, glosy, bledy, naraz_max, najgorsze = {"tory": nagranie(gra.CEL), "kotki": nagranie(KOTKI)}, okrzyki(), [], 0, {}
    spis = json.loads(gra.SPIS.read_text(encoding="utf-8"))["chwile_gry"]
    wszystkie = plany(luau, dzwiek)
    for p in wszystkie:
        kto = f"{p['atak']}/{p['obrona']}/{'gol' if p['gol'] else 'obrona'}{'' if p['zrodlo'] == 'tory' else ' (' + p['zrodlo'] + ')'}"
        tory = p["zrodlo"] == "tory"
        zle = lambda co: bledy.append(f"{kto}: {co}")
        # odtwarzacz jest zajęty od zaplanowania startu do końca ściszania
        naraz = max([sum(1 for x in p["k"] if x["od"] <= y["od"] < x["do_"] + (x["wyj"] or 0) + ROZRUCH + 0.05) for y in p["k"]] or [0])
        naraz_max = max(naraz_max, naraz)
        if naraz * (2 if tory else 1) > ODTWARZACZE:
            zle(f"{naraz} naraz, a odtwarzaczy {ODTWARZACZE}")
        if not p["szybko"] and tory:
            for k, w in {"KL": p["KL"], "U1": p["U1"], "KON": p["KON"], "ZD": p["ZD"], "PEK": p["PEK"], "U2" if p["gol"] else "LAP": p["WYNIK"], "NAPIS_GOL" if p["gol"] else "NAPIS_OBRONA": p["NAPIS"]}.items():
                if abs(spis[k] - w) > 0.02:
                    zle(f"nagranie ma {k} w {spis[k]:.2f} s, a scena w {w:.2f} s: puść gra.py i wgraj nowy plik")
        # to, co usłyszy gracz: tory z pliku + chwile stuków
        x = np.zeros((int((p["KONIEC"] + 1) * SR), 2))
        for k in p["k"]:
            if k["do_"] - k["od"] < (0.3 if tory else 0.1):
                zle(f"kawałek {k['nazwa'] or ''} {k['od']:.2f}–{k['do_']:.2f} za krótki")
            a, n = int(k["od"] * SR), int((k["do_"] - k["od"]) * SR)
            if k["wyj"]:  # kawałek z KOTKI: narasta i cichnie
                n += int(k["wyj"] * SR)
                g = np.arange(n) / SR
                glosnosc = k["sila"] * np.minimum(np.minimum(g / k["wej"], 1), np.clip((n / SR - g) / k["wyj"], 0, 1))
            kawalek = pliki[p["zrodlo"]][int(k["z"] * SR): int(k["z"] * SR) + n]
            if k["wyj"]:
                kawalek = kawalek * glosnosc[:len(kawalek), None]
            kawalek = kawalek[:len(x) - a]
            x[a: a + len(kawalek)] += kawalek
            if k["nazwa"] in glosy:
                s1, s2 = glosy[k["nazwa"]]
                if s1 < 0.16 or k["od"] + s2 > k["do_"]:
                    zle(f"okrzyk {k['nazwa']} {s1:.2f}–{s2:.2f} ucięty")
                if s1 < p["U1"] < s2 - 0.02:
                    zle(f"okrzyk {k['nazwa']} wchodzi na kopnięcie")
        slowa = sorted(glosy[k["nazwa"]] for k in p["k"] if k["nazwa"] in glosy)
        if len(slowa) == 2 and slowa[0][1] > slowa[1][0]:
            zle("okrzyki nachodzą na siebie")
        if not p["szybko"] and tory:
            chce = (p["atak"] != "zwykly") + (p["obrona"] != "zwykla")
            if len(slowa) != chce:
                zle(f"okrzyków {len(slowa)}, powinno być {chce}")
        y = miks.filtr(x.mean(1), "highpass", 200)
        chwile = {"kopnięcie": p["U1"], "uderzenie": p["KON"], "wynik": p["WYNIK"], "napis": p["NAPIS"]}
        if not p["szybko"]:
            chwile["pęknięcie planszy"] = p["PEK"]
            if p["zrodlo"] != "wbudowane":
                chwile["zderzenie plansz"] = p["ZD"]
        rms = lambda a, b: 20 * np.log10(np.sqrt((y[int(max(0, a) * SR): int(b * SR)] ** 2).mean()) + 1e-6)
        for n, t in chwile.items():
            if any(abs(s["g"] - t) < 0.06 for s in p["s"]) or (n == "uderzenie" and p["szybko"] and p["gol"]):  # przy golu piłka mija rękawice
                continue
            skok = rms(t - 0.01, t + 0.11) - rms(t - 0.09, t - 0.02)
            if tory:
                najgorsze[n, p["atak"], p["obrona"], p["gol"]] = skok
            if skok < (3 if tory else 0) or rms(t - 0.01, t + 0.11) < -32:
                zle(f"{n} w {t:.2f} s ledwo słychać (skok {skok:+.1f} dB)")
        if not p["szybko"] and tory:  # cisza: nic głośniejszego niż −45 dB
            e = 20 * np.log10(miks.obwiednia(y, 0.03) + 1e-6)[int(0.25 * SR): int((p["NAPIS"] + 0.6) * SR)]
            cicho, dl, naj, gdzie = e < -45, 0, 0, 0
            for i in range(0, len(cicho), 48):
                dl = dl + 1 if cicho[i] else 0
                if dl > naj:
                    naj, gdzie = dl, i / SR + 0.25
            if naj > 200 and p["atak"] != "zwykly":
                zle(f"cisza {naj / 1000:.2f} s do {gdzie:.2f} s")
            if p["atak"] != "zwykly" and rms(p["U1"] + 0.2, p["KON"] - 0.1) < -30:
                zle("lotu nie słychać")
    print(f"par z wynikiem: {len(wszystkie)} (trzy źródła), kawałków naraz najwyżej {naraz_max}, odtwarzaczy {ODTWARZACZE}")
    for n in ("kopnięcie", "uderzenie", "zderzenie plansz", "pęknięcie planszy", "wynik", "napis"):
        w = sorted((v, k) for k, v in najgorsze.items() if k[0] == n)
        if w:
            print(f"  {n:18} skok głośności od {w[0][0]:+.1f} dB ({w[0][1][1]}/{w[0][1][2]}) do {w[-1][0]:+.1f} dB")
    print("okrzyki: " + ", ".join(f"{n[:-7]} {a:.2f}–{b:.2f}" for n, (a, b) in glosy.items() if n.endswith("_Obrona")))
    print("\n".join(bledy) if bledy else "WSZYSTKO DOBRZE")
    sys.exit(bool(bledy))


if __name__ == "__main__":
    main()
