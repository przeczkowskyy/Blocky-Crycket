#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Wdrożenie dalekiego tła krain (swiat/biomy/dalekie_tlo.py) w Roblox Studio — osobne kontenery LasPasTlo, BagnoPasTlo,
DzunglaPasTlo; kontenerów krain (LasPas, BagnoPas, DzunglaPas) nie dotyka.

    python -B swiat/biomy/dalekie_tlo_studio.py --sucho                  # bez Studio: co by zbudował
    python -B swiat/biomy/dalekie_tlo_studio.py --sprawdz                # Studio, tylko odczyt: stan kontenerów tła
    python -B swiat/biomy/dalekie_tlo_studio.py --kraina las             # budowa / odbudowa (Studio w Edit)
    python -B swiat/biomy/dalekie_tlo_studio.py --kraina las --usun      # usunięcie kontenera tła
    --kraina las,bagno,dzungla (domyślnie wszystkie)   --baza <rew|plik> (domyślnie HEAD)
    Po każdym wdrożeniu kopia wdrożonego pliku zostaje w folderze tymczasowym systemu (bc_dalekie_tlo_wdrozone/) —
    następne wdrożenie z tego komputera przyjmuje kontener zgodny z tą kopią (iteracje przed commitem).

Zanim cokolwiek zmieni (wspólne miejsce Team Create): właściwe miejsce, Studio w Edit; kontener tła albo go nie ma,
albo ma atrybut Wygenerowane i stoi w Studio DOKŁADNIE tak jak w wersji bazowej (HEAD: git show
HEAD:swiat/biomy/dalekie_tlo/<kraina>.json) albo jak w bieżącym pliku (wtedy nic do zrobienia) — każda część:
nazwa, położenie i rozmiar co do 0,02 st, kolor; inaczej czyjaś praca albo inna wersja → STOP. Budowa: narzędzia
tools/studio_buduj.py (punkt ChangeHistory przed i po, kasuje tylko kontener z atrybutem Wygenerowane), potem modele
tła dostają LevelOfDetail = StreamingMesh (z daleka uproszczona bryła, także poza promieniem streamingu) i kontrola:
Studio = plik, liczba części kontenerów krain bez zmian. Lighting nietknięty, nic nie zapisuje ani nie publikuje.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "tools"))
sys.path.insert(0, os.path.join(REPO, "swiat", "test_walki_roblox"))

from swiat.biomy import dalekie_tlo as DT  # noqa: E402

MIEJSCE = 129485428021967
PACZKA_N = 300
KRAINY_STUDIO = ("LasPas", "BagnoPas", "DzunglaPas")
KOPIE = os.path.join(tempfile.gettempdir(), "bc_dalekie_tlo_wdrozone")

STAN = r'''
if game.PlaceId ~= __MIEJSCE__ then return "STOP: inne miejsce" end
if game:GetService("RunService"):IsRunning() then return "STOP: Studio jest w trybie Play" end
local wynik = {}
for _, n in __KRAINY__ do
	local f = workspace:FindFirstChild(n)
	local c = 0
	if f then for _, d in f:GetDescendants() do if d:IsA("BasePart") then c += 1 end end end
	table.insert(wynik, n .. "=" .. c)
end
return table.concat(wynik, " ")
'''

ZGODNOSC = r'''
local f = workspace:FindFirstChild("__KORZEN__")
if not f then return "BRAK" end
if f:GetAttribute("Wygenerowane") ~= true then return "STOP: Workspace/__KORZEN__ bez atrybutu Wygenerowane — nie ruszam" end
local W = __WIERSZE__
local czesci = {}
for _, d in f:GetDescendants() do if d:IsA("BasePart") then table.insert(czesci, d) end end
if #czesci ~= #W then return "INNA: w Studio " .. #czesci .. " części, w wersji " .. #W end
local kubel = {}
for _, d in czesci do
	local k = math.floor(d.Position.X / 4) .. ":" .. math.floor(d.Position.Z / 4)
	kubel[k] = kubel[k] or {}
	table.insert(kubel[k], d)
end
local zajete, brak = {}, 0
for _, r in W do
	local znal = false
	local bx, bz = math.floor(r[2] / 4), math.floor(r[4] / 4)
	for dx = -1, 1 do
		for dz = -1, 1 do
			for _, d in kubel[(bx + dx) .. ":" .. (bz + dz)] or {} do
				if not znal and not zajete[d] and d.Name == r[1]
					and (d.Position - Vector3.new(r[2], r[3], r[4])).Magnitude < 0.02
					and (d.Size - Vector3.new(r[5], r[6], r[7])).Magnitude < 0.02
					and string.upper(d.Color:ToHex()) == r[8] then
					zajete[d] = true
					znal = true
				end
			end
		end
	end
	if not znal then brak += 1 end
end
if brak > 0 then return "INNA: brak " .. brak .. " z " .. #W .. " części wersji" end
return "ZGODNA"
'''

NISKI_DETAL = r'''
local f = workspace:FindFirstChild("__KORZEN__")
local n, m = 0, 0
for _, d in f:GetDescendants() do
	if d:IsA("Model") then
		m += 1
		if d.LevelOfDetail ~= Enum.ModelLevelOfDetail.StreamingMesh then
			d.LevelOfDetail = Enum.ModelLevelOfDetail.StreamingMesh
			n += 1
		end
	end
end
game:GetService("ChangeHistoryService"):SetWaypoint("Dalekie tło: StreamingMesh __KORZEN__")
return "modeli " .. m .. ", ustawionych teraz " .. n
'''


def wiersze(d):
    """[nazwa, x, y, z, sx, sy, sz, KOLOR] każdej części — do porównania ze Studio."""
    return [[c[14], c[2], c[3], c[4], c[8], c[9], c[10], c[11].upper()] for c in d["czesci"]]


def wersja_bazowa(rew, kid):
    sciezka = "swiat/biomy/dalekie_tlo/%s.json" % kid
    if os.path.isfile(rew):
        with open(rew, encoding="utf-8") as f:
            return json.load(f)
    t = subprocess.run(["git", "show", "%s:%s" % (rew, sciezka)], cwd=REPO, capture_output=True)
    if t.returncode:
        return None                                            # pliku nie ma w tej rewizji (pierwsze wdrożenie)
    return json.loads(t.stdout.decode("utf-8"))


def main():
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Dalekie tło krain w Studio (osobne kontenery)")
    ap.add_argument("--kraina", default="las,bagno,dzungla")
    ap.add_argument("--sucho", action="store_true")
    ap.add_argument("--sprawdz", action="store_true")
    ap.add_argument("--usun", action="store_true")
    ap.add_argument("--baza", default="HEAD")
    ap.add_argument("--studio", default=None)
    a = ap.parse_args()
    wybrane = [K for K in DT.KRAINY if K["id"] in a.kraina.split(",")]
    if not wybrane:
        sys.exit("BŁĄD: nieznana kraina %r" % a.kraina)
    pliki = {}
    for K in wybrane:
        with open(DT.plik(K["id"]), encoding="utf-8") as f:
            pliki[K["id"]] = json.load(f)
        print("%s → Workspace/%s: %d części, %d grup" % (K["id"], K["kontener"], len(pliki[K["id"]]["czesci"]),
                                                      len(pliki[K["id"]]["grupy"])))
    if a.sucho:
        return
    if not a.sprawdz and not a.usun:
        t = subprocess.run([sys.executable, "-B", os.path.join(TU, "dalekie_tlo.py"), "--sprawdz"], cwd=REPO,
                           capture_output=True, text=True, encoding="utf-8")
        if t.returncode:
            sys.exit("STOP: kontrola dalekie_tlo.py --sprawdz nie przeszła:\n" + t.stdout[-1500:])
    import studio_buduj as SB  # noqa: E402
    from cel_studio import MIEJSCE as MIEJSCE_GRY, wybierz_studio  # noqa: E402
    from studio_mcp import StudioMCP, StudioError  # noqa: E402
    if MIEJSCE_GRY != MIEJSCE:
        sys.exit("BŁĄD: placeId w cel_studio.py ≠ %s" % MIEJSCE)
    try:
        with StudioMCP() as s:
            s.studios(wait=15)
            sid = wybierz_studio(s, a.studio)

            def wykonaj(kod, timeout=300):
                r = s.call("execute_luau", {"code": kod, "datamodel_type": "Edit", "studio_id": sid}, timeout=timeout)
                if r["is_error"]:
                    raise StudioError(r["text"][:3000])
                w = r["text"].strip()
                if w.startswith("STOP"):
                    sys.exit(w)
                return w

            stan_kod = STAN.replace("__MIEJSCE__", str(MIEJSCE)).replace(
                "__KRAINY__", SB.luau(list(KRAINY_STUDIO) + [K["kontener"] for K in DT.KRAINY]))
            przed = wykonaj(stan_kod)
            print("Studio przed: " + przed)
            for K in wybrane:
                kid, korzen, d = K["id"], K["kontener"], pliki[K["id"]]
                zg = ZGODNOSC.replace("__KORZEN__", korzen)
                w_pliku = wykonaj(zg.replace("__WIERSZE__", SB.luau(wiersze(d))))
                baza = wersja_bazowa(a.baza, kid)
                w_bazie = wykonaj(zg.replace("__WIERSZE__", SB.luau(wiersze(baza)))) if baza else "brak wersji bazowej"
                kopia = os.path.join(KOPIE, kid + ".json")
                if w_bazie != "ZGODNA" and w_pliku not in ("ZGODNA", "BRAK") and os.path.isfile(kopia):
                    w_kopii = wykonaj(zg.replace("__WIERSZE__", SB.luau(wiersze(wersja_bazowa(kopia, kid)))))
                    print("  %s: Studio względem kopii ostatniego wdrożenia z tego komputera — %s" % (korzen, w_kopii))
                    if w_kopii == "ZGODNA":
                        w_bazie = "ZGODNA"
                        a_baza = "kopia ostatniego wdrożenia"
                    else:
                        a_baza = a.baza
                else:
                    a_baza = a.baza
                print("  %s: Studio względem pliku — %s; względem bazy (%s) — %s" % (korzen, w_pliku, a_baza, w_bazie))
                if a.sprawdz:
                    continue
                if a.usun:
                    if w_pliku != "ZGODNA" and w_bazie != "ZGODNA" and w_pliku != "BRAK":
                        sys.exit("STOP: %s różni się od pliku i od bazy — nie usuwam" % korzen)
                    if w_pliku != "BRAK":
                        print("  " + wykonaj(SB.START.replace("__TEKSTURY__", "nil").replace("__KORZEN__", korzen)
                                             .replace("__USUN__", "true").replace("__ZRODLO__", "").replace("__CZAS__", "")))
                    continue
                if w_pliku == "ZGODNA":
                    print("  %s: już zgodny z plikiem — tylko poziom detalu" % korzen)
                elif w_pliku == "BRAK" or w_bazie == "ZGODNA":
                    t0 = time.time()
                    zrodlo = "swiat/biomy/dalekie_tlo/%s.json" % kid
                    wynik = wykonaj(SB.START.replace("__TEKSTURY__", "nil").replace("__KORZEN__", korzen)
                                    .replace("__USUN__", "false").replace("__ZRODLO__", zrodlo)
                                    .replace("__CZAS__", time.strftime("%Y-%m-%dT%H:%M:%S")))
                    if not wynik.endswith("OK"):
                        sys.exit("STOP: start budowy %s — %s" % (korzen, wynik))
                    wsp = (SB.WSPOLNE.replace("__GRUPY__", SB.luau(d["grupy"])).replace("__MATERIALY__", SB.luau(d["materialy"]))
                           .replace("__WARIANTY__", "{}"))
                    n = 0
                    for i in range(0, len(d["czesci"]), PACZKA_N):
                        paczka = [list(c[:15]) + [0 if int(c[15]) & 1 else 1, 0 if int(c[15]) & 2 else 1]
                                  for c in d["czesci"][i:i + PACZKA_N]]
                        n += int(float(wykonaj(wsp + SB.PACZKA.replace("__DANE__", SB.luau(paczka)))))
                    print("  %s: zbudowano %d części — %s (%.1f s)" % (
                        korzen, n, wykonaj(SB.KONIEC.replace("__KORZEN__", korzen).replace("__OBRYSY__", "{}")),
                        time.time() - t0))
                else:
                    sys.exit("STOP: %s w Studio różni się od pliku i od wersji bazowej (%s) — nie nadpisuję (czyjaś praca "
                             "albo inna wersja)" % (korzen, a.baza))
                print("  %s: niski detal — %s" % (korzen, wykonaj(NISKI_DETAL.replace("__KORZEN__", korzen))))
                spr = wykonaj(zg.replace("__WIERSZE__", SB.luau(wiersze(d))))
                print("  %s: po budowie Studio względem pliku — %s" % (korzen, spr))
                if spr != "ZGODNA":
                    sys.exit("BŁĄD: po budowie %s nie zgadza się z plikiem" % korzen)
                os.makedirs(KOPIE, exist_ok=True)
                with open(os.path.join(KOPIE, kid + ".json"), "w", encoding="utf-8") as f:
                    json.dump(d, f, ensure_ascii=False, separators=(",", ":"))
            if not a.sprawdz:
                po = wykonaj(stan_kod)
                print("Studio po: " + po)
                k_przed = [x for x in przed.split() if x.split("=")[0] in KRAINY_STUDIO]
                k_po = [x for x in po.split() if x.split("=")[0] in KRAINY_STUDIO]
                if k_przed != k_po:
                    sys.exit("BŁĄD: zmieniła się liczba części kontenerów krain: %s → %s" % (k_przed, k_po))
    except StudioError as e:
        sys.exit("BŁĄD Studio: %s" % e)


if __name__ == "__main__":
    main()
