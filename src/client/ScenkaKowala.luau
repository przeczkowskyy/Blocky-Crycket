--!nonstrict
--[[
	ScenkaKowala — kowal kuje przy FORGE (Paweł 5.12.2026: „tak jak ulepszaliśmy animację maga, ulepszmy animację
	kowala”; wzór: ScenkaMaga, D-238). Woła ją KinoLosowania przy rodzaju "kuznia". Układ z D-236 zostaje (Paweł wolał
	go od wersji „na kowadle”): chmurka z „?” na sztabie, po bębnie przedmiot obraca się nad kowadłem.

	Wygląd w stylu Candy Sky (D-265; Paweł 11.12: „Wgraj je do gry, żeby kucie i enchant działy się w nowych
	wnętrzach”) przeniesiony z jego podglądu swiat/kucie_candy/scenka.luau: różowa chmurka z kłębów z białym „?”
	(zamiast obrazka chmurki z KinoLosowania), iskry-gwiazdki z ciemnym obrysem, biały pierścień uderzenia na kowadle,
	błysk-gwiazdka, „CLANG!” na przemian z obu stron, w napięciu chmurka mieni się kolorami rzadkości i stoi w słupie
	światła z liniami pędu; w wyniku chmurka pęka, biały błysk, promienie i krążek w kolorze rzadkości za przedmiotem,
	fala na kowadle i gwiazdki krążące wokół przedmiotu. Efekty z puli części (EfektyScenekCandy) — bez tworzenia
	części co klatkę, bez cząsteczek przy zwykłych uderzeniach, jedno światło (żar sztaby).

	Fazy w rytm bębna (T = czas bębna, domyślnie 3,3 s):
	  0–0,6 s    zamach — kowal unosi młot nad bark, różowa chmurka z „?” wyrasta na sztabie;
	  0,6–T-0,5  kucie  — uderzenia coraz szybciej (od 0,52 s do 0,21 s odstępu): gwiazdki-iskry, pierścień i błysk,
	             „CLANG!”, sztaba się spłaszcza i jaśnieje, chmurka puchnie, kamera drży; młot zostawia smugę i linie
	             pędu przy zamachu w dół;
	  T-0,5–T    wielki zamach — młot wysoko nad głową, kowal drży z napięcia, chmurka mieni się kolorami rzadkości,
	             słup światła;
	  wynik      finałowe uderzenie razem z zatrzymaniem bębna („KA-BLANG!”, chmurka pęka; rozbłysk i przedmiot robi
	             KinoLosowania), kowal wznosi młot w górę; od Epic podskakuje i dłużej trwają promienie.
	Kadr: efekty siedzą na sztabie i nad nią — dół ekranu zostaje dla bębna z OknaLosowania.

	Kowal: model Karola (Workspace/KowalProba/Kuznia/Kowal, klipy KlientKowala). Na czas scenki oryginał jest ukryty
	(LocalTransparencyModifier), a kuje jego kopia w folderze scenki sterowana tu kodem — pliki i rig Karola zostają
	nietknięte. Wizualia scenki Karola (folder KuzniaScenka_kuznia) są na ten czas ukryte, a jego stukot młota
	wyciszony (uderzenia grają tu, w rytm młota); dźwięki końca grają dalej. Wszystko lokalne, bez kolizji i promieni.
	Pozy: stopnie, Motor6D.Transform = fromOrientation; uderzenie i zamach z klipu „kucie” Karola (swiat/postacie/kowal.py),
	uderzenie dobrane kinematyką tak, by twarz obucha siadała na wierzchu sztaby blisko jej środka.
]]
local TS = game:GetService("TweenService")

local okFx, Fx = pcall(function()
	return require(script.Parent:WaitForChild("EfektyScenekCandy", 5))
end)
if not okFx or type(Fx) ~= "table" then
	warn("[ScenkaKowala] brak modułu EfektyScenekCandy: " .. tostring(Fx))
	Fx = nil
end

local SK = {}

local CIEMNY = Color3.fromHex("3A1E14") -- kreska obrysu (jak we wzorze Candy)
local BIEL = Color3.new(1, 1, 1)
local ZLOTO = Color3.fromHex("FFC93C")
local ZLOTO_J = Color3.fromHex("FFF2B0")
local ROZ = Color3.fromHex("F7A8F0") -- chmurka
local ROZ_C = Color3.fromHex("D873E8")
local GLADKI = Enum.Material.SmoothPlastic
local SND_KLANG = "rbxassetid://9125594711" -- metaliczne „klang” (Pro Sound Effects, darmowe w Creator Store)
local FONT = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
local ZAR = { Color3.fromRGB(120, 24, 16), Color3.fromRGB(232, 84, 24), Color3.fromRGB(255, 170, 60),
	Color3.fromRGB(255, 236, 170) }
local ISKRY = { Color3.fromRGB(255, 246, 200), Color3.fromRGB(255, 206, 80), Color3.fromRGB(255, 140, 40) }
local NAPISY = { "CLANG!", "CLINK!", "BANG!", "CLANG!" }
-- kłęby chmurki: przesunięcie w bok, w górę, do kamery i średnica (jak we wzorze)
local KLEBY = { { 0, 0.2, 0, 1.2 }, { -0.62, 0, 0.05, 0.9 }, { 0.62, 0, 0.05, 0.95 }, { -0.3, 0.42, 0.1, 0.85 },
	{ 0.32, 0.44, 0.1, 0.8 }, { 0, -0.12, 0.25, 0.9 } }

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

-- „w bok” w kadrze (poziomo, prostopadle do kierunku kamery), jak RightVector ramki zwróconej do kamery
local function wBok(poz: Vector3): Vector3
	local kam = workspace.CurrentCamera
	if kam then
		local d = (kam.CFrame.Position - poz) * Vector3.new(1, 0, 1)
		if d.Magnitude > 0.01 then
			return d.Unit:Cross(Vector3.yAxis)
		end
	end
	return Vector3.xAxis
end

------------------------------------------------------------ komiksowy napis „CLANG!” (na przemian z obu stron sztaby)
local function napis(m, P: Vector3, nr: number, wielki: boolean)
	local strona = if wielki then -1 elseif nr % 2 == 0 then 1 else -1
	local poz = P + wBok(P) * ((if wielki then 1.8 else 1.4) * strona) + Vector3.new(0, 1.1, 0)
	local kot = Instance.new("Attachment")
	kot.Parent = m.kotwicaFx
	kot.WorldPosition = poz
	local b = Instance.new("BillboardGui")
	b.Size = UDim2.fromScale(if wielki then 4.9 else 2.4, if wielki then 1.6 else 0.8)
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
	t.Text = if wielki then "KA-BLANG!" else NAPISY[(nr - 1) % #NAPISY + 1]
	t.FontFace = FONT
	t.TextScaled = true
	t.TextColor3 = if wielki then ZLOTO else ZLOTO_J
	t.Rotation = strona * 8
	t.Parent = b
	local k = Instance.new("UIStroke")
	k.Thickness = if wielki then 4 else 3
	k.Color = CIEMNY
	k.Parent = t
	TS:Create(t, TweenInfo.new(0.16, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Size = UDim2.fromScale(1, 1) }):Play()
	table.insert(m.napisy, { kot = kot, t = t, k = k, t0 = os.clock(), x0 = poz })
end

local function uderzenie(s, nr: number, wielki: boolean)
	local m = s.k
	local x = nr / math.max(#m.uderzenia, 1)
	-- miejsce trafienia z pomiaru kinematyki (pozycja obucha w tej klatce jeszcze się nie przeliczyła)
	local poz = m.trafienie + Vector3.new(0, 0.1, 0)
	dzwiek(m.zar or m.kotwicaFx, if wielki then 0.75 else 0.42 + 0.12 * x,
		(if wielki then 0.78 else 0.92 + 0.22 * x) + (math.random() - 0.5) * 0.06)
	-- gwiazdki-iskry, pierścień i błysk rysuje co klatkę rysujTrafienia; pod koniec część iskier „podpowiada”
	-- kolory rzadkości
	table.insert(m.hity, { t0 = os.clock(), nr = nr, wielkie = wielki, poz = poz, pozno = not wielki and x > 0.55 })
	napis(m, poz, nr, wielki)
	s.wstrzas = math.max(s.wstrzas or 0, if wielki then 0.26 else 0.06 + 0.05 * x)
	s.dmuch = os.clock() - s.t0
	local teraz = os.clock()
	m.cieplo = math.min(1, m.cieplo + (if wielki then 1 else 1 / math.max(#m.uderzenia, 1)))
	m.zgniot = teraz
	m.przysiad = teraz
end

------------------------------------------------------------ START
function SK.start(s, dane): boolean
	local org = znajdzKowala()
	if not org or not Fx then
		return false
	end
	local T = s.czas
	local m: any = { ukryte = {}, guiUkryte = {}, poza = {}, napisy = {}, hity = {}, cieplo = 0, nast = 1,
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
		s.k = nil
		return false
	end
	korzen.Anchored = true
	m.korzen = korzen
	m.korzenCF = korzen.CFrame
	m.kopia = kl
	local rh = kl:FindFirstChild("RightHand")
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

	-- efekty Candy: warstwa z ciemnym obrysem (chmurka, gwiazdki, sztaba) i warstwa poświat (słup, promienie, błyski)
	m.fx = Fx.warstwa(folder, "EfektyKowala", CIEMNY)
	m.bl = Fx.warstwa(folder, "PoswiatyKowala", nil)
	m.trafienie = m.korzenCF:PointToWorldSpace(TRAFIENIE)
	local kf = czesc(m.fx.model, "KotwicaFx", Vector3.new(0.1, 0.1, 0.1), ZAR[3])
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
	local zar = czesc(m.fx.model, "Zar", Vector3.new(1.3, 0.2, 0.36), ZAR[1])
	zar.CFrame = cfZar
	m.zar = zar
	local sw = Instance.new("PointLight") -- jedyne światło scenki
	sw.Color = Color3.fromRGB(255, 140, 50)
	sw.Range = 7
	sw.Brightness = 0.6
	sw.Shadows = false
	sw.Parent = zar
	m.swiatlo = sw

	-- „?” na chmurce (biały, ciemna kreska); kłęby chmurki rysuje co klatkę rysujChmurke
	local at = Instance.new("Attachment")
	at.Parent = kf
	local pyt = Instance.new("BillboardGui")
	pyt.Name = "Pytajnik"
	pyt.LightInfluence = 0
	pyt.AlwaysOnTop = false
	pyt.MaxDistance = 200
	pyt.Size = UDim2.fromScale(0.1, 0.1)
	pyt.Enabled = false
	pyt.Adornee = at
	pyt.Parent = at
	local l = Instance.new("TextLabel")
	l.Size = UDim2.fromScale(1, 1)
	l.BackgroundTransparency = 1
	l.FontFace = FONT
	l.Text = "?"
	l.TextScaled = true
	l.TextColor3 = BIEL
	l.Parent = pyt
	local lk = Instance.new("UIStroke")
	lk.Color = CIEMNY
	lk.Thickness = 3
	lk.Parent = l
	m.pytajnik, m.pytAt = pyt, at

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

local function ustawKowala(s, t: number, dt: number): boolean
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
	return wDol
end

-- różowa chmurka z kłębów na sztabie: wyrasta, puchnie przy trafieniu, w napięciu mieni się kolorami rzadkości
-- i stoi w słupie światła z liniami pędu
local function rysujChmurke(s, m, t: number, teraz: number)
	local fx, bl = m.fx, m.bl
	local wejscie = if m.wynikT then 0 else backOut(odc(t, 0.05, 0.5))
	if wejscie <= 0.02 then
		m.pytajnik.Enabled = false
		return
	end
	local puch = 0
	for _, h in m.hity do
		local d = teraz - h.t0
		if d >= 0 and d < 0.18 then
			puch = math.max(puch, 1 - d / 0.18)
		end
	end
	local n = m.nast - 1
	local skala = wejscie * (0.75 + 0.05 * n + 0.18 * puch)
	local kolor, kolor2 = ROZ, ROZ_C
	local U = m.uderzenia
	local napiecie = odc(t, U[#U] + 0.1, s.czas)
	if napiecie > 0 then
		local K = m.kolory
		local c = (t * 7) % #K
		local i0 = math.floor(c)
		kolor = K[i0 + 1]:Lerp(K[(i0 + 1) % #K + 1], c - i0):Lerp(BIEL, 0.25)
		kolor2 = kolor:Lerp(CIEMNY, 0.18)
	end
	local P = m.trafienie
	local srodek = P + Vector3.new(0, 0.35 * skala, 0)
	local prawo, doK = fx:osie(srodek)
	for i, k in KLEBY do
		local drz = math.sin(t * 5 + i) * 0.04
		fx:kula(srodek + (prawo * k[1] + Vector3.new(0, k[2] + drz, 0) + doK * k[3]) * skala, k[4] * skala,
			if i % 2 == 0 then kolor2 else kolor, 0.08, GLADKI)
	end
	-- żar sztaby prześwituje przez chmurkę
	bl:kula(srodek + doK * (0.5 * skala) + Vector3.new(0, -0.15, 0), 0.6 * skala, ZAR[math.clamp(n, 1, 4)], 0.55)
	local pyt = m.pytajnik
	pyt.Enabled = true
	m.pytAt.WorldPosition = srodek + doK * (0.9 * skala) + Vector3.new(0, 0.12, 0)
	local r = 0.9 * skala + 0.15 * puch
	pyt.Size = UDim2.fromScale(r * 1.1, r * 1.1)
	if napiecie > 0 then -- słup światła i linie pędu
		bl:slup(P, 7, 2 * (0.9 + 0.1 * math.sin(t * 20)), kolor, 1 - 0.22 * napiecie)
		for i = 1, 6 do
			local a = i * 1.05 + t * 2
			local f = ((t * 2.2) + hasz(i)) % 1
			bl:blok(CFrame.new(P + Vector3.new(math.cos(a) * 1.4, 0.4 + f * 4, math.sin(a) * 1.4)), Vector3.new(0.07, 0.9, 0.07),
				BIEL, 0.15 + 0.6 * f)
		end
	end
end

-- trafienia: gwiazdki-iskry rozlatują się z grawitacją, biały pierścień na kowadle, błysk-gwiazdka
local function rysujTrafienia(m, t: number, teraz: number)
	local fx, bl = m.fx, m.bl
	for i = #m.hity, 1, -1 do
		local h = m.hity[i]
		local d = teraz - h.t0
		local dlugo = if h.wielkie then 0.8 else 0.42
		if d > dlugo then
			table.remove(m.hity, i)
		elseif d >= 0 then
			local x = d / dlugo
			local P = h.poz
			local prawo, doK = fx:osie(P)
			local ile = if h.wielkie then 14 else 7
			local nr = h.nr + (if h.wielkie then 90 else 0)
			for j = 1, ile do
				local a = (j / ile) * math.pi * 2 + hasz(nr * 31 + j) * 0.6
				local v = (if h.wielkie then 7 else 4.2) * (0.6 + 0.6 * hasz(nr * 7 + j))
				local p = P + prawo * (math.cos(a) * v * d) + doK * (math.sin(a) * v * d * 0.6)
					+ Vector3.new(0, (2.6 + 2 * hasz(j + nr)) * d * 2.2 - 9 * d * d, 0)
				local r = (if h.wielkie then 0.5 else 0.36) * (1 - x) + 0.08
				local kol = ISKRY[(j % 3) + 1]
				if h.wielkie and m.kol and j % 2 == 0 then
					kol = m.kol:Lerp(BIEL, 0.3)
				elseif h.pozno and j % 3 == 0 then
					kol = m.kolory[(j + h.nr) % #m.kolory + 1]
				end
				fx:gwiazdka(p, r, kol, a + t * 6)
			end
			bl:pierscien(CFrame.new(P), 0.4 + (if h.wielkie then 3.0 else 1.6) * backOut(x), 0.12 * (1 - x) + 0.04, BIEL,
				x * 0.9, true)
			if d < 0.1 then
				bl:gwiazdka(P + Vector3.new(0, 0.3, 0), (if h.wielkie then 2.6 else 1.5) * (1 - d / 0.1) + 0.3, ZLOTO_J, math.rad(45))
			end
		end
	end
end

-- wynik: chmurka pęka, biały błysk, promienie i krążek w kolorze rzadkości za przedmiotem, fala na kowadle,
-- gwiazdki krążące wokół przedmiotu (przedmiot i rozbłysk-obrazek robi KinoLosowania)
local function rysujWynik(s, m, t: number, tw: number)
	local fx, bl = m.fx, m.bl
	local P = m.trafienie + Vector3.new(0, 0.2, 0)
	local prawo, doK = fx:osie(P)
	local x = odc(tw, 0, 0.6)
	if x < 1 then
		for i = 1, 8 do
			local a = i / 8 * math.pi * 2
			fx:kula(P + prawo * (math.cos(a) * 2.2 * x) + Vector3.new(0, 0.4 + math.sin(a) * 1.2 * x, 0) + doK * 0.3,
				0.7 * (1 - x) + 0.1, ROZ, 0.2 + 0.7 * x, GLADKI)
		end
	end
	local kol = m.kol or ZLOTO
	local jas = kol:Lerp(BIEL, 0.55)
	local mocna = m.mocna == true
	local poz = (s.cel or m.trafienie) + Vector3.new(0, 1.55, 0) -- tu KinoLosowania kręci przedmiotem
	local tlo = bl:doKamery(poz) * CFrame.new(0, 0, 1.0) -- tuż za przedmiotem
	local blysk = 1 - odc(tw, 0, 0.25)
	if blysk > 0 then
		bl:kula(poz, 5 * blysk + 1, BIEL, 0.15 + 0.6 * (1 - blysk))
	end
	local zanik = if mocna then odc(tw, 1.6, 2.4) else odc(tw, 0.9, 1.5)
	if zanik < 1 then
		local e = backOut(odc(tw, 0, 0.35)) * (if mocna then 1 else 0.75)
		for i = 0, 15 do
			local a = i / 16 * math.pi * 2 + tw * 0.25
			local dl = (if i % 2 == 0 then 4.2 else 2.8) * e
			if dl > 0.15 then
				local c = tlo * CFrame.Angles(0, 0, a)
				bl:blok(c * CFrame.new(0, 0.6 + dl * 0.25, 0), Vector3.new(0.5, dl * 0.5 + 0.05, 0.05), jas, 0.15 + zanik * 0.8)
				bl:blok(c * CFrame.new(0, 0.6 + dl * 0.75, 0), Vector3.new(0.28, dl * 0.5 + 0.05, 0.05), kol, 0.27 + zanik * 0.7)
			end
		end
		bl:krazek(tlo * CFrame.Angles(math.rad(90), 0, 0), 1.1 + 0.15 * math.sin(t * 9), 0.05, jas, 0.5 + 0.45 * zanik)
		bl:pierscien(CFrame.new(P - Vector3.new(0, 0.15, 0)), 1 + (if mocna then 2.2 else 1.6) * odc(tw, 0, 0.7), 0.18, jas,
			odc(tw, 0.2, 0.8), true)
	end
	local ile = if mocna then 12 else 7
	local wej = math.min(1, tw * 4)
	local bok = bl:osie(poz)
	for i = 1, ile do
		local a = i / ile * math.pi * 2 + tw * (0.6 + 0.3 * hasz(i))
		local r = 1.4 + 1.4 * hasz(i + 3) + 0.5 * odc(tw, 0, 0.5)
		local p = poz + bok * (math.cos(a) * r) + Vector3.new(0, math.sin(a) * r * 0.8, 0)
		bl:gwiazdka(p, (0.32 + 0.22 * math.abs(math.sin(t * 5 + i))) * wej, if i % 3 == 0 then BIEL else jas, t * 2 + i)
	end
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
	-- obrazek chmurki z KinoLosowania zastępuje chmurka z kłębów (styl Candy); KinoLosowania dalej nim steruje,
	-- tylko go nie widać
	local ch = s.chmurka
	if ch and ch.Visible then
		ch.Visible = false
	end

	-- uderzenia według harmonogramu
	while not m.wynikT and m.nast <= #m.uderzenia and t >= m.uderzenia[m.nast] do
		uderzenie(s, m.nast, false)
		m.nast += 1
	end
	local wDol = ustawKowala(s, t, dt)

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
	end

	-- efekty Candy (pula części: każda klatka rysuje od nowa, nieużyte części się chowają)
	local fx, bl = m.fx, m.bl
	fx:klatka()
	bl:klatka()
	rysujChmurke(s, m, t, teraz)
	rysujTrafienia(m, t, teraz)
	if wDol and not wyn then -- linie pędu przy zamachu w dół
		local P = m.trafienie
		local prawo = fx:osie(P)
		for i = 1, 4 do
			bl:blok(CFrame.new(P + prawo * (-0.6 + i * 0.3) + Vector3.new(0, 1.6 + (i % 2) * 0.3, 0)), Vector3.new(0.06, 1.1, 0.06),
				BIEL, 0.2)
		end
	end
	if wyn then
		rysujWynik(s, m, t, tw)
	end
	fx:koniec()
	bl:koniec()

	-- napisy unoszą się i znikają
	for i = #m.napisy, 1, -1 do
		local n = m.napisy[i]
		local u = (teraz - n.t0) / 0.75
		if u >= 1 then
			n.kot:Destroy()
			table.remove(m.napisy, i)
		else
			n.kot.WorldPosition = n.x0 + Vector3.new(0, u * 0.9, 0)
			if u > 0.55 then
				local z = (u - 0.55) / 0.45
				n.t.TextTransparency = z
				n.k.Transparency = z
			end
		end
	end
	-- skala chmurki dla KinoLosowania (jego obrazek jest schowany, ale zostaje zgodność)
	s.chmurkaSkala = 0.62 + 0.14 * m.cieplo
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
