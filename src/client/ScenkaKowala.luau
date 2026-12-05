--!nonstrict
--[[
	ScenkaKowala — kowal kuje przy FORGE (Paweł 5.12.2026: „tak jak ulepszaliśmy animację maga, ulepszmy animację
	kowala”; wzór: ScenkaMaga, D-238). Woła ją KinoLosowania przy rodzaju "kuznia". Układ z D-236 zostaje (Paweł wolał
	go od wersji „na kowadle”): chmurka z „?” nad kowadłem, po bębnie przedmiot obraca się nad kowadłem.

	Fazy w rytm bębna (T = czas bębna, domyślnie 3,3 s):
	  0–0,6 s    zamach — kowal unosi młot nad bark, sztaba na kowadle rozżarza się;
	  0,6–T-0,5  kucie  — uderzenia coraz szybciej (od 0,52 s do 0,21 s odstępu): przy każdym kreskówkowe iskry z ciemnym
	             obrysem, gwiazdka i pierścień uderzenia, „CLANG!”, sztaba się spłaszcza i jaśnieje, chmurka puchnie,
	             kamera drży; młot zostawia smugę przy zamachu w dół;
	  T-0,5–T    wielki zamach — młot wysoko nad głową, kowal drży z napięcia, sztaba mieni się kolorami rzadkości;
	  wynik      finałowe uderzenie razem z zatrzymaniem bębna (rozbłysk i przedmiot robi KinoLosowania), kowal wznosi
	             młot w górę; od Epic podskakuje.
	Styl: kreskówkowy — kowal, sztaba i iskry mają cienki ciemny obrys (Highlight), pierścień uderzenia i napis mają
	ciemną kreskę (UIStroke).

	Kowal: model Karola (Workspace/KowalProba/Kuznia/Kowal, klipy KlientKowala). Na czas scenki oryginał jest ukryty
	(LocalTransparencyModifier), a kuje jego kopia w folderze scenki sterowana tu kodem — pliki i rig Karola zostają
	nietknięte. Wizualia scenki Karola (folder KuzniaScenka_kuznia) są na ten czas ukryte, a jego stukot młota
	wyciszony (uderzenia grają tu, w rytm młota); dźwięki końca grają dalej. Wszystko lokalne, bez kolizji i promieni.
	Pozy: stopnie, Motor6D.Transform = fromOrientation; uderzenie i zamach z klipu „kucie” Karola (swiat/postacie/kowal.py),
	uderzenie dobrane kinematyką tak, by twarz obucha siadała na wierzchu sztaby blisko jej środka.
]]
local TS = game:GetService("TweenService")
local RS = game:GetService("ReplicatedStorage")

local SK = {}

local CIEMNY = Color3.fromRGB(40, 20, 12) -- kreska obrysu
local SND_KLANG = "rbxassetid://9125594711" -- metaliczne „klang” (Pro Sound Effects, darmowe w Creator Store)
local FONT = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
local ZAR = { Color3.fromRGB(120, 24, 16), Color3.fromRGB(232, 84, 24), Color3.fromRGB(255, 170, 60),
	Color3.fromRGB(255, 236, 170) }
local ISKRY = { Color3.fromRGB(255, 246, 200), Color3.fromRGB(255, 206, 80), Color3.fromRGB(255, 140, 40) }
local NAPISY = { "CLANG!", "CLINK!", "BANG!", "CLANG!" }

local okIkon, Icons = pcall(function()
	return require(RS:WaitForChild("Shared"):WaitForChild("SkillTreeIcons"))
end)
local function grafika(n: string): string?
	local v = okIkon and type(Icons) == "table" and Icons[n] or nil
	return if type(v) == "string" and v ~= "" then v else nil
end

------------------------------------------------------------ pozy kowala (stopnie; oś X: + = ręka w przód i w górę)
local POZY = {
	spocz = { UpperTorso = { 0, 0, 0 }, Head = { 0, 0, 0 }, LeftUpperArm = { 28, 0, -8 }, LeftLowerArm = { 42, 0, 0 },
		LeftHand = { 0, 0, 0 }, RightUpperArm = { 8, 0, 6 }, RightLowerArm = { 6, 0, 0 }, RightHand = { 0, 0, 0 } },
	gora = { UpperTorso = { 6, -8, 0 }, Head = { 4, 0, 0 }, LeftUpperArm = { 55, 0, 25 }, LeftLowerArm = { 55, 0, 0 },
		LeftHand = { -75, 0, 0 }, RightUpperArm = { 160, 0, -5 }, RightLowerArm = { 35, 0, 0 }, RightHand = { -10, 0, 0 } },
	wielka = { UpperTorso = { 13, -14, 0 }, Head = { 10, 0, 0 }, LeftUpperArm = { 55, 0, 25 }, LeftLowerArm = { 55, 0, 0 },
		LeftHand = { -75, 0, 0 }, RightUpperArm = { 176, 0, -4 }, RightLowerArm = { 22, 0, 0 }, RightHand = { -4, 0, 0 } },
	uderz = { UpperTorso = { -10, 12, 0 }, Head = { -8, 0, 0 }, LeftUpperArm = { 75, 0, 30 }, LeftLowerArm = { 65, 0, 0 },
		LeftHand = { -80, 0, 0 }, RightUpperArm = { 80, 0, -25 }, RightLowerArm = { 65, 0, 0 }, RightHand = { -80, 0, 0 } },
	radosc = { UpperTorso = { 6, 0, 0 }, Head = { 12, 0, 0 }, LeftUpperArm = { 30, 0, -40 }, LeftLowerArm = { 60, 0, 0 },
		LeftHand = { 0, 0, 0 }, RightUpperArm = { 172, 0, 24 }, RightLowerArm = { 12, 0, 0 }, RightHand = { 0, 0, 0 } },
}
local KOSCI = { "UpperTorso", "Head", "LeftUpperArm", "LeftLowerArm", "LeftHand", "RightUpperArm", "RightLowerArm", "RightHand" }
-- twarz obucha w pozie „uderz” względem korzenia kowala (pomiar kinematyki 5.12): na sztabie, 0,3 st od środka
local TRAFIENIE = Vector3.new(0.58, 1.16, -2.4)

------------------------------------------------------------ pomocnicze
local function gladko(x: number): number
	x = math.clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end

local function czesc(rodzic: Instance, nazwa: string, rozmiar: Vector3, kolor: Color3): Part
	local p = Instance.new("Part")
	p.Name = nazwa
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Material = Enum.Material.Neon
	p.Color = kolor
	p.Size = rozmiar
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Parent = rodzic
	return p
end

local function obrys(rodzic: Instance): Highlight
	local h = Instance.new("Highlight")
	h.OutlineColor = CIEMNY
	h.OutlineTransparency = 0
	h.FillTransparency = 1
	h.DepthMode = Enum.HighlightDepthMode.Occluded
	h.Parent = rodzic
	return h
end

local function dzwiek(rodzic: Instance, glosnosc: number, tempo: number)
	local d = Instance.new("Sound")
	d.SoundId = SND_KLANG
	d.Volume = glosnosc
	d.PlaybackSpeed = tempo
	d.RollOffMaxDistance = 60
	d.Parent = rodzic
	d:Play()
	task.delay(2.5, function()
		d:Destroy()
	end)
end

local function znajdzKowala(): Model?
	local k = workspace:FindFirstChild("KowalProba")
	local f = k and k:FindFirstChild("Kuznia")
	local m = f and f:FindFirstChild("Kowal")
	return if m and m:IsA("Model") then m else nil
end

function SK.aktor(): Vector3?
	local m = znajdzKowala()
	return if m then m:GetPivot().Position else nil
end

local function sztaba(): BasePart?
	local m = workspace:FindFirstChild("MiasteczkoBazar")
	local k = m and m:FindFirstChild("Kuznia")
	local w = k and k:FindFirstChild("Kowadlo")
	local s = w and w:FindFirstChild("Sztaba")
	return if s and s:IsA("BasePart") then s else nil
end

------------------------------------------------------------ efekty uderzenia
-- gwiazdka i pierścień uderzenia (BillboardGui, kreska ciemna)
local function blyskUderzenia(m, poz: Vector3, wielki: boolean)
	local kot = Instance.new("Attachment")
	kot.Parent = m.kotwicaFx
	kot.WorldPosition = poz
	local b = Instance.new("BillboardGui")
	b.Size = UDim2.fromScale(if wielki then 4.6 else 2.3, if wielki then 4.6 else 2.3)
	b.LightInfluence = 0
	b.AlwaysOnTop = false
	b.MaxDistance = 200
	b.Adornee = kot
	b.Parent = kot
	local pier = Instance.new("Frame")
	pier.AnchorPoint = Vector2.new(0.5, 0.5)
	pier.Position = UDim2.fromScale(0.5, 0.5)
	pier.Size = UDim2.fromScale(0.15, 0.15)
	pier.BackgroundTransparency = 1
	pier.Parent = b
	local rog = Instance.new("UICorner")
	rog.CornerRadius = UDim.new(0.5, 0)
	rog.Parent = pier
	local kreska = Instance.new("UIStroke")
	kreska.Thickness = if wielki then 7 else 5
	kreska.Color = Color3.fromRGB(255, 226, 140)
	kreska.Parent = pier
	local pod = Instance.new("Frame") -- ciemna obwódka pierścienia
	pod.AnchorPoint = Vector2.new(0.5, 0.5)
	pod.Position = UDim2.fromScale(0.5, 0.5)
	pod.Size = UDim2.new(1, 10, 1, 10)
	pod.BackgroundTransparency = 1
	pod.ZIndex = 0
	pod.Parent = pier
	local rog2 = rog:Clone()
	rog2.Parent = pod
	local kreska2 = Instance.new("UIStroke")
	kreska2.Thickness = 2
	kreska2.Color = CIEMNY
	kreska2.Parent = pod
	local gw: GuiObject
	local obraz = grafika("KuzniaRozblysk")
	if obraz then
		local il = Instance.new("ImageLabel")
		il.BackgroundTransparency = 1
		il.Image = obraz
		il.ImageColor3 = Color3.fromRGB(255, 236, 190)
		gw = il
	else
		local f = Instance.new("Frame")
		f.BackgroundColor3 = Color3.fromRGB(255, 240, 200)
		f.Rotation = 45
		gw = f
	end
	gw.AnchorPoint = Vector2.new(0.5, 0.5)
	gw.Position = UDim2.fromScale(0.5, 0.5)
	gw.Size = UDim2.fromScale(0.1, 0.1)
	gw.Rotation = math.random(0, 90)
	gw.ZIndex = 2
	gw.Parent = b
	local szybko = TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	TS:Create(pier, TweenInfo.new(0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = UDim2.fromScale(0.95, 0.95) }):Play()
	TS:Create(kreska, TweenInfo.new(0.3), { Transparency = 1, Thickness = 1 }):Play()
	TS:Create(kreska2, TweenInfo.new(0.3), { Transparency = 1 }):Play()
	TS:Create(gw, szybko, { Size = UDim2.fromScale(if wielki then 1 else 0.7, if wielki then 1 else 0.7) }):Play()
	task.delay(0.1, function()
		if gw:IsA("ImageLabel") then
			TS:Create(gw, TweenInfo.new(0.18), { ImageTransparency = 1 }):Play()
		else
			TS:Create(gw, TweenInfo.new(0.18), { BackgroundTransparency = 1 }):Play()
		end
	end)
	task.delay(0.4, function()
		kot:Destroy()
	end)
end

-- komiksowy napis „CLANG!”
local function napis(m, poz: Vector3, tekst: string, wielki: boolean)
	local kot = Instance.new("Attachment")
	kot.Parent = m.kotwicaFx
	kot.WorldPosition = poz
	local b = Instance.new("BillboardGui")
	b.Size = UDim2.fromScale(if wielki then 4.2 else 2.8, if wielki then 1.6 else 1.05)
	b.LightInfluence = 0
	b.AlwaysOnTop = true
	b.MaxDistance = 200
	b.Adornee = kot
	b.Parent = kot
	local t = Instance.new("TextLabel")
	t.AnchorPoint = Vector2.new(0.5, 0.5)
	t.Position = UDim2.fromScale(0.5, 0.5)
	t.Size = UDim2.fromScale(0.2, 0.2)
	t.BackgroundTransparency = 1
	t.Text = tekst
	t.FontFace = FONT
	t.TextScaled = true
	t.TextColor3 = if wielki then Color3.fromRGB(255, 246, 210) else Color3.fromRGB(255, 214, 64)
	t.Rotation = math.random(-14, 14)
	t.Parent = b
	local k = Instance.new("UIStroke")
	k.Thickness = if wielki then 4 else 3
	k.Color = CIEMNY
	k.Parent = t
	TS:Create(t, TweenInfo.new(0.22, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Size = UDim2.fromScale(1, 1) }):Play()
	local t0 = os.clock()
	table.insert(m.napisy, { kot = kot, t = t, k = k, t0 = t0, x0 = poz })
end

local function uderzenie(s, nr: number, wielki: boolean)
	local m = s.k
	local x = nr / math.max(#m.uderzenia, 1)
	-- miejsce trafienia z pomiaru kinematyki (pozycja obucha w tej klatce jeszcze się nie przeliczyła)
	local poz = m.trafienie + Vector3.new(0, 0.1, 0)
	dzwiek(m.zar or m.kotwicaFx, if wielki then 0.75 else 0.42 + 0.12 * x,
		(if wielki then 0.78 else 0.92 + 0.22 * x) + (math.random() - 0.5) * 0.06)
	-- iskry z KinoLosowania (cząsteczki) i kreskówkowe odłamki z obrysem
	if s.iskry then
		local kol = ISKRY[math.random(1, #ISKRY)]
		if not wielki and x > 0.55 and m.kolory then -- pod koniec iskry „podpowiadają” kolory rzadkości
			kol = m.kolory[math.random(1, #m.kolory)]
		end
		s.iskry.Color = ColorSequence.new(kol)
		s.iskry:Emit(if wielki then 26 else 7)
	end
	local ile = if wielki then 16 else 7
	local teraz = os.clock()
	for _, o in m.odlamki do
		if ile <= 0 then
			break
		end
		if teraz - o.t0 > o.zycie then
			ile -= 1
			local a = math.random() * math.pi * 2
			local poziom = 0.55 + math.random() * 0.6
			local v = Vector3.new(math.cos(a) * poziom, 0.7 + math.random() * 0.5, math.sin(a) * poziom).Unit
			o.t0, o.zycie = teraz, 0.32 + math.random() * 0.22
			o.poz, o.v = poz, v * ((if wielki then 13 else 9) + math.random() * 5)
			o.p.Color = if wielki and m.kol and math.random() < 0.5 then m.kol else ISKRY[math.random(1, #ISKRY)]
			o.p.Transparency = 0
		end
	end
	blyskUderzenia(m, poz, wielki)
	if wielki then
		napis(m, poz + Vector3.new(0, 1.2, 0), "KA-BLANG!", true)
	elseif nr == 1 or nr == #m.uderzenia or nr % 3 == 0 then
		napis(m, poz + Vector3.new((math.random() - 0.5) * 1.2, 0.9, 0), NAPISY[(nr - 1) % #NAPISY + 1], false)
	end
	s.wstrzas = math.max(s.wstrzas or 0, if wielki then 0.26 else 0.06 + 0.05 * x)
	s.dmuch = os.clock() - s.t0
	m.cieplo = math.min(1, m.cieplo + (if wielki then 1 else 1 / math.max(#m.uderzenia, 1)))
	m.zgniot = teraz
	m.przysiad = teraz
end

------------------------------------------------------------ START
function SK.start(s, dane): boolean
	local org = znajdzKowala()
	if not org then
		return false
	end
	local T = s.czas
	local m: any = { ukryte = {}, guiUkryte = {}, poza = {}, odlamki = {}, napisy = {}, cieplo = 0, nast = 1,
		zgniot = -10, przysiad = -10 }
	s.k = m
	local folder = s.folder

	-- kopia kowala (oryginał animuje KlientKowala Karola — zostaje nietknięty, tylko ukryty u tego gracza)
	local kl = org:Clone()
	kl.Name = "KowalScenka"
	for _, d in kl:GetDescendants() do
		if d:IsA("BillboardGui") or d:IsA("Script") or d:IsA("LocalScript") or d:IsA("ProximityPrompt") then
			d:Destroy()
		elseif d:IsA("BasePart") then
			d.LocalTransparencyModifier = 0
			d.CanCollide, d.CanQuery, d.CanTouch = false, false, false
		end
	end
	m.motory = {}
	for _, d in kl:GetDescendants() do
		if d:IsA("Motor6D") then
			m.motory[d.Name] = d
		end
	end
	local korzen = (kl:FindFirstChild("Korzen") or kl.PrimaryPart) :: BasePart
	if not korzen then
		kl:Destroy()
		return false
	end
	korzen.Anchored = true
	m.korzen = korzen
	m.korzenCF = korzen.CFrame
	m.kopia = kl
	local rh = kl:FindFirstChild("RightHand")
	m.twarz = rh and rh:FindFirstChild("Obuch twarz")
	local obuch = rh and rh:FindFirstChild("Obuch")
	kl.Parent = folder
	obrys(kl)
	for _, d in org:GetDescendants() do
		if d:IsA("BasePart") or d:IsA("Decal") then
			table.insert(m.ukryte, d)
		elseif d:IsA("BillboardGui") and d.Enabled then
			d.Enabled = false
			table.insert(m.guiUkryte, d)
		end
	end
	-- manekin ze zbroją przy wejściu wchodziłby w kadr kamery — na czas scenki ukryty u tego gracza
	local bazar = workspace:FindFirstChild("MiasteczkoBazar")
	local kuz = bazar and bazar:FindFirstChild("Kuznia")
	local slup = kuz and kuz:FindFirstChild("Manekin słup")
	if slup and slup:IsA("BasePart") then
		for _, d in (slup.Parent :: Instance):GetChildren() do
			if d:IsA("BasePart") then
				local r = (d.Position - slup.Position) * Vector3.new(1, 0, 1)
				if r.Magnitude < 2.6 then
					table.insert(m.ukryte, d)
				end
			end
		end
	end
	for _, n in KOSCI do
		local p = POZY.spocz[n]
		m.poza[n] = { p[1], p[2], p[3] }
	end
	-- smuga młota (tylko przy zamachu w dół)
	if obuch and obuch:IsA("BasePart") then
		local a0 = Instance.new("Attachment")
		a0.Position = Vector3.new(0, 0, -0.45)
		a0.Parent = obuch
		local a1 = Instance.new("Attachment")
		a1.Position = Vector3.new(0, 0, 0.45)
		a1.Parent = obuch
		local tr = Instance.new("Trail")
		tr.Attachment0, tr.Attachment1 = a0, a1
		tr.Color = ColorSequence.new(Color3.fromRGB(255, 250, 235), Color3.fromRGB(255, 190, 90))
		tr.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.25), NumberSequenceKeypoint.new(1, 1) })
		tr.Lifetime = 0.1
		tr.LightEmission = 0.4
		tr.LightInfluence = 0
		tr.Enabled = false
		tr.Parent = obuch
		m.smuga = tr
	end

	-- efekty (wspólny obrys)
	local fx = Instance.new("Model")
	fx.Name = "EfektyKowala"
	fx.Parent = folder
	m.fx = fx
	obrys(fx)
	m.trafienie = m.korzenCF:PointToWorldSpace(TRAFIENIE)
	local kf = czesc(fx, "KotwicaFx", Vector3.new(0.1, 0.1, 0.1), ZAR[3])
	kf.Transparency = 1
	kf.CFrame = CFrame.new(m.trafienie)
	m.kotwicaFx = kf

	-- rozżarzona sztaba na kowadle, pod młotem
	local sz = sztaba()
	local cfZar: CFrame
	if sz then
		local lok = sz.CFrame:PointToObjectSpace(m.trafienie)
		local polX = sz.Size.X / 2 - 0.65
		cfZar = sz.CFrame * CFrame.new(math.clamp(lok.X, -polX, polX) - 0.12, sz.Size.Y / 2 + 0.09, 0)
	else
		cfZar = CFrame.new(s.cel + Vector3.new(0, 0.09, 0))
	end
	m.cfZar = cfZar
	m.trafienie = Vector3.new(m.trafienie.X, cfZar.Position.Y + 0.1, m.trafienie.Z)
	local zar = czesc(fx, "Zar", Vector3.new(1.3, 0.2, 0.36), ZAR[1])
	zar.CFrame = cfZar
	m.zar = zar
	local sw = Instance.new("PointLight")
	sw.Color = Color3.fromRGB(255, 140, 50)
	sw.Range = 7
	sw.Brightness = 0.6
	sw.Parent = zar
	m.swiatlo = sw
	local at = Instance.new("Attachment")
	at.Parent = zar
	local zarzy = Instance.new("ParticleEmitter") -- drobne żarzące się drobinki unoszą się ze sztaby
	zarzy.Texture = grafika("KuzniaIskra") or "rbxasset://textures/particles/sparkles_main.dds"
	zarzy.Rate = 5
	zarzy.Lifetime = NumberRange.new(0.8, 1.3)
	zarzy.Speed = NumberRange.new(0.6, 1.4)
	zarzy.SpreadAngle = Vector2.new(25, 25)
	zarzy.EmissionDirection = Enum.NormalId.Top
	zarzy.Acceleration = Vector3.new(0, 0.8, 0)
	zarzy.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.14), NumberSequenceKeypoint.new(1, 0) })
	zarzy.Color = ColorSequence.new(Color3.fromRGB(255, 170, 60))
	zarzy.LightEmission = 1
	zarzy.LightInfluence = 0
	zarzy.Parent = at
	m.zarzy = zarzy

	-- odłamki iskier (kreskówkowe, z obrysem)
	for i = 1, 22 do
		local p = czesc(fx, "Odlamek" .. i, Vector3.new(0.1, 0.1, 0.34), ISKRY[1])
		p.Transparency = 1
		table.insert(m.odlamki, { p = p, t0 = -10, zycie = 0, poz = Vector3.zero, v = Vector3.zero })
	end

	-- harmonogram uderzeń: coraz szybciej, ostatnie ok. 0,5 s przed końcem bębna
	m.uderzenia = {}
	local tu, odstep = 0.6, 0.52
	while tu <= T - 0.5 do
		table.insert(m.uderzenia, tu)
		tu += odstep
		odstep = math.max(0.21, odstep * 0.84)
	end
	if #m.uderzenia == 0 then
		table.insert(m.uderzenia, math.max(0.3, T * 0.5))
	end

	m.kolory = if type(dane.kolory) == "table" and #dane.kolory > 0 then dane.kolory
		else { Color3.fromRGB(90, 170, 255), Color3.fromRGB(200, 110, 255), Color3.fromRGB(255, 196, 60) }
	return true
end

------------------------------------------------------------ KROK (co klatkę)
local function mieszaj(a, b, w: number)
	local o = {}
	for _, n in KOSCI do
		local x, y = a[n], b[n]
		o[n] = { x[1] + (y[1] - x[1]) * w, x[2] + (y[2] - x[2]) * w, x[3] + (y[3] - x[3]) * w }
	end
	return o
end

-- poza docelowa, szybkość dochodzenia, czy młot leci w dół
local function cel(s, t: number)
	local m = s.k
	local U = m.uderzenia
	if m.wynikT then
		local tw = os.clock() - m.wynikT
		if tw < 0.3 then
			return POZY.uderz, 60, tw < 0.06
		end
		return POZY.radosc, 9, false
	end
	local pierwsze = U[1]
	if t < pierwsze - 0.1 then
		return POZY.gora, 9, false
	end
	-- ostatnie uderzenie za nami: wielki zamach i trzymanie nad głową do końca bębna
	if t >= U[#U] then
		local u = t - U[#U]
		if u < 0.07 then
			return POZY.uderz, 60, false
		end
		return mieszaj(POZY.uderz, POZY.wielka, gladko((u - 0.07) / 0.3)), 30, false
	end
	local i = 0
	while i < #U and U[i + 1] <= t do
		i += 1
	end
	local nast = U[i + 1]
	local pop = U[i] or (pierwsze - 0.6)
	local u = t - pop
	local I = nast - pop
	local DOL = 0.09
	if i > 0 and u < 0.06 then
		return POZY.uderz, 60, false -- chwila trafienia
	end
	if t >= nast - DOL then
		local x = (t - (nast - DOL)) / DOL
		return mieszaj(POZY.gora, POZY.uderz, x * x), 60, true -- zamach w dół (przyspiesza)
	end
	local start = if i > 0 then 0.06 else 0
	local x = (u - start) / math.max(I - DOL - start, 0.05)
	return mieszaj(POZY.uderz, POZY.gora, 1 - (1 - math.clamp(x, 0, 1)) ^ 3), 40, false
end

local function ustawKowala(s, t: number, dt: number)
	local m = s.k
	local docel, szyb, wDol = cel(s, t)
	local w = 1 - math.exp(-szyb * dt)
	for _, n in KOSCI do
		local d = docel[n]
		local p = m.poza[n]
		for i = 1, 3 do
			p[i] += (d[i] - p[i]) * w
		end
	end
	local U = m.uderzenia
	local napiecie = not m.wynikT and t > U[#U] + 0.35
	for _, n in KOSCI do
		local mot = m.motory[n]
		if mot then
			local p = m.poza[n]
			local rx, ry, rz = p[1], p[2], p[3]
			if n == "UpperTorso" then
				rx += math.sin(t * 2.4) * 1.2 -- oddech
			end
			if napiecie and (n == "RightUpperArm" or n == "UpperTorso" or n == "Head") then
				local x = math.clamp((t - U[#U] - 0.35) / 0.4, 0, 1)
				rx += (math.random() - 0.5) * (1.5 + 3 * x) -- drży z napięcia
			end
			if m.wynikT and n == "RightUpperArm" and m.mocna then
				rz += math.sin((os.clock() - m.wynikT) * 12) * 8 -- wymachuje młotem
			end
			mot.Transform = CFrame.fromOrientation(math.rad(rx), math.rad(ry), math.rad(rz))
		end
	end
	if m.smuga then
		m.smuga.Enabled = wDol
	end
	-- przysiad przy trafieniu, podskok z radości (od Epic wyżej)
	local teraz = os.clock()
	local h = 0
	local up = teraz - m.przysiad
	if up < 0.16 then
		h -= math.sin(up / 0.16 * math.pi) * 0.07
	end
	if m.wynikT then
		local tw = teraz - m.wynikT - 0.3
		local wys = if m.mocna then 0.75 else 0.22
		if tw > 0 and tw < 0.9 then
			h += math.abs(math.sin(tw * math.pi / 0.45)) * wys * (1 - tw / 0.9)
		end
	end
	m.korzen.CFrame = m.korzenCF + Vector3.new(0, h, 0)
end

function SK.krok(s, t: number, dt: number)
	local m = s.k
	if not m then
		return
	end
	local T = s.czas
	-- oryginał kowala i wizualia scenki Karola ukryte (ich klienci co klatkę ustawiają swoje); jego stukot wyciszony
	for _, p in m.ukryte do
		p.LocalTransparencyModifier = 1
	end
	-- tabliczka z imieniem kowala (KlientNpc Karola) wisiałaby na środku kadru
	local npc = workspace:FindFirstChild("NpcLokalni")
	local tab = npc and npc:FindFirstChild("Tabliczka_kowal")
	if tab then
		for _, g in tab:GetDescendants() do
			if g:IsA("BillboardGui") and g.Enabled then
				g.Enabled = false
				table.insert(m.guiUkryte, g)
			end
		end
	end
	local kar = workspace:FindFirstChild("KuzniaScenka_kuznia")
	if kar then
		for _, d in kar:GetDescendants() do
			if d:IsA("BasePart") then
				d.LocalTransparencyModifier = 1
			elseif d:IsA("ParticleEmitter") or d:IsA("Light") or d:IsA("Beam") or d:IsA("Trail") then
				d.Enabled = false
			elseif d:IsA("BillboardGui") or d:IsA("SurfaceGui") then
				d.Enabled = false
			elseif d:IsA("Sound") and d.Name == "Dzwiek_kucie" then
				d.Volume = 0
			end
		end
	end

	-- uderzenia według harmonogramu
	while not m.wynikT and m.nast <= #m.uderzenia and t >= m.uderzenia[m.nast] do
		uderzenie(s, m.nast, false)
		m.nast += 1
	end
	ustawKowala(s, t, dt)

	local teraz = os.clock()
	local wyn = m.wynikT ~= nil
	local tw = if wyn then teraz - m.wynikT else 0

	-- sztaba: żar rośnie z każdym uderzeniem, spłaszcza się przy trafieniu, w napięciu mieni się kolorami rzadkości
	local zar = m.zar
	if zar and zar.Parent then
		local c = math.clamp(m.cieplo + gladko(t / 0.6) * 0.18, 0, 1)
		local f = c * (#ZAR - 1)
		local i = math.clamp(math.floor(f) + 1, 1, #ZAR - 1)
		local kol = ZAR[i]:Lerp(ZAR[i + 1], f - (i - 1))
		local U = m.uderzenia
		if not wyn and t > U[#U] + 0.12 then
			local x = math.clamp((t - U[#U]) / math.max(T - U[#U], 0.2), 0, 1)
			local tempo = 3 + 12 * x
			m.mien = (m.mien or 0) + dt * tempo
			local k = m.kolory[math.floor(m.mien) % #m.kolory + 1]
			kol = kol:Lerp(k, 0.55 + 0.3 * x)
		end
		local zg = teraz - m.zgniot
		local sp = if zg < 0.25 then 1 - math.sin(math.min(zg / 0.25, 1) * math.pi) * 0.4 else 1
		local zanik = if wyn then 1 - gladko(tw / 0.25) else 1
		zar.Color = kol
		zar.Size = Vector3.new(1.3 * (2 - sp) * 0.75 + 0.33, 0.2 * sp, 0.36) * math.max(zanik, 0.02)
		zar.CFrame = m.cfZar * CFrame.new(0, -(0.2 - zar.Size.Y) / 2, 0)
		zar.Transparency = if zanik <= 0.02 then 1 else 0
		m.swiatlo.Color = kol
		m.swiatlo.Brightness = (0.5 + 2.2 * c + (if zg < 0.15 then 2 else 0)) * zanik
		m.zarzy.Rate = if wyn then 0 else 4 + 8 * c
		m.zarzy.Color = ColorSequence.new(kol)
	end

	-- odłamki iskier: lot z grawitacją, zwrócone wzdłuż prędkości
	for _, o in m.odlamki do
		local u = teraz - o.t0
		if u <= o.zycie then
			o.v += Vector3.new(0, -32 * dt, 0)
			o.poz += o.v * dt
			local kier = if o.v.Magnitude > 0.01 then o.v.Unit else Vector3.new(0, 1, 0)
			local skala = 1 - u / o.zycie
			o.p.Size = Vector3.new(0.1, 0.1, 0.18 + 0.28 * skala) * (0.5 + 0.5 * skala)
			o.p.CFrame = CFrame.lookAt(o.poz, o.poz + kier)
			o.p.Transparency = 0
		elseif o.p.Transparency < 1 then
			o.p.Transparency = 1
		end
	end
	-- napisy unoszą się i znikają
	for i = #m.napisy, 1, -1 do
		local n = m.napisy[i]
		local u = (teraz - n.t0) / 0.75
		if u >= 1 then
			n.kot:Destroy()
			table.remove(m.napisy, i)
		else
			n.kot.WorldPosition = n.x0 + Vector3.new(0, u * 0.7, 0)
			if u > 0.55 then
				local z = (u - 0.55) / 0.45
				n.t.TextTransparency = z
				n.k.Transparency = z
			end
		end
	end
	-- chmurka z „?” rośnie z każdym uderzeniem (KinoLosowania mnoży jej rozmiar)
	s.chmurkaSkala = 0.62 + 0.14 * m.cieplo
	-- chmurka prześwituje żarem sztaby (pod koniec kolorami rzadkości)
	local ch = s.chmurka
	if ch and ch:IsA("ImageLabel") and m.zar and not wyn then
		ch.ImageColor3 = Color3.new(1, 1, 1):Lerp(m.zar.Color, 0.18 + 0.3 * m.cieplo)
	end
end

------------------------------------------------------------ WYNIK: finałowe uderzenie razem z zatrzymaniem bębna
function SK.wynik(s, kol: Color3, mocna: boolean)
	local m = s.k
	if not m or m.wynikT then
		return
	end
	m.wynikT = os.clock()
	m.mocna = mocna
	m.kol = kol
	uderzenie(s, #m.uderzenia, true)
end

------------------------------------------------------------ SPRZĄTANIE (folder scenki usuwa KinoLosowania)
function SK.sprzataj(s)
	local m = s.k
	if not m then
		return
	end
	for _, p in m.ukryte do
		if p.Parent then
			(p :: any).LocalTransparencyModifier = 0
		end
	end
	for _, g in m.guiUkryte do
		if g.Parent then
			g.Enabled = true
		end
	end
	s.k = nil
end

return SK
