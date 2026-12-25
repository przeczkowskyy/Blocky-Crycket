--!strict
--[[
	KinoLosowania — kamera kinowa scenek kuźni i enchantera (Paweł 5.12.2026: „kamera przechodzi w tryb kinowy, w tle
	obraca się bęben, kowal kuje na kowadle przedmiot zakryty chmurką z pytajnikiem do końca bębna; podpowiedź znika”).

	Woła go OknaLosowania.scenka(etap, rodzaj, dane) — przed sygnałem ScenkaLosowania dla skryptu scenki Karola:
	  • "start"  — kamera płynnie przejeżdża na kowadło (kuźnia) albo ladę maga (enchanter), pasy kinowe, HUD,
	               dymek „E” (ProximityPrompt) i własna postać znikają; nad kowadłem chmurka mgły z „?”, dym i iskry
	               w rytm młota kowala (wykrywane z ruchu obucha młota w ręce kowala);
	  • "wynik"  — bęben stanął: chmurka pęka, rozbłysk w kolorze rzadkości, na kowadle obraca się prawdziwy model
	               wykutego przedmiotu (ZbrojeKota / BronieKlas, w ramce rzadkości), kamera robi najazd;
	  • "koniec" — gracz zamknął kartę wyniku: model znika, kamera wraca do gracza, wszystko wraca do stanu sprzed scenki.
	Dane z okna: { czas, rodzaj, slot, przedmiot (id), ikona, kolor (Color3 rzadkości), mocna (Epic+), gui (okno) }.

	Grafiki (Higgsfield 5.12, arkusz assets/raw/KuzniaScenkaFx): KuzniaChmuraPytajnik, KuzniaDym, KuzniaIskra,
	KuzniaRozblysk z Shared.SkillTreeIcons; bez wgranych grafik scenka używa zastępczych (napis „?”, domyślne cząsteczki).
	Wszystko lokalne u tego gracza, bez kolizji i promieni gry; bezpiecznik przywraca stan po 40 s bez „koniec”.
]]
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TS = game:GetService("TweenService")
local PPS = game:GetService("ProximityPromptService")

local okIkon, Icons = pcall(function()
	return require(RS:WaitForChild("Shared"):WaitForChild("SkillTreeIcons"))
end)
local function grafika(n: string): string?
	local v = okIkon and type(Icons) == "table" and (Icons :: any)[n] or nil
	return if type(v) == "string" and v ~= "" then v else nil
end

-- scenka maga przy zaklinaniu (D-238): osobny moduł obok
local okMaga, SM = pcall(function()
	return require(script.Parent:WaitForChild("ScenkaMaga", 5)) :: any
end)
if not okMaga or type(SM) ~= "table" then
	SM = nil
end
-- scenka kowala przy wykuwaniu (wzór ScenkaMaga): osobny moduł obok
local okKowala, SKow = pcall(function()
	return require(script.Parent:WaitForChild("ScenkaKowala", 5)) :: any
end)
if not okKowala or type(SKow) ~= "table" then
	SKow = nil
end
-- sakwa biżuterii 3D na ladzie maga (D-271): osobny moduł obok
local okSakwy, SSak = pcall(function()
	return require(script.Parent:WaitForChild("ScenkaSakwy", 5)) :: any
end)
if not okSakwy or type(SSak) ~= "table" then
	SSak = nil
end

local K = {}
local gracz = Players.LocalPlayer
local stan: any = nil -- trwająca scenka

------------------------------------------------------------ miejsca w świecie
local function wezel(sciezka: { string }): Instance?
	local w: Instance? = workspace
	for _, n in sciezka do
		w = w and w:FindFirstChild(n)
	end
	return w
end

local function daneKarola(): any
	local m = wezel({ "Kuznia", "Moduly", "DaneKuzni" })
	if m and m:IsA("ModuleScript") then
		local ok, d = pcall(require, m)
		if ok and type(d) == "table" then
			return d
		end
	end
	return nil
end

-- cel (punkt na kowadle / ladzie) i „aktor” (kowal / mag), żeby kadr łapał oba
local function miejsce(rodzaj: string): (Vector3?, Vector3?)
	if rodzaj == "kuznia" then
		local sz = wezel({ "MiasteczkoBazar", "Kuznia", "Kowadlo", "Sztaba" })
		local kow = wezel({ "KowalProba", "Kuznia", "Kowal" })
		local cel = if sz and sz:IsA("BasePart") then sz.Position + Vector3.new(0, sz.Size.Y / 2, 0) else nil
		if not cel then
			local e = wezel({ "KowalProba", "Kuznia", "E" })
			cel = if e and e:IsA("BasePart") then e.Position else nil
		end
		local akt = if kow and kow:IsA("Model") then kow:GetPivot().Position else nil
		return cel, akt
	end
	local D = daneKarola()
	local M = D and D.enchanter and D.enchanter.mag
	local cel: Vector3? = nil
	if M then
		local k = workspace:FindFirstChild(M.kontener)
		local g = k and k:FindFirstChild(M.grupa)
		local l = g and g:FindFirstChild(M.lada)
		if l and l:IsA("BasePart") then
			cel = l.Position + Vector3.new(0, l.Size.Y / 2 + 0.3, 0)
		elseif type(M.zapas) == "table" then
			cel = Vector3.new(M.zapas[1], M.zapas[2], M.zapas[3])
		end
	end
	local akt: Vector3? = nil
	local SC = D and D.scenka
	local n = SC and workspace:FindFirstChild(SC.kontenerNpc)
	local mag = n and SC.npcMaga and n:FindFirstChild(SC.npcMaga, true)
	if mag and mag:IsA("Model") then
		akt = mag:GetPivot().Position
	end
	if not akt and SM then
		akt = SM.aktor()
	end
	return cel, akt
end

------------------------------------------------------------ kadr: kamera z boku-przodu, bez ścian między nią a celem
local function kadr(cel: Vector3, akt: Vector3?, pomin: { Instance }, mag: boolean?, kowal: boolean?, sakwa: boolean?): (Vector3, Vector3)
	local d = if akt then (akt - cel) * Vector3.new(1, 0, 1) else Vector3.new(0, 0, -1)
	d = if d.Magnitude > 0.1 then d.Unit else Vector3.new(0, 0, -1)
	-- u maga kadr z przodu i wyżej, żeby zmieścił się uniesiony kostur i krąg na ladzie; u kowala szerzej i wyżej,
	-- żeby zmieścił się młot nad głową
	local patrz = (if akt then cel:Lerp(akt, if sakwa then 0.15 else 0.3) else cel)
		+ Vector3.new(0, if mag then 1.5 elseif kowal then 1.4 elseif sakwa then 1.3 else 0.9, 0)
	local rp = RaycastParams.new()
	rp.FilterType = Enum.RaycastFilterType.Exclude
	rp.FilterDescendantsInstances = pomin
	-- sakwa: bliżej i niżej, z przodu lady (mag w tle)
	local DYST = if mag then 8.5 elseif kowal then 9 elseif sakwa then 7 else 7.5
	local WYS = if mag then 3.4 elseif kowal then 4.4 elseif sakwa then 2.4 else 2.6
	local najlepsza, najdalej = nil, -1
	local katy = if mag or sakwa then { 18, -18, 8, -8, 30, -30, 45, -45 }
		elseif kowal then { -26, -34, -18, -42, -50, 22, 32, 12 } -- z przodu, z prawej i wyżej: głowa kowala nad chmurką
		else { 35, -35, 55, -55, 15, -15, 80, -80 }
	for _, kat in katy do
		local r = math.rad(kat)
		local kier = -d
		kier = Vector3.new(kier.X * math.cos(r) - kier.Z * math.sin(r), 0, kier.X * math.sin(r) + kier.Z * math.cos(r))
		local poz = cel + kier * DYST + Vector3.new(0, WYS, 0)
		local wynik = workspace:Raycast(patrz, poz - patrz, rp)
		local wolne = if wynik then (wynik.Position - patrz).Magnitude else (poz - patrz).Magnitude
		if not wynik then
			return poz, patrz
		end
		if wolne > najdalej then
			najdalej = wolne
			najlepsza = patrz + (poz - patrz).Unit * math.max(wolne - 0.6, 2.5)
		end
	end
	return najlepsza or (cel - d * DYST + Vector3.new(0, WYS, 0)), patrz
end

------------------------------------------------------------ pomocnicze
local function billboard(rodzic: Instance, nazwa: string, rozmiar: number, przes: Vector3): BillboardGui
	local b = Instance.new("BillboardGui")
	b.Name = nazwa
	b.Size = UDim2.fromScale(rozmiar, rozmiar)
	b.StudsOffsetWorldSpace = przes
	b.LightInfluence = 0
	b.AlwaysOnTop = false
	b.MaxDistance = 200
	b.ResetOnSpawn = false
	b.Parent = rodzic
	return b
end

local function kotwica(folder: Instance, poz: Vector3): Part
	local p = Instance.new("Part")
	p.Name = "Kotwica"
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Transparency = 1
	p.Size = Vector3.new(0.2, 0.2, 0.2)
	p.CFrame = CFrame.new(poz)
	p.Parent = folder
	return p
end

local function emiter(rodzic: Instance, tekstura: string?, kolor: Color3, rozmiar: NumberSequence, predkosc: NumberRange,
	zycie: NumberRange, przysp: Vector3, swieci: number): ParticleEmitter
	local a = Instance.new("Attachment")
	a.Parent = rodzic
	local e = Instance.new("ParticleEmitter")
	e.Rate = 0
	if tekstura then
		e.Texture = tekstura
	end
	e.Color = ColorSequence.new(kolor)
	e.LightEmission = swieci
	e.LightInfluence = 0
	e.Size = rozmiar
	e.Speed = predkosc
	e.Lifetime = zycie
	e.Acceleration = przysp
	e.SpreadAngle = Vector2.new(60, 60)
	e.Rotation = NumberRange.new(0, 360)
	e.RotSpeed = NumberRange.new(-90, 90)
	e.Parent = a
	return e
end

------------------------------------------------------------ prawdziwy model wykutego przedmiotu
local function czesci(src: Instance, tylkoGlowna: boolean): { BasePart }
	local wszystkie, glowna = {}, nil
	for _, d in src:GetDescendants() do
		if d:IsA("BasePart") then
			table.insert(wszystkie, d)
			if d:GetAttribute("Glowna") == true and not glowna then
				glowna = d
			end
		end
	end
	if not (tylkoGlowna and glowna) then
		return wszystkie
	end
	local kosc = (glowna :: BasePart):GetAttribute("Kosc")
	local w = {}
	for _, p in wszystkie do
		if p == glowna or (kosc ~= nil and p:GetAttribute("Kosc") == kosc) then
			table.insert(w, p)
		end
	end
	return w
end

local function modelPrzedmiotu(id: string?, slot: string?): (Model?, boolean)
	if type(id) ~= "string" then
		return nil, false
	end
	local zbroje = RS:FindFirstChild("ZbrojeKota")
	local bronie = RS:FindFirstChild("BronieKlas")
	local src = (zbroje and zbroje:FindFirstChild(id)) or (bronie and bronie:FindFirstChild(id))
	if not src then
		return nil, false
	end
	local bron = bronie ~= nil and src.Parent == bronie
	local m = Instance.new("Model")
	m.Name = "Przedmiot_" .. id
	local lista = czesci(src, not bron)
	local para = false
	for _, p in lista do
		local c = p:Clone()
		for _, d in c:GetDescendants() do
			if d:IsA("JointInstance") or d:IsA("WeldConstraint") or d:IsA("Script") or d:IsA("LocalScript") then
				d:Destroy()
			end
		end
		c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch, c.CastShadow = true, false, false, false, false
		c.Parent = m
		if p:GetAttribute("Para") ~= nil then
			para = true
		end
	end
	if #m:GetChildren() == 0 then
		m:Destroy()
		return nil, false
	end
	if para then -- rękawice, buty: druga sztuka obok pierwszej
		local _, r = m:GetBoundingBox()
		for _, c in m:GetChildren() do
			local k = (c :: BasePart):Clone()
			k.CFrame = (c :: BasePart).CFrame + Vector3.new(r.X * 1.1, 0, 0)
			k.Parent = m
		end
		for _, c in m:GetChildren() do
			(c :: BasePart).CFrame -= Vector3.new(r.X * 0.55, 0, 0)
		end
	end
	local cf, rozm = m:GetBoundingBox()
	m.WorldPivot = cf
	-- broń, tarcza: najdłuższa oś pionowo (obraca się jak trofeum); zbroja zostaje w swojej postawie
	local orient = CFrame.identity
	if bron and slot ~= "OffHand" then
		if rozm.X >= rozm.Y and rozm.X >= rozm.Z then
			orient = CFrame.Angles(0, 0, math.rad(90))
		elseif rozm.Z >= rozm.Y and rozm.Z >= rozm.X then
			orient = CFrame.Angles(math.rad(90), 0, 0)
		end
	end
	m:PivotTo(orient)
	local maks = math.max(rozm.X, rozm.Y, rozm.Z)
	local cel = if bron then 2.8 else 2.1
	if maks > 0.01 then
		m:ScaleTo(cel / maks)
	end
	return m, true
end

------------------------------------------------------------ ukrywanie HUD, podpowiedzi „E” i własnej postaci
local function ukryj(s: any, zostaw: Instance?)
	s.ukryteGui = {}
	local pg = gracz:FindFirstChildOfClass("PlayerGui")
	if pg then
		for _, g in pg:GetChildren() do
			if g:IsA("ScreenGui") and g.Enabled and g ~= zostaw and g.Name ~= "KinoPasy" then
				g.Enabled = false
				table.insert(s.ukryteGui, g)
			end
		end
	end
	s.ppBylo = PPS.Enabled
	pcall(function()
		PPS.Enabled = false
	end)
	s.ukrytePostac = {}
	local ch = gracz.Character
	if ch then
		for _, d in ch:GetDescendants() do
			if d:IsA("BasePart") or d:IsA("Decal") then
				table.insert(s.ukrytePostac, d)
				d.LocalTransparencyModifier = 1
			end
		end
	end
end

local function pokaz(s: any)
	for _, g in s.ukryteGui or {} do
		if g.Parent then
			g.Enabled = true
		end
	end
	pcall(function()
		PPS.Enabled = if s.ppBylo == nil then true else s.ppBylo
	end)
	for _, d in s.ukrytePostac or {} do
		if d.Parent then
			(d :: any).LocalTransparencyModifier = 0
		end
	end
end

------------------------------------------------------------ pasy kinowe
local function pasy(s: any, widac: boolean)
	local pg = gracz:FindFirstChildOfClass("PlayerGui")
	if not pg then
		return
	end
	local g = pg:FindFirstChild("KinoPasy") :: ScreenGui?
	if not g then
		local n = Instance.new("ScreenGui")
		n.Name = "KinoPasy"
		n.IgnoreGuiInset = true
		n.ResetOnSpawn = false
		n.DisplayOrder = 5
		-- Karol 15.12, telefon: same pasy — od krawędzi do krawędzi ekranu (także pod wcięciem i paskiem gestów)
		pcall(function()
			n.ScreenInsets = Enum.ScreenInsets.None
		end)
		for _, gora in { true, false } do
			local f = Instance.new("Frame")
			f.Name = if gora then "Gora" else "Dol"
			f.BackgroundColor3 = Color3.new(0, 0, 0)
			f.BorderSizePixel = 0
			f.AnchorPoint = Vector2.new(0, if gora then 0 else 1)
			f.Position = UDim2.fromScale(0, if gora then 0 else 1)
			f.Size = UDim2.fromScale(1, 0)
			f.Parent = n
		end
		n.Parent = pg
		g = n
	end
	local h = if widac then 0.085 else 0
	for _, f in (g :: ScreenGui):GetChildren() do
		if f:IsA("Frame") then
			TS:Create(f, TweenInfo.new(0.45, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = UDim2.fromScale(1, h) }):Play()
		end
	end
end

------------------------------------------------------------ sprzątanie
local function sprzataj(s: any)
	workspace.CurrentCamera.CameraType = Enum.CameraType.Custom
	pokaz(s)
	if s.mag then
		pcall(SM.sprzataj, s)
	end
	if s.kowal then
		pcall(SKow.sprzataj, s)
	end
	if s.sakwa then
		pcall(SSak.sprzataj, s)
	end
	if s.polaczenie then
		s.polaczenie:Disconnect()
		s.polaczenie = nil
	end
	if s.folder.Parent then
		s.folder:Destroy()
	end
	if stan == s then
		stan = nil
	end
end

local function zakoncz(s: any, natychmiast: boolean)
	if stan ~= s or s.konczy then
		return
	end
	s.konczy = true
	pasy(s, false)
	local kam = workspace.CurrentCamera
	local start = kam.CFrame
	local powrot = s.kameraPrzed :: CFrame
	local t0 = os.clock()
	local CZAS = if natychmiast then 0 else 0.6
	if s.model then
		local m = s.model :: Model
		local skala = m:GetScale()
		task.spawn(function()
			for i = 1, 8 do
				if not m.Parent then
					break
				end
				m:ScaleTo(math.max(skala * (1 - i / 8), 0.01))
				task.wait(0.02)
			end
		end)
	end
	RunService:UnbindFromRenderStep("KinoLosowania")
	RunService:BindToRenderStep("KinoLosowania", Enum.RenderPriority.Camera.Value + 1, function()
		local x = if CZAS > 0 then math.clamp((os.clock() - t0) / CZAS, 0, 1) else 1
		local e = 1 - (1 - x) ^ 3
		kam.CFrame = start:Lerp(powrot, e)
		if x >= 1 then
			RunService:UnbindFromRenderStep("KinoLosowania")
			sprzataj(s)
		end
	end)
end

-- Karol 25.12 (zadanie: wielki przegląd przed premierą): siatka i tekstura wykutego przedmiotu pobierają się, gdy kowal
-- jeszcze kuje — na telefonie model jest gotowy w chwili odsłonięcia (wcześniej pobieranie ruszało dopiero wtedy)
local function wczytajWzor(id: any)
	if type(id) ~= "string" then
		return
	end
	local zbroje, bronie = RS:FindFirstChild("ZbrojeKota"), RS:FindFirstChild("BronieKlas")
	local wzor = (zbroje and zbroje:FindFirstChild(id)) or (bronie and bronie:FindFirstChild(id))
	if wzor then
		task.spawn(function()
			pcall(function()
				game:GetService("ContentProvider"):PreloadAsync({ wzor })
			end)
		end)
	end
end

------------------------------------------------------------ START
function K.start(rodzaj: string, dane: any)
	if stan then -- poprzednia scenka jeszcze trwa: sprzątamy ją od razu
		local s0 = stan
		s0.konczy = true
		RunService:UnbindFromRenderStep("KinoLosowania")
		sprzataj(s0)
		stan = nil
	end
	local d = if type(dane) == "table" then dane else {}
	if rodzaj == "kuznia" then
		wczytajWzor(d.przedmiot)
	end
	if rodzaj == "bizuteria" and not SSak then
		return -- okno gra wtedy scenkę 2D
	end
	local cel, akt = miejsce(rodzaj)
	if not cel then
		return
	end
	local kam = workspace.CurrentCamera
	local folder = Instance.new("Folder")
	folder.Name = "KinoLosowania"
	folder.Parent = workspace
	local s: any = { rodzaj = rodzaj, cel = cel, folder = folder, kameraPrzed = kam.CFrame, t0 = os.clock(),
		czas = if type(d.czas) == "number" then d.czas else 3.3 }
	stan = s
	ukryj(s, d.gui)
	pasy(s, true)
	local pomin: { Instance } = { folder }
	if gracz.Character then
		table.insert(pomin, gracz.Character)
	end
	for _, n in { "KuzniaScenka_kuznia", "KuzniaScenka_enchanter" } do
		local f = workspace:FindFirstChild(n)
		if f then
			table.insert(pomin, f)
		end
	end
	local kow = wezel({ "KowalProba", "Kuznia", "Kowal" })
	if kow then
		table.insert(pomin, kow)
	end
	local poz, patrz = kadr(cel, akt, pomin, rodzaj == "enchanter", rodzaj == "kuznia" and SKow ~= nil, rodzaj == "bizuteria")
	s.poz, s.patrz = poz, patrz
	s.najazd = 0 -- 0 → 1 przy wyniku
	s.wstrzas = 0
	kam.CameraType = Enum.CameraType.Scriptable

	local kotw = kotwica(folder, cel + Vector3.new(0, 1.3, 0))
	s.kotwica = kotw
	-- dym z kowadła i iskry spod młota (kuźnia), iskry magii (enchanter)
	local dym = emiter(kotw, grafika("KuzniaDym"), Color3.fromRGB(235, 232, 245),
		NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.5), NumberSequenceKeypoint.new(1, 1.6) }),
		NumberRange.new(0.4, 1.1), NumberRange.new(1.2, 2), Vector3.new(0, 0.9, 0), 0)
	dym.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(1, 1) })
	dym.SpreadAngle = Vector2.new(180, 180)
	dym.Rate = if rodzaj == "kuznia" then 7 else 3
	local iskry = emiter(kotw, grafika("KuzniaIskra"),
		if rodzaj == "kuznia" then Color3.fromRGB(255, 196, 90) else Color3.fromRGB(180, 140, 255),
		NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.32), NumberSequenceKeypoint.new(1, 0) }),
		NumberRange.new(6, 13), NumberRange.new(0.35, 0.7), Vector3.new(0, -26, 0), 1)
	iskry.Parent.Position = Vector3.new(0, -1.1, 0)
	s.iskry = iskry

	-- enchanter: scenka maga (krąg run, przedmiot na ladzie, promień, kule, reakcja maga)
	if rodzaj == "enchanter" and SM then
		local ok, w = pcall(SM.start, s, d, modelPrzedmiotu)
		if ok and w then
			s.mag = true
			s.fokus = s.m.srodek
			dym.Rate = 0
		elseif not ok then
			warn("[KinoLosowania] scenka maga: " .. tostring(w))
		end
	end

	-- biżuteria: sakwa 3D na ladzie maga (spadek, węzeł, drżenie w barwach rzadkości, wybuch, przedmiot wylatuje)
	if rodzaj == "bizuteria" then
		local ok, w = pcall(SSak.start, s, d)
		if ok and w then
			s.sakwa = true
			dym.Rate = 0
		else
			if not ok then
				warn("[KinoLosowania] scenka sakwy: " .. tostring(w))
			end
			d.dziala = false
			pasy(s, false)
			s.konczy = true
			sprzataj(s)
			kam.CFrame = s.kameraPrzed
			return
		end
	end

	-- kuźnia: scenka kowala (kopia kowala kuje w rytm bębna, iskry, „CLANG!”, rozżarzona sztaba)
	if rodzaj == "kuznia" and SKow then
		local ok, w = pcall(SKow.start, s, d)
		if ok and w then
			s.kowal = true
			dym.Rate = 3
		elseif not ok then
			warn("[KinoLosowania] scenka kowala: " .. tostring(w))
		end
	end

	-- chmurka mgły z „?” nad kowadłem (do końca bębna); przy scence kowala niżej i mniejsza — siedzi na sztabie,
	-- a młot kowala trafia w nią (D-236: „kowal kuł przedmiot zakryty chmurką”), głowa kowala zostaje nad nią
	if rodzaj == "kuznia" then
		local b = billboard(kotw, "Chmurka", 3.4, if s.kowal then Vector3.new(0, -0.6, 0) else Vector3.zero)
		local obraz = grafika("KuzniaChmuraPytajnik")
		local img: GuiObject
		if obraz then
			local il = Instance.new("ImageLabel")
			il.BackgroundTransparency = 1
			il.Image = obraz
			il.ScaleType = Enum.ScaleType.Fit
			img = il
		else
			local f = Instance.new("TextLabel")
			f.BackgroundColor3 = Color3.fromRGB(196, 188, 222)
			f.BackgroundTransparency = 0.15
			f.Text = "?"
			f.Font = Enum.Font.FredokaOne
			f.TextScaled = true
			f.TextColor3 = Color3.fromRGB(255, 206, 64)
			local c = Instance.new("UICorner")
			c.CornerRadius = UDim.new(0.5, 0)
			c.Parent = f
			local st = Instance.new("UIStroke")
			st.Thickness = 4
			st.Parent = f
			img = f
		end
		img.AnchorPoint = Vector2.new(0.5, 0.5)
		img.Position = UDim2.fromScale(0.5, 0.5)
		img.Size = UDim2.fromScale(0, 0)
		img.Parent = b
		TS:Create(img, TweenInfo.new(0.5, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Size = UDim2.fromScale(1, 1) }):Play()
		s.chmurka = img
	end

	-- uderzenia młota: najniższy punkt obucha w ręce kowala = iskry, wstrząs, dmuchnięcie chmurki
	local obuch = kow and kow:FindFirstChild("Obuch", true)
	local poprzY, wDol = nil, false
	local ostatnie = 0
	s.polaczenie = RunService.Heartbeat:Connect(function(dt)
		local t = os.clock() - s.t0
		if s.mag then
			local ok, blad = pcall(SM.krok, s, t, dt)
			if not ok and not s.bladMaga then
				s.bladMaga = true
				warn("[KinoLosowania] scenka maga: " .. tostring(blad))
			end
		end
		if s.sakwa then
			local ok, blad = pcall(SSak.krok, s, t, dt)
			if not ok and not s.bladSakwy then
				s.bladSakwy = true
				warn("[KinoLosowania] scenka sakwy: " .. tostring(blad))
			end
		end
		if s.kowal then
			local ok, blad = pcall(SKow.krok, s, t, dt)
			if not ok and not s.bladKowala then
				s.bladKowala = true
				warn("[KinoLosowania] scenka kowala: " .. tostring(blad))
			end
		elseif obuch and obuch:IsA("BasePart") then
			local y = obuch.Position.Y
			if poprzY then
				if y < poprzY - 0.004 then
					wDol = true
				elseif wDol and y > poprzY + 0.004 then
					wDol = false
					if t - ostatnie > 0.25 and not s.wynik then
						ostatnie = t
						iskry:Emit(9)
						s.wstrzas = 0.08
						s.dmuch = t
					end
				end
			end
			poprzY = y
		elseif rodzaj ~= "kuznia" and not s.mag and not s.sakwa and t - ostatnie > 0.6 and not s.wynik then
			ostatnie = t
			iskry:Emit(5)
		end
		-- chmurka oddycha i lekko się buja; po uderzeniu krótko „puchnie”
		if s.chmurka and not s.wynik and t > 0.5 then
			local dm = if s.dmuch then math.max(0, 1 - (t - s.dmuch) / 0.2) else 0
			local k = (1 + math.sin(t * 3.2) * 0.04 + dm * 0.08) * (s.chmurkaSkala or 1)
			s.chmurka.Size = UDim2.fromScale(k, k)
			s.chmurka.Rotation = math.sin(t * 1.7) * 6
		end
		-- model przedmiotu kręci się nad kowadłem
		if s.model and s.model.Parent then
			local unos = math.sin(t * 2) * 0.08
			s.model:PivotTo(CFrame.new(cel + Vector3.new(0, 1.55 + unos, 0)) * CFrame.Angles(0, t * 1.4, 0) * s.orient)
		end
	end)

	-- kamera: przejazd z kamery gracza w kadr, powolny obrót wokół celu, najazd przy wyniku, wstrząs przy uderzeniach
	local start = kam.CFrame
	RunService:BindToRenderStep("KinoLosowania", Enum.RenderPriority.Camera.Value + 1, function(dt)
		if s.konczy then
			return
		end
		local t = os.clock() - s.t0
		local wej = 1 - (1 - math.clamp(t / 0.8, 0, 1)) ^ 3
		local kier = s.poz - s.patrz
		local orb = math.rad(math.sin(t * 0.35) * 6)
		kier = Vector3.new(kier.X * math.cos(orb) - kier.Z * math.sin(orb), kier.Y, kier.X * math.sin(orb) + kier.Z * math.cos(orb))
		local najazd = s.najazd :: number
		local patrz = s.patrz:Lerp((s.fokus or cel) + Vector3.new(0, 1.5, 0), najazd * 0.8)
		local poz = patrz + kier * (1 - 0.38 * najazd)
		local cf = CFrame.lookAt(poz, patrz)
		if s.wstrzas > 0 then
			local w = s.wstrzas
			cf *= CFrame.new((math.random() - 0.5) * w, (math.random() - 0.5) * w, 0)
			s.wstrzas = math.max(0, w - dt * 0.6)
		end
		kam.CFrame = start:Lerp(cf, wej)
		for _, p in s.ukrytePostac do -- kamera Robloxa potrafi to co klatkę przywracać
			(p :: any).LocalTransparencyModifier = 1
		end
	end)

	-- bezpiecznik: okno nie przysłało „koniec” (błąd, zamknięcie gry) → po 40 s wszystko wraca
	task.delay(40, function()
		if stan == s then
			zakoncz(s, false)
		end
	end)
end

------------------------------------------------------------ WYNIK (bęben stanął)
function K.wynik(rodzaj: string, dane: any)
	local s = stan
	if not s or s.rodzaj ~= rodzaj or s.wynik then
		return
	end
	local d = if type(dane) == "table" then dane else {}
	s.wynik = true
	local kol: Color3 = if typeof(d.kolor) == "Color3" then d.kolor else Color3.new(1, 1, 1)
	local mocna = d.mocna == true
	-- chmurka pęka
	if s.chmurka then
		local c = s.chmurka
		TS:Create(c, TweenInfo.new(0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = UDim2.fromScale(1.7, 1.7) }):Play()
		if c:IsA("ImageLabel") then
			TS:Create(c, TweenInfo.new(0.3), { ImageTransparency = 1 }):Play()
		else
			TS:Create(c, TweenInfo.new(0.3), { BackgroundTransparency = 1, TextTransparency = 1 }):Play()
			local st = c:FindFirstChildOfClass("UIStroke")
			if st then
				TS:Create(st, TweenInfo.new(0.3), { Transparency = 1 }):Play()
			end
		end
	end
	-- rozbłysk w kolorze rzadkości
	local b = billboard(s.kotwica, "Rozblysk", if mocna then 7 else 5, Vector3.new(0, 0.2, 0))
	local roz = grafika("KuzniaRozblysk")
	local fl: GuiObject
	if roz then
		local il = Instance.new("ImageLabel")
		il.BackgroundTransparency = 1
		il.Image = roz
		il.ImageColor3 = Color3.new(1, 1, 1):Lerp(kol, 0.55)
		fl = il
	else
		local f = Instance.new("Frame")
		f.BackgroundColor3 = kol
		local c = Instance.new("UICorner")
		c.CornerRadius = UDim.new(0.5, 0)
		c.Parent = f
		fl = f
	end
	fl.AnchorPoint = Vector2.new(0.5, 0.5)
	fl.Position = UDim2.fromScale(0.5, 0.5)
	fl.Size = UDim2.fromScale(0.1, 0.1)
	fl.Parent = b
	TS:Create(fl, TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = UDim2.fromScale(1, 1), Rotation = 25 }):Play()
	task.delay(if mocna then 0.9 else 0.45, function()
		if fl.Parent then
			local cel: any = if fl:IsA("ImageLabel") then { ImageTransparency = if mocna then 0.55 else 1 } else { BackgroundTransparency = 1 }
			TS:Create(fl, TweenInfo.new(0.5), cel):Play()
		end
	end)
	if mocna and fl.Parent then -- Epic i wyżej: promienie zostają za przedmiotem i powoli się kręcą
		task.spawn(function()
			while fl.Parent and stan == s and not s.konczy do
				fl.Rotation += 0.6
				task.wait()
			end
		end)
	end
	if s.mag then
		pcall(SM.wynik, s, kol, mocna)
	end
	if s.kowal then
		pcall(SKow.wynik, s, kol, mocna)
	end
	s.iskry.Color = ColorSequence.new(kol)
	s.iskry:Emit(if mocna then 45 else 22)
	s.wstrzas = if mocna then 0.22 else 0.1
	-- przedmiot: prawdziwy model albo ikona na tabliczce
	if rodzaj == "kuznia" then
		local m, jest = modelPrzedmiotu(d.przedmiot, d.slot)
		if m and jest then
			s.orient = m:GetPivot().Rotation
			local skala = m:GetScale()
			m:ScaleTo(skala * 0.3)
			local h = Instance.new("Highlight")
			h.FillTransparency = 1
			h.OutlineColor = kol
			h.OutlineTransparency = 0
			h.DepthMode = Enum.HighlightDepthMode.Occluded
			h.Parent = m
			local sw = Instance.new("PointLight")
			sw.Color = kol
			sw.Range = if mocna then 12 else 8
			sw.Brightness = if mocna then 3 else 1.6
			sw.Parent = s.kotwica
			m.Parent = s.folder
			s.model = m
			task.spawn(function()
				for i = 1, 12 do
					if not m.Parent then
						return
					end
					local x = i / 12
					local e = 1 + 2.7 * (x - 1) ^ 3 + 1.7 * (x - 1) ^ 2 -- Back out
					m:ScaleTo(skala * math.max(0.3 + 0.7 * e, 0.05))
					task.wait(0.025)
				end
			end)
		elseif type(d.ikona) == "string" and d.ikona ~= "" then
			local tb = billboard(s.kotwica, "Ikona", 2.8, Vector3.new(0, 0.3, 0))
			local il = Instance.new("ImageLabel")
			il.BackgroundTransparency = 1
			il.Image = d.ikona
			il.AnchorPoint = Vector2.new(0.5, 0.5)
			il.Position = UDim2.fromScale(0.5, 0.5)
			il.Size = UDim2.fromScale(0.2, 0.2)
			il.Parent = tb
			TS:Create(il, TweenInfo.new(0.35, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Size = UDim2.fromScale(1, 1) }):Play()
		end
	end
	-- najazd kamery na wynik
	local t0 = os.clock()
	task.spawn(function()
		while stan == s and not s.konczy do
			local x = math.clamp((os.clock() - t0) / 0.6, 0, 1)
			s.najazd = 1 - (1 - x) ^ 3
			if x >= 1 then
				break
			end
			task.wait()
		end
	end)
end

------------------------------------------------------------ KONIEC (karta wyniku zamknięta)
function K.koniec(rodzaj: string, _dane: any)
	local s = stan
	if s and s.rodzaj == rodzaj then
		zakoncz(s, false)
	end
end

return K
