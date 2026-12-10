#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Klipy kota w świecie jako dane: ReplicatedStorage.KotyRasSwiat.Race_Human.AnimSaves → src/shared/KlipyKota/<klip>.luau.

Po co (10.12.2026, blokada B4 i optymalizacja na telefon): klipy ruchu kota leżą w modelach ras jako KeyframeSequence
(ok. 91 tys. obiektów Pose / Keyframe w ReplicatedStorage — płyną do każdego gracza przy wejściu), a odtwarza je
KeyframeSequenceProvider, który działa tylko w Studio. Tutaj przepisujemy je na próbki pozy co klatkę (30 kl./s) —
odtwarza je moduł src/shared/KlipyKota/init.luau przez Motor6D.Transform, także w opublikowanej grze.

Klipy są te same dla wszystkich siedmiu ras (ten sam szkielet, suma kontrolna poz zgodna), więc czytamy jedną rasę.
Każda klatka źródła ma pełną pozę (klipy były pieczone co 1/30 s, wygładzanie Linear), więc przepisanie jest dokładne.

    python -B tools/studio/klipy_kota_z_animsaves.py            # wszystkie klipy z AnimSaves
    python -B tools/studio/klipy_kota_z_animsaves.py --sprawdz  # tylko porównaj pliki w repo ze Studio (kod 1 = różnica)

Format modułu klipu: dl (liczba odstępów między klatkami), petla, kosci (nazwy brył, których staw Motor6D klip
prowadzi), tryb na kość (0 = poza zerowa przez cały klip, 1 = sam obrót: 3 liczby na klatkę, 2 = przesunięcie i obrót:
6 liczb), klatki (lista list liczb). Obrót to wektor oś × kąt w radianach.
"""
import argparse
import json
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path.insert(0, os.path.join(REPO, "tools"))
from studio_mcp import StudioMCP, first_studio_id  # noqa: E402

CEL = os.path.join(REPO, "src", "shared", "KlipyKota")
WZOR = "Race_Human"
FPS = 30

LISTA = ('local m = game:GetService("ReplicatedStorage").KotyRasSwiat.%s local t = {} '
         'for _, k in m.AnimSaves:GetChildren() do if k:IsA("KeyframeSequence") then table.insert(t, k.Name) end end '
         'table.sort(t) return game:GetService("HttpService"):JSONEncode(t)') % WZOR

KLIP = r'''
local m = game:GetService("ReplicatedStorage").KotyRasSwiat.%s
local ks = m.AnimSaves:FindFirstChild("%s")
local kf = ks:GetKeyframes()
table.sort(kf, function(a, b) return a.Time < b.Time end)
local kosci, idx, klatki, czasy = {}, {}, {}, {}
for _, k in kf do
	local mapa = {}
	for _, p in k:GetDescendants() do
		if p:IsA("Pose") and p.Weight > 0 then
			if not idx[p.Name] then table.insert(kosci, p.Name) idx[p.Name] = #kosci end
			mapa[p.Name] = p.CFrame
		end
	end
	table.insert(klatki, mapa)
	table.insert(czasy, k.Time)
end
local function z(x) return math.round(x * 100000) / 100000 end
local dane, braki = {}, 0
for _, mapa in klatki do
	local w = {}
	for _, n in kosci do
		local cf = mapa[n]
		if not cf then braki += 1 cf = CFrame.identity end
		local os_, kat = cf:ToAxisAngle()
		local r = os_ * kat
		table.insert(w, { z(cf.X), z(cf.Y), z(cf.Z), z(r.X), z(r.Y), z(r.Z) })
	end
	table.insert(dane, w)
end
return game:GetService("HttpService"):JSONEncode({ n = ks.Name, petla = ks.Loop, czasy = czasy, kosci = kosci, dane = dane, braki = braki })
'''


def liczba(x):
    s = ("%.4f" % x).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def modul(k):
    """Źródło Luau modułu klipu z odpowiedzi Studio (słownik k)."""
    czasy = k["czasy"]
    for i, t in enumerate(czasy):
        if abs(t * FPS - i) > 0.02:
            raise SystemExit("klip %s: klatka %d ma czas %.4f s — źródło nie jest pieczone co 1/%d s" % (k["n"], i, t, FPS))
    if k["braki"]:
        raise SystemExit("klip %s: %d poz brakuje w części klatek" % (k["n"], k["braki"]))
    tryby = []
    for j in range(len(k["kosci"])):
        poz = any(abs(v) > 0.0004 for kl in k["dane"] for v in kl[j][:3])
        obr = any(abs(v) > 0.0004 for kl in k["dane"] for v in kl[j][3:])
        tryby.append(2 if poz else (1 if obr else 0))
    wiersze = []
    for kl in k["dane"]:
        liczby = []
        for j, t in enumerate(tryby):
            if t == 2:
                liczby += kl[j]
            elif t == 1:
                liczby += kl[j][3:]
        wiersze.append("\t\t{ " + ", ".join(liczba(v) for v in liczby) + " },")
    return ("-- Wygenerowane: tools/studio/klipy_kota_z_animsaves.py z ReplicatedStorage.KotyRasSwiat.%s.AnimSaves.%s\n"
            "-- (próbki pozy co 1/%d s). Nie edytować ręcznie — zmienić klip w źródle i uruchomić narzędzie.\n"
            "return {\n\tdl = %d,\n\tpetla = %s,\n\tkosci = { %s },\n\ttryb = { %s },\n\tklatki = {\n%s\n\t},\n}\n"
            % (WZOR, k["n"], FPS, len(czasy) - 1, "true" if k["petla"] else "false",
               ", ".join('"%s"' % n for n in k["kosci"]), ", ".join(str(t) for t in tryby), "\n".join(wiersze)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--studio", default=None)
    ap.add_argument("--sprawdz", action="store_true")
    a = ap.parse_args()
    rozne = 0
    with StudioMCP() as s:
        sid = a.studio or first_studio_id(s)

        def luau(kod):
            r = s.call("execute_luau", {"code": kod, "datamodel_type": "Edit", "studio_id": sid})
            if r["is_error"]:
                raise SystemExit("Studio: " + r["text"][:600])
            return json.loads(r["text"])

        klipy = luau(LISTA)
        os.makedirs(CEL, exist_ok=True)
        razem = 0
        for n in klipy:
            zrodlo = modul(luau(KLIP % (WZOR, n)))
            sciezka = os.path.join(CEL, n + ".luau")
            stare = open(sciezka, encoding="utf-8").read() if os.path.isfile(sciezka) else None
            if stare != zrodlo:
                rozne += 1
                if not a.sprawdz:
                    with open(sciezka, "w", encoding="utf-8", newline="\n") as f:
                        f.write(zrodlo)
            razem += len(zrodlo)
            print("%-14s %6d znaków%s" % (n, len(zrodlo), "" if stare == zrodlo else ("  RÓŻNI SIĘ" if a.sprawdz else "  zapisany")))
        print("klipów: %d, razem %d znaków, %s: %d" % (len(klipy), razem, "różnych" if a.sprawdz else "zapisanych", rozne))
    return 1 if (a.sprawdz and rozne) else 0


if __name__ == "__main__":
    sys.exit(main())
