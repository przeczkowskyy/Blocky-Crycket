#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba poradnika v3 w Play — cały przebieg tak, jak gra nowy gracz, ze zrzutem każdego kroku (wyniki POZA repo).

    python -B swiat/poradnik/testy/proba_play.py <folder wyników POZA repo> [--studio <id>] [--do <krok>] [--szybko]
                                                  [--w] [--ponownie] [--samo] [--dawne] [--bez-zakladania]
                                                  [--urzadzenie samsung_galaxy_a06]

Play przez tools/studio_mcp.py (znacznik próby: stan gracza bez prawdziwego zapisu, świeży gracz). Przed Play próba
ustawia na kontenerze Workspace/Poradnik atrybut PoradnikWProbie = true (poradnik ruszy mimo znacznika próby), po Stop
go zdejmuje. Gracz robi tylko to, co pokazuje poradnik: wciska E przy celu i klika przycisk, który wskazuje strzałka
(środek z haczyka klienta). Nikt go nie przestawia: do króla kot sam podchodzi, a do dalszych celów biegnie za królem.
Walki grają do końca w zwykłym tempie (--szybko je przewija). Dziennik u klienta (_G.PoradnikOs) zapisuje czas każdego
zdarzenia, a w biegu położenie kota, króla i kamery co 0,1 s → os_czasu.txt i slad_biegow.json.
Nazwy kont w zapisanych wynikach są maskowane.
Punkty: P01 start (linijka celu, krok krol, STEP 1/5, wskazówki gry schowane) · P01b przeniesienie ok. 16 st przed króla
i kot, który bez ruchu gracza sam podchodzi (v3) · P02 krótka scenka króla: bez zdania o kotce, pożegnania i przelotu,
brama otwarta, Las oznaczony jako obejrzany · P02b dar Rybek · P03a bieg do slime'a · P03b obwódka na slime'ie ·
P03 pierwsza walka (+6 składników) · P04a bieg do kowala · P04 wykucie za pełną cenę, pierwsza broń w ręku · P04b
blokada wydatków · P05a bieg z powrotem · P05 druga walka nową bronią · P08a bieg do jajka · P08 jajko · P09 zagroda
(kursor w oknie petów) · P09b pet nie zakłada się sam · P10 drzewko (SKILL SLOT I i pierwsza umiejętność klasy) ·
P11 przelot przez miasteczko (pięć podpisów) · P13 pożegnanie, baner, koniec w profilu, wskazówki wracają · P13b 0 Rybek,
0 Diamentów, questy od zera (D-330) · P14 konsola bez błędów · P19 król przy gnieździe portalu (D-292) · P21 życie
bohatera nie spada · P22 czas: pierwsza walka najwyżej 45 s po wyborze postaci (bez filmu), całość razem z filmem do
4 minut · P23 biegi: wszystkie doszły do celu prostą drogą, król nie wchodził w kota, sterowanie i kamera wróciły.
--w: w biegu do kowala gracz trzyma W (sterowanie nie może zostać wciśnięte po biegu; P24).
Po --do <krok>: --ponownie — P15 ponowne wejście w połowie (haczyk "ponownie": pamięć serwera od zera, krok i dary
z profilu; ten sam krok, bez drugiego daru składników) · --samo (D-282: poradnik obowiązkowy, bez SKIP TUTORIAL) —
P16, P16c ciche zabezpieczenie kroków kowala i jajka (czas kroku haczykiem „czas”, dar kroku), P17 ponowne wejście po
nim, P18 profil „pominiety” z wersji 1365 — poradnik nie wraca · --dawne — P20 zapis gracza z kroku, którego w v3 już
nie ma (mag, karczmarz): poradnik rusza od najbliższego kroku v3.
--urzadzenie (albo testy/proba_telefon.py): ten sam przebieg na symulowanym telefonie (Device Simulator) — dotyk zamiast
myszki (przesunięcie o wcięcie ekranu mierzy pierwsze dotknięcie), HUD w układzie telefonu, a przy każdym zrzucie
geometria elementów poradnika: wszystko na ekranie, napisy całe i nie mniejsze niż ok. 11 px (P27).
"""
import io
import json
import math
import os
import re
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
PAKIET = os.path.dirname(TU)
REPO = os.path.dirname(os.path.dirname(PAKIET))
for _s in (os.path.join(REPO, "swiat", "test_walki_roblox"), os.path.join(REPO, "tools")):
    if _s not in sys.path:
        sys.path.insert(0, _s)

H = 'local H = game:GetService("HttpService") '
GR = 'local gracz = game:GetService("Players"):GetPlayers()[1] '
PK = 'local P = workspace:FindFirstChild("Poradnik") '
KOD = {
    # dziennik zmian typu kamery u klienta z widocznymi w tej chwili ekranami (DisplayOrder ≥ 1) — szukanie, kto zostawia
    # kamerę Scriptable (15.12.2026: w próbie po kuźni kamera została Scriptable i poradnik czekał na koniec „scenki”)
    # Paweł 22.12.2026 (uwagi Karola: „na tutorialu miałem więcej HP”, „czemu mam 210 diamentów”): dziennik życia bohatera
    # (PodgladBohatera = życie z silnika walki), poziomu i Diamentów — wpis przy każdej zmianie, z krokiem poradnika
    "dziennik_zycia": (
        'if _G.PoradnikZycie then return "juz" end local d = {} _G.PoradnikZycie = d local gracz = game:GetService("Players").LocalPlayer '
        'local P = workspace:WaitForChild("Poradnik") local rf = game:GetService("ReplicatedStorage"):WaitForChild("PodgladBohatera", 20) '
        'task.spawn(function() local ost = "" while true do local ok, w = pcall(rf.InvokeServer, rf) '
        'if ok and type(w) == "table" and w.zycie then local z = P.Sygnaly.SterowanieProbyKlienta:Invoke("stan") or {} '
        'local t = string.format("zycie %s, cios %s-%s, poz. %s, Diamenty %s, pet %s", tostring(w.zycie), tostring(w.ciosOd), tostring(w.ciosDo), tostring(gracz:GetAttribute("Level")), '
        'tostring(gracz:GetAttribute("Gems")), tostring(gracz:GetAttribute("PetAktywny"))) '
        'if t ~= ost then ost = t table.insert(d, { krok = z.krok, zycie = w.zycie, gemy = gracz:GetAttribute("Gems"), t = t }) end end '
        'task.wait(1.5) end end) return "ok"'
    ),
    "peta_i_slot": H + ('local o = game:GetService("Players").LocalPlayer.PlayerGui.OknoPetow local pan = o:FindFirstChild("Panel", true) '
                        'local function s(x) local a, b = x.AbsolutePosition, x.AbsoluteSize return { a.X + b.X / 2, a.Y + b.Y / 2 } end '
                        # od 1.01.2027 kafle petów leżą na przewijanej liście (Backpack/List)
                        'return H:JSONEncode({ pet = s(pan.Backpack:FindFirstChild("Pet01", true)), slot = s(pan.EquippedStrip.Slot1) })'),
    # przebieg walki wybrany przez serwer potworów w krokach slime i slime2 (Stale.WALKI_PORADNIKA): "krok:sekundy:tury"
    "przebieg_walki": 'return tostring(workspace.LasPasGra:GetAttribute("SerwerWalkaPoradnika"))',
    "pet_gracza": GR + 'return tostring(gracz:GetAttribute("PetAktywny"))',
    "diag_kamery": (
        'if _G.PoradnikDiagKamery then return "juz" end local d = {} _G.PoradnikDiagKamery = d '
        'local t0 = os.clock() local kam = workspace.CurrentCamera '
        'local function ekrany() local pg = game:GetService("Players").LocalPlayer:FindFirstChild("PlayerGui") local e = {} '
        'if pg then for _, g in pg:GetChildren() do if g:IsA("ScreenGui") and g.Enabled and g.DisplayOrder >= 1 then '
        'table.insert(e, g.Name) end end end table.sort(e) return table.concat(e, ",") end '
        'local function zapis() if #d < 60 then table.insert(d, string.format("%.1f %s [%s]", os.clock() - t0, '
        'kam.CameraType.Name, ekrany())) end end zapis() '
        'kam:GetPropertyChangedSignal("CameraType"):Connect(zapis) return "ok"'
    ),
    "serwer": H + GR + PK + ('if not (gracz and P) then return H:JSONEncode({ brak = true }) end '
                             'local w = P.Sygnaly.SterowanieProby:Invoke("stan", gracz) or {} '
                             'w.zgodnosc = P:GetAttribute("ZgodnoscLogiki") w.trwa = gracz:GetAttribute("PoradnikTrwa") '
                             'w.zloto = gracz:GetAttribute("Gold") w.gemy = gracz:GetAttribute("Gems") '
                             'w.otwarta = gracz:GetAttribute("BramaOtwarta") w.pety = gracz:GetAttribute("PetyLiczba") '
                             'w.zdarzenie = P:GetAttribute("OstatnieZdarzenie") w.uwaga = P:GetAttribute("UwagaUlepszenia") '
                             'local SG = workspace:FindFirstChild("StanGracza") w.bonow = SG and SG:GetAttribute("LicznikBonow") '
                             'w.wydatek = SG and SG:GetAttribute("OstatniWydatek") return H:JSONEncode(w)'),
    "klient": H + PK + 'return H:JSONEncode(P and P.Sygnaly.SterowanieProbyKlienta:Invoke("stan") or { brak = true })',
    # D-297 (Karol 17.12): drzewko gracza po kroku drzewka — SKILL SLOT I, pierwsza umiejętność klasy, slot 1, Diamenty
    "drzewko_gracza": H + GR + ('local D = require(game:GetService("ReplicatedStorage").Shared.SkillTreeData) '
                                'local t = H:JSONDecode(gracz:GetAttribute("SkillTree") or "{}") '
                                'local l = H:JSONDecode(gracz:GetAttribute("SkillLoadout") or "[]") '
                                'local k = gracz:GetAttribute("Class") local u = D.FIRST_CLASS_SKILL[k] '
                                'return H:JSONEncode({ klasa = k, umiejetnosc = u, slot = t[D.TUTORIAL_NODE] or 0, '
                                'poziom = u and t[u] or 0, wybrane = l, gemy = gracz:GetAttribute("Gems"), '
                                'koszt = D.TUTORIAL_COST, wezlow = (function() local n = 0 for _, v in t do if v > 0 then '
                                'n += 1 end end return n end)(), trwa = gracz:GetAttribute("PoradnikTrwa") })'),
    # D-330: questy, jak widzi je okno gracza (o_poziom* pokazują poziom gracza, więc osobno)
    "questy": H + ('local w = game:GetService("ReplicatedStorage").Questy:InvokeServer("stan") '
                   'local r = { ile = 0, gotowe = 0, odebrane = 0, zPostepem = 0, poziomy = "" } '
                   'for _, l in { w.dzienne or {}, w.osiagniecia or {} } do for _, q in l do r.ile += 1 '
                   'if q.odebrane then r.odebrane += 1 elseif q.gotowe then r.gotowe += 1 end '
                   'if string.sub(q.id, 1, 8) == "o_poziom" then r.poziomy ..= q.postep .. "/" .. q.cel .. " " '
                   'elseif q.postep > 0 then r.zPostepem += 1 end end end return H:JSONEncode(r)'),
    # D-292: wydatek spoza bieżącego kroku (zaklęcie w kroku kowala) — blokada poradnika ma go odrzucić
    "wydatek_obcy": H + GR + ('local SG = workspace:FindFirstChild("StanGracza") '
                              'local r = SG.Sygnaly.WydajZloto:Invoke(gracz, { ile = 150, zrodlo = "Kuznia", cel = "zaklecie" }) or {} '
                              'return H:JSONEncode({ ok = r.ok, powod = r.powod, odmowa = gracz:GetAttribute("PoradnikOdmowa"), '
                              'zloto = gracz:GetAttribute("Gold") })'),
    "wskazowki": H + ('local W = workspace:FindFirstChild("WskazowkiGry") local ok, s = pcall(function() '
                      'return W.Sygnaly.SterowanieKlienta:Invoke("stan") end) '
                      'return H:JSONEncode(if ok and s then { widoczne = s.widoczne, ukryte = s.ukryte } else { brak = true })'),
    "wybor_stan": (H + 'local lp = game:GetService("Players").LocalPlayer local g = lp.PlayerGui:FindFirstChild("ClassSelect") '
                   'return H:JSONEncode({ ekran = g ~= nil and g.Enabled, klasa = lp:GetAttribute("Class") or false, '
                   'rasa = lp:GetAttribute("Race") or false, kamera = workspace.CurrentCamera.CameraType.Name })'),
    "wybor": ('local RS = game:GetService("ReplicatedStorage") RS:WaitForChild("ChooseClass"):FireServer("Warrior") '
              'task.wait(0.8) RS:WaitForChild("ChooseRace"):FireServer("Elf") return "ok"'),
    "zamknij_wybor": ('local lp = game:GetService("Players").LocalPlayer local g = lp.PlayerGui:FindFirstChild("ClassSelect") '
                      'if g then g.Enabled = false end local hud = lp.PlayerGui:FindFirstChild("HUD") if hud then hud.Enabled = true end '
                      'return "ok"'),
    "ukryj": ('local SG = game:GetService("StarterGui") pcall(function() SG:SetCoreGuiEnabled(Enum.CoreGuiType.PlayerList, false) '
              'SG:SetCoreGuiEnabled(Enum.CoreGuiType.Chat, false) end) '
              'local h = game:GetService("Players").LocalPlayer.Character:FindFirstChildOfClass("Humanoid") '
              'if h then h.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None end return "ok"'),
    "krol": H + ('local K = workspace:FindFirstChild("BramaKlodka") local kr = K and K.Sygnaly.SterowanieKlienta:Invoke("krol") '
                 'return H:JSONEncode(kr or {})'),
    "etap": 'local K = workspace:FindFirstChild("BramaKlodka") return tostring(K and K:GetAttribute("KrolScena"))',
    # dziennik etapów scenki króla (klient): przeniesienie do króla zaczyna scenkę od razu, zanim próba zacznie ją śledzić
    "etapy_log": ('local K = workspace:WaitForChild("BramaKlodka", 20) if not K then return "brak" end local log = {} '
                  'K:GetAttributeChangedSignal("KrolScena"):Connect(function() table.insert(log, tostring(K:GetAttribute("KrolScena"))) '
                  'K:SetAttribute("KrolScenaLog", table.concat(log, ">")) end) return "ok"'),
    "etapy_czytaj": 'local K = workspace:FindFirstChild("BramaKlodka") return tostring(K and K:GetAttribute("KrolScenaLog") or "")',
    # gracz w punkcie p, przodem do q (serwer przenosi postać)
    "ustaw": GR + ('local p = Vector3.new(%f, %f, %f) local q = Vector3.new(%f, p.Y, %f) '
                   'gracz.Character:PivotTo(CFrame.lookAt(p, q)) gracz.Character.HumanoidRootPart.AssemblyLinearVelocity = Vector3.zero '
                   'return "ok"'),
    # kamera postaci za plecami gracza
    "kamera_za": ('local lp = game:GetService("Players").LocalPlayer local cam = workspace.CurrentCamera '
                  'local h = lp.Character.HumanoidRootPart cam.CameraType = Enum.CameraType.Custom '
                  'cam.CFrame = CFrame.lookAt(h.Position - h.CFrame.LookVector * 14 + Vector3.new(0, 6, 0), h.Position + h.CFrame.LookVector * 6) '
                  'return "ok"'),
    "kamera": H + 'local c = workspace.CurrentCamera return H:JSONEncode({ typ = c.CameraType.Name })',
    "hud": 'game:GetService("ReplicatedStorage").HUDButtonPressed:Fire("%s") return "ok"',
    "slime": H + ('local k = workspace.LasPasGra local p = Vector3.new(%f, %f, %f) local naj, d0 = nil, math.huge '
                  'for _, c in k.Stan:GetChildren() do local q = c:GetAttribute("Pozycja") '
                  'if c:GetAttribute("Gatunek") == "lesny_slime" and typeof(q) == "Vector3" and c:GetAttribute("Stan") ~= "zajety" then '
                  'local d = (q - p).Magnitude if d < d0 then naj, d0 = c, d end end end '
                  'if not naj then return H:JSONEncode({}) end local q = naj:GetAttribute("Pozycja") '
                  'return H:JSONEncode({ id = naj.Name, p = { q.X, q.Y, q.Z }, lv = naj:GetAttribute("Poziom") })'),
    "walcz": 'return tostring(workspace.LasPasGra.Sygnaly.SterowanieKlienta:Invoke("walcz", "%s"))',
    "walka_trwa": H + 'return H:JSONEncode({ w = workspace.LasPasGra.Sygnaly.SterowanieKlienta:Invoke("stan").walka })',
    "odtw": H + 'return H:JSONEncode(workspace.TestWalki2.Sygnaly.Sterowanie:Invoke(%s) or {})',
    # przycisk OK karty wyniku (kucie, zaklęcie, sakwa) — szukamy po napisie
    "ok": H + ('local pg = game:GetService("Players").LocalPlayer.PlayerGui '
               'local function wid(o) while o and not o:IsA("LayerCollector") do if o:IsA("GuiObject") and not o.Visible then return false end o = o.Parent end return o and o.Enabled end '
               'for _, n in { "OknoKuzni", "OknoEnchantera" } do local g = pg:FindFirstChild(n) if g and g.Enabled then '
               'for _, d in g:GetDescendants() do if d:IsA("TextLabel") and (d.Text == "OK" or d.Text == "CONTINUE") and d.Parent:IsA("GuiButton") and wid(d.Parent) then '
               'local a, s = d.Parent.AbsolutePosition, d.Parent.AbsoluteSize '
               'return H:JSONEncode({ math.floor(a.X + s.X / 2), math.floor(a.Y + s.Y / 2) }) end end end end return H:JSONEncode({})'),
    "jajko_e": ('local m = workspace:FindFirstChild("JajkoKorowePodglad") local pp = m and m:FindFirstChild("PodpowiedzJajka", true) '
                'if not pp then return "brak" end task.delay(0.1, function() pp:InputHoldBegin() task.wait(0.2) pp:InputHoldEnd() end) return "ok"'),
    # przycisk zamknięcia otwartego okna (CloseButton / LeaveButton) — gdy strzałka poradnika wskazuje co innego
    "zamknij_x": H + ('local pg = game:GetService("Players").LocalPlayer.PlayerGui '
                      'local function wid(o) while o and not o:IsA("LayerCollector") do if o:IsA("GuiObject") and not o.Visible then return false end o = o.Parent end return o and o.Enabled end '
                      'for _, n in { "OknoKuzni", "OknoEnchantera", "OknoPetow", "SkillTree", "OknoQuestow", "MistrzGier3D" } do '
                      'local g = pg:FindFirstChild(n) if g and g.Enabled then for _, z in { "CloseButton", "LeaveButton" } do '
                      'local x = g:FindFirstChild(z, true) if x and x:IsA("GuiObject") and wid(x) then local a, s = x.AbsolutePosition, x.AbsoluteSize '
                      'return H:JSONEncode({ math.floor(a.X + s.X / 2), math.floor(a.Y + s.Y / 2) }) end end end end return H:JSONEncode({})'),
    "okna": H + ('local pg = game:GetService("Players").LocalPlayer.PlayerGui local w = {} '
                 'for _, n in { "OknoKuzni", "OknoEnchantera", "OknoPetow", "SkillTree", "OknoQuestow", "MistrzGier3D" } do '
                 'local g = pg:FindFirstChild(n) local h = g and g:FindFirstChild("Holder") '
                 'w[n] = g ~= nil and g.Enabled and (h == nil or not h:IsA("GuiObject") or h.Visible) end '
                 'return H:JSONEncode(w)'),
    "konsola_bez": GR + 'return "ok"',
    # położenie postaci gracza (serwer)
    "poz": H + GR + ('local r = gracz.Character and gracz.Character:FindFirstChild("HumanoidRootPart") '
                     'return H:JSONEncode(if r then { r.Position.X, r.Position.Y, r.Position.Z } else {})'),
    "skok_klienta": PK + 'return tostring(P and P:GetAttribute("KlientSkok"))',
    # kuźnia: założona broń i wykute egzemplarze (haczyk serwera kuźni, tylko odczyt), składniki z wydawalnego sygnału
    # Sygnaly/Poradnik "stan"; samo = ile razy kuźnia sama założyła pierwszą broń (D-280)
    "kuznia": H + GR + ('local K = workspace:FindFirstChild("Kuznia") local s = K and K.Sygnaly.SterowanieSerwera:Invoke("stan", gracz) '
                        'local d = type(s) == "table" and s.dane or {} local e = {} '
                        'for _, x in d.egzemplarze or {} do table.insert(e, x.id) end '
                        'local ps = K and K.Sygnaly:FindFirstChild("Poradnik") and K.Sygnaly.Poradnik:Invoke("stan", gracz) or {} '
                        'local P = workspace:FindFirstChild("Poradnik") '
                        'return H:JSONEncode({ bron = (d.zalozone or {}).Weapon or false, egzemplarze = e, skladniki = ps.skladniki, '
                        'tokeny = ps.tokeny, samo = K and K:GetAttribute("LicznikPierwszychBroni") or 0, '
                        'pierwsza = P and P:GetAttribute("PierwszaBron") or false })'),
    "proby_serwer": H + GR + PK + 'return H:JSONEncode(P.Sygnaly.SterowanieProby:Invoke("%s", gracz) or {})',
    "krok_haczyk": H + GR + PK + 'return H:JSONEncode(P.Sygnaly.SterowanieProby:Invoke("krok", gracz, "%s") or {})',
    "czas": H + GR + PK + 'return H:JSONEncode(P.Sygnaly.SterowanieProby:Invoke("czas", gracz, %d) or {})',
    # v3: oś czasu u klienta — każde zdarzenie poradnika z sekundą od startu dziennika, a w biegu ślad co 0,1 s
    "os_czasu": '''
if _G.PoradnikOs then return "juz" end
local gracz = game:GetService("Players").LocalPlayer
local pg = gracz:WaitForChild("PlayerGui")
local P = workspace:WaitForChild("Poradnik")
local B = workspace:WaitForChild("BramaKlodka", 20)
local o = { t0 = os.clock(), z = {}, slad = {} }
_G.PoradnikOs = o
local function teraz() return math.floor((os.clock() - o.t0) * 100) / 100 end
local function zd(n) if #o.z < 500 then table.insert(o.z, { teraz(), n }) end end
gracz:GetAttributeChangedSignal("PoradnikKrok"):Connect(function() zd("krok " .. tostring(gracz:GetAttribute("PoradnikKrok"))) end)
for _, a in { "KlientBieg", "KlientSkok", "KlientPodszedl", "KlientPrzelotMiasta", "KlientPrzelotKadr", "KlientKoniec", "OstatniWyskok" } do
	P:GetAttributeChangedSignal(a):Connect(function() zd(a .. " " .. tostring(P:GetAttribute(a))) end)
end
if B then B:GetAttributeChangedSignal("KrolScena"):Connect(function() zd("scena " .. tostring(B:GetAttribute("KrolScena"))) end) end
local OKNA = { "ClassSelect", "TestWalki2Cutscenka", "OknoKuzni", "OknoPetow", "SkillTree" }
local byly, prow, kiedy = {}, "nie", 0
game:GetService("RunService").Heartbeat:Connect(function()
	if os.clock() - kiedy < 0.1 then return end
	kiedy = os.clock()
	for _, n in OKNA do
		local g = pg:FindFirstChild(n)
		local h = g and g:FindFirstChild("Holder")
		local w = g ~= nil and g.Enabled and (h == nil or not h:IsA("GuiObject") or h.Visible)
		if w ~= (byly[n] or false) then byly[n] = w zd("okno " .. n .. (if w then " otwarte" else " zamkniete")) end
	end
	local ok, s = pcall(function() return P.Sygnaly.SterowanieProbyKlienta:Invoke("stan") end)
	local p = if ok and type(s) == "table" then tostring(s.prowadzi or "nie") else "nie"
	if p ~= prow then prow = p zd("prowadzi " .. p) end
	if p == "bieg" and #o.slad < 900 then
		local c = gracz.Character
		local r = c and c:FindFirstChild("HumanoidRootPart")
		local k, kam = s.krolMiejsce, workspace.CurrentCamera
		if r then
			local function z(x) return math.floor(x * 10 + 0.5) / 10 end
			local q, e = r.Position, kam.CFrame.Position
			table.insert(o.slad, { teraz(), s.krok, z(q.X), z(q.Y), z(q.Z), k and z(k[1]) or false, k and z(k[2]) or false, k and z(k[3]) or false,
				z(e.X), z(e.Y), z(e.Z), z(r.AssemblyLinearVelocity.Magnitude), c:FindFirstChildOfClass("Humanoid").WalkSpeed,
				if s.auto then 1 else 0 })
		end
	end
end)
return "ok"''',
    "os_czytaj": 'return game:GetService("HttpService"):JSONEncode((_G.PoradnikOs or {}).z or {})',
    "slad_czytaj": 'return game:GetService("HttpService"):JSONEncode((_G.PoradnikOs or {}).slad or {})',
    "atrybut_klienta": PK + 'return tostring(P and P:GetAttribute("%s"))',
    # karta wyniku walki: środek przycisku CLOSE (gracz ją zamyka) i tytuł (wygrana albo nie)
    "wynik_walki": H + ('local g = game:GetService("Players").LocalPlayer.PlayerGui:FindFirstChild("TestWalki2Cutscenka") '
                        'local w = g and g.Enabled and g:FindFirstChild("Wynik", true) if not (w and w.Visible) then return "{}" end '
                        'local z = w:FindFirstChild("Zamknij", true) if not (z and z:IsA("GuiObject")) then return "{}" end '
                        'local a, s, t = z.AbsolutePosition, z.AbsoluteSize, w:FindFirstChild("Tytul", true) '
                        'return H:JSONEncode({ xy = { math.floor(a.X + s.X / 2), math.floor(a.Y + s.Y / 2) }, tytul = t and t.Text or "" })'),
    # sterowanie gracza: czy blokada biegu zeszła, prędkość, E i drążek
    "sterowanie": H + ('local lp = game:GetService("Players").LocalPlayer local c = lp.Character local h = c:FindFirstChildOfClass("Humanoid") '
                       'local b = game:GetService("ContextActionService"):GetAllBoundActionInfo() local z = false '
                       'for n in b do if string.find(n, "PoradnikProwadzenie") then z = true end end '
                       'return H:JSONEncode({ blokada = z, predkosc = h.WalkSpeed, e = game:GetService("ProximityPromptService").Enabled, '
                       'dotyk = game:GetService("GuiService").TouchControlsEnabled, kamera = workspace.CurrentCamera.CameraType.Name, '
                       'pole = workspace.CurrentCamera.FieldOfView, v = c.HumanoidRootPart.AssemblyLinearVelocity.Magnitude })'),
    # Las oznaczony jako obejrzany (v3: w poradniku przelot nad Lasem się nie gra)
    "przelot_lasu": H + GR + ('local K = workspace:FindFirstChild("CutscenkaBiomu") '
                              'return H:JSONEncode({ widzial = gracz:GetAttribute("WidzialPrzelotLasu"), licznik = K and K:GetAttribute("LicznikCutscenek") or 0 })'),
    # zapis gracza z kroku v2 (tylko stan próby: znacznik próby trzyma profil w pamięci)
    "profil_dawny": H + GR + ('local SG = workspace:FindFirstChild("StanGracza") local d = SG.Sygnaly.DanePakietu '
                              'local p = d:Invoke("czytaj", gracz, "poradnik") or {} p.krok = "%s" p.koniec = false p.pominiety = nil p.sek = 0 '
                              'local r = d:Invoke("zapisz", gracz, "poradnik", p) return H:JSONEncode({ ok = type(r) == "table" and r.ok, profil = p })'),
    "atrybuty_poradnika": H + PK + ('return H:JSONEncode({ koniec = P:GetAttribute("KlientKoniec"), '
                                    'pominietych = P:GetAttribute("Pominietych"), odmowa = P:GetAttribute("OstatniaOdmowa"), '
                                    'start = P:GetAttribute("OstatniStart") })'),
    "okno_miejsca": 'game:GetService("ReplicatedStorage"):WaitForChild("OknoMiejsca"):Fire("%s") return "ok"',
}
# D-292 (Karol 16.12.2026: „nic za darmo”): ceny kroków = Rybki na start z dane.py (rybki.na_start)
if PAKIET not in sys.path:
    sys.path.insert(0, PAKIET)
import dane as _DANE  # noqa: E402
CENY = dict(_DANE.USTAWIENIA["rybki"]["na_start"])
RYBKI = sum(CENY.values())
KROKI = list(_DANE.USTAWIENIA["kroki"])
WIDOCZNE = _DANE.USTAWIENIA["widoczne"]
KADRY = _DANE.USTAWIENIA["przelot"]["kadry"]
FILM_S = 35.3  # film otwarcia (src/client/FilmWstepu.luau), w próbie wyłączony — doliczany do czasu całości
PIERWSZA_WALKA_MAKS_S, CALOSC_MAKS_S = 45.0, 240.0


class Dosc(Exception):
    """Koniec przebiegu na kroku z --do (dalej ewentualnie --ponownie / --samo)."""


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv or argv[0].startswith("--"):
        sys.exit(__doc__)
    for st in (sys.stdout, sys.stderr):
        if hasattr(st, "reconfigure"):
            st.reconfigure(encoding="utf-8", errors="replace")
    wyj = os.path.abspath(argv[0])
    if os.path.normcase(wyj).startswith(os.path.normcase(REPO)):
        sys.exit("Folder wyników leży w repozytorium — podaj folder poza repo")
    studio = argv[argv.index("--studio") + 1] if "--studio" in argv else None
    urz = argv[argv.index("--urzadzenie") + 1] if "--urzadzenie" in argv else None
    bez_zakladania = "--bez-zakladania" in argv  # 22.12.2026: gracz nie zakłada peta — po maks_s robi to serwer
    do_kroku = argv[argv.index("--do") + 1] if "--do" in argv else "gotowe"
    ponownie, samo, dawne = "--ponownie" in argv, "--samo" in argv, "--dawne" in argv
    szybko, trzyma_w = "--szybko" in argv, "--w" in argv
    kroki_do = ("krol", "slime", "kowal", "slime2", "jajko", "zagroda", "drzewko", "gotowe")
    if do_kroku not in kroki_do:  # 23.12.2026: nieznany krok szedł do końca poradnika, a P15–P18 oblewały po nim
        sys.exit("--do %s: próba zatrzymuje się tylko po: %s" % (do_kroku, ", ".join(kroki_do)))
    if (ponownie or samo or dawne) and do_kroku == "gotowe":
        sys.exit("--ponownie / --samo / --dawne sprawdzają poradnik w połowie — dodaj --do <krok>, np. --do slime")
    os.makedirs(wyj, exist_ok=True)
    from cel_studio import wybierz_studio  # noqa: E402
    from studio_mcp import StudioMCP, StudioError  # noqa: E402

    WYNIKI, LISTA = {}, []
    maski = []
    przes, uwagi_tel, zmierzone = [0, 0], [], []  # telefon: przesunięcie dotyku i uwagi do geometrii
    if urz:
        from proba_telefon import GEOMETRIA, ocen  # noqa: E402

    def maskuj(t):
        t = json.dumps(t, ensure_ascii=False) if not isinstance(t, str) else t
        for m in maski:
            if m:
                t = t.replace(m, "<konto>")
        return t

    def zapisz(k, v):
        WYNIKI[k] = v
        with open(os.path.join(wyj, "wyniki.json"), "w", encoding="utf-8") as f:
            f.write(maskuj(WYNIKI))

    def punkt(kod, ok, opis):
        LISTA.append((kod, "OK" if ok else "BŁĄD", maskuj(opis)))
        log("%s %s — %s" % (kod, LISTA[-1][1], LISTA[-1][2]))
        with open(os.path.join(wyj, "lista.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join("%s %-4s %s" % x for x in LISTA) + "\n")

    with StudioMCP(timeout=180) as s:
        sid = wybierz_studio(s, studio)

        def call(n, a=None, timeout=None):
            d = dict(a or {})
            d["studio_id"] = sid
            return s.call(n, d, timeout=timeout)

        def luau(kod, dm):
            r = call("execute_luau", {"code": kod, "datamodel_type": dm}, timeout=120)
            if r["is_error"]:
                raise StudioError(r["text"][:800])
            return (r["text"] or "").strip()

        def js(kod, dm):
            t = luau(kod, dm)
            try:
                v = json.loads(t)
                return json.loads(v) if isinstance(v, str) else v
            except ValueError:
                return {"surowe": t[:300]}

        def zrzut(nazwa, limit=90):
            try:
                from PIL import Image
                r = call("screen_capture", {"capture_id": nazwa}, timeout=limit)
                if r["is_error"] or not r.get("images"):
                    log("zrzut %s: %s" % (nazwa, (r.get("text") or "brak obrazu")[:120]))
                    return None
                cel = os.path.join(wyj, nazwa + ".jpg")
                Image.open(io.BytesIO(r["images"][0])).convert("RGB").save(cel, quality=88)
                if zmierzone:
                    geo = js(GEOMETRIA, "Client")
                    uw = ocen(geo) if geo.get("ekran") and isinstance(geo.get("e"), dict) else []  # walka, kucie: nic do oceny
                    zapisz("geometria_" + nazwa, {"uwagi": uw, "geometria": geo})
                    uwagi_tel.extend("%s: %s" % (nazwa, u) for u in uw)
                return cel
            except Exception as e:  # noqa: BLE001
                log("zrzut %s: %s" % (nazwa, e))
                return None

        def czekaj(f, limit, krok=0.4):
            t0 = time.time()
            while time.time() - t0 < limit:
                try:
                    w = f()
                    if w:
                        return w
                except StudioError:
                    pass
                time.sleep(krok)
            return None

        def serwer():
            return js(KOD["serwer"], "Server")

        def klient():
            return js(KOD["klient"], "Client")

        def krok_serwera():
            return (serwer() or {}).get("krok")

        def ustaw(p, q):
            luau(KOD["ustaw"] % (p[0], p[1] + 3.5, p[2], q[0], q[2]), "Server")
            time.sleep(0.4)
            luau(KOD["kamera_za"], "Client")

        def na(x, y):
            return {"action": "moveTo", "x": x + przes[0], "y": y + przes[1]}

        def klik(xy):
            call("user_mouse_input", {"datamodel_type": "Client", "actions": [
                na(*xy), {"action": "wait", "wait_time_ms": 120}, {"action": "mouseButtonClick", "mouse_button": "left"}]})

        def przytrzymaj(xy, ms):
            call("user_mouse_input", {"datamodel_type": "Client", "actions": [
                na(*xy), {"action": "wait", "wait_time_ms": 150},
                {"action": "mouseButtonDown", "mouse_button": "left"}, {"action": "wait", "wait_time_ms": ms},
                {"action": "mouseButtonUp", "mouse_button": "left"}]})

        def klawisz(k):
            if zmierzone and k == "E":  # telefon: dotknięcie dymku E; klawisz przełączyłby grę na klawiaturę, a róg zamknąłby okno
                # task.delay: scenka ma ruszyć już po wywołaniu — Studio MCP cofa CameraType zmieniony w trakcie execute_luau
                return luau('local p = _G.ProbaE if p and p.Parent then task.delay(0.1, function() p:InputHoldBegin() task.wait(0.15) '
                            'p:InputHoldEnd() end) return "ok" end '
                            'return "brak dymku"', "Client")
            call("user_keyboard_input", {"datamodel_type": "Client", "actions": [{"action": "keyPress", "key_code": k}]})
            if zmierzone:  # telefon: klawisz przełącza grę na klawiaturę — dotknięcie w rogu ekranu wraca do dotyku
                klik((3, 3))

        def zmierz_dotyk():
            """Telefon: HUD w układzie telefonu i przesunięcie dotyku (wcięcie ekranu) z dotknięcia w pustym rogu."""
            luau('local h = game:GetService("Players").LocalPlayer.PlayerGui:FindFirstChild("HUD") if h then h:SetAttribute("TelefonProba", true) end '
                 'game:GetService("UserInputService").InputBegan:Connect(function(i) _G.ProbaDotyk = { i.UserInputType.Name, i.Position.X, i.Position.Y } end) '
                 'local PPS = game:GetService("ProximityPromptService") PPS.PromptShown:Connect(function(p) _G.ProbaE = p end) '
                 'PPS.PromptHidden:Connect(function(p) if _G.ProbaE == p then _G.ProbaE = nil end end) '
                 'return "ok"', "Client")
            klik((3, 3))
            t = czekaj(lambda: js(H + 'return H:JSONEncode(_G.ProbaDotyk or {})', "Client") or None, 3, 0.2) or []
            if len(t) == 3:
                przes[0] = round(3 - t[1])
            zmierzone.append(t)
            log("dotyk na telefonie:", t, "przesunięcie", przes)

        zrobione = set()

        def czekaj_rade(nazwa, limit=40, rady=None):
            """Rada po kroku pokazuje się, gdy skończy się scenka okna — po drodze klikamy OK karty wyniku."""
            t0 = time.time()
            rady = rady or [nazwa.split("_")[-1]]
            while time.time() - t0 < limit:
                ostatni = luau(PK + 'return tostring(P:GetAttribute("OstatniWyskok"))', "Client").strip('"')
                if klient().get("nagroda") and ostatni in rady:
                    time.sleep(0.5)
                    zrzut(nazwa)
                    return ostatni
                if ostatni in rady:
                    return ostatni  # wyskok już był (np. w trakcie przytrzymania heksa drzewka)
                ok = js(KOD["ok"], "Client")
                if isinstance(ok, list) and len(ok) == 2:
                    time.sleep(1.0)
                    klik(ok)
                time.sleep(0.5)
            return False

        def poz():
            v = js(KOD["poz"], "Server")
            return v if isinstance(v, list) and len(v) == 3 else None

        def odl(a, b):
            if not a or not b:
                return 1e9
            return math.hypot(a[0] - b[0], a[2] - b[2])

        def czekaj_skok(krok, limit=30):
            """Przeniesienie pod króla: klient wpisuje KlientSkok = "<krok>:ok" (albo powód). → (napis, położenie)"""
            w = czekaj(lambda: (lambda t: t if t.strip('"').startswith(krok + ":") else None)(luau(KOD["skok_klienta"], "Client")),
                       limit, 0.3)
            time.sleep(0.7)  # zasłona się rozjaśnia
            return (w or "").strip('"'), poz()

        biegi = {}

        def bieg(krok, nazwa, limit=40, zrzuty=3):
            """Czeka na bieg za królem do celu kroku i robi po drodze zrzuty. → (wynik, droga, sekundy, długość) albo None."""
            t0, ile = time.time(), 0
            while time.time() - t0 < limit:
                a = luau(KOD["atrybut_klienta"] % "KlientBieg", "Client").strip('"')
                if a.startswith(krok + ":") and krok not in biegi:
                    _, wynik, droga, czas, dl, stoi = a.split(":", 5)
                    biegi[krok] = (wynik, droga, float(czas.split()[0]), float(dl.split()[0]), stoi)
                    return biegi[krok]
                if ile < zrzuty and klient().get("prowadzi") == "bieg":
                    ile += 1
                    zrzut("%s_%d" % (nazwa, ile))
                else:
                    time.sleep(0.15)
            return None

        def opis_biegu(b):
            return "brak biegu" if not b else "%s, droga %s, %.1f s, %.0f st%s" % (b[:4] + (
                "" if b[4] in ("-", "nil") else " (na prostej stoi %s)" % b[4],))

        def walka(nazwa, krok, kroki_po):
            """Gracz przy slime'ie: E (podpowiedź FIGHT), walka do końca, CLOSE na karcie wyniku. Przegrana → jeszcze raz.
            → (wygrana, [(jak ruszyła, sekundy walki, tytuł karty)])"""
            proby_w = []
            for proba in range(5):
                jak = "E"
                klawisz("E")
                trwa = czekaj(lambda: js(KOD["walka_trwa"], "Client").get("w"), 4, 0.25)
                if not trwa:
                    jak = "haczyk"
                    cel = klient().get("celSwiata") or [1175, 0, -700]
                    sl = js(KOD["slime"] % tuple(cel), "Server")
                    if not sl.get("id"):
                        time.sleep(1.5)
                        continue
                    luau(KOD["walcz"] % sl["id"], "Client")
                    trwa = czekaj(lambda: js(KOD["walka_trwa"], "Client").get("w"), 10, 0.25)
                t0 = time.time()
                if proba == 0:
                    time.sleep(2.5)
                    zrzut(nazwa + "_walka")
                    zapisz(nazwa + "_w_walce", klient())
                if szybko:
                    js(KOD["odtw"] % '"przewinDo", 1000', "Client")
                w = czekaj(lambda: (lambda x: x if x.get("xy") else None)(js(KOD["wynik_walki"], "Client")), 90, 0.4) or {}
                czas = round(time.time() - t0, 1)
                time.sleep(1.2)
                if proba == 0:
                    zrzut(nazwa + "_wynik")
                for _ in range(4):
                    if not js(KOD["walka_trwa"], "Client").get("w"):
                        break
                    w2 = js(KOD["wynik_walki"], "Client")
                    if w2.get("xy"):
                        klik(w2["xy"])
                    time.sleep(1.0)
                else:
                    js(KOD["odtw"] % '"zamknij"', "Client")
                czekaj(lambda: not js(KOD["walka_trwa"], "Client").get("w"), 20, 0.4)
                k = czekaj(lambda: (lambda x: x if x in kroki_po else None)(krok_serwera()), 4, 0.3) or krok_serwera()
                proby_w.append((jak, czas, w.get("tytul"), k))
                if k in kroki_po:
                    return True, proby_w
                time.sleep(1.0)
            return False, proby_w

        def zrzut_raz(nazwa, czekaj_s=0.6):
            if nazwa in zrobione:
                return
            zrobione.add(nazwa)
            time.sleep(czekaj_s)
            zrzut(nazwa)

        def idz_za_strzalka(krok_az, limit, nazwy, pomin=()):
            """Klika to, co wskazuje strzałka poradnika w oknach, aż serwer przejdzie dalej niż krok_az. nazwy: podpis →
            nazwa zrzutu (pierwszy raz). Karty wyniku (OK) klika sama. → lista (podpis, sekunda)."""
            t0 = time.time()
            slad = []
            while time.time() - t0 < limit:
                k = krok_serwera()
                if k != krok_az:
                    return slad, k
                kl = klient()
                tekst = kl.get("oknoTekst")
                if tekst and kl.get("oknoSrodek"):
                    baza = re.sub(r" \d+/\d+$", "", tekst)
                    if not slad or slad[-1][0] != tekst:
                        slad.append((tekst, round(time.time() - t0, 1)))
                    if baza in nazwy:
                        zrzut_raz(nazwy[baza])
                    if baza in pomin:
                        return slad, k
                    if "HOLD" in baza:
                        przytrzymaj(kl["oknoSrodek"], 4500)
                    else:
                        klik(kl["oknoSrodek"])
                    time.sleep(0.9)
                    continue
                ok = js(KOD["ok"], "Client")
                if isinstance(ok, list) and len(ok) == 2:
                    time.sleep(1.2)
                    klik(ok)
                    time.sleep(1.0)
                    continue
                time.sleep(0.7)
            return slad, krok_serwera()

        def zamknij_okna(nazwa, limit=25):
            """Klika strzałkę CLOSE poradnika, aż żadne okno nie jest otwarte (karty wyniku — OK)."""
            t0 = time.time()
            while time.time() - t0 < limit:
                if klient().get("prowadzi"):
                    return True  # okna zamknięte, a poradnik już jedzie kamerą (bieg albo przelot)
                # karta wyniku (NEW!): okno jest wtedy schowane, więc najpierw OK, a potem X okna
                karta = js(KOD["ok"], "Client")
                if isinstance(karta, list) and len(karta) == 2:
                    klik(karta)
                    time.sleep(1.0)
                    continue
                kl = klient()
                if not any(js(KOD["okna"], "Client").values()):
                    if not kl.get("scenka"):
                        return True
                    time.sleep(0.4)  # scenka kucia jeszcze trwa, karta zaraz się pokaże
                    continue
                if kl.get("oknoTekst") == "CLOSE" and kl.get("oknoSrodek"):
                    zrzut_raz(nazwa)
                    klik(kl["oknoSrodek"])
                    time.sleep(1.0)
                    continue
                if time.time() - t0 > 4:
                    x = js(KOD["zamknij_x"], "Client")  # strzałka wskazuje co innego (krok w trakcie): X okna jak gracz
                    if isinstance(x, list) and len(x) == 2:
                        zrzut_raz(nazwa)
                        klik(x)
                        time.sleep(1.0)
                        continue
                time.sleep(0.5)
            return False

        def otworz(okno, miejsce):
            """E przy celu jak gracz; gdy okno się nie otworzy — zdarzenie miejsca (ReplicatedStorage.OknoMiejsca)."""
            for _ in range(2):
                klawisz("E")
                if czekaj(lambda: js(KOD["okna"], "Client").get(okno), 3, 0.3):
                    return "E"
            luau(KOD["okno_miejsca"] % miejsce, "Client")
            return "zdarzenie" if czekaj(lambda: js(KOD["okna"], "Client").get(okno), 6) else None

        def test_ponownie():
            """P15: ponowne wejście w połowie poradnika — ten sam krok z profilu, linijka celu, bez drugiego daru, a król
            przychodzi po gracza i prowadzi go do celu."""
            zamknij_okna("50_przed_ponownym_wejsciem")
            time.sleep(1.0)
            sv0, kz0 = serwer(), js(KOD["kuznia"], "Server")
            biegi.pop(sv0.get("krok"), None)
            luau(PK + 'P:SetAttribute("KlientBieg", nil) return "ok"', "Client")
            r = js(KOD["proby_serwer"] % "ponownie", "Server")
            time.sleep(1.0)
            sv = czekaj(lambda: (lambda w: w if w.get("aktywny") else None)(serwer()), 40) or serwer()
            kl = czekaj(lambda: (lambda w: w if w.get("pasek") and w.get("krok") == sv0.get("krok") else None)(klient()), 25) or klient()
            time.sleep(1.0)
            zrzut("51_po_ponownym_wejsciu")
            kz, at = js(KOD["kuznia"], "Server"), js(KOD["atrybuty_poradnika"], "Client")
            zapisz("ponownie", {"przed": sv0, "po": sv, "klient": kl, "kuznia_przed": kz0, "kuznia_po": kz, "haczyk": r, "atrybuty": at})
            punkt("P15", bool(sv.get("aktywny")) and sv.get("krok") == sv0.get("krok") and (sv.get("dary") or {}).get("skladniki") is True
                  and (sv.get("dary") or {}).get("od_zera") is True  # D-330: zerowanie na końcu też po powrocie
                  and bool(kl.get("pasek")) and kl.get("krok") == sv0.get("krok") and kz.get("skladniki") == kz0.get("skladniki")
                  and kz.get("egzemplarze") == kz0.get("egzemplarze") and sv.get("zloto") == sv0.get("zloto"),
                  "krok przed %s, po %s (start %s); linijka „%s” %s; dary %s; składniki przed %s, po %s; Rybki %s → %s"
                  % (sv0.get("krok"), sv.get("krok"), at.get("start"), kl.get("tekst"), kl.get("numer"), sv.get("dary"),
                     kz0.get("skladniki"), kz.get("skladniki"), sv0.get("zloto"), sv.get("zloto")))

        def ustaw_krok(k):
            r = js(KOD["krok_haczyk"] % k, "Server")
            biegi.pop(k, None)
            luau(PK + 'P:SetAttribute("KlientBieg", nil) return "ok"', "Client")
            bieg(k, "6x_" + k, 25, 0)
            zamknij_okna("6x_" + k)
            return r

        def test_samo():
            """D-282 ciche zabezpieczenie: czas kroku przez haczyk „czas” (limit − 2 s), krok kończy się sam z darem.
            P16 kowal (broń klasy w ręku, wyskok WEAPON EQUIPPED!) · P16c jajko (pet) · P17 ponowne wejście po
            zabezpieczeniu (krok i „samo” z profilu, bez drugiego daru; kowal drugi raz — broń już w ręku, nic nowego) ·
            P18 profil „pominiety” jak po SKIP z wersji 1365 — poradnik nie wraca."""
            def czas_do_limitu():
                sv = serwer()
                lim = int(sv.get("limit") or 330)
                return js(KOD["czas"] % max(0, lim - 2), "Server")

            def czekaj_krok(k, limit=25):
                return czekaj(lambda: (lambda w: w if w.get("krok") == k else None)(serwer()), limit, 0.4)

            zamknij_okna("60_przed_zabezpieczeniem")
            if serwer().get("krok") != "kowal":
                ustaw_krok("kowal")
            sv0, kz0 = serwer(), js(KOD["kuznia"], "Server")
            time.sleep(1.0)
            zrzut("61_kowal_przed_zabezpieczeniem")
            cz = czas_do_limitu()
            t0 = time.time()
            sv = czekaj_krok("slime2", 30) or serwer()
            po_s = round(time.time() - t0, 1)
            kz = czekaj(lambda: (lambda w: w if w.get("bron") else None)(js(KOD["kuznia"], "Server")), 15) or js(KOD["kuznia"], "Server")
            rada_b = czekaj_rade("62_samo_rada_pierwsza_bron", 25, ["pierwsza_bron"])
            prof = sv.get("profil") or {}
            zapisz("samo_kowal", {"przed": sv0, "po": sv, "czas": cz, "kuznia_przed": kz0, "kuznia_po": kz})
            punkt("P16", sv.get("krok") == "slime2" and bool(kz.get("bron")) and not kz0.get("bron")
                  and len(kz.get("egzemplarze") or []) == len(kz0.get("egzemplarze") or []) + 1
                  and (sv0.get("zloto") or 0) - (sv.get("zloto") or 0) in (0, CENY["kowal"])
                  and (prof.get("samo") or {}).get("kowal") is True and sv.get("samoAtr") == "kowal" and bool(rada_b),
                  "kowal: czas %s/%s s, krok po %.1f s → %s (%s); broń w ręku %s → %s; przedmioty %s → %s; Rybki %s → %s; "
                  "profil samo %s; atrybut %s; wyskok %s" % (
                      cz.get("sek"), cz.get("limit"), po_s, sv.get("krok"), sv.get("samoOstatnie"), bool(kz0.get("bron")),
                      kz.get("bron"), kz0.get("egzemplarze"), kz.get("egzemplarze"), sv0.get("zloto"), sv.get("zloto"),
                      prof.get("samo"), sv.get("samoAtr"), rada_b))
            # P16c jajko
            ustaw_krok("jajko")
            zamknij_okna("64_jajko_przed")
            sv0 = serwer()
            cz = czas_do_limitu()
            sv = czekaj_krok("zagroda", 30) or serwer()
            time.sleep(2.0)
            zrzut("65_samo_jajko_pet")
            sv = serwer()
            prof = sv.get("profil") or {}
            zapisz("samo_jajko", {"przed": sv0, "po": sv})
            punkt("P16c", sv.get("krok") == "zagroda" and (sv.get("pety") or 0) == (sv0.get("pety") or 0) + 1
                  and (prof.get("dary") or {}).get("jajko") is True and (prof.get("samo") or {}).get("jajko") is True
                  and (sv0.get("zloto") or 0) - (sv.get("zloto") or 0) == CENY["jajko"],
                  "jajko: krok → %s (%s); pety %s → %s; dary %s; samo %s; Rybki %s → %s" % (
                      sv.get("krok"), sv.get("samoOstatnie"), sv0.get("pety"), sv.get("pety"), prof.get("dary"),
                      prof.get("samo"), sv0.get("zloto"), sv.get("zloto")))
            # P17 ponowne wejście po zabezpieczeniu: krok z profilu, bez drugiego daru; kowal drugi raz — broń już w ręku
            zamknij_okna("66_przed_ponownym")
            sv0, kz0 = serwer(), js(KOD["kuznia"], "Server")
            js(KOD["proby_serwer"] % "ponownie", "Server")
            time.sleep(1.0)
            sv = czekaj(lambda: (lambda w: w if w.get("aktywny") else None)(serwer()), 40) or serwer()
            kl = czekaj(lambda: (lambda w: w if w.get("pasek") and w.get("krok") == sv0.get("krok") else None)(klient()), 25) or klient()
            zrzut("67_po_ponownym_wejsciu")
            ustaw_krok("kowal")
            czas_do_limitu()
            sv2 = czekaj_krok("slime2", 30) or serwer()
            kz = js(KOD["kuznia"], "Server")
            zapisz("samo_ponownie", {"przed": sv0, "po": sv, "klient": kl, "kowal_drugi": sv2, "kuznia_przed": kz0, "kuznia_po": kz})
            punkt("P17", bool(sv.get("aktywny")) and sv.get("krok") == sv0.get("krok") and set(sv.get("samo") or {}) >= {"kowal", "jajko"}
                  and (sv.get("dary") or {}).get("jajko") is True and sv.get("pety") == sv0.get("pety")
                  and sv2.get("krok") == "slime2" and str(sv2.get("samoOstatnie")) == "kowal:juz"
                  and kz.get("egzemplarze") == kz0.get("egzemplarze") and kz.get("bron") == kz0.get("bron"),
                  "krok przed %s, po ponownym wejściu %s (linijka „%s”); samo %s; dary %s; pety %s → %s; "
                  "kowal drugi raz: %s, przedmioty %s → %s" % (
                      sv0.get("krok"), sv.get("krok"), kl.get("tekst"), sv.get("samo"), sv.get("dary"), sv0.get("pety"), sv.get("pety"),
                      sv2.get("samoOstatnie"), len(kz0.get("egzemplarze") or []), len(kz.get("egzemplarze") or [])))
            # P18 profil „pominiety” (SKIP z wersji 1365): poradnik nie wraca
            zamknij_okna("68_przed_pominietym")
            luau(PK + 'P:SetAttribute("OstatniaOdmowa", nil) return "ok"', "Server")
            js(KOD["proby_serwer"] % "pomin", "Server")
            time.sleep(1.0)
            js(KOD["proby_serwer"] % "ponownie", "Server")
            # serwer czeka na wczytanie profilu (w próbie bez atrybutu wczytania: SG.czekaj_s = 6 s), więc do 20 s
            czekaj(lambda: js(KOD["atrybuty_poradnika"], "Client").get("odmowa"), 20, 0.5)
            sv2, at2 = serwer(), js(KOD["atrybuty_poradnika"], "Client")
            zapisz("pominiety_1365", {"serwer": sv2, "atrybuty": at2})
            # profil „pominiety” ma też koniec = true — logika odmawia już na „ukonczony”
            punkt("P18", not sv2.get("aktywny") and at2.get("odmowa") in ("ukonczony", "pominiety") and not sv2.get("trwa")
                  and (sv2.get("profil") or {}).get("pominiety") is True,
                  "profil „pominiety” (SKIP z 1365) → po ponownym wejściu: aktywny %s, odmowa %s, PoradnikTrwa %s"
                  % (sv2.get("aktywny"), at2.get("odmowa"), sv2.get("trwa")))

        def test_dawne():
            """P20: gracz, który przerwał poradnik v2 na kroku, którego w v3 nie ma, wraca do najbliższego kroku v3."""
            wyn = []
            for stary, nowy in (("mag", "jajko"), ("ulepszenie", "slime2"), ("karczmarz", "koniec")):
                zamknij_okna("70_przed_dawnym")
                pr = js(KOD["profil_dawny"] % stary, "Server")
                js(KOD["proby_serwer"] % "ponownie", "Server")
                time.sleep(1.0)
                sv = czekaj(lambda: (lambda w: w if w.get("aktywny") else None)(serwer()), 40) or serwer()
                kl = czekaj(lambda: (lambda w: w if w.get("krok") == nowy else None)(klient()), 15) or klient()
                zrzut("71_dawny_" + stary)
                wyn.append((stary, sv.get("krok"), kl.get("tekst"), pr.get("ok")))
            zapisz("dawne", wyn)
            punkt("P20", [w[1] for w in wyn] == ["jajko", "slime2", "koniec"] and all(w[3] for w in wyn),
                  "krok z zapisu v2 → krok v3: %s" % ", ".join("%s → %s („%s”)" % w[:3] for w in wyn))

        stan = call("get_studio_state")["text"]
        if "Current Studio Mode: Edit" not in stan:
            sys.exit("Studio nie jest w trybie Edit — nie zaczynam (może to czyjś Play)")
        if urz:
            log("telefon:", luau(('local svc = game:GetService("StudioDeviceSimulatorService") svc:SetDeviceAsync("%s") task.wait(0.3) '
                                  'svc:SetOrientationAsync(Enum.ScreenOrientation.LandscapeLeft) task.wait(0.4) '
                                  'return tostring(svc:GetDeviceAsync()) .. " " .. tostring(workspace.CurrentCamera.ViewportSize)') % urz, "Edit"))
        log("PoradnikWProbie:", luau(PK + 'if not P then return "brak kontenera" end '
                                         'game:GetService("ChangeHistoryService"):SetWaypoint("Poradnik: przed próbą") '
                                         'P:SetAttribute("PoradnikWProbie", true) P:SetAttribute("ZrzutyBezNaWierzchu", true) return "ok"', "Edit"))
        log("Play:", call("start_stop_play", {"is_start": True})["text"][:80])
        try:
            try:
                czekaj(lambda: "true" == luau('local p = game:GetService("Players").LocalPlayer return tostring(p ~= nil and p.Character ~= nil)', "Client"), 60)
                poz0 = poz()  # miejsce startu (przed wyborem klasy — poradnik jeszcze nie przenosi)
                log("dziennik scenki króla:", luau(KOD["etapy_log"], "Client"), "· oś czasu:", luau(KOD["os_czasu"], "Client"))
                nazwa = luau('return game:GetService("Players"):GetPlayers()[1].Name', "Server").strip('"')
                maski.extend([nazwa, luau('return tostring(game:GetService("Players"):GetPlayers()[1].UserId)', "Server").strip('"')])
                # wybór klasy i rasy jak gracz (Enter), w razie czego zdalne zdarzenia
                for _ in range(12):
                    w = js(KOD["wybor_stan"], "Client")
                    if w.get("klasa") and w.get("rasa") and not w.get("ekran"):
                        break
                    klawisz("Return")
                    time.sleep(1.2)
                w = js(KOD["wybor_stan"], "Client")
                if not (w.get("klasa") and w.get("rasa")) or w.get("ekran"):
                    luau(KOD["wybor"], "Client")
                    time.sleep(1.0)
                    luau(KOD["zamknij_wybor"], "Client")
                luau(KOD["ukryj"], "Client")
                if urz:
                    zmierz_dotyk()
                # P01 start i P01b: przeniesienie ok. 16 st przed króla, a potem kot sam podchodzi
                sv = czekaj(lambda: (lambda w: w if w.get("aktywny") else None)(serwer()), 60, 0.2)
                zl_start = sv.get("zloto") if sv else None
                sk_krol, pz_krol = czekaj_skok("krol", 25)
                zrzut("01_przed_krolem")
                kl = klient()
                kr = js(KOD["krol"], "Client") or {}
                wsk = js(KOD["wskazowki"], "Client")
                zapisz("start", {"serwer": sv, "klient": kl, "wskazowki": wsk})
                punkt("P01", bool(sv and str(sv.get("zgodnosc", "")).startswith("OK") and sv.get("krok") in ("krol", "slime") and sv.get("trwa")
                                  and (kl.get("pasek") or kl.get("kino")) and kl.get("tekst") == "TALK TO THE KING"
                                  and kl.get("numer") == "STEP 1/%d" % WIDOCZNE and not wsk.get("widoczne")),
                      "logika %s, krok %s, linijka „%s” %s, wskazówki gry widoczne: %s" % (
                          sv and sv.get("zgodnosc"), sv and sv.get("krok"), kl.get("tekst"), kl.get("numer"), wsk.get("widoczne")))
                m = kr.get("miejsce") or [1047, 0.5, -706]
                if isinstance(m, dict):
                    m = [m.get("X", 0), m.get("Y", 0), m.get("Z", 0)]
                # gracz nic nie robi: po auto_s kot podchodzi sam i scenka rusza
                ruszyla = czekaj(lambda: luau(KOD["etapy_czytaj"], "Client").strip('"') or None, 14, 0.25)
                sam = luau(KOD["atrybut_klienta"] % "KlientPodszedl", "Client").strip('"')
                zapisz("krol_przeniesienie", {"start": poz0, "skok": sk_krol, "po": pz_krol, "krol": m, "podszedl": sam, "etap": ruszyla})
                daleko = odl(poz0, m) > 25
                punkt("P01b", (sk_krol == "krol:ok" if daleko else not sk_krol.endswith(":ok")) and bool(ruszyla),
                      "start %.0f st od króla; przeniesienie %s; po nim %.1f st od króla; scenka ruszyła bez ruchu gracza: %s (kot podszedł: %s)"
                      % (odl(poz0, m), sk_krol or "brak", odl(pz_krol, m), ruszyla, sam))
                luau(KOD["dziennik_zycia"], "Client")
                luau(KOD["diag_kamery"], "Client")  # dziennik zmian kamery (kto trzyma Scriptable: ekrany w tej chwili)
                # P02 król: krótka scenka — klucz, brama i koniec
                etapy, t0 = [], time.time()
                while time.time() - t0 < 60:
                    e = luau(KOD["etap"], "Client").strip('"')
                    if e != "nil" and (not etapy or etapy[-1] != e):
                        etapy.append(e)
                        if e == "rzut":
                            zrzut_raz("03_krol_klucz", 0.6)
                        if e == "otwarcie":
                            zrzut_raz("04_brama_sie_otwiera", 0.5)
                    if e in ("koniec", "przerwana"):
                        break
                    time.sleep(0.1)
                # pełna lista etapów z dziennika klienta (próba mogła zacząć śledzenie w trakcie scenki)
                dz = [x for x in luau(KOD["etapy_czytaj"], "Client").strip('"').split(">") if x and x != "nil"]
                if dz:
                    etapy = dz
                # P03a bieg do slime'a — rusza zaraz po scence, więc najpierw bieg, potem reszta pytań
                b1 = bieg("slime", "05_bieg_do_slime", 30, 4)
                zrzut("06_slime_po_biegu")
                sv, pl = serwer(), js(KOD["przelot_lasu"], "Server")
                zapisz("przelot_lasu", pl)
                punkt("P02", etapy[-1:] == ["koniec"] and not {"kotka", "pozegnanie", "przelot"} & set(etapy) and sv.get("otwarta")
                      and sv.get("krok") == "slime" and pl.get("widzial") is True,
                      "etapy scenki: %s; brama otwarta %s; krok %s; przelot nad Lasem oznaczony jako obejrzany: %s" % (
                          " → ".join(etapy), sv.get("otwarta"), sv.get("krok"), pl.get("widzial")))
                # P02b dar Rybek na kroki poradnika (D-292), raz — po rozmowie z królem
                ryb = czekaj(lambda: (lambda w: w if (w.get("zloto") or 0) - (zl_start or 0) >= RYBKI else None)(serwer()), 10) or serwer()
                wysk = czekaj(lambda: "rybki" in luau(KOD["os_czytaj"], "Client"), 8, 0.3)
                punkt("P02b", (ryb.get("zloto") or 0) - (zl_start or 0) == RYBKI and (ryb.get("dary") or {}).get("rybki") is True and bool(wysk),
                      "Rybki %s → %s (dar %d), dary %s, wyskok %s" % (zl_start, ryb.get("zloto"), RYBKI, ryb.get("dary"), bool(wysk)))
                st1 = js(KOD["sterowanie"], "Client")
                punkt("P03a", bool(b1) and b1[0] == "cel" and st1.get("blokada") is False and st1.get("e") is True and st1.get("kamera") == "Custom",
                      "bieg do slime'a: %s; po biegu: %s" % (opis_biegu(b1), st1))
                if do_kroku == "krol":
                    raise Dosc()
                # P03 slime
                ob = klient()
                zapisz("slime_blisko", ob)
                wygrana, proby = walka("07_slime", "slime", ("kowal",))
                nag = czekaj(lambda: (lambda w: w if w.get("nagroda") else None)(klient()), 12, 0.2)
                if nag:
                    time.sleep(0.4)
                    zrzut("08_nagroda_6_skladnikow")
                # P03b (Karol 17.12.2026): migająca żółta obwódka na slime'ie zamiast strzałki
                punkt("P03b", ob.get("podpis") == "obrys" and "Widoki" in str(ob.get("obrys")) and not ob.get("znacznik"),
                      "znak %s, obwódka na %s" % (ob.get("podpis"), ob.get("obrys")))
                sv = serwer()
                przebieg1 = luau(KOD["przebieg_walki"], "Server").strip('"').split(":")
                punkt("P03", wygrana and bool(nag) and sv.get("krok") == "kowal",
                      "walki (jak ruszyła, sekundy, karta, krok po): %s; wyskok nagrody %s; krok %s" % (proby, bool(nag), sv.get("krok")))
                if do_kroku == "slime":
                    raise Dosc()
                # P04a bieg do kowala (z --w gracz trzyma W przez cały bieg)
                if trzyma_w:
                    call("user_keyboard_input", {"datamodel_type": "Client", "actions": [{"action": "keyDown", "key_code": "W"}]})
                b2 = bieg("kowal", "09_bieg_do_kowala", 45, 4)
                if trzyma_w:
                    time.sleep(0.4)
                    call("user_keyboard_input", {"datamodel_type": "Client", "actions": [{"action": "keyUp", "key_code": "W"}]})
                    time.sleep(0.8)
                    st2 = js(KOD["sterowanie"], "Client")
                    punkt("P24", (st2.get("v") or 0) < 1 and st2.get("blokada") is False,
                          "W trzymane przez cały bieg i puszczone: prędkość kota %.1f, blokada %s" % (st2.get("v") or 0, st2.get("blokada")))
                kl, pz = klient(), poz()
                c = kl.get("cel") or [1044.5, 3.7, -727.7]
                st2 = js(KOD["sterowanie"], "Client")
                zrzut("10_kowal_po_biegu")
                punkt("P04a", bool(b2) and b2[0] == "cel" and odl(pz, c) < 11 and st2.get("blokada") is False and st2.get("e") is True,
                      "bieg do kowala: %s; %.1f st od E; po biegu: %s" % (opis_biegu(b2), odl(pz, c), st2))
                zloto0 = serwer().get("zloto")
                jak = otworz("OknoKuzni", "kuznia")
                if not jak:
                    luau(KOD["hud"] % "Forge", "Client")
                    jak = "HUD"
                time.sleep(0.8)
                slad, k = idz_za_strzalka("kowal", 120, {"TAP SLIME GOO": "11_kuznia_strzalka_skladnik",
                                                         "PRESS FORGE!": "12_kuznia_strzalka_forge"})
                sv = serwer()
                kz = czekaj(lambda: (lambda w: w if w.get("pierwsza") and w.get("bron") else None)(js(KOD["kuznia"], "Server")), 20) or {}
                # P04b blokada poradnika: wydatek spoza kroku (zaklęcie) odrzucony, dymek odmowy u gracza
                ob = js(KOD["wydatek_obcy"], "Server")
                dym_o = czekaj(lambda: (lambda w: w if w.get("odmowa") else None)(klient()), 4, 0.2)
                if dym_o:
                    zrzut_raz("12c_dymek_odmowy", 0.2)
                zamkniete = zamknij_okna("13_kuznia_zamknij", 40)
                zapisz("kowal", {"slad": slad, "serwer": sv, "kuznia": kz, "okno": jak})
                zapisz("blokada", {"wydatek": ob, "klient": dym_o})
                # P05a bieg z powrotem do Lasu
                b3 = bieg("slime2", "14_bieg_powrot", 45, 4)
                zrzut("15_slime2_po_biegu")
                # wyskok WEAPON EQUIPPED! dopiero po zamknięciu okna kuźni (2.01: wchodził na okno); oba wpisy powstają
                # w tej samej chwili, a kolejność w dzienniku bywa odwrotna — stąd zapas 0,3 s
                os_cz = js(KOD["os_czytaj"], "Client")
                okno_z = max([z[0] for z in os_cz if z[1] == "okno OknoKuzni zamkniete"] or [9e9])
                rada_b = any(z[1] == "OstatniWyskok pierwsza_bron" and z[0] >= okno_z - 0.3 for z in os_cz)
                punkt("P04", k == "slime2" and (zloto0 or 0) - (sv.get("zloto") or 0) == CENY["kowal"] and bool(kz.get("bron")) and rada_b and zamkniete,
                      "okno przez %s; strzałki w oknie: %s; krok %s; Rybki przed %s, po %s (wydatek %s); pierwsza broń: %s, założona %s "
                      "(kuźnia sama: %s), wykute %s, wyskok %s; okno zamknięte %s" % (
                          jak, slad, k, zloto0, sv.get("zloto"), sv.get("wydatek"), kz.get("pierwsza"), bool(kz.get("bron")),
                          kz.get("samo"), kz.get("egzemplarze"), rada_b, zamkniete))
                punkt("P04b", ob.get("ok") is False and ob.get("powod") == "poradnik" and str(ob.get("odmowa", "")).startswith("wydatek")
                      and bool(dym_o),
                      "wydatek spoza kroku: ok %s, powód %s, atrybut %s; dymek %s" % (ob.get("ok"), ob.get("powod"), ob.get("odmowa"), bool(dym_o)))
                st3 = js(KOD["sterowanie"], "Client")
                punkt("P05a", bool(b3) and b3[0] == "cel" and st3.get("blokada") is False,
                      "bieg z powrotem do slime'a: %s; po biegu: %s" % (opis_biegu(b3), st3))
                if do_kroku == "kowal":
                    raise Dosc()
                # P05 druga walka nową bronią
                ob2 = klient()
                wygrana2, proby2 = walka("16_slime2", "slime2", ("jajko",))
                sv = serwer()
                zapisz("walki", {"pierwsza": proby, "druga": proby2, "slime2": ob2})
                punkt("P05", wygrana2 and sv.get("krok") == "jajko" and ob2.get("podpis") == "obrys",
                      "druga walka (jak ruszyła, sekundy, karta, krok po): %s; pierwsza trwała %s s, druga %s s; znak %s" % (
                          proby2, proby[-1][1] if proby else "?", proby2[-1][1] if proby2 else "?", ob2.get("podpis")))
                # P25: nowa broń ma być widoczna — druga walka krótsza i w mniejszej liczbie tur niż pierwsza
                przebieg2 = luau(KOD["przebieg_walki"], "Server").strip('"').split(":")
                zapisz("przebiegi", [przebieg1, przebieg2])
                punkt("P25", przebieg1[0] == "slime" and przebieg2[0] == "slime2" and len(przebieg1) == len(przebieg2) == 3
                      and float(przebieg2[1]) < float(przebieg1[1]) and int(przebieg2[2]) < int(przebieg1[2]),
                      "przebiegi wybrane przez serwer (krok, sekundy, tury): %s, potem %s" % (przebieg1, przebieg2))
                if do_kroku == "slime2":
                    raise Dosc()
                # P08 jajko
                b4 = bieg("jajko", "17_bieg_do_jajka", 45, 3)
                kl, pz = klient(), poz()
                c = kl.get("cel") or [1127.3, 1.1, -680]
                zrzut("18_jajko_po_biegu")
                punkt("P08a", bool(b4) and b4[0] == "cel" and odl(pz, c) < 11, "bieg do jajka: %s; %.1f st od jajka" % (opis_biegu(b4), odl(pz, c)))
                sv0 = serwer()
                jak = None
                for _ in range(3):
                    klawisz("E")
                    jak = czekaj(lambda: "E" if (serwer().get("pety") or 0) > (sv0.get("pety") or 0)
                                 or js(KOD["kamera"], "Client").get("typ") != "Custom" else None, 4, 0.3)
                    if jak:
                        break
                if not jak:
                    jak = "haczyk " + luau(KOD["jajko_e"], "Client")
                time.sleep(1.5)
                sc = klient()
                zrzut("19_jajko_peka")
                # P26: w czasie pękania jajka króla nie ma w kadrze (2.01: zasłaniał pół ekranu)
                punkt("P26", sc.get("krol") is True and sc.get("krolWidac") is False, "pękanie jajka: król jest %s, widać go %s" % (
                    sc.get("krol"), sc.get("krolWidac")))
                for _ in range(8):
                    klawisz("Space")
                    time.sleep(0.6)
                czekaj(lambda: js(KOD["kamera"], "Client").get("typ") == "Custom", 40, 0.5)
                sv = czekaj(lambda: (lambda w: w if w.get("krok") == "zagroda" else None)(serwer()), 10, 0.4) or serwer()
                punkt("P08", sv.get("krok") == "zagroda" and (sv.get("pety") or 0) > (sv0.get("pety") or 0)
                      and 0 <= CENY["jajko"] - (sv0.get("zloto") or 0) + (sv.get("zloto") or 0) <= 3,  # pet w zagrodzie już zarabia
                      "jajko przez %s; pety %s → %s; krok %s; Rybki przed %s, po %s"
                      % (jak, sv0.get("pety"), sv.get("pety"), sv.get("krok"), sv0.get("zloto"), sv.get("zloto")))
                if do_kroku == "jajko":
                    raise Dosc()
                # P09 zagroda (Karol 17.12.2026: „pokaż, jak się zakłada, i tyle… ruch muszką”): strzałka na PETS, w oknie
                # petów kursor przeciąga peta na EQUIPPED, krok idzie dalej sam
                time.sleep(1.0)
                zrzut("20_zagroda_start")
                t_pl = time.time()
                slad, pokaz0, pokaz_max = [], None, 0.0
                pet_przed, pet_po = luau(KOD["pet_gracza"], "Server").strip('"'), None
                while time.time() - t_pl < 60:
                    kl = klient()
                    pk = kl.get("pokaz") or {}
                    if kl.get("krok") == "drzewko" or krok_serwera() == "drzewko":
                        break
                    if pk.get("kursor"):
                        pokaz0 = pokaz0 or pk
                        pokaz_max = max(pokaz_max, pk.get("czas") or 0)
                        zrzut_raz("22_okno_petow_kursor_chwyt", 0.0)
                        if (pk.get("czas") or 0) > 1.1:
                            zrzut_raz("23_okno_petow_kursor_przeciaga", 0.0)
                        # Paweł 22.12.2026: pet nie jest założony i krok czeka, aż gracz go założy
                        if (pk.get("czas") or 0) > 3 and pet_po is None and not bez_zakladania:
                            m = js(KOD["peta_i_slot"], "Client")
                            (x0, y0), (x1, y1) = m["pet"], m["slot"]
                            ruch = [na(x0, y0), {"action": "mouseButtonDown", "mouse_button": "left"}]
                            for i in range(1, 6):
                                ruch.append(na(x0 + (x1 - x0) * i / 5, y0 + (y1 - y0) * i / 5))
                            call("user_mouse_input", {"datamodel_type": "Client", "actions": ruch + [
                                {"action": "wait", "wait_time_ms": 100}, {"action": "mouseButtonUp", "mouse_button": "left"}]})
                            time.sleep(0.5)
                            pet_po = luau(KOD["pet_gracza"], "Server").strip('"')
                            zrzut_raz("24_pet_zalozony", 0.0)
                    elif kl.get("oknoTekst") == "OPEN PETS" and kl.get("oknoSrodek"):
                        if not slad or slad[-1] != "OPEN PETS":
                            slad.append("OPEN PETS")
                        zrzut_raz("21_strzalka_pets")
                        klik(kl["oknoSrodek"])
                        time.sleep(1.0)
                    time.sleep(0.2)
                t_pl = time.time() - t_pl
                sv = serwer()
                zapisz("zagroda", {"slad": slad, "serwer": sv, "pokaz": pokaz0, "czas_s": round(t_pl, 1)})
                if bez_zakladania:
                    pet_po = czekaj(lambda: (lambda w: w if w != "nil" else None)(luau(KOD["pet_gracza"], "Server").strip('"')), 8)
                punkt("P09b", pet_przed == "nil" and pet_po not in (None, "nil"),
                      "pet za graczem przed założeniem: %s, po %s: %s" % (
                          pet_przed, "kroku bez założenia (serwer)" if bez_zakladania else "przeciągnięciu", pet_po))
                punkt("P09", sv.get("krok") == "drzewko" and slad == ["OPEN PETS"] and bool(pokaz0)
                      and bool((pokaz0 or {}).get("podpis")) and "Pet01" in str((pokaz0 or {}).get("zDo")),
                      "strzałki: %s; kursor %s (z → do: %s), pokaz do %.1f s; krok %s po %.0f s"
                      % (slad, bool(pokaz0), (pokaz0 or {}).get("zDo"), pokaz_max, sv.get("krok"), t_pl))
                if do_kroku == "zagroda":
                    raise Dosc()
                # P10 drzewko
                gemy0 = sv.get("gemy")
                dg0 = js(KOD["drzewko_gracza"], "Server")
                zapisz("drzewko_start", {"klient": klient(), "drzewko": dg0})
                slad, k = idz_za_strzalka("drzewko", 120, {"CLOSE": "25_okno_petow_zamknij", "OPEN SKILLS": "26_drzewko_strzalka_hud",
                                                           "HOLD TO UNLOCK A SLOT": "27_drzewko_strzalka_slot",
                                                           "HOLD TO UNLOCK A SKILL": "28_drzewko_strzalka_umiejetnosc"})
                rada = czekaj_rade("29_rada_drzewko", 20, ["drzewko"])
                sv = serwer()
                dg = js(KOD["drzewko_gracza"], "Server")
                zapisz("drzewko", {"slad": slad, "serwer": sv, "drzewko": dg})
                teksty = [t for t, _ in slad]
                punkt("P10", k == "koniec" and bool(rada) and dg.get("slot") == 1 and dg.get("poziom") == 1
                      and (dg.get("wybrane") or [None])[0] == dg.get("umiejetnosc")
                      # dar przychodzi przy wejściu w krok (zwykle przed gemy0): po zakupie obu węzłów zostaje tyle co przed darem
                      and dg.get("koszt") == 35 and dg.get("gemy") in (gemy0 - dg.get("koszt"), gemy0)
                      and "HOLD TO UNLOCK A SLOT" in teksty and "HOLD TO UNLOCK A SKILL" in teksty
                      and teksty.index("HOLD TO UNLOCK A SLOT") < teksty.index("HOLD TO UNLOCK A SKILL"),
                      "klasa %s: strzałki %s; krok %s; rada %s; SKILL SLOT I %s, %s %s, slot 1 = %s; Diamenty %s → %s "
                      "(dar %s przy wejściu w krok i zakup tyle samo); węzłów %s"
                      % (dg.get("klasa"), teksty, k, bool(rada), dg.get("slot"), dg.get("umiejetnosc"), dg.get("poziom"),
                         (dg.get("wybrane") or [None])[0], gemy0, dg.get("gemy"), dg.get("koszt"), dg.get("wezlow")))
                if do_kroku == "drzewko":
                    raise Dosc()
                # P11 przelot przez miasteczko: gracz zamyka okno umiejętności, kamera jedzie ulicą
                zamknij_okna("30_drzewko_zamknij")
                czekaj(lambda: klient().get("prowadzi") == "przelot", 25, 0.15)
                ostatni, t0 = "", time.time()
                while time.time() - t0 < 30:
                    kadr = luau(KOD["atrybut_klienta"] % "KlientPrzelotKadr", "Client").strip('"')
                    if kadr not in ("nil", ostatni) and klient().get("prowadzi") == "przelot":
                        ostatni = kadr
                        time.sleep(0.8)  # podpis zmienia się w połowie drogi; kamera zwalnia przy budynku ok. 1 s później
                        zrzut("31_przelot_%s" % kadr)
                    if luau(KOD["atrybut_klienta"] % "KlientPrzelotMiasta", "Client").strip('"') != "nil":
                        break
                    time.sleep(0.1)
                # P13 pożegnanie króla i baner
                dym = czekaj(lambda: (lambda w: w if w.get("krolDymek") else None)(klient()), 15, 0.2)
                if dym:
                    time.sleep(0.5)
                    zrzut("32_pozegnanie_krola")
                ban = czekaj(lambda: (lambda w: w if w.get("baner") else None)(klient()), 15, 0.2)
                if ban:
                    time.sleep(0.5)
                    zrzut("33_tutorial_complete")
                koniec = czekaj(lambda: (lambda w: w if w.get("krok") == "gotowe" else None)(serwer()), 20)
                os_cz = js(KOD["os_czytaj"], "Client")
                kadry = [z[1].split()[-1] for z in os_cz if z[1].startswith("KlientPrzelotKadr")]
                przel = [z[1] for z in os_cz if z[1].startswith("KlientPrzelotMiasta")]
                punkt("P11", przel == ["KlientPrzelotMiasta true"] and len(kadry) == len(KADRY),
                      "przelot: %s, podpisy budynków %s z %d" % (przel, kadry, len(KADRY)))
                time.sleep(1.5)
                wsk = js(KOD["wskazowki"], "Client")
                zapisz("koniec", {"serwer": koniec, "wskazowki": wsk})
                prof = (koniec or {}).get("profil") or {}
                st5 = js(KOD["sterowanie"], "Client")
                punkt("P13", bool(koniec) and prof.get("koniec") is True and not (koniec or {}).get("trwa") and bool(dym) and bool(ban)
                      and st5.get("blokada") is False and st5.get("kamera") == "Custom" and st5.get("e") is True,
                      "dymek %s, baner %s, profil %s, PoradnikTrwa %s, wskazówki gry %s, sterowanie %s" % (
                          bool(dym), bool(ban), prof, (koniec or {}).get("trwa"), wsk, st5))
                # P13b D-330 (Karol 23.12.2026): po poradniku 0 Rybek, 0 Diamentów i żaden quest nie ma postępu ani nagrody
                q = js(KOD["questy"], "Client")
                po = serwer()
                zer = luau('return tostring(workspace.Poradnik:GetAttribute("OstatnieZerowanie"))', "Server").strip('"')
                zapisz("po_poradniku", {"questy": q, "serwer": po, "zerowanie": zer})
                zrzut("34_po_poradniku")
                punkt("P13b", po.get("zloto") == 0 and po.get("gemy") == 0 and q.get("ile", 0) > 20 and q.get("gotowe") == 0
                      and q.get("odebrane") == 0 and q.get("zPostepem") == 0,
                      "Rybki %s, Diamenty %s (%s); questów %s, do odebrania %s, odebranych %s, z postępem %s (poziom: %s)"
                      % (po.get("zloto"), po.get("gemy"), zer, q.get("ile"), q.get("gotowe"), q.get("odebrane"), q.get("zPostepem"),
                         q.get("poziomy")))
                # P19 król przy gnieździe portalu (D-292): Forest Gem ustawiony atrybutem w próbie (zapis próby, nie prawdziwy)
                kp_stan = lambda: luau(PK + 'return tostring(P:GetAttribute("KrolPortalu"))', "Client").strip('"')
                kp_dymek = ('local f = workspace:FindFirstChild("KrolPortaluLokalne") local m = f and f:FindFirstChild("KrolPortalu") '
                            'local d = m and m:FindFirstChild("KrolPortaluDymek") return tostring(d ~= nil and d.Enabled)')
                luau(GR + 'gracz:SetAttribute("GemLasu", true) return "ok"', "Server")
                kp = czekaj(lambda: kp_stan() == "czeka", 10, 0.3)
                g = (1009.5, 0.5, -728.0)
                ustaw((g[0] + 3, g[1] + 3, g[2] + 14), (g[0] + 3, g[1], g[2]))
                time.sleep(1.5)
                luau(KOD["kamera_za"], "Client")
                kp_d = czekaj(lambda: luau(kp_dymek, "Client").strip('"') == "true", 8, 0.3)
                time.sleep(0.6)
                zrzut("46_krol_przy_portalu")
                luau(GR + 'gracz:SetAttribute("TeleportOdblokowany", true) return "ok"', "Server")
                kp_g = czekaj(lambda: kp_stan() == "gotowe", 8, 0.2)
                if kp_g:
                    zrzut_raz("47_krol_portal_otwarty", 0.8)
                kp_z = czekaj(lambda: kp_stan() == "zniknal", 12, 0.3)
                punkt("P19", bool(kp) and bool(kp_d) and bool(kp_g) and bool(kp_z),
                      "król przy gnieździe: stoi %s, dymek %s, po włożeniu gemu mówi %s, znika %s" % (bool(kp), bool(kp_d), bool(kp_g), bool(kp_z)))
            except Dosc:
                pass
            if ponownie:
                test_ponownie()
            if samo:
                test_samo()
            if dawne:
                test_dawne()
        finally:
            try:  # oś czasu, ślad biegów, P22 i P23
                os_cz = js(KOD["os_czytaj"], "Client")
                slad_b = js(KOD["slad_czytaj"], "Client")
                zapisz("os_czasu", os_cz)
                with open(os.path.join(wyj, "slad_biegow.json"), "w", encoding="utf-8") as f:
                    json.dump(slad_b, f)
                wyb = [z[0] for z in os_cz if z[1] == "okno ClassSelect zamkniete"]
                t_wyb = wyb[-1] if wyb else 0.0
                with open(os.path.join(wyj, "os_czasu.txt"), "w", encoding="utf-8") as f:
                    f.write(maskuj("\n".join("%7.1f  %s" % (z[0] - t_wyb, z[1]) for z in os_cz)) + "\n")
                w1 = [z[0] - t_wyb for z in os_cz if z[1] == "okno TestWalki2Cutscenka otwarte" and z[0] > t_wyb]
                kon = [z[0] - t_wyb for z in os_cz if z[1].startswith("KlientKoniec")]
                calosc = (kon[0] + FILM_S) if kon else None
                punkt("P22", bool(w1) and w1[0] <= PIERWSZA_WALKA_MAKS_S and (calosc is None or calosc <= CALOSC_MAKS_S),
                      "od wyboru postaci: pierwsza walka po %s s (najwyżej %.0f); koniec poradnika po %s s, z filmem %s s (najwyżej %.0f)"
                      % ("%.1f" % w1[0] if w1 else "?", PIERWSZA_WALKA_MAKS_S, "%.1f" % kon[0] if kon else "—",
                         "%.1f" % calosc if calosc else "—", CALOSC_MAKS_S))
                naj = min([math.dist((w[2], w[4]), (w[5], w[7])) for w in slad_b if w[5] is not False] or [99])
                auto = sum(w[13] for w in slad_b if len(w) > 13)
                punkt("P23", bool(biegi) and all(b[0] == "cel" and b[1] != "zaslonieta" for b in biegi.values()) and naj > 2.2 and auto == 0,
                      "biegi: %s; najbliżej król–kot %.1f st; próbek śladu %d, w tym z widocznym przyciskiem AUTO %d" % (
                          "; ".join("%s: %s" % (k, opis_biegu(b)) for k, b in biegi.items()), naj, len(slad_b), auto))
            except Exception as e:  # noqa: BLE001
                log("oś czasu:", e)
            try:
                zy = js('return game:GetService("HttpService"):JSONEncode(_G.PoradnikZycie or {})', "Client")
                zapisz("zycie", zy)
                for w in zy:
                    log("  %-10s %s" % (w.get("krok"), w.get("t")))
                spadki = [(a, b) for a, b in zip(zy, zy[1:]) if b["zycie"] < a["zycie"]]
                punkt("P21", bool(zy) and not spadki, "życie bohatera nie spada w poradniku ani po nim: %s" % (spadki or "%d wpisów" % len(zy)))
            except Exception as e:  # noqa: BLE001
                log("dziennik życia:", e)
            try:
                zapisz("kamera", js('return game:GetService("HttpService"):JSONEncode(_G.PoradnikDiagKamery or {})', "Client"))
            except Exception:  # noqa: BLE001
                pass
            kons = ""
            try:
                kons = call("get_console_output")["text"] or ""
            except Exception:  # noqa: BLE001
                pass
            zle = [l for l in kons.splitlines() if ("Poradnik" in l or "KrolBramy" in l or "Prowadzenie" in l)
                   and any(x in l.lower() for x in ("error", "błąd", "stack", "nie wyszedł", "nie wszedł", "attempt to"))]
            zapisz("konsola", zle[:40])
            punkt("P14", not zle, "konsola: %d wpisów poradnika z błędem" % len(zle))
            if urz:
                punkt("P27", bool(zmierzone and zmierzone[0][:1] == ["Touch"]) and not uwagi_tel,
                      "telefon %s: dotyk %s, uwagi do ekranu: %s" % (urz, zmierzone[:1], "; ".join(uwagi_tel) or "brak"))
            log("Stop:", call("start_stop_play", {"is_start": False})["text"][:80])
            czekaj(lambda: "Current Studio Mode: Edit" in call("get_studio_state")["text"], 40, 0.5)
            try:
                luau(PK + 'if P then P:SetAttribute("PoradnikWProbie", nil) P:SetAttribute("ZrzutyBezNaWierzchu", nil) end return "ok"', "Edit")
                if urz:
                    luau('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return "ok"', "Edit")
            except Exception as e:  # noqa: BLE001
                log("sprzątanie po próbie:", e)
    bledy = [x for x in LISTA if x[1] != "OK"]
    log("WYNIK: %d/%d OK" % (len(LISTA) - len(bledy), len(LISTA)))
    sys.exit(1 if bledy else 0)


if __name__ == "__main__":
    main()
