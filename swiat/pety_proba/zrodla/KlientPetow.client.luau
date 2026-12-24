--[[
	KlientPetow — kliencka połowa „jajek i petów na próbę” (Script, RunContext = Client, w kontenerze
	Workspace/PetyProba). Niczego nie losuje i nie podaje cen (D-016): zakup i wybór peta decyduje SerwerPetow.

	Co robi (wszystko u tego gracza; obiekty w świecie tylko lokalne, w folderze PetyLokalne kontenera):
		1. (26.11.2026) Starych inkubatorów nie ma — jajka kupuje się przy nowych jajkach ze scenką Pawła
		   (src/client/JajkoKoroweClient.client.luau gra wyklucie w świecie).
		2. "wyklucie" od serwera: przy zakupie ze scenki (bezPokazu) własny pet gracza chowa się, a napis „Wykluł się: …”
		   czeka na lokalny sygnał scenki (niżej); każdy inny zakup (haczyk testowy) — sam napis od razu, bez animacji.
		3. Pet przy graczu: dla KAŻDEGO gracza z atrybutem aktywnego peta (pisze go StanGracza) lokalny model idzie
		   za nim płynnie (wygładzanie, grunt z promienia w dół, bez kolizji), chód / spoczynek / radość przy skoku.
		   Znika w walce, przelocie, chmurach, mini-grze i przy wyborze klasy: u siebie od razu (wtedy też wszystkie
		   cudze — nie wchodzą w kadr walki), a innym przez "czekaj" do serwera (atrybut gracza).
		4. Zagroda w bazarze: pety STOJĄCE w zagrodzie (lista od serwera — wybór gracza albo najrzadsze, tyle, ile miejsc
		   ma poziom zagrody; 25.11.2026) na miejscach z mapy (tyle, ile znaczników zagroda_miejsce_N — dziś 6 albo 8;
		   pety ponad liczbę znaczników dają Rybki bez modelu), lokalnie, tylko u tego gracza; napis „+N Rybek” nad
		   zagrodą, gdy serwer dopisze Rybki (tylko gdy gracz jest blisko); w oknie wiersz zagrody (miejsca, Rybki na
		   minutę, „Więcej miejsc” za Rybki, „Najrzadsze”) i przy każdym pecie „Do zagrody” / „Z zagrody”;
		   tablica „TWOJE PETY · PRÓBA” w dwóch kolumnach (jajko po jajku) z liczbą kopii (= shardy peta, D-058), okno
		   wyboru aktywnego peta „PRÓBA” (przewijane, podzielone na jajka) — otwiera je E opiekunki
		   (ReplicatedStorage.OknoMiejsca, id zagrody — pakiet swiat/miasteczko_bazar_gra) albo zapasowe E tablicy.
		5. Premia peta przy łupie: komunikat "premia" od StanGracza → krótki napis „+N Rybek od peta: …”.
	Haczyk testowy: Sygnaly/SterowanieKlienta ("stan" | "okno" | "zamknij" | "wybierz", id | "do_zagrody", id
	| "z_zagrody", id | "ulepsz" | "najrzadsze" (jak przyciski okna, 25.11.2026) | "wyklucie", pet, nowy (sam napis)
	| "pokaz", pet, Vector3 | "pokaz_graj", pet, klip (klip pokazanego peta od razu, do nagrań) | "pokaz_usun").
	Sygnał lokalny (tworzy go ten skrypt): Sygnaly/PokazWyklucia (BindableEvent) — "odsloniety" | "koniec", Vector3? —
	woła go scenka jajka w świecie przy zakupie „bez pokazu” (niżej, przy wyklucie).
]]
if not game:GetService("RunService"):IsStudio() then
	return
end

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local gracz = Players.LocalPlayer
local kontener = script.Parent
local moduly = kontener:WaitForChild("Moduly")
local D = require(moduly:WaitForChild("DanePetow"))
local L = require(moduly:WaitForChild("LogikaPetow"))
local Rig = require(moduly:WaitForChild("RigPetow"))
local Efekty = require(moduly:WaitForChild("EfektyPetow")) -- motywy efektów (15.12.2026): sowa i jelonek z lasu
local folderRigow = moduly:WaitForChild("Rigi")
local zdarzenia: RemoteEvent = kontener:WaitForChild("Zdalne"):WaitForChild("ZdarzeniaPetow")
-- @proby: haczyk testowy, w wydaniu wycięty (tools/publikacja_bc.py)
local sterowanie: BindableFunction = kontener:WaitForChild("Sygnaly"):WaitForChild("SterowanieKlienta")
-- @/proby
local ekrany = gracz:WaitForChild("PlayerGui")

local T = D.teksty
local PP = D.pet_przy_graczu
local S = D.stan_gracza
local AG = D.atrybuty_gracza
local U = D.ukrycie
local W = D.wyklucie
local CZCIONKA = Enum.Font.GothamBold
local CZCIONKA_TYTULU = Enum.Font.LuckiestGuy
-- 29.11.2026 (Karol: „UI twoje pety już może w ogóle się nie pokazywać, bo już mamy zastępstwo”): okno „YOUR PETS” i tablica
-- zagrody w świecie są schowane przełącznikami z danych (zagroda.pokaz_okno / pokaz_tablice = false); wszystko poza
-- widokiem (lista od serwera, pety w zagrodzie, premia, haczyki) działa jak dotąd; true w ustawieniach przywraca widok
local POKAZ_OKNO = D.zagroda.pokaz_okno ~= false
local POKAZ_TABLICE = D.zagroda.pokaz_tablice ~= false
-- 1.12.2026 (sesja 30.11, D-201 — propozycja; Karol: „są przemałe, w ogóle ich nie widać”): jeden mnożnik rozmiaru petów
-- w świecie (ustawienia rozmiar_w_swiecie.mnoznik) — skala rigu i odległości zależne od rozmiaru peta (odstęp za
-- graczem, unoszenie, odstępy na wybiegu); 1 = rozmiar sprzed 1.12
local ROZMIAR = if type(D.rozmiar_w_swiecie) == "table" then D.rozmiar_w_swiecie.mnoznik or 1 else 1

local function kolor(h: string): Color3
	return Color3.fromHex(h)
end

local function v3(t): Vector3
	return Vector3.new(t[1], t[2], t[3])
end

------------------------------------------------------------------ dane rigów (moduły Moduly/Rigi/*)
local daneRigow = {}
local function daneRigu(nazwa: string)
	if daneRigow[nazwa] == nil then
		local m = folderRigow:WaitForChild(nazwa, 10)
		local ok, w = false, nil
		if m and m:IsA("ModuleScript") then
			ok, w = pcall(require, m)
		end
		daneRigow[nazwa] = if ok and type(w) == "table" and w.kosci then w else false
		if not daneRigow[nazwa] then
			warn(D.prefiks .. "brak danych rigu " .. nazwa)
		end
	end
	return daneRigow[nazwa] or nil
end

local function danePeta(id: any)
	if type(id) ~= "string" or not D.rigi[id] then
		return nil
	end
	return daneRigu(D.rigi[id])
end

local function skalaPeta(id: string): number
	local p = L.pet(D, id)
	return (if p then p.skala else 1) * ROZMIAR
end

local function rzadkoscPeta(id: string)
	local p = L.pet(D, id)
	local r = p and L.rzadkosc(D, p.rzadkosc)
	local nr = 1
	for i, x in D.rzadkosci do
		if r and x.id == r.id then
			nr = i
		end
	end
	return r, nr
end

-- lokalne modele (tylko u tego gracza)
local lokalne = Instance.new("Folder")
lokalne.Name = "PetyLokalne"
lokalne.Parent = kontener

local animowane = {}

------------------------------------------------------------------ ekran: komunikaty
local gui = Instance.new("ScreenGui")
gui.Name = "PetyProba"
gui.ResetOnSpawn = false
gui.DisplayOrder = 25
gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
gui.Parent = ekrany

local pasekKom = Instance.new("TextLabel")
pasekKom.Name = "Komunikat"
pasekKom.AnchorPoint = Vector2.new(0.5, 1)
pasekKom.Position = UDim2.new(0.5, 0, 1, -150)
pasekKom.Size = UDim2.fromOffset(0, 44)
pasekKom.AutomaticSize = Enum.AutomaticSize.X
pasekKom.BackgroundColor3 = kolor("1D1916")
pasekKom.BackgroundTransparency = 0.15
pasekKom.TextColor3 = kolor("FFF6E0")
pasekKom.Font = CZCIONKA
pasekKom.TextSize = 20
pasekKom.Text = ""
pasekKom.Visible = false
pasekKom.Parent = gui
do
	local r = Instance.new("UICorner")
	r.CornerRadius = UDim.new(0.5, 0)
	r.Parent = pasekKom
	local o = Instance.new("UIStroke")
	o.Color = kolor("FFC94A")
	o.Thickness = 2
	o.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	o.Parent = pasekKom
	local w = Instance.new("UIPadding")
	w.PaddingLeft = UDim.new(0, 18)
	w.PaddingRight = UDim.new(0, 18)
	w.Parent = pasekKom
end
local numerKom, komDo = 0, 0
-- Paweł 23.12.2026: krótkie wiadomości mają jeden wygląd w całej grze (moduł CandyKomunikaty Pawła, PlayerScripts/Client);
-- bez niego zostaje dawny napis tego pakietu
local kom: () -> any
do
	local modul: any = nil
	kom = function()
		if modul == nil then
			local ps = gracz:FindFirstChild("PlayerScripts")
			local f = ps and ps:FindFirstChild("Client")
			local m = f and f:FindFirstChild("CandyKomunikaty")
			if m then
				local ok, w = pcall(require, m)
				modul = if ok and type(w) == "table" then w else false
			end
		end
		return modul or nil
	end
end

local function komunikat(tekst: string, kol: Color3?, czas: number?, rodzaj: string?)
	local kc = kom()
	if kc then
		pasekKom.Text, komDo = tekst, os.clock() + (czas or 3) -- do prób (haczyk „stan”); sam pasek zostaje schowany
		kc.pokaz(tekst, { rodzaj = rodzaj or "pet", czas = czas or 3 })
		return
	end
	numerKom += 1
	local moj = numerKom
	pasekKom.Text = tekst
	pasekKom.TextColor3 = kol or kolor("FFF6E0")
	pasekKom.Visible = true
	task.delay(czas or 3, function()
		if numerKom == moj then
			pasekKom.Visible = false
		end
	end)
end

------------------------------------------------------------------ czy coś zajmuje ekran (walka, przelot, chmury, mini-gra)
local function ekranWlaczony(nazwa: string): boolean
	local g = ekrany:FindFirstChild(nazwa)
	return g ~= nil and g:IsA("ScreenGui") and g.Enabled
end

local function ukryteLokalnie(): boolean
	local postac = gracz.Character
	local hum = postac and postac:FindFirstChildOfClass("Humanoid")
	if not hum or hum.Health <= 0 then
		return true
	end
	local hud = ekrany:FindFirstChild(U.hud)
	if (hud and hud:IsA("ScreenGui") and not hud.Enabled) or ekranWlaczony(U.ekran_walki) or ekranWlaczony(U.ekran_klasy) then
		return true
	end
	local kamera = workspace.CurrentCamera
	-- TestKameraProby (atrybut kontenera u klienta, tylko próby w Play): kamera do zrzutów nie chowa petów
	if not kamera or (kamera.CameraType ~= Enum.CameraType.Custom and kontener:GetAttribute("TestKameraProby") ~= true) then
		return true
	end
	if gracz:GetAttribute(U.atrybut_treningu) ~= nil or gracz:GetAttribute(U.atrybut_blokady) == true then
		return true
	end
	local chmury = workspace:FindFirstChild(U.chmury)
	return chmury ~= nil and chmury:GetAttribute(U.chmury_trwa) == true
end

local wyslaneCzekaj, czasCzekaj = nil, 0
local function zglosCzekaj(czeka: boolean)
	if czeka ~= wyslaneCzekaj and os.clock() - czasCzekaj >= PP.odstep_czekaj_s then
		wyslaneCzekaj = czeka
		czasCzekaj = os.clock()
		zdarzenia:FireServer("czekaj", czeka)
	end
end

------------------------------------------------------------------ efekty rzadkości (29.11.2026)
-- Zadanie Pawła: „legendarne lepsze, epickie mniejsze, pozostałe tylko niezbędne animacje ruchu” (wzór: RuchPetow
-- w tools/studio/pety_dzungli_podglad.luau i RuchPeta w tools/studio/pet_lasu_podglad.luau). Pet epicki i legendarny
-- (przy graczu i w zagrodzie) dostaje lokalnie: świecący krąg pod łapami z lampką, krążące kulki (legendarny — po
-- pochylonych orbitach, ze śladem i iskrami w górę), a co kilka sekund w spoczynku klip „popis” z modelu; w chwili
-- „uderzenia” popisu fala światła, błysk kręgu i dymek (np. „ROAR!” → „mew” u jaguara). Dane: D.efekty_rzadkosci.
-- Części efektu: Neon, zakotwiczone, bez kolizji, w folderze EfektRzadkosci modelu peta (znikają razem z petem);
-- dalej niż efekty_rzadkosci.zasieg od kamery folder wypada z miejsca (koszt na telefonie).
local ER = D.efekty_rzadkosci
local efekty = {} -- [uchwyt rigu] = efekt
local POPIS_TRWA = { radosc = true, popis = true, psota = true }

local function trwaPopis(u): boolean -- jednorazowy klip (radość, popis) jeszcze leci — marsz go nie przerywa w miejscu
	return POPIS_TRWA[u.klip] == true and not u.koniec
end

local losZ
-- „psota”: krótki gest peta bez efektów (pety niższych rzadkości), co kilka–kilkanaście sekund w spoczynku
local function krokPsoty(u, teraz: number)
	if not u.dane.klipy.psota or u.klip ~= "spoczynek" then
		return
	end
	local co = type(ER) == "table" and ER.psota_co_s or nil
	if not u.psotaOd then
		u.psotaOd = teraz + losZ(co, 12) * (0.3 + 0.7 * math.random())
	elseif teraz >= u.psotaOd then
		u.psotaOd = teraz + losZ(co, 12)
		Rig.graj(u, "psota", 1, "spoczynek")
	end
end

function losZ(przedzial, domyslnie: number): number
	if type(przedzial) ~= "table" then
		return domyslnie
	end
	return przedzial[1] + math.random() * (przedzial[2] - przedzial[1])
end

local function czescEfektu(rodzic: Instance, nazwa: string, rozmiar: Vector3, kol: Color3, ksztalt: Enum.PartType, przezr: number): Part
	local c = Instance.new("Part")
	c.Name = nazwa
	c.Shape = ksztalt
	c.Size = rozmiar
	c.Color = kol
	c.Material = Enum.Material.Neon
	c.Transparency = przezr
	c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch, c.CastShadow = true, false, false, false, false
	c.Parent = rodzic
	return c
end

local dodajDymki, krokDymkow -- komiksowe dymki popisu (ROAR!, mew) — dla petów z motywem i bez
do
local function dymekEfektu(e, tekst: string, kol: Color3, szer: number)
	local kotwica = czescEfektu(e.folder, "Dymek", Vector3.new(0.1, 0.1, 0.1), kol, Enum.PartType.Block, 1)
	local bb = Instance.new("BillboardGui")
	bb.Size = UDim2.fromScale(szer, szer / 1.3154)
	bb.LightInfluence, bb.MaxDistance, bb.Adornee = 0, 90, kotwica
	local im = Instance.new("ImageLabel")
	im.BackgroundTransparency, im.Size, im.Image = 1, UDim2.fromScale(1, 1), ER.dymek_obraz or ""
	im.Parent = bb
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency, t.TextScaled, t.Font = 1, true, CZCIONKA_TYTULU
	t.AnchorPoint, t.Position, t.Size = Vector2.new(0.5, 0.5), UDim2.fromScale(0.52, 0.43), UDim2.fromScale(0.5, 0.3)
	t.Text, t.TextColor3 = tekst, kol
	local st = Instance.new("UIStroke")
	st.Thickness, st.Color = 2, Color3.fromRGB(26, 20, 16)
	st.Parent = t
	t.Parent = bb
	local sc = Instance.new("UIScale")
	sc.Scale = 0
	sc.Parent = bb
	bb.Enabled = false
	bb.Parent = kotwica
	return { kotwica = kotwica, gui = bb, skala = sc }
end

local function pyk(f: number, a: number, b: number): number -- dymek: wyskakuje w chwili a, znika w chwili b
	if f < a or f > b then
		return 0
	end
	local w = math.min((f - a) / 0.18, 1)
	return math.min(1.25 * w, 1 + 0.25 * (1 - w)) * math.min((b - f) / 0.15, 1)
end

function dodajDymki(e)
	local wl = e.wl
	if type(wl.dymek) == "string" then
		table.insert(e.dymki, dymekEfektu(e, wl.dymek, kolor(wl.dymek_kolor or "E8452C"), 1.45 * e.H))
		if type(wl.dymek2) == "string" then
			table.insert(e.dymki, dymekEfektu(e, wl.dymek2, kolor(wl.dymek2_kolor or "2F9BE8"), 0.75 * e.H))
		end
	end
end

function krokDymkow(e, od: number, ziemia: CFrame, teraz: number)
	if #e.dymki > 0 then
		local glowa = ziemia.Position + Vector3.new(0, e.H * 1.15, 0) + ziemia.RightVector * (0.55 * e.H)
		for i, dm in e.dymki do
			local a = if i == 1 then 0.02 else 1
			local skala = pyk(od, a, a + (if i == 1 then 0.95 else 1.15))
			dm.gui.Enabled = skala > 0
			if skala > 0 then
				dm.skala.Scale = skala * (if i == 1 then 1 + 0.05 * math.sin(teraz * 16) else 1)
				dm.kotwica.CFrame = CFrame.new(glowa + Vector3.new(0, (i - 1) * -0.25 * e.H, 0))
			end
		end
	end
end
end

local function nowyEfekt(u, petId: string, unoszenie: number?)
	if type(ER) ~= "table" then
		return nil
	end
	local p = L.pet(D, petId)
	local ue = p and ER[p.rzadkosc]
	if type(ue) ~= "table" then
		return nil
	end
	local wl = (ER.pety and ER.pety[petId]) or {}
	local r = L.rzadkosc(D, p.rzadkosc)
	local kol = kolor(wl.kolor or (r and r.kolor) or "FFFFFF")
	local H = (u.dane.wysokosc or 2.4) * u.skala
	-- pet z własnym motywem (EfektyPetow): tu zostaje tylko rytm popisów, obraz robi moduł
	local motyw = Efekty.nowy(wl.motyw, u, H)
	if motyw then
		local m = { u = u, H = H, ue = ue, wl = wl, motyw = motyw, orbity = {}, dymki = {}, widoczny = true, unoszenie = unoszenie or 0, uderzenie = -math.huge,
			bylUderz = false, nastepny = os.clock() + losZ(ue.popis_co_s, 10) * 0.5 }
		m.folder = motyw.folder
		dodajDymki(m)
		efekty[u] = m
		return m
	end
	local folder = Instance.new("Folder")
	folder.Name = "EfektRzadkosci"
	folder.Parent = u.model
	local e = { u = u, H = H, ue = ue, wl = wl, kol = kol, folder = folder, unoszenie = unoszenie or 0,
		faza = math.random() * 10, orbity = {}, dymki = {}, nastepny = os.clock() + losZ(ue.popis_co_s, 10) * 0.5,
		uderzenie = -math.huge, bylUderz = false, widoczny = true,
		legendarny = p.rzadkosc == "legendarny" or p.rzadkosc == "unikat" } -- unikat: D-332
	local d = ue.krag * H
	e.krag = czescEfektu(folder, "Krag", Vector3.new(0.05, d, d), kol, Enum.PartType.Cylinder, ue.krag_przezr)
	e.fala = czescEfektu(folder, "Fala", Vector3.new(0.04, 0.2, 0.2), kol:Lerp(Color3.new(1, 1, 1), 0.4), Enum.PartType.Cylinder, 1)
	if type(ue.swiatlo) == "table" then
		local l = Instance.new("PointLight")
		l.Color, l.Range, l.Brightness, l.Shadows = kol, ue.swiatlo[1], ue.swiatlo[2], false
		l.Parent = e.krag
		e.swiatlo, e.moc = l, ue.swiatlo[2]
	end
	if (ue.iskry or 0) > 0 then
		local isk = Instance.new("ParticleEmitter")
		isk.Rate, isk.Lifetime, isk.Speed = ue.iskry, NumberRange.new(1.2, 2), NumberRange.new(0.5 * H, 1.1 * H)
		isk.EmissionDirection, isk.SpreadAngle = Enum.NormalId.Right, Vector2.new(14, 14) -- oś walca = w górę
		isk.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.04 * H), NumberSequenceKeypoint.new(0.3, 0.12 * H), NumberSequenceKeypoint.new(1, 0) })
		isk.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.2), NumberSequenceKeypoint.new(1, 1) })
		isk.Color, isk.LightEmission = ColorSequence.new(Color3.fromRGB(255, 232, 150), kol), 1
		isk.Parent = e.krag
	end
	for i = 1, ue.orbity or 0 do
		local o = czescEfektu(folder, "Orbita", Vector3.one * ue.orbita_rozmiar * H, kol:Lerp(Color3.new(1, 1, 1), 0.35), Enum.PartType.Ball, 0)
		if ue.slad then
			local s = Instance.new("ParticleEmitter")
			s.Rate, s.Lifetime, s.Speed, s.LockedToPart = 12, NumberRange.new(0.4, 0.7), NumberRange.new(0, 0.1), false
			s.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, ue.orbita_rozmiar * H * 0.9), NumberSequenceKeypoint.new(1, 0) })
			s.Color, s.LightEmission = ColorSequence.new(kol), 1
			s.Parent = o
		end
		table.insert(e.orbity, o)
	end
	dodajDymki(e)
	efekty[u] = e
	return e
end

local function krokEfektu(e, teraz: number)
	local u = e.u
	local h, s = u.dane.hrp, u.skala
	local ziemia = u.korzen.CFrame * CFrame.new(-h[1] * s, -h[2] * s - e.unoszenie, -h[3] * s)
	local kamera = workspace.CurrentCamera
	local widac = kamera == nil or (kamera.CFrame.Position - ziemia.Position).Magnitude < (ER.zasieg or 110)
	if e.motyw then
		e.widoczny = widac
		Efekty.pokaz(e.motyw, widac)
	elseif widac ~= e.widoczny then
		e.widoczny = widac
		e.folder.Parent = if widac then u.model else nil
	end
	-- popis w spoczynku co kilka sekund (w marszu nie); uderzenie popisu = fala, błysk i dymki
	if u.klip == "spoczynek" and teraz >= e.nastepny and u.dane.klipy.popis then
		Rig.graj(u, "popis", 1, "spoczynek")
		e.nastepny = teraz + losZ(e.ue.popis_co_s, 10)
		e.bylUderz = false
	end
	if u.klip == "popis" and not e.bylUderz then
		local dl = Rig.dlugosc(u.dane, "popis")
		if dl > 0 and u.t / dl >= (e.wl.uderzenie or 0.5) then
			e.bylUderz = true
			e.uderzenie = teraz
		end
	end
	if e.motyw then
		local przed = nil
		if u.klip == "popis" and not e.bylUderz then
			przed = math.max((e.wl.uderzenie or 0.5) * Rig.dlugosc(u.dane, "popis") - u.t, 0)
		end
		Efekty.krok(e.motyw, { teraz = teraz, ziemia = ziemia, od = teraz - e.uderzenie, przed = przed, chod = u.klip == "chod" })
		if widac then
			krokDymkow(e, teraz - e.uderzenie, ziemia, teraz)
		end
		return
	end
	if not widac then
		return
	end
	local t = teraz + e.faza
	local H, ue = e.H, e.ue
	local od = teraz - e.uderzenie
	local blysk = math.exp(-((od - 0.08) / 0.2) ^ 2)
	local plaski = CFrame.Angles(0, 0, math.pi / 2)
	local srodek = ziemia.Position
	e.krag.CFrame = CFrame.new(srodek + Vector3.new(0, 0.03, 0)) * plaski
	e.krag.Transparency = math.clamp(ue.krag_przezr + 0.06 * math.sin(t * 2.6) - 0.35 * blysk, 0, 1)
	local fala = math.clamp(od / 1.2, 0, 1)
	if fala > 0 and fala < 1 then
		local d = H * (0.4 + (ue.fala - 0.4) * fala)
		e.fala.Size = Vector3.new(0.04, d, d)
		e.fala.CFrame = CFrame.new(srodek + Vector3.new(0, 0.05, 0)) * plaski
		e.fala.Transparency = 0.35 + 0.65 * fala
	elseif e.fala.Transparency < 1 then
		e.fala.Transparency = 1
	end
	if e.swiatlo then
		e.swiatlo.Brightness = e.moc * (0.8 + 0.25 * math.sin(t * 2.2) + 1.2 * blysk)
	end
	local n = #e.orbity
	for i, o in e.orbity do
		local kat = t * ue.orbita_v * 2 * math.pi + (i - 1) * 2 * math.pi / n
		local R = ue.orbita_promien * H
		local pochyl = math.rad(ue.orbita_pochylenie or 0)
		local lok = CFrame.Angles(0, (i - 1) * 2 * math.pi / n, 0) * CFrame.Angles(pochyl, 0, 0)
			* CFrame.new(math.sin(kat) * R, 0.06 * H * math.sin(t * 2.2 + i), math.cos(kat) * R)
		o.CFrame = CFrame.new(srodek + Vector3.new(0, ue.orbita_wys * H + 0.3 * H * blysk, 0)) * lok
	end
	krokDymkow(e, od, ziemia, teraz)
end

------------------------------------------------------------------ pet przy graczu (dla każdego gracza, lokalnie)
local towarzysze = {}
local wylegaSie = false
local poWykluciu: CFrame? = nil -- skąd lokalny pet rusza za graczem po wykluciu
local promien = RaycastParams.new()
promien.FilterType = Enum.RaycastFilterType.Exclude
promien.IgnoreWater = false

local function ziemia(punkt: Vector3): number?
	local r = workspace:Raycast(punkt + Vector3.new(0, 6, 0), Vector3.new(0, -24, 0), promien)
	return r and r.Position.Y
end

local function kat(a: number, b: number, t: number): number
	local d = (b - a + math.pi) % (2 * math.pi) - math.pi
	return a + d * t
end

-- 29.11.2026 (Paweł: „kiedy mamy np. dwa pety, tylko jeden za nami chodzi”; agent Pawła — zmiana w tym pliku na
-- polecenie Pawła): okno Pets ma dwa sloty, a stan gracza zna jednego aktywnego peta, więc pet ze slotu 2 nie miał
-- modelu. Serwer okna (src/server/OknoPetow.server.luau) pisze go w atrybucie gracza PetAktywny2; tutaj idzie za
-- graczem po drugiej stronie (lustrzane w_bok). To tylko obraz: premii, zapisu ani zagrody nie zmienia (pytanie 103).
-- W bloku do … end, żeby nie dokładać zmiennych lokalnych skryptu (limit lokalnych).
-- Karol 22.12 (THIRD PET z drzewka): pet z miejsca 3 (atrybut PetAktywny3) idzie środkiem, za tamtymi dwoma.
local usunTowarzysza, aktualizujTowarzyszy
do
	local ATRYBUT_DRUGIEGO, ATRYBUT_TRZECIEGO = "PetAktywny2", "PetAktywny3"
	local TYL_TRZECIEGO = 1.7 -- ile razy dalej za graczem niż dwa pierwsze
	local drudzy = {} -- pet ze slotu 2 okna Pets (towarzysze = slot 1, jak dotąd)
	local trzeci = {} -- pet z miejsca 3

	local function usun(tablica, p: Player)
		local t = tablica[p]
		if t then
			animowane[t.u] = nil
			efekty[t.u] = nil
			t.model:Destroy()
			tablica[p] = nil
		end
	end

	function usunTowarzysza(p: Player)
		usun(towarzysze, p)
		usun(drudzy, p)
		usun(trzeci, p)
	end

	-- jeden pet jednego gracza: bok = po której stronie idzie, tyl = ile razy PP.w_tyl za graczem; mozna = false chowa go
	-- (walka, scenka, za daleko)
	local function krokTowarzysza(tablica, p: Player, petId: any, bok: number, tyl: number, hrp: any, hum: any, mozna: boolean,
		dt: number)
		local dane = if mozna then danePeta(petId) else nil
		local t = tablica[p]
		if t and (dane == nil or t.pet ~= petId) then
			usun(tablica, p)
			t = nil
		end
		if dane == nil then
			return
		end
		local cf = hrp.CFrame
		local cel = (cf * CFrame.new(bok * ROZMIAR, 0, tyl * PP.w_tyl * ROZMIAR)).Position
		local y = ziemia(cel) or (hrp.Position.Y - hum.HipHeight - hrp.Size.Y / 2)
		cel = Vector3.new(cel.X, y + (PP.unoszenie[petId] or 0) * ROZMIAR, cel.Z)
		if not t then
			local model, u = Rig.zbuduj(dane, skalaPeta(petId), "Pet " .. petId)
			model.Parent = lokalne
			animowane[u] = true
			Rig.graj(u, "spoczynek")
			pcall(nowyEfekt, u, petId, (PP.unoszenie[petId] or 0) * ROZMIAR) -- efekt rzadkości nie może zatrzymać peta
			local start = cel
			if tablica == towarzysze and p == gracz and poWykluciu then
				start = poWykluciu.Position
				poWykluciu = nil
			end
			local lv = cf.LookVector
			t = { pet = petId, model = model, u = u, pos = start, yaw = math.atan2(-lv.X, -lv.Z), wPowietrzu = false }
			tablica[p] = t
		end
		if (t.pos - cel).Magnitude > PP.skok_powyzej then
			t.pos = cel
		end
		local nowa = t.pos:Lerp(cel, 1 - math.exp(-PP.wygladzanie * dt))
		local ruch = nowa - t.pos
		local predkosc = Vector3.new(ruch.X, 0, ruch.Z).Magnitude / math.max(dt, 1e-3)
		t.pos = nowa
		local lv = cf.LookVector
		local docelowy = if predkosc > PP.ruch_od then math.atan2(-ruch.X, -ruch.Z) else math.atan2(-lv.X, -lv.Z)
		t.yaw = kat(t.yaw, docelowy, 1 - math.exp(-10 * dt))
		Rig.ustaw(t.u, CFrame.new(t.pos) * CFrame.Angles(0, t.yaw, 0))
		local wPowietrzu = hum.FloorMaterial == Enum.Material.Air
		if wPowietrzu and not t.wPowietrzu and hum:GetState() == Enum.HumanoidStateType.Jumping then
			Rig.graj(t.u, "radosc", 1, "spoczynek")
		end
		t.wPowietrzu = wPowietrzu
		local chce = if predkosc > PP.ruch_od then "chod" else "spoczynek"
		local leci = trwaPopis(t.u) and (t.u.klip == "radosc" or chce == "spoczynek")
		if not leci and t.u.klip ~= chce then
			Rig.graj(t.u, chce)
		end
	end

	function aktualizujTowarzyszy(dt: number, ukryte: boolean)
		local wyklucz = { lokalne }
		for _, p in Players:GetPlayers() do
			if p.Character then
				table.insert(wyklucz, p.Character)
			end
		end
		promien.FilterDescendantsInstances = wyklucz
		local kamera = workspace.CurrentCamera
		local obecni = {}
		for _, p in Players:GetPlayers() do
			obecni[p] = true
			local petId = p:GetAttribute(S.atrybut_aktywnego)
			local drugiId = p:GetAttribute(ATRYBUT_DRUGIEGO)
			local trzeciId = p:GetAttribute(ATRYBUT_TRZECIEGO)
			local postac = p.Character
			local hrp = postac and postac:FindFirstChild("HumanoidRootPart")
			local hum = postac and postac:FindFirstChildOfClass("Humanoid")
			local mozna = hrp ~= nil and hum ~= nil and hum.Health > 0 and p:GetAttribute(AG.czeka) ~= true
				and not ukryte and not (p == gracz and wylegaSie)
				and (kamera == nil or (kamera.CFrame.Position - hrp.Position).Magnitude < PP.promien_widocznosci)
			krokTowarzysza(towarzysze, p, petId, PP.w_bok, 1, hrp, hum, mozna, dt)
			-- dalsze tylko obok pierwszego i tylko inne pety (atrybuty pisze serwer okna — bywają chwilę nieaktualne)
			local jestPierwszy = danePeta(petId) ~= nil
			krokTowarzysza(drudzy, p, if jestPierwszy and drugiId ~= petId then drugiId else nil,
				-PP.w_bok, 1, hrp, hum, mozna, dt)
			krokTowarzysza(trzeci, p, if jestPierwszy and trzeciId ~= petId and trzeciId ~= drugiId then trzeciId else nil,
				0, TYL_TRZECIEGO, hrp, hum, mozna, dt)
		end
		for _, tablica in { towarzysze, drudzy, trzeci } do
			for p in tablica do
				if not obecni[p] then
					usun(tablica, p)
				end
			end
		end
	end
end

------------------------------------------------------------------ wyklucie
-- napis „Hatched: …” z premią peta (przy zakupie ze scenki — po odsłonięciu peta, inaczej od razu)
local function napisWyklucia(info)
	local r = rzadkoscPeta(info.pet)
	local kol = if r then kolor(r.kolor) else Color3.new(1, 1, 1)
	local p = L.pet(D, info.pet)
	komunikat(string.format("%s: %s (%s) — %s", if info.nowy then T.wyklul else T.kopia,
		p and p.nazwa or info.pet, r and r.nazwa or "", p and L.opisSkilla(D, p) or ""), kol, 4)
	local b = info.blizniak -- Karol 22.12 (TWIN YOLK): darmowy drugi pet — osobny napis chwilę później
	if type(b) == "table" and type(b.pet) == "string" then
		task.delay(2.4, function()
			local rb, pb = rzadkoscPeta(b.pet), L.pet(D, b.pet)
			komunikat(string.format("%s %s (%s)", T.blizniak, pb and pb.nazwa or b.pet, rb and rb.nazwa or ""),
				if rb then kolor(rb.kolor) else Color3.new(1, 1, 1), 4)
		end)
	end
end

-- Zakup ze scenki jajka w świecie (info.bezPokazu, 26.11.2026; scenka: src/client/JajkoKoroweClient.client.luau):
-- własny pet gracza schowany na czas scenki, napis „Hatched…” czeka na odsłonięcie
-- peta w scence. Scenka woła lokalny sygnał Sygnaly/PokazWyklucia: "odsloniety" (napis) i "koniec", Vector3 jaja
-- (pet rusza za graczem od jaja). Bez sygnału po BEZ_POKAZU_MAX_S — napis i pet same (scenka się nie udała).
local BEZ_POKAZU_MAX_S = 45
local czekajacy: any = nil -- { info, napis } zakupu bez pokazu

local function koniecBezPokazu(c: any, skad: any)
	if czekajacy ~= c then
		return
	end
	czekajacy = nil
	if not c.napis then
		napisWyklucia(c.info)
	end
	poWykluciu = if typeof(skad) == "Vector3" then CFrame.new(skad) else nil
	wylegaSie = false
end

local pokazWyklucia = Instance.new("BindableEvent") -- tylko u tego klienta
pokazWyklucia.Name = "PokazWyklucia"
pokazWyklucia.Parent = kontener:WaitForChild("Sygnaly")
pokazWyklucia.Event:Connect(function(co: any, skad: any)
	local c = czekajacy
	if not c then
		return
	end
	if co == "odsloniety" and not c.napis then
		c.napis = true
		napisWyklucia(c.info)
	elseif co == "koniec" then
		koniecBezPokazu(c, skad)
	end
end)

local function wyklucie(info: any)
	if type(info) ~= "table" or type(info.pet) ~= "string" or wylegaSie then
		return
	end
	wylegaSie = true
	if info.bezPokazu == true then
		local c = { info = info, napis = false }
		czekajacy = c
		task.delay(BEZ_POKAZU_MAX_S, function()
			koniecBezPokazu(c, nil)
		end)
		return
	end
	-- bez scenki (haczyk testowy): animacji inkubatora już nie ma — sam napis, pet od razu przy graczu
	napisWyklucia(info)
	poWykluciu = nil
	wylegaSie = false
end

------------------------------------------------------------------ zagroda: pety na miejscach, tablica, okno „PRÓBA”
local wierszeZagrody = nil -- ostatnia lista od serwera ({ wiersze, aktywny } albo { brak, tekst })
local petyZagrody = {} -- id → { model, u, nastepna }
local bliskoZagrody = false
local czasListy = 0

local function prosOListe()
	if os.clock() - czasListy > 0.6 then
		czasListy = os.clock()
		zdarzenia:FireServer("lista")
	end
end

local function odleglZagrody(): number
	local postac = gracz.Character
	local hrp = postac and postac:FindFirstChild("HumanoidRootPart")
	if not hrp then
		return math.huge
	end
	local e = D.polozenia.zagroda_e
	return Vector3.new(hrp.Position.X - e[1], 0, hrp.Position.Z - e[3]).Magnitude
end

local function usunPetyZagrody()
	for id, z in petyZagrody do
		animowane[z.u] = nil
		efekty[z.u] = nil
		z.model:Destroy()
		petyZagrody[id] = nil
	end
end

-- pety stojące w zagrodzie (od serwera: lista.zagroda.stoja); starszy serwer bez zagrody — wszystkie poza aktywnym
local function stojaWZagrodzie(): { [string]: boolean }?
	local z = wierszeZagrody and wierszeZagrody.zagroda
	if type(z) ~= "table" or type(z.stoja) ~= "table" then
		return nil
	end
	local w = {}
	for _, id in z.stoja do
		w[id] = true
	end
	return w
end

-- WYBIEG (26.11.2026, uwaga Pawła do raportu z nocy: „fajnie by było, jakby chodziły luzem po tej zagrodzie, a nie były
-- przyklejone do stanowisk”; propozycja): pety zagrody spacerują po prostokącie wybiegu (D.polozenia.wybieg — obrys
-- miejsc petów z mapy z marginesami), przystają, a co któryś raz odpoczywają dłużej tam, gdzie stoją (Paweł 26.11:
-- „legowiska znikają, tempo okej” — legowisk na mapie już nie ma, więc pet nie wraca na „swoje” miejsce). To tylko
-- obraz u gracza: o tym, kto stoi w zagrodzie i ile daje Rybek, decyduje serwer jak dotąd. Bez ustawień wybiegu
-- (starsze dane) albo z wlaczony = false pety stoją na miejscach z mapy. Jedna tabela zamiast wielu zmiennych (limit
-- lokalnych).
local Wybieg = { ust = D.zagroda.wybieg, obszar = D.polozenia.wybieg, czasBledu = -math.huge }
Wybieg.czynny = type(Wybieg.ust) == "table" and Wybieg.ust.wlaczony == true and type(Wybieg.obszar) == "table"

function Wybieg.los(p: any): number
	return p[1] + math.random() * (p[2] - p[1])
end

-- punkt wybiegu z ułamków połowy boków (a — w bok, b — ku bramce; |a|, |b| ≤ 1 = w prostokącie)
function Wybieg.punkt(a: number, b: number): Vector3
	local o = Wybieg.obszar
	local s, ox, oz = o.srodek, o.os_x, o.os_z
	return Vector3.new(s[1] + ox[1] * a * o.pol_x + oz[1] * b * o.pol_z, s[2], s[3] + ox[3] * a * o.pol_x + oz[3] * b * o.pol_z)
end

function Wybieg.poziomo(a: Vector3, b: Vector3): number
	local dx, dz = a.X - b.X, a.Z - b.Z
	return math.sqrt(dx * dx + dz * dz)
end

-- wolny punkt wybiegu: nie bliżej niż odstep od innych petów i ich celów; nil, gdy się nie udało (pet postoi dalej)
function Wybieg.wolnyCel(kto: any): Vector3?
	local ust = Wybieg.ust
	for _ = 1, ust.prob do
		local p = Wybieg.punkt(math.random() * 2 - 1, math.random() * 2 - 1)
		local wolny = true
		for _, inny in petyZagrody do
			if inny ~= kto then
				local odstep = ust.odstep * ROZMIAR -- większe pety potrzebują więcej miejsca (1.12.2026)
				if Wybieg.poziomo(inny.pos, p) < odstep or (inny.cel and Wybieg.poziomo(inny.cel, p) < odstep) then
					wolny = false
					break
				end
			end
		end
		if wolny then
			return p
		end
	end
	return nil
end

-- jeden krok spaceru wszystkich petów zagrody (co klatkę): marsz do celu, postój, nowy cel, mijanie innych petów
function Wybieg.krok(dt: number, t: number)
	local ust = Wybieg.ust
	for _, z in petyZagrody do
		local chce = "spoczynek"
		local raduje = trwaPopis(z.u)
		if z.cel then
			local dx, dz = z.cel.X - z.pos.X, z.cel.Z - z.pos.Z
			local d = math.sqrt(dx * dx + dz * dz)
			local krok = z.predkosc * dt
			if d <= krok or d < 0.05 then
				-- na miejscu: postój
				z.pos = Vector3.new(z.cel.X, z.pos.Y, z.cel.Z)
				z.postoj = t + Wybieg.los(ust.postoj_s)
				z.cel = nil
			else
				local kx, kz = dx / d, dz / d
				local blokada = false
				for _, inny in petyZagrody do
					if inny ~= z then
						local rx, rz = inny.pos.X - z.pos.X, inny.pos.Z - z.pos.Z
						local mij = ust.mijanie * ROZMIAR
						if rx * rx + rz * rz < mij * mij and rx * kx + rz * kz > 0 then
							blokada = true
							break
						end
					end
				end
				if blokada then
					-- inny pet na drodze: krótki postój i nowy cel
					z.cel = nil
					z.postoj = t + Wybieg.los(ust.mijanie_s)
				else
					local x, zz = z.pos.X + kx * krok, z.pos.Z + kz * krok
					local yCel = ziemia(Vector3.new(x, z.dom.Y, zz)) or z.dom.Y
					z.pos = Vector3.new(x, z.pos.Y + (yCel - z.pos.Y) * (1 - math.exp(-12 * dt)), zz)
					z.yaw = kat(z.yaw, math.atan2(-kx, -kz), 1 - math.exp(-8 * dt))
					chce = "chod"
				end
			end
		elseif t >= z.postoj and not raduje then
			-- co któryś raz pet odpoczywa dłużej tam, gdzie stoi (legowisk nie ma), inaczej losuje wolny punkt wybiegu
			if math.random() < ust.drzemka_szansa then
				z.drzemka = true
				z.postoj = t + Wybieg.los(ust.drzemka_s)
			else
				z.drzemka = false
				local cel = Wybieg.wolnyCel(z)
				if cel then
					z.cel = cel
				else
					z.postoj = t + Wybieg.los(ust.mijanie_s)
				end
			end
		end
		Rig.ustaw(z.u, CFrame.new(z.pos.X, z.pos.Y + z.unoszenie, z.pos.Z) * CFrame.Angles(0, z.yaw, 0))
		if not raduje and z.u.klip ~= chce then
			if chce == "chod" then
				Rig.graj(z.u, "chod", ust.tempo_chodu)
			else
				Rig.graj(z.u, "spoczynek")
			end
		end
	end
end

-- do próby w Play (haczyk "stan"): pety zagrody w układzie wybiegu (a, b — ułamki połowy boków), czy idą, klip
-- i położenie korzenia modelu (czy model naprawdę jest tam, gdzie liczy go spacer)
function Wybieg.pozycje()
	local w = {}
	for id, z in petyZagrody do
		local a, b = 0, 0
		if Wybieg.czynny then
			local o = Wybieg.obszar
			local dx, dz = z.pos.X - o.srodek[1], z.pos.Z - o.srodek[3]
			a = (dx * o.os_x[1] + dz * o.os_x[3]) / o.pol_x
			b = (dx * o.os_z[1] + dz * o.os_z[3]) / o.pol_z
		end
		local k = z.u.korzen.Position
		table.insert(w, { id = id, x = z.pos.X, y = z.pos.Y, z = z.pos.Z, a = a, b = b, idzie = z.cel ~= nil, klip = z.u.klip,
			kx = k.X, ky = k.Y, kz = k.Z, domx = z.dom.X, domz = z.dom.Z })
	end
	return w
end

local function ustawPetyZagrody()
	-- wybieg: pet, który już chodzi po zagrodzie, po odświeżeniu listy zostaje tam, gdzie był (bez skoku na miejsce startu)
	local poprzednie = {}
	for id, z in petyZagrody do
		poprzednie[id] = { pos = z.pos, yaw = z.yaw }
	end
	usunPetyZagrody()
	if not bliskoZagrody or not wierszeZagrody or not wierszeZagrody.wiersze then
		return
	end
	local miejsca = D.polozenia.miejsca_petow -- tyle miejsc, ile znaczników zagroda_miejsce_N na mapie (6 albo 8)
	-- Karol 19.12 (zadanie: D-306 — VIP): serwer daje graczowi z karnetem VIP o jedno miejsce więcej niż znaczników na
	-- mapie (dziś 5) — dodatkowy pet startuje ze środka wybiegu i dalej spaceruje jak reszta
	local zg = wierszeZagrody.zagroda
	local miejscSerwera = if type(zg) == "table" and type(zg.miejsc) == "number" then zg.miejsc else 0
	local wb = D.polozenia.wybieg
	if miejscSerwera > #miejsca and type(wb) == "table" and type(wb.srodek) == "table" then
		miejsca = table.clone(miejsca)
		for _ = #miejsca + 1, math.min(miejscSerwera, #miejsca + 3) do
			table.insert(miejsca, wb.srodek)
		end
	end
	local e = v3(D.polozenia.zagroda_e)
	-- na miejscach pety, które STOJĄ w zagrodzie (dają Rybki), w kolejności od serwera; bez listy — najrzadsze
	local stoja = stojaWZagrodzie()
	local kolejka = {}
	if stoja then
		local z = wierszeZagrody.zagroda
		for _, id in z.stoja do
			for _, w in wierszeZagrody.wiersze do
				if w.pet == id then
					table.insert(kolejka, w)
				end
			end
		end
	else
		for _, w in wierszeZagrody.wiersze do
			if not w.aktywny then
				table.insert(kolejka, w)
			end
		end
		local nrRz = {}
		for _, w in kolejka do
			local _r, nr = rzadkoscPeta(w.pet)
			nrRz[w.pet] = nr
		end
		table.sort(kolejka, function(a, b)
			return nrRz[a.pet] > nrRz[b.pet]
		end)
	end
	-- 11.12.2026 (próba zagrody, punkt Z11: dwa pety w jednym punkcie): po odświeżeniu listy kolejność miejsc się zmienia,
	-- a pet, który jeszcze nie ruszył, stoi dokładnie na swoim dawnym miejscu — nowy pet dostawał to samo miejsce. Nowy
	-- pet staje teraz na znaczniku najdalszym od petów, które zostają tam, gdzie były (przy remisie: na swoim po kolei).
	local zajete = {}
	if Wybieg.czynny then
		local n = 0
		for _, w in kolejka do
			if n < #miejsca then
				n += 1
				if poprzednie[w.pet] then
					table.insert(zajete, poprzednie[w.pet].pos)
				end
			end
		end
	end
	local function wolneMiejsce(nr: number): Vector3
		local naj, najD = v3(miejsca[nr]), -1
		for k = 0, #miejsca - 1 do
			local kandydat = v3(miejsca[(nr - 1 + k) % #miejsca + 1])
			local d = math.huge
			for _, q in zajete do
				d = math.min(d, Wybieg.poziomo(kandydat, q))
			end
			if d > najD then
				naj, najD = kandydat, d
			end
		end
		return naj
	end
	local i = 0
	for _, w in kolejka do
		if i < #miejsca then
			i += 1
			local dane = danePeta(w.pet)
			if dane then
				local m, u = Rig.zbuduj(dane, skalaPeta(w.pet), "Zagroda " .. w.pet)
				m.Parent = lokalne
				local nowyNaWybiegu = Wybieg.czynny and poprzednie[w.pet] == nil
				local poz = if nowyNaWybiegu then wolneMiejsce(i) else v3(miejsca[i])
				if nowyNaWybiegu then
					table.insert(zajete, poz)
				end
				local y = ziemia(poz) or poz.Y
				local do_e = Vector3.new(e.X - poz.X, 0, e.Z - poz.Z)
				local yaw = if do_e.Magnitude > 0.01 then math.atan2(-do_e.Unit.X, -do_e.Unit.Z) else 0
				local dom = Vector3.new(poz.X, y, poz.Z)
				local unoszenie = if Wybieg.czynny then (PP.unoszenie[w.pet] or 0) * ROZMIAR else 0
				local stary = if Wybieg.czynny then poprzednie[w.pet] else nil
				local pos = if stary then stary.pos else dom
				if stary then
					yaw = stary.yaw
				end
				Rig.ustaw(u, CFrame.new(pos.X, pos.Y + unoszenie, pos.Z) * CFrame.Angles(0, yaw, 0))
				animowane[u] = true
				Rig.graj(u, "spoczynek")
				u.t = math.random() * 2
				pcall(nowyEfekt, u, w.pet, unoszenie)
				local b = Instance.new("BillboardGui")
				b.Name = "Imie"
				b.Adornee = u.korzen
				b.LightInfluence = 0
				b.MaxDistance = 45
				b.Size = UDim2.fromOffset(150, 34)
				b.StudsOffsetWorldSpace = Vector3.new(0, (dane.wysokosc or 2) * skalaPeta(w.pet) + 0.6, 0)
				b.Parent = m
				local t = Instance.new("TextLabel")
				t.BackgroundTransparency = 1
				t.Size = UDim2.fromScale(1, 1)
				t.Font = CZCIONKA
				t.TextScaled = true
				t.TextColor3 = kolor(w.kolor)
				t.TextStrokeTransparency = 0.2
				t.Text = string.format("%s ×%d", w.nazwa, w.kopie)
				t.Parent = b
				petyZagrody[w.pet] = { model = m, u = u, nastepna = os.clock() + 4 + math.random() * 6, pos = pos, yaw = yaw,
					dom = dom, cel = nil, drzemka = false, unoszenie = unoszenie,
					postoj = os.clock() + (if Wybieg.czynny then Wybieg.los(Wybieg.ust.start_s) else 0),
					predkosc = if Wybieg.czynny then Wybieg.los(Wybieg.ust.predkosc) else 0 }
			end
		end
	end
end

-- napis „+N Rybek” nad zagrodą, gdy serwer dopisze Rybki za pety w zagrodzie (tylko gdy gracz jest blisko)
local kotwicaPlus: BasePart? = nil
local plusow, ostatniPlus = 0, nil -- do próby w Play (haczyk "stan")
local function plusZagrody(ile: any)
	if type(ile) ~= "number" or ile < 1 then
		return
	end
	plusow += 1
	ostatniPlus = ile
	if not bliskoZagrody then
		return
	end
	if not kotwicaPlus then
		local srodek = Vector3.new(0, 0, 0)
		local miejsca = D.polozenia.miejsca_petow
		for _, m in miejsca do
			srodek += v3(m)
		end
		srodek = if #miejsca > 0 then srodek / #miejsca else v3(D.polozenia.zagroda_e)
		local k = Instance.new("Part")
		k.Name = "PlusZagrody"
		k.Anchored = true
		k.CanCollide = false
		k.CanQuery = false
		k.CanTouch = false
		k.Transparency = 1
		k.Size = Vector3.new(0.2, 0.2, 0.2)
		k.Position = srodek + Vector3.new(0, 4.5, 0)
		k.Parent = lokalne
		kotwicaPlus = k
	end
	local napis = Instance.new("BillboardGui")
	napis.Name = "Plus"
	napis.Adornee = kotwicaPlus
	napis.LightInfluence = 0
	napis.MaxDistance = D.zagroda.zasieg_pokazu
	napis.Size = UDim2.fromOffset(170, 40)
	napis.StudsOffsetWorldSpace = Vector3.new(0, 0, 0)
	napis.Parent = lokalne
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency = 1
	t.Size = UDim2.fromScale(1, 1)
	t.Font = CZCIONKA_TYTULU
	t.TextScaled = true
	t.TextColor3 = kolor("FFD54A")
	t.TextStrokeTransparency = 0.2
	-- odmiana (26.11): 1 Rybka, 2–4 / 22–24… Rybki, reszta Rybek
	t.Text = string.format(L.forma({ T.plus_1, T.plus_2_4, T.plus }, ile), ile)
	t.Parent = napis
	local czas = D.zagroda.plus_s
	TweenService:Create(napis, TweenInfo.new(czas, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
		{ StudsOffsetWorldSpace = Vector3.new(0, 2.5, 0) }):Play()
	TweenService:Create(t, TweenInfo.new(czas, Enum.EasingStyle.Quad, Enum.EasingDirection.In),
		{ TextTransparency = 1, TextStrokeTransparency = 1 }):Play()
	task.delay(czas + 0.1, function()
		napis:Destroy()
	end)
end

-- tablica przy zagrodzie: SurfaceGui u tego gracza na części Zagroda/Tablica — kolumna na każde jajko
local tablicaGui: SurfaceGui? = nil
local tablicaKolumny = {} -- id jajka → Frame z wierszami
local function przygotujTablice()
	if not POKAZ_TABLICE then
		return
	end
	local z = kontener:WaitForChild("Zagroda", 20)
	local czesc = z and z:WaitForChild("Tablica", 20)
	if not czesc or not czesc:IsA("BasePart") then
		return
	end
	local s = Instance.new("SurfaceGui")
	s.Name = "PetyProbaTablica"
	s.Adornee = czesc
	s.Face = Enum.NormalId.Front
	s.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	s.PixelsPerStud = 60
	s.LightInfluence = 0
	s.ResetOnSpawn = false
	s.Parent = ekrany
	local tlo = Instance.new("Frame")
	tlo.Size = UDim2.fromScale(1, 1)
	tlo.BackgroundColor3 = kolor("2B2118")
	tlo.Parent = s
	local naglowek = Instance.new("TextLabel")
	naglowek.BackgroundTransparency = 1
	naglowek.Size = UDim2.new(1, 0, 0.2, 0)
	naglowek.Font = CZCIONKA_TYTULU
	naglowek.TextScaled = true
	naglowek.TextColor3 = kolor("FFC94A")
	naglowek.Text = D.zagroda.napis_tablicy .. "  ·  " .. D.zagroda.napis_proby
	naglowek.Parent = tlo
	local n = #D.jajka
	for i, j in D.jajka do
		local kol = Instance.new("Frame")
		kol.Name = "Kolumna_" .. j.id
		kol.BackgroundTransparency = 1
		kol.Position = UDim2.new(0.03 + (i - 1) * 0.95 / n, 0, 0.21, 0)
		kol.Size = UDim2.new(0.95 / n - 0.02, 0, 0.77, 0)
		kol.Parent = tlo
		local tytulKol = Instance.new("TextLabel")
		tytulKol.Name = "Tytul"
		tytulKol.BackgroundTransparency = 1
		tytulKol.Size = UDim2.new(1, 0, 0.14, 0)
		tytulKol.Font = CZCIONKA_TYTULU
		tytulKol.TextScaled = true
		tytulKol.TextXAlignment = Enum.TextXAlignment.Left
		tytulKol.TextColor3 = kolor(j.kolor)
		tytulKol.Text = j.tytul
		tytulKol.Parent = kol
		local lista = Instance.new("Frame")
		lista.Name = "Lista"
		lista.BackgroundTransparency = 1
		lista.Position = UDim2.new(0, 0, 0.16, 0)
		lista.Size = UDim2.new(1, 0, 0.84, 0)
		lista.Parent = kol
		local ul = Instance.new("UIListLayout")
		ul.Padding = UDim.new(0.02, 0)
		ul.Parent = lista
		tablicaKolumny[j.id] = lista
	end
	tablicaGui = s
end

local function rysujTablice()
	if not tablicaGui then
		return
	end
	for _, lista in tablicaKolumny do
		for _, d in lista:GetChildren() do
			if d:IsA("TextLabel") then
				d:Destroy()
			end
		end
	end
	local function wiersz(lista: Frame?, tekst: string, k: Color3)
		if not lista then
			return
		end
		local t = Instance.new("TextLabel")
		t.BackgroundTransparency = 1
		t.Size = UDim2.new(1, 0, 0.18, 0)
		t.Font = CZCIONKA
		t.TextScaled = true
		t.TextXAlignment = Enum.TextXAlignment.Left
		t.TextColor3 = k
		t.Text = tekst
		t.Parent = lista
	end
	local pierwsza = tablicaKolumny[D.jajka[1].id]
	if not wierszeZagrody or wierszeZagrody.brak then
		wiersz(pierwsza, if wierszeZagrody then wierszeZagrody.tekst else "…", kolor("FFF6E0"))
		return
	end
	if #wierszeZagrody.wiersze == 0 then
		wiersz(pierwsza, T.brak_petow, kolor("FFF6E0"))
		return
	end
	local ile = {}
	for _, w in wierszeZagrody.wiersze do
		ile[w.jajko] = (ile[w.jajko] or 0) + 1
		wiersz(tablicaKolumny[w.jajko], string.format("%s%s ×%d · %s", if w.aktywny then "► " else "", w.nazwa, w.kopie,
			w.krotko or w.skill), kolor(w.kolor))
	end
	for _, j in D.jajka do
		if not ile[j.id] then
			wiersz(tablicaKolumny[j.id], T.brak_z_jajka, kolor("BFB6A8"))
		end
	end
end

-- okno wyboru aktywnego peta (tymczasowe — docelowe okno Pets w HUD robi Paweł)
local okno = Instance.new("ScreenGui")
okno.Name = "PetyProbaOkno"
okno.ResetOnSpawn = false
okno.DisplayOrder = 30
okno.Enabled = false
okno.Parent = ekrany
local ramka = Instance.new("Frame")
ramka.Name = "Ramka"
ramka.AnchorPoint = Vector2.new(0.5, 0.5)
ramka.Position = UDim2.fromScale(0.5, 0.5)
ramka.Size = UDim2.fromScale(0.9, 0.78)
ramka.BackgroundColor3 = kolor("2B2118")
ramka.Parent = okno
do
	local og = Instance.new("UISizeConstraint")
	og.MaxSize = Vector2.new(600, 540)
	og.Parent = ramka
	local r = Instance.new("UICorner")
	r.CornerRadius = UDim.new(0, 14)
	r.Parent = ramka
	local o = Instance.new("UIStroke")
	o.Color = kolor("FFC94A")
	o.Thickness = 3
	o.Parent = ramka
end
local tytul = Instance.new("TextLabel")
tytul.BackgroundTransparency = 1
tytul.Position = UDim2.new(0, 16, 0, 8)
tytul.Size = UDim2.new(1, -150, 0, 44)
tytul.Font = CZCIONKA_TYTULU
tytul.TextScaled = true
tytul.TextXAlignment = Enum.TextXAlignment.Left
tytul.TextColor3 = kolor("FFC94A")
tytul.Text = D.zagroda.napis_tablicy
tytul.Parent = ramka
local znakProby = Instance.new("TextLabel")
znakProby.AnchorPoint = Vector2.new(1, 0)
znakProby.Position = UDim2.new(1, -64, 0, 14)
znakProby.Size = UDim2.fromOffset(86, 30)
znakProby.BackgroundColor3 = kolor("C7302B")
znakProby.Font = CZCIONKA
znakProby.TextScaled = true
znakProby.TextColor3 = kolor("FFFFFF")
znakProby.Text = D.zagroda.napis_proby
znakProby.Parent = ramka
local zamknij = Instance.new("TextButton")
zamknij.Name = "Zamknij"
zamknij.AnchorPoint = Vector2.new(1, 0)
zamknij.Position = UDim2.new(1, -10, 0, 8)
zamknij.Size = UDim2.fromOffset(44, 44)
zamknij.BackgroundTransparency = 1
zamknij.Font = CZCIONKA
zamknij.TextSize = 30
zamknij.TextColor3 = kolor("FFC94A")
zamknij.Text = "×"
zamknij.Parent = ramka
local przewijane = Instance.new("ScrollingFrame") -- dziesięć petów z dwóch jajek nie mieści się — przewijane
przewijane.Name = "Lista"
przewijane.Position = UDim2.new(0, 12, 0, 60)
przewijane.Size = UDim2.new(1, -24, 1, -128)
przewijane.BackgroundTransparency = 1
przewijane.ScrollBarThickness = 8
przewijane.AutomaticCanvasSize = Enum.AutomaticSize.Y
przewijane.CanvasSize = UDim2.new()
przewijane.Parent = ramka
local ulOkna = Instance.new("UIListLayout")
ulOkna.Padding = UDim.new(0, 8)
ulOkna.SortOrder = Enum.SortOrder.LayoutOrder
ulOkna.Parent = przewijane
local odstawBtn = Instance.new("TextButton")
odstawBtn.Name = "Odstaw"
odstawBtn.AnchorPoint = Vector2.new(0.5, 1)
odstawBtn.Position = UDim2.new(0.5, 0, 1, -12)
odstawBtn.Size = UDim2.new(0.5, 0, 0, 48)
odstawBtn.BackgroundColor3 = kolor("5E3A22")
odstawBtn.Font = CZCIONKA
odstawBtn.TextScaled = true
odstawBtn.TextColor3 = kolor("FFF6E0")
odstawBtn.Text = T.odstaw
odstawBtn.Parent = ramka
do
	local r = Instance.new("UICorner")
	r.CornerRadius = UDim.new(0, 10)
	r.Parent = odstawBtn
end

local function rysujOkno()
	for _, d in przewijane:GetChildren() do
		if d:IsA("Frame") or d:IsA("TextLabel") then
			d:Destroy()
		end
	end
	if not wierszeZagrody or wierszeZagrody.brak or #wierszeZagrody.wiersze == 0 then
		local t = Instance.new("TextLabel")
		t.BackgroundTransparency = 1
		t.Size = UDim2.new(1, 0, 0, 60)
		t.Font = CZCIONKA
		t.TextScaled = true
		t.TextColor3 = kolor("FFF6E0")
		t.Text = if wierszeZagrody and wierszeZagrody.brak then wierszeZagrody.tekst else T.brak_petow
		t.Parent = przewijane
		odstawBtn.Visible = false
		return
	end
	odstawBtn.Visible = wierszeZagrody.aktywny ~= nil
	local kolejnosc = 0
	local ostatnieJajko = nil
	-- wiersz zagrody (25.11.2026): ile miejsc zajętych, Rybki na minutę, więcej miejsc za Rybki, „Najrzadsze”
	local z = wierszeZagrody.zagroda
	local stoja = stojaWZagrodzie() or {}
	if type(z) == "table" then
		kolejnosc += 1
		local f = Instance.new("Frame")
		f.Name = "Zagroda"
		f.LayoutOrder = kolejnosc
		f.Size = UDim2.new(1, -10, 0, 92)
		f.BackgroundColor3 = kolor("2F4A2A")
		f.Parent = przewijane
		local r = Instance.new("UICorner")
		r.CornerRadius = UDim.new(0, 10)
		r.Parent = f
		local t = Instance.new("TextLabel")
		t.Name = "Stan"
		t.BackgroundTransparency = 1
		t.Position = UDim2.new(0, 12, 0, 4)
		t.Size = UDim2.new(1, -24, 0, 36)
		t.Font = CZCIONKA_TYTULU
		t.TextScaled = true
		t.TextXAlignment = Enum.TextXAlignment.Left
		t.TextColor3 = kolor("FFD54A")
		t.Text = string.format(T.zagroda_stan, #z.stoja, z.miejsc, if #z.stoja > 0 then z.opis else T.przychod_pusta)
		t.Parent = f
		local ulepsz = Instance.new("TextButton")
		ulepsz.Name = "Ulepsz"
		ulepsz.AnchorPoint = Vector2.new(1, 1)
		ulepsz.Position = UDim2.new(1, -10, 1, -6)
		ulepsz.Size = UDim2.new(0.56, 0, 0, 42)
		ulepsz.BackgroundColor3 = if z.cena then kolor("C98A1E") else kolor("5E5244")
		ulepsz.AutoButtonColor = z.cena ~= nil
		ulepsz.Font = CZCIONKA
		ulepsz.TextScaled = true
		ulepsz.TextColor3 = kolor("FFFFFF")
		ulepsz.Text = if z.cena then string.format(T.ulepsz, L.miejscaZagrody(D, z.poziom + 1), L.ileRybek(D, z.cena, "b"))
			else string.format(T.ulepsz_max, z.miejsc)
		ulepsz.Parent = f
		local ru = Instance.new("UICorner")
		ru.CornerRadius = UDim.new(0, 10)
		ru.Parent = ulepsz
		if z.cena then
			ulepsz.Activated:Connect(function()
				zdarzenia:FireServer("ulepsz_zagrode")
			end)
		end
		if z.reczny then
			local auto = Instance.new("TextButton")
			auto.Name = "Najrzadsze"
			auto.AnchorPoint = Vector2.new(0, 1)
			auto.Position = UDim2.new(0, 12, 1, -6)
			auto.Size = UDim2.new(0.34, 0, 0, 42)
			auto.BackgroundColor3 = kolor("5E3A22")
			auto.Font = CZCIONKA
			auto.TextScaled = true
			auto.TextColor3 = kolor("FFF6E0")
			auto.Text = T.najrzadsze
			auto.Parent = f
			local ra = Instance.new("UICorner")
			ra.CornerRadius = UDim.new(0, 10)
			ra.Parent = auto
			auto.Activated:Connect(function()
				zdarzenia:FireServer("zagroda_auto")
			end)
		end
	end
	for _, w in wierszeZagrody.wiersze do
		if w.jajko ~= ostatnieJajko then -- nagłówek jajka (lista jest w kolejności katalogu: jajko po jajku)
			ostatnieJajko = w.jajko
			local j = L.jajko(D, w.jajko)
			kolejnosc += 1
			local h = Instance.new("TextLabel")
			h.Name = "Naglowek_" .. tostring(w.jajko)
			h.LayoutOrder = kolejnosc
			h.BackgroundTransparency = 1
			h.Size = UDim2.new(1, -10, 0, 30)
			h.Font = CZCIONKA_TYTULU
			h.TextScaled = true
			h.TextXAlignment = Enum.TextXAlignment.Left
			h.TextColor3 = if j then kolor(j.kolor) else kolor("FFC94A")
			h.Text = if j then j.tytul else tostring(w.jajko)
			h.Parent = przewijane
		end
		kolejnosc += 1
		local f = Instance.new("Frame")
		f.Name = "Wiersz_" .. w.pet
		f.LayoutOrder = kolejnosc
		f.Size = UDim2.new(1, -10, 0, 64)
		f.BackgroundColor3 = kolor("3A2D21")
		f.Parent = przewijane
		local r = Instance.new("UICorner")
		r.CornerRadius = UDim.new(0, 10)
		r.Parent = f
		local pasek = Instance.new("Frame")
		pasek.Size = UDim2.new(0, 10, 1, 0)
		pasek.BackgroundColor3 = kolor(w.kolor)
		pasek.BorderSizePixel = 0
		pasek.Parent = f
		local nazwa = Instance.new("TextLabel")
		nazwa.BackgroundTransparency = 1
		nazwa.Position = UDim2.new(0, 20, 0, 4)
		nazwa.Size = UDim2.new(0.58, -20, 0, 30)
		nazwa.Font = CZCIONKA_TYTULU
		nazwa.TextScaled = true
		nazwa.TextXAlignment = Enum.TextXAlignment.Left
		nazwa.TextColor3 = kolor(w.kolor)
		nazwa.Text = string.format("%s  ×%d", w.nazwa, w.kopie)
			.. (if stoja[w.pet] then "  ·  " .. string.format(T.w_zagrodzie, L.opisPrzychodu(D, L.stawka(D, w.pet))) else "")
		nazwa.Parent = f
		local opis = Instance.new("TextLabel")
		opis.BackgroundTransparency = 1
		opis.Position = UDim2.new(0, 20, 0, 35)
		opis.Size = UDim2.new(0.58, -20, 0, 22)
		opis.Font = CZCIONKA
		opis.TextScaled = true
		opis.TextXAlignment = Enum.TextXAlignment.Left
		opis.TextColor3 = kolor("FFF6E0")
		opis.Text = w.rzadkosc .. "  ·  " .. w.skill
		opis.Parent = f
		if w.aktywny then
			local t = Instance.new("TextLabel")
			t.AnchorPoint = Vector2.new(1, 0.5)
			t.Position = UDim2.new(1, -10, 0.5, 0)
			t.Size = UDim2.new(0.34, 0, 0, 40)
			t.BackgroundTransparency = 1
			t.Font = CZCIONKA
			t.TextScaled = true
			t.TextColor3 = kolor("9CFF8A")
			t.Text = T.aktywny
			t.Parent = f
		else
			if type(z) == "table" then -- „Do zagrody” / „Z zagrody” (25.11.2026)
				local wz = stoja[w.pet] == true
				local bz = Instance.new("TextButton")
				bz.Name = if wz then "ZZagrody" else "DoZagrody"
				bz.AnchorPoint = Vector2.new(1, 0.5)
				bz.Position = UDim2.new(1, -10, 0.5, 0)
				bz.Size = UDim2.new(0.18, 0, 0, 44)
				bz.BackgroundColor3 = if wz then kolor("5E3A22") else kolor("2E7D6B")
				bz.Font = CZCIONKA
				bz.TextScaled = true
				bz.TextColor3 = kolor("FFFFFF")
				bz.Text = if wz then T.z_zagrody else T.do_zagrody
				bz.Parent = f
				local rz = Instance.new("UICorner")
				rz.CornerRadius = UDim.new(0, 10)
				rz.Parent = bz
				local idz = w.pet
				bz.Activated:Connect(function()
					if wz then
						zdarzenia:FireServer("zagroda_zdejmij", idz)
					else
						zdarzenia:FireServer("zagroda_dodaj", idz)
					end
				end)
			end
			local b = Instance.new("TextButton")
			b.Name = "Wybierz"
			b.AnchorPoint = Vector2.new(1, 0.5)
			b.Position = if type(z) == "table" then UDim2.new(0.82, -16, 0.5, 0) else UDim2.new(1, -10, 0.5, 0)
			b.Size = if type(z) == "table" then UDim2.new(0.2, 0, 0, 44) else UDim2.new(0.3, 0, 0, 44)
			b.BackgroundColor3 = kolor("4C8A35")
			b.Font = CZCIONKA
			b.TextScaled = true
			b.TextColor3 = kolor("FFFFFF")
			b.Text = T.wybierz
			b.Parent = f
			local rb = Instance.new("UICorner")
			rb.CornerRadius = UDim.new(0, 10)
			rb.Parent = b
			local id = w.pet
			b.Activated:Connect(function()
				zdarzenia:FireServer("wybierz", id)
			end)
		end
	end
end

local function otworzOkno()
	if not POKAZ_OKNO then
		return
	end
	okno.Enabled = true
	rysujOkno()
	czasListy = 0
	prosOListe()
end
zamknij.Activated:Connect(function()
	okno.Enabled = false
end)
odstawBtn.Activated:Connect(function()
	zdarzenia:FireServer("odstaw")
end)

-- E opiekunki w bazarze: jedno zdarzenie okien (pakiet swiat/miasteczko_bazar_gra) — dymek „w budowie” wyłączony
local function zdarzenieOkien(): BindableEvent?
	local e = ReplicatedStorage:FindFirstChild(D.zagroda.zdarzenie_okna)
	if not e then
		local nowe = Instance.new("BindableEvent")
		nowe.Name = D.zagroda.zdarzenie_okna
		nowe.Parent = ReplicatedStorage
		e = nowe
	end
	return if e:IsA("BindableEvent") then e else nil
end
local okna = zdarzenieOkien()
if okna then
	okna:SetAttribute(D.zagroda.id_okna, true)
	okna.Event:Connect(function(id: any)
		if id == D.zagroda.id_okna then
			otworzOkno()
		end
	end)
end

------------------------------------------------------------------ premia peta przy łupie (komunikat StanGracza)
local podpietyStan: RemoteEvent? = nil
local function podepnijStanGracza()
	local k = workspace:FindFirstChild(S.kontener)
	local z = k and k:FindFirstChild("Zdalne")
	local e = z and z:FindFirstChild(S.zdarzenia)
	if not e or not e:IsA("RemoteEvent") or e == podpietyStan then
		return
	end
	podpietyStan = e
	e.OnClientEvent:Connect(function(polecenie: any, zloto: any, xp: any, pet: any)
		if polecenie ~= "premia" then
			return
		end
		local p = L.pet(D, pet)
		local nazwa = if p then p.nazwa else "?"
		local czesci = {}
		if type(zloto) == "number" and zloto > 0 then
			table.insert(czesci, "+" .. L.ileRybek(D, zloto))
		end
		if type(xp) == "number" and xp > 0 then
			table.insert(czesci, string.format("+%d %s", xp, T.xp))
		end
		if #czesci > 0 then
			local r = p and L.rzadkosc(D, p.rzadkosc)
			komunikat(table.concat(czesci, ", ") .. " " .. T.od_peta .. ": " .. nazwa, if r then kolor(r.kolor) else nil, 3.5, "ryby")
		end
	end)
end
podepnijStanGracza()
workspace.ChildAdded:Connect(function(o)
	if o.Name == S.kontener then
		task.delay(2, podepnijStanGracza)
	end
end)

------------------------------------------------------------------ zdarzenia od serwera
-- D-252: duże liczby skrótem (K, M) — wspólny formater src/shared/Liczby.luau; bez niego zwykła liczba
local function skrotLiczby(n: number): string
	local sh = ReplicatedStorage:FindFirstChild("Shared")
	local m = sh and sh:FindFirstChild("Liczby")
	if m and m:IsA("ModuleScript") then
		local ok, Liczby = pcall(require, m)
		if ok and type(Liczby) == "table" and type(Liczby.skrot) == "function" then
			return Liczby.skrot(n)
		end
	end
	return tostring(math.floor(n))
end

zdarzenia.OnClientEvent:Connect(function(polecenie: any, a: any, b: any, c: any)
	if polecenie == "wyklucie" then
		wyklucie(a)
	elseif polecenie == "odmowa" then
		if type(a) == "string" then
			komunikat(a, kolor("FFB0A0"), 3.5, "uwaga")
		end
	elseif polecenie == "lista" then
		if type(a) == "table" then
			wierszeZagrody = a
			rysujTablice()
			ustawPetyZagrody()
			if okno.Enabled then
				rysujOkno()
			end
		end
	elseif polecenie == "wybrany" then
		local p = L.pet(D, a)
		komunikat(if p then string.format(T.wybrany, p.nazwa) else T.odstawiony, nil, 3)
		local t = towarzysze[gracz]
		if t then
			Rig.graj(t.u, "radosc", 1, "spoczynek")
		end
	elseif polecenie == "okno" then
		otworzOkno()
	elseif polecenie == "zagroda_plus" then
		plusZagrody(a)
	elseif polecenie == "zagroda_ulepszona" then
		if type(a) == "number" then
			komunikat(string.format(T.ulepszona, a), kolor("FFD54A"), 3)
		end
	elseif polecenie == "offline" then -- D-286: Rybki z zagrody za czas poza grą (liczy serwer przy wejściu)
		if type(a) == "number" and a > 0 and c ~= true then -- c = true: szczegóły pokazuje okno raportu (22.12)
			komunikat(string.format(T.offline, skrotLiczby(a)), kolor("FFD54A"), 6, "ryby")
		end
	elseif polecenie == "polaczony" then -- D-286: łączenie w gwiazdki (okno Pets); c = gotowy napis serwera
		if type(c) == "string" then
			komunikat(c, kolor("FFD54A"), 3.5)
		end
		local t = towarzysze[gracz]
		if t and a == t.pet then
			Rig.graj(t.u, "radosc", 1, "spoczynek")
		end
	end
end)

-- lista na nowo, gdy zmieni się kolekcja albo aktywny pet (a gracz jest przy zagrodzie)
for _, atr in { S.atrybut_liczby, S.atrybut_aktywnego } do
	gracz:GetAttributeChangedSignal(atr):Connect(function()
		if bliskoZagrody or okno.Enabled then
			prosOListe()
		end
	end)
end

------------------------------------------------------------------ pętla co klatkę
local pokazowe = {}
local czasBledu = -math.huge
RunService.RenderStepped:Connect(function(dt: number)
	local ukryte = ukryteLokalnie()
	zglosCzekaj(ukryte)
	local ok, blad = pcall(aktualizujTowarzyszy, dt, ukryte)
	if not ok and os.clock() - czasBledu > 5 then
		czasBledu = os.clock()
		warn(D.prefiks .. "pet przy graczu: " .. tostring(blad))
	end
	-- zagroda: pety pokazują się, gdy gracz jest blisko
	local blisko = odleglZagrody() < D.zagroda.zasieg_pokazu
	if blisko ~= bliskoZagrody then
		bliskoZagrody = blisko
		if blisko then
			prosOListe()
		else
			usunPetyZagrody()
		end
	end
	local t = os.clock()
	for _, z in petyZagrody do
		if t > z.nastepna and not z.cel then -- radość tylko na postoju (w marszu pet by się ślizgał)
			z.nastepna = t + 6 + math.random() * 6
			Rig.graj(z.u, "radosc", 1, "spoczynek")
		end
	end
	if Wybieg.czynny then
		local okW, bladW = pcall(Wybieg.krok, dt, t)
		if not okW and t - Wybieg.czasBledu > 5 then
			Wybieg.czasBledu = t
			warn(D.prefiks .. "wybieg zagrody: " .. tostring(bladW))
		end
	end
	for u in animowane do
		if u.model.Parent then
			krokPsoty(u, t)
			Rig.krok(u, dt)
		end
	end
	for u, e in efekty do
		if not u.model.Parent then
			efekty[u] = nil
		else
			local okE, bladE = pcall(krokEfektu, e, t)
			if not okE then
				efekty[u] = nil
				warn(D.prefiks .. "efekt rzadkości: " .. tostring(bladE))
			end
		end
	end
end)

------------------------------------------------------------------ start
task.spawn(function()
	przygotujTablice()
	rysujTablice()
end)

------------------------------------------------------------------ licznik petów na tablicy zagrody
-- 1.12.2026 (sesja 30.11, D-201 — propozycja; Karol: „na płocie musi być widoczna ilość petów… można sobie powiększyć
-- ten limit”): na pustej desce TablicaLimitu przy przejściu zagrody (mapa miasteczka, znacznik zagroda_tablica_limitu)
-- napis „PETS / 3 / 5”. 3.12.2026 (rozmowa z przewodnikiem 2.12: „najwyżej 5 petów (było 50)”): liczba = pety gracza
-- stojące teraz w zagrodzie, limit = miejsca zagrody — oba z atrybutów gracza, które ustawia serwer (dawniej: wszystkie
-- pety / magazyn D-203). SurfaceGui leży w PlayerGui, więc każdy gracz widzi swoje liczby; deska z mapy zostaje
-- nietknięta (gdy zniknie ze strumienia, napis wraca po jej powrocie). Jedna tabela zamiast wielu zmiennych.
local Licznik = { cfg = D.zagroda.tablica_limitu, deska = D.polozenia.tablica_limitu } -- + napis, liczby, gui

function Licznik.odswiez()
	local napis, liczby = Licznik.napis, Licznik.liczby
	if not (napis and liczby) then
		return
	end
	local TL = Licznik.cfg
	local n = gracz:GetAttribute(TL.atrybut_w_zagrodzie)
	local m = gracz:GetAttribute(TL.atrybut_miejsc)
	local ile = if type(n) == "number" then n else 0
	local limit = if type(m) == "number" and m > 0 then m else D.zagroda.poziomy[1].miejsc
	liczby.Text = string.format(T.tablica_limitu_liczby, ile, limit)
	liczby.TextColor3 = kolor(if ile >= limit then TL.kolor_pelny else TL.kolor_liczb)
end

-- ściana części zwrócona w kierunku normalnej ze znacznika (deska może być obrócona)
function Licznik.sciana(czesc: BasePart, n: Vector3): Enum.NormalId
	local v = czesc.CFrame:VectorToObjectSpace(n)
	local ax, ay, az = math.abs(v.X), math.abs(v.Y), math.abs(v.Z)
	if ax >= ay and ax >= az then
		return if v.X > 0 then Enum.NormalId.Right else Enum.NormalId.Left
	elseif ay >= az then
		return if v.Y > 0 then Enum.NormalId.Top else Enum.NormalId.Bottom
	end
	return if v.Z > 0 then Enum.NormalId.Back else Enum.NormalId.Front
end

function Licznik.znajdz(): BasePart?
	local o: Instance? = workspace
	for _, nazwa in Licznik.deska.grupa do
		o = o and o:FindFirstChild(nazwa)
	end
	local c = o and o:FindFirstChild(Licznik.deska.czesc, true)
	return if c and c:IsA("BasePart") then c else nil
end

function Licznik.zbuduj(czesc: BasePart)
	local TL = Licznik.cfg
	local d = Licznik.gui -- stary napis (deska wróciła ze strumienia)
	if d then
		d:Destroy()
	end
	local g = Instance.new("SurfaceGui")
	g.Name = "LicznikPetowZagrody"
	g.ResetOnSpawn = false
	g.Adornee = czesc
	g.Face = Licznik.sciana(czesc, v3(Licznik.deska.normalna))
	g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	g.PixelsPerStud = TL.piksele_na_stud
	g.LightInfluence = 0
	g.MaxDistance = TL.zasieg
	g.ClipsDescendants = true
	local function linia(nazwa: string, y: number, wys: number, k: string, obrys: number): TextLabel
		local t = Instance.new("TextLabel")
		t.Name = nazwa
		t.BackgroundTransparency = 1
		t.AnchorPoint = Vector2.new(0.5, 0)
		t.Position = UDim2.fromScale(0.5, y)
		t.Size = UDim2.fromScale(0.92, wys)
		t.Font = CZCIONKA_TYTULU
		t.TextScaled = true
		t.TextColor3 = kolor(k)
		local s = Instance.new("UIStroke")
		s.Color = kolor(TL.kolor_obrysu)
		s.Thickness = obrys
		s.LineJoinMode = Enum.LineJoinMode.Round
		s.Parent = t
		t.Parent = g
		return t
	end
	Licznik.napis = linia("Napis", 0.06, 0.36, TL.kolor, TL.obrys * 0.8)
	Licznik.napis.Text = T.tablica_limitu_tytul
	Licznik.liczby = linia("Liczby", 0.44, 0.5, TL.kolor_liczb, TL.obrys)
	g.Parent = ekrany
	Licznik.gui = g
	Licznik.odswiez()
end

if type(Licznik.cfg) == "table" and type(Licznik.deska) == "table" then
	gracz:GetAttributeChangedSignal(Licznik.cfg.atrybut_w_zagrodzie):Connect(Licznik.odswiez)
	gracz:GetAttributeChangedSignal(Licznik.cfg.atrybut_miejsc):Connect(Licznik.odswiez)
	task.spawn(function()
		while kontener.Parent do
			local g = Licznik.gui
			local a = g and g.Adornee
			if not (g and g.Parent and a and a:IsDescendantOf(workspace)) then
				local ok, czesc = pcall(Licznik.znajdz)
				if ok and czesc then
					local okB, blad = pcall(Licznik.zbuduj, czesc)
					if not okB then
						warn(D.prefiks .. "licznik petów na tablicy: " .. tostring(blad))
					end
				end
			end
			task.wait(2)
		end
	end)
end

------------------------------------------------------------------ haczyk testowy
-- @proby: haczyk testowy, w wydaniu wycięty (tools/publikacja_bc.py)
sterowanie.OnInvoke = function(polecenie: string, a: any, b: any, c: any)
	if polecenie == "stan" then
		local t = towarzysze[gracz]
		local postac = gracz.Character
		local hrp = postac and postac:FindFirstChild("HumanoidRootPart")
		local n = 0
		for _ in towarzysze do
			n += 1
		end
		local wZagrodzie = 0
		for _ in petyZagrody do
			wZagrodzie += 1
		end
		return {
			towarzysze = n, mojPet = t and t.pet, klip = t and t.u.klip,
			odleglosc = if t and hrp then (t.pos - hrp.Position).Magnitude else nil,
			wylegaSie = wylegaSie, ukryte = ukryteLokalnie(), okno = okno.Enabled, petyWZagrodzie = wZagrodzie,
			bliskoZagrody = bliskoZagrody, czekaNaScenke = czekajacy ~= nil,
			lokalnychJajek = (function()
				local ile = 0 -- 26.11.2026: lokalnych jajek inkubatorów już nie ma (próba sprawdza, że 0)
				for _, m in lokalne:GetChildren() do
					ile += if string.find(m.Name, "Jajko", 1, true) then 1 else 0
				end
				return ile
			end)(),
			wiersze = wierszeZagrody and wierszeZagrody.wiersze and #wierszeZagrody.wiersze, komunikat = (pasekKom.Visible
				or os.clock() < komDo) and pasekKom.Text or nil,
			zagroda = wierszeZagrody and wierszeZagrody.zagroda, plusow = plusow, ostatniPlus = ostatniPlus,
			wierszZagrodyWOknie = przewijane:FindFirstChild("Zagroda") ~= nil, miejscNaMapie = #D.polozenia.miejsca_petow,
			wybieg = Wybieg.czynny, petyWybiegu = Wybieg.pozycje(),
			-- 1.12.2026: mnożnik rozmiaru petów i licznik na tablicy zagrody (liczby, czy wisi na desce, ściana deski)
			rozmiar = ROZMIAR, skalaMojegoPeta = t and t.u.skala,
			tablicaLimitu = Licznik.liczby and Licznik.liczby.Text, tablicaWidoczna = Licznik.gui ~= nil
				and Licznik.gui.Parent ~= nil and Licznik.gui.Adornee ~= nil,
			tablicaSciana = Licznik.gui and Licznik.gui.Face.Name,
			efekty = (function()
				local w = {}
				for u, e in efekty do
					table.insert(w, { pet = u.dane.id, klip = u.klip, orbit = #e.orbity, dymkow = #e.dymki,
						widoczny = e.widoczny, uderzenie = if e.uderzenie > 0 then os.clock() - e.uderzenie else nil })
				end
				return w
			end)(),
		}
	elseif polecenie == "do_zagrody" and type(a) == "string" then
		zdarzenia:FireServer("zagroda_dodaj", a)
	elseif polecenie == "z_zagrody" and type(a) == "string" then
		zdarzenia:FireServer("zagroda_zdejmij", a)
	elseif polecenie == "ulepsz" then
		zdarzenia:FireServer("ulepsz_zagrode")
	elseif polecenie == "najrzadsze" then
		zdarzenia:FireServer("zagroda_auto")
	elseif polecenie == "okno" then
		otworzOkno()
	elseif polecenie == "zamknij" then
		okno.Enabled = false
	elseif polecenie == "wybierz" and type(a) == "string" then
		zdarzenia:FireServer("wybierz", a)
	elseif polecenie == "wyklucie" and type(a) == "string" then
		wyklucie({ pet = a, nowy = b ~= false, kopie = if b == false then 2 else 1 })
	elseif polecenie == "pokaz" and type(a) == "string" and typeof(b) == "Vector3" then
		local dane = danePeta(a)
		if not dane then
			return false
		end
		local m, u = Rig.zbuduj(dane, skalaPeta(a), "Pokaz " .. a)
		m.Parent = lokalne
		Rig.ustaw(u, CFrame.new(b))
		animowane[u] = true
		Rig.graj(u, "spoczynek")
		pcall(nowyEfekt, u, a, 0)
		table.insert(pokazowe, m)
	elseif polecenie == "pokaz_graj" and type(a) == "string" and type(b) == "string" then
		for u in animowane do
			if u.dane.id == a and u.model.Name == "Pokaz " .. a and u.dane.klipy[b] then
				local e = efekty[u]
				if b == "popis" and e then
					Rig.graj(u, "spoczynek")
					e.nastepny = 0 -- krokEfektu sam zagra popis razem z efektami
				elseif b == "chod" or b == "spoczynek" then
					Rig.graj(u, b)
				else
					Rig.graj(u, b, 1, "spoczynek")
				end
				return true
			end
		end
		return false
	elseif polecenie == "pokaz_usun" then
		for _, m in pokazowe do
			m:Destroy()
		end
		table.clear(pokazowe)
	else
		return false
	end
	return true
end
-- @/proby

-- @proby: tryb nagrania (3.12.2026, prośba okna marketingu) — Workspace.NagranieMarketingu = true chowa w Studio
-- próbne napisy tego pakietu (tablica „YOUR PETS · TEST” przy zagrodzie, znak „TEST” w oknie petów), false przywraca;
-- na żywo, bez restartu Play. W wydaniu blok wycięty (tablicy i okna próbnego i tak nie ma: pokaz_tablice/pokaz_okno).
do
	local function nagranie()
		local ukryj = workspace:GetAttribute("NagranieMarketingu") == true
		znakProby.Visible = not ukryj
		local g = tablicaGui
		if g then
			g.Enabled = not ukryj
		end
	end
	workspace:GetAttributeChangedSignal("NagranieMarketingu"):Connect(nagranie)
	task.spawn(function()
		nagranie()
		task.wait(25) -- tablica powstaje po wczytaniu części zagrody (przygotujTablice czeka do 20 s)
		nagranie()
	end)
end
-- @/proby

kontener:SetAttribute("KlientPetowGotowy", true)
