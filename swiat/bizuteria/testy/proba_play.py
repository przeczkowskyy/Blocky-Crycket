#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba biżuterii w Play (D-271) — sama włącza i wyłącza Play przez tools/studio_mcp.py (znacznik próby: prawdziwy
zapis postępu nietknięty, gracz świeży w pamięci).

    python -B swiat/bizuteria/testy/proba_play.py [--studio <id>]

B01 start serwera (ZgodnoscLogiki, ReplicatedStorage/Bizuteria) · B02 klient „stan” (D-281: jedna sakwa, świeży gracz
— pula tylko Las, cena leśna) · B03 złe wejścia (stary kształt z krainą) i daleko od maga · B04 x10 przy magu (gwarancja
Epic, Rybki zabrane = koszt, sztuki z puli) · B05 „zaloz” → wpis Modyfikatory źródła bizuteria · B06 darmowa sakwa od
Strażnika · B08 UPGRADE u maga (Karol 16.12, D-292): plan ocen F–SSS, „ulepsz” płaci rolki = koszt, trafienie podnosi
ocenę w zapisie, pudło nie zmienia · B09 haczyk z ziarnem (trafienie i pudło deterministyczne) · B10 okno: zakładka UPGRADE
u maga i kuźnia bez podglądu „LIKELY”, pigułki szans w jednym wierszu (z --zrzuty <folder> także zrzuty ekranu) ·
B11 Pustynia (Karol 18.12, zadanie „biżuteria Pustyni”): cztery krainy w stanie, cena 900, otwarcie sakwy daje sztuki
Pustyni tylko z krainą Pustynia (i odwrotnie), każda z ikoną · B12 okno JEWELRY z katalogiem 44 sztuk, ikoną i poświatą
sakwy Pustyni (z --zrzuty także zrzut) · 21.12.2026 (biżuteria Gór): piąta kraina Góry w stanie, ale zamknięta
(od 23.12 w grze: „Defeat the Desert Guardian”), katalog 55 sztuk z 11 sztukami Gór · B07 konsola bez błędów. Wynik: testy/wynik_play.json.

    python -B swiat/bizuteria/testy/proba_play.py [--studio <id>] [--zrzuty <folder>]
"""
import argparse
import io
import json
import os
import sys
import time

sys.dont_write_bytecode = True
TESTY = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(TESTY)))
for _s in (os.path.join(REPO, "tools"), os.path.join(REPO, "swiat", "test_walki_roblox")):
    if _s not in sys.path:
        sys.path.insert(0, _s)

H = ('local HS = game:GetService("HttpService") local Players = game:GetService("Players") '
     'local RS = game:GetService("ReplicatedStorage") local g = Players:GetPlayers()[1] '
     'local function js(v) return HS:JSONEncode(v) end ')
KL = H + ('local rf = RS:WaitForChild("Bizuteria", 10) local function w(...) task.wait(0.35) local ok, r = pcall(function(...) '
          'return rf:InvokeServer(...) end, ...) if not ok then return { ok = false, powod = "pcall", tekst = tostring(r) } end '
          'return r end ')
KODY = {
    "czekaj": H + '''
local t0 = os.clock()
while os.clock() - t0 < 60 do
	g = Players:GetPlayers()[1]
	local B = workspace:FindFirstChild("Bizuteria")
	local SG = workspace:FindFirstChild("StanGracza")
	if g and B and B:GetAttribute("Stan") == "dziala" and SG and SG:GetAttribute("SerwerStanuGotowy") == true
		and RS:FindFirstChild("Bizuteria") and g.Character and g.Character:FindFirstChild("HumanoidRootPart") then
		return js({ ok = true, zgodnosc = B:GetAttribute("ZgodnoscLogiki"), rf = RS.Bizuteria.ClassName })
	end
	task.wait(0.5)
end
return js({ ok = false })''',
    "stan": KL + '''
local s = w("stan")
local otwarte = {}
for _, k in (s.sakwa and s.sakwa.krainy) or {} do if k.odblokowana then table.insert(otwarte, k.id) end end
return js({ ok = s.ok, katalog = s.katalog and #s.katalog, sakwa = s.sakwa, otwarte = otwarte, szanse = s.szanse and #s.szanse,
	rybki = s.rybki, egz = s.egzemplarze and #s.egzemplarze, lasu = g:GetAttribute("PokonalStraznikaLasu"),
	bagna = g:GetAttribute("PokonalStraznikaBagna"), dzungli = g:GetAttribute("PokonalStraznikaDzungli") })''',
    "zle": KL + '''
return js({ daleko = w("otworz", 1), staryKsztalt = w("otworz", "las", 1), zleIle = w("otworz", 3),
	zlaAkcja = w("kradnij"), nadmiar = w("otworz", 1, "legendary"), darmowaZKraina = w("darmowa", "las") })''',
    "przygotuj": H + '''
local B = workspace.Bizuteria
local M = require(B.Moduly.DaneBizuterii).mag
local k = workspace:FindFirstChild(M.kontener)
local gr = k and k:FindFirstChild(M.grupa)
local i = gr and gr:FindFirstChild("_Interakcja")
local c = i and i:FindFirstChild(M.czesc)
local p = if c then c.Position else Vector3.new(M.zapas[1], M.zapas[2], M.zapas[3])
g.Character:PivotTo(CFrame.new(p + Vector3.new(0, 3, 4)))
local SGs = workspace.StanGracza.Sygnaly.SterowanieSerwera
local n = SGs:Invoke("nagroda", g, { zloto = 4000 }, "Questy")
task.wait(0.5)
return js({ ok = true, nagroda = n, rybki = g:GetAttribute("Gold"), punkt = tostring(p) })''',
    "x10": KL + '''
local przed = g:GetAttribute("Gold")
local r = w("otworz", 10)
task.wait(0.3)
local wyn = {}
for _, x in r.wyniki or {} do table.insert(wyn, x.rzadkosc .. ":" .. x.id .. ":+" .. tostring(x.plus) .. ":" .. tostring(x.kraina)) end
return js({ ok = r.ok, powod = r.powod, tekst = r.tekst, koszt = r.koszt, zwrot = r.zwrot, przed = przed,
	po = g:GetAttribute("Gold"), rybkiOdp = r.rybki, wyniki = wyn, pierwszy = r.wyniki and r.wyniki[1] })''',
    "zaloz": KL + '''
local s = w("stan")
local e = s.egzemplarze[1]
local z = w("zaloz", e.uid)
return js({ ok = z.ok, powod = z.powod, uid = e.uid, typ = e.typ, statystyki = e.statystyki, zalozone = z.zalozone })''',
    "mod": H + '''
task.wait(0.5)
local m = workspace.StanGracza.Sygnaly.Modyfikatory:Invoke("czytaj", g)
local B = workspace.Bizuteria.Sygnaly.SterowanieSerwera:Invoke("mod", g)
return js({ zrodla = m and m.zrodla, statystyki = m and m.statystyki, biz = B })''',
    "ulepsz": KL + '''
local s = w("stan")
local e = s.egzemplarze[1]
local plan = w("ulepszenie", e.uid)
local st, cel
for _, x in plan.statystyki or {} do if x.cele and x.cele[1] then st = x cel = x.cele[1] break end end
if not st then return js({ ok = false, powod = "brak_celu", plan = plan }) end
local przed = g:GetAttribute("Gold")
local u = w("ulepsz", e.uid, st.id, cel.ocena)
task.wait(0.3)
local po = g:GetAttribute("Gold")
local ocenaPo
for _, x in (w("ulepszenie", e.uid).statystyki or {}) do if x.id == st.id then ocenaPo = x.ocena end end
return js({ planOk = plan.ok, kosztRolki = plan.kosztRolki, start = plan.start, nStat = #(plan.statystyki or {}), uid = e.uid,
	stat = st.id, ocena = st.ocena, cel = cel, ok = u.ok, sukces = u.sukces, koszt = u.koszt, przebieg = u.przebieg,
	powod = u.powod, tekst = u.tekst, przed = przed, po = po, ocenaPo = ocenaPo,
	zle = { brakStat = w("ulepszenie", e.uid, "STR").powod, zlaOcena = w("ulepsz", e.uid, st.id, "Z").powod,
		obcy = w("ulepsz", "K999", st.id, cel.ocena).powod } })''',
    "ulepsz_ziarno": H + '''
local B = workspace.Bizuteria.Sygnaly.SterowanieSerwera
local SGs = workspace.StanGracza.Sygnaly.SterowanieSerwera
SGs:Invoke("nagroda", g, { zloto = 3000 }, "Questy")
task.wait(0.3)
-- jedna sztuka na id przedmiotu (L.czyste odrzuca drugą o tym samym id) — bierzemy id, którego gracz jeszcze nie ma
local DB = require(workspace.Bizuteria.Moduly.DaneBizuterii)
local uid, stat, d, traf, przed, po1, rz
for id, P in DB.przedmioty do
	rz = P.rzadkosc
	uid = "U" .. tostring(math.random(100000, 999999))
	stat = P.stat[1]
	d = B:Invoke("dodaj_sztuke", g, { uid = uid, id = id, kraina = "las", oceny = { [stat] = "F" } })
	przed = g:GetAttribute("Gold")
	traf = B:Invoke("ulepsz_ziarno", g, uid, { stat = stat, cel = "D", ziarno = 1 })
	po1 = g:GetAttribute("Gold")
	if traf and traf.powod ~= "nie_masz" then break end
	task.wait(0.1)
end
local wyn = {}
for z = 2, 40 do
	local r = B:Invoke("ulepsz_ziarno", g, uid, { stat = stat, cel = "SSS", ziarno = z })
	table.insert(wyn, { z = z, ok = r and r.ok, sukces = r and r.sukces, koszt = r and r.koszt, rolek = r and r.przebieg and #r.przebieg })
	if r and r.ok and not r.sukces then break end
	task.wait(0.35)
end
return js({ dodaj = d, traf = traf, przed = przed, po1 = po1, seria = wyn, po = g:GetAttribute("Gold"), rzadkosc = rz,
	cenaRolki = DB.oceny.kosztRolki.las * (DB.oceny.mnoznikRolki[rz] or 0) })''',
    "okno_maga": '''local HS = game:GetService("HttpService") local RS = game:GetService("ReplicatedStorage")
local lp = game:GetService("Players").LocalPlayer
local pg = lp.PlayerGui
-- świeży gracz próby stoi na ekranie wyboru klasy — wybór jak z ekranu (okna gry są pod nim zablokowane)
-- (16.12: sam FireServer nie zamyka ekranu — kończy go dopiero PLAY u klienta; wtedy B10 zgłasza „ekranWyboru”)
local cs = pg:FindFirstChild("ClassSelect")
if lp:GetAttribute("Class") == nil or (cs and cs.Enabled) then
	RS:WaitForChild("ChooseClass", 10):FireServer("Warrior") task.wait(0.8)
	local rc = RS:FindFirstChild("ChooseRace") if rc then rc:FireServer("Ginger") end
	local t0 = os.clock() while cs and cs.Enabled and os.clock() - t0 < 6 do task.wait(0.2) end
	task.wait(1)
end
local ekranWyboru = cs ~= nil and cs.Enabled
RS:WaitForChild("OknoMiejsca", 10):Fire("ulepszanie_bizuterii")
task.wait(3.5)
local st = pg:FindFirstChild("StronaUlepszaniaBizuterii", true)
local zakl = {}
if st then for _, d in st.Parent:GetChildren() do if d:IsA("ImageButton") and d.Visible then
	local t = d:FindFirstChildWhichIsA("TextLabel", true) if t then table.insert(zakl, t.Text) end end end end
local n = 0
if st then for _, d in st:GetDescendants() do if d:IsA("GuiButton") and d.Visible then n += 1 end end end
return HS:JSONEncode({ ekranWyboru = ekranWyboru, jest = st ~= nil, widoczna = st and st.Visible, okno = st and st:FindFirstAncestorWhichIsA("ScreenGui").Enabled,
	zakladki = zakl, przyciski = n })''',
    "okno_kuzni": '''local HS = game:GetService("HttpService") local RS = game:GetService("ReplicatedStorage")
local pg = game:GetService("Players").LocalPlayer.PlayerGui
local m = pg:FindFirstChild("StronaUlepszaniaBizuterii", true)
if m then local sg = m:FindFirstAncestorWhichIsA("ScreenGui") if sg then sg.Enabled = false end end
task.wait(0.5)
RS:WaitForChild("HUDButtonPressed", 10):Fire("Forge")
task.wait(3)
local likely, pig, ys = {}, {}, {}
local lic = pg:FindFirstChild("Licznik", true)
for _, d in pg:GetDescendants() do
	if d:IsA("TextLabel") and d.Visible and string.find(string.upper(d.Text), "LIKELY") then table.insert(likely, d.Text) end
end
if lic then for _, d in lic.Parent:GetChildren() do
	if d:IsA("GuiObject") and string.sub(d.Name, 1, 6) == "Szansa" and d.Visible then
		table.insert(pig, d.Name) ys[math.floor(d.AbsolutePosition.Y + 0.5)] = true end
end end
local okno = lic and lic:FindFirstAncestorWhichIsA("ScreenGui")
local wiersze = 0 for _ in ys do wiersze += 1 end
local tekstyPig = {}
for _, d in pg:GetDescendants() do if d:IsA("TextLabel") and d.Parent and string.sub(d.Parent.Name, 1, 6) == "Szansa" then
	table.insert(tekstyPig, d.Text) end end
local pod = pg:FindFirstChild("PodpowiedzWsadu", true)
return HS:JSONEncode({ likely = likely, pigulki = pig, wiersze = wiersze, teksty = tekstyPig, okno = okno and okno.Enabled,
	licznik = lic and lic.Text, podpowiedz = pod and pod.Text })''',
    "pustynia_przygotuj": H + '''
-- próba (znacznik próby, zapis nietknięty): gracz „pokonał” Strażników Lasu, Bagna i Dżungli + Rybki na kilka sakiew
for _, a in { "PokonalStraznikaLasu", "PokonalStraznikaBagna", "PokonalStraznikaDzungli" } do g:SetAttribute(a, true) end
local SGs = workspace.StanGracza.Sygnaly.SterowanieSerwera
local n = SGs:Invoke("nagroda", g, { zloto = 20000 }, "Questy")
task.wait(0.5)
return js({ ok = true, nagroda = n, rybki = g:GetAttribute("Gold") })''',
    "pustynia_otwarcia": KL + '''
local Ikony = require(RS.Shared.IkonyBizuterii)
local s = w("stan")
local kr, otwarte = {}, {}
local zamkniete = {}
for _, k in (s.sakwa and s.sakwa.krainy) or {} do table.insert(kr, k.id) if k.odblokowana then table.insert(otwarte, k.id) else zamkniete[k.id] = k.warunek or "" end end
local wyn, bezIkony = {}, {}
local pustynskie = 0
for proba = 1, 5 do
	local r = w("otworz", 5)
	for _, x in r.wyniki or {} do
		table.insert(wyn, x.id .. ":" .. tostring(x.kraina) .. ":" .. x.rzadkosc)
		if x.kraina == "pustynia" then pustynskie += 1 end
		local ik = Ikony.Przedmioty[x.id]
		if ik == nil or ik == "" then table.insert(bezIkony, x.id) end
	end
	if pustynskie >= 3 then break end
end
local s2 = w("stan")
return js({ ok = s.ok, krainy = kr, otwarte = otwarte, zamkniete = zamkniete, cena = s.sakwa and s.sakwa.cena, najwyzsza = s.sakwa and s.sakwa.najwyzsza,
	katalog = s.katalog and #s.katalog, wyniki = wyn, pustynskie = pustynskie, bezIkony = bezIkony,
	sakwaIkona = Ikony.Sakwy.pustynia, odkryte = (function() local n = 0 for _, x in s2.katalog or {} do if x.odkryty then n += 1 end end return n end)() })''',
    "pustynia_start": '''local HS = game:GetService("HttpService")
local pg = game:GetService("Players").LocalPlayer.PlayerGui
-- czekamy, aż zniknie ekran ładowania (najwyżej 90 s) i pojawi się ekran wyboru klasy
local t0 = os.clock()
while os.clock() - t0 < 90 do
	local laduje = false
	for _, g2 in pg:GetChildren() do
		if g2:IsA("ScreenGui") and g2.Enabled then
			for _, d in g2:GetDescendants() do
				if d:IsA("TextLabel") and d.Visible and string.find(string.upper(d.Text), "^LOADING") then laduje = true break end
			end
		end
		if laduje then break end
	end
	local cs = pg:FindFirstChild("ClassSelect")
	if not laduje and cs and cs.Enabled then break end
	task.wait(1)
end
task.wait(1.5)
local cs = pg:FindFirstChild("ClassSelect")
return HS:JSONEncode({ wybor = cs ~= nil and cs.Enabled })''',
    "pustynia_po_wyborze": '''local HS = game:GetService("HttpService")
local pg = game:GetService("Players").LocalPlayer.PlayerGui
local cs = pg:FindFirstChild("ClassSelect")
local t0 = os.clock()
while cs and cs.Enabled and os.clock() - t0 < 25 do task.wait(0.5) end
task.wait(3)
return HS:JSONEncode({ wybor = cs ~= nil and cs.Enabled, klasa = game:GetService("Players").LocalPlayer:GetAttribute("Class") })''',
    "pustynia_okno": '''local HS = game:GetService("HttpService") local RS = game:GetService("ReplicatedStorage")
local lp = game:GetService("Players").LocalPlayer
local pg = lp.PlayerGui
-- świeży gracz próby stoi na ekranie wyboru klasy (okna gry są pod nim zablokowane): wybór jak z ekranu, a ekran
-- chowamy (sam FireServer go nie zamyka — kończy go dopiero PLAY, którego skrypt nie kliknie)
-- ekran ładowania (ReplicatedFirst) zasłania świat do końca wczytywania — czekamy, aż zniknie (najwyżej 90 s)
local t0 = os.clock()
while os.clock() - t0 < 90 do
	local laduje = false
	for _, g2 in pg:GetChildren() do
		if g2:IsA("ScreenGui") and g2.Enabled then
			for _, d in g2:GetDescendants() do
				if d:IsA("TextLabel") and d.Visible and string.find(string.upper(d.Text), "^LOADING") then laduje = true break end
			end
		end
		if laduje then break end
	end
	if not laduje then break end
	task.wait(1)
end
task.wait(1)
local cs = pg:FindFirstChild("ClassSelect")
if lp:GetAttribute("Class") == nil or (cs and cs.Enabled) then
	RS:WaitForChild("ChooseClass", 10):FireServer("Warrior") task.wait(0.8)
	local rc = RS:FindFirstChild("ChooseRace") if rc then rc:FireServer("Ginger") end
	task.wait(1)
end
if cs and cs.Enabled then cs.Enabled = false task.wait(1) end
local lic = pg:FindFirstChild("Licznik", true)
if lic then local sg0 = lic:FindFirstAncestorWhichIsA("ScreenGui") if sg0 then sg0.Enabled = false end end
RS:WaitForChild("OknoMiejsca", 10):Fire("bizuteria")
task.wait(2.5)
local kol = pg:FindFirstChild("Kolekcja", true)
local sg = kol and kol:FindFirstAncestorWhichIsA("ScreenGui")
if sg and not sg.Enabled then sg.Enabled = true end
task.wait(1.5)
if kol then kol.CanvasPosition = Vector2.new(0, 100000) end
task.wait(0.8)
local Ikony = require(RS.Shared.IkonyBizuterii)
local sakwa = pg:FindFirstChild("Sakwa", true)
local poswiata, widoczneIkony = nil, 0
if sakwa then
	local sc, naj = sakwa.AbsolutePosition + sakwa.AbsoluteSize / 2, 1e9
	for _, d in sakwa.Parent.Parent:GetChildren() do
		if d:IsA("ImageLabel") and d.ZIndex == 4 then
			local odl = (d.AbsolutePosition + d.AbsoluteSize / 2 - sc).Magnitude
			if odl < naj then naj, poswiata = odl, d end
		end
	end
end
local ile = 0
local pustynskie, gorskie = {}, {}
local PUST = { BizN12 = 1, BizN13 = 1, BizN14 = 1, BizN15 = 1, BizP12 = 1, BizP13 = 1, BizP14 = 1, BizT12 = 1, BizT13 = 1, BizT14 = 1, BizT15 = 1 }
local GORY = { BizN16 = 1, BizN17 = 1, BizN18 = 1, BizN19 = 1, BizP15 = 1, BizP16 = 1, BizP17 = 1, BizT16 = 1, BizT17 = 1, BizT18 = 1, BizT19 = 1 }
if kol then for _, d in kol:GetChildren() do
	if d:IsA("TextButton") then ile += 1
		if PUST[d.Name] then table.insert(pustynskie, d.Name) end
		if GORY[d.Name] then table.insert(gorskie, d.Name) end
	end end end
return HS:JSONEncode({ jest = kol ~= nil, okno = sg and sg.Enabled, widoczna = kol and kol.Visible, kafle = ile, pustynskie = pustynskie, gorskie = gorskie,
	sakwaObraz = sakwa and sakwa.Image, oczekiwany = Ikony.Sakwy.pustynia,
	poswiataKolor = poswiata and { math.floor(poswiata.ImageColor3.R * 255 + 0.5), math.floor(poswiata.ImageColor3.G * 255 + 0.5),
		math.floor(poswiata.ImageColor3.B * 255 + 0.5) } })''',
    "darmowa_daj": H + '''
local B = workspace.Bizuteria.Sygnaly.SterowanieSerwera
return js(B:Invoke("daj_darmowa", g, "straznik_lasu"))''',
    "darmowa": KL + '''
local przed = g:GetAttribute("Gold")
local r = w("darmowa")
local s = w("stan")
return js({ ok = r.ok, powod = r.powod, koszt = r.koszt, darmowe = r.darmowe, przed = przed, po = g:GetAttribute("Gold"),
	wynik = r.wyniki and r.wyniki[1] and r.wyniki[1].id, sakwa = s.sakwa })''',
}


def zrzut(s, sid, folder, nazwa):
    """Zrzut ekranu Studio (okno musi być widoczne) — JPG 1280 px w podanym folderze; bez folderu nic nie robi."""
    if not folder:
        return
    r = s.call("screen_capture", {"capture_id": "biz_" + nazwa, "studio_id": sid}, timeout=150)
    if r.get("is_error") or not r.get("images"):
        print("  zrzut %s: brak obrazu (%s)" % (nazwa, (r.get("text") or "")[:120]))
        return
    os.makedirs(folder, exist_ok=True)
    dane = r["images"][0]
    try:
        from PIL import Image
        im = Image.open(io.BytesIO(dane)).convert("RGB")
        if im.width > 1280:
            im = im.resize((1280, round(im.height * 1280 / im.width)), Image.LANCZOS)
        im.save(os.path.join(folder, nazwa + ".jpg"), "JPEG", quality=85)
    except ImportError:
        with open(os.path.join(folder, nazwa + ".png"), "wb") as f:
            f.write(dane)
    print("  zrzut", nazwa)


def main():
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--studio", default=None)
    ap.add_argument("--zrzuty", default=None, help="folder na zrzuty okna maga (UPGRADE) i kuźni")
    ap.add_argument("--tylko-pustynia", action="store_true", help="tylko B01, B11–B12 i B07 (krótka próba Pustyni)")
    a = ap.parse_args()
    from cel_studio import wybierz_studio  # noqa: E402
    from studio_mcp import StudioMCP  # noqa: E402
    wyniki, oceny = {}, []

    def ocen(nazwa, warunek, opis=""):
        oceny.append((nazwa, bool(warunek), opis))
        print("  %s %s %s" % ("TAK" if warunek else "NIE", nazwa, opis[:400]))

    with StudioMCP() as s:
        s.studios(wait=15)
        sid = wybierz_studio(s, a.studio)
        stan = s.call("get_studio_state", {"studio_id": sid})["text"]
        if "Current Studio Mode: Edit" not in stan:
            sys.exit("Studio nie jest w trybie Edit — nie zaczynam (ktoś gra?).\n" + stan)

        def luau(nazwa, model):
            r = s.call("execute_luau", {"code": KODY[nazwa], "datamodel_type": model, "studio_id": sid}, timeout=180)
            t = r["text"].strip()
            try:
                v = json.loads(t[t.index("{"):]) if "{" in t else {"blad": t}
            except ValueError:
                v = {"blad": t[:2000]}
            wyniki[nazwa] = v
            return v

        print("Play: start")
        s.call("start_stop_play", {"is_start": True, "studio_id": sid}, timeout=180)
        try:
            for _ in range(30):
                st = s.call("get_studio_state", {"studio_id": sid})["text"]
                if "Server" in st and "Client" in st:
                    break
                time.sleep(1)
            c = luau("czekaj", "Server")
            ocen("B01 start", c.get("ok") and str(c.get("zgodnosc", "")).startswith("ok") and c.get("rf") == "RemoteFunction",
                 json.dumps(c))
            if not c.get("ok"):
                raise RuntimeError("serwer biżuterii nie wstał")
            if a.tylko_pustynia:
                luau("przygotuj", "Server")
            else:
                sn = luau("stan", "Client")
                # pula zależy od atrybutów gracza w tej próbie (świeży gracz: tylko Las)
                pula = (["las"] + (["bagno"] if sn.get("lasu") is True else []) + (["dzungla"] if sn.get("bagna") is True else [])
                        + (["pustynia"] if sn.get("dzungli") is True else []))
                ceny = {"las": 120, "bagno": 300, "dzungla": 550, "pustynia": 900}
                sak = sn.get("sakwa") or {}
                ocen("B02 stan", sn.get("ok") and sn.get("katalog") == 55 and len(sak.get("krainy") or []) == 5
                     and sn.get("otwarte") == pula and sak.get("cena") == ceny[pula[-1]] and sn.get("szanse") == 5,
                     json.dumps(sn, ensure_ascii=False))
                zl = luau("zle", "Client")
                oczek = {"daleko": "za_daleko_mag", "staryKsztalt": "zle_argumenty", "zleIle": "zle_argumenty",
                         "zlaAkcja": "zla_akcja", "nadmiar": "zle_argumenty", "darmowaZKraina": "zle_argumenty"}
                pw = {k: (zl.get(k) or {}).get("powod") for k in oczek}
                ocen("B03 złe wejścia", pw == oczek, json.dumps(pw))
                pr = luau("przygotuj", "Server")
                x = luau("x10", "Client")
                rz = [w.split(":")[0] for w in x.get("wyniki") or []]
                kr = [w.split(":")[3] for w in x.get("wyniki") or []]
                ocen("B04 x10", x.get("ok") and len(rz) == 10 and any(r in ("epic", "legendary", "unique") for r in rz)
                     and all(k in pula for k in kr)
                     and x.get("koszt") == 9 * ceny[pula[-1]] - (x.get("zwrot") or 0)
                     and (x.get("przed") or 0) - (x.get("po") or 0) == x.get("koszt"),
                     json.dumps({k: x.get(k) for k in ("koszt", "zwrot", "przed", "po", "wyniki", "powod", "tekst")}, ensure_ascii=False)
                     + " | rybki po nagrodzie: %s" % pr.get("rybki"))
                zz = luau("zaloz", "Client")
                md = luau("mod", "Server")
                ocen("B05 zaloz + Modyfikatory", zz.get("ok") and "bizuteria" in (md.get("zrodla") or [])
                     and (md.get("biz") or {}).get("mod", {}).get("statystyki"),
                     json.dumps({"zaloz": zz, "mod": md}, ensure_ascii=False))
                luau("darmowa_daj", "Server")
                dm = luau("darmowa", "Client")
                ocen("B06 darmowa sakwa", dm.get("ok") and dm.get("koszt") == 0 and dm.get("przed") == dm.get("po")
                     and dm.get("darmowe") == 0, json.dumps(dm, ensure_ascii=False))
                # B08–B10: UPGRADE biżuterii u maga (Karol 16.12, D-292)
                u = luau("ulepsz", "Client")
                zle_u = u.get("zle") or {}
                ocen("B08 ulepsz u maga", u.get("planOk") and u.get("ok") and u.get("start") == "obecna" and (u.get("nStat") or 0) >= 1
                     and u.get("koszt") == (u.get("kosztRolki") or 0) * len(u.get("przebieg") or [])
                     and (u.get("przed") or 0) - (u.get("po") or 0) == u.get("koszt")
                     and (u.get("ocenaPo") == (u.get("cel") or {}).get("ocena") if u.get("sukces") else u.get("ocenaPo") == u.get("ocena"))
                     and zle_u.get("brakStat") == "zle_argumenty" and zle_u.get("zlaOcena") in ("zla_ocena", "zle_argumenty")
                     and zle_u.get("obcy") == "nie_masz",
                     json.dumps({k: u.get(k) for k in ("kosztRolki", "stat", "ocena", "cel", "sukces", "koszt", "przebieg", "przed", "po",
                                                       "ocenaPo", "powod", "tekst", "zle")}, ensure_ascii=False))
                z = luau("ulepsz_ziarno", "Server")
                tr = z.get("traf") or {}
                seria = z.get("seria") or []
                ocen("B09 ulepsz z ziarnem", (z.get("dodaj") or {}).get("ok") and tr.get("ok") and tr.get("koszt") == z.get("cenaRolki")
                     and all(x.get("koszt") == (x.get("rolek") or 0) * (z.get("cenaRolki") or 0) for x in seria if x.get("ok"))
                     and (z.get("przed") or 0) - (z.get("po1") or 0) == tr.get("koszt") and any(x.get("ok") for x in seria),
                     json.dumps({"traf": {k: tr.get(k) for k in ("ok", "sukces", "koszt", "przebieg", "powod")}, "seria": seria[:6],
                                 "rzadkosc": z.get("rzadkosc"), "cenaRolki": z.get("cenaRolki"),
                                 "dodaj": z.get("dodaj")}, ensure_ascii=False))
                om = luau("okno_maga", "Client")
                zrzut(s, sid, a.zrzuty, "okno_maga_upgrade")
                ok_ = luau("okno_kuzni", "Client")
                zrzut(s, sid, a.zrzuty, "okno_kuzni")
                # okno zamknięte przez ekran wyboru klasy/rasy świeżego gracza = brak oceny okna, a nie błąd okna
                ocen("B10 okna" + (" (ekran wyboru klasy zasłania okna — bez zrzutów)" if om.get("ekranWyboru") else ""),
                     om.get("ekranWyboru") and not ok_.get("likely") and ok_.get("wiersze") == 1 or om.get("jest") and om.get("widoczna") and om.get("okno") and "UPGRADE" in (om.get("zakladki") or [])
                     and not ok_.get("likely") and len(ok_.get("pigulki") or []) >= 4 and ok_.get("wiersze") == 1
                     and not any("UNIQUE" in str(t).upper() for t in ok_.get("teksty") or []),
                     json.dumps({"mag": om, "kuznia": ok_}, ensure_ascii=False))
            # B11–B12: Pustynia (Karol 18.12, zadanie „biżuteria Pustyni”)
            luau("pustynia_przygotuj", "Server")
            po = luau("pustynia_otwarcia", "Client")
            PUST = {"BizN12", "BizN13", "BizN14", "BizN15", "BizP12", "BizP13", "BizP14", "BizT12", "BizT13", "BizT14", "BizT15"}
            wp = [w.split(":") for w in po.get("wyniki") or []]
            ocen("B11 Pustynia: pula, sztuki, ikony",
                 po.get("ok") and po.get("krainy") == ["las", "bagno", "dzungla", "pustynia", "gory"]
                 and po.get("otwarte") == ["las", "bagno", "dzungla", "pustynia"] and po.get("zamkniete") == {"gory": "Defeat the Desert Guardian"}
                 and po.get("cena") == 900 and po.get("najwyzsza") == "pustynia" and po.get("katalog") == 55
                 and (po.get("pustynskie") or 0) >= 1 and all((x[0] in PUST) == (x[1] == "pustynia") for x in wp)
                 and not po.get("bezIkony") and str(po.get("sakwaIkona", "")).startswith("rbxassetid://"),
                 json.dumps(po, ensure_ascii=False))
            # świeży gracz próby stoi na ekranie wyboru klasy i rasy (okna gry są pod nim zablokowane): wybór prawdziwym
            # klawiszem Enter (ClassSelectClient: Enter = dalej, drugi Enter = potwierdź rasę)
            luau("pustynia_start", "Client")
            for _n in range(2):
                s.call("user_keyboard_input", {"datamodel_type": "Client", "studio_id": sid,
                                               "actions": [{"action": "keyPress", "key_code": "Return"}]}, timeout=60)
                time.sleep(2.5)
            luau("pustynia_po_wyborze", "Client")
            op = luau("pustynia_okno", "Client")
            zrzut(s, sid, a.zrzuty, "okno_jewelry_pustynia")
            ocen("B12 okno JEWELRY: 55 sztuk (11 Gór), sakwa i poświata Pustyni",
                 op.get("jest") and op.get("okno") and op.get("kafle") == 55 and len(op.get("pustynskie") or []) == 11
                 and len(op.get("gorskie") or []) == 11
                 and op.get("sakwaObraz") == op.get("oczekiwany") and op.get("poswiataKolor") == [255, 198, 90],
                 json.dumps(op, ensure_ascii=False))
            kons = s.call("get_console_output", {"studio_id": sid}, timeout=60)["text"]
            zle = [l for l in kons.splitlines() if ("Bizuteria" in l or "SerwerBizuterii" in l) and
                   ("error" in l.lower() or "błąd" in l.lower() or "odrzuc" in l.lower())]
            ocen("B07 konsola", not zle, "; ".join(zle[:5]))
        finally:
            print("Play: stop")
            s.call("start_stop_play", {"is_start": False, "studio_id": sid}, timeout=180)
    ok = sum(1 for _n, w, _o in oceny if w)
    with open(os.path.join(TESTY, "wynik_play.json"), "w", encoding="utf-8") as f:
        json.dump({"kiedy": time.strftime("%Y-%m-%d %H:%M"), "zaliczone": "%d/%d" % (ok, len(oceny)),
                   "oceny": [{"krok": n, "ok": w, "opis": o} for n, w, o in oceny], "dane": wyniki}, f, ensure_ascii=False, indent=1)
    print("Wynik: %d/%d" % (ok, len(oceny)))
    return 0 if ok == len(oceny) else 1


if __name__ == "__main__":
    sys.exit(main())
