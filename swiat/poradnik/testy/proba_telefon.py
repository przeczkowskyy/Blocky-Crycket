"""Próba poradnika v3 na ekranie telefonu: ten sam przebieg co proba_play.py, ale na symulowanym telefonie i dotykiem.

    python -B swiat/poradnik/testy/proba_telefon.py <folder wyników poza repo> [--urzadzenie samsung_galaxy_a06]
                                                    [--studio <id>] [opcje proba_play.py, np. --do kowal]

To skrót do proba_play.py --urzadzenie …; tutaj zostaje tylko kontrola ekranu telefonu (GEOMETRIA czyta położenie
elementów poradnika, ocen zwraca uwagi): wszystko na ekranie, nic z poradnika nie zasłania wskazanego przycisku, napisy
nie ucięte i nie mniejsze niż ok. 11 px, nie ma SKIP TUTORIAL (D-282). Próba robi to przy każdym zrzucie (punkt P27).
Do 2.01.2027 (poradnik v2) ta próba ustawiała kroki haczykiem i nie klikała; dotyk dochodzi do gry jako Touch, tylko
przesunięty o wcięcie ekranu (tools/studio/dotyk_telefon.py), więc teraz telefon przechodzi całość jak gracz.
"""
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
if TU not in sys.path:
    sys.path.insert(0, TU)
import proba_play as PP  # noqa: E402  (KOD, ścieżki narzędzi)

H, PK = PP.H, PP.PK

GEOMETRIA = H + PK + r'''
local pg = game:GetService("Players").LocalPlayer.PlayerGui
local g = pg:FindFirstChild("Poradnik")
if not g then return H:JSONEncode({ brak = true }) end
local function wid(o)
	while o and not o:IsA("LayerCollector") do
		if o:IsA("GuiObject") and not o.Visible then return false end
		o = o.Parent
	end
	return o ~= nil and o.Enabled
end
local g0 = g.AbsolutePosition -- ekran z IgnoreGuiInset zaczyna się nad paskiem Robloxa (Y ujemne): liczymy od jego rogu
local function prost(o)
	if not o or not wid(o) then return nil end
	local a, s = o.AbsolutePosition - g0, o.AbsoluteSize
	return { math.floor(a.X), math.floor(a.Y), math.floor(s.X), math.floor(s.Y) }
end
local function napisy(o)
	local w = {}
	if not o or not wid(o) then return w end
	for _, d in o:GetDescendants() do
		if d:IsA("TextLabel") and d.Text ~= "" and wid(d) then
			table.insert(w, { t = d.Text, h = math.floor(d.TextBounds.Y), bw = math.floor(d.TextBounds.X), a = prost(d) })
		end
	end
	return w
end
local e = {}
for _, n in { "Cel", "Ramka", "WskazStrzalka", "WskazPodpis", "PokazPodpis", "Kursor", "Nagroda", "Brzeg", "Koniec", "PodpisBudynku", "Odmowa" } do
	e[n] = prost(g:FindFirstChild(n))
end
local okna, guziki = {}, {}
local ekr = g.AbsoluteSize
for _, n in { "OknoKuzni", "OknoEnchantera", "OknoPetow", "SkillTree", "OknoQuestow", "MistrzGier3D" } do
	local o = pg:FindFirstChild(n)
	if o and o.Enabled then
		table.insert(okna, n)
		-- przyciski okna (bez teł na cały ekran i blokad na cały panel)
		for _, d in o:GetDescendants() do
			if d:IsA("GuiButton") and wid(d) then
				local s = d.AbsoluteSize
				if s.X > 8 and s.Y > 8 and s.X * s.Y < 0.25 * ekr.X * ekr.Y then
					table.insert(guziki, { n = d.Name, r = prost(d) })
				end
			end
		end
	end
end
return H:JSONEncode({ ekran = { math.floor(g.AbsoluteSize.X), math.floor(g.AbsoluteSize.Y) }, e = e,
	napisy = { cel = napisy(g:FindFirstChild("Cel")), podpis = napisy(g:FindFirstChild("WskazPodpis")),
		pokaz = napisy(g:FindFirstChild("PokazPodpis")), nagroda = napisy(g:FindFirstChild("Nagroda")),
		budynek = napisy(g:FindFirstChild("PodpisBudynku")), koniec = napisy(g:FindFirstChild("Koniec")) },
	okna = okna, guziki = guziki, pomin = g:FindFirstChild("Pomin", true) ~= nil,
	vp = { math.floor(workspace.CurrentCamera.ViewportSize.X), math.floor(workspace.CurrentCamera.ViewportSize.Y) } })
'''


def przeciecie(a, b):
    if not a or not b:
        return 0
    x = max(0, min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0]))
    y = max(0, min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1]))
    return x * y


def ocen(geo):
    """→ lista uwag (pusta = w porządku)."""
    uw = []
    if geo.get("brak"):
        return ["brak ekranu poradnika"]
    W, Hh = geo["ekran"]
    e = geo.get("e") or {}
    if not isinstance(e, dict):  # pusta tabela Luau przychodzi jako [] — nic z poradnika nie jest widoczne
        return ["nic z poradnika nie jest widoczne"]
    for n, r in e.items():
        if r and (r[0] < -2 or r[1] < -2 or r[0] + r[2] > W + 2 or r[1] + r[3] > Hh + 2) and n != "Brzeg":
            uw.append("%s poza ekranem %s" % (n, r))
    if geo.get("pomin"):
        uw.append("przycisk SKIP TUTORIAL jest na ekranie (D-282: ma go nie być)")
    cel = e.get("Ramka")
    if cel:
        for n in ("Cel", "WskazPodpis", "Nagroda"):
            p = przeciecie(cel, e.get(n))
            if p > 0.15 * cel[2] * cel[3]:
                uw.append("%s zasłania wskazany przycisk (%d%%)" % (n, round(100 * p / (cel[2] * cel[3]))))
        if e.get("WskazStrzalka") and przeciecie(e["WskazStrzalka"], cel) > 0.5 * cel[2] * cel[3]:
            uw.append("strzałka zasłania przycisk")
    for grupa, lista in (geo.get("napisy") if isinstance(geo.get("napisy"), dict) else {}).items():
        for t in lista:
            r = t.get("a")
            if r and (t.get("bw", 0) > r[2] + 3 or t.get("h", 0) > r[3] + 3):
                uw.append("%s: napis „%s” ucięty (%d×%d w %d×%d)" % (grupa, t["t"][:40], t.get("bw", 0), t.get("h", 0), r[2], r[3]))
            if t.get("h", 99) and t["h"] < 11:
                uw.append("%s: napis „%s” mały (%d px)" % (grupa, t["t"][:40], t["h"]))
    return uw


if __name__ == "__main__":
    PP.main(sys.argv[1:] + ([] if "--urzadzenie" in sys.argv else ["--urzadzenie", "samsung_galaxy_a06"]))
