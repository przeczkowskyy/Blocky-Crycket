#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Łatka migotania w Roblox Studio: same ROZMIARY części map, które zmienił migotanie_widoczne.py --popraw.

    python -B swiat/biomy/migotanie_studio.py --sucho                 # bez Studio: ile części się zmieniło i gdzie
    python -B swiat/biomy/migotanie_studio.py --sprawdz [--studio id] # Studio, tylko odczyt: czy stoi wersja bazowa
    python -B swiat/biomy/migotanie_studio.py [--studio id]           # łatka (Studio w Edit), punkty ChangeHistory
    python -B swiat/biomy/migotanie_studio.py --cofnij                # z powrotem do rozmiarów z wersji bazowej
    --baza <rewizja>   wersja, z której zbudowano mapy w Studio (domyślnie HEAD)
    --mapa LasPas      tylko jedna mapa

Dlaczego nie pełna przebudowa: kasuje kontener i ustawienia grup (streaming, niski detal), a tu zmienia się 164 z 45 tys.
części, każda o 0,04 albo 0,08 studa. Części zostają na miejscu, zmienia się tylko Size. Zanim cokolwiek się zmieni, każda
część MUSI stać w Studio jak w wersji bazowej (grupa, nazwa, położenie, rozmiar, kolor) albo mieć już nowy rozmiar; inaczej
czyjaś praca albo inna wersja mapy → STOP bez zmian. Nic nie zapisuje i nie publikuje.
"""
import argparse
import json
import os
import subprocess
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
MIEJSCE = 129485428021967
MAPY = {
    "LasPas": "swiat/las_pas/krotki/czesci.json",
    "BagnoPas": "swiat/bagno_pas/krotki/czesci.json",
    "DzunglaPas": "swiat/dzungla_pas/krotki/czesci.json",
    "PustyniaPas": "swiat/pustynia_pas/krotki/czesci.json",
    "GoryPas": "swiat/gory_pas/krotki/czesci.json",
    "MiasteczkoBazar": "swiat/miasteczko_bazar/czesci.json",
}

LUAU = r'''
if game.PlaceId ~= __MIEJSCE__ then return "STOP: inne miejsce" end
if game:GetService("RunService"):IsRunning() then return "STOP: Studio jest w trybie Play" end
local ROB = __ROB__
local WIERSZE = __WIERSZE__ -- { grupa, nazwa, x, y, z, rozmiar teraz (3), kolor, rozmiar po (3) }
local zajete, doZmiany, juz, brak = {}, {}, 0, {}
for _, r in WIERSZE do
	local cur = workspace
	for _, k in string.split(r[1], "/") do
		if k ~= "Workspace" then
			cur = cur and cur:FindFirstChild(k)
		end
	end
	local jest = nil
	for _, d in (if cur then cur:GetChildren() else {}) do
		if d:IsA("BasePart") and not zajete[d] and d.Name == r[2] and string.upper(d.Color:ToHex()) == r[9]
			and (d.Position - Vector3.new(r[3], r[4], r[5])).Magnitude < 0.012 then
			if (d.Size - Vector3.new(r[6], r[7], r[8])).Magnitude < 0.012 then
				jest = d
				table.insert(doZmiany, { d, Vector3.new(r[10], r[11], r[12]) })
				break
			elseif (d.Size - Vector3.new(r[10], r[11], r[12])).Magnitude < 0.012 then
				jest = d
				juz += 1
				break
			end
		end
	end
	if jest then
		zajete[jest] = true
	else
		table.insert(brak, string.format("%s | %s (%.2f, %.2f, %.2f)", r[1], r[2], r[3], r[4], r[5]))
	end
end
local opis = string.format("do zmiany %d, już zmienione %d, nie znaleziono %d z %d", #doZmiany, juz, #brak, #WIERSZE)
if #brak > 0 then
	return "STOP: Studio różni się od wersji bazowej, bez zmian — " .. opis .. "\n" .. table.concat(brak, "\n", 1, math.min(#brak, 12))
end
if ROB and #doZmiany > 0 then
	local H = game:GetService("ChangeHistoryService")
	H:SetWaypoint("Migotanie __MAPA__: przed")
	for _, z in doZmiany do
		z[1].Size = z[2]
	end
	H:SetWaypoint("Migotanie __MAPA__: po")
	return "ZMIENIONO " .. opis
end
return opis
'''


def z_gita(rew, plik):
    t = subprocess.run(["git", "show", "%s:%s" % (rew, plik)], cwd=REPO, capture_output=True)
    if t.returncode:
        sys.exit("BŁĄD: git show %s:%s — %s" % (rew, plik, t.stderr.decode("utf-8", "replace")[:300]))
    return json.loads(t.stdout.decode("utf-8"))


def wiersze(stary, nowy, mapa):
    """Zmienione części: ta sama kolejność i te same pola poza rozmiarem (inaczej to nie jest łatka migotania)."""
    A, B, G = stary["czesci"], nowy["czesci"], nowy["grupy"]
    if len(A) != len(B) or stary["grupy"] != G:
        sys.exit("BŁĄD: %s — inna liczba części albo grup niż w wersji bazowej; potrzebna zwykła przebudowa" % mapa)
    out = []
    for a, b in zip(A, B):
        if a == b:
            continue
        if a[:8] != b[:8] or a[11:] != b[11:]:
            sys.exit("BŁĄD: %s — część „%s” zmieniła coś poza rozmiarem; potrzebna zwykła przebudowa" % (mapa, a[14]))
        out.append([G[a[1]], a[14]] + a[2:5] + a[8:11] + [a[11].upper()] + b[8:11])
    return out


def main():
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Łatka rozmiarów migoczących części w Studio")
    ap.add_argument("--sucho", action="store_true")
    ap.add_argument("--sprawdz", action="store_true")
    ap.add_argument("--cofnij", action="store_true")
    ap.add_argument("--baza", default="HEAD")
    ap.add_argument("--mapa", default=None, choices=sorted(MAPY))
    ap.add_argument("--studio", default=None)
    a = ap.parse_args()
    praca = {}
    for mapa, plik in MAPY.items():
        if a.mapa and mapa != a.mapa:
            continue
        with open(os.path.join(REPO, plik), encoding="utf-8") as f:
            nowy = json.load(f)
        w = wiersze(z_gita(a.baza, plik), nowy, mapa)
        if a.cofnij:
            w = [r[:5] + r[9:12] + [r[8]] + r[5:8] for r in w]
        praca[mapa] = w
        print("%-16s zmienionych części: %d" % (mapa, len(w)))
    if a.sucho:
        return
    sys.path.insert(0, os.path.join(REPO, "tools"))
    sys.path.insert(0, os.path.join(REPO, "swiat", "test_walki_roblox"))
    import studio_buduj as SB  # noqa: E402
    from cel_studio import wybierz_studio  # noqa: E402
    from studio_mcp import StudioMCP  # noqa: E402
    with StudioMCP() as s:
        s.studios(wait=15)
        sid = wybierz_studio(s, a.studio)

        def wykonaj(mapa, rob):
            kod = (LUAU.replace("__MIEJSCE__", str(MIEJSCE)).replace("__ROB__", "true" if rob else "false")
                   .replace("__MAPA__", mapa).replace("__WIERSZE__", SB.luau(praca[mapa])))
            r = s.call("execute_luau", {"code": kod, "datamodel_type": "Edit", "studio_id": sid}, timeout=120)
            t = r["text"].strip()
            if r["is_error"] or t.startswith("STOP"):
                sys.exit("%s: %s" % (mapa, t[:3000]))
            return t

        niepuste = [m for m, w in praca.items() if w]
        for mapa in niepuste:  # najpierw wszystkie mapy tylko do odczytu: albo wchodzi całość, albo nic
            print("  %-16s %s" % (mapa, wykonaj(mapa, False)))
        if a.sprawdz:
            return
        for mapa in niepuste:
            print("  %-16s %s" % (mapa, wykonaj(mapa, True)))


if __name__ == "__main__":
    main()
