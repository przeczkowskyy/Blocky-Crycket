--[[
	EfektyPetow — motywy efektów petów epickich i legendarnych (ModuleScript w Workspace/PetyProba/Moduly; używa go
	KlientPetow i podgląd swiat/pety_proba/podglad_candy.py). Tylko obraz u gracza: części lokalne, bez kolizji.
	Wybór motywu: D.efekty_rzadkosci.pety.<id>.motyw. Zasady (skill .claude/skills/animacje-i-efekty/SKILL.md):
	zbieranie światła → krótki, jasny szczyt → szybkie gaśnięcie; miękkie światło, fale i iskry, BEZ kolczastych gwiazdek.

	Motywy:
		swietliki  (epicki, Glow Owl)      — smugi świetlików, migocząca latarenka, łuna pod łapkami, drobne iskry;
		                                     popis „Firefly Glow”: iskry zlatują się do sowy → błysk, fala, rój na boki
		krysztaly  (legendarny, Grove Fawn) — poświata poroża, trzy kryształy na orbitach ze wstęgami, złote iskry,
		                                     kwiaty wyrastające za kopytkami w marszu; popis „Crystal Bloom”: światło
		                                     ściąga do poroża → tupnięcie → dwie fale, słup światła, krąg kryształów
		                                     i kwiatów z ziemi, deszcz liści

		nowy(motyw, u, H)  → e albo nil   — u = uchwyt RigPetow, H = wysokość peta w studach
		krok(e, stan)                     — co klatkę; stan = { teraz, ziemia = CFrame pod petem, od = s od uderzenia
		                                     popisu, przed = s do uderzenia albo nil, chod = bool }
		pokaz(e, bool)                    — daleko od kamery: emitery stoją, części znikają
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local E = {}

local KULA = "rbxasset://textures/particles/explosion01_implosion_main.dds" -- miękka kula światła (wbudowana)
local FALA = "rbxassetid://138711758310934" -- KuzniaPierscien z assets/manifest.json (wgrany wcześniej)
local LISC = "rbxassetid://74456731614971" -- KuzniaSklLisc z assets/manifest.json (wgrana wcześniej)
local UKRYTE = CFrame.new(0, -5000, 0)
local BIALY = Color3.new(1, 1, 1)
-- gra dzieje się w jasnym dniu: pełne mieszanie addytywne (1) na jasnym niebie i trawie wybiela każdy kolor,
-- dlatego cząstki mają nasycone barwy i niską emisję, a 1 dostaje tylko krótki błysk
local EMISJA = 0.1
local hex = Color3.fromHex

------------------------------------------------------------------ krzywe (nigdy liniowo)
local function wyjscie(x: number): number -- szybki start, miękki koniec
	x = math.clamp(x, 0, 1)
	return 1 - (1 - x) ^ 4
end

local function wejscie(x: number): number
	x = math.clamp(x, 0, 1)
	return x * x * x
end

local function sprezyscie(x: number): number -- 0 → 1 z lekkim przestrzeleniem
	x = math.clamp(x, 0, 1)
	local c = 1.9
	return 1 + (c + 1) * (x - 1) ^ 3 + c * (x - 1) ^ 2
end

local function ciag(a): NumberSequence -- ciag({ t, v, t, v, … })
	local w = {}
	for i = 1, #a, 2 do
		table.insert(w, NumberSequenceKeypoint.new(a[i], a[i + 1]))
	end
	return NumberSequence.new(w)
end

local function barwy(a): ColorSequence -- barwy({ t, kolor, t, kolor, … })
	local w = {}
	for i = 1, #a, 2 do
		table.insert(w, ColorSequenceKeypoint.new(a[i], a[i + 1]))
	end
	return ColorSequence.new(w)
end

------------------------------------------------------------------ budulec
local function czesc(e, nazwa: string, ksztalt: Enum.PartType, rozmiar: Vector3, kolor: Color3, mat: Enum.Material): Part
	local c = Instance.new("Part")
	c.Name = nazwa
	c.Shape, c.Size, c.Color, c.Material = ksztalt, rozmiar, kolor, mat
	c.TopSurface, c.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch, c.CastShadow = true, false, false, false, false
	c.CFrame = UKRYTE
	c.Parent = e.folder
	return c
end

local function punkt(rodzic: Instance, poz: Vector3): Attachment
	local a = Instance.new("Attachment")
	a.Name = "FxPunkt"
	a.Position = poz
	a.Parent = rodzic
	return a
end

-- emiter: ciągły (rate > 0, trafia na listę e.ciagle) albo tylko na :Emit() (rate = 0)
local function emiter(e, rodzic: Instance, w): ParticleEmitter
	local p = Instance.new("ParticleEmitter")
	p.Enabled = false
	p.LightInfluence = 0
	p.LightEmission = EMISJA
	p.Texture = KULA
	p.Rate = 0
	for k, v in w do
		p[k] = v
	end
	p.Parent = rodzic
	if p.Rate > 0 then
		p.Enabled = true
		table.insert(e.ciagle, p)
	end
	return p
end

local function swiatlo(rodzic: Instance, kolor: Color3, zasieg: number): PointLight
	local l = Instance.new("PointLight")
	l.Color, l.Range, l.Brightness, l.Shadows = kolor, zasieg, 0, false
	l.Parent = rodzic
	return l
end

-- wstęga za ruchomym punktem
local function wstega(e, rodzic: Instance, srodek: Vector3, szer: number, czas: number, kolory: ColorSequence): Trail
	local t = Instance.new("Trail")
	t.Attachment0 = punkt(rodzic, srodek + Vector3.new(0, szer / 2, 0))
	t.Attachment1 = punkt(rodzic, srodek - Vector3.new(0, szer / 2, 0))
	t.Lifetime, t.MinLength, t.FaceCamera = czas, 0.03, true
	t.Color, t.LightEmission, t.LightInfluence = kolory, EMISJA, 0
	t.Transparency = ciag({ 0, 0.1, 0.5, 0.4, 1, 1 })
	t.WidthScale = ciag({ 0, 1, 1, 0 })
	t.Parent = rodzic
	table.insert(e.ciagle, t)
	return t
end

-- płytka z grafiką leżąca na ziemi (łuna, pierścień fali). Cząstki VelocityPerpendicular się tu nie sprawdziły:
-- limit rozmiaru 10 studów i słaba widoczność; naklejka daje pełną kontrolę nad średnicą i zanikaniem
local function plytka(e, grafika: string, kolor: Color3)
	local p = czesc(e, "Plytka", Enum.PartType.Block, Vector3.new(1, 0.05, 1), kolor, Enum.Material.SmoothPlastic)
	p.Transparency = 1
	local d = Instance.new("Decal")
	d.Face, d.Texture, d.Color3, d.Transparency = Enum.NormalId.Top, grafika, kolor, 1
	d.Parent = p
	return { p = p, d = d }
end

local function poloz(pl, srodek: Vector3, wys: number, sred: number, przezr: number, obrot: number?)
	pl.p.Size = Vector3.new(math.max(sred, 0.05), 0.05, math.max(sred, 0.05))
	pl.p.CFrame = CFrame.new(srodek + Vector3.new(0, wys, 0)) * CFrame.Angles(0, obrot or 0, 0)
	pl.d.Transparency = math.clamp(przezr, 0, 1)
end

-- fala po ziemi: start(i, opóźnienie, średnica końcowa, czas)
local function krokFal(e, s)
	for _, f in e.fale do
		local w = s.teraz - f.start
		if w >= 0 and w < f.czas then
			local x = w / f.czas
			poloz(f.pl, f.srodek, 0.05, e.H * (0.5 + (f.sred - 0.5) * wyjscie(x)), 0.05 + 0.95 * wejscie(x))
		elseif f.pl.d.Transparency < 1 then
			f.pl.d.Transparency = 1
			f.pl.p.CFrame = UKRYTE
		end
	end
end

local function pusc(e, i: number, s, opoznienie: number, sred: number, czas: number)
	local f = e.fale[i]
	f.start, f.srodek, f.sred, f.czas = s.teraz + opoznienie, s.ziemia.Position, sred, czas
end

-- wspólne: podstawa pod petem, łuna, fala, błysk i zbieranie światła
local function podstawa(e, kol: Color3, kol2: Color3)
	local H = e.H
	e.baza = czesc(e, "Baza", Enum.PartType.Block, Vector3.new(0.2, 0.2, 0.2), kol, Enum.Material.SmoothPlastic)
	e.baza.Transparency = 1
	e.klatka = czesc(e, "Zbieranie", Enum.PartType.Ball, Vector3.one * H * 2.1, kol, Enum.Material.SmoothPlastic)
	e.klatka.Transparency = 1
	e.lampa = swiatlo(e.klatka, kol, H * 2.6)
	e.luna = plytka(e, KULA, kol2)
	e.fale = {}
	for i, k in { kol, kol2 } do
		e.fale[i] = { pl = plytka(e, FALA, k), start = -math.huge, srodek = Vector3.zero, sred = 3, czas = 0.6 }
	end
	e.blysk = emiter(e, punkt(e.klatka, Vector3.zero), { Speed = NumberRange.new(0), LockedToPart = true, Lifetime = NumberRange.new(0.28), Size = ciag({ 0, 0.4 * H, 0.22, 1.5 * H, 1, 0.9 * H }),
		Transparency = ciag({ 0, 0.2, 0.22, 0.45, 1, 1 }), Color = barwy({ 0, BIALY, 1, kol }), LightEmission = 1, ZOffset = 0.6 })
	e.zbior = emiter(e, e.klatka, { Shape = Enum.ParticleEmitterShape.Sphere, ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface,
		ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward, Speed = NumberRange.new(2.1 * H, 2.5 * H),
		Lifetime = NumberRange.new(0.36, 0.44), LockedToPart = true,
		Orientation = Enum.ParticleOrientation.VelocityParallel, Squash = NumberSequence.new(-1), -- ujemny Squash = smuga wzdłuż lotu
		Size = ciag({ 0, 0, 0.3, 0.26 * H, 1, 0.1 * H }),
		Transparency = ciag({ 0, 1, 0.2, 0, 1, 0.1 }), Color = barwy({ 0, kol, 1, kol2 }) })
	e.zbiorIle = 0
end

------------------------------------------------------------------ MOTYW: świetliki (epicki)
local function swietliki(e)
	local u, H = e.u, e.H
	local ZOL, LIM, FIO = hex("FFD23D"), hex("C4F23A"), hex("9A5CFF")
	podstawa(e, hex("FFC21F"), FIO)
	e.lunaSred, e.lunaPrzezr = 1.9, 0.42
	for i = 1, 3 do
		local kosc = u.model:FindFirstChild("Swietlik" .. i)
		local cz = kosc and kosc:FindFirstChildWhichIsA("BasePart")
		if cz then
			wstega(e, cz, Vector3.zero, 0.07 * H, 0.5, barwy({ 0, BIALY, 0.2, LIM, 1, FIO }))
			emiter(e, punkt(cz, Vector3.zero), { Rate = 5, Speed = NumberRange.new(0), LockedToPart = true,
				Lifetime = NumberRange.new(0.4), Size = ciag({ 0, 0.3 * H, 0.5, 0.4 * H, 1, 0.3 * H }),
				Transparency = ciag({ 0, 1, 0.5, 0.45, 1, 1 }), Color = ColorSequence.new(LIM) })
		end
	end
	local lat = u.model:FindFirstChild("Latarenka")
	local szklo = lat and lat:FindFirstChild("Latarenka swiatlo")
	if szklo then
		e.latarka = swiatlo(szklo, hex("FFCF70"), H * 1.6)
		emiter(e, punkt(szklo, Vector3.zero), { Rate = 3, Speed = NumberRange.new(0), LockedToPart = true,
			Lifetime = NumberRange.new(0.9), Size = ciag({ 0, 0.5 * H, 0.5, 0.62 * H, 1, 0.5 * H }),
			Transparency = ciag({ 0, 1, 0.5, 0.5, 1, 1 }), Color = ColorSequence.new(hex("FFC65A")) })
	end
	emiter(e, e.klatka, { Shape = Enum.ParticleEmitterShape.Sphere, Rate = 2.5, Lifetime = NumberRange.new(1.4, 2.2),
		EmissionDirection = Enum.NormalId.Top, Speed = NumberRange.new(0), Acceleration = Vector3.new(0, 0.28 * H, 0),
		Size = ciag({ 0, 0, 0.2, 0.11 * H, 0.7, 0.08 * H, 1, 0 }), Transparency = ciag({ 0, 1, 0.2, 0.1, 1, 1 }),
		Color = barwy({ 0, ZOL, 1, FIO }) })
	-- rój po uderzeniu: wylatuje szybko, hamuje i powoli unosi się w górę
	e.roj = emiter(e, e.klatka, { Shape = Enum.ParticleEmitterShape.Sphere, ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume,
		ShapePartial = 0.3, Speed = NumberRange.new(2.2 * H, 3.6 * H), Drag = 4.5, Acceleration = Vector3.new(0, 0.7 * H, 0),
		Lifetime = NumberRange.new(0.9, 1.6), Size = ciag({ 0, 0.22 * H, 0.15, 0.16 * H, 0.75, 0.1 * H, 1, 0 }),
		Transparency = ciag({ 0, 0, 0.6, 0.15, 1, 1 }), Color = barwy({ 0, hex("FFE45C"), 0.3, hex("FFC21F"), 1, hex("FF8A1F") }) })
	e.zbiorTempo = 34
	e.naUderzenie = function(s)
		e.blysk:Emit(1)
		pusc(e, 1, s, 0, 2.9, 0.55)
		e.roj:Emit(18)
	end
	e.ruch = function(s)
		if e.latarka then
			-- migotanie płomienia: dwie niewspółmierne sinusoidy zamiast losowania
			e.latarka.Brightness = 0.9 + 0.22 * math.sin(s.t * 7.3) + 0.14 * math.sin(s.t * 12.1)
				+ 2.2 * math.exp(-math.max(s.od, 0) * 3)
		end
	end
end

------------------------------------------------------------------ MOTYW: kryształy (legendarny)
local ILE_KRYSZTALOW = 8
local ILE_KWIATOW = 12 -- pula: ślad w marszu i krąg popisu

local function nowyKwiat(e, i: number)
	local barwa = ({ hex("FF8FC4"), hex("FFD75E"), hex("8FF0E4"), hex("C9A2FF") })[(i - 1) % 4 + 1]
	local k = { start = -math.huge, czas = 0, cf = UKRYTE, skala = 1, widac = false, czesci = {} }
	for j = 1, 2 do
		local p = czesc(e, "Platek", Enum.PartType.Block, Vector3.one, barwa, Enum.Material.SmoothPlastic)
		local sm = Instance.new("SpecialMesh")
		sm.MeshType = Enum.MeshType.Sphere
		sm.Parent = p
		k.czesci[j] = p
	end
	k.czesci[3] = czesc(e, "Srodek kwiatu", Enum.PartType.Ball, Vector3.one, hex("FFF3B0"), Enum.Material.Neon)
	return k
end

local function posadz(e, cf: CFrame, skala: number, start: number, czas: number)
	e.kwiatNr = e.kwiatNr % #e.kwiaty + 1
	local k = e.kwiaty[e.kwiatNr]
	k.cf, k.skala, k.start, k.czas = cf, skala, start, czas
end

local function krokKwiatu(k, H: number, teraz: number)
	local w = teraz - k.start
	if w < 0 or w > k.czas then
		if k.widac then
			k.widac = false
			for _, p in k.czesci do
				p.CFrame = UKRYTE
			end
		end
		return
	end
	k.widac = true
	local s = sprezyscie(w / 0.28) * (1 - wejscie((w - k.czas + 0.35) / 0.35)) * k.skala * H
	s = math.max(s, 0.02)
	local cf = k.cf * CFrame.Angles(0, w * 0.9, 0) * CFrame.new(0, 0.05 * s, 0)
	k.czesci[1].Size = Vector3.new(0.3, 0.07, 0.13) * s
	k.czesci[2].Size = Vector3.new(0.13, 0.07, 0.3) * s
	k.czesci[3].Size = Vector3.one * 0.11 * s
	k.czesci[1].CFrame, k.czesci[2].CFrame = cf, cf
	k.czesci[3].CFrame = cf * CFrame.new(0, 0.03 * s, 0)
end

local function krysztaly(e)
	local u, H = e.u, e.H
	local ZL, TUR, JAS, ROZ = hex("FFC02E"), hex("1FD6C4"), hex("8FF5E8"), hex("FF6FBB")
	podstawa(e, ZL, TUR)
	-- łuna pod kopytkami (turkus) i złoty pierścień, który wolno oddycha
	e.lunaSred, e.lunaPrzezr = 2.4, 0.25
	e.obrecz = plytka(e, FALA, ZL)
	-- złote iskry w górę
	emiter(e, e.klatka, { Shape = Enum.ParticleEmitterShape.Sphere, Rate = 6, Lifetime = NumberRange.new(1.3, 2.1),
		Speed = NumberRange.new(0), Acceleration = Vector3.new(0, 0.34 * H, 0),
		Size = ciag({ 0, 0, 0.2, 0.12 * H, 0.7, 0.07 * H, 1, 0 }), Transparency = ciag({ 0, 1, 0.2, 0.05, 1, 1 }),
		Color = barwy({ 0, hex("FFD84A"), 0.5, ZL, 1, TUR }) })
	-- poroże: poświata i lampka
	local por = u.model:FindFirstChild("Poroze")
	if por then
		for _, zn in { 1, -1 } do
			emiter(e, punkt(por, Vector3.new(zn * 0.22 * H, 0.06 * H, 0)), { Rate = 3, Speed = NumberRange.new(0),
				LockedToPart = true, Lifetime = NumberRange.new(1), Size = ciag({ 0, 0.42 * H, 0.5, 0.56 * H, 1, 0.42 * H }),
				Transparency = ciag({ 0, 1, 0.5, 0.55, 1, 1 }), Color = ColorSequence.new(TUR), ZOffset = -0.3 })
		end
		e.poroze = por
		e.lampaPoroza = swiatlo(por, TUR, H * 1.8)
		e.zaplon = emiter(e, punkt(por, Vector3.zero), { Rate = 0, Speed = NumberRange.new(0), LockedToPart = true,
			Lifetime = NumberRange.new(0.3), Size = ciag({ 0, 0.5 * H, 0.5, 1.1 * H, 1, 0.7 * H }),
			Transparency = ciag({ 0, 1, 0.5, 0.35, 1, 1 }), Color = barwy({ 0, TUR, 1, BIALY }), Brightness = 1.6 })
	end
	-- trzy kryształy na pochylonych orbitach, każdy ze wstęgą
	e.orbity = {}
	for i = 1, 3 do
		local kol = ({ TUR, ZL, ROZ })[i]
		local c = czesc(e, "Krysztal orbita", Enum.PartType.Block, Vector3.new(0.075, 0.17, 0.075) * H, kol, Enum.Material.Neon)
		local sm = Instance.new("SpecialMesh")
		sm.MeshType = Enum.MeshType.Sphere
		sm.Scale = Vector3.new(1, 1.15, 1)
		sm.Parent = c
		wstega(e, c, Vector3.zero, 0.09 * H, 0.55, barwy({ 0, kol, 1, ({ ZL, ROZ, TUR })[i] }))
		e.orbity[i] = c
	end
	e.kwiaty, e.kwiatNr, e.sladCzas, e.sladBok = {}, 0, 0, 1
	for i = 1, ILE_KWIATOW do
		e.kwiaty[i] = nowyKwiat(e, i)
	end
	e.pylek = emiter(e, e.baza, { Speed = NumberRange.new(0.5 * H, 1.1 * H), EmissionDirection = Enum.NormalId.Top,
		SpreadAngle = Vector2.new(60, 60), Drag = 2, Lifetime = NumberRange.new(0.5, 0.9),
		Size = ciag({ 0, 0.1 * H, 1, 0 }), Transparency = ciag({ 0, 0.1, 1, 1 }), Color = barwy({ 0, hex("FFF2B8"), 1, ROZ }) })
	-- popis: krąg kryształów z ziemi, słup światła, deszcz liści i iskry
	e.krysztaly = {}
	for i = 1, ILE_KRYSZTALOW do
		local kol = ({ TUR, hex("57C8FF"), ROZ })[(i - 1) % 3 + 1]
		e.krysztaly[i] = { kat = (i - 1) * 2 * math.pi / ILE_KRYSZTALOW, wys = (0.5 + 0.35 * ((i * 3) % 5) / 4) * H, widac = false,
			a = czesc(e, "Krysztal ziemi", Enum.PartType.CornerWedge, Vector3.one * 0.1, kol:Lerp(BIALY, 0.35), Enum.Material.SmoothPlastic),
			b = czesc(e, "Krysztal ziemi", Enum.PartType.CornerWedge, Vector3.one * 0.1, kol, Enum.Material.SmoothPlastic) }
	end
	e.slup = czesc(e, "Slup", Enum.PartType.Block, Vector3.new(0.1, 0.1, 0.1), ZL, Enum.Material.SmoothPlastic)
	e.slup.Transparency = 1
	local belki = {}
	for j, w in { { 1.5, 0.45, ZL }, { 0.7, 0.1, hex("FFF6D2") } } do
		local b = Instance.new("Beam")
		b.Attachment0 = punkt(e.slup, Vector3.zero)
		b.Attachment1 = punkt(e.slup, Vector3.new(0, 3.2 * H, 0))
		b.FaceCamera, b.LightEmission, b.LightInfluence, b.Segments = true, 0.5, 0, 6
		b.Color = barwy({ 0, w[3], 1, TUR })
		b.Transparency = ciag({ 0, w[2], 0.5, 0.5 + w[2] / 2, 1, 1 })
		b.Enabled = false
		b.Parent = e.slup
		belki[j] = { b = b, szer = w[1] * H }
	end
	e.belki = belki
	e.iskry = emiter(e, e.klatka, { Shape = Enum.ParticleEmitterShape.Sphere, ShapePartial = 0.3,
		Speed = NumberRange.new(3 * H, 5 * H), Drag = 5, Acceleration = Vector3.new(0, -0.5 * H, 0),
		Lifetime = NumberRange.new(0.7, 1.3), Size = ciag({ 0, 0.22 * H, 0.2, 0.16 * H, 1, 0 }),
		Transparency = ciag({ 0, 0, 0.7, 0.1, 1, 1 }), Color = barwy({ 0, hex("FFD84A"), 0.3, hex("FFB01F"), 1, TUR }) })
	e.liscie = emiter(e, e.klatka, { Texture = LISC, LightEmission = 0, LightInfluence = 0.4, EmissionDirection = Enum.NormalId.Top,
		Shape = Enum.ParticleEmitterShape.Sphere, ShapePartial = 0.4, Speed = NumberRange.new(1.8 * H, 3 * H), Drag = 2.6,
		Acceleration = Vector3.new(0, -1.5 * H, 0), Lifetime = NumberRange.new(1.4, 2.1), Rotation = NumberRange.new(0, 360),
		RotSpeed = NumberRange.new(-220, 220), Size = ciag({ 0, 0.03 * H, 0.1, 0.12 * H, 0.8, 0.1 * H, 1, 0 }),
		Transparency = ciag({ 0, 0, 0.8, 0, 1, 1 }) })
	e.zbiorTempo = 60

	local krag = CFrame.identity -- gdzie tupnął (kryształy zostają w miejscu, gdy pet odejdzie)
	e.naUderzenie = function(s)
		krag = s.ziemia
		e.blysk:Emit(1)
		pusc(e, 1, s, 0, 3.9, 0.65)
		pusc(e, 2, s, 0.12, 3.1, 0.6) -- druga fala chwilę po pierwszej
		e.iskry:Emit(26)
		e.liscie:Emit(14)
		for i = 1, 8 do
			local k = (i - 0.5) * 2 * math.pi / 8
			local r = (if i % 2 == 0 then 0.82 else 1.42) * H
			posadz(e, krag * CFrame.new(math.sin(k) * r, 0, math.cos(k) * r), 1.25, s.teraz + 0.1 + 0.16 * r / H, 1.9 + 0.05 * i)
		end
	end

	e.ruch = function(s)
		local t, od = s.t, s.od
		local srodek = s.ziemia.Position
		poloz(e.obrecz, srodek, 0.04, H * (1.5 + 0.08 * math.sin(t * 1.9)), 0.3 + 0.12 * math.sin(t * 1.9 + 1))
		local moc = if s.przed then 1 - math.clamp(s.przed / 0.9, 0, 1) else 0
		-- orbity: w zbieraniu ciaśniej, szybciej i wyżej (do poroża), po uderzeniu szeroko
		local odlot = math.exp(-math.max(od, 0) * 2.2) * (if od >= 0 then 1 else 0)
		e.katOrbit = (e.katOrbit or 0) + s.dt * (1.5 + 7 * moc + 5 * odlot)
		for i, c in e.orbity do
			local f = (i - 1) * 2 * math.pi / 3
			local r = H * (0.86 - 0.5 * moc + 0.7 * odlot)
			local lok = CFrame.Angles(0, f, 0) * CFrame.Angles(math.rad(24) * (1 - moc), 0, 0)
				* CFrame.new(math.sin(e.katOrbit + f) * r, 0.05 * H * math.sin(t * 1.9 + f), math.cos(e.katOrbit + f) * r)
			c.CFrame = CFrame.new(srodek + Vector3.new(0, H * (0.56 + 0.34 * moc), 0)) * lok * CFrame.Angles(0, t * 2, 0.35)
		end
		if e.lampaPoroza then
			e.lampaPoroza.Brightness = 0.7 + 0.2 * math.sin(t * 2.1) + 2.6 * wejscie(moc) + 1.5 * odlot
			if moc > 0.15 and s.teraz >= (e.zaplonCzas or 0) then
				e.zaplonCzas = s.teraz + 0.1
				e.zaplon:Emit(1)
			end
		end
		-- marsz: kwiat za kopytkami, na przemian z lewej i prawej
		if s.chod and s.teraz >= e.sladCzas then
			e.sladCzas = s.teraz + 0.24
			e.sladBok = -e.sladBok
			posadz(e, s.ziemia * CFrame.new(e.sladBok * 0.2 * H, 0, 0.36 * H), 0.8 + 0.25 * math.random(), s.teraz, 1.5)
			e.pylek:Emit(2)
		end
		for _, k in e.kwiaty do
			krokKwiatu(k, H, s.teraz)
		end
		-- kryształy z ziemi: fala wyrastania, zawis, szybkie schowanie
		for i, k in e.krysztaly do
			local w = od - 0.04 - 0.018 * ((i * 4) % ILE_KRYSZTALOW)
			if w > 0 and w < 1.75 then
				k.widac = true
				local wzrost = sprezyscie(w / 0.24) * (1 - wejscie((w - 1.35) / 0.4))
				local wys = math.max(k.wys * wzrost, 0.02)
				local g = 0.27 * H * math.clamp(wzrost, 0.1, 1)
				k.a.Size = Vector3.new(g, wys, g)
				k.b.Size = Vector3.new(g * 0.8, wys * 0.55, g * 0.8)
				-- gniazdo: duży odłamek czubkiem na zewnątrz i mniejszy przy nim
				local cf = krag * CFrame.Angles(0, k.kat, 0) * CFrame.new(0, -0.04 * H, -1.12 * H) * CFrame.Angles(math.rad(-14), 0, 0)
				k.a.CFrame = cf * CFrame.new(0, wys / 2, 0) * CFrame.Angles(0, i * 1.6, 0)
				k.b.CFrame = cf * CFrame.new(0.17 * H, wys * 0.27, 0.05 * H) * CFrame.Angles(0, i * 1.6 + 2.6, -0.25)
			elseif k.widac then
				k.widac = false
				k.a.CFrame, k.b.CFrame = UKRYTE, UKRYTE
			end
		end
		-- słup światła: szeroki w pierwszym mgnieniu, potem zwęża się do zera
		local slup = od >= 0 and od < 0.75
		for _, b in e.belki do
			b.b.Enabled = slup
			if slup then
				local szer = b.szer * wyjscie(od / 0.1) * (1 - wejscie(od / 0.75))
				b.b.Width0, b.b.Width1 = szer, szer * 0.55
			end
		end
		if slup then
			e.slup.CFrame = krag
		end
	end
end

local MOTYWY = { swietliki = swietliki, krysztaly = krysztaly }

------------------------------------------------------------------ API
function E.nowy(motyw: string?, u, H: number)
	local f = motyw and MOTYWY[motyw]
	if not f then
		return nil
	end
	local folder = Instance.new("Folder")
	folder.Name = "EfektRzadkosci"
	local e = { u = u, H = H, folder = folder, ciagle = {}, widoczny = true, od = math.huge, faza = math.random() * 10 }
	f(e)
	folder.Parent = u.model
	return e
end

function E.pokaz(e, widac: boolean)
	if e.widoczny == widac then
		return
	end
	e.widoczny = widac
	for _, p in e.ciagle do
		p.Enabled = widac
	end
	e.folder.Parent = if widac then e.u.model else nil
end

function E.krok(e, s)
	if not e.widoczny then
		e.od = s.od
		return
	end
	s.dt = math.min(s.teraz - (e.poprz or s.teraz), 0.1)
	e.poprz = s.teraz
	s.t = s.teraz + e.faza
	local H = e.H
	e.baza.CFrame = CFrame.new(s.ziemia.Position + Vector3.new(0, 0.06, 0))
	e.klatka.CFrame = CFrame.new(s.ziemia.Position + Vector3.new(0, 0.55 * H, 0))
	-- zbieranie światła przed uderzeniem: coraz gęściej, cisza tuż przed szczytem
	if s.przed and s.przed < 0.95 and s.przed > 0.16 then
		e.zbiorIle += s.dt * e.zbiorTempo * (1.25 - s.przed)
		local n = math.floor(e.zbiorIle)
		if n > 0 then
			e.zbiorIle -= n
			e.zbior:Emit(n)
		end
	end
	if s.od >= 0 and s.od < 0.5 and s.od < e.od then
		e.naUderzenie(s)
	end
	e.od = s.od
	e.lampa.Brightness = 0.35 + 0.1 * math.sin(s.t * 2.2) + (if s.od >= 0 then 3 * math.exp(-s.od * 5) else 0)
	poloz(e.luna, s.ziemia.Position, 0.03, H * e.lunaSred * (1 + 0.05 * math.sin(s.t * 1.9)), e.lunaPrzezr + 0.08 * math.sin(s.t * 1.9))
	krokFal(e, s)
	e.ruch(s)
end

return E
