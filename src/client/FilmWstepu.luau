--!nonstrict
--[[
	FilmWstepu — 20-sekundowy film otwarcia po wyborze postaci (ModuleScript; Karol 2.01.2027: „zamiast tutorialu
	cutscenka po wyborze postaci z krótkim lore i co masz robić”, potem „Rób filmik wdł planu”). Plan ujęć:
	B&C/Gra/Poradnik v3 — film i prowadzenie za rękę (propozycja).md. Wszystko rysuje silnik gry na żywo, z kotem gracza
	w roli głównej — nie ma pliku wideo.

		F.graj(opcje?) → "koniec" | "pominiety" | "blad"   (czeka do końca filmu)
		F.pomin()                                          przerwij (przycisk SKIP, klawisz, próba)
		F.gotowy() → bool, czego brakuje                    czy są modele potrzebne do filmu
	opcje: bezPominiecia (bez przycisku SKIP), kotStoi (CFrame postaci na ostatnie ujęcie; domyślnie tam, gdzie stoi),
	       tempo (1 = normalnie), stop (próby: zatrzymaj zegar filmu w tej sekundzie; F.ruszaj(t) puszcza dalej)

	Ujęcia (F.PLAN, sekundy):
		porwanie  — król z kotką przy Bramie Leśnej, za nimi wyrasta cień złego czarodzieja i porywa kotkę
		straznicy — pięć krain: Strażnik każdej z nich na arenie walki tej krainy (areny są stale wczytane)
		walka     — kot gracza rozbija slime'a na arenie Lasu
		kucie     — kowal w miasteczku (scenka kucia Pawła, ScenkaKowala), z kowadła wyskakuje broń
		jajko     — jajko pęka, wyskakuje pet
		final     — kamera objeżdża kota gracza i zostaje za jego plecami; dalej prowadzi poradnik

	Zasady: nic nie zapisuje i niczego nie wysyła na serwer; wszystkie aktorzy to lokalne kopie w folderze FilmWstepu;
	sprzątanie działa przy końcu, pominięciu, błędzie i śmierci postaci. Pasy kinowe, blokada E i dotyku: Kot.kino()
	z pakietu bramy (poradnik czeka, póki wisi „BramaKino”).
]]
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local RS = game:GetService("ReplicatedStorage")
local Lighting = game:GetService("Lighting")
local CAS = game:GetService("ContextActionService")

local F = {}
local gracz = Players.LocalPlayer

local FONT = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
local TUSZ = Color3.fromRGB(46, 32, 34)
local BIEL = Color3.new(1, 1, 1)
local KREM = Color3.fromRGB(255, 246, 224)
local ZLOTO = Color3.fromRGB(255, 214, 60)
local ROZ = Color3.fromRGB(255, 120, 190)
local FIOLET = Color3.fromRGB(168, 72, 255)
local ISKRY = "rbxasset://textures/particles/sparkles_main.dds"
local DYM = "rbxasset://textures/particles/smoke_main.dds"
local UP = Vector3.yAxis

F.PLAN = {
	{ id = "porwanie", s = 4.2, napis = "An evil wizard stole my cat!", napisOd = 1.9 },
	{ id = "straznicy", s = 4.5, napis = "5 lands. 5 Guardians.", napisOd = 0.15 },
	{ id = "walka", s = 2.3, napis = "Fight.", napisOd = 0.1 },
	{ id = "kucie", s = 2.5, napis = "Forge.", napisOd = 0.1 },
	{ id = "jajko", s = 2.3, napis = "Hatch.", napisOd = 0.1 },
	{ id = "final", s = 4.2, napis = "Your turn, hero!", napisOd = 0.5 },
}
F.SKIP_OD = 2
F.RASA_KOTKI = "Elf"
F.DO_KAMERY = 30 -- o tyle stopni kot i slime są odwróceni od siebie w stronę widza (widać obie twarze)
F.BRON_WALKI = { -- zwykła broń klasy (chwyt z danych przedmiotu w przymierzalni)
	Warrior = { id = "kot_rycerz_podworkowy_miecz", pos = { -0.08, 0.08, 0.03 }, rot = { -41.641, -61.118, 62.764 } },
	Scout = { id = "zwiad_sztylet_z_szyszki", pos = { -0.08, 0.08, 0.03 }, rot = { -41.641, -61.118, 62.764 } },
	Mage = { id = "mag_rozdzka_z_patyka", pos = { -0.08, 0, 0 }, rot = { -30, 10, 0 } },
}
F.RASA_KOTKI_ZAPAS = "Human" -- gdy gracz sam jest elfem
F.KROL_PRZED = 7
F.JAJKO_MIEJSCE = Vector3.new(0, 0, -20) -- od króla w stronę placu
F.JAJKO_KAT = 270 -- z której strony kamera patrzy na jajko (stopnie)
F.PET, F.PET_SKALA = "jelonek_gaju", 1.35
F.BRONIE_POKAZU = { Warrior = "las_legenda_straznik", Mage = "gory_legenda_burza", Scout = "las_legenda_jelen" }

-- krainy w kolejności gry: arena, Strażnik, nazwa na ekranie, klip i chwila klipu, od której zaczyna się ujęcie;
-- odl — odległość kamery w wysokościach Strażnika, wys / cel — wysokość kamery i punktu, na który patrzy (też w jego
-- wysokościach), bok — kąt kamery (stopnie)
F.KRAINY = {
	{ arena = "Las", dane = "las", straznik = "straznik_lasu", klip = "ryk", klipOd = 0.35, napis = "FOREST", kolor = Color3.fromRGB(140, 224, 96) },
	{ arena = "Bagno", dane = "bagno", straznik = "straznik_topieli", klip = "ryk", klipOd = 0.35, napis = "SWAMP", kolor = Color3.fromRGB(120, 210, 180) },
	{ arena = "Dzungla", dane = "dzungla", straznik = "waz_stu_lian", klip = "ryk", klipOd = 0.35, napis = "JUNGLE", kolor = Color3.fromRGB(90, 220, 120) },
	{ arena = "Pustynia", dane = "pustynia", straznik = "straznik_klepsydry", klip = "ryk", klipOd = 0.35, napis = "DESERT", kolor = Color3.fromRGB(255, 200, 92) },
	{ arena = "Gory", dane = "gory", straznik = "kamienny_pasterz", klip = "ogluszajace_uderzenie", klipOd = 0.3, napis = "MOUNTAINS", kolor = Color3.fromRGB(150, 214, 255) },
}

------------------------------------------------------------------ pomocnicze
local function znajdz(od: Instance?, ...: string): any
	local x: Instance? = od
	for _, n in { ... } do
		x = x and x:FindFirstChild(n)
	end
	return x
end

local function gladko(u: number): number
	u = math.clamp(u, 0, 1)
	return u * u * (3 - 2 * u)
end
local function wyhamuj(u: number): number -- szybko, potem łagodnie do końca
	u = 1 - math.clamp(u, 0, 1)
	return 1 - u * u * u
end
local function odc(t: number, a: number, b: number): number
	return math.clamp((t - a) / (b - a), 0, 1)
end
local function sprezyna(u: number): number -- przestrzelenie i powrót
	u = math.clamp(u, 0, 1)
	local c = 1.70158
	return 1 + (c + 1) * (u - 1) ^ 3 + c * (u - 1) ^ 2
end

local function moduly(): any
	local w = {}
	local function wez(nazwa: string, m: Instance?)
		if m and m:IsA("ModuleScript") then
			local ok, x = pcall(require, m)
			if ok then
				w[nazwa] = x
			else
				warn("[FilmWstepu] moduł " .. nazwa .. ": " .. tostring(x))
			end
		end
	end
	local brama
	for _, c in workspace:GetChildren() do
		local m = c:FindFirstChild("Moduly")
		if m and m:FindFirstChild("KotScenki") and m:FindFirstChild("RigKrola") then
			brama = m
			break
		end
	end
	wez("Kot", znajdz(brama, "KotScenki"))
	wez("RigNpc", znajdz(brama, "RigNpc"))
	wez("RigKrola", znajdz(brama, "RigKrola"))
	wez("DaneBramy", znajdz(brama, "DaneBramy"))
	wez("KlipyKota", znajdz(RS, "Shared", "KlipyKota"))
	local proto = workspace:FindFirstChild("TestWalki2")
	wez("Klipy", znajdz(proto, "Moduly", "Klipy"))
	wez("DaneAren", znajdz(workspace, "ArenyWalki", "Moduly", "DaneAren"))
	wez("RigPetow", znajdz(workspace, "PetyProba", "Moduly", "RigPetow"))
	wez("Dzwieki", znajdz(workspace, "DzwiekGra", "Moduly", "KatalogDzwiekow"))
	wez("Kowal", script.Parent:FindFirstChild("ScenkaKowala"))
	return w
end

local function czesc(rodzic: Instance, nazwa: string, rozmiar: Vector3, kolor: Color3, mat: Enum.Material?): Part
	local p = Instance.new("Part")
	p.Name = nazwa
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
	p.CastShadow = false
	p.Size, p.Color = rozmiar, kolor
	p.Material = mat or Enum.Material.SmoothPlastic
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Parent = rodzic
	return p
end

local function bezFizyki(m: Instance)
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then
			d.CanCollide, d.CanQuery, d.CanTouch, d.Massless = false, false, false, true
		elseif d:IsA("BaseScript") or d:IsA("ProximityPrompt") or d:IsA("Sound") then
			d:Destroy()
		end
	end
end

local function grunt(p: Vector3, pomin: { Instance }): Vector3
	local par = RaycastParams.new()
	par.FilterType = Enum.RaycastFilterType.Exclude
	par.FilterDescendantsInstances = pomin
	par.RespectCanCollide = true
	local r = workspace:Raycast(p + UP * 12, -UP * 40, par)
	return if r then r.Position else p
end

-- odcinek arkusza dźwięków gry (KatalogDzwiekow); odAtaku — pomiń narastanie przed uderzeniem
local function dzwiek(s: any, zdarzenie: string, glos: number?, tempo: number?, odAtaku: boolean?)
	local kat = s.m.Dzwieki
	local zd = type(kat) == "table" and kat.zdarzenia and kat.zdarzenia[zdarzenie]
	local e = zd and kat.efekty and kat.efekty[zd.efekt]
	if not e or type(kat.arkusz) ~= "table" or (tonumber(kat.arkusz.id) or 0) == 0 then
		return
	end
	local d = Instance.new("Sound")
	d.Name = "FilmDzwiek"
	d.SoundId = "rbxassetid://" .. tostring(kat.arkusz.id)
	d.Volume = (e.glosnosc or 1) * (kat.arkusz.glosnosc or 1) * (glos or 1)
	d.PlaybackSpeed = tempo or 1
	local od = e.poczatek + (if odAtaku then math.max(0, (e.atak or 0) - 0.03) else 0)
	d.PlaybackRegionsEnabled = true
	d.PlaybackRegion = NumberRange.new(od, e.koniec)
	d.Parent = s.gui
	d:Play()
	task.delay((e.koniec - od) / (tempo or 1) + 0.4, function()
		d:Destroy()
	end)
end

local function emiter(rodzic: Instance, w: { [string]: any }): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Texture = w.tekstura or ISKRY
	e.Rate = w.rate or 0
	e.Lifetime = w.zycie or NumberRange.new(0.4, 0.9)
	e.Speed = w.predkosc or NumberRange.new(4, 10)
	e.SpreadAngle = w.rozrzut or Vector2.new(180, 180)
	e.Size = w.rozmiar or NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.6), NumberSequenceKeypoint.new(1, 0) })
	e.Color = if typeof(w.kolor) == "ColorSequence" then w.kolor else ColorSequence.new(w.kolor or BIEL)
	e.LightEmission = w.swiatlo or 1
	e.LightInfluence = 0
	e.Drag = w.opor or 3
	e.Acceleration = w.sila or Vector3.zero
	e.Rotation = NumberRange.new(0, 360)
	e.RotSpeed = NumberRange.new(-90, 90)
	if w.przezr then
		e.Transparency = w.przezr
	end
	e.Parent = rodzic
	return e
end

local function wybuch(s: any, poz: Vector3, ile: number, kolor: any, rozmiar: number, predkosc: number, swiatlo: number?)
	local Kot = s.m.Kot
	local p = czesc(s.folder, "Wybuch", Vector3.new(0.2, 0.2, 0.2), BIEL)
	p.Transparency = 1
	p.Position = poz
	local e = emiter(p, { kolor = kolor, swiatlo = swiatlo, predkosc = NumberRange.new(predkosc * 0.4, predkosc),
		rozmiar = NumberSequence.new({ NumberSequenceKeypoint.new(0, rozmiar * Kot.rozmiarCzastek()), NumberSequenceKeypoint.new(1, 0) }) })
	e:Emit(Kot.ileCzastek(ile))
	task.delay(1.5, function()
		p:Destroy()
	end)
end

-- pierścień-fala: walec, który rośnie i gaśnie
local function fala(s: any, poz: Vector3, kolor: Color3, do_: number, czas: number)
	local p = czesc(s.folder, "Fala", Vector3.new(0.12, 1, 1), kolor, Enum.Material.Neon)
	p.Shape = Enum.PartType.Cylinder
	p.Transparency = 0.35
	p.CFrame = CFrame.new(poz) * CFrame.Angles(0, 0, math.pi / 2)
	TweenService:Create(p, TweenInfo.new(czas, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
		{ Size = Vector3.new(0.12, do_, do_), Transparency = 1 }):Play()
	task.delay(czas + 0.1, function()
		p:Destroy()
	end)
end

------------------------------------------------------------------ aktorzy
-- kot z katalogu ras (kotka króla, cień) albo kopia kota gracza (ubrana i z bronią w łapie)
local function kotAktor(s: any, zrodlo: Model, skala: number, nazwa: string): any
	local m = zrodlo:Clone()
	local zb = m:FindFirstChild("AnimSaves")
	if zb then
		zb:Destroy()
	end
	m.Name = nazwa
	bezFizyki(m)
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then
			d.LocalTransparencyModifier = 0
			local t0 = d:GetAttribute("KotRasyT0") -- broń, w świecie schowana: w filmie w łapie
			if t0 then
				d.Transparency = t0
			end
		elseif d:GetAttribute("KotRasyE0") ~= nil then
			(d :: any).Enabled = true
		end
	end
	if math.abs(skala - 1) > 1e-3 then
		m:ScaleTo(m:GetScale() * skala)
	end
	local hrp = m:FindFirstChild("HumanoidRootPart") :: BasePart
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = d == hrp
		end
	end
	local a = { model = m, hrp = hrp, tory = {}, wys = 0, odt = nil }
	m.Parent = s.folder
	a.odt = s.m.KlipyKota.nowy(m)
	function a.graj(nazwaKlipu: string, przejscie: number?, tempo: number?, petla: boolean?)
		local t = a.odt:tor(nazwaKlipu)
		if not t then
			return nil
		end
		for n, x in a.tory do
			if n ~= nazwaKlipu and x.IsPlaying then
				x:Stop(przejscie or 0.1)
			end
		end
		t.Looped = petla == true
		t.Priority = Enum.AnimationPriority.Action
		t:Play(przejscie or 0.1, 1, tempo or 1)
		a.tory[nazwaKlipu] = t
		return t
	end
	function a.ustaw(cf: CFrame) -- cf = punkt na ziemi pod kotem, przód −Z
		hrp.CFrame = cf * CFrame.new(0, a.wys, 0)
	end
	return a
end

local function wysHRP(rasa: Instance?): number
	local folder = RS:FindFirstChild("KotyRasSwiat")
	return (rasa and rasa:GetAttribute("WysHRP") or 0.75) * (folder and folder:GetAttribute("Skala") or 1)
end

local function mojKot(s: any, nazwa: string): any
	local zywy = s.m.Kot.kotGracza()
	if not zywy then
		return nil
	end
	local a = kotAktor(s, zywy, 1, nazwa)
	local rasa = znajdz(RS, "KotyRasSwiat", "Race_" .. tostring(gracz:GetAttribute("Race")))
	a.wys = wysHRP(rasa)
	return a
end

-- potwór z gry (szablon aktora walki + klipy)
-- broń do ujęcia walki, gdy kot gracza nie ma jeszcze żadnej w łapie (nowy gracz): zwykła broń klasy z katalogu
-- BronieKlas, chwyt z danych przedmiotu (ten sam co w walce: pos/rot w układzie biblioteki postaci)
local function bronWLapie(a: any)
	for _, d in a.model:GetDescendants() do
		if d:IsA("BasePart") and d:GetAttribute("KotRasyT0") and d.Transparency < 1 then
			return
		end
	end
	local w = F.BRON_WALKI[tostring(gracz:GetAttribute("Class") or "Warrior")] or F.BRON_WALKI.Warrior
	local uchwyt = znajdz(RS, "BronieKlas", w.id, "Handle")
	local zaczep = uchwyt and uchwyt:FindFirstChild("RightGripAttachment")
	local cel = a.model:FindFirstChild("KosturAttachment", true) or a.model:FindFirstChild("RightGripAttachment", true)
	if not (zaczep and cel and cel.Parent:IsA("BasePart")) then
		return
	end
	local h = uchwyt:Clone()
	h.Name = "BronFilmowa"
	for _, x in h:GetChildren() do
		if x:IsA("JointInstance") or x:IsA("WeldConstraint") or x:IsA("LuaSourceContainer") then
			x:Destroy()
		end
	end
	h.Anchored, h.CanCollide, h.CanQuery, h.CanTouch, h.Massless = false, false, false, false, true
	local p, r = w.pos, w.rot
	local c0 = cel.CFrame * CFrame.new(-p[1], p[2], -p[3])
		* CFrame.fromOrientation(math.rad(-r[1]), math.rad(r[2]), math.rad(-r[3])) * zaczep.CFrame:Inverse()
	h.CFrame = cel.Parent.CFrame * c0
	local sp = Instance.new("Weld")
	sp.Part0, sp.Part1, sp.C0 = cel.Parent, h, c0
	sp.Parent = h
	h.Parent = a.model
end

local function szablonPotwora(klucz: string): (Model?, any)
	local proto = workspace:FindFirstChild("TestWalki2")
	local dane = znajdz(proto, "Moduly", "DaneAktorow", klucz)
	local m: Model? = nil
	for _, k in F.KRAINY do -- szablony, które serwery krain kładą w ReplicatedStorage (zawsze u klienta)
		m = m or znajdz(RS, k.arena .. "PasGraSzablony", klucz)
	end
	for _, n in { "PustyniaPotwory", "GoryPotwory" } do -- potwory z siatek (Pustynia, Góry)
		m = m or znajdz(RS, n, "Aktorzy", klucz)
		dane = dane or znajdz(RS, n, "Dane", klucz)
	end
	m = m or znajdz(proto, "Aktorzy", klucz)
	if not (m and dane) then
		return nil, nil
	end
	local ok, d = pcall(require, dane)
	return m, if ok then d else nil
end

local function potwor(s: any, klucz: string, cf: CFrame): any
	local wzor, dane = szablonPotwora(klucz)
	if not wzor or not dane then
		return nil
	end
	local m = wzor:Clone()
	bezFizyki(m)
	local hrp = m:FindFirstChild("HumanoidRootPart") :: BasePart
	hrp.Anchored = true
	m:PivotTo(cf)
	m.Parent = s.folder
	local k = s.m.Klipy.nowy(m, dane, { reczny = true })
	local w = { model = m, hrp = hrp, klipy = k, cf = cf, przes = cf:ToObjectSpace(hrp.CFrame) }
	function w.ustaw(c: CFrame)
		hrp.CFrame = c * w.przes
	end
	return w
end

------------------------------------------------------------------ ujęcia: każde { przygotuj(s), start(s), krok(s, t, dt), kamera(s, t) → CFrame, fov, koniec(s) }
local U: { [string]: any } = {}

-- miejsce króla: stoi tam prawdziwy król (BramaKrol); bez niego — punkt przed graczem
local function ramkaKrola(s: any): CFrame?
	local k = znajdz(workspace, "BramaKrol", "KrolBramy")
	if k and k.PrimaryPart then
		local h = s.m.RigKrola.hrp
		local sk = s.m.DaneBramy.krol.skala
		return k.PrimaryPart.CFrame * CFrame.new(h[1] * sk, h[2] * sk, h[3] * sk):Inverse()
	end
	return nil
end

-- cień czarodzieja: wielki kot w spiczastym kapeluszu, cały ciemny, świecą tylko oczy
local function czarodziej(s: any): any
	local wzor = znajdz(RS, "KotyRasSwiat", "Race_Human")
	local a = kotAktor(s, wzor, 2.3, "CienCzarodzieja")
	a.wys = wysHRP(wzor) * 2.3
	local CIEN = Color3.fromRGB(34, 14, 58)
	for _, d in a.model:GetDescendants() do
		if d:IsA("Decal") or d:IsA("SurfaceAppearance") or d:IsA("Highlight") then
			d:Destroy()
		elseif d:IsA("BasePart") then
			d.Color = CIEN
			d.Material = Enum.Material.SmoothPlastic
			d.CastShadow = false
			if d:IsA("MeshPart") then
				(d :: any).TextureID = ""
			end
		end
	end
	local glowa = a.model:FindFirstChild("Head") :: BasePart
	local hg = glowa.Size
	local function przyklej(p: BasePart, cf: CFrame)
		p.Anchored = false
		p.Massless = true
		p.CFrame = glowa.CFrame * cf
		local w = Instance.new("WeldConstraint")
		w.Part0, w.Part1 = glowa, p
		w.Parent = p
	end
	-- kapelusz: rondo i coraz węższe, lekko przegięte krążki; fioletowa wstążka
	local r = math.max(hg.X, hg.Z) * 1.0
	local y = hg.Y * 0.46
	local rondo = czesc(a.model, "Rondo", Vector3.new(r * 0.14, r * 1.9, r * 1.9), CIEN)
	rondo.Shape = Enum.PartType.Cylinder
	przyklej(rondo, CFrame.new(0, y, 0) * CFrame.Angles(0, 0, math.pi / 2))
	local cf = CFrame.new(0, y, 0)
	for i = 1, 9 do
		local u = (i - 1) / 8
		cf = cf * CFrame.new(0, r * 0.19, 0) * CFrame.Angles(math.rad(-4), 0, math.rad(if i > 4 then 9 else 2))
		local sr = r * (1.06 - 0.94 * u)
		local p = czesc(a.model, "Kapelusz", Vector3.new(r * 0.23, sr, sr), if i == 1 then FIOLET else CIEN,
			if i == 1 then Enum.Material.Neon else nil)
		p.Shape = Enum.PartType.Cylinder
		przyklej(p, cf * CFrame.Angles(0, 0, math.pi / 2))
	end
	-- oczy
	for _, zn in { -1, 1 } do
		local o = czesc(a.model, "Oko", Vector3.new(hg.X * 0.2, hg.Y * 0.16, hg.Z * 0.1), Color3.fromRGB(226, 120, 255), Enum.Material.Neon)
		przyklej(o, CFrame.new(zn * hg.X * 0.2, hg.Y * 0.06, -hg.Z * 0.53) * CFrame.Angles(0, 0, math.rad(zn * 18)))
	end
	local kot = czesc(a.model, "DymCienia", Vector3.new(4, 1, 4), CIEN)
	kot.Transparency = 1
	a.dymPart = kot
	a.dym = emiter(kot, { tekstura = DYM, rate = 0, kolor = ColorSequence.new(Color3.fromRGB(96, 30, 160), Color3.fromRGB(28, 10, 50)),
		swiatlo = 0.15, zycie = NumberRange.new(0.7, 1.3), predkosc = NumberRange.new(2, 6), rozrzut = Vector2.new(70, 70), opor = 1,
		rozmiar = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1.6), NumberSequenceKeypoint.new(1, 4.4) }),
		przezr = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(1, 1) }) })
	a.iskry = emiter(kot, { rate = 0, kolor = FIOLET, zycie = NumberRange.new(0.5, 1), predkosc = NumberRange.new(5, 12), sila = UP * 6,
		rozmiar = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.7), NumberSequenceKeypoint.new(1, 0) }) })
	return a
end

-- poza króla „oddaj mi ją!”: łapy do góry za kotką (stopnie; nakładana na klip spoczynku)
local KROL_KRZYK = {
	UpperTorso = { -6, 0, 0 }, Head = { 20, 0, 0 },
	RightUpperArm = { 138, 0, 16 }, RightLowerArm = { 22, 0, 0 },
	LeftUpperArm = { 138, 0, -16 }, LeftLowerArm = { 22, 0, 0 },
}
-- i zanim coś się stanie: prawa łapa głaszcze kotkę
local KROL_GLASZCZE = { RightUpperArm = { 48, 0, 20 }, RightLowerArm = { 26, 0, 0 }, Head = { -10, -24, 0 } }

local function nalozPoze(u: any, poza: any, w: number)
	if w <= 0 then
		return
	end
	for i, k in u.dane.kosci do
		local p = poza[k[1]]
		if p then
			local m = u.motory[i]
			m.Transform = m.Transform:Lerp(CFrame.fromOrientation(math.rad(p[1]), math.rad(p[2]), math.rad(p[3])), w)
		end
	end
end

U.porwanie = {
	przygotuj = function(s)
		local R = ramkaKrola(s)
		if not R then
			error("brak króla przy bramie")
		end
		-- scenka kilka kroków przed bramą: z tyłu jest wtedy miejsce na cień, a brama z kłódką zostaje w tle
		R = R * CFrame.new(0, 0, -F.KROL_PRZED)
		R = R - R.Position + grunt(R.Position, { s.folder, gracz.Character, workspace:FindFirstChild("BramaKrol") })
		local p = { R = R }
		s.porwanie = p
		local RigNpc, RIG = s.m.RigNpc, s.m.RigKrola
		local model, u = RigNpc.zbuduj(RIG, s.m.DaneBramy.krol.skala, "KrolFilm")
		model.Parent = s.folder
		RigNpc.ustaw(u, R)
		RigNpc.graj(u, "spoczynek")
		RigNpc.krok(u, 0)
		p.krol, p.krolModel = u, model
		-- kotka: mały kot z różową kokardą, po prawej łapie króla
		-- kotka nigdy nie wygląda jak kot gracza (inaczej widz nie wie, kogo porwano)
		local rasaKotki = F.RASA_KOTKI
		if tostring(gracz:GetAttribute("Race")) == rasaKotki then
			rasaKotki = F.RASA_KOTKI_ZAPAS
		end
		local wzor = znajdz(RS, "KotyRasSwiat", "Race_" .. rasaKotki) or znajdz(RS, "KotyRasSwiat", "Race_Human")
		local k = kotAktor(s, wzor, 0.72, "KotkaFilm")
		k.wys = wysHRP(wzor) * 0.72
		p.kotka = k
		local glowa = k.model:FindFirstChild("Head") :: BasePart
		local h = glowa.Size
		for _, zn in { -1, 1 } do
			local w = Instance.new("WedgePart")
			w.Name = "Kokarda"
			w.Size = Vector3.new(h.X * 0.16, h.Y * 0.34, h.X * 0.34)
			w.Color = ROZ
			w.Material = Enum.Material.SmoothPlastic
			w.CanCollide, w.CanQuery, w.CanTouch, w.Massless = false, false, false, true
			w.CFrame = glowa.CFrame * CFrame.new(h.X * 0.3 + zn * h.X * 0.17, h.Y * 0.56, -h.Z * 0.12)
				* CFrame.Angles(0, zn * math.pi / 2, 0) * CFrame.Angles(math.rad(-90), 0, 0)
			local c = Instance.new("WeldConstraint")
			c.Part0, c.Part1 = glowa, w
			c.Parent = w
			w.Parent = k.model
		end
		local wezel = czesc(k.model, "KokardaWezel", Vector3.one * h.X * 0.17, Color3.fromRGB(232, 72, 150))
		wezel.Shape = Enum.PartType.Ball
		wezel.Anchored, wezel.Massless = false, true
		wezel.CFrame = glowa.CFrame * CFrame.new(h.X * 0.3, h.Y * 0.56, -h.Z * 0.12)
		local c = Instance.new("WeldConstraint")
		c.Part0, c.Part1 = glowa, wezel
		c.Parent = wezel
		k.miejsce = CFrame.new((R * CFrame.new(2.9, 0, -0.9)).Position) * (R - R.Position)
		k.ustaw(k.miejsce)
		-- cień: za nimi, schowany pod ziemią, póki się nie wynurzy
		p.cien = czarodziej(s)
		p.cienMiejsce = R * CFrame.new(4.7, 0, 3.6) * CFrame.Angles(0, math.rad(-12), 0)
		p.cien.ustaw(p.cienMiejsce * CFrame.new(0, -30, 0))
		-- promień porwania (stożek z krążków neonu) i blask
		p.promien = czesc(s.folder, "Promien", Vector3.new(1, 1, 1), FIOLET, Enum.Material.Neon)
		p.promien.Shape = Enum.PartType.Cylinder
		p.promien.Transparency = 1
		p.swiatlo = Instance.new("PointLight")
		p.swiatlo.Color, p.swiatlo.Range, p.swiatlo.Brightness = FIOLET, 16, 0
		p.swiatlo.Parent = p.promien
	end,
	start = function(s)
		local p = s.porwanie
		-- prawdziwy król schowany, póki gra jego kopia
		local k = znajdz(workspace, "BramaKrol")
		if k then
			s.schowaj(k)
		end
		-- kot gracza stoi przed królem, czyli dokładnie między kamerą a sceną: w tym ujęciu go nie ma
		local zywy = s.m.Kot.kotGracza()
		if zywy then
			s.schowaj(zywy)
		end
		p.kotka.graj("idle", 0, 1, true)
		p.cien.graj("idle", 0, 1, true)
	end,
	krok = function(s, t, dt)
		local p = s.porwanie
		local R = p.R
		s.m.RigNpc.krok(p.krol, dt)
		nalozPoze(p.krol, KROL_GLASZCZE, 1 - gladko(odc(t, 1.0, 1.3)))
		nalozPoze(p.krol, KROL_KRZYK, gladko(odc(t, 1.75, 2.1)))
		-- król odwraca się za kotką
		local obrot = gladko(odc(t, 1.15, 1.6)) * math.rad(-28)
		s.m.RigNpc.ustaw(p.krol, R * CFrame.Angles(0, obrot, 0))
		-- cień wyrasta z ziemi w dymie (0,8–1,6 s), nachyla się, po porwaniu zapada się
		local wyr = sprezyna(odc(t, 0.85, 1.55))
		local znika = gladko(odc(t, 3.15, 3.6))
		local yc = -14 * (1 - wyr) - 14 * znika
		p.cien.ustaw(p.cienMiejsce * CFrame.new(0, yc + math.sin(t * 2.2) * 0.15, 0))
		p.cien.dymPart.CFrame = p.cienMiejsce * CFrame.new(0, 0.6, 0)
		p.cien.dym.Rate = if t > 0.5 and t < 3.5 then 34 * s.m.Kot.skalaCzastek() else 0
		p.cien.iskry.Rate = if t > 0.7 and t < 3.3 then 26 * s.m.Kot.skalaCzastek() else 0
		if t > 1.5 and not p.czar then
			p.czar = true
			p.cien.graj("czar", 0.15, 0.8)
			dzwiek(s, "ryk_straznika", 0.8, 0.85)
		end
		-- kotka: patrzy, potem leci w fioletowym promieniu łukiem do czarodzieja i znika w błysku
		local lot = odc(t, 1.9, 3.1)
		if lot > 0 and not p.leci then
			p.leci = true
			p.kotka.graj("spadanie", 0.12, 1, true)
			dzwiek(s, "umiejetnosc", 0.8, 0.9)
		end
		local a = p.kotka.miejsce.Position
		local b = (p.cienMiejsce * CFrame.new(0, 7.6, -2.6)).Position
		local e = gladko(lot)
		local poz = a:Lerp(b, e) + UP * math.sin(e * math.pi) * 2.2
		local obr = (R - R.Position) * CFrame.Angles(math.rad(-18) * math.sin(lot * math.pi), lot * math.rad(430), math.rad(14) * math.sin(t * 9) * math.min(1, lot * 4))
		p.kotka.ustaw(CFrame.new(poz) * obr)
		local srodek = poz + UP * 1.5
		-- promień: od łapy czarodzieja do kotki
		local zrodlo = (p.cienMiejsce * CFrame.new(0, yc + 7.9, -1.6)).Position
		local moc = gladko(odc(t, 1.7, 1.95)) * (1 - gladko(odc(t, 3.0, 3.15)))
		local d = srodek - zrodlo
		if moc > 0.01 and d.Magnitude > 0.1 then
			p.promien.Size = Vector3.new(d.Magnitude, 0.75 + 0.2 * math.sin(t * 40), 0.75 + 0.2 * math.sin(t * 40))
			p.promien.CFrame = CFrame.lookAt(zrodlo + d / 2, srodek) * CFrame.Angles(0, math.pi / 2, 0)
			p.promien.Transparency = 1 - 0.65 * moc
		else
			p.promien.Transparency = 1
		end
		p.swiatlo.Brightness = 1.1 * moc
		if t >= 3.08 and not p.blysk then
			p.blysk = true
			s.schowaj(p.kotka.model)
			wybuch(s, srodek, 46, ColorSequence.new(Color3.fromRGB(255, 190, 255), FIOLET), 1.1, 26)
			dzwiek(s, "chmury", 1, 1.25)
			s.blysk(Color3.fromRGB(222, 170, 255), 0.55, 0.35)
			s.wstrzas(0.35, 0.4)
		end
	end,
	kamera = function(s, t)
		local p = s.porwanie
		-- plan średni na króla i kotkę, po pojawieniu się cienia kamera cofa się i unosi wzrok
		local a = gladko(odc(t, 0.75, 1.7))
		local b = gladko(odc(t, 2.3, 4.2))
		local oko = Vector3.new(2.6, 3.0, -8.2):Lerp(Vector3.new(0.6, 2.2, -13.6), a):Lerp(Vector3.new(-0.6, 2.4, -12.6), b)
		oko += Vector3.new(-0.5 * t * (1 - a), 0, 0)
		local cel = Vector3.new(1.5, 2.9, 0):Lerp(Vector3.new(2.2, 5.3, 2), a):Lerp(Vector3.new(1.3, 4.6, 1.5), b)
		return CFrame.lookAt((p.R * CFrame.new(oko)).Position, (p.R * CFrame.new(cel)).Position), 55
	end,
	koniec = function(s)
		local p = s.porwanie
		for _, m in { p.krolModel, p.kotka.model, p.cien.model, p.promien } do
			m:Destroy()
		end
		s.pokazWszystko()
	end,
}

-- lokalny nastrój areny (mgła z danych aren); wraca sam po ujęciu
local function nastrojAreny(s: any, klucz: string?)
	local at = Lighting:FindFirstChildOfClass("Atmosphere")
	if not at then
		return
	end
	if not s.atmosfera then
		s.atmosfera = { at = at, w = { Density = at.Density, Offset = at.Offset, Haze = at.Haze, Glare = at.Glare, Color = at.Color, Decay = at.Decay } }
	end
	local w = s.atmosfera.w
	local dane = klucz and s.m.DaneAren and s.m.DaneAren.areny and s.m.DaneAren.areny[klucz]
	local n = dane and dane.nastroj
	if n then
		w = { Density = n.Density, Offset = n.Offset, Haze = n.Haze, Glare = n.Glare, Color = Color3.fromHex(n.Color), Decay = Color3.fromHex(n.Decay) }
	end
	for k, v in w do
		(at :: any)[k] = v
	end
	local areny = workspace:FindFirstChild("ArenyWalki")
	if areny then
		areny:SetAttribute("CelMglyPasa", if n then 1 else nil)
	end
end

local function cfAreny(s: any, arena: string, klucz: string): CFrame
	local m = znajdz(workspace, "ArenyWalki", arena)
	local z = m and m:FindFirstChild("Scena", true)
	if z and z:IsA("BasePart") then
		return z.CFrame
	end
	local d = s.m.DaneAren and s.m.DaneAren.areny and s.m.DaneAren.areny[klucz]
	local p = d and d.scena or { 0, 0, 0 }
	return CFrame.new(p[1], p[2], p[3])
end

U.straznicy = {
	przygotuj = function(s)
		local lista = {}
		for i, k in F.KRAINY do
			local sc = cfAreny(s, k.arena, k.dane)
			local w = potwor(s, k.straznik, sc * CFrame.Angles(0, math.pi, 0)) -- przodem do kamery (+Z sceny)
			if w then
				local cf, roz = w.model:GetBoundingBox()
				w.h = roz.Y
				w.szer = math.max(roz.X, roz.Z * 0.6)
				w.srodek = sc:PointToObjectSpace(cf.Position)
				w.sc, w.k = sc, k
				local nazwa = k.klip
				if not (nazwa and w.klipy:maKlip(nazwa)) then
					for _, n in { "ryk", "umiejetnosc", "atak", "idle" } do
						if w.klipy:maKlip(n) then
							nazwa = n
							break
						end
					end
				end
				w.nazwaKlipu = nazwa
				if nazwa then
					w.klipy:graj(nazwa, { przejscie = 0, odCzasu = k.klipOd or 0 })
				end
				w.klipy:krok(0)
				w.klipy:zastosuj()
				table.insert(lista, w)
			else
				s.brak("Strażnik " .. k.straznik)
			end
		end
		s.straznicy = { lista = lista, nr = 0 }
		if #lista == 0 then
			error("brak Strażników")
		end
	end,
	start = function(_s) end,
	krok = function(s, t, dt)
		local p = s.straznicy
		local na = s.dlugosc / #p.lista
		local nr = math.clamp(math.floor(t / na) + 1, 1, #p.lista)
		if nr ~= p.nr then
			p.nr = nr
			local w = p.lista[nr]
			nastrojAreny(s, w.k.dane)
			s.nazwaKrainy(w.k.napis, w.k.kolor)
			s.blysk(BIEL, 0.35, 0.16)
			dzwiek(s, if nr == 1 then "ryk_straznika" else "krytyk", if nr == 1 then 1 else 0.7, 0.86 + nr * 0.05, nr > 1)
			s.wstrzas(0.18, 0.3)
		end
		local w = p.lista[nr]
		w.klipy:krok(dt)
		w.klipy:zastosuj()
	end,
	kamera = function(s, t)
		local p = s.straznicy
		local na = s.dlugosc / #p.lista
		local nr = math.clamp(math.floor(t / na) + 1, 1, #p.lista)
		local w = p.lista[nr]
		local u = (t - (nr - 1) * na) / na
		local k = w.k
		local wiel = math.max(w.h, w.szer * 0.8)
		local odl = wiel * (k.odl or 1.5) * (1.16 - 0.2 * wyhamuj(u))
		local bok = math.rad((k.bok or 16) * (if nr % 2 == 0 then -1 else 1) * (1 - 0.35 * u))
		local sr = Vector3.new(w.srodek.X, 0, w.srodek.Z)
		local oko = sr + Vector3.new(math.sin(bok) * odl, w.h * (k.wys or 0.26), math.cos(bok) * odl)
		local cel = sr + Vector3.new(0, w.h * (k.cel or 0.52), 0)
		return CFrame.lookAt((w.sc * CFrame.new(oko)).Position, (w.sc * CFrame.new(cel)).Position), 52 + 10 * (1 - wyhamuj(u * 2.2))
	end,
	koniec = function(s)
		for _, w in s.straznicy.lista do
			w.model:Destroy()
		end
		s.nazwaKrainy(nil)
	end,
}

U.walka = {
	przygotuj = function(s)
		local sc = cfAreny(s, "Las", "las")
		local kot = mojKot(s, "KotFilmWalka")
		if not kot then
			error("brak kota gracza")
		end
		local p = { sc = sc, kot = kot }
		s.walka = p
		p.slime = potwor(s, "lesny_slime", sc * CFrame.new(2.1, 0, 0) * CFrame.Angles(0, math.rad(90 + F.DO_KAMERY), 0)) -- przodem do kota (−X) i trochę do kamery
		if not p.slime then
			error("brak slime'a")
		end
		local cf, roz = p.slime.model:GetBoundingBox()
		p.slimeH = roz.Y
		p.slimeSrodek = cf.Position
		p.klasa = tostring(gracz:GetAttribute("Class") or "Warrior")
		bronWLapie(kot)
		kot.ustaw(sc * CFrame.new(-6, 0, 0) * CFrame.Angles(0, math.rad(-90 - F.DO_KAMERY), 0))
	end,
	start = function(s)
		nastrojAreny(s, "las")
		local p = s.walka
		p.kot.graj("bieg", 0, 1.3, true)
		p.slime.klipy:graj("idle", { petla = true, przejscie = 0 })
	end,
	krok = function(s, t, dt)
		local p = s.walka
		-- dobieg i cios (trafienie 0,62 s), drugi cios mocny (1,35 s) rozbija slime'a
		local x = -6 + (6 - 1.75) * wyhamuj(odc(t, 0, 0.42))
		local y = math.sin(odc(t, 0.95, 1.38) * math.pi) * 1.9
		p.kot.ustaw(p.sc * CFrame.new(x, y, 0) * CFrame.Angles(0, math.rad(-90 - F.DO_KAMERY), 0))
		if t >= 0.32 and not p.c1 then
			p.c1 = true
			p.kot.graj("atak", 0.08, 1)
		end
		if t >= 1.05 and not p.c2 then
			p.c2 = true
			p.kot.graj("atak", 0.06, 1)
		end
		local function trafienie(nr: number)
			local poz = p.slimeSrodek
			wybuch(s, poz, if nr == 2 then 60 else 24, ColorSequence.new(Color3.fromRGB(224, 255, 170), Color3.fromRGB(96, 214, 70)), if nr == 2 then 1.5 else 0.9, if nr == 2 then 26 else 16, 0.35)
			fala(s, poz, if nr == 2 then ZLOTO else BIEL, if nr == 2 then 12 else 6, 0.35)
			s.liczba(poz + UP * (p.slimeH * 0.5 + 0.4), if nr == 2 then "CRIT!" else "POW!", if nr == 2 then ZLOTO else BIEL, if nr == 2 then 1.5 else 1)
			dzwiek(s, if nr == 2 then "krytyk" else "cios", 1, 1, true)
			s.wstrzas(if nr == 2 then 0.5 else 0.25, 0.3)
		end
		if t >= 0.62 and not p.t1 then
			p.t1 = true
			trafienie(1)
			p.slime.klipy:graj("trafienie", { przejscie = 0.04 })
		end
		if t >= 1.35 and not p.t2 then
			p.t2 = true
			trafienie(2)
			dzwiek(s, "galareta", 1, 1, true)
			s.blysk(BIEL, 0.3, 0.15)
			s.schowaj(p.slime.model)
		end
		if t >= 1.72 and not p.radosc then
			p.radosc = true
			p.kot.graj("wiwat", 0.12, 1.1)
		end
		p.slime.klipy:krok(dt)
		p.slime.klipy:zastosuj()
	end,
	kamera = function(s, t)
		local p = s.walka
		local e = gladko(t / s.dlugosc)
		local oko = Vector3.new(0.9 - 1.3 * e, 2.5, 9.4 - 1.6 * e)
		local cel = Vector3.new(0.2 - 1.2 * gladko(odc(t, 1.5, 2.2)), 1.9, 0)
		return CFrame.lookAt((p.sc * CFrame.new(oko)).Position, (p.sc * CFrame.new(cel)).Position), 52
	end,
	koniec = function(s)
		s.walka.kot.model:Destroy()
		s.walka.slime.model:Destroy()
		s.pokazWszystko()
		nastrojAreny(s, nil)
	end,
}

-- broń na wynik kucia: legenda klasy gracza z katalogu broni
local function bronPokazowa(): Model?
	local folder = RS:FindFirstChild("BronieKlas")
	if not folder then
		return nil
	end
	local klasa = tostring(gracz:GetAttribute("Class") or "Warrior")
	local id = F.BRONIE_POKAZU and F.BRONIE_POKAZU[klasa]
	local a = id and folder:FindFirstChild(id)
	if not a then
		for _, x in folder:GetChildren() do
			if x:GetAttribute("Rzadkosc") == "legendary" then
				a = x
				break
			end
		end
	end
	if not a then
		return nil
	end
	local m = Instance.new("Model")
	m.Name = "BronFilmu"
	local glowna: BasePart? = nil
	for _, d in a:GetDescendants() do
		if d:IsA("BasePart") and d.Transparency < 1 then
			local k = d:Clone()
			for _, j in k:GetDescendants() do
				if j:IsA("JointInstance") or j:IsA("WeldConstraint") or j:IsA("BaseScript") then
					j:Destroy()
				end
			end
			k.Anchored, k.CanCollide, k.CanQuery, k.CanTouch = true, false, false, false
			k.Parent = m
			if not glowna or d.Name == "Handle" then
				glowna = k
			end
		end
	end
	if not glowna then
		m:Destroy()
		return nil
	end
	m.PrimaryPart = glowna
	m.WorldPivot = m:GetBoundingBox()
	m.PrimaryPart = nil
	m.WorldPivot = m:GetBoundingBox()
	return m
end

U.kucie = {
	przygotuj = function(s)
		local K = s.m.Kowal
		local poz = K and K.aktor and K.aktor()
		if not poz then
			error("brak kowala")
		end
		local p = { K = K, scena = { czas = 1.35, t0 = 0, cel = poz + Vector3.new(0, 3, 0), folder = Instance.new("Folder") } }
		p.scena.folder.Name = "KucieFilm"
		p.bron = bronPokazowa()
		if p.bron then
			local _, roz = p.bron:GetBoundingBox()
			p.bronSkala = 3.1 / math.max(roz.X, roz.Y, roz.Z)
			p.bron:ScaleTo(p.bronSkala)
		end
		s.kucie = p
	end,
	start = function(s)
		local p = s.kucie
		p.scena.folder.Parent = s.folder
		p.scena.t0 = os.clock()
		if not p.K.start(p.scena, { kolory = {} }) then
			error("scenka kowala nie ruszyła")
		end
		local k = p.scena.k
		p.T = k.trafienie
		p.przod = k.korzenCF
	end,
	krok = function(s, t, dt)
		local p = s.kucie
		p.K.krok(p.scena, t, dt)
		if (p.scena.wstrzas or 0) > 0 then
			s.wstrzas(p.scena.wstrzas * 0.9, 0.18)
			p.scena.wstrzas = 0
		end
		if t >= p.scena.czas and not p.wynik then
			p.wynik = t
			p.K.wynik(p.scena, ZLOTO, true)
			s.blysk(Color3.fromRGB(255, 244, 200), 0.6, 0.25)
			dzwiek(s, "awans", 0.9)
			wybuch(s, p.T + UP * 0.8, 50, ColorSequence.new(BIEL, ZLOTO), 0.8, 16)
			if p.bron then
				p.bron.Parent = s.folder
			end
		end
		if p.wynik and p.bron then
			local w = t - p.wynik
			local sk = math.max(0.05, sprezyna(w / 0.4))
			-- wyskakuje z kowadła w bok i ku widzowi: kowal patrzy na nią, a nie chowa się za nią
			local kam = workspace.CurrentCamera.CFrame
			local lot = wyhamuj(w / 0.45)
			local poz = p.T + UP * (0.7 + 1.35 * lot) + kam.RightVector * 2.15 * lot - kam.LookVector * 0.9 * lot
			p.bron:ScaleTo(p.bronSkala * sk)
			p.bron:PivotTo(CFrame.new(poz) * (workspace.CurrentCamera.CFrame - workspace.CurrentCamera.CFrame.Position)
				* CFrame.Angles(0, w * 2.6 - 0.5, 0) * CFrame.Angles(0, 0, math.rad(-32)))
		end
	end,
	kamera = function(s, t)
		local p = s.kucie
		-- przód kowala = −Z korzenia; kamera z przodu i z boku, patrzy na kowadło
		local e = gladko(t / s.dlugosc)
		local r = p.przod - p.przod.Position
		local oko = p.T + r * Vector3.new(2.6 - 1.6 * e, 1.9 - 0.3 * e, -5.6 + 0.9 * e)
		local po = gladko(odc(t, 1.3, 1.9))
		local cel = p.T + Vector3.new(0, 0.75 + 0.6 * po, 0) + r * Vector3.new(-0.7 * po, 0, 0)
		return CFrame.lookAt(oko, cel), 52
	end,
	koniec = function(s)
		local p = s.kucie
		p.K.sprzataj(p.scena)
		p.scena.folder:Destroy()
		if p.bron then
			p.bron:Destroy()
		end
	end,
}

U.jajko = {
	przygotuj = function(s)
		local p = {}
		s.jajko = p
		-- jajko: kopia prawdziwego jajka z gry
		local wzor = F.WZOR_JAJKA and F.WZOR_JAJKA() or znajdz(workspace, "JajkoKorowePodglad", "Jajko korowe")
		if not wzor then
			error("brak jajka")
		end
		-- wyklucie na placu miasta: ostatnie ujęcie jest obok, więc światło miasta jest już policzone (po skoku z areny
		-- siatka światła dochodzi prawie sekundę i obraz jest szary); prawdziwe jajko stoi w skrzyni, w pasie Lasu,
		-- którego telefon na starcie może jeszcze nie mieć
		local R = ramkaKrola(s)
		if not R then
			error("brak króla przy bramie")
		end
		local gr = grunt((R * CFrame.new(F.JAJKO_MIEJSCE)).Position, { s.folder, gracz.Character })
		p.sc = CFrame.new(gr) * CFrame.Angles(0, math.rad(s.opcje.katJajka or F.JAJKO_KAT), 0)
		local m = wzor:Clone()
		bezFizyki(m)
		for _, d in m:GetDescendants() do
			if d:IsA("BasePart") then
				d.Anchored = true
				d.LocalTransparencyModifier = 0
			elseif d:IsA("BillboardGui") or d:IsA("SurfaceGui") then
				d:Destroy()
			end
		end
		for _, d in m:GetDescendants() do -- niewidoczne bryły (słup światła, rdzeń) psują środek i wysokość
			if d:IsA("BasePart") and d.Transparency >= 1 then
				d:Destroy()
			end
		end
		m.PrimaryPart = nil
		local _, roz = m:GetBoundingBox()
		m:ScaleTo(m:GetScale() * 4.3 / roz.Y)
		m.WorldPivot = m:GetBoundingBox()
		local _, r2 = m:GetBoundingBox()
		p.h = r2.Y
		m.Parent = s.folder
		p.jajko = m
		local rig = s.m.RigPetow
		local mr = znajdz(workspace, "PetyProba", "Moduly", "Rigi", "Rig_" .. (F.PET or "jelonek_gaju"))
			or znajdz(workspace, "PetyProba", "Moduly", "Rig_" .. (F.PET or "jelonek_gaju"))
		local ok, dane = pcall(require, mr)
		if not ok then
			error("brak peta " .. tostring(F.PET))
		end
		local model, u = rig.zbuduj(dane, F.PET_SKALA or 1.35, "PetFilm")
		p.pet, p.petU = model, u
		rig.ustaw(u, p.sc * CFrame.new(0, -40, 0))
		model.Parent = s.folder
		p.jajko:PivotTo(p.sc * CFrame.new(0, p.h / 2, 0))
	end,
	start = function(s)
		local p = s.jajko
		local zywy = s.m.Kot.kotGracza() -- kot gracza stoi na tym samym placu
		if zywy then
			s.schowaj(zywy)
		end
		p.klipy = {}
		for n in p.petU.dane.klipy do
			p.klipy[n] = true
		end
		s.m.RigPetow.graj(p.petU, if p.klipy.spoczynek then "spoczynek" else next(p.klipy))
	end,
	krok = function(s, t, dt)
		local p = s.jajko
		local PEK = 1.0
		if t < PEK then
			-- trzęsie się coraz mocniej, podskakuje
			local sila = 0.25 + 0.75 * (t / PEK)
			local kat = math.sin(t * 34) * math.rad(11) * sila
			local y = math.abs(math.sin(t * 9)) * 0.35 * sila
			p.jajko:PivotTo(p.sc * CFrame.new(0, y, 0) * CFrame.Angles(0, 0, kat) * CFrame.new(0, p.h / 2, 0) * CFrame.Angles(0, t * 0.6, 0))
			if t >= (p.nastStuk or 0.12) then
				p.nastStuk = t + 0.24
				dzwiek(s, "blok", 0.45, 1.5 + t * 0.5, true)
			end
		elseif not p.pekl then
			p.pekl = true
			s.schowaj(p.jajko)
			local srodek = (p.sc * CFrame.new(0, p.h / 2, 0)).Position
			s.blysk(BIEL, 0.75, 0.3)
			wybuch(s, srodek, 70, ColorSequence.new(ZLOTO, ROZ), 1.3, 24)
			fala(s, srodek, ZLOTO, 15, 0.45)
			dzwiek(s, "zwyciestwo", 0.9)
			s.wstrzas(0.45, 0.35)
			-- skorupki: kilka kolorowych odłamków
			p.skorupki = {}
			for i = 1, 12 do
				local k = Instance.new("WedgePart")
				k.Size = Vector3.new(0.22, 0.7 + (i % 3) * 0.22, 0.6)
				k.Color = if i % 2 == 0 then Color3.fromRGB(255, 240, 214) else Color3.fromRGB(196, 150, 104)
				k.Material = Enum.Material.SmoothPlastic
				k.Anchored, k.CanCollide, k.CanQuery, k.CanTouch, k.CastShadow = true, false, false, false, false
				k.Parent = s.folder
				local kat = i / 12 * math.pi * 2
				p.skorupki[i] = { p = k, v = Vector3.new(math.cos(kat) * (5 + i % 4), 8 + (i % 5) * 1.3, math.sin(kat) * (5 + i % 3)), x0 = srodek, w = Vector3.new(i % 3 - 1, 2, i % 2) * 5 }
			end
		end
		if p.pekl then
			local w = t - PEK
			if not p.wykluty then
				p.wykluty = true
				s.m.RigPetow.graj(p.petU, if p.klipy.wyklucie then "wyklucie" else "radosc", 1, "radosc")
			end
			for _, k in p.skorupki do
				local poz = k.x0 + k.v * w + Vector3.new(0, -34, 0) * w * w / 2
				poz = Vector3.new(poz.X, math.max(poz.Y, p.sc.Y + 0.15), poz.Z)
				k.p.CFrame = CFrame.new(poz) * CFrame.Angles(k.w.X * w, k.w.Y * w, k.w.Z * w)
				k.p.Transparency = odc(w, 0.7, 1.1)
			end
			-- pet wyskakuje z jajka i ląduje przodem do kamery, potem podskakuje z radości
			local y = math.sin(odc(w, 0, 0.5) * math.pi) * 1.3 + math.abs(math.sin(odc(w, 0.62, 1.3) * math.pi * 2)) * 0.7
			local sk = sprezyna(w / 0.3)
			s.m.RigPetow.ustaw(p.petU, p.sc * CFrame.new(0, y, 0) * CFrame.Angles(0, math.pi - math.rad(360) * (1 - wyhamuj(w / 0.55)) + math.rad(-22), 0))
			p.petSk = sk
		end
		s.m.RigPetow.krok(p.petU, dt)
	end,
	kamera = function(s, t)
		local p = s.jajko
		local e = gladko(t / s.dlugosc)
		local oko = Vector3.new(-2.2 + 2.0 * e, 2.5, 9.4 - 1.5 * e)
		return CFrame.lookAt((p.sc * CFrame.new(oko)).Position, (p.sc * CFrame.new(0, 1.9, 0)).Position), 50
	end,
	koniec = function(s)
		local p = s.jajko
		p.jajko:Destroy()
		p.pet:Destroy()
		for _, k in p.skorupki or {} do
			k.p:Destroy()
		end
		s.pokazWszystko()
	end,
}

U.final = {
	przygotuj = function(s)
		s.final = {}
	end,
	start = function(s)
		local p = s.final
		local hrp = znajdz(gracz.Character, "HumanoidRootPart")
		if not hrp then
			error("brak postaci")
		end
		p.ruch = s.m.Kot.ruch(nil)
		local h = gracz.Character:FindFirstChildOfClass("Humanoid")
		p.stopy = hrp.CFrame * CFrame.new(0, -(h and h.HipHeight or 2) - hrp.Size.Y / 2, 0)
		p.glowa = (h and h.HipHeight or 2) + hrp.Size.Y / 2 + 1.5
		dzwiek(s, "awans", 1)
		s.konfetti(p.stopy)
	end,
	krok = function(s, t)
		local p = s.final
		if t > 0.25 and not p.gest then
			p.gest = true
			local g = p.ruch:graj("lapie", 0.15)
			if g then
				g.t = 0.45 -- od „mam go!”: łapa w górę
			end
		end
		if t > 1.5 and not p.gest2 then
			p.gest2 = true
			p.ruch:graj("machanie", 0.15)
		end
	end,
	kamera = function(s, t)
		local p = s.final
		-- zbliżenie z przodu z dołu, objazd o pół okręgu i miejsce kamery gry (za plecami, patrzy przed kota)
		local e = gladko(odc(t, 1.7, s.dlugosc))
		local kat = math.rad(180 + 24) * (1 - e) -- 180 = z przodu, 0 = za plecami
		local odl = (6.6 - 0.9 * wyhamuj(t / 1.7)) * (1 - e) + 12.5 * e
		local wys = 2.1 * (1 - e) + (p.glowa + 4.6) * e
		local oko = p.stopy * CFrame.Angles(0, kat, 0) * CFrame.new(0, wys, odl)
		local cel = p.stopy * CFrame.new(0, 2.6 * (1 - e) + p.glowa * e, 0)
		return CFrame.lookAt(oko.Position, cel.Position), 48 + (s.fov0 - 48) * e
	end,
	koniec = function(s)
		if s.final.ruch then
			s.final.ruch:oddaj()
		end
	end,
}

------------------------------------------------------------------ ekran: napis, nazwa krainy, błysk, liczby, SKIP
local function napisFilmu(s: any, tekst: string?)
	if s.napis then
		local st = s.napis
		s.napis = nil
		TweenService:Create(st.skala, TweenInfo.new(0.12), { Scale = 0.8 }):Play()
		TweenService:Create(st.l, TweenInfo.new(0.12), { TextTransparency = 1 }):Play()
		TweenService:Create(st.o, TweenInfo.new(0.12), { Transparency = 1 }):Play()
		task.delay(0.15, function()
			st.l:Destroy()
		end)
	end
	if not tekst then
		return
	end
	local l = Instance.new("TextLabel")
	l.Name = "NapisFilmu"
	l.BackgroundTransparency = 1
	l.AnchorPoint = Vector2.new(0.5, 1)
	l.Position = UDim2.fromScale(0.5, 1 - s.m.Kot.PASEK - 0.03)
	l.Size = UDim2.fromScale(0.8, 0.13)
	l.FontFace, l.Text, l.TextScaled = FONT, tekst, true
	l.TextColor3 = KREM
	l.ZIndex = 5
	local g = Instance.new("UITextSizeConstraint")
	g.MinTextSize, g.MaxTextSize = 20, 84
	g.Parent = l
	local o = Instance.new("UIStroke")
	o.Color, o.Thickness = TUSZ, 4
	o.LineJoinMode = Enum.LineJoinMode.Round
	o.Parent = l
	local sk = Instance.new("UIScale")
	sk.Scale = 0.4
	sk.Parent = l
	l.Parent = s.gui
	o.Thickness = math.clamp(s.gui.AbsoluteSize.Y * 0.0065, 2, 6)
	TweenService:Create(sk, TweenInfo.new(0.28, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	s.napis = { l = l, o = o, skala = sk }
end

local function zbudujEkran(s: any)
	local pg = gracz:WaitForChild("PlayerGui")
	s.kino = s.m.Kot.kino()
	local gui = Instance.new("ScreenGui")
	gui.Name = "BramaFilmWstepu" -- „Brama…”: schowajGui scenek bram go nie chowa
	gui.IgnoreGuiInset, gui.ResetOnSpawn, gui.DisplayOrder = true, false, 48
	gui.Parent = pg
	s.gui = gui
	local zasl = Instance.new("ScreenGui") -- błyski i zaciemnienia: cały ekran, także pod wcięciem
	zasl.Name = "BramaFilmZaslona"
	zasl.IgnoreGuiInset, zasl.ResetOnSpawn, zasl.DisplayOrder = true, false, 44
	pcall(function()
		zasl.ScreenInsets = Enum.ScreenInsets.None
	end)
	local f = Instance.new("Frame")
	f.Size, f.BorderSizePixel, f.BackgroundColor3 = UDim2.fromScale(1, 1), 0, Color3.new(0, 0, 0)
	f.BackgroundTransparency = 0
	f.Parent = zasl
	zasl.Parent = pg
	s.zaslona = zasl
	s.biel = f
	function s.blysk(kolor: Color3, moc: number, czas: number)
		f.BackgroundColor3 = kolor
		f.BackgroundTransparency = 1 - moc
		TweenService:Create(f, TweenInfo.new(czas, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { BackgroundTransparency = 1 }):Play()
	end
	local nk = Instance.new("TextLabel")
	nk.Name = "NazwaKrainy"
	nk.BackgroundTransparency = 1
	nk.AnchorPoint = Vector2.new(0, 0)
	nk.Position = UDim2.fromScale(0.05, s.m.Kot.PASEK + 0.035)
	nk.Size = UDim2.fromScale(0.5, 0.11)
	nk.TextXAlignment = Enum.TextXAlignment.Left
	nk.FontFace, nk.TextScaled, nk.Visible = FONT, true, false
	nk.ZIndex = 5
	nk.Rotation = -3
	local ng = Instance.new("UITextSizeConstraint")
	ng.MinTextSize, ng.MaxTextSize = 18, 70
	ng.Parent = nk
	local no = Instance.new("UIStroke")
	no.Color, no.Thickness, no.LineJoinMode = TUSZ, 4, Enum.LineJoinMode.Round
	no.Parent = nk
	local nsk = Instance.new("UIScale")
	nsk.Parent = nk
	nk.Parent = gui
	function s.nazwaKrainy(tekst: string?, kolor: Color3?)
		nk.Visible = tekst ~= nil
		if tekst then
			nk.Text = tekst
			nk.TextColor3 = kolor or BIEL
			nsk.Scale = 1.5
			TweenService:Create(nsk, TweenInfo.new(0.18, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Scale = 1 }):Play()
		end
	end
	function s.liczba(poz: Vector3, tekst: string, kolor: Color3, skala: number) -- napis trafienia w miejscu świata, na ekranie filmu
		local v = workspace.CurrentCamera:WorldToViewportPoint(poz)
		local l = Instance.new("TextLabel")
		l.Name = "Trafienie"
		l.BackgroundTransparency, l.AnchorPoint = 1, Vector2.new(0.5, 0.5)
		l.Size = UDim2.fromScale(0.3 * skala, 0.13 * skala)
		l.Position = UDim2.fromOffset(v.X, v.Y)
		l.FontFace, l.Text, l.TextScaled, l.TextColor3 = FONT, tekst, true, kolor
		l.Rotation, l.ZIndex = -6, 5
		local o = Instance.new("UIStroke")
		o.Color, o.Thickness, o.LineJoinMode = TUSZ, 4, Enum.LineJoinMode.Round
		o.Parent = l
		local sk = Instance.new("UIScale")
		sk.Scale = 0.3
		sk.Parent = l
		l.Parent = gui
		TweenService:Create(sk, TweenInfo.new(0.2, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
		TweenService:Create(l, TweenInfo.new(0.6, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Position = UDim2.new(0, v.X, -0.06, v.Y) }):Play()
		task.delay(0.6, function()
			l:Destroy()
		end)
	end
	function s.konfetti(stopy: CFrame)
		for i, kolor in { ZLOTO, ROZ, Color3.fromRGB(96, 200, 255) } do
			local p = czesc(s.folder, "Konfetti", Vector3.new(0.3, 0.3, 0.3), BIEL)
			p.Transparency = 1
			p.CFrame = stopy * CFrame.new((i - 2) * 2, 0.4, 0)
			local e = emiter(p, { kolor = kolor, predkosc = NumberRange.new(14, 24), rozrzut = Vector2.new(34, 34), sila = Vector3.new(0, -22, 0), opor = 1.5,
				zycie = NumberRange.new(0.9, 1.5), rozmiar = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.7), NumberSequenceKeypoint.new(1, 0.1) }) })
			e:Emit(s.m.Kot.ileCzastek(26))
		end
	end
	function s.wstrzas(sila: number, czas: number)
		s.drg = { sila = sila, t0 = os.clock(), czas = czas }
	end
end

local function przyciskSkip(s: any)
	if s.skip or s.opcje.bezPominiecia then
		return
	end
	local b = Instance.new("TextButton")
	b.Name = "Skip"
	b.AnchorPoint = Vector2.new(1, 0)
	b.Position = UDim2.new(1, -14, s.m.Kot.PASEK, 10)
	local w = math.max(44, math.floor(s.gui.AbsoluteSize.Y * 0.075))
	b.Size = UDim2.fromOffset(math.floor(w * 2.5), w)
	b.BackgroundColor3 = Color3.fromRGB(255, 205, 64)
	b.AutoButtonColor = true
	b.FontFace, b.Text, b.TextColor3 = FONT, "SKIP", TUSZ
	b.TextSize = math.floor(w * 0.52)
	b.ZIndex = 6
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0.5, 0)
	c.Parent = b
	local o = Instance.new("UIStroke")
	o.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	o.Color, o.Thickness = TUSZ, 3
	o.Parent = b
	b.Activated:Connect(F.pomin)
	b.Parent = s.gui
	s.skip = b
	CAS:BindActionAtPriority("FilmWstepuPomin", function(_, stan)
		if stan == Enum.UserInputState.Begin then
			F.pomin()
		end
		return Enum.ContextActionResult.Sink
	end, false, Enum.ContextActionPriority.High.Value + 200, Enum.KeyCode.Space, Enum.KeyCode.Return, Enum.KeyCode.ButtonB)
end

------------------------------------------------------------------ przebieg
local biezacy: any = nil

function F.pomin(): boolean
	if biezacy and not biezacy.pomin then
		biezacy.pomin = true
		return true
	end
	return false
end
function F.trwa(): boolean
	return biezacy ~= nil
end
function F.ruszaj(do_: number?) -- próby: następny postój zegara (nil = do końca)
	if biezacy then
		biezacy.opcje.stop = do_
	end
end
function F.czas(): number
	return if biezacy then biezacy.t else -1
end

function F.gotowy(): (boolean, string?)
	local m = moduly()
	for _, n in { "Kot", "RigNpc", "RigKrola", "DaneBramy", "KlipyKota", "Klipy", "RigPetow", "Kowal" } do
		if type(m[n]) ~= "table" or next(m[n]) == nil then
			return false, n
		end
	end
	if not m.Kot.kotGracza() then
		return false, "kot gracza"
	end
	return true, nil
end

function F.graj(opcje: any?): string
	if biezacy then
		return "blad"
	end
	local s: any = { opcje = opcje or {}, t = 0, pomin = false, schowane = {}, m = moduly(), braki = {} }
	biezacy = s
	local kam = workspace.CurrentCamera
	s.fov0 = kam.FieldOfView
	s.folder = Instance.new("Folder")
	s.folder.Name = "FilmWstepu"
	function s.brak(x: string)
		table.insert(s.braki, x)
		warn("[FilmWstepu] brak: " .. x)
	end
	function s.schowaj(m: Instance)
		for _, d in m:GetDescendants() do
			if d:IsA("BasePart") or d:IsA("Decal") then
				table.insert(s.schowane, { d, "LocalTransparencyModifier", (d :: any).LocalTransparencyModifier });
				(d :: any).LocalTransparencyModifier = 1
			elseif (d:IsA("BillboardGui") or d:IsA("SurfaceGui") or d:IsA("ParticleEmitter") or d:IsA("Beam") or d:IsA("Trail") or d:IsA("Highlight"))
				and (d :: any).Enabled then
				table.insert(s.schowane, { d, "Enabled", true });
				(d :: any).Enabled = false
			end
		end
	end
	function s.pokazWszystko()
		for _, w in s.schowane do
			if w[1].Parent then
				(w[1] :: any)[w[2]] = w[3]
			end
		end
		table.clear(s.schowane)
	end
	local wynik = "koniec"
	local gui = nil
	local otwarte: any = nil -- ujęcie, które trwa (do sprzątania przy pominięciu)
	local ok, blad = xpcall(function()
		if not s.m.Kot then
			error("brak modułu KotScenki")
		end
		zbudujEkran(s)
		gui = s.m.Kot.schowajGui()
		-- śnieg świąteczny leci za kamerą: z bliska płatki to wielkie białe kule na obrazie
		s.snieg = {}
		for _, d in (znajdz(workspace, "Swieta", "ChmuraSniegu") or s.folder):GetChildren() do
			if d:IsA("ParticleEmitter") and d.Enabled then
				table.insert(s.snieg, d)
				d.Enabled = false
				d:Clear()
			end
		end
		s.m.Kot.sterowanie(false)
		s.folder.Parent = workspace
		-- aktorzy powstają pod czarną zasłoną, po jednym ujęciu na klatkę (bez przycięcia w środku filmu)
		local plan = {}
		for _, u in F.PLAN do
			if not s.opcje.tylko or s.opcje.tylko[u.id] then
				s.dlugosc = u.s
				local calosc = s.folder
				s.folder = Instance.new("Folder")
				s.folder.Name = u.id
				s.folder.Parent = calosc
				local okU, bl = pcall(U[u.id].przygotuj, s)
				-- aktorzy ujęć czekają wysoko nad planem (kilka scen dzieli tę samą arenę), na plan wracają przed startem
				local wGorze = {}
				for _, m in s.folder:GetChildren() do
					if m:IsA("Model") then
						table.insert(wGorze, { m, m:GetPivot() })
						m:PivotTo(m:GetPivot() + UP * 900)
					end
				end
				s.wGorze = s.wGorze or {}
				s.wGorze[u.id] = wGorze
				s.folder = calosc
				if okU then
					table.insert(plan, u)
				else
					s.brak(u.id .. " (" .. tostring(bl) .. ")")
				end
				RunService.Heartbeat:Wait()
			end
		end
		if #plan == 0 then
			error("żadne ujęcie nie jest gotowe")
		end
		kam.CameraType = Enum.CameraType.Scriptable
		local pocz = 0
		for nr, u in plan do
			local uj = U[u.id]
			s.dlugosc = u.s
			s.ujecie = u.id
			otwarte = uj
			for _, w in s.wGorze[u.id] or {} do
				w[1]:PivotTo(w[2])
			end
			uj.start(s)
			local t = 0
			local napisany = false
			if nr == 1 then
				s.blysk(Color3.new(0, 0, 0), 1, 0.35)
			elseif u.id == "kucie" then -- po skoku z areny światło kuźni dochodzi ok. sekundy: przykrywa je żar
				s.blysk(Color3.fromRGB(255, 158, 64), 0.72, 1.1)
			elseif u.id ~= "straznicy" then
				s.blysk(BIEL, 0.55, 0.22)
			end
			local pierwsza = true
			while t < u.s do
				if s.pomin then
					error("FilmPominiety", 0)
				end
				-- pierwsza klatka ujęcia bez czekania: inaczej mignęłaby stara kamera z pustym już planem
				local d = if pierwsza then 0 else RunService.RenderStepped:Wait()
				pierwsza = false
				d = math.min(d, 0.1) * (s.opcje.tempo or 1)
				if s.opcje.stop and s.t + d > s.opcje.stop then
					d = math.max(0, s.opcje.stop - s.t)
				end
				t += d
				s.t = pocz + t
				uj.krok(s, t, d)
				local cf, fov = uj.kamera(s, math.min(t, u.s))
				-- lekki oddech kamery i drganie po uderzeniu
				local oc = os.clock()
				local drz = CFrame.Angles(math.noise(oc * 0.55, 1) * 0.008, math.noise(oc * 0.5, 7) * 0.008, 0)
				if s.drg then
					local w = 1 - (oc - s.drg.t0) / s.drg.czas
					if w > 0 then
						local m = s.drg.sila * w * w
						drz *= CFrame.new(math.noise(oc * 28, 3) * m, math.noise(oc * 28, 11) * m, 0)
					else
						s.drg = nil
					end
				end
				if u.id == "final" then -- ostatnia klatka ma trafić dokładnie w kamerę gry
					drz = CFrame.identity:Lerp(drz, 1 - gladko(t / u.s))
				end
				kam.CFrame = cf * drz
				kam.Focus = cf * CFrame.new(0, 0, -10)
				kam.FieldOfView = s.m.Kot.katUjecia(fov, s.kino)
				if not napisany and t >= (u.napisOd or 0) then
					napisany = true
					napisFilmu(s, u.napis)
				end
				if s.t >= F.SKIP_OD then
					przyciskSkip(s)
				end
			end
			pocz += u.s
			napisFilmu(s, nil)
			uj.koniec(s)
			otwarte = nil
		end
	end, function(e)
		if e == "FilmPominiety" then
			return e
		end
		return debug.traceback(tostring(e))
	end)
	if not ok then
		if blad == "FilmPominiety" then
			wynik = "pominiety"
		else
			wynik = "blad"
			warn("[FilmWstepu] " .. tostring(blad))
		end
	end
	-- sprzątanie: każde osobno, żeby błąd jednego nie zostawił gracza bez kamery
	local function bezpiecznie(f: () -> ())
		local o, e = pcall(f)
		if not o then
			warn("[FilmWstepu] sprzątanie: " .. tostring(e))
		end
	end
	bezpiecznie(function()
		CAS:UnbindAction("FilmWstepuPomin")
	end)
	if otwarte then
		if s.biel then
			s.blysk(Color3.new(0, 0, 0), 1, 0.4)
		end
		bezpiecznie(function()
			otwarte.koniec(s)
		end)
	end
	bezpiecznie(s.pokazWszystko)
	bezpiecznie(function()
		for _, d in s.snieg or {} do
			d.Enabled = true
		end
	end)
	bezpiecznie(function()
		nastrojAreny(s, nil)
	end)
	bezpiecznie(function()
		if s.final and s.final.ruch then
			s.final.ruch:oddaj()
		end
	end)
	bezpiecznie(function()
		kam.FieldOfView = s.fov0
		kam.CameraType = Enum.CameraType.Custom
		local h = gracz.Character and gracz.Character:FindFirstChildOfClass("Humanoid")
		if h then
			kam.CameraSubject = h
		end
	end)
	bezpiecznie(function()
		if s.m.Kot then
			s.m.Kot.sterowanie(true)
			s.m.Kot.pokazGui(gui)
			s.m.Kot.kinoKoniec(s.kino)
		end
	end)
	task.delay(0.5, function()
		for _, x in { s.gui, s.zaslona, s.folder } do
			if x then
				x:Destroy()
			end
		end
	end)
	biezacy = nil
	F.ostatnie = { wynik = wynik, braki = s.braki, blad = if ok then nil else blad }
	return wynik
end

return F
