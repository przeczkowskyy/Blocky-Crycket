#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Przebudowuje w Roblox Studio TYLKO model Brama Leśna (Workspace/MiasteczkoBazar/BramaLesna) z swiat/miasteczko_bazar/czesci.json
— bez ruszania reszty miasteczka (pełna przebudowa to ok. 37 paczek i kasuje cały kontener).

    python -B swiat/brama_klodka/przebuduj_brame.py --sucho            # bez Studio: ile części, jakie grupy
    python -B swiat/brama_klodka/przebuduj_brame.py                    # kasuje stary model bramy i buduje nowy (Studio w Edit)
    python -B swiat/brama_klodka/przebuduj_brame.py --studio <id>      # gdy otwartych jest kilka okien Studio

Zasady (wspólne miejsce Team Create): tylko model BramaLesna w kontenerze z atrybutem Wygenerowane; punkty historii
(ChangeHistory) przed i po — Ctrl+Z cofa całość; materiały własne (MaterialVariant) już są po budowie miasteczka;
nic nie jest zapisywane ani publikowane, Lighting nietknięty.
"""
import argparse
import json
import os
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
CZESCI = os.path.join(REPO, "swiat", "miasteczko_bazar", "czesci.json")
MODEL = "BramaLesna"
KORZEN = "Workspace/MiasteczkoBazar"
MIEJSCE = 129485428021967

START = r'''
if game.PlaceId ~= __MIEJSCE__ then return "STOP: inne miejsce" end
if game:GetService("RunService"):IsRunning() then return "STOP: Studio jest w trybie Play" end
local CH = game:GetService("ChangeHistoryService")
local f = workspace:FindFirstChild("MiasteczkoBazar")
if not f or f:GetAttribute("Wygenerowane") ~= true then return "STOP: brak Workspace/MiasteczkoBazar (z atrybutem Wygenerowane)" end
CH:SetWaypoint("Brama Leśna: przed przebudową")
local stary = f:FindFirstChild("BramaLesna")
if stary then stary:Destroy() end
return "OK"
'''

KONIEC = r'''
local f = workspace:FindFirstChild("MiasteczkoBazar")
local m = f and f:FindFirstChild("BramaLesna")
if not m then return "STOP: brak modelu po budowie" end
local n, kol, tekst = 0, 0, 0
for _, d in m:GetDescendants() do
	if d:IsA("BasePart") then
		n += 1
		if d.CanCollide then kol += 1 end
		if d.MaterialVariant ~= "" then tekst += 1 end
	end
end
-- StreamingEnabled: brama ma być u gracza zawsze (klient obraca skrzydła lokalnie; po wczytaniu okolicy wróciłyby zamknięte)
m.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
local lewe, prawe = m:FindFirstChild("WrotaLewe"), m:FindFirstChild("WrotaPrawa")
game:GetService("ChangeHistoryService"):SetWaypoint("Brama Leśna: przebudowana (low poly, skrzydła osobno)")
return string.format("%d części (z kolizją %d, z teksturą %d), %s %s, klasa %s, streaming %s", n, kol, tekst,
	tostring(lewe and lewe.ClassName), tostring(prawe and prawe.ClassName), m.ClassName, tostring(m.ModelStreamingMode))
'''


def wczytaj():
    with open(CZESCI, encoding="utf-8") as f:
        d = json.load(f)
    grupy, czesci = d["grupy"], d["czesci"]
    tk = d.get("tekstury") or {}
    wiersze = []
    for i, c in enumerate(czesci):
        g = grupy[c[1]]
        if g == KORZEN + "/" + MODEL or g.startswith(KORZEN + "/" + MODEL + "/"):
            w = list(c[:15])
            fl = int(c[15]) if len(c) > 15 else 0
            w += [0 if fl & 1 else 1, 0 if fl & 2 else 1]
            if tk.get("czesci"):
                w.append(int(tk["czesci"][i]))
            wiersze.append(w)
    return d, wiersze


def main():
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Przebudowuje tylko model Brama Leśna w Studio")
    ap.add_argument("--sucho", action="store_true")
    ap.add_argument("--studio", default=None)
    a = ap.parse_args()
    d, wiersze = wczytaj()
    grupy_bramy = sorted({d["grupy"][w[1]] for w in wiersze})
    print("Części bramy: %d, grupy: %s" % (len(wiersze), ", ".join(g.split("/", 2)[2] for g in grupy_bramy)))
    if not wiersze or d["grupy"][wiersze[0][1]] != KORZEN + "/" + MODEL:
        sys.exit("BŁĄD: pierwsza część bramy nie leży w grupie głównej (skrzydła musiałyby stać się folderem)")
    if a.sucho:
        return
    sys.path.insert(0, os.path.join(REPO, "tools"))
    sys.path.insert(0, os.path.join(REPO, "swiat", "test_walki_roblox"))
    import studio_buduj as SB  # noqa: E402
    from cel_studio import MIEJSCE as MIEJSCE_GRY, wybierz_studio  # noqa: E402
    from studio_mcp import StudioMCP, StudioError  # noqa: E402
    if MIEJSCE_GRY != MIEJSCE:
        sys.exit("BŁĄD: placeId w cel_studio.py ≠ %s" % MIEJSCE)
    tk = d.get("tekstury") or {}
    wspolne = (SB.WSPOLNE.replace("__GRUPY__", SB.luau(d["grupy"])).replace("__MATERIALY__", SB.luau(d["materialy"]))
               .replace("__WARIANTY__", SB.luau(tk["definicje"]) if tk.get("definicje") else "{}"))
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

            t0 = time.time()
            print("start:", wykonaj(START.replace("__MIEJSCE__", str(MIEJSCE))))
            n = wykonaj(wspolne + SB.PACZKA.replace("__DANE__", SB.luau(wiersze)))
            print("zbudowano części:", n)
            print("gotowe:", wykonaj(KONIEC), "(%.0f s)" % (time.time() - t0))
    except StudioError as e:
        sys.exit("BŁĄD Studio: %s" % e)


if __name__ == "__main__":
    main()
