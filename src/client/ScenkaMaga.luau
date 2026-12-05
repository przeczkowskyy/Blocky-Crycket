--!nonstrict
--[[
	ScenkaMaga — scenka maga przy zaklinaniu (Paweł 5.12.2026, D-238: „popraw animację maga jak najlepiej się da według
	ustaleń, zachowując kreskówkowy styl — ciemne cienkie kreski obwodu”). Woła ją KinoLosowania przy rodzaju "enchanter".

	Fazy w rytm bębna (T = czas bębna, domyślnie 3,3 s):
	  0–0,6 s   zapowiedź — mag unosi kostur, iskry spiralą ściągają się do kryształu; prawdziwy model przedmiotu
	            opada i kładzie się w kręgu run na ladzie;
	  0,6–1,8 s kanał     — mag celuje kosturem, wygięty promień z kryształu w przedmiot, kulki energii płyną po
	            promieniu, runy unoszą się z kręgu, przedmiot błyska w coraz szybszym rytmie;
	  1,8–T     napięcie  — trzy kule w kolorach rzadkości zaklęć krążą coraz szybciej, słupy światła z kręgu, mag się
	            pochyla i drży, kamera drży; tuż przed końcem kule wpadają w przedmiot;
	  wynik     odsłonięcie — rozbłysk (KinoLosowania), przedmiot staje pionowo w aurze koloru rzadkości, mag cieszy się
	            (od Epic podskakuje, słup światła).
	Styl: kreskówkowy — części efektów mają cienki ciemny obrys (Highlight), promień ma ciemną obwódkę (drugi Beam pod
	spodem), krąg run ma ciemne krawędzie (UIStroke).

	Mag: NPC Karola (Workspace/NpcLokalni, rig z Workspace/NpcGra) jest tylko u klienta i animuje go KlientNpc. Na czas
	scenki oryginał jest ukryty (LocalTransparencyModifier), a gra jego kopia w folderze scenki, którą sterujemy sami —
	pliki i rig Karola zostają nietknięte. Wizualia scenki Karola (folder KuzniaScenka_enchanter) są na ten czas
	ukryte, jej dźwięki grają dalej. Wszystko lokalne, bez kolizji i promieni.
]]
local RS = game:GetService("ReplicatedStorage")

local SM = {}

local CIEMNY = Color3.fromRGB(34, 16, 52) -- kolor kresek obrysu
local MAGIA = Color3.fromRGB(176, 124, 255)
local MAGIA_JASNA = Color3.fromRGB(226, 204, 255)
local SND_SHINE = "rbxassetid://130378474223829"
local SND_CHARGE = "rbxassetid://94077390731779"

local okIkon, Icons = pcall(function()
	return require(RS:WaitForChild("Shared"):WaitForChild("SkillTreeIcons"))
end)
local function grafika(n: string): string?
	local v = okIkon and type(Icons) == "table" and Icons[n] or nil
	return if type(v) == "string" and v ~= "" then v else nil
end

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
	radosc = { UpperTorso = { 4, 0, 0 }, Head = { 10, 0, 8 }, LeftUpperArm = { 30, 0, -140 }, LeftLowerArm = { 22, 0, 0 },
		LeftHand = { 0, 0, 0 }, RightUpperArm = { 30, 0, 26 }, RightLowerArm = { 52, 0, 0 }, RightHand = { 8, 0, 0 } },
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

local function runa(rodzic: Instance, x: number, y: number, rozm: number, kolor: Color3, obrot: number): Frame
	local f = Instance.new("Frame")
	f.AnchorPoint = Vector2.new(0.5, 0.5)
	f.Position = UDim2.fromScale(x, y)
	f.Size = UDim2.fromScale(rozm, rozm)
	f.Rotation = obrot
	f.BackgroundColor3 = kolor
	f.BorderSizePixel = 0
	local st = Instance.new("UIStroke")
	st.Thickness = 3
	st.Color = CIEMNY
	st.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	st.Parent = f
	-- kreska w środku runy (wygląda jak znak)
	local k = Instance.new("Frame")
	k.AnchorPoint = Vector2.new(0.5, 0.5)
	k.Position = UDim2.fromScale(0.5, 0.5)
	k.Size = UDim2.fromScale(0.18, 0.7)
	k.BackgroundColor3 = CIEMNY
	k.BorderSizePixel = 0
	k.Parent = f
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
	local zew = Instance.new("Frame")
	zew.Name = "Zewn"
	zew.AnchorPoint = Vector2.new(0.5, 0.5)
	zew.Position = UDim2.fromScale(0.5, 0.5)
	zew.Size = UDim2.fromScale(1, 1)
	zew.BackgroundTransparency = 1
	zew.Parent = skala
	pierscien(zew, 0.95, 14, MAGIA)
	pierscien(zew, 0.66, 8, MAGIA)
	for i = 0, 7 do
		local a = i * math.pi / 4
		runa(zew, 0.5 + math.cos(a) * 0.405, 0.5 + math.sin(a) * 0.405, 0.075, MAGIA_JASNA, math.deg(a) + 45)
	end
	local wew = Instance.new("Frame")
	wew.Name = "Wewn"
	wew.AnchorPoint = Vector2.new(0.5, 0.5)
	wew.Position = UDim2.fromScale(0.5, 0.5)
	wew.Size = UDim2.fromScale(0.62, 0.62)
	wew.BackgroundTransparency = 1
	wew.Parent = skala
	-- gwiazda: trzy pręty przez środek, z ciemną kreską
	for i = 0, 2 do
		local b = Instance.new("Frame")
		b.AnchorPoint = Vector2.new(0.5, 0.5)
		b.Position = UDim2.fromScale(0.5, 0.5)
		b.Size = UDim2.fromScale(0.95, 0.035)
		b.Rotation = i * 60
		b.BackgroundColor3 = MAGIA
		b.BorderSizePixel = 0
		local st = Instance.new("UIStroke")
		st.Thickness = 3
		st.Color = CIEMNY
		st.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
		st.Parent = b
		b.Parent = wew
	end
	pierscien(wew, 0.3, 6, MAGIA_JASNA)
	return p, skala, zew, wew
end

------------------------------------------------------------ unosząca się runa (billboard)
local function wznoszacaRuna(s, poz: Vector3)
	local kot = Instance.new("Attachment")
	kot.WorldPosition = poz
	kot.Parent = s.m.kotwicaFx
	local b = Instance.new("BillboardGui")
	b.Size = UDim2.fromScale(0.42, 0.42)
	b.LightInfluence = 0
	b.Adornee = kot
	b.Parent = kot
	local f = runa(b, 0.5, 0.5, 0.7, MAGIA_JASNA, 45)
	table.insert(s.m.runy, { kot = kot, f = f, t0 = os.clock(), x0 = poz })
end

------------------------------------------------------------ START
-- s = stan KinoLosowania (folder, kotwica, czas, wstrzas); dane z okna (przedmiot, slot, kolory); modelPrzedmiotu z Kina
function SM.start(s, dane, modelPrzedmiotu): boolean
	local l = lada()
	local org = znajdzMaga()
	if not l then
		return false
	end
	local m: any = { runy = {}, kulki = {}, slupy = {}, kule = {}, ukryte = {}, guiUkryte = {}, poza = {}, impuls = -1,
		ostatniaRuna = 0, ostatniaKulka = 0, wynikT = nil }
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

	local fx = Instance.new("Model")
	fx.Name = "EfektyMaga"
	fx.Parent = folder
	m.fx = fx
	obrys(fx)
	local kf = czesc(fx, "KotwicaFx", Vector3.new(0.1, 0.1, 0.1), MAGIA)
	kf.Transparency = 1
	kf.CFrame = CFrame.new(m.srodek)
	m.kotwicaFx = kf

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

	-- poświata kryształu i promień
	if m.krysztal then
		local a0 = Instance.new("Attachment")
		a0.Name = "Promien0"
		a0.Parent = m.krysztal
		m.a0 = a0
		local pw = czesc(fx, "Poswiata", Vector3.new(0.3, 0.3, 0.3), MAGIA_JASNA, Enum.PartType.Ball)
		pw.Transparency = 0.15
		m.poswiata = pw
	end
	local a1 = Instance.new("Attachment")
	a1.Name = "Promien1"
	a1.Parent = kf
	a1.WorldPosition = m.srodek + Vector3.new(0, 0.28, 0)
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
		m.promienie = { promien("Obrys", CIEMNY, 0.46, 0, 0), promien("Rdzen", MAGIA, 0.32, 1, 0.5),
			promien("Srodek", Color3.new(1, 1, 1), 0.11, 2, 0.8) }
	end

	-- przedmiot gracza leży w kręgu
	local mod, jest = modelPrzedmiotu(dane.przedmiot, dane.slot)
	if mod and jest then
		m.orient = mod:GetPivot().Rotation
		m.skala = mod:GetScale()
		mod:ScaleTo(m.skala * 0.82)
		m.przedmiot = mod
		m.obrysP = obrys(mod, MAGIA, 1)
		mod.Parent = folder
		local _, r = mod:GetBoundingBox()
		m.grubosc = math.min(r.X, r.Z) -- po położeniu: wysokość nad blatem
	end

	-- kule w kolorach rzadkości zaklęć (faza napięcia)
	local kolory = if type(dane.kolory) == "table" and #dane.kolory > 0 then dane.kolory
		else { Color3.fromRGB(120, 220, 110), Color3.fromRGB(90, 170, 255), Color3.fromRGB(200, 110, 255) }
	for i = 1, 3 do
		local k = czesc(fx, "Kula" .. i, Vector3.new(0.42, 0.42, 0.42), kolory[(i - 1) % #kolory + 1], Enum.PartType.Ball)
		k.Transparency = 1
		local at0 = Instance.new("Attachment")
		at0.Position = Vector3.new(0, 0.13, 0)
		at0.Parent = k
		local at1 = Instance.new("Attachment")
		at1.Position = Vector3.new(0, -0.13, 0)
		at1.Parent = k
		local tr = Instance.new("Trail")
		tr.Attachment0, tr.Attachment1 = at0, at1
		tr.Color = ColorSequence.new(k.Color)
		tr.Lifetime = 0.22
		tr.LightEmission = 0.6
		tr.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.1), NumberSequenceKeypoint.new(1, 1) })
		tr.Enabled = false
		tr.Parent = k
		table.insert(m.kule, { p = k, tr = tr, faza = (i - 1) * math.pi * 2 / 3 })
	end
	-- słupy światła na obwodzie kręgu
	for i = 0, 5 do
		local a = i * math.pi / 3 + math.pi / 6
		local sl = czesc(fx, "Slup" .. i, Vector3.new(0.01, 0.22, 0.22), MAGIA, Enum.PartType.Cylinder)
		sl.Transparency = 1
		table.insert(m.slupy, { p = sl, a = a })
	end
	-- kulki energii (iskry wciągane do kryształu, potem płynące po promieniu)
	for i = 1, 10 do
		local k = czesc(fx, "Kulka" .. i, Vector3.new(0.2, 0.2, 0.2), MAGIA_JASNA, Enum.PartType.Ball)
		k.Transparency = 1
		table.insert(m.kulki, { p = k, t0 = -10 })
	end
	-- iskry wokół przedmiotu (aura po wyniku)
	local at = Instance.new("Attachment")
	at.Parent = kf
	at.WorldPosition = m.srodek + Vector3.new(0, 1.55, 0)
	local iskry = Instance.new("ParticleEmitter")
	iskry.Texture = grafika("KuzniaIskra") or "rbxasset://textures/particles/sparkles_main.dds"
	iskry.Rate = 0
	iskry.Lifetime = NumberRange.new(0.6, 1)
	iskry.Speed = NumberRange.new(0.6, 1.6)
	iskry.SpreadAngle = Vector2.new(180, 180)
	iskry.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.32), NumberSequenceKeypoint.new(1, 0) })
	iskry.Rotation = NumberRange.new(0, 360)
	iskry.RotSpeed = NumberRange.new(-120, 120)
	iskry.LightEmission = 0.7
	iskry.LightInfluence = 0
	iskry.Parent = at
	m.iskryAury = iskry

	dzwiek(kf, SND_CHARGE, 0.35, 0.9)
	return true
end

------------------------------------------------------------ KROK (co klatkę)
local function cel(s, t: number): (string, number)
	-- poza docelowa i szybkość dojścia do niej
	local T = s.czas
	local m = s.m
	if m.wynikT then
		return "radosc", 9
	elseif t < 0.6 then
		return "unies", 7
	elseif t < 1.8 then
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
	for _, n in KOSCI do
		local mot = m.motory[n]
		if mot then
			local p = m.poza[n]
			local rx, ry, rz = p[1], p[2], p[3]
			-- ruchy dodatkowe: oddech, drganie kostura w kanale, drżenie w napięciu, falowanie lewej dłoni
			if n == "UpperTorso" then
				rx += math.sin(t * 2.2) * 1.2
			end
			if nazwa == "kanal" and (n == "RightHand" or n == "LeftLowerArm") then
				rx += math.sin(t * 9) * 3
			elseif nazwa == "napiecie" then
				local x = math.clamp((t - 1.8) / math.max(s.czas - 2.1, 0.3), 0, 1)
				rx += (math.random() - 0.5) * (1 + 3 * x)
			elseif nazwa == "unies" and n == "LeftLowerArm" then
				rx += math.sin(t * 14) * 8
			end
			mot.Transform = CFrame.fromOrientation(math.rad(rx), math.rad(ry), math.rad(rz))
		end
	end
	-- podskok z radości (od Epic wyżej)
	if m.kopia and m.wynikT then
		local tw = os.clock() - m.wynikT
		local wys = if m.mocna then 0.7 else 0.25
		local h = if tw < 0.9 then math.abs(math.sin(tw * math.pi / 0.45)) * wys * (1 - tw / 0.9) else 0
		(m.kopia.PrimaryPart :: BasePart).CFrame = m.korzenCF + Vector3.new(0, h, 0)
	end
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
	local tw = if wyn then os.clock() - m.wynikT else 0

	-- krąg: rośnie na starcie, kręci się (szybciej w napięciu), znika po wyniku
	local wej = backOut(math.clamp((t - 0.15) / 0.45, 0, 1))
	local zan = if wyn then 1 - gladko(tw / 0.5) else 1
	m.kragSkala.Size = UDim2.fromScale(wej * zan, wej * zan)
	local predk = 40 + 160 * gladko((t - 1.8) / math.max(T - 1.8, 0.3))
	m.kat = (m.kat or 0) + dt * predk
	m.kragZew.Rotation = m.kat
	m.kragWew.Rotation = -m.kat * 1.6
	m.krag.SurfaceGui.Brightness = 1.4 + (if t > 0.6 then 0.8 + math.sin(t * 10) * 0.3 else 0)

	-- przedmiot: opada i kładzie się w kręgu (0–0.6 s), po wyniku staje pionowo i unosi się
	local mod = m.przedmiot
	if mod then
		local plasko = CFrame.new(sr + Vector3.new(0, (m.grubosc or 0.3) * 0.5 + 0.06, 0)) * m.obrotLady
			* CFrame.Angles(0, 0, math.rad(90)) * m.orient
		local x = math.clamp(t / 0.55, 0, 1)
		local spad = (1 - x) ^ 2 * 2.6
		local odbicie = if x >= 1 then math.max(0, math.sin((t - 0.55) * 18) * 0.08 * (1 - (t - 0.55) / 0.3)) else 0
		local cf = plasko + Vector3.new(0, spad + math.max(odbicie, 0), 0)
		if wyn then
			local u = backOut(math.clamp(tw / 0.5, 0, 1))
			local pion = CFrame.new(sr + Vector3.new(0, 1.55 + math.sin(tw * 2) * 0.08, 0)) * CFrame.Angles(0, tw * 1.4, 0) * m.orient
			cf = plasko:Lerp(pion, math.clamp(u, 0, 1.1))
			if tw < 0.5 then
				mod:ScaleTo(m.skala * (0.82 + 0.18 * math.clamp(u, 0, 1.1)))
			end
		end
		mod:PivotTo(cf)
		-- świecenie przedmiotu: rośnie w kanale, błyski w rosnącym rytmie
		if not wyn and m.obrysP then
			local x2 = math.clamp((t - 0.6) / math.max(T - 0.6, 0.3), 0, 1)
			local rytm = 2.2 + 9 * x2 * x2 -- błysków na sekundę
			m.faza = (m.faza or 0) + dt * rytm
			local b = 1 - (m.faza % 1)
			local baza = if t > 0.6 then 0.78 - 0.3 * x2 else 1
			m.obrysP.FillTransparency = math.clamp(baza - b * b * 0.45 * math.min(1, (t - 0.6) * 3), 0.05, 1)
		end
	end

	-- kryształ: poświata ładuje się w zapowiedzi, pulsuje w kanale
	if m.poswiata and m.krysztal then
		local p = m.poswiata
		local r = if wyn then math.max(0, 0.7 * (1 - tw / 0.3)) elseif t < 0.6 then 0.2 + 0.7 * gladko(t / 0.6)
			else 0.7 + math.sin(t * 12) * 0.12
		p.Size = Vector3.new(r, r, r)
		p.Transparency = if r < 0.05 then 1 else 0.15
		p.CFrame = CFrame.new(m.krysztal.Position)
	end

	-- promień: włącza się w 0,6 s z dźwiękiem, falujący łuk, gaśnie przy wyniku
	if m.promienie then
		local on = t >= 0.6 and not wyn
		if on and not m.promienWl then
			m.promienWl = true
			dzwiek(m.kotwicaFx, SND_SHINE, 0.3, 1.25)
			s.wstrzas = math.max(s.wstrzas, 0.06)
		end
		local w = if on then math.clamp((t - 0.6) / 0.12, 0, 1) else 0
		w *= 1 + math.sin(t * 22) * 0.12
		-- łuk: z kryształu lekko do przodu, do przedmiotu z góry (punkty kontrolne jak w bezier niżej)
		local krzywa = 0.9 + math.sin(t * 3.1) * 0.3
		m.a0.WorldAxis = m.przod or Vector3.new(0, 0, -1)
		m.a1.WorldAxis = Vector3.new(0, 1, 0)
		for _, pr in m.promienie do
			pr.b.Enabled = w > 0
			pr.b.Width0 = pr.szer * w * 0.8
			pr.b.Width1 = pr.szer * w
			pr.b.CurveSize0 = krzywa
			pr.b.CurveSize1 = -krzywa
		end
		m.krzywa = krzywa
	end

	-- kulki: spirala do kryształu (zapowiedź), potem płyną po promieniu do przedmiotu
	if m.krysztal then
		local kp = m.krysztal.Position
		local teraz = os.clock()
		if not wyn then
			if t < 0.6 then
				for i, k in m.kulki do
					local u = math.clamp(t / 0.6, 0, 1)
					local r = 1.6 * (1 - u)
					local a = i * 0.63 + t * 9
					k.p.Transparency = if u >= 1 then 1 else 0
					k.p.Position = kp + Vector3.new(math.cos(a) * r, math.sin(i * 1.7) * r * 0.6, math.sin(a) * r)
				end
			elseif t - m.ostatniaKulka > 0.09 then
				m.ostatniaKulka = t
				local wolna = nil
				for _, k in m.kulki do
					if teraz - k.t0 > 0.42 then
						wolna = k
						break
					end
				end
				if wolna then
					wolna.t0 = teraz
				end
			end
		end
		if t >= 0.6 then
			local p1 = m.a1.WorldPosition
			local kr = m.krzywa or 1.1
			for _, k in m.kulki do
				local u = (teraz - k.t0) / 0.4
				if u >= 0 and u <= 1 and not wyn then
					k.p.Transparency = 0
					k.p.Position = bezier(kp, kp + (m.przod or Vector3.zero) * kr, p1 + Vector3.new(0, kr, 0), p1, u)
				else
					k.p.Transparency = 1
				end
			end
		end
	end

	-- runy unoszą się z kręgu
	if t > 0.6 and not wyn and t - m.ostatniaRuna > 0.22 then
		m.ostatniaRuna = t
		local a = math.random() * math.pi * 2
		wznoszacaRuna(s, sr + Vector3.new(math.cos(a) * 1.4, 0.1, math.sin(a) * 1.4))
	end
	for i = #m.runy, 1, -1 do
		local r = m.runy[i]
		local u = (os.clock() - r.t0) / 1.1
		if u >= 1 then
			r.kot:Destroy()
			table.remove(m.runy, i)
		else
			r.kot.WorldPosition = r.x0 + Vector3.new(0, u * 1.8, 0)
			r.f.BackgroundTransparency = u * u
			r.f.Rotation = 45 + u * 180
		end
	end

	-- kule rzadkości krążą coraz szybciej (napięcie), przed końcem wpadają w przedmiot
	local x3 = (t - 1.8) / math.max(T - 1.8, 0.3)
	for _, k in m.kule do
		if t < 1.8 or wyn then
			k.p.Transparency = 1
			k.tr.Enabled = false
		else
			local zbieg = gladko((t - (T - 0.3)) / 0.3)
			local r = 1.25 * (1 - zbieg)
			k.kat = (k.kat or k.faza) + dt * (4 + 12 * math.clamp(x3, 0, 1))
			local h = 0.45 + math.sin(k.kat * 2 + k.faza) * 0.18
			k.p.Position = sr + Vector3.new(math.cos(k.kat) * r, h * (1 - zbieg) + 0.3 * zbieg, math.sin(k.kat) * r)
			k.p.Transparency = if zbieg >= 1 then 1 else 0
			k.tr.Enabled = zbieg < 1
			local wk = math.clamp((t - 1.8) / 0.25, 0, 1)
			k.p.Size = Vector3.new(0.42, 0.42, 0.42) * wk
		end
	end
	-- słupy światła z kręgu
	for i, sl in m.slupy do
		local wys = 0
		if not wyn and t > 1.8 then
			wys = 2.4 * gladko((t - 1.8 - i * 0.05) / 0.4) * (1 + math.sin(t * 16 + i) * 0.08)
		elseif wyn then
			wys = math.max(0, 2.4 * (1 - tw / 0.25))
		end
		local p = sl.p
		p.Transparency = if wys < 0.05 then 1 else 0.2
		p.Size = Vector3.new(math.max(wys, 0.01), 0.22, 0.22)
		local poz = sr + Vector3.new(math.cos(sl.a) * 1.62, wys / 2 + 0.05, math.sin(sl.a) * 1.62)
		p.CFrame = CFrame.new(poz) * CFrame.Angles(0, 0, math.rad(90))
	end
	-- kamera drży coraz mocniej w napięciu
	if not wyn and t > 1.8 then
		s.wstrzas = math.max(s.wstrzas, 0.015 + 0.05 * math.clamp(x3, 0, 1))
	end
	-- wielki słup światła od Epic po wyniku
	if m.slupWyniku then
		local u = tw / 1.3
		m.slupWyniku.Transparency = math.clamp(0.1 + u, 0, 1)
		local sz = 2.2 * (1 - u * 0.5)
		m.slupWyniku.Size = Vector3.new(16, sz, sz)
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
	if m.obrysP then
		m.obrysP.FillColor = kol
		m.obrysP.FillTransparency = 0.55
	end
	if m.iskryAury then
		m.iskryAury.Color = ColorSequence.new(kol)
		m.iskryAury.Rate = if mocna then 22 else 10
	end
	local sw = Instance.new("PointLight")
	sw.Color = kol
	sw.Range = if mocna then 12 else 8
	sw.Brightness = if mocna then 3 else 1.6
	sw.Parent = m.kotwicaFx
	if mocna then
		local sl = czesc(m.fx, "SlupWyniku", Vector3.new(16, 2.2, 2.2), kol, Enum.PartType.Cylinder)
		sl.CFrame = CFrame.new(m.srodek + Vector3.new(0, 8, 0)) * CFrame.Angles(0, 0, math.rad(90))
		sl.Transparency = 0.1
		m.slupWyniku = sl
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
