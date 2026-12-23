--[[
	KlientPortalu — blokada portalu gemem u klienta (Script, RunContext = Client, w kontenerze Workspace/TeleportChmury;
	propozycja D-205 z sesji głównej 30.11.2026, Karol 1.12: „kontynuujemy”). Budowa: swiat/teleport_chmury/zbuduj.py.

	Niczego nie rozstrzyga: stan trzyma SerwerTeleportu (atrybuty gracza Dane.portal.atrybut_odblokowania i
	atrybut_gemu), a tu są tylko obraz i napisy, wszystko lokalne:
		• Sygnaly/KomunikatPortalu (BindableEvent, strzela KlientTeleportu przy zamkniętym Teleporcie) → krótki napis
		  u góry ekranu („Defeat the Grove Guardian to unlock the portal”);
		• Zdalne/Portal (RemoteEvent od serwera):
		    "gem"         — wygrana ze Strażnikiem: baner „FOREST GEM!” — dopiero po scenie otwarcia bramy krainy
		                    (atrybut kontenera BramyKrain, Dane.portal.brama_po_strazniku), po walce i banerze awansu;
		    "brak_gemu"   — E przy gnieździe bez gemu: napis „Defeat the Grove Guardian to get the gem”;
		    "odblokowano" — scenka do Dane.portal.scenka_s: krótki najazd kamery na gniazdo i portal (tylko gdy kamera
		                    jest za graczem; potem wraca do gracza), gem wlatuje łukiem w gniazdo, rozbłysk, portal się
		                    zapala (atrybut kontenera ScenkaPortalu = false → cząsteczki wiru w pakiecie miasteczka
		                    jaśnieją), baner „PORTAL UNLOCKED!”;
		• po odblokowaniu gem świeci w gnieździe, runy cokołu mają kolor gemu, a podpowiedź E gniazda jest schowana —
		  tylko u tego gracza.
	Atrybuty kontenera (tylko u tego klienta, do prób): ScenkaPortalu, OstatniKomunikat, OstatniBaner, ScenkiPortalu.
]]
if not game:GetService("RunService"):IsStudio() then
	return
end

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local kontener = script.Parent
local Dane = require(kontener:WaitForChild("Dane"))
local PO = Dane.portal
if type(PO) ~= "table" or PO.wlaczony ~= true then
	return
end
local T = PO.teksty
local gracz = Players.LocalPlayer
local ekrany = gracz:WaitForChild("PlayerGui")
local PREFIKS = "[TeleportChmury] "

local KOLOR_GEMU = Color3.fromHex(PO.kolor_gemu)
local KOLOR_RUNY = Color3.fromHex(PO.kolor_runy)
local TUSZ = Color3.fromHex(PO.kolor_tuszu)
local ZLOTO = Color3.fromHex("FFD23F")
local KREMOWY = Color3.fromHex("FFF6E0")
local WIR_JASNY = Color3.fromHex("9FFFF4")

local function v3(t: { number }): Vector3
	return Vector3.new(t[1], t[2], t[3])
end

local function wygladz(a: number): number
	a = math.clamp(a, 0, 1)
	return a * a * (3 - 2 * a)
end

------------------------------------------------------------------ napisy (własny ScreenGui)
local gui = Instance.new("ScreenGui")
gui.Name = "TeleportPortalNapisy"
gui.ResetOnSpawn = false
gui.IgnoreGuiInset = true
gui.DisplayOrder = 60
gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
gui.Parent = ekrany

local function obrys(rodzic: Instance, grubosc: number)
	local s = Instance.new("UIStroke")
	s.Color = TUSZ
	s.Thickness = grubosc
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Contextual
	s.Parent = rodzic
	return s
end

local function napis(nazwa: string, rodzic: Instance, kolor: Color3, maks: number): TextLabel
	local t = Instance.new("TextLabel")
	t.Name = nazwa
	t.BackgroundTransparency = 1
	t.Font = Enum.Font.FredokaOne
	t.TextColor3 = kolor
	t.TextScaled = true
	t.TextWrapped = true
	local c = Instance.new("UITextSizeConstraint")
	c.MaxTextSize = maks
	c.MinTextSize = 14 -- 15.12.2026: najmniej 14 pkt (czytelne na małym telefonie)
	c.Parent = t
	t.Parent = rodzic
	return t
end

-- komunikat: ciemny pasek u góry ekranu (telefon: 86 % szerokości, na komputerze najwyżej 620 px)
local dymek = Instance.new("Frame")
dymek.Name = "Komunikat"
dymek.AnchorPoint = Vector2.new(0.5, 0.5)
dymek.Position = UDim2.fromScale(0.5, 0.22)
dymek.Size = UDim2.new(0.86, 0, 0, 54)
dymek.BackgroundColor3 = Color3.fromHex("1D1916")
dymek.BackgroundTransparency = 0.15
dymek.Visible = false
dymek.Parent = gui
do
	local r = Instance.new("UICorner")
	r.CornerRadius = UDim.new(0, 14)
	r.Parent = dymek
	local m = Instance.new("UISizeConstraint")
	m.MaxSize = Vector2.new(620, 54)
	m.Parent = dymek
end
local tekstDymku = napis("Tekst", dymek, KREMOWY, 26)
tekstDymku.Size = UDim2.new(1, -28, 1, -14)
tekstDymku.Position = UDim2.fromOffset(14, 7)
local skalaDymku = Instance.new("UIScale")
skalaDymku.Parent = dymek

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

local nrDymku = 0
local function komunikat(tekst: string)
	local kc = kom()
	if kc then
		kc.pokaz(tekst, { rodzaj = "klodka", czas = PO.komunikat_s, klucz = "portal" })
		kontener:SetAttribute("OstatniKomunikat", tekst)
		return
	end
	nrDymku += 1
	local moj = nrDymku
	tekstDymku.Text = tekst
	dymek.Visible = true
	skalaDymku.Scale = 0.85
	TweenService:Create(skalaDymku, TweenInfo.new(0.25, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	kontener:SetAttribute("OstatniKomunikat", tekst)
	task.delay(PO.komunikat_s, function()
		if moj == nrDymku then
			dymek.Visible = false
		end
	end)
end

-- baner: duży złoty napis z podpisem (jak baner awansu)
local baner = Instance.new("Frame")
baner.Name = "Baner"
baner.AnchorPoint = Vector2.new(0.5, 0.5)
baner.Position = UDim2.fromScale(0.5, 0.3)
baner.Size = UDim2.new(0.9, 0, 0, 124)
baner.BackgroundTransparency = 1
baner.Visible = false
baner.Parent = gui
do
	local m = Instance.new("UISizeConstraint")
	m.MaxSize = Vector2.new(640, 124)
	m.Parent = baner
end
local tytul = napis("Tytul", baner, ZLOTO, 64)
tytul.Size = UDim2.fromScale(1, 0.64)
local obrysTytulu = obrys(tytul, 4)
local podpis = napis("Podpis", baner, KREMOWY, 28)
podpis.Size = UDim2.fromScale(1, 0.34)
podpis.Position = UDim2.fromScale(0, 0.66)
local obrysPodpisu = obrys(podpis, 2.5) -- 23.12.2026: obwódki gasną razem z literami (zostawał czarny napis)
local skalaBanera = Instance.new("UIScale")
skalaBanera.Parent = baner

local nrBanera = 0
local function pokazBaner(t1: string, t2: string?, kolor: Color3?)
	local kc = kom()
	if kc then
		kc.baner(t1, t2, { rodzaj = if kolor then "pet" else "nagroda", czas = PO.baner_s }) -- gem Lasu: zielona tablica
		return
	end
	nrBanera += 1
	local moj = nrBanera
	tytul.Text = t1
	tytul.TextColor3 = kolor or ZLOTO
	podpis.Text = t2 or ""
	podpis.Visible = t2 ~= nil and t2 ~= ""
	tytul.TextTransparency = 0
	podpis.TextTransparency = 0
	obrysTytulu.Transparency, obrysPodpisu.Transparency = 0, 0
	baner.Visible = true
	skalaBanera.Scale = 0.55
	TweenService:Create(skalaBanera, TweenInfo.new(0.35, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	task.delay(PO.baner_s, function()
		if moj ~= nrBanera then
			return
		end
		local info = TweenInfo.new(0.4)
		TweenService:Create(tytul, info, { TextTransparency = 1 }):Play()
		TweenService:Create(podpis, info, { TextTransparency = 1 }):Play()
		TweenService:Create(obrysTytulu, info, { Transparency = 1 }):Play()
		TweenService:Create(obrysPodpisu, info, { Transparency = 1 }):Play()
		task.delay(0.45, function()
			if moj == nrBanera then
				baner.Visible = false
			end
		end)
	end)
end

------------------------------------------------------------------ gniazdo (model serwera, Persistent) i gem w nim
local lokalne = Instance.new("Folder")
lokalne.Name = "TeleportPortalLokalne"
lokalne.Parent = workspace

local function gniazdo(): Model?
	local g = kontener:FindFirstChild("Gniazdo")
	return if g and g:IsA("Model") then g else nil
end

local function punktGemu(): Vector3?
	local g = gniazdo()
	local p = g and g:GetAttribute("Gem")
	return if typeof(p) == "Vector3" then p else nil
end

local function podpowiedz(): ProximityPrompt?
	local g = gniazdo()
	local e = g and g:FindFirstChild("Punkt E")
	local p = e and e:FindFirstChildOfClass("ProximityPrompt")
	return p
end

local function nowaCzesc(nazwa: string, rozmiar: Vector3, kolor: Color3, ksztalt: Enum.PartType?): Part
	local p = Instance.new("Part")
	p.Name = nazwa
	if ksztalt then
		p.Shape = ksztalt
	end
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.Material = Enum.Material.Neon
	p.Color = kolor
	p.Size = rozmiar
	return p
end

local function nowyGem(nazwa: string): Part
	local p = nowaCzesc(nazwa, Vector3.new(0.85, 0.85, 0.85), KOLOR_GEMU)
	local l = Instance.new("PointLight")
	l.Color = KOLOR_GEMU
	l.Range = 9
	l.Brightness = 1.6
	l.Parent = p
	return p
end

local gemWGniezdzie: Part? = nil
local function runy(swieca: boolean)
	local g = gniazdo()
	if not g then
		return
	end
	for _, d in g:GetChildren() do
		if d:IsA("BasePart") and d.Name == "Runa" then
			d.Color = if swieca then KOLOR_GEMU else KOLOR_RUNY
		end
	end
end

local function pokazGem(widoczny: boolean)
	if widoczny and not gemWGniezdzie then
		local p = punktGemu()
		if p then
			local g = nowyGem("GemWGniezdzie")
			g.CFrame = CFrame.new(p)
			g.Parent = lokalne
			gemWGniezdzie = g
		end
	elseif not widoczny and gemWGniezdzie then
		gemWGniezdzie:Destroy()
		gemWGniezdzie = nil
	end
	runy(widoczny)
	local pp = podpowiedz()
	if pp then
		pp.Enabled = not widoczny
	end
end

local function odblokowany(): boolean
	return gracz:GetAttribute(PO.atrybut_odblokowania) == true
end

local scenkaTrwa = false
local function odswiez()
	if not scenkaTrwa then
		pokazGem(odblokowany())
	end
end

-- gem w gnieździe: wolny obrót i kołysanie (tylko gdy jest)
RunService.Heartbeat:Connect(function()
	local g = gemWGniezdzie
	local p = g and punktGemu()
	if g and p then
		local t = os.clock()
		g.CFrame = CFrame.new(p + Vector3.new(0, math.sin(t * 2) * 0.12, 0)) * CFrame.Angles(0, t * 1.4, 0)
			* CFrame.Angles(math.rad(45), 0, math.rad(45))
	end
end)

gracz:GetAttributeChangedSignal(PO.atrybut_odblokowania):Connect(function()
	-- zdarzenie „odblokowano” przychodzi zaraz po atrybucie — scenka sama wkłada gem, więc chwilę czekamy
	task.delay(0.3, odswiez)
end)
task.spawn(function()
	local t0 = os.clock()
	while not gniazdo() and os.clock() - t0 < 120 do
		task.wait(1)
	end
	odswiez()
end)

------------------------------------------------------------------ rozbłyski scenki
local function rozblysk(rodzic: Instance, srodek: Vector3, kolor: Color3, rozmiar: number, kier: Vector3?)
	local p: Part
	if kier then
		-- płaski krąg w płaszczyźnie wiru (oś walca wzdłuż kierunku wiru)
		p = nowaCzesc("Rozblysk", Vector3.new(0.3, 1, 1), kolor, Enum.PartType.Cylinder)
		p.CFrame = CFrame.lookAt(srodek, srodek + kier) * CFrame.Angles(0, math.rad(90), 0)
	else
		p = nowaCzesc("Rozblysk", Vector3.new(0.6, 0.6, 0.6), kolor, Enum.PartType.Ball)
		p.CFrame = CFrame.new(srodek)
	end
	p.Transparency = 0.15
	local l = Instance.new("PointLight")
	l.Color = kolor
	l.Range = math.max(10, rozmiar * 2)
	l.Brightness = 5
	l.Parent = p
	p.Parent = rodzic
	local info = TweenInfo.new(0.7, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	local koniec = if kier then Vector3.new(0.3, rozmiar, rozmiar) else Vector3.new(rozmiar, rozmiar, rozmiar)
	TweenService:Create(p, info, { Size = koniec, Transparency = 1 }):Play()
	TweenService:Create(l, info, { Brightness = 0 }):Play()
	local a = Instance.new("Attachment")
	a.Parent = p
	local e = Instance.new("ParticleEmitter")
	e.Rate = 0
	e.Color = ColorSequence.new(kolor)
	e.LightEmission = 1
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.45), NumberSequenceKeypoint.new(1, 0) })
	e.Speed = NumberRange.new(8, 16)
	e.SpreadAngle = Vector2.new(180, 180)
	e.Lifetime = NumberRange.new(0.5, 0.9)
	e.Parent = a
	e:Emit(if kier then 60 else 30)
end

------------------------------------------------------------------ scenka odblokowania
local nScenek = 0
local function scenka()
	if scenkaTrwa then
		return
	end
	scenkaTrwa = true
	kontener:SetAttribute(PO.atrybut_scenki, true)
	local folder = Instance.new("Folder")
	folder.Name = "TeleportPortalScenka"
	folder.Parent = workspace
	local kam = workspace.CurrentCamera
	local zapis: { cf: CFrame, fokus: CFrame }? = nil
	local banerPokazany = false
	local ok, blad = pcall(function()
		local cel = punktGemu()
		local postac = gracz.Character
		local korzen = postac and postac:FindFirstChild("HumanoidRootPart")
		local hum = postac and postac:FindFirstChildOfClass("Humanoid")
		if not cel or not korzen or not korzen:IsA("BasePart") then
			return
		end
		local wir = v3(PO.wir)
		local kierW = v3(PO.kier_wiru)
		-- krótki najazd tylko wtedy, gdy kamera jest za graczem (bez walki, chmur i innych scenek)
		local ujecie: CFrame? = nil
		if kam and hum and kam.CameraType == Enum.CameraType.Custom and kam.CameraSubject == hum then
			zapis = { cf = kam.CFrame, fokus = kam.Focus }
			local srodek = (cel + wir) / 2
			ujecie = CFrame.lookAt(srodek + kierW * PO.ujecie_odl + Vector3.new(0, PO.ujecie_wys, 0), srodek)
			kam.CameraType = Enum.CameraType.Scriptable
		end
		local start = korzen.Position + Vector3.new(0, 2.5, 0)
		local gem = nowyGem("GemLot")
		gem.CFrame = CFrame.new(start)
		gem.Parent = folder
		local czas = PO.scenka_s
		local t0 = os.clock()
		local wlozony, zapalony = false, false
		while true do
			local t = os.clock() - t0
			if ujecie and zapis then
				local a = if t < 0.5 then wygladz(t / 0.5) elseif t > czas - 0.5 then 1 - wygladz((t - czas + 0.5) / 0.5) else 1
				kam.CFrame = zapis.cf:Lerp(ujecie, a)
			end
			local u = math.clamp((t - 0.25) / 0.9, 0, 1)
			if u < 1 then
				local p = start:Lerp(cel, wygladz(u)) + Vector3.new(0, math.sin(u * math.pi) * 3, 0)
				gem.CFrame = CFrame.new(p) * CFrame.Angles(t * 6, t * 4, 0)
			elseif not wlozony then
				wlozony = true
				gem:Destroy()
				pokazGem(true)
				rozblysk(folder, cel, KOLOR_GEMU, 5)
			end
			if not zapalony and t >= 1.35 then
				zapalony = true
				kontener:SetAttribute(PO.atrybut_scenki, false) -- cząsteczki wiru jaśnieją (pakiet miasteczka)
				rozblysk(folder, wir, WIR_JASNY, PO.promien_wiru * 2.3, kierW)
			end
			if not banerPokazany and t >= 1.5 then
				banerPokazany = true
				pokazBaner(T.odblokowany, T.odblokowany_podpis)
			end
			if t >= czas then
				break
			end
			RunService.RenderStepped:Wait()
		end
	end)
	-- sprzątanie przy każdym wyjściu: kamera wraca za gracza
	local z = zapis
	if z and kam then
		kam.CFrame = z.cf
		kam.Focus = z.fokus
		local h = gracz.Character and gracz.Character:FindFirstChildOfClass("Humanoid")
		if h then
			kam.CameraSubject = h
		end
		kam.CameraType = Enum.CameraType.Custom
	end
	task.delay(1.2, function()
		folder:Destroy()
	end)
	kontener:SetAttribute(PO.atrybut_scenki, false)
	scenkaTrwa = false
	odswiez()
	if not banerPokazany then
		pokazBaner(T.odblokowany, T.odblokowany_podpis)
	end
	nScenek += 1
	kontener:SetAttribute("ScenkiPortalu", nScenek)
	kontener:SetAttribute("OstatniBaner", "odblokowany")
	if not ok then
		warn(PREFIKS .. "scenka portalu: " .. tostring(blad))
	end
end

------------------------------------------------------------------ baner gemu (po scenie bramy, walce i awansie)
local function spokoj(): boolean
	local kam = workspace.CurrentCamera
	local h = gracz.Character and gracz.Character:FindFirstChildOfClass("Humanoid")
	if not kam or not h or kam.CameraType ~= Enum.CameraType.Custom or kam.CameraSubject ~= h then
		return false
	end
	for _, n in PO.ekrany_przed_banerem do
		local g = ekrany:FindFirstChild(n)
		if g and g:IsA("ScreenGui") and g.Enabled then
			return false
		end
	end
	return true
end

local function banerGemu()
	task.wait(1)
	local B = PO.brama_po_strazniku
	-- 22.12.2026 (film walk): czas liczony od chwili spokoju, nie od wygranej u serwera — przy dłuższej walce
	-- czekaj_s mijało jeszcze na arenie i baner gemu wchodził na baner Strażnika, zanim ruszyła scena bramy
	local spokojOd = nil
	local spokojnie, ostatnio = 0, os.clock()
	while spokojnie < PO.baner_gemu_czekaj_max_s and gracz.Parent do
		local bk = workspace:FindFirstChild(B.kontener)
		local st = bk and bk:GetAttribute(B.atrybut)
		local teraz = os.clock()
		if spokoj() then
			spokojOd = spokojOd or teraz
			spokojnie += teraz - ostatnio
			if st ~= "sekwencja" and not (st == "czeka" and teraz - spokojOd < B.czekaj_s) then
				break
			end
		else
			spokojOd = nil
		end
		ostatnio = teraz
		task.wait(0.25)
	end
	pokazBaner(T.gem, T.gem_podpis, KOLOR_GEMU)
	kontener:SetAttribute("OstatniBaner", "gem")
end

------------------------------------------------------------------ strzałka do gniazda (D-287, Karol 16.12.2026)
--[[ Pytanie 222 (wariant a): gem zostaje w gnieździe portalu, ale gracz, który wrócił z Lasu z gemem (atrybut
	PO.atrybut_gemu), a portalu jeszcze nie otworzył, widzi nad gniazdem skaczącą strzałkę z podpisem „GEM SOCKET”;
	gdy gniazdo jest poza kadrem — strzałkę przy krawędzi ekranu (jak znacznik poradnika). Tylko w miasteczku (bliżej
	niż PO.strzalka.zasieg od gniazda), nie w walce, scenkach ani przy kamerze skryptowej. Atrybut kontenera
	StrzalkaGniazda (tylko u tego klienta) = czy strzałka jest pokazana — dla prób. ]]
local ST = if type(PO.strzalka) == "table" then PO.strzalka else {}
local ST_ZASIEG = tonumber(ST.zasieg) or 260
local ST_NAD = tonumber(ST.nad) or 6.5
local ST_PX = tonumber(ST.px) or 64
local ST_BRZEG = tonumber(ST.brzeg_px) or 56

local kotwicaStrzalki = nowaCzesc("KotwicaStrzalki", Vector3.new(0.2, 0.2, 0.2), KOLOR_GEMU)
kotwicaStrzalki.Transparency = 1
kotwicaStrzalki.Parent = lokalne
-- AlwaysOnTop: gniazdo widać przez budynki; ZrzutyBezNaWierzchu (próby) wyłącza to — zrzuty Studio pomijają takie GUI
local znacznikGniazda = Instance.new("BillboardGui")
znacznikGniazda.Name = "StrzalkaGniazda"
znacznikGniazda.Adornee = kotwicaStrzalki
znacznikGniazda.AlwaysOnTop = kontener:GetAttribute("ZrzutyBezNaWierzchu") ~= true
znacznikGniazda.LightInfluence = 0
znacznikGniazda.ResetOnSpawn = false
znacznikGniazda.MaxDistance = ST_ZASIEG + 60
znacznikGniazda.Size = UDim2.fromOffset(ST_PX * 3.2, ST_PX * 1.9)
znacznikGniazda.Enabled = false
znacznikGniazda.Parent = ekrany

local function strzalkaObraz(rodzic: Instance, nazwa: string, rozmiar: number): GuiObject
	-- grafika strzałki z zestawu Candy (ten sam grot co w poradniku); bez zestawu — złoty trójkąt z napisu
	local img = Instance.new("ImageLabel")
	img.Name = nazwa
	img.BackgroundTransparency = 1
	img.Size = UDim2.fromOffset(rozmiar, rozmiar * 0.84)
	img.Parent = rodzic
	local zapas = Instance.new("TextLabel")
	zapas.Name = "Zapas"
	zapas.BackgroundTransparency = 1
	zapas.Size = UDim2.fromScale(1, 1)
	zapas.Font = Enum.Font.LuckiestGuy
	zapas.Text = "▼"
	zapas.TextScaled = true
	zapas.TextColor3 = ZLOTO
	zapas.Parent = img
	obrys(zapas, 3)
	return img
end
local grotZnacznika = strzalkaObraz(znacznikGniazda, "Strzalka", ST_PX)
grotZnacznika.AnchorPoint = Vector2.new(0.5, 1)
grotZnacznika.Position = UDim2.fromScale(0.5, 1)
local podpisZnacznika = Instance.new("Frame")
podpisZnacznika.Name = "Podpis"
podpisZnacznika.AnchorPoint = Vector2.new(0.5, 0)
podpisZnacznika.Position = UDim2.fromScale(0.5, 0)
podpisZnacznika.Size = UDim2.fromOffset(ST_PX * 3, ST_PX * 0.62)
podpisZnacznika.BackgroundColor3 = KREMOWY
podpisZnacznika.Parent = znacznikGniazda
do
	local r = Instance.new("UICorner")
	r.CornerRadius = UDim.new(0.5, 0)
	r.Parent = podpisZnacznika
	obrys(podpisZnacznika, 3)
	local t = napis("Tekst", podpisZnacznika, TUSZ, 30)
	t.Font = Enum.Font.LuckiestGuy
	t.AnchorPoint = Vector2.new(0.5, 0.5)
	t.Position = UDim2.fromScale(0.5, 0.52)
	t.Size = UDim2.fromScale(0.86, 0.66)
	t.Text = if type(T.strzalka) == "string" then T.strzalka else "GEM SOCKET"
end
local brzegStrzalki = strzalkaObraz(gui, "StrzalkaBrzeg", ST_BRZEG)
brzegStrzalki.AnchorPoint = Vector2.new(0.5, 0.5)
brzegStrzalki.Visible = false
task.spawn(function()
	-- zestaw Candy (Shared.CandyKit Pawła): grafika grotu; bez niego zostaje trójkąt z napisu
	local ok, Kit = pcall(function()
		return require(game:GetService("ReplicatedStorage"):WaitForChild("Shared", 20):WaitForChild("CandyKit", 20))
	end)
	local g = ok and type(Kit) == "table" and Kit.Male and Kit.Male.StrzalkaDol
	if type(g) == "table" and type(g[1]) == "string" and g[1] ~= "" then
		local prop = if tonumber(g[2]) and tonumber(g[3]) then g[3] / g[2] else 0.84
		for _, img in { grotZnacznika, brzegStrzalki } do
			(img :: ImageLabel).Image = g[1]
			img.Size = UDim2.fromOffset(img.Size.X.Offset, img.Size.X.Offset * prop)
			local z = img:FindFirstChild("Zapas")
			if z then
				z:Destroy()
			end
		end
	end
end)

local function strzalkaPotrzebna(): (boolean, Vector3?)
	if gracz:GetAttribute(PO.atrybut_gemu) ~= true or odblokowany() or scenkaTrwa then
		return false, nil
	end
	local cel = punktGemu()
	local postac = gracz.Character
	local korzen = postac and postac:FindFirstChild("HumanoidRootPart")
	if not cel or not korzen or not korzen:IsA("BasePart") then
		return false, nil
	end
	local d = Vector2.new(korzen.Position.X - cel.X, korzen.Position.Z - cel.Z).Magnitude
	if d > ST_ZASIEG then
		return false, nil
	end
	local kam = workspace.CurrentCamera
	if not kam or kam.CameraType == Enum.CameraType.Scriptable then
		return false, nil
	end
	for _, n in PO.ekrany_przed_banerem do
		local e = ekrany:FindFirstChild(n)
		if e and e:IsA("ScreenGui") and e.Enabled then
			return false, nil
		end
	end
	return true, cel
end

local strzalkaPokazana = false
RunService.Heartbeat:Connect(function()
	local jest, cel = strzalkaPotrzebna()
	if jest ~= strzalkaPokazana then
		strzalkaPokazana = jest
		znacznikGniazda.Enabled = jest
		kontener:SetAttribute("StrzalkaGniazda", jest)
	end
	if not jest or not cel then
		brzegStrzalki.Visible = false
		return
	end
	local t = os.clock()
	kotwicaStrzalki.Position = cel + Vector3.new(0, ST_NAD, 0)
	znacznikGniazda.StudsOffsetWorldSpace = Vector3.new(0, math.abs(math.sin(t * 3)) * 0.9, 0)
	-- gniazdo poza kadrem: strzałka przy krawędzi, grotem w stronę gniazda
	local kam = workspace.CurrentCamera
	local v, naEkranie = kam:WorldToViewportPoint(kotwicaStrzalki.Position)
	local vp = kam.ViewportSize
	local wKadrze = naEkranie and v.Z > 0 and v.X > 0 and v.X < vp.X and v.Y > 0 and v.Y < vp.Y
	if wKadrze or vp.X <= 0 then
		brzegStrzalki.Visible = false
		return
	end
	local srodek = vp / 2
	local kier = Vector2.new(v.X, v.Y) - srodek
	if v.Z < 0 then
		kier = -kier
	end
	if kier.Magnitude < 1 then
		kier = Vector2.new(0, 1)
	end
	kier = kier.Unit
	local m = ST_BRZEG
	local sx = (srodek.X - m) / math.max(math.abs(kier.X), 1e-3)
	local sy = (srodek.Y - m) / math.max(math.abs(kier.Y), 1e-3)
	local poz = srodek + kier * math.min(sx, sy) + kier * (math.sin(t * 6) * 6)
	brzegStrzalki.Position = UDim2.fromOffset(poz.X, poz.Y)
	brzegStrzalki.Rotation = math.deg(math.atan2(kier.Y, kier.X)) - 90
	brzegStrzalki.Visible = true
end)

------------------------------------------------------------------ sygnały
local sy = kontener:WaitForChild("Sygnaly")
local k = sy:FindFirstChild("KomunikatPortalu")
if k and k:IsA("BindableEvent") then
	k.Event:Connect(function(tekst: any)
		if type(tekst) == "string" and tekst ~= "" then
			komunikat(tekst)
		end
	end)
end

local zd = kontener:WaitForChild("Zdalne")
local ev = zd:FindFirstChild("Portal")
if not (ev and ev:IsA("RemoteEvent")) then
	warn(PREFIKS .. "brak Zdalne/Portal — gem i gniazdo bez obrazu")
	return
end
ev.OnClientEvent:Connect(function(co: any)
	if co == "gem" then
		task.spawn(banerGemu)
	elseif co == "brak_gemu" then
		komunikat(T.brak_gemu)
	elseif co == "odblokowano" then
		task.spawn(scenka)
	end
end)
kontener:SetAttribute("KlientPortaluGotowy", true)
