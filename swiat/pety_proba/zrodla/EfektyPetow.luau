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
		ogniki     (epicki, Wisp)          — płomienie z latarni, wstęgi iskier; popis „Will-o'-Wisp”: płomyk wyskakuje
		                                     z latarni, a z bagna wychodzą małe ogniki i tańczą dookoła
		runy       (epicki, Ruin Idol)     — krążące kamyki z runą; popis „Rune Awakening”: krąg świecących krzyżyków
		                                     wstaje z ziemi, gdy posążek wisi w kawałkach → uderzenie, fala i kurz
		przyplyw   (legendarny, Pearl Otter) — poświata perły, perełki na orbitach, bańki, kręgi na wodzie w marszu;
		                                     popis „Pearl Tide”: perła rozbłyska nad głową → słup księżycowego światła,
		                                     dwie fale i korona wody z ziemi
		dzungla    (legendarny, Jaguar Cub)  — płatki i liść na orbitach, świecące ślady łap w marszu; popis „Jungle
		                                     Roar”: kręgi ryku lecą przed siebie, dookoła wyrastają kępy liści i kwiaty
		slonce     (epicki, Sun Scarab)      — złote iskry z toczonego słońca i wstęga za nim; popis „Sunrise Roll”:
		                                     światło ściąga do słońca → krąg „wschodu” na ziemi, fala, iskry i kurz
		sfinks     (legendarny, Little Sphinx) — kręgi piasku na orbitach, świecące ślady łap; popis „Riddle of the
		                                     Sands”: hieroglify-kropki krążą nad głową, oczy rozbłyskują, słup złotego
		                                     światła, dwie fale i kurz
		szron      (epicki, Frostpaw Leopard) — płatki z szronowych łapek; popis „Snowflake Pounce”: irbis ląduje
		                                     na płatku śniegu z sześciu ramion, który rozkwita na ziemi, krąg szronu, fala
		lawina     (legendarny, Little Yeti) — opad płatków, śnieżki na orbitach, świecące ślady stóp; popis „Avalanche
		                                     Roar”: obłoczki przy tupnięciach → ryk: słup światła, dwie fale, kryształy
		                                     lodu z ziemi, kule śniegu toczą się w krąg, płatki sypią się z góry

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

-- trzy drobiazgi na pochylonych orbitach wokół peta legendarnego, każdy ze wstęgą; lista = { { część, kolor, kolor końca wstęgi } }
local function orbity(e, lista)
	e.orbity = {}
	for i, w in lista do
		wstega(e, w[1], Vector3.zero, 0.09 * e.H, 0.55, barwy({ 0, w[2], 1, w[3] }))
		e.orbity[i] = w[1]
	end
end

-- w zbieraniu ciaśniej, szybciej i wyżej (do głowy), po uderzeniu szeroko; zwraca moc zbierania i siłę odlotu (0–1)
local function krokOrbit(e, s): (number, number)
	local H, t = e.H, s.t
	local moc = if s.przed then 1 - math.clamp(s.przed / 0.9, 0, 1) else 0
	local odlot = math.exp(-math.max(s.od, 0) * 2.2) * (if s.od >= 0 then 1 else 0)
	e.katOrbit = (e.katOrbit or 0) + s.dt * (1.5 + 7 * moc + 5 * odlot)
	for i, c in e.orbity do
		local f = (i - 1) * 2 * math.pi / #e.orbity
		local r = H * (0.86 - 0.5 * moc + 0.7 * odlot)
		local lok = CFrame.Angles(0, f, 0) * CFrame.Angles(math.rad(24) * (1 - moc), 0, 0)
			* CFrame.new(math.sin(e.katOrbit + f) * r, 0.05 * H * math.sin(t * 1.9 + f), math.cos(e.katOrbit + f) * r)
		c.CFrame = CFrame.new(s.ziemia.Position + Vector3.new(0, H * (0.56 + 0.34 * moc), 0)) * lok * CFrame.Angles(0, t * 2, 0.35)
	end
	return moc, odlot
end

-- słup światła popisu: dwie belki, szersza kolorowa i wąska jasna
local function slupSwiatla(e, kol: Color3, jasny: Color3, gora: Color3)
	local H = e.H
	e.slup = czesc(e, "Slup", Enum.PartType.Block, Vector3.new(0.1, 0.1, 0.1), kol, Enum.Material.SmoothPlastic)
	e.slup.Transparency = 1
	e.belki = {}
	for j, w in { { 1.5, 0.45, kol }, { 0.7, 0.1, jasny } } do
		local b = Instance.new("Beam")
		b.Attachment0 = punkt(e.slup, Vector3.zero)
		b.Attachment1 = punkt(e.slup, Vector3.new(0, 3.2 * H, 0))
		b.FaceCamera, b.LightEmission, b.LightInfluence, b.Segments = true, 0.5, 0, 6
		b.Color = barwy({ 0, w[3], 1, gora })
		b.Transparency = ciag({ 0, w[2], 0.5, 0.5 + w[2] / 2, 1, 1 })
		b.Enabled = false
		b.Parent = e.slup
		e.belki[j] = { b = b, szer = w[1] * H }
	end
end

-- szeroki w pierwszym mgnieniu, potem zwęża się do zera
local function krokSlupa(e, od: number, cf: CFrame)
	local slup = od >= 0 and od < 0.75
	for _, b in e.belki do
		b.b.Enabled = slup
		if slup then
			local szer = b.szer * wyjscie(od / 0.1) * (1 - wejscie(od / 0.75))
			b.b.Width0, b.b.Width1 = szer, szer * 0.55
		end
	end
	if slup then
		e.slup.CFrame = cf
	end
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
	local szklo = lat and (lat:FindFirstChild("Latarenka swiatlo") or lat) -- gładki pet (D-341) nie ma bryły szkła: światło w kości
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
	local lista = {}
	for i = 1, 3 do
		local kol = ({ TUR, ZL, ROZ })[i]
		local c = czesc(e, "Krysztal orbita", Enum.PartType.Block, Vector3.new(0.075, 0.17, 0.075) * H, kol, Enum.Material.Neon)
		local sm = Instance.new("SpecialMesh")
		sm.MeshType = Enum.MeshType.Sphere
		sm.Scale = Vector3.new(1, 1.15, 1)
		sm.Parent = c
		lista[i] = { c, kol, ({ ZL, ROZ, TUR })[i] }
	end
	orbity(e, lista)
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
	slupSwiatla(e, ZL, hex("FFF6D2"), TUR)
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
		local moc, odlot = krokOrbit(e, s)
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
		krokSlupa(e, od, krag)
	end
end

------------------------------------------------------------------ MOTYW: ogniki (epicki, Wisp)
local function kropla(e, nazwa: string, rozmiar: Vector3, kol: Color3): Part -- elipsoida: blok z kulistą siatką (dowolne proporcje)
	local p = czesc(e, nazwa, Enum.PartType.Block, rozmiar, kol, Enum.Material.SmoothPlastic)
	local sm = Instance.new("SpecialMesh")
	sm.MeshType = Enum.MeshType.Sphere
	sm.Parent = p
	return p
end

local ILE_OGNIKOW = 5

local function ogniki(e)
	local u, H = e.u, e.H
	local ZIE, JAS, CIE = hex("2BE07A"), hex("B6FF8A"), hex("0FA862")
	podstawa(e, ZIE, CIE)
	e.lunaSred, e.lunaPrzezr = 1.9, 0.4
	for i = 1, 2 do
		local cz = u.model:FindFirstChild("Iskra" .. i)
		if cz then
			wstega(e, cz, Vector3.zero, 0.09 * H, 0.55, barwy({ 0, JAS, 0.3, ZIE, 1, CIE }))
		end
	end
	local ogon = u.model:FindFirstChild("Smuga2")
	if ogon then
		wstega(e, ogon, Vector3.zero, 0.2 * H, 0.4, barwy({ 0, ZIE, 1, CIE }))
	end
	local pl = u.model:FindFirstChild("Plomien")
	if pl then
		e.plomien = swiatlo(pl, ZIE, H * 2)
		-- języki ognia z czubka płomyka: krótkie smugi w górę
		emiter(e, punkt(pl, Vector3.new(0, 0.12 * H, 0)), { Rate = 7, Speed = NumberRange.new(0.45 * H, 0.75 * H), SpreadAngle = Vector2.new(16, 16),
			Lifetime = NumberRange.new(0.35, 0.6), Orientation = Enum.ParticleOrientation.VelocityParallel, Squash = NumberSequence.new(-0.7),
			Size = ciag({ 0, 0.2 * H, 0.4, 0.15 * H, 1, 0 }), Transparency = ciag({ 0, 0.5, 0.3, 0.15, 1, 1 }), Color = barwy({ 0, JAS, 0.4, ZIE, 1, CIE }) })
	end
	-- wybuch płomyków po wyskoku z latarni
	e.roj = emiter(e, e.klatka, { Shape = Enum.ParticleEmitterShape.Sphere, ShapePartial = 0.3, Speed = NumberRange.new(2 * H, 3.2 * H), Drag = 4.5,
		Acceleration = Vector3.new(0, 1.3 * H, 0), Orientation = Enum.ParticleOrientation.VelocityParallel, Squash = NumberSequence.new(-0.7),
		Lifetime = NumberRange.new(0.8, 1.4), Size = ciag({ 0, 0.22 * H, 0.2, 0.17 * H, 1, 0 }), Transparency = ciag({ 0, 0, 0.6, 0.1, 1, 1 }),
		Color = barwy({ 0, JAS, 0.3, ZIE, 1, CIE }) })
	-- małe ogniki, które wychodzą z ziemi i tańczą dookoła
	e.male = {}
	for i = 1, ILE_OGNIKOW do
		e.male[i] = { a = kropla(e, "Maly ognik", Vector3.one, hex("49EE8C")), b = kropla(e, "Maly ognik srodek", Vector3.one, JAS), widac = false }
	end
	e.zbiorTempo = 34
	local krag = CFrame.identity
	e.naUderzenie = function(s)
		krag = s.ziemia
		e.blysk:Emit(1)
		pusc(e, 1, s, 0, 2.9, 0.55)
		e.roj:Emit(14)
	end
	e.ruch = function(s)
		if e.plomien then
			e.plomien.Brightness = 0.9 + 0.2 * math.sin(s.t * 6.7) + 0.14 * math.sin(s.t * 11.3) + 2.2 * math.exp(-math.max(s.od, 0) * 3)
		end
		for i, m in e.male do
			local w = s.od - 0.06 * i
			if w > 0 and w < 1.7 then
				m.widac = true
				local sk = math.max(sprezyscie(w / 0.3) * (1 - wejscie((w - 1.3) / 0.4)), 0.02) * H
				local k = i * 2 * math.pi / ILE_OGNIKOW + 1.5 * w
				local cf = krag * CFrame.new(math.sin(k) * 1.02 * H, (0.12 + 0.2 * wyjscie(w / 0.5) + 0.35 * wejscie((w - 1.2) / 0.5)) * H + 0.04 * H * math.sin(s.t * 5 + i), math.cos(k) * 1.02 * H)
				local drga = 1 + 0.12 * math.sin(s.t * 14 + i * 2)
				m.a.Size = Vector3.new(0.17, 0.27 * drga, 0.17) * sk
				m.b.Size = Vector3.new(0.12, 0.17 * drga, 0.2) * sk
				m.a.CFrame, m.b.CFrame = cf, cf * CFrame.new(0, -0.04 * sk, 0)
			elseif m.widac then
				m.widac = false
				m.a.CFrame, m.b.CFrame = UKRYTE, UKRYTE
			end
		end
	end
end

------------------------------------------------------------------ MOTYW: runy (epicki, Ruin Idol)
local ILE_RUN = 6

local function runy(e)
	local u, H = e.u, e.H
	local CY, NIEB, JAS = hex("19CFEA"), hex("1C86C8"), hex("9DF4FF")
	podstawa(e, CY, NIEB)
	e.lunaSred, e.lunaPrzezr = 1.9, 0.42
	for i = 1, 2 do
		local cz = u.model:FindFirstChild("Kamien" .. i)
		if cz then
			wstega(e, cz, Vector3.zero, 0.07 * H, 0.5, barwy({ 0, JAS, 0.3, CY, 1, NIEB }))
		end
	end
	local glowa = u.model:FindFirstChild("Glowa")
	if glowa then
		e.oczy = swiatlo(glowa, CY, H * 1.7)
	end
	emiter(e, e.klatka, { Shape = Enum.ParticleEmitterShape.Sphere, Rate = 2.5, Lifetime = NumberRange.new(1.4, 2.2), Speed = NumberRange.new(0),
		Acceleration = Vector3.new(0, 0.26 * H, 0), Size = ciag({ 0, 0, 0.2, 0.1 * H, 0.7, 0.07 * H, 1, 0 }),
		Transparency = ciag({ 0, 1, 0.2, 0.1, 1, 1 }), Color = barwy({ 0, JAS, 0.4, CY, 1, NIEB }) })
	-- krzyżyki z opaski posążka: wstają z ziemi, gdy się rozpada, i rozjeżdżają się po uderzeniu
	e.runy = {}
	for i = 1, ILE_RUN do
		e.runy[i] = { kat = i * 2 * math.pi / ILE_RUN, widac = false, a = czesc(e, "Runa", Enum.PartType.Block, Vector3.one * 0.1, CY, Enum.Material.Neon),
			b = czesc(e, "Runa", Enum.PartType.Block, Vector3.one * 0.1, CY, Enum.Material.Neon) }
	end
	e.kurz = emiter(e, e.baza, { EmissionDirection = Enum.NormalId.Top, SpreadAngle = Vector2.new(82, 82), Speed = NumberRange.new(1.8 * H, 2.8 * H), Drag = 4.5,
		LightEmission = 0, LightInfluence = 0.5, Lifetime = NumberRange.new(0.5, 0.9), Size = ciag({ 0, 0.16 * H, 0.4, 0.3 * H, 1, 0.36 * H }),
		Transparency = ciag({ 0, 0.25, 0.5, 0.55, 1, 1 }), Color = barwy({ 0, hex("D9CDB4"), 1, hex("A89C86") }) })
	e.iskry = emiter(e, e.klatka, { Shape = Enum.ParticleEmitterShape.Sphere, ShapePartial = 0.3, Speed = NumberRange.new(2.2 * H, 3.4 * H), Drag = 4.5,
		Lifetime = NumberRange.new(0.6, 1.1), Size = ciag({ 0, 0.16 * H, 0.2, 0.12 * H, 1, 0 }), Transparency = ciag({ 0, 0, 0.7, 0.1, 1, 1 }),
		Color = barwy({ 0, JAS, 0.3, CY, 1, NIEB }) })
	e.zbiorTempo = 30
	local krag = CFrame.identity
	e.naUderzenie = function(s)
		krag = s.ziemia
		pusc(e, 1, s, 0, 3, 0.55)
		e.kurz:Emit(11)
		e.iskry:Emit(9)
	end
	e.ruch = function(s)
		local moc = if s.przed then 1 - math.clamp(s.przed / 1.2, 0, 1) else 0
		if e.oczy then
			e.oczy.Brightness = 0.7 + 0.15 * math.sin(s.t * 2) + 2 * moc + 2 * math.exp(-math.max(s.od, 0) * 4)
		end
		for i, r in e.runy do
			local po = s.od >= 0 and s.od < 0.55
			local x = if s.przed then sprezyscie((1.35 - s.przed - 0.05 * i) / 0.35) else 0
			if po or (s.przed and s.przed < 1.35 - 0.05 * i) then
				r.widac = true
				local d = math.max(if po then 1 - wejscie(s.od / 0.55) else x, 0.02) * 0.24 * H
				local prom = (if po then 0.98 + 0.75 * wyjscie(s.od / 0.5) else 0.98) * H
				local wys = if po then 0.3 * (1 - wyjscie(s.od / 0.2)) + 0.06 else 0.3 * math.clamp(x, 0, 1.2) + 0.02 * math.sin(s.t * 5 + i)
				local cf = (if po then krag else s.ziemia) * CFrame.Angles(0, r.kat + (if po then 0 else 0.9 * moc), 0) * CFrame.new(0, wys * H + d / 2, -prom)
				r.a.Size, r.b.Size = Vector3.new(d, d * 0.3, 0.035 * H), Vector3.new(d * 0.3, d, 0.035 * H)
				r.a.CFrame, r.b.CFrame = cf, cf
			elseif r.widac then
				r.widac = false
				r.a.CFrame, r.b.CFrame = UKRYTE, UKRYTE
			end
		end
	end
end

------------------------------------------------------------------ MOTYW: przypływ (legendarny, Pearl Otter)
local ILE_STRUG = 12

local function przyplyw(e)
	local u, H = e.u, e.H
	local BLE, ROZ, LIL, JAS = hex("2F9DF4"), hex("FF7DB8"), hex("B48CFF"), hex("CFEBFF")
	podstawa(e, ROZ, BLE)
	e.lunaSred, e.lunaPrzezr = 2.4, 0.25
	e.obrecz = plytka(e, FALA, BLE)
	-- bańki: pierścień zamiast kuli światła
	emiter(e, e.klatka, { Texture = FALA, LightEmission = 0.55, Shape = Enum.ParticleEmitterShape.Sphere, Rate = 5, Lifetime = NumberRange.new(1.4, 2.3), Speed = NumberRange.new(0),
		Acceleration = Vector3.new(0, 0.3 * H, 0), Size = ciag({ 0, 0, 0.2, 0.13 * H, 0.9, 0.17 * H, 1, 0.24 * H }),
		Transparency = ciag({ 0, 1, 0.15, 0.1, 0.88, 0.2, 1, 1 }), Color = barwy({ 0, BLE, 0.6, LIL, 1, ROZ }) })
	local perla = u.model:FindFirstChild("Perla")
	if perla then
		e.lampaPerly = swiatlo(perla, hex("FFD9EE"), H * 2)
		emiter(e, punkt(perla, Vector3.zero), { Rate = 3, Speed = NumberRange.new(0), LockedToPart = true, Lifetime = NumberRange.new(1),
			Size = ciag({ 0, 0.55 * H, 0.5, 0.72 * H, 1, 0.55 * H }), Transparency = ciag({ 0, 1, 0.5, 0.6, 1, 1 }), Color = ColorSequence.new(ROZ), ZOffset = -0.5 })
		e.blyskPerly = emiter(e, punkt(perla, Vector3.zero), { Speed = NumberRange.new(0), LockedToPart = true, Lifetime = NumberRange.new(0.34),
			Size = ciag({ 0, 0.4 * H, 0.22, 1.5 * H, 1, 0.9 * H }), Transparency = ciag({ 0, 0.2, 0.22, 0.4, 1, 1 }), Color = barwy({ 0, BIALY, 1, ROZ }), LightEmission = 1, ZOffset = 0.4 })
		wstega(e, perla, Vector3.zero, 0.22 * H, 0.3, barwy({ 0, hex("FFD3EA"), 1, LIL }))
	end
	orbity(e, {
		{ kropla(e, "Perelka", Vector3.one * 0.13 * H, hex("FFD3EA")), ROZ, LIL },
		{ kropla(e, "Perelka", Vector3.one * 0.11 * H, JAS), BLE, ROZ },
		{ kropla(e, "Perelka", Vector3.one * 0.12 * H, hex("E2D0FF")), LIL, BLE },
	})
	slupSwiatla(e, ROZ, hex("FFF3FB"), BLE)
	-- popis: korona wody z ziemi i bańki na wszystkie strony
	e.strugi = {}
	for i = 1, ILE_STRUG do
		e.strugi[i] = { kat = i * 2 * math.pi / ILE_STRUG, widac = false, p = kropla(e, "Struga", Vector3.one, if i % 2 == 0 then hex("3AA8F8") else hex("8AD4FF")) }
		e.strugi[i].p.Transparency = 0.15
	end
	e.banki = emiter(e, e.klatka, { Texture = FALA, LightEmission = 0.55, Shape = Enum.ParticleEmitterShape.Sphere, ShapePartial = 0.3, Speed = NumberRange.new(2.4 * H, 4.2 * H), Drag = 4.5,
		Acceleration = Vector3.new(0, 0.6 * H, 0), Lifetime = NumberRange.new(0.9, 1.6), Size = ciag({ 0, 0.06 * H, 0.2, 0.2 * H, 0.9, 0.24 * H, 1, 0.34 * H }),
		Transparency = ciag({ 0, 0, 0.8, 0.2, 1, 1 }), Color = barwy({ 0, JAS, 0.3, BLE, 1, ROZ }) })
	-- marsz: kręgi na wodzie pod łapkami
	e.kregi, e.kragNr, e.sladCzas = {}, 0, 0
	for i = 1, 4 do
		e.kregi[i] = { pl = plytka(e, FALA, if i % 2 == 0 then BLE else LIL), start = -math.huge, poz = Vector3.zero }
	end
	e.zbiorTempo = 60
	local krag = CFrame.identity
	e.naUderzenie = function(s)
		krag = s.ziemia
		if e.blyskPerly then
			e.blyskPerly:Emit(1)
		end
		pusc(e, 2, s, 0, 3.9, 0.7)
		pusc(e, 1, s, 0.14, 3, 0.62)
		e.banki:Emit(22)
	end
	e.ruch = function(s)
		local t, od = s.t, s.od
		poloz(e.obrecz, s.ziemia.Position, 0.04, H * (1.5 + 0.08 * math.sin(t * 1.9)), 0.3 + 0.12 * math.sin(t * 1.9 + 1))
		local moc, odlot = krokOrbit(e, s)
		if e.lampaPerly then
			e.lampaPerly.Brightness = 0.6 + 0.15 * math.sin(t * 2.1) + 2 * wejscie(moc) + 2.4 * odlot
		end
		for i, st in e.strugi do
			local w = od - 0.02 - 0.03 * (i % 3)
			local czas = 0.95
			if w > 0 and w < czas then
				st.widac = true
				local x = w / czas
				local wys = (0.75 + 0.3 * (i % 2)) * H
				local g = 0.2 * H * (1 - 0.7 * wejscie(x))
				st.p.Size = Vector3.new(g, math.max(g, 2.4 * g * math.abs(1 - 2 * x)), g) -- rozciąga się w ruchu, na szczycie jest kroplą
				st.p.CFrame = krag * CFrame.Angles(0, st.kat, 0) * CFrame.new(0, 4 * wys * x * (1 - x), -(0.85 + 0.6 * x) * H) * CFrame.Angles(-0.5 * (1 - 2 * x), 0, 0)
			elseif st.widac then
				st.widac = false
				st.p.CFrame = UKRYTE
			end
		end
		if s.chod and s.teraz >= e.sladCzas then
			e.sladCzas = s.teraz + 0.26
			e.kragNr = e.kragNr % #e.kregi + 1
			e.kregi[e.kragNr].start, e.kregi[e.kragNr].poz = s.teraz, s.ziemia.Position
		end
		for _, k in e.kregi do
			local w = s.teraz - k.start
			if w < 1 then
				poloz(k.pl, k.poz, 0.045, H * (0.25 + 0.85 * wyjscie(w)), 0.1 + 0.9 * wejscie(w))
			elseif k.pl.d.Transparency < 1 then
				k.pl.d.Transparency = 1
				k.pl.p.CFrame = UKRYTE
			end
		end
		krokSlupa(e, od, krag)
	end
end

------------------------------------------------------------------ MOTYW: dżungla (legendarny, Jaguar Cub)
local ILE_KEP = 8
local ILE_LAP = 5

local function dzungla(e)
	local u, H = e.u, e.H
	local POM, ZIE, ROZ, ZL = hex("FF8A1F"), hex("22B866"), hex("FF5C9E"), hex("FFC93A")
	podstawa(e, POM, ZIE)
	e.lunaSred, e.lunaPrzezr = 2.4, 0.25
	e.obrecz = plytka(e, FALA, POM)
	emiter(e, e.klatka, { Shape = Enum.ParticleEmitterShape.Sphere, Rate = 6, Lifetime = NumberRange.new(1.3, 2.1), Speed = NumberRange.new(0),
		Acceleration = Vector3.new(0, 0.34 * H, 0), Size = ciag({ 0, 0, 0.2, 0.13 * H, 0.7, 0.08 * H, 1, 0 }), Transparency = ciag({ 0, 1, 0.2, 0.05, 1, 1 }),
		Color = barwy({ 0, ZL, 0.5, POM, 1, ZIE }) })
	orbity(e, { -- płatki i liść zamiast kryształów
		{ kropla(e, "Platek orbita", Vector3.new(0.12, 0.04, 0.2) * H, ROZ), ROZ, ZL },
		{ kropla(e, "Lisc orbita", Vector3.new(0.12, 0.04, 0.22) * H, hex("5BD13C")), hex("5BD13C"), ZIE },
		{ kropla(e, "Platek orbita", Vector3.new(0.12, 0.04, 0.2) * H, hex("B36AF0")), hex("B36AF0"), ROZ },
	})
	-- popis: kręgi ryku lecące z pyszczka, liście, iskry i kępy dżungli z kwiatami
	e.ryk = {}
	for i = 1, 3 do
		local pl = plytka(e, FALA, if i == 2 then ZL else POM)
		local tyl = pl.d:Clone() -- krąg widać też zza pleców gracza
		tyl.Face = Enum.NormalId.Bottom
		tyl.Parent = pl.p
		e.ryk[i] = { pl = pl, tyl = tyl, widac = false }
	end
	e.kepy = {}
	for i = 1, ILE_KEP do
		local k = { kat = (i - 0.5) * 2 * math.pi / ILE_KEP, widac = false, l = {} }
		for j = 1, 3 do
			k.l[j] = kropla(e, "Lisc dzungli", Vector3.one, ({ hex("2E9E3A"), hex("4FC43C"), hex("1F7F3A") })[j])
		end
		e.kepy[i] = k
	end
	e.kwiaty, e.kwiatNr = {}, 0
	for i = 1, ILE_KEP do
		e.kwiaty[i] = nowyKwiat(e, i)
	end
	e.iskry = emiter(e, e.klatka, { Shape = Enum.ParticleEmitterShape.Sphere, ShapePartial = 0.3, Speed = NumberRange.new(3 * H, 5 * H), Drag = 5,
		Acceleration = Vector3.new(0, -0.5 * H, 0), Lifetime = NumberRange.new(0.7, 1.3), Size = ciag({ 0, 0.22 * H, 0.2, 0.16 * H, 1, 0 }),
		Transparency = ciag({ 0, 0, 0.7, 0.1, 1, 1 }), Color = barwy({ 0, ZL, 0.4, POM, 1, ROZ }) })
	e.liscie = emiter(e, e.klatka, { Texture = LISC, LightEmission = 0, LightInfluence = 0.4, EmissionDirection = Enum.NormalId.Top,
		Shape = Enum.ParticleEmitterShape.Sphere, ShapePartial = 0.4, Speed = NumberRange.new(2 * H, 3.4 * H), Drag = 2.6,
		Acceleration = Vector3.new(0, -1.5 * H, 0), Lifetime = NumberRange.new(1.4, 2.1), Rotation = NumberRange.new(0, 360),
		RotSpeed = NumberRange.new(-220, 220), Size = ciag({ 0, 0.03 * H, 0.1, 0.14 * H, 0.8, 0.12 * H, 1, 0 }), Transparency = ciag({ 0, 0, 0.8, 0, 1, 1 }) })
	-- marsz: świecące ślady łap
	e.lapy, e.lapaNr, e.sladCzas, e.sladBok = {}, 0, 0, 1
	for i = 1, ILE_LAP do
		local l = { start = -math.huge, cf = UKRYTE, widac = false, p = {} }
		for j = 1, 4 do
			l.p[j] = kropla(e, "Slad lapy", Vector3.one, if i % 2 == 0 then ZL else POM)
			l.p[j].Material = Enum.Material.Neon
		end
		e.lapy[i] = l
	end
	e.zbiorTempo = 60
	local krag = CFrame.identity
	e.naUderzenie = function(s)
		krag = s.ziemia
		pusc(e, 1, s, 0, 3.9, 0.65)
		pusc(e, 2, s, 0.12, 3.1, 0.6)
		e.iskry:Emit(20)
		e.liscie:Emit(16)
		for i, k in e.kepy do
			posadz(e, krag * CFrame.Angles(0, k.kat + 0.3, 0) * CFrame.new(0, 0, -(if i % 2 == 0 then 0.88 else 1.45) * H), 1.3, s.teraz + 0.2 + 0.03 * i, 1.8)
		end
	end
	e.ruch = function(s)
		local t, od = s.t, s.od
		poloz(e.obrecz, s.ziemia.Position, 0.04, H * (1.5 + 0.08 * math.sin(t * 1.9)), 0.3 + 0.12 * math.sin(t * 1.9 + 1))
		krokOrbit(e, s)
		-- ryk: trzy pierścienie jeden za drugim, rosną i odlatują przed siebie
		for i, r in e.ryk do
			local w = od - 0.13 * (i - 1)
			if w > 0 and w < 0.6 then
				r.widac = true
				local x = w / 0.6
				local d = H * (0.25 + 1.15 * wyjscie(x))
				r.pl.p.Size = Vector3.new(d, 0.05, d)
				r.pl.p.CFrame = krag * CFrame.new(0, (0.85 + 0.1 * x) * H, -(0.55 + 1.35 * x) * H) * CFrame.Angles(-math.pi / 2, 0, 0)
				r.pl.d.Transparency = 0.05 + 0.95 * wejscie(x)
				r.tyl.Transparency = r.pl.d.Transparency
			elseif r.widac then
				r.widac = false
				r.pl.d.Transparency, r.tyl.Transparency = 1, 1
				r.pl.p.CFrame = UKRYTE
			end
		end
		-- kępy liści: wyrastają falą od przodu (skąd poszedł ryk) do tyłu
		for i, k in e.kepy do
			local zPrzodu = math.abs(((k.kat + math.pi) % (2 * math.pi)) - math.pi) / math.pi
			local w = od - 0.04 - 0.22 * zPrzodu
			if w > 0 and w < 1.9 then
				k.widac = true
				local sk = math.max(sprezyscie(w / 0.28) * (1 - wejscie((w - 1.5) / 0.4)), 0.02) * H
				local cf = krag * CFrame.Angles(0, k.kat, 0) * CFrame.new(0, -0.02 * H, -1.15 * H)
				local wiatr = 0.08 * math.sin(t * 4 + i)
				for j, l in k.l do
					local dl = (if j == 2 then 0.62 else 0.46) * sk
					l.Size = Vector3.new(0.17 * sk, dl, 0.05 * sk)
					l.CFrame = cf * CFrame.Angles(-0.28, 0, (j - 2) * 0.62 + wiatr) * CFrame.new(0, dl * 0.46, 0)
				end
			elseif k.widac then
				k.widac = false
				for _, l in k.l do
					l.CFrame = UKRYTE
				end
			end
		end
		for _, k in e.kwiaty do
			krokKwiatu(k, H, s.teraz)
		end
		if s.chod and s.teraz >= e.sladCzas then
			e.sladCzas = s.teraz + 0.22
			e.sladBok = -e.sladBok
			e.lapaNr = e.lapaNr % ILE_LAP + 1
			local l = e.lapy[e.lapaNr]
			l.start, l.cf = s.teraz, s.ziemia * CFrame.new(e.sladBok * 0.17 * H, 0.02, 0.3 * H)
		end
		for _, l in e.lapy do
			local w = s.teraz - l.start
			if w < 1 then
				l.widac = true
				local sk = math.max(sprezyscie(w / 0.2) * (1 - wejscie((w - 0.55) / 0.45)), 0.02) * H
				l.p[1].Size = Vector3.new(0.16, 0.025, 0.13) * sk
				l.p[1].CFrame = l.cf
				for j = 2, 4 do
					l.p[j].Size = Vector3.new(0.065, 0.025, 0.08) * sk
					l.p[j].CFrame = l.cf * CFrame.new((j - 3) * 0.08 * sk, 0, -(if j == 3 then 0.125 else 0.1) * sk)
				end
			elseif l.widac then
				l.widac = false
				for _, p in l.p do
					p.CFrame = UKRYTE
				end
			end
		end
	end
end

------------------------------------------------------------------ MOTYW: słońce (epicki, Sun Scarab)
local function slonce(e)
	local u, H = e.u, e.H
	local ZL, POM, JAS = hex("FFC23D"), hex("FF8A1F"), hex("FFE98A")
	podstawa(e, ZL, POM)
	e.lunaSred, e.lunaPrzezr = 1.6, 0.45
	e.wschod = plytka(e, KULA, ZL) -- krąg światła na ziemi: „wschód” słońca po uderzeniu
	local sl = u.model:FindFirstChild("Slonce")
	if sl then
		e.oczy = swiatlo(sl, ZL, H * 2)
		wstega(e, sl, Vector3.zero, 0.1 * H, 0.45, barwy({ 0, JAS, 0.4, ZL, 1, POM }))
		emiter(e, sl, { Shape = Enum.ParticleEmitterShape.Sphere, Rate = 3.5, Lifetime = NumberRange.new(0.9, 1.5), Speed = NumberRange.new(0),
			Acceleration = Vector3.new(0, 0.3 * H, 0), Size = ciag({ 0, 0, 0.2, 0.1 * H, 0.7, 0.07 * H, 1, 0 }),
			Transparency = ciag({ 0, 1, 0.2, 0.05, 1, 1 }), Color = barwy({ 0, JAS, 0.5, ZL, 1, POM }) })
	end
	e.iskry = emiter(e, e.klatka, { Shape = Enum.ParticleEmitterShape.Sphere, ShapePartial = 0.3, Speed = NumberRange.new(2.4 * H, 3.8 * H), Drag = 4.5,
		Acceleration = Vector3.new(0, -0.4 * H, 0), Lifetime = NumberRange.new(0.7, 1.3), Size = ciag({ 0, 0.2 * H, 0.2, 0.14 * H, 1, 0 }),
		Transparency = ciag({ 0, 0, 0.7, 0.1, 1, 1 }), Color = barwy({ 0, JAS, 0.4, ZL, 1, POM }) })
	e.kurz = emiter(e, e.baza, { EmissionDirection = Enum.NormalId.Top, SpreadAngle = Vector2.new(80, 80), Speed = NumberRange.new(1.6 * H, 2.6 * H), Drag = 4.5,
		LightEmission = 0, LightInfluence = 0.5, Lifetime = NumberRange.new(0.5, 0.9), Size = ciag({ 0, 0.15 * H, 0.4, 0.28 * H, 1, 0.34 * H }),
		Transparency = ciag({ 0, 0.25, 0.5, 0.55, 1, 1 }), Color = barwy({ 0, hex("F2D9A0"), 1, hex("D9B070") }) })
	e.zbiorTempo = 30
	local krag = CFrame.identity
	e.naUderzenie = function(s)
		krag = s.ziemia
		pusc(e, 1, s, 0, 3.2, 0.6)
		e.iskry:Emit(16)
		e.kurz:Emit(8)
	end
	e.ruch = function(s)
		local moc = if s.przed then 1 - math.clamp(s.przed / 1, 0, 1) else 0
		local po = math.exp(-math.max(s.od, 0) * 2.5) * (if s.od >= 0 then 1 else 0)
		if e.oczy then
			e.oczy.Brightness = 0.6 + 0.15 * math.sin(s.t * 2) + 2 * moc + 2.5 * po
		end
		-- krąg „wschodu”: rośnie i gaśnie po uderzeniu
		if s.od >= 0 and s.od < 1.1 then
			local x = s.od / 1.1
			poloz(e.wschod, krag.Position, 0.05, H * (0.8 + 2.4 * wyjscie(x)), 0.2 + 0.8 * wejscie(x))
		else
			e.wschod.d.Transparency = 1
		end
	end
end

------------------------------------------------------------------ MOTYW: zagadka piasków (legendarny, Little Sphinx)
local ILE_HIER = 8

local function sfinks(e)
	local u, H = e.u, e.H
	local ZL, PIA, TUR, NIE = hex("FFC93A"), hex("F2C46B"), hex("2FE0CE"), hex("2F5FD0")
	podstawa(e, ZL, PIA)
	e.lunaSred, e.lunaPrzezr = 2.3, 0.3
	e.obrecz = plytka(e, FALA, ZL)
	local glowa = u.model:FindFirstChild("Glowa")
	if glowa then
		e.oczy = swiatlo(glowa, ZL, H * 1.8)
	end
	emiter(e, e.klatka, { Shape = Enum.ParticleEmitterShape.Sphere, Rate = 5, Lifetime = NumberRange.new(1.3, 2.1), Speed = NumberRange.new(0),
		Acceleration = Vector3.new(0, 0.3 * H, 0), Size = ciag({ 0, 0, 0.2, 0.12 * H, 0.7, 0.08 * H, 1, 0 }), Transparency = ciag({ 0, 1, 0.2, 0.05, 1, 1 }),
		Color = barwy({ 0, ZL, 0.5, PIA, 1, TUR }) })
	orbity(e, { -- kręgi piasku na orbitach (grudki ze wstęgami)
		{ kropla(e, "Piasek orbita", Vector3.new(0.14, 0.1, 0.14) * H, PIA), PIA, ZL },
		{ kropla(e, "Piasek orbita", Vector3.new(0.12, 0.09, 0.12) * H, ZL), ZL, PIA },
		{ kropla(e, "Piasek orbita", Vector3.new(0.12, 0.09, 0.12) * H, TUR), TUR, ZL },
	})
	-- popis: hieroglify-kropki krążą nad głową, po zagadce rozsypują się; słup złotego światła, dwie fale, kurz
	e.hier = {}
	for i = 1, ILE_HIER do
		e.hier[i] = { kat = i * 2 * math.pi / ILE_HIER, widac = false, p = czesc(e, "Hieroglif", Enum.PartType.Block, Vector3.one * 0.1, if i % 2 == 0 then ZL else TUR, Enum.Material.Neon) }
	end
	slupSwiatla(e, ZL, hex("FFF3C2"), PIA)
	e.kurz = emiter(e, e.baza, { EmissionDirection = Enum.NormalId.Top, SpreadAngle = Vector2.new(82, 82), Speed = NumberRange.new(1.8 * H, 2.8 * H), Drag = 4.5,
		LightEmission = 0, LightInfluence = 0.5, Lifetime = NumberRange.new(0.5, 0.9), Size = ciag({ 0, 0.16 * H, 0.4, 0.3 * H, 1, 0.36 * H }),
		Transparency = ciag({ 0, 0.25, 0.5, 0.55, 1, 1 }), Color = barwy({ 0, hex("F2D9A0"), 1, hex("D9B070") }) })
	e.iskry = emiter(e, e.klatka, { Shape = Enum.ParticleEmitterShape.Sphere, ShapePartial = 0.3, Speed = NumberRange.new(3 * H, 5 * H), Drag = 5,
		Acceleration = Vector3.new(0, -0.5 * H, 0), Lifetime = NumberRange.new(0.7, 1.3), Size = ciag({ 0, 0.22 * H, 0.2, 0.16 * H, 1, 0 }),
		Transparency = ciag({ 0, 0, 0.7, 0.1, 1, 1 }), Color = barwy({ 0, hex("FFF3C2"), 0.4, ZL, 1, PIA }) })
	-- marsz: świecące ślady łap
	e.lapy, e.lapaNr, e.sladCzas, e.sladBok = {}, 0, 0, 1
	for i = 1, ILE_LAP do
		local l = { start = -math.huge, cf = UKRYTE, widac = false, p = {} }
		for j = 1, 4 do
			l.p[j] = kropla(e, "Slad lapy", Vector3.one, if i % 2 == 0 then ZL else TUR)
			l.p[j].Material = Enum.Material.Neon
		end
		e.lapy[i] = l
	end
	e.zbiorTempo = 60
	local krag = CFrame.identity
	e.naUderzenie = function(s)
		krag = s.ziemia
		pusc(e, 1, s, 0, 3.8, 0.65)
		pusc(e, 2, s, 0.12, 3, 0.6)
		e.iskry:Emit(18)
		e.kurz:Emit(10)
	end
	e.ruch = function(s)
		local t, od = s.t, s.od
		poloz(e.obrecz, s.ziemia.Position, 0.04, H * (1.5 + 0.08 * math.sin(t * 1.9)), 0.3 + 0.12 * math.sin(t * 1.9 + 1))
		local moc = krokOrbit(e, s)
		if e.oczy then
			e.oczy.Brightness = 0.6 + 0.15 * math.sin(t * 2) + 2.2 * moc + 3 * math.exp(-math.max(od, 0) * 4) * (if od >= 0 then 1 else 0)
		end
		krokSlupa(e, od, krag * CFrame.new(0, 0, 0))
		-- hieroglify: unoszą się i krążą nad głową przed zagadką, po niej rozlatują się i gasną
		for i, h in e.hier do
			local po = od >= 0 and od < 0.9
			local przed = s.przed ~= nil and s.przed < 1.4
			if po or przed then
				h.widac = true
				local x = if po then wyjscie(od / 0.9) else sprezyscie((1.4 - s.przed - 0.04 * i) / 0.4)
				local kat = h.kat + t * (if po then 1.2 else 2.4)
				local prom = H * (if po then 0.55 + 1.2 * x else 0.55)
				local d = math.max((if po then 1 - wejscie(od / 0.9) else math.clamp(x, 0, 1.2)), 0.02) * 0.14 * H
				local wys = H * (1.35 + (if po then 0.3 * x else 0.06 * math.sin(t * 3 + i)))
				h.p.Size = Vector3.new(d, d, d * 0.4)
				h.p.CFrame = CFrame.new(s.ziemia.Position + Vector3.new(math.sin(kat) * prom, wys, math.cos(kat) * prom)) * CFrame.Angles(0, kat, math.rad(45))
			elseif h.widac then
				h.widac = false
				h.p.CFrame = UKRYTE
			end
		end
		if s.chod and s.teraz >= e.sladCzas then
			e.sladCzas = s.teraz + 0.22
			e.sladBok = -e.sladBok
			e.lapaNr = e.lapaNr % ILE_LAP + 1
			local l = e.lapy[e.lapaNr]
			l.start, l.cf = s.teraz, s.ziemia * CFrame.new(e.sladBok * 0.17 * H, 0.02, 0.3 * H)
		end
		for _, l in e.lapy do
			local w = s.teraz - l.start
			if w < 1 then
				l.widac = true
				local sk = math.max(sprezyscie(w / 0.2) * (1 - wejscie((w - 0.55) / 0.45)), 0.02) * H
				l.p[1].Size = Vector3.new(0.16, 0.025, 0.13) * sk
				l.p[1].CFrame = l.cf
				for j = 2, 4 do
					l.p[j].Size = Vector3.new(0.065, 0.025, 0.08) * sk
					l.p[j].CFrame = l.cf * CFrame.new((j - 3) * 0.08 * sk, 0, -(if j == 3 then 0.125 else 0.1) * sk)
				end
			elseif l.widac then
				l.widac = false
				for _, p in l.p do
					p.CFrame = UKRYTE
				end
			end
		end
	end
end

------------------------------------------------------------------ MOTYW: szron (epicki, Frostpaw Leopard)
-- „irbis skacze i ląduje na płatku śniegu, który rozkwita szronem pod łapami” (Góry, 21.12.2026, propozycja)
local RAMION = 6

-- miejsce lądowania: rzut kości Tulow na ziemię pod petem (popis kończy skok ok. 1,1 studa przed miejscem startu)
local function podTulowiem(e, s): CFrame
	local t = e.u.model:FindFirstChild("Tulow")
	if not (t and t:IsA("BasePart")) then
		return s.ziemia
	end
	local p = t.Position
	return CFrame.new(p.X, s.ziemia.Position.Y, p.Z) * s.ziemia.Rotation
end

local function szron(e)
	local u, H = e.u, e.H
	local LOD, NIE, JAS = hex("8FD8FF"), hex("3FA0F0"), hex("E8F8FF")
	podstawa(e, LOD, NIE)
	e.lunaSred, e.lunaPrzezr = 1.6, 0.45
	e.szronKrag = plytka(e, KULA, LOD) -- krąg szronu po lądowaniu
	-- stale: drobne płatki opadają z szronowych przednich łapek (ok. 3 na s)
	for _, n in { "LapaPrzodL", "LapaPrzodP" } do
		local l = u.model:FindFirstChild(n)
		if l then
			emiter(e, l, { Rate = 1.5, Speed = NumberRange.new(0), Acceleration = Vector3.new(0, -0.25 * H, 0), Lifetime = NumberRange.new(0.8, 1.3),
				Size = ciag({ 0, 0, 0.2, 0.07 * H, 1, 0 }), Transparency = ciag({ 0, 1, 0.2, 0.05, 1, 1 }), Color = barwy({ 0, JAS, 1, LOD }) })
		end
	end
	-- popis: płatek śniegu z sześciu ramion (ramię + dwie gałązki + kulka na końcu), płasko na ziemi
	e.ladowisko = czesc(e, "Ladowisko", Enum.PartType.Block, Vector3.one * 0.2, LOD, Enum.Material.SmoothPlastic)
	e.ladowisko.Transparency = 1
	e.ramiona = {}
	for i = 1, RAMION do
		local kol = if i % 2 == 0 then LOD else JAS
		e.ramiona[i] = { kat = (i - 1) * 2 * math.pi / RAMION, widac = false,
			pret = czesc(e, "Platek ramie", Enum.PartType.Block, Vector3.one * 0.1, kol, Enum.Material.SmoothPlastic),
			g1 = czesc(e, "Platek galazka", Enum.PartType.Block, Vector3.one * 0.1, LOD, Enum.Material.SmoothPlastic),
			g2 = czesc(e, "Platek galazka", Enum.PartType.Block, Vector3.one * 0.1, LOD, Enum.Material.SmoothPlastic),
			kulka = czesc(e, "Platek kulka", Enum.PartType.Ball, Vector3.one * 0.1, JAS, Enum.Material.SmoothPlastic) }
	end
	e.srodekPlatka = czesc(e, "Platek srodek", Enum.PartType.Cylinder, Vector3.one * 0.1, JAS, Enum.Material.SmoothPlastic)
	e.iskry = emiter(e, e.ladowisko, { Shape = Enum.ParticleEmitterShape.Sphere, ShapePartial = 0.3, Speed = NumberRange.new(2.2 * H, 3.6 * H), Drag = 4.5,
		Acceleration = Vector3.new(0, -0.5 * H, 0), Lifetime = NumberRange.new(0.7, 1.2), Size = ciag({ 0, 0.18 * H, 0.2, 0.13 * H, 1, 0 }),
		Transparency = ciag({ 0, 0, 0.7, 0.1, 1, 1 }), Color = barwy({ 0, JAS, 0.4, LOD, 1, NIE }) })
	e.kurz = emiter(e, e.ladowisko, { EmissionDirection = Enum.NormalId.Top, SpreadAngle = Vector2.new(80, 80), Speed = NumberRange.new(1.4 * H, 2.4 * H), Drag = 4.5,
		LightEmission = 0, LightInfluence = 0.5, Lifetime = NumberRange.new(0.5, 0.9), Size = ciag({ 0, 0.15 * H, 0.4, 0.28 * H, 1, 0.34 * H }),
		Transparency = ciag({ 0, 0.2, 0.5, 0.5, 1, 1 }), Color = barwy({ 0, hex("FFFFFF"), 1, hex("CFE8FA") }) })
	e.zbiorTempo = 30
	local krag = CFrame.identity
	e.naUderzenie = function(s)
		krag = podTulowiem(e, s)
		e.ladowisko.CFrame = krag * CFrame.new(0, 0.1, 0)
		pusc(e, 1, s, 0, 3.2, 0.6)
		e.fale[1].srodek = krag.Position
		e.iskry:Emit(16)
		e.kurz:Emit(8)
	end
	e.ruch = function(s)
		local od = s.od
		-- krąg szronu: rośnie i gaśnie po lądowaniu
		if od >= 0 and od < 1.3 then
			local x = od / 1.3
			poloz(e.szronKrag, krag.Position, 0.04, H * (0.6 + 2 * wyjscie(x)), 0.25 + 0.75 * wejscie(x))
		else
			e.szronKrag.d.Transparency = 1
		end
		-- płatek: ramiona wyrastają po kolei z przestrzeleniem, płatek wolno się obraca, potem kurczy się i znika
		local R = 0.95 * H
		local obrot = 0.35 * math.max(od, 0)
		for i, r in e.ramiona do
			local w = od - 0.03 * (i - 1)
			if w > 0 and w < 1.6 then
				r.widac = true
				local x = math.max(sprezyscie(w / 0.28) * (1 - wejscie((w - 1.15) / 0.45)), 0.02)
				local dl = R * x
				local gr = 0.09 * H * math.clamp(x, 0.2, 1)
				local cf = krag * CFrame.new(0, 0.06, 0) * CFrame.Angles(0, r.kat + obrot, 0)
				r.pret.Size = Vector3.new(gr, 0.05, dl)
				r.pret.CFrame = cf * CFrame.new(0, 0, -dl / 2)
				local g = 0.36 * R * x
				for j, gal in { r.g1, r.g2 } do
					local zn = if j == 1 then 1 else -1
					gal.Size = Vector3.new(gr * 0.8, 0.05, g)
					gal.CFrame = cf * CFrame.new(0, 0.005, -0.62 * dl) * CFrame.Angles(0, zn * math.rad(50), 0) * CFrame.new(0, 0, -g / 2)
				end
				local k = 0.17 * H * x
				r.kulka.Size = Vector3.new(k, k, k)
				r.kulka.CFrame = cf * CFrame.new(0, 0, -dl)
			elseif r.widac then
				r.widac = false
				r.pret.CFrame, r.g1.CFrame, r.g2.CFrame, r.kulka.CFrame = UKRYTE, UKRYTE, UKRYTE, UKRYTE
			end
		end
		if od > 0 and od < 1.6 then
			local x = math.max(sprezyscie(od / 0.2) * (1 - wejscie((od - 1.15) / 0.45)), 0.02)
			e.srodekPlatka.Size = Vector3.new(0.05, 0.42 * H * x, 0.42 * H * x)
			e.srodekPlatka.CFrame = krag * CFrame.new(0, 0.07, 0) * CFrame.Angles(0, 0, math.pi / 2)
		else
			e.srodekPlatka.CFrame = UKRYTE
		end
	end
end

------------------------------------------------------------------ MOTYW: lawina (legendarny, Little Yeti)
-- „mały yeti tupie i ryczy, a góra mu odpowiada: z ziemi wyrastają lodowe kryształy, kule śniegu toczą się w krąg,
-- z nieba sypią płatki” — potem zawstydzone „mew” (Góry, 21.12.2026, propozycja)
local ILE_LODU = 8
local ILE_KUL = 5
local TUPNIECIA = { 1.4, 0.8 } -- s przed rykiem: tupnięcie lewą (klatka 18) i prawą (36) klipu popis, 30 kl./s, ryk w klatce 60

local function lawina(e)
	local u, H = e.u, e.H
	local LOD, NIE, JAS, SNIEG = hex("7FD4FF"), hex("2F7FD0"), hex("DDF4FF"), hex("F4FAFF")
	podstawa(e, LOD, NIE)
	e.lunaSred, e.lunaPrzezr = 2.3, 0.3
	e.obrecz = plytka(e, FALA, LOD)
	local kr = u.model:FindFirstChild("Krysztal")
	if kr then
		e.oczy = swiatlo(kr, LOD, H * 1.8)
	end
	-- stale: lekki opad płatków wokół yeti (ok. 4 na s)
	emiter(e, e.klatka, { Shape = Enum.ParticleEmitterShape.Sphere, Rate = 4, Lifetime = NumberRange.new(1.6, 2.4), Speed = NumberRange.new(0),
		Acceleration = Vector3.new(0, -0.22 * H, 0), Size = ciag({ 0, 0, 0.2, 0.08 * H, 0.8, 0.06 * H, 1, 0 }), Transparency = ciag({ 0, 1, 0.2, 0.1, 1, 1 }),
		Color = barwy({ 0, SNIEG, 1, LOD }) })
	orbity(e, { -- śnieżki na orbitach ze wstęgami
		{ kropla(e, "Sniezka orbita", Vector3.one * 0.15 * H, SNIEG), JAS, LOD },
		{ kropla(e, "Sniezka orbita", Vector3.one * 0.12 * H, LOD), LOD, SNIEG },
		{ kropla(e, "Sniezka orbita", Vector3.one * 0.13 * H, JAS), SNIEG, NIE },
	})
	-- popis
	e.lod = {}
	for i = 1, ILE_LODU do
		local kol = if i % 2 == 0 then LOD else hex("A8E2FF")
		e.lod[i] = { kat = (i - 0.5) * 2 * math.pi / ILE_LODU, wys = (0.55 + 0.35 * ((i * 3) % 5) / 4) * H, widac = false,
			a = czesc(e, "Lod ziemi", Enum.PartType.CornerWedge, Vector3.one * 0.1, kol:Lerp(BIALY, 0.35), Enum.Material.SmoothPlastic),
			b = czesc(e, "Lod ziemi", Enum.PartType.CornerWedge, Vector3.one * 0.1, kol, Enum.Material.SmoothPlastic) }
	end
	e.kule = {}
	for i = 1, ILE_KUL do
		e.kule[i] = { kat = (i - 1) * 2 * math.pi / ILE_KUL + 0.3, widac = false, p = czesc(e, "Kula sniegu", Enum.PartType.Ball, Vector3.one * 0.1, SNIEG, Enum.Material.SmoothPlastic) }
	end
	slupSwiatla(e, LOD, hex("F2FBFF"), JAS)
	e.iskry = emiter(e, e.klatka, { Shape = Enum.ParticleEmitterShape.Sphere, ShapePartial = 0.3, Speed = NumberRange.new(3 * H, 5 * H), Drag = 5,
		Acceleration = Vector3.new(0, -0.5 * H, 0), Lifetime = NumberRange.new(0.7, 1.3), Size = ciag({ 0, 0.2 * H, 0.2, 0.15 * H, 1, 0 }),
		Transparency = ciag({ 0, 0, 0.7, 0.1, 1, 1 }), Color = barwy({ 0, JAS, 0.4, LOD, 1, NIE }) })
	-- konfetti z płatków: sypią się z góry na krąg
	e.chmura = czesc(e, "Chmura platkow", Enum.PartType.Block, Vector3.new(3.4 * H, 0.2, 3.4 * H), SNIEG, Enum.Material.SmoothPlastic)
	e.chmura.Transparency = 1
	e.platki = emiter(e, e.chmura, { Speed = NumberRange.new(0.2 * H, 0.6 * H), EmissionDirection = Enum.NormalId.Bottom, Acceleration = Vector3.new(0, -0.7 * H, 0),
		Drag = 1, Lifetime = NumberRange.new(1.6, 2.2), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-120, 120),
		Size = ciag({ 0, 0.04 * H, 0.1, 0.1 * H, 0.85, 0.08 * H, 1, 0 }), Transparency = ciag({ 0, 0, 0.85, 0.1, 1, 1 }), Color = barwy({ 0, SNIEG, 0.5, JAS, 1, LOD }) })
	e.kurz = emiter(e, e.baza, { EmissionDirection = Enum.NormalId.Top, SpreadAngle = Vector2.new(82, 82), Speed = NumberRange.new(1.6 * H, 2.6 * H), Drag = 4.5,
		LightEmission = 0, LightInfluence = 0.5, Lifetime = NumberRange.new(0.5, 0.9), Size = ciag({ 0, 0.15 * H, 0.4, 0.28 * H, 1, 0.34 * H }),
		Transparency = ciag({ 0, 0.2, 0.5, 0.5, 1, 1 }), Color = barwy({ 0, hex("FFFFFF"), 1, hex("CFE8FA") }) })
	-- marsz: świecące ślady okrągłych stóp
	e.slady, e.sladNr, e.sladCzas, e.sladBok = {}, 0, 0, 1
	for i = 1, ILE_LAP do
		local l = { start = -math.huge, cf = UKRYTE, widac = false, p = {} }
		for j = 1, 4 do
			l.p[j] = kropla(e, "Slad stopy", Vector3.one, if i % 2 == 0 then LOD else JAS)
			l.p[j].Material = Enum.Material.Neon
		end
		e.slady[i] = l
	end
	e.zbiorTempo = 60
	e.tupniete = 0
	local krag = CFrame.identity
	e.naUderzenie = function(s)
		krag = s.ziemia
		e.blysk:Emit(1)
		pusc(e, 1, s, 0, 3.9, 0.65)
		pusc(e, 2, s, 0.12, 3.1, 0.6)
		e.iskry:Emit(20)
		e.kurz:Emit(8)
		e.chmura.CFrame = krag * CFrame.new(0, 2.6 * H, 0)
		e.platki:Emit(26)
		e.tupniete = 0
	end
	e.ruch = function(s)
		local t, od = s.t, s.od
		poloz(e.obrecz, s.ziemia.Position, 0.04, H * (1.5 + 0.08 * math.sin(t * 1.9)), 0.3 + 0.12 * math.sin(t * 1.9 + 1))
		local moc = krokOrbit(e, s)
		if e.oczy then
			e.oczy.Brightness = 0.7 + 0.15 * math.sin(t * 2) + 2.2 * moc + 3 * math.exp(-math.max(od, 0) * 4) * (if od >= 0 then 1 else 0)
		end
		-- tupnięcia przed rykiem: obłoczek śniegu spod stopy
		if s.przed then
			local n = e.tupniete + 1
			if TUPNIECIA[n] and s.przed <= TUPNIECIA[n] then
				e.tupniete = n
				e.kurz:Emit(4)
			end
		end
		krokSlupa(e, od, krag)
		-- lód z ziemi: wyrasta falą od środka, zawis, szybkie schowanie
		for i, k in e.lod do
			local w = od - 0.04 - 0.02 * ((i * 3) % ILE_LODU)
			if w > 0 and w < 1.75 then
				k.widac = true
				local wzrost = sprezyscie(w / 0.24) * (1 - wejscie((w - 1.35) / 0.4))
				local wys = math.max(k.wys * wzrost, 0.02)
				local g = 0.27 * H * math.clamp(wzrost, 0.1, 1)
				k.a.Size = Vector3.new(g, wys, g)
				k.b.Size = Vector3.new(g * 0.8, wys * 0.55, g * 0.8)
				local cf = krag * CFrame.Angles(0, k.kat, 0) * CFrame.new(0, -0.04 * H, -1.15 * H) * CFrame.Angles(math.rad(-16), 0, 0)
				k.a.CFrame = cf * CFrame.new(0, wys / 2, 0) * CFrame.Angles(0, i * 1.6, 0)
				k.b.CFrame = cf * CFrame.new(0.17 * H, wys * 0.27, 0.05 * H) * CFrame.Angles(0, i * 1.6 + 2.6, -0.25)
			elseif k.widac then
				k.widac = false
				k.a.CFrame, k.b.CFrame = UKRYTE, UKRYTE
			end
		end
		-- kule śniegu toczą się od yeti na zewnątrz, rosną, potem topnieją
		for i, k in e.kule do
			local w = od - 0.05 * (i - 1)
			if w > 0 and w < 1.3 then
				k.widac = true
				local x = wyjscie(math.clamp(w / 1.0, 0, 1))
				local d = math.max(0.32 * H * math.min(w / 0.5, 1) * (1 - wejscie((w - 0.95) / 0.35)), 0.02)
				local r = H * (0.35 + 1.45 * x)
				local cf = krag * CFrame.Angles(0, k.kat, 0) * CFrame.new(0, d / 2, -r)
				k.p.Size = Vector3.new(d, d, d)
				k.p.CFrame = cf * CFrame.Angles(-r / math.max(d / 2, 0.05), 0, 0)
			elseif k.widac then
				k.widac = false
				k.p.CFrame = UKRYTE
			end
		end
		-- ślady stóp w marszu
		if s.chod and s.teraz >= e.sladCzas then
			e.sladCzas = s.teraz + 0.28
			e.sladBok = -e.sladBok
			e.sladNr = e.sladNr % ILE_LAP + 1
			local l = e.slady[e.sladNr]
			l.start, l.cf = s.teraz, s.ziemia * CFrame.new(e.sladBok * 0.2 * H, 0.02, 0.15 * H)
		end
		for _, l in e.slady do
			local w = s.teraz - l.start
			if w < 1 then
				l.widac = true
				local sk = math.max(sprezyscie(w / 0.2) * (1 - wejscie((w - 0.55) / 0.45)), 0.02) * H
				l.p[1].Size = Vector3.new(0.2, 0.025, 0.24) * sk
				l.p[1].CFrame = l.cf
				for j = 2, 4 do
					l.p[j].Size = Vector3.new(0.08, 0.025, 0.08) * sk
					l.p[j].CFrame = l.cf * CFrame.new((j - 3) * 0.09 * sk, 0, -0.15 * sk)
				end
			elseif l.widac then
				l.widac = false
				for _, p in l.p do
					p.CFrame = UKRYTE
				end
			end
		end
	end
end

local MOTYWY = { swietliki = swietliki, krysztaly = krysztaly, ogniki = ogniki, runy = runy, przyplyw = przyplyw, dzungla = dzungla,
	slonce = slonce, sfinks = sfinks, szron = szron, lawina = lawina }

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
