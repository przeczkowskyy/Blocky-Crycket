--[[
	KlientBramy — kliencka połowa „Bramy Leśnej z kłódką i kluczem” (D-170; Script, RunContext = Client, w kontenerze
	Workspace/BramaKlodka). Każdy gracz widzi swój stan bramy, bo to klient go rysuje:
		• brama zamknięta (nowy gracz, stary profil): na wrotach łańcuchy z kłódką (lokalne części, ScenkaBramy);
		• gracz z kluczem: przy kłódce lokalna podpowiedź „Forest Gate — Unlock” (przytrzymaj E); dopóki jest, podpowiedź
		  teleportu do Lasu (punkt E „Brama Leśna — do Lasu”) jest u tego gracza wyłączona lokalnie — serwer ani jego
		  skrypt się nie zmieniają. Karol 2.01.2027 (zadanie: uwagi graczy): po otwarciu bramy zostaje wyłączona na stałe,
		  bo do Lasu wchodzi się pieszo przez otwarte wrota (część punktu E zostaje — korzystają z niej napis FOREST
		  i poradnik);
		• brama zamknięta, gracz bez klucza: przy bramie stoi król z wykrzyknikiem (KrolBramy); gdy gracz podejdzie,
		  gra scenka „król daje klucz” — król rzuca klucz, kot łapie (klient prosi serwer „kluczOdKrola”), wbiega pod
		  kłódkę, wbija klucz i wisi na nim; po „otworz” → „scenka” dalszy ciąg scenki bramy od przekręcenia, potem król
		  żegna się i znika w iskrach (29.11, zamiast klucza po 5 s i scenki Pawła z KluczOdStraznikaClient);
		• gracz z kluczem i zamkniętą bramą (np. przerwana scenka króla, stary profil): podpowiedź „Unlock”, po
		  przytrzymaniu E „otworz”, a po odpowiedzi „scenka” cała scenka bramy (klucz wlatuje w kłódkę, łańcuchy, wrota);
		• brama otwarta (atrybut gracza BramaOtwarta = true): skrzydła od razu otwarte, bez łańcuchów (też po ponownym
		  wejściu do gry — serwer czyta stan z profilu).
	Haczyki testowe: Sygnaly/SterowanieKlienta ("stan" · "prompt" · "wcisnij" · "krol" · "krolStart").
]]
if not game:GetService("RunService"):IsStudio() then
	script.Parent:Destroy()
	return
end

local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")
local RunService = game:GetService("RunService")

local kontener = script.Parent
local D = require(kontener.Moduly.DaneBramy)
local S = require(kontener.Moduly.ScenkaBramy)
local KR = require(kontener.Moduly.KrolBramy)
local Kot = require(kontener.Moduly.KotScenki)
local zdarzenia = kontener.Zdalne.ZdarzeniaBramy
-- @proby: haczyk testowy, w wydaniu wycięty (tools/publikacja_bc.py)
local sterowanie = kontener.Sygnaly.SterowanieKlienta
-- @/proby
local gracz = Players.LocalPlayer
local A = D.atrybuty
local P = "[BramaKlodka] "

local stan = {
	zamek = nil, prompt = nil, scena = false, czeka = false,
	teleportPP = nil, teleportWylaczony = false, blokadaTeleportu = false, polaczony = nil,
	krol = nil, krolScena = false, czekaNaScenke = nil,
}

------------------------------------------------------------------ podpowiedź teleportu do Lasu (tylko lokalnie, gdy kłódka czeka na klucz)
local function promptTeleportu()
	local T = D.teleport
	local k = workspace:FindFirstChild(T.kontener)
	local f = k and k:FindFirstChild(T.folder)
	local c = f and f:FindFirstChild(T.czesc)
	local pp = c and c:FindFirstChild(T.podpowiedz)
	return if pp and pp:IsA("ProximityPrompt") then pp else nil
end

local function wylaczTeleport()
	local pp = promptTeleportu()
	if not pp then
		return
	end
	stan.blokadaTeleportu = true
	if stan.polaczony ~= pp then
		stan.polaczony = pp
		pp:GetPropertyChangedSignal("Enabled"):Connect(function()
			if stan.blokadaTeleportu and pp.Enabled then
				pp.Enabled = false -- serwer włączył podpowiedź w trakcie — u tego gracza dalej wyłączona
			end
		end)
	end
	if pp.Enabled then
		pp.Enabled = false
		stan.teleportWylaczony = true
	end
end

local function przywrocTeleport()
	stan.blokadaTeleportu = false
	local pp = promptTeleportu()
	if pp and stan.teleportWylaczony then
		pp.Enabled = true
	end
	stan.teleportWylaczony = false
end

------------------------------------------------------------------ wyskok z ikoną klucza
local function ikonaKlucza(rodzic)
	local ikona = Instance.new("Frame")
	ikona.Name = "IkonaKlucza"
	ikona.BackgroundTransparency = 1
	ikona.Size = UDim2.fromOffset(84, 84)
	ikona.Position = UDim2.fromOffset(10, 6)
	ikona.Rotation = -30
	ikona.Parent = rodzic
	local function blok(nazwa, x, y, w, h, kolor, okragly)
		local f = Instance.new("Frame")
		f.Name = nazwa
		f.Position = UDim2.fromOffset(x, y)
		f.Size = UDim2.fromOffset(w, h)
		f.BackgroundColor3 = kolor
		f.BorderSizePixel = 0
		if okragly then
			local r = Instance.new("UICorner")
			r.CornerRadius = UDim.new(0.5, 0)
			r.Parent = f
		end
		local o = Instance.new("UIStroke")
		o.Thickness = 3
		o.Color = Color3.fromHex("2E2022")
		o.Parent = f
		f.Parent = ikona
		return f
	end
	local zloto = Color3.fromHex("F2B030")
	blok("Trzon", 36, 32, 44, 12, zloto, false)
	blok("Zab", 58, 42, 9, 14, zloto, false)
	blok("Zab", 70, 42, 9, 11, zloto, false)
	blok("Uszko", 4, 18, 40, 40, zloto, true)
	local dziura = blok("Dziura", 15, 29, 18, 18, Color3.fromHex("FFF6E0"), true)
	dziura.UIStroke.Thickness = 3
	return ikona
end

-- Paweł 23.12.2026: krótkie wiadomości mają jeden wygląd w całej grze (moduł CandyKomunikaty Pawła, PlayerScripts/Client)
local function kom()
	local ps = gracz:FindFirstChild("PlayerScripts")
	local f = ps and ps:FindFirstChild("Client")
	local m = f and f:FindFirstChild("CandyKomunikaty")
	local ok, w = pcall(require, m)
	return if ok and type(w) == "table" then w else nil
end

local function pokazKlucz()
	local kc = kom()
	if kc then
		kc.baner(D.teksty.klucz_tytul, D.teksty.klucz_opis .. " " .. D.teksty.klucz_podpowiedz, { czas = 4.6 })
		kontener:SetAttribute("PokazanoKlucz", os.clock())
		return
	end
	local pg = gracz:FindFirstChildOfClass("PlayerGui") or gracz:WaitForChild("PlayerGui", 5)
	if not pg then
		return
	end
	local stary = pg:FindFirstChild("BramaKluczWyskok")
	if stary then
		stary:Destroy()
	end
	local gui = Instance.new("ScreenGui")
	gui.Name = "BramaKluczWyskok"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 40
	gui.IgnoreGuiInset = false
	local panel = Instance.new("Frame")
	panel.Name = "Panel"
	panel.AnchorPoint = Vector2.new(0.5, 0)
	panel.Position = UDim2.new(0.5, 0, 0, -130)
	panel.Size = UDim2.new(0.92, 0, 0, 98)
	panel.BackgroundColor3 = Color3.fromHex("FFF6E0")
	panel.BorderSizePixel = 0
	panel.Parent = gui
	local lim = Instance.new("UISizeConstraint")
	lim.MaxSize = Vector2.new(400, 98)
	lim.Parent = panel
	local rog = Instance.new("UICorner")
	rog.CornerRadius = UDim.new(0, 16)
	rog.Parent = panel
	local obrys = Instance.new("UIStroke")
	obrys.Thickness = 4
	obrys.Color = Color3.fromHex("2E2022")
	obrys.Parent = panel
	local ikona = ikonaKlucza(panel)
	local function napis(nazwa, y, h, tekst, kolor, font)
		local t = Instance.new("TextLabel")
		t.Name = nazwa
		t.BackgroundTransparency = 1
		t.Position = UDim2.new(0, 104, 0, y)
		t.Size = UDim2.new(1, -116, 0, h)
		t.Text = tekst
		t.TextColor3 = Color3.fromHex(kolor)
		t.Font = font
		t.TextScaled = true
		t.TextXAlignment = Enum.TextXAlignment.Left
		t.Parent = panel
		return t
	end
	napis("Tytul", 10, 34, D.teksty.klucz_tytul, "C77A12", Enum.Font.FredokaOne)
	napis("Opis", 46, 26, D.teksty.klucz_opis, "2E2022", Enum.Font.FredokaOne)
	napis("Podpowiedz", 72, 18, D.teksty.klucz_podpowiedz, "6B5848", Enum.Font.FredokaOne)
	gui.Parent = pg
	TweenService:Create(panel, TweenInfo.new(0.45, Enum.EasingStyle.Back, Enum.EasingDirection.Out),
		{ Position = UDim2.new(0.5, 0, 0, 14) }):Play()
	TweenService:Create(ikona, TweenInfo.new(0.5, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Rotation = 12 }):Play()
	task.delay(4.6, function()
		local t = TweenService:Create(panel, TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.In),
			{ Position = UDim2.new(0.5, 0, 0, -130) })
		t:Play()
		t.Completed:Wait()
		gui:Destroy()
	end)
	kontener:SetAttribute("PokazanoKlucz", os.clock())
end

------------------------------------------------------------------ stan bramy u tego gracza
local function usunPrompt()
	if stan.prompt then
		stan.prompt:Destroy()
		stan.prompt = nil
	end
end

local function sterowaniePostaci(wlacz)
	Kot.sterowanie(wlacz)
end

local function graj()
	stan.scena = true
	stan.czeka = false
	usunPrompt()
	task.spawn(function()
		local b = S.brama(D)
		local ok, blad = pcall(function()
			if not b then
				error("brak modelu bramy")
			end
			if not stan.zamek or not stan.zamek.folder.Parent then
				stan.zamek = S.zbudujZamek(D, b)
			end
			S.odtworz(D, b, stan.zamek, { kontener = kontener, przed = function() sterowaniePostaci(false) end,
				po = function() sterowaniePostaci(true) end, przelot = D.przelot })
		end)
		if not ok then
			warn(P .. "scenka: " .. tostring(blad))
			sterowaniePostaci(true)
			if b then
				S.ustawOtwarta(b, true)
			end
		end
		stan.zamek = nil
		stan.scena = false
		kontener:SetAttribute("ScenkaZagrana", os.clock())
		wylaczTeleport() -- brama otwarta: przejście pieszo, bez punktu E
	end)
end

-- start otwierania: klient prosi serwer (klucz, odległość i odstęp sprawdza serwer), scenkę gra po odpowiedzi „scenka”
local function poprosOOtwarcie(pp)
	if stan.scena or stan.czeka then
		return
	end
	stan.czeka = true
	pp.Enabled = false
	zdarzenia:FireServer("otworz")
	task.delay(6, function()
		if stan.czeka and not stan.scena then
			stan.czeka = false -- serwer nie odpowiedział: podpowiedź wraca
			if pp.Parent then
				pp.Enabled = true
			end
		end
	end)
end

local function zrobPrompt()
	if stan.prompt and stan.prompt.Parent then
		return
	end
	local T, O = D.teksty, D.otwarcie
	local pp = Instance.new("ProximityPrompt")
	pp.Name = "OtworzBrame"
	pp.ObjectText = T.obiekt
	pp.ActionText = T.akcja
	pp.KeyboardKeyCode = Enum.KeyCode[O.klawisz]
	pp.HoldDuration = O.przytrzymanie_s
	pp.MaxActivationDistance = O.zasieg_prompta
	pp.RequiresLineOfSight = false
	pp.Parent = stan.zamek.kotwica
	pp.Triggered:Connect(function(kto)
		if kto == gracz then
			poprosOOtwarcie(pp)
		end
	end)
	stan.prompt = pp
end

local function usunKrola()
	if stan.krol and not stan.krolScena then
		KR.usun(stan.krol)
		stan.krol = nil
	end
end

local function blisko(b, d)
	local hrp = gracz.Character and gracz.Character:FindFirstChild("HumanoidRootPart")
	return hrp ~= nil and (hrp.Position - b.srodek).Magnitude <= d
end

local function odswiez()
	if stan.scena or stan.czeka or stan.krolScena then
		return
	end
	if gracz:GetAttribute("BramaGotowa") ~= true then
		return -- profil jeszcze się wczytuje: nie wiemy, czy brama jest otwarta
	end
	local b = S.brama(D)
	if not b then
		return
	end
	local klucz = gracz:GetAttribute(A.klucz) == true
	if gracz:GetAttribute(A.otwarta) == true then
		if stan.zamek then
			S.usunZamek(stan.zamek)
			stan.zamek = nil
		end
		usunKrola()
		usunPrompt()
		S.ustawOtwarta(b, true)
		wylaczTeleport() -- co 1,5 s, więc także po ponownym wczytaniu okolicy bramy
		return
	end
	-- król stoi przy zamkniętej bramie, dopóki gracz nie ma klucza (scenka „król daje klucz”)
	if klucz then
		usunKrola()
	elseif not stan.krol and blisko(b, D.krol.widac_z) then
		local ok, k = pcall(KR.postaw, D, b)
		if ok then
			stan.krol = k
			S.wczytaj(D, kontener) -- dźwięki, dymek i klucz scenki w tle, zanim gracz dojdzie do króla (15.12.2026)
		else
			warn(P .. "król: " .. tostring(k))
		end
	elseif stan.krol and not blisko(b, D.krol.widac_z + 20) then
		usunKrola()
	end
	if not stan.zamek or not stan.zamek.folder.Parent then
		stan.zamek = S.zbudujZamek(D, b)
		usunPrompt()
	end
	if klucz then
		zrobPrompt()
		wylaczTeleport()
	else
		usunPrompt()
		przywrocTeleport()
	end
end

zdarzenia.OnClientEvent:Connect(function(rodzaj, arg)
	if rodzaj == "klucz" then
		if not stan.krolScena then -- klucz od króla: wyskok zbędny (kot złapał klucz na oczach gracza)
			pokazKlucz()
			odswiez()
		end
	elseif rodzaj == "scenka" then
		if stan.czekaNaScenke then
			stan.czekaNaScenke(true)
		else
			graj()
		end
	elseif rodzaj == "odmowaKlucza" then
		kontener:SetAttribute("OdmowaSerwera", "klucz: " .. tostring(arg))
	elseif rodzaj == "odmowa" and stan.czekaNaScenke then
		kontener:SetAttribute("OdmowaSerwera", tostring(arg))
		stan.czekaNaScenke(false)
	elseif rodzaj == "odmowa" then
		stan.czeka = false
		kontener:SetAttribute("OdmowaSerwera", tostring(arg))
		local kc = kom() -- Paweł 23.12.2026: dawniej odmowa bramy trafiała tylko do atrybutu
		local tekst = if arg == "brak_klucza" then "You need the key from the King" elseif arg == "za_daleko" then "Come closer to the gate" else nil
		if kc and tekst then
			kc.pokaz(tekst, { rodzaj = "klodka", klucz = "brama" })
		end
		if stan.prompt then
			stan.prompt.Enabled = true
		end
	end
end)

------------------------------------------------------------------ scenka króla
local function czekajAtrybut(nazwa, s)
	local t0 = os.clock()
	while gracz:GetAttribute(nazwa) ~= true and os.clock() - t0 < s do
		task.wait(0.05)
	end
	return gracz:GetAttribute(nazwa) == true
end

local function scenkaKrola()
	if stan.krolScena or stan.scena or not stan.krol then
		return
	end
	local b = S.brama(D)
	if not b then
		return
	end
	if not stan.zamek or not stan.zamek.folder.Parent then
		stan.zamek = S.zbudujZamek(D, b)
	end
	stan.krolScena = true
	kontener:SetAttribute("KrolScenaStart", os.clock())
	-- Karol 2.01.2027 (zadanie: poradnik v3): gracz w poradniku ogląda krótką scenkę, a król prowadzi go potem dalej
	local krotka = D.poradnik ~= nil and gracz:GetAttribute(D.poradnik.trwa) == true
	kontener:SetAttribute("KrolScenaKrotka", krotka)
	local ok, wynik = pcall(KR.graj, D, b, stan.krol, {
		zamek = stan.zamek, kontener = kontener, sterowanie = sterowaniePostaci, przelot = D.przelot, krotka = krotka,
		-- 15.12.2026 (Karol, telefon): SKIP przy drugim i kolejnym oglądaniu (atrybut gracza z serwera bramy)
		-- Karol 30.12 (zadanie: krótszy start): SKIP także przy pierwszym oglądaniu (dane krol.pomin_zawsze)
		pominiecie = D.krol.pomin_zawsze == true or (A.widzial ~= nil and gracz:GetAttribute(A.widzial) == true),
		prosOKlucz = function()
			zdarzenia:FireServer("kluczOdKrola")
			return czekajAtrybut(A.klucz, 4)
		end,
		otworz = function()
			if not czekajAtrybut(A.klucz, 4) then
				return false
			end
			local odp = nil
			stan.czekaNaScenke = function(v)
				odp = v
			end
			zdarzenia:FireServer("otworz")
			local t0 = os.clock()
			while odp == nil and os.clock() - t0 < 6 do
				task.wait(0.03)
			end
			stan.czekaNaScenke = nil
			return odp == true
		end,
	})
	if not ok then
		warn(P .. "scenka króla: " .. tostring(wynik))
		sterowaniePostaci(true)
		workspace.CurrentCamera.CameraType = Enum.CameraType.Custom
	end
	stan.krolScena = false
	if ok and wynik then
		if krotka and stan.krol and stan.krol.cf then
			-- poradnik stawia swojego króla w tym samym miejscu (w tej samej klatce), dopiero potem ten znika
			kontener:SetAttribute(D.poradnik.oddany, nil)
			kontener:SetAttribute(D.poradnik.oddany, stan.krol.cf)
			task.wait()
		end
		KR.usun(stan.krol)
		stan.krol = nil
		stan.zamek = nil -- ScenkaBramy sprząta szczątki kłódki sama
		kontener:SetAttribute("ScenkaZagrana", os.clock())
		wylaczTeleport()
	end
	odswiez()
end

RunService.Heartbeat:Connect(function(dt)
	local k = stan.krol
	if not k or stan.krolScena then
		return
	end
	KR.krok(D, k, dt)
	-- KrolBezScenki (atrybut kontenera, tylko do prób innych pakietów): król stoi, ale scenka sama nie rusza
	if not stan.scena and not stan.czeka and gracz:GetAttribute(A.klucz) ~= true and gracz:GetAttribute(A.otwarta) ~= true
		and kontener:GetAttribute("KrolBezScenki") ~= true and KR.odleglosc(k) <= D.krol.zasieg_startu then
		task.spawn(scenkaKrola)
	end
end)

for _, atr in { A.klucz, A.otwarta, "BramaGotowa" } do
	gracz:GetAttributeChangedSignal(atr):Connect(odswiez)
end

task.spawn(function()
	while true do
		odswiez() -- także po wczytaniu okolicy (model bramy pojawia się później) i po ponownym wczytaniu skrzydeł
		task.wait(1.5)
	end
end)

-- haczyki testowe: "stan" → opis; "prompt" → ProximityPrompt kłódki (albo nil); "wcisnij" → przytrzymanie E jak u gracza;
-- "reset" → skrzydła zamknięte po resecie bramy u serwera (16.12.2026)
-- @proby: haczyk testowy, w wydaniu wycięty (tools/publikacja_bc.py)
sterowanie.OnInvoke = function(co)
	if co == "stan" then
		local pp = promptTeleportu()
		return {
			zamek = stan.zamek ~= nil and stan.zamek.folder.Parent ~= nil,
			ogniw = if stan.zamek then #stan.zamek.ogniwa else 0,
			prompt = stan.prompt ~= nil and stan.prompt.Parent ~= nil,
			scena = stan.scena,
			czeka = stan.czeka,
			teleportWlaczony = if pp then pp.Enabled else nil,
			klucz = gracz:GetAttribute(A.klucz),
			otwarta = gracz:GetAttribute(A.otwarta),
		}
	elseif co == "krol" then
		local k = stan.krol
		return { jest = k ~= nil, odleglosc = if k then KR.odleglosc(k) else nil, scena = stan.krolScena,
			etap = kontener:GetAttribute("KrolScena"),
			miejsce = if k then { k.cf.Position.X, k.cf.Position.Y, k.cf.Position.Z } else nil }
	elseif co == "krolStart" then
		task.spawn(scenkaKrola)
		return stan.krol ~= nil
	elseif co == "reset" then
		-- 16.12.2026: po haczyku serwera „reset” (brama od nowa w pamięci) skrzydła wracają do zamkniętych — odswiez()
		-- tylko je otwiera, więc w drugim przebiegu scenki próby (proba_krola.py --pomin) lewe skrzydło stało otwarte
		local b = S.brama(D)
		if b then
			S.ustawOtwarta(b, false)
		end
		odswiez()
		return b ~= nil
	elseif co == "krolPomin" then -- 15.12.2026: jak dotknięcie SKIP (false = nie ma przycisku / nie wolno)
		return KR.pomin()
	elseif co == "krolPrzycisk" then
		local pg = gracz:FindFirstChildOfClass("PlayerGui")
		local g = pg and pg:FindFirstChild("BramaKinoNapisy")
		local p = g and g:FindFirstChild("PominKrola")
		if not p then
			return { jest = false }
		end
		return { jest = true, widac = p.Visible, w = p.AbsoluteSize.X, h = p.AbsoluteSize.Y, x = p.AbsolutePosition.X,
			y = p.AbsolutePosition.Y, gx = g.AbsolutePosition.X, gy = g.AbsolutePosition.Y, gw = g.AbsoluteSize.X,
			gh = g.AbsoluteSize.Y }
	elseif co == "prompt" then
		return stan.prompt
	elseif co == "wcisnij" then
		local pp = stan.prompt
		if not pp then
			return "brak"
		end
		pp:InputHoldBegin()
		task.wait(D.otwarcie.przytrzymanie_s + 0.35)
		if stan.prompt then
			stan.prompt:InputHoldEnd()
		end
		if stan.czeka or stan.scena then
			return "przytrzymanie"
		end
		poprosOOtwarcie(pp) -- InputHoldBegin nie zadziałało poza oknem gry (próba): to samo, co robi Triggered
		return "bezposrednio"
	end
	return nil
end
-- @/proby

kontener:SetAttribute("KlientBramyGotowy", true)
