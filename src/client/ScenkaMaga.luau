--!nonstrict
--[[
	ScenkaMaga — scenka maga przy zaklinaniu (Paweł 5.12.2026, D-238: „popraw animację maga jak najlepiej się da według
	ustaleń, zachowując kreskówkowy styl — ciemne cienkie kreski obwodu”). Woła ją KinoLosowania przy rodzaju "enchanter".

	Wygląd w stylu Candy Sky (D-265; Paweł 11.12: „Wgraj je do gry, żeby kucie i enchant działy się w nowych
	wnętrzach”) przeniesiony z jego podglądu swiat/enchant_candy/scenka.luau: turkusowa poświata kryształu, fioletowy
	wir z pierścieniem, magentowy krąg run z pentagramem, promień magenta z obwódką zwężający się przy przedmiocie,
	kulki energii po promieniu, magentowe runy, słup światła z liniami pędu, trzy kule z ogonami krążące wokół
	przedmiotu; w wyniku biały błysk, promienie i krążek w kolorze rzadkości, fala na ladzie, gwiazdki, mag pokazuje
	kciuk w górę. Efekty z puli części (EfektyScenekCandy) — bez tworzenia części co klatkę, bez cząsteczek, jedno
	światło.

	Fazy w rytm bębna (T = czas bębna, domyślnie 3,3 s):
	  0–0,6 s   zapowiedź — mag unosi kostur, fioletowy wir ściąga się do kryształu; prawdziwy model przedmiotu spada
	            i zawisa ukośnie nad kręgiem run na ladzie;
	  0,6–1,8 s kanał     — mag celuje kosturem, wygięty promień z kryształu w przedmiot, kulki energii płyną po
	            promieniu, runy unoszą się wokół kręgu, przedmiot błyska w coraz szybszym rytmie;
	  1,8–T     napięcie  — promień gaśnie, słup światła z kręgu, przedmiot staje pionowo i wiruje coraz szybciej, trzy
	            kule w kolorach rzadkości zaklęć krążą coraz ciaśniej; mag się pochyla i drży, kamera drży; tuż przed
	            końcem kule wpadają w przedmiot;
	  wynik     odsłonięcie — rozbłysk (KinoLosowania i tu), przedmiot pionowo w aurze koloru rzadkości, mag pokazuje
	            kciuk (od Epic podskakuje wyżej i stoi słup światła w kolorze rzadkości).
	Kadr: przedmiot i efekty nad ladą — dół ekranu zostaje dla bębna z OknaLosowania.

	Mag: NPC Karola (Workspace/NpcLokalni, rig z Workspace/NpcGra) jest tylko u klienta i animuje go KlientNpc. Na czas
	scenki oryginał jest ukryty (LocalTransparencyModifier), a gra jego kopia w folderze scenki, którą sterujemy sami —
	pliki i rig Karola zostają nietknięte. Wizualia scenki Karola (folder KuzniaScenka_enchanter) są na ten czas
	ukryte, jej dźwięki grają dalej. Wszystko lokalne, bez kolizji i promieni.
]]
local RS = game:GetService("ReplicatedStorage")

local okFx, Fx = pcall(function()
	return require(script.Parent:WaitForChild("EfektyScenekCandy", 5))
end)
if not okFx or type(Fx) ~= "table" then
	warn("[ScenkaMaga] brak modułu EfektyScenekCandy: " .. tostring(Fx))
	Fx = nil
end

local SM = {}

local CIEMNY = Color3.fromHex("3A1850") -- kolor kresek obrysu (jak we wzorze Candy)
local MAGENTA = Color3.fromHex("FF4FD8")
local FIOLET = Color3.fromHex("A65BFF")
local FIOLET_J = Color3.fromHex("E2C6FF")
local TURKUS = Color3.fromHex("5CF2FF")
local BIEL = Color3.new(1, 1, 1)
local ZLOTO_J = Color3.fromHex("FFF2B0")
local SND_SHINE = "rbxassetid://130378474223829"
local SND_CHARGE = "rbxassetid://94077390731779"
local Z, K = 0.6, 1.8 -- koniec zapowiedzi i koniec kanału (s)

------------------------------------------------------------ pozy maga (stopnie, Motor6D.Transform = fromOrientation)
-- Oś X: + = ramię do przodu i w górę, tułów do tyłu, głowa w górę. Kostur leży wzdłuż −Z prawej dłoni, więc jego kąt
-- do poziomu = RightUpperArm + RightLowerArm + RightHand (90 = pionowo w górę).
local POZY = {
	spocz = { UpperTorso = { 0, 0, 0 }, Head = { 0, 0, 0 }, LeftUpperArm = { 0, 0, -6 }, LeftLowerArm = { 12, 0, 0 },
		LeftHand = { 0, 0, 0 }, RightUpperArm = { 10, 0, 8 }, RightLowerArm = { 80, 0, 0 }, RightHand = { 0, 0, 0 } },
	unies = { UpperTorso = { 7, 0, 0 }, Head = { 18, 0, 0 }, LeftUpperArm = { 128, 0, -30 }, LeftLowerArm = { 40, 0, 0 },
		LeftHand = { 0, 0, 0 }, RightUpperArm = { 140, 0, 12 }, RightLowerArm = { 15, 0, 0 }, RightHand = { -65, 0, 0 } },
	-- kanał i napięcie: kostur pochylony nad przedmiotem (75° i 70°), kryształ wisi nad kręgiem, czar spływa z góry
	kanal = { UpperTorso = { -8, 0, 0 }, Head = { -14, 0, 0 }, LeftUpperArm = { 78, 0, -24 }, LeftLowerArm = { 24, 0, 0 },
		LeftHand = { 0, 0, 0 }, RightUpperArm = { 86, 0, -10 }, RightLowerArm = { 10, 0, 0 }, RightHand = { -21, 0, 0 } },
	napiecie = { UpperTorso = { -14, 0, 0 }, Head = { -18, 0, 0 }, LeftUpperArm = { 94, 0, -14 }, LeftLowerArm = { 8, 0, 0 },
		LeftHand = { 0, 0, 0 }, RightUpperArm = { 98, 0, -8 }, RightLowerArm = { 4, 0, 0 }, RightHand = { -32, 0, 0 } },
	szarp = { UpperTorso = { 9, 0, 0 }, Head = { 20, 0, 0 }, LeftUpperArm = { 150, 0, -36 }, LeftLowerArm = { 10, 0, 0 },
		LeftHand = { 0, 0, 0 }, RightUpperArm = { 160, 0, 10 }, RightLowerArm = { 6, 0, 0 }, RightHand = { -76, 0, 0 } },
	-- wynik: kciuk w górę (wzór Candy Pawła)
	kciuk = { UpperTorso = { 5, 0, 0 }, Head = { 10, 0, 10 }, LeftUpperArm = { 62, 0, -32 }, LeftLowerArm = { 88, 0, 0 },
		LeftHand = { 0, 0, 0 }, RightUpperArm = { 14, 0, 10 }, RightLowerArm = { 70, 0, 0 }, RightHand = { 0, 0, 0 } },
}
local KOSCI = { "UpperTorso", "Head", "LeftUpperArm", "LeftLowerArm", "LeftHand", "RightUpperArm", "RightLowerArm", "RightHand" }

------------------------------------------------------------ pomocnicze
local function czesc(rodzic: Instance, nazwa: string, rozmiar: Vector3, kolor: Color3, ksztalt: Enum.PartType?): Part
	local p = Instance.new("Part")
	p.Name = nazwa
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Material = Enum.Material.Neon
	p.Color = kolor
	p.Size = rozmiar
	p.Shape = ksztalt or Enum.PartType.Block
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Parent = rodzic
	return p
end

local function obrys(rodzic: Instance, wypelnienie: Color3?, przezr: number?): Highlight
	local h = Instance.new("Highlight")
	h.OutlineColor = CIEMNY
	h.OutlineTransparency = 0
	h.FillColor = wypelnienie or Color3.new(1, 1, 1)
	h.FillTransparency = przezr or 1
	h.DepthMode = Enum.HighlightDepthMode.Occluded
	h.Parent = rodzic
	return h
end

local function dzwiek(rodzic: Instance, id: string, glosnosc: number, tempo: number)
	local d = Instance.new("Sound")
	d.SoundId = id
	d.Volume = glosnosc
	d.PlaybackSpeed = tempo
	d.Parent = rodzic
	d:Play()
	d.Ended:Connect(function()
		d:Destroy()
	end)
end

local function gladko(x: number): number
	x = math.clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end

local function backOut(x: number): number
	x = math.clamp(x, 0, 1)
	return 1 + 2.7 * (x - 1) ^ 3 + 1.7 * (x - 1) ^ 2
end

local function odc(t: number, a: number, b: number): number
	return math.clamp((t - a) / (b - a), 0, 1)
end

local function hasz(i: number): number
	local x = math.sin(i * 12.9898 + 4.1414) * 43758.5453
	return x - math.floor(x)
end

-- punkt na krzywej Béziera promienia (te same punkty kontrolne co Beam)
local function bezier(p0: Vector3, c0: Vector3, c1: Vector3, p1: Vector3, u: number): Vector3
	local a = 1 - u
	return p0 * (a * a * a) + c0 * (3 * a * a * u) + c1 * (3 * a * u * u) + p1 * (u * u * u)
end

------------------------------------------------------------ mag (NPC Karola) i lada
local function znajdzMaga(): Model?
	local f = workspace:FindFirstChild("NpcLokalni")
	if not f then
		return nil
	end
	local m = f:FindFirstChild("Npc_sklep_magiczny")
	if m and m:IsA("Model") then
		return m
	end
	for _, c in f:GetChildren() do
		if c:IsA("Model") and c:GetAttribute("Npc") == "mag" then
			return c
		end
	end
	return nil
end

function SM.aktor(): Vector3?
	local m = znajdzMaga()
	return if m then m:GetPivot().Position else nil
end

local function lada(): BasePart?
	local m = workspace:FindFirstChild("MiasteczkoBazar")
	local g = m and m:FindFirstChild("SklepMagiczny")
	local l = g and g:FindFirstChild("Lada blat")
	return if l and l:IsA("BasePart") then l else nil
end

------------------------------------------------------------ krąg run na ladzie (SurfaceGui z ciemnymi krawędziami)
local function pierscien(rodzic: Instance, skala: number, grubosc: number, kolor: Color3)
	-- świecący pas z ciemnymi kreskami po obu stronach
	for _, w in { { skala + 0.018, 3, CIEMNY }, { skala, grubosc, kolor }, { skala - 0.018 - grubosc / 512, 3, CIEMNY } } do
		local f = Instance.new("Frame")
		f.AnchorPoint = Vector2.new(0.5, 0.5)
		f.Position = UDim2.fromScale(0.5, 0.5)
		f.Size = UDim2.fromScale(w[1], w[1])
		f.BackgroundTransparency = 1
		local c = Instance.new("UICorner")
		c.CornerRadius = UDim.new(0.5, 0)
		c.Parent = f
		local st = Instance.new("UIStroke")
		st.Thickness = w[2]
		st.Color = w[3]
		st.Parent = f
		f.Parent = rodzic
	end
end

-- znak runy jak we wzorze: pionowa kreska i jedna–dwie krótsze, z ciemną obwódką (wariant 0, 1, 2)
local function znak(rodzic: Instance, x: number, y: number, rozm: number, kolor: Color3, obrot: number, wariant: number): Frame
	local f = Instance.new("Frame")
	f.AnchorPoint = Vector2.new(0.5, 0.5)
	f.Position = UDim2.fromScale(x, y)
	f.Size = UDim2.fromScale(rozm, rozm)
	f.Rotation = obrot
	f.BackgroundTransparency = 1
	local function kreska(px: number, py: number, sx: number, sy: number, rot: number)
		local k = Instance.new("Frame")
		k.AnchorPoint = Vector2.new(0.5, 0.5)
		k.Position = UDim2.fromScale(px, py)
		k.Size = UDim2.fromScale(sx, sy)
		k.Rotation = rot
		k.BackgroundColor3 = kolor
		k.BorderSizePixel = 0
		local st = Instance.new("UIStroke")
		st.Thickness = 2
		st.Color = CIEMNY
		st.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
		st.Parent = k
		k.Parent = f
	end
	kreska(0.5, 0.5, 0.16, 1, 0)
	if wariant == 0 then
		kreska(0.72, 0.28, 0.15, 0.55, 45)
	elseif wariant == 1 then
		kreska(0.36, 0.25, 0.15, 0.7, -50)
		kreska(0.64, 0.25, 0.15, 0.7, 50)
	else
		kreska(0.72, 0.5, 0.45, 0.15, 0)
		kreska(0.92, 0.68, 0.15, 0.4, 0)
	end
	f.Parent = rodzic
	return f
end

local function zbudujKrag(folder: Instance, cf: CFrame, promien: number)
	local p = Instance.new("Part")
	p.Name = "KragRun"
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Transparency = 1
	p.Size = Vector3.new(promien * 2, 0.05, promien * 2)
	p.CFrame = cf
	p.Parent = folder
	local sg = Instance.new("SurfaceGui")
	sg.Face = Enum.NormalId.Top
	sg.SizingMode = Enum.SurfaceGuiSizingMode.FixedSize
	sg.CanvasSize = Vector2.new(512, 512)
	sg.LightInfluence = 0
	sg.Brightness = 1.6
	sg.ZOffset = 1
	sg.Adornee = p
	sg.Parent = p
	local skala = Instance.new("Frame")
	skala.Name = "Skala"
	skala.AnchorPoint = Vector2.new(0.5, 0.5)
	skala.Position = UDim2.fromScale(0.5, 0.5)
	skala.Size = UDim2.fromScale(0, 0)
	skala.BackgroundTransparency = 1
	skala.Parent = sg
	-- półprzezroczysty magentowy krążek pod runami
	local tlo = Instance.new("Frame")
	tlo.Name = "Tlo"
	tlo.AnchorPoint = Vector2.new(0.5, 0.5)
	tlo.Position = UDim2.fromScale(0.5, 0.5)
	tlo.Size = UDim2.fromScale(0.96, 0.96)
	tlo.BackgroundColor3 = MAGENTA
	tlo.BackgroundTransparency = 0.7
	tlo.BorderSizePixel = 0
	local tc = Instance.new("UICorner")
	tc.CornerRadius = UDim.new(0.5, 0)
	tc.Parent = tlo
	tlo.Parent = skala
	local zew = Instance.new("Frame")
	zew.Name = "Zewn"
	zew.AnchorPoint = Vector2.new(0.5, 0.5)
	zew.Position = UDim2.fromScale(0.5, 0.5)
	zew.Size = UDim2.fromScale(1, 1)
	zew.BackgroundTransparency = 1
	zew.Parent = skala
	pierscien(zew, 0.95, 16, MAGENTA)
	pierscien(zew, 0.71, 8, FIOLET_J)
	for i = 0, 11 do -- białe znaki run między pierścieniami
		local a = i * math.pi / 6
		znak(zew, 0.5 + math.cos(a) * 0.415, 0.5 + math.sin(a) * 0.415, 0.085, BIEL, math.deg(a) + 90, i % 3)
	end
	local wew = Instance.new("Frame")
	wew.Name = "Wewn"
	wew.AnchorPoint = Vector2.new(0.5, 0.5)
	wew.Position = UDim2.fromScale(0.5, 0.5)
	wew.Size = UDim2.fromScale(0.68, 0.68)
	wew.BackgroundTransparency = 1
	wew.Parent = skala
	-- pentagram: pięć prętów między co drugim wierzchołkiem, z ciemną kreską
	for i = 0, 4 do
		local a1 = math.rad(-90 + 72 * i)
		local a2 = math.rad(-90 + 72 * (i + 2))
		local x1, y1 = 0.5 + 0.5 * math.cos(a1), 0.5 + 0.5 * math.sin(a1)
		local x2, y2 = 0.5 + 0.5 * math.cos(a2), 0.5 + 0.5 * math.sin(a2)
		local b = Instance.new("Frame")
		b.AnchorPoint = Vector2.new(0.5, 0.5)
		b.Position = UDim2.fromScale((x1 + x2) / 2, (y1 + y2) / 2)
		b.Size = UDim2.fromScale(math.sqrt((x2 - x1) ^ 2 + (y2 - y1) ^ 2), 0.04)
		b.Rotation = math.deg(math.atan2(y2 - y1, x2 - x1))
		b.BackgroundColor3 = MAGENTA
		b.BorderSizePixel = 0
		local st = Instance.new("UIStroke")
		st.Thickness = 3
		st.Color = CIEMNY
		st.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
		st.Parent = b
		b.Parent = wew
	end
	return p, skala, zew, wew
end

------------------------------------------------------------ unosząca się runa (billboard, magenta z ciemną kreską)
local function wznoszacaRuna(s, poz: Vector3, wariant: number)
	local kot = Instance.new("Attachment")
	kot.WorldPosition = poz
	kot.Parent = s.m.kotwicaFx
	local b = Instance.new("BillboardGui")
	b.Size = UDim2.fromScale(0.05, 0.05)
	b.LightInfluence = 0
	b.Adornee = kot
	b.Parent = kot
	local f = znak(b, 0.5, 0.5, 0.8, MAGENTA, 0, wariant)
	table.insert(s.m.runy, { kot = kot, b = b, f = f, t0 = os.clock(), x0 = poz })
end

------------------------------------------------------------ START
-- s = stan KinoLosowania (folder, kotwica, czas, wstrzas); dane z okna (przedmiot, slot, kolory); modelPrzedmiotu z Kina
function SM.start(s, dane, modelPrzedmiotu): boolean
	local l = lada()
	local org = znajdzMaga()
	if not l or not Fx then
		return false
	end
	local m: any = { runy = {}, ukryte = {}, guiUkryte = {}, poza = {}, ostatniaRuna = 0, nrRuny = 0, wynikT = nil }
	s.m = m
	local folder = s.folder

	-- środek kręgu: na blacie lady naprzeciw maga
	local lCF = l.CFrame
	local x = 0
	if org then
		x = lCF:PointToObjectSpace(org:GetPivot().Position).X
	end
	local polX = l.Size.X / 2 - 1.7
	x = math.clamp(x, -polX, polX)
	local gora = lCF * CFrame.new(x, l.Size.Y / 2 + 0.03, 0)
	m.srodek = gora.Position
	m.obrotLady = lCF.Rotation
	s.kotwica.CFrame = CFrame.new(m.srodek + Vector3.new(0, 1.3, 0))

	-- efekty Candy: warstwa z ciemnym obrysem i warstwa poświat (pula części)
	m.fx = Fx.warstwa(folder, "EfektyMaga", CIEMNY)
	m.bl = Fx.warstwa(folder, "PoswiatyMaga", nil)
	local kf = czesc(m.fx.model, "KotwicaFx", Vector3.new(0.1, 0.1, 0.1), MAGENTA)
	kf.Transparency = 1
	kf.CFrame = CFrame.new(m.srodek)
	m.kotwicaFx = kf
	-- jedyne światło scenki: czar muska ladę (magenta → fiolet → kolor rzadkości)
	local la = Instance.new("Attachment")
	la.Parent = kf
	la.WorldPosition = m.srodek + Vector3.new(0, 2, 0)
	local pl = Instance.new("PointLight")
	pl.Range = 10
	pl.Brightness = 0
	pl.Shadows = false
	pl.Color = MAGENTA
	pl.Parent = la
	m.swiatlo = pl

	-- krąg run
	local krag, skala, zew, wew = zbudujKrag(folder, gora, 1.75)
	m.krag, m.kragSkala, m.kragZew, m.kragWew = krag, skala, zew, wew

	-- kopia maga
	if org then
		local kl = org:Clone()
		kl.Name = "MagScenka"
		for _, d in kl:GetDescendants() do
			if d:IsA("BillboardGui") or d:IsA("Script") or d:IsA("LocalScript") then
				d:Destroy()
			elseif d:IsA("BasePart") then
				d.LocalTransparencyModifier = 0
			end
		end
		m.motory = {}
		for _, d in kl:GetDescendants() do
			if d:IsA("Motor6D") then
				m.motory[d.Name] = d
			end
		end
		m.krysztal = kl:FindFirstChild("Krysztal", true)
		m.korzenCF = (kl.PrimaryPart :: BasePart).CFrame
		local pr = (m.srodek - m.korzenCF.Position) * Vector3.new(1, 0, 1)
		m.przod = if pr.Magnitude > 0.1 then pr.Unit else Vector3.new(0, 0, -1)
		m.kopia = kl
		kl.Parent = folder
		obrys(kl)
		-- oryginał znika na czas scenki (tylko u tego gracza)
		for _, d in org:GetDescendants() do
			if d:IsA("BasePart") then
				table.insert(m.ukryte, d)
			elseif d:IsA("BillboardGui") and d.Enabled then
				d.Enabled = false
				table.insert(m.guiUkryte, d)
			end
		end
		for _, n in KOSCI do
			local p = POZY.spocz[n]
			m.poza[n] = { p[1], p[2], p[3] }
		end
	end

	-- promień: cztery warstwy jak we wzorze (ciemna obwódka, magenta, jasny fiolet, biały rdzeń)
	if m.krysztal then
		local a0 = Instance.new("Attachment")
		a0.Name = "Promien0"
		a0.Parent = m.krysztal
		m.a0 = a0
	end
	local a1 = Instance.new("Attachment")
	a1.Name = "Promien1"
	a1.Parent = kf
	a1.WorldPosition = m.srodek + Vector3.new(0, 1.1, 0)
	m.a1 = a1
	if m.a0 then
		local function promien(nazwa, kolor, szer, z, swieci)
			local b = Instance.new("Beam")
			b.Name = nazwa
			b.Attachment0, b.Attachment1 = m.a0, a1
			b.Color = ColorSequence.new(kolor)
			b.Transparency = NumberSequence.new(0)
			b.LightEmission = swieci
			b.LightInfluence = 0
			b.FaceCamera = true
			b.Segments = 24
			b.Width0, b.Width1 = 0, 0
			b.ZOffset = z
			b.Enabled = false
			b.Parent = kf
			return { b = b, szer = szer }
		end
		m.promienie = { promien("Obrys", CIEMNY, 0.5, 0, 0), promien("Rdzen", MAGENTA, 0.36, 0.01, 0.4),
			promien("Jasny", FIOLET_J, 0.17, 0.02, 0.6), promien("Srodek", BIEL, 0.06, 0.03, 0.9) }
	end

	-- przedmiot gracza zawisa nad kręgiem (broń ukośnie jak miecz we wzorze, reszta tylko lekko pochylona)
	local mod, jest = modelPrzedmiotu(dane.przedmiot, dane.slot)
	if mod and jest then
		m.orient = mod:GetPivot().Rotation
		m.skala = mod:GetScale()
		mod:ScaleTo(m.skala * 0.82)
		m.przedmiot = mod
		m.obrysP = obrys(mod, MAGENTA, 1)
		mod.Parent = folder
	end
	local bronie = RS:FindFirstChild("BronieKlas")
	local bron = bronie ~= nil and type(dane.przedmiot) == "string" and bronie:FindFirstChild(dane.przedmiot) ~= nil
		and dane.slot ~= "OffHand"
	m.fi0 = math.rad(if bron then 150 else 20)
	m.hW, m.fiW, m.spinW = 1.1, m.fi0, 0

	-- kolory trzech kul (rzadkości zaklęć z okna)
	m.kolory = if type(dane.kolory) == "table" and #dane.kolory > 0 then dane.kolory
		else { Color3.fromRGB(120, 220, 110), Color3.fromRGB(90, 170, 255), Color3.fromRGB(200, 110, 255) }

	dzwiek(kf, SND_CHARGE, 0.35, 0.9)
	return true
end

------------------------------------------------------------ KROK (co klatkę)
local function cel(s, t: number): (string, number)
	-- poza docelowa i szybkość dojścia do niej
	local T = s.czas
	local m = s.m
	if m.wynikT then
		return "kciuk", 9
	elseif t < Z then
		return "unies", 7
	elseif t < K then
		return "kanal", 16
	elseif t < T - 0.28 then
		return "napiecie", 8
	end
	return "szarp", 18
end

local function ustawMaga(s, t: number, dt: number)
	local m = s.m
	if not m.motory then
		return
	end
	local nazwa, szyb = cel(s, t)
	local docel = POZY[nazwa]
	local w = 1 - math.exp(-szyb * dt)
	for _, n in KOSCI do
		local d = docel[n]
		local p = m.poza[n]
		for i = 1, 3 do
			p[i] += (d[i] - p[i]) * w
		end
	end
	local tw = if m.wynikT then os.clock() - m.wynikT else 0
	for _, n in KOSCI do
		local mot = m.motory[n]
		if mot then
			local p = m.poza[n]
			local rx, ry, rz = p[1], p[2], p[3]
			-- ruchy dodatkowe: oddech, drganie kostura w kanale, drżenie w napięciu, falowanie lewej dłoni, kciuk podryguje
			if n == "UpperTorso" then
				rx += math.sin(t * 2.2) * 1.2
			end
			if nazwa == "kanal" and (n == "RightHand" or n == "LeftLowerArm") then
				rx += math.sin(t * 9) * 3
			elseif nazwa == "napiecie" then
				local x = math.clamp((t - K) / math.max(s.czas - K - 0.3, 0.3), 0, 1)
				rx += (math.random() - 0.5) * (1 + 3 * x)
			elseif nazwa == "unies" and n == "LeftLowerArm" then
				rx += math.sin(t * 14) * 8
			elseif nazwa == "kciuk" and n == "LeftLowerArm" and tw > 0.55 then
				rx += math.sin(tw * 7) * 4
			end
			mot.Transform = CFrame.fromOrientation(math.rad(rx), math.rad(ry), math.rad(rz))
		end
	end
	-- podskok z radości (od Epic wyżej)
	if m.kopia and m.wynikT then
		local wys = if m.mocna then 0.7 else 0.25
		local h = if tw < 0.9 then math.abs(math.sin(tw * math.pi / 0.45)) * wys * (1 - tw / 0.9) else 0
		(m.kopia.PrimaryPart :: BasePart).CFrame = m.korzenCF + Vector3.new(0, h, 0)
	end
end

-- przedmiot (jak miecz we wzorze): spada i zawisa ukośnie nad kręgiem, w napięciu staje pionowo i wiruje coraz
-- szybciej, w wyniku hamuje i unosi się na wysokość najazdu kamery (KinoLosowania celuje w środek kręgu + 1,5)
local function ramkaPrzedmiotu(s, m, t: number, wyn: boolean, tw: number): (CFrame, Vector3)
	local T = s.czas
	local h, fi, spin
	if wyn then
		local u = odc(tw, 0, 0.6)
		h = m.hW + (1.55 - m.hW) * backOut(u) + math.sin(tw * 2.6) * 0.08 * u
		fi = m.fiW * (1 - gladko(u * 1.4))
		spin = m.spinW + tw * 1.4
	elseif t < Z then
		local e = backOut(odc(t, 0.05, Z - 0.05))
		h = 1.1 + 2.6 * (1 - e)
		fi = m.fi0 + math.rad(25) * (1 - e)
		spin = 0
	elseif t < K then
		local u = odc(t, Z, K)
		h = 1.1 + 0.2 * u + math.sin(t * 5) * 0.06
		fi = m.fi0 - math.rad(12) * u + math.rad(3) * math.sin(t * 7)
		spin = 0
	else
		local u = (t - K) / math.max(T - K, 0.3)
		h = 1.3 + 0.2 * gladko(u * 2)
		fi = (m.fi0 - math.rad(12)) * (1 - gladko(u * 2.2))
		spin = if u < 1 then u * u * 18 else 18 + (u - 1) * 36
	end
	if not wyn then
		m.hW, m.fiW, m.spinW = h, fi, spin
	end
	local pos = m.srodek + Vector3.new(0, h, 0)
	local kam = m.fx.kam
	local cel = Vector3.new(kam.X, pos.Y, kam.Z)
	local baza = if (cel - pos).Magnitude > 0.05 then CFrame.lookAt(pos, cel) else CFrame.new(pos)
	return baza * CFrame.Angles(0, spin, 0) * CFrame.Angles(0, 0, fi), pos
end

function SM.krok(s, t: number, dt: number)
	local m = s.m
	if not m then
		return
	end
	local T = s.czas
	-- oryginał maga i wizualia scenki Karola ukryte (KlientNpc / KlientScenekKuzni co klatkę ustawiają swoje)
	for _, p in m.ukryte do
		p.LocalTransparencyModifier = 1
	end
	local kar = workspace:FindFirstChild("KuzniaScenka_enchanter")
	if kar then
		for _, d in kar:GetDescendants() do
			if d:IsA("BasePart") then
				d.LocalTransparencyModifier = 1
			elseif d:IsA("ParticleEmitter") or d:IsA("Light") or d:IsA("Beam") or d:IsA("Trail") then
				d.Enabled = false
			elseif d:IsA("BillboardGui") or d:IsA("SurfaceGui") then
				d.Enabled = false
			end
		end
	end
	ustawMaga(s, t, dt)

	local sr = m.srodek
	local wyn = m.wynikT ~= nil
	local teraz = os.clock()
	local tw = if wyn then teraz - m.wynikT else 0
	local fx, bl = m.fx, m.bl
	fx:klatka()
	bl:klatka()
	local prawo, doK = fx:osie(sr)
	local pl = m.swiatlo
	local jasnosc, barwa = 0, MAGENTA

	-- krąg: rośnie na starcie, kręci się (szybciej w napięciu), gaśnie chwilę po wyniku
	local wej = backOut(math.clamp((t - 0.15) / 0.45, 0, 1))
	local zan = if wyn then 1 - gladko((tw - 0.4) / 0.8) else 1
	m.kragSkala.Size = UDim2.fromScale(wej * zan, wej * zan)
	local predk = 40 + 160 * gladko((t - K) / math.max(T - K, 0.3))
	m.kat = (m.kat or 0) + dt * predk
	m.kragZew.Rotation = m.kat
	m.kragWew.Rotation = -m.kat * 1.6
	m.krag.SurfaceGui.Brightness = 1.4 + (if t > Z then 0.8 + math.sin(t * 10) * 0.3 else 0)
	if t > Z and not wyn then
		jasnosc = 0.5
	end

	-- przedmiot
	local cfP, mpos = ramkaPrzedmiotu(s, m, t, wyn, tw)
	local mod = m.przedmiot
	if mod then
		if wyn and tw < 0.5 then
			mod:ScaleTo(m.skala * (0.82 + 0.18 * math.clamp(backOut(tw / 0.5), 0, 1.1)))
		end
		mod:PivotTo(cfP * m.orient)
		-- świecenie przedmiotu: magenta w kanale i napięciu, błyski w rosnącym rytmie; po wyniku aura rzadkości
		if m.obrysP then
			if not wyn then
				local x2 = math.clamp((t - Z) / math.max(T - Z, 0.3), 0, 1)
				local rytm = 2.2 + 9 * x2 * x2 -- błysków na sekundę
				m.faza = (m.faza or 0) + dt * rytm
				local b = 1 - (m.faza % 1)
				local baza = if t > Z then 0.78 - 0.3 * x2 else 1
				m.obrysP.FillTransparency = math.clamp(baza - b * b * 0.45 * math.min(1, (t - Z) * 3), 0.05, 1)
			else
				m.obrysP.FillTransparency = 0.66 + 0.1 * math.sin(tw * 4)
			end
		end
	end

	-- kryształ kostura: turkusowa poświata ładuje się w zapowiedzi, fioletowy wir z pierścieniem ściąga się do niego
	local kr = m.krysztal
	local kp = if kr and kr.Parent then kr.Position else nil
	if kp then
		local ladow = if wyn then math.max(0, 1 - tw * 2) elseif t < Z then odc(t, 0.1, Z) else 1
		if ladow > 0.01 then
			fx:kula(kp, 0.55 + 0.35 * ladow + math.sin(t * 6) * 0.04, if wyn then ZLOTO_J else TURKUS)
		end
		if not wyn and t < Z + 0.3 then
			bl:kula(kp, 0.9 + 0.7 * ladow, FIOLET_J, 0.8)
		end
		if not wyn and t < Z + 0.2 then
			local u = odc(t, 0, Z + 0.2)
			for i = 0, 11 do
				local a = t * 7.5 + i * 0.52
				local r = 1.7 * (1 - u) + 0.35
				fx:kula(kp + Vector3.new(math.cos(a) * r, (i / 11 - 0.5) * 1.3 * (1 - u), math.sin(a) * r), 0.24 - i * 0.008,
					if i % 3 == 0 then MAGENTA else FIOLET)
			end
			bl:pierscien(CFrame.new(kp) * CFrame.Angles(math.rad(70), t * 3, 0), 1.0 + 0.6 * (1 - u), 0.1, FIOLET, 0.1, true)
		end
	end

	-- kanał: promień z kryształu w przedmiot (gaśnie na początku napięcia), kulki energii, poświata celu, runy
	local kan = if wyn or t < Z then 0 else gladko(odc(t, Z, Z + 0.2)) * (1 - gladko(odc(t, K, K + 0.35)))
	if m.promienie then
		if kan > 0.01 and not m.promienWl then
			m.promienWl = true
			dzwiek(m.kotwicaFx, SND_SHINE, 0.3, 1.25)
			s.wstrzas = math.max(s.wstrzas, 0.06)
		end
		local puls = 1 + math.sin(t * 7) * 0.08
		local krzywa = 0.9 + math.sin(t * 3.1) * 0.3
		m.a0.WorldAxis = m.przod or Vector3.new(0, 0, -1)
		m.a1.WorldAxis = Vector3.yAxis
		m.a1.WorldPosition = mpos
		local przezr = NumberSequence.new(math.clamp(1 - kan, 0, 1))
		for _, pr in m.promienie do
			pr.b.Enabled = kan > 0.01
			if kan > 0.01 then
				pr.b.Width0 = pr.szer * puls * (0.4 + 0.6 * kan)
				pr.b.Width1 = pr.szer * puls * (0.4 + 0.6 * kan) * 0.55 -- zwęża się przy przedmiocie, żeby go nie zasłaniać
				pr.b.CurveSize0 = krzywa
				pr.b.CurveSize1 = -krzywa
				pr.b.Transparency = przezr
			end
		end
		if kan > 0.01 and kp then
			local c0 = kp + (m.przod or Vector3.zero) * krzywa
			local c1 = mpos + Vector3.new(0, krzywa, 0)
			for i = 0, 6 do -- kulki energii płynące po promieniu
				local u = ((t * 1.6) + i / 7) % 1
				fx:kula(bezier(kp, c0, c1, mpos, u), (0.26 + 0.08 * math.sin(i + t * 9)) * kan, if i % 2 == 0 then BIEL else FIOLET_J)
			end
			bl:kula(mpos, 1.0 + 0.12 * math.sin(t * 6), MAGENTA, 1 - 0.4 * kan)
			jasnosc = math.max(jasnosc, 0.7 * kan)
		end
	end
	if kan > 0.3 and t - m.ostatniaRuna > 0.2 then
		m.ostatniaRuna = t
		m.nrRuny += 1
		local a = hasz(m.nrRuny) * math.pi * 2
		wznoszacaRuna(s, sr + prawo * (math.cos(a) * 2.1) + doK * (math.sin(a) * 1.2) + Vector3.new(0, 0.35, 0), m.nrRuny % 3)
	end

	-- napięcie: słup światła z liniami pędu, trzy kule z ogonami krążą coraz szybciej i ciaśniej wokół przedmiotu
	if (not wyn and t > K - 0.1) or (wyn and tw < 0.15) then
		local u = if wyn then 1 else odc(t, K - 0.1, T)
		local wys = 8 * gladko(u * 1.6)
		if wys > 0.2 then
			bl:slup(sr, wys, 3.6, FIOLET, 0.86)
			bl:slup(sr, wys, 1.5, FIOLET_J, 0.8)
			for i = 0, 7 do
				local a = i * 0.785 + t * 1.5
				local v = (t * 2.2 + hasz(i + 3)) % 1
				bl:blok(CFrame.new(sr + Vector3.new(math.cos(a) * 1.75, 0.5 + v * wys * 0.8, math.sin(a) * 1.75)),
					Vector3.new(0.08, 0.9, 0.08), BIEL, 0.1)
			end
		end
		local zbieg = if wyn then 1 else gladko(odc(t, T - 0.25, T))
		if zbieg < 1 then
			local r = (1.8 - 0.9 * u) * (1 - zbieg)
			local w = 4 + 14 * u * u
			local wk = odc(t, K, K + 0.25)
			local nach = CFrame.lookAt(Vector3.zero, -doK) * CFrame.Angles(math.rad(22), 0, math.rad(-12))
			for k = 1, 3 do
				local kol = m.kolory[(k - 1) % #m.kolory + 1]
				for j = 0, 5 do
					local a = (t - K) * w + (k - 1) * 2.094 - j * 0.16
					local p = mpos + nach:VectorToWorldSpace(Vector3.new(math.cos(a) * r, 0, math.sin(a) * r))
					if j == 0 then
						fx:kula(p, 0.82 * wk, kol)
						fx:kula(p + (-prawo * 0.14 + Vector3.new(0, 0.14, 0) + doK * 0.3) * wk, 0.26 * wk, BIEL)
					else
						bl:kula(p, (0.66 - j * 0.08) * wk, kol, 0.1 + j * 0.15)
					end
				end
			end
		end
		jasnosc, barwa = 0.8, FIOLET
		if not wyn then -- kamera drży coraz mocniej
			s.wstrzas = math.max(s.wstrzas, 0.015 + 0.05 * math.clamp((t - K) / math.max(T - K, 0.3), 0, 1))
		end
	end

	-- wynik: biały błysk, promienie i krążek w kolorze rzadkości za przedmiotem, poświata, fala na ladzie, gwiazdki
	if wyn then
		local kol = m.kol or ZLOTO_J
		local jas = kol:Lerp(BIEL, 0.55)
		local mocna = m.mocna == true
		if tw < 0.35 then
			bl:kula(mpos, 1 + tw * 22, BIEL, gladko(tw / 0.35))
		end
		local e = backOut(odc(tw, 0.05, 0.55)) * (if mocna then 1 else 0.75)
		local zanik = if mocna then odc(tw, 1.6, 2.6) else odc(tw, 0.9, 1.6)
		local tlo = bl:doKamery(mpos) * CFrame.new(0, 0, 1.2) -- promienie tuż za przedmiotem
		if zanik < 1 then
			for i = 0, 15 do
				local a = 2 * math.pi * i / 16 + tw * 0.35
				local dl = (if i % 2 == 0 then 4.4 else 3.0) * e * (1 + 0.06 * math.sin(tw * 5 + i))
				if dl > 0.2 then
					local c = tlo * CFrame.Angles(0, 0, a)
					local kk = if i % 2 == 0 then kol else jas
					bl:blok(c * CFrame.new(0, 0.8 + dl * 0.3, 0), Vector3.new(0.62, dl * 0.6, 0.04), kk, 0.25 + 0.75 * zanik)
					bl:blok(c * CFrame.new(0, 0.8 + dl * 0.8, 0), Vector3.new(0.26, dl * 0.4, 0.04), kk, 0.45 + 0.55 * zanik)
				end
			end
			bl:krazek(tlo * CFrame.Angles(math.rad(90), 0, 0), 2.2 * e, 0.04, jas, 0.35 + 0.65 * zanik)
			bl:kula(mpos, 2.6 * e, jas, 0.65 + 0.35 * zanik)
		end
		local fu = odc(tw, 0, 0.8)
		if fu < 1 then -- fala na ladzie
			bl:pierscien(CFrame.new(sr + Vector3.new(0, 0.08, 0)), 1 + 2.6 * gladko(fu), 0.16, kol, gladko(fu), true)
		end
		local ile = if mocna then 14 else 9
		local ramka = bl:doKamery(mpos)
		for i = 0, ile - 1 do
			local u = tw - hasz(i) * 0.5
			if u > 0 then
				local a = hasz(i + 20) * 2 * math.pi
				local rr = 1.6 + hasz(i + 40) * 2.4
				local p = mpos + ramka:VectorToWorldSpace(Vector3.new(math.cos(a) * rr, math.sin(a) * rr * 0.8, 0.6))
					+ Vector3.new(0, u * 0.35, 0)
				local mig = 0.55 + 0.45 * math.abs(math.sin(u * 5 + i))
				bl:gwiazdka(p, (0.45 + hasz(i + 60) * 0.5) * mig * math.min(1, u * 5), if i % 3 == 0 then BIEL else jas,
					math.rad(hasz(i + 80) * 40))
			end
		end
		if mocna then -- słup światła w kolorze rzadkości (Epic i wyżej)
			local u = tw / 1.3
			if u < 1 then
				bl:slup(sr, 8, 2.2 * (1 - u * 0.5), kol, math.clamp(0.45 + u * 0.55, 0, 1))
			end
		end
		jasnosc = (if mocna then 3 else 1.6) * (1 - 0.5 * odc(tw, 0.3, 1.5))
		barwa = kol
	end
	fx:koniec()
	bl:koniec()
	pl.Brightness = jasnosc
	pl.Color = barwa

	-- runy unoszą się i znikają
	for i = #m.runy, 1, -1 do
		local r = m.runy[i]
		local u = (teraz - r.t0) / 1.3
		if u >= 1 then
			r.kot:Destroy()
			table.remove(m.runy, i)
		else
			r.kot.WorldPosition = r.x0 + Vector3.new(0, u * 2.6, 0)
			local d = 0.6 * math.sin(u * math.pi) + 0.05
			r.b.Size = UDim2.fromScale(d, d)
		end
	end
end

------------------------------------------------------------ WYNIK
function SM.wynik(s, kol: Color3, mocna: boolean)
	local m = s.m
	if not m or m.wynikT then
		return
	end
	m.wynikT = os.clock()
	m.mocna = mocna
	m.kol = kol
	if m.obrysP then
		m.obrysP.FillColor = kol
		m.obrysP.FillTransparency = 0.6
	end
	if m.swiatlo then
		m.swiatlo.Range = if mocna then 12 else 8
	end
	for _, pr in m.promienie or {} do
		pr.b.Enabled = false
	end
end

------------------------------------------------------------ SPRZĄTANIE (folder scenki usuwa KinoLosowania)
function SM.sprzataj(s)
	local m = s.m
	if not m then
		return
	end
	for _, p in m.ukryte do
		if p.Parent then
			p.LocalTransparencyModifier = 0
		end
	end
	for _, g in m.guiUkryte do
		if g.Parent then
			g.Enabled = true
		end
	end
	s.m = nil
end

return SM
