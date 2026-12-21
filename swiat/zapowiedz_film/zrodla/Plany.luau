--!strict
-- Plany: dekoracje planów zdjęciowych zapowiedzi, budowane w trybie Edit w osobnym miejscu filmowym
-- (Workspace/FilmZapowiedz/Plany). Tło to klocki gry: jasne miasteczko (MiasteczkoJasnePodglad) i jasny las
-- (LasPasJasnyPodglad); tu dochodzi wszystko, czego w grze nie ma albo co gra pokazuje inaczej:
--   A — Brama Leśna zamknięta: własne wrota na zawiasach, dwa łańcuchy na krzyż, wielka kłódka (siatki gry);
--       tron króla, kowadło kowala, pulpit maga z księgą;
--   B/C — leśna polana: gniazdo jajka;
--   D — druga, zamknięta brama za Strażnikiem Gaju.
-- Wszystkie miejsca i rozmiary są w tablicy P (czytają ją też ujęcia). Plany.zbuduj() odbudowuje dekoracje od zera.
local RS = game:GetService("ReplicatedStorage")
local Lighting = game:GetService("Lighting")

local Plany = {}

local P = {
	ziemiaMiasta = 400,
	-- mur bramy gry był pełny (lico x ≈ 64,2; „otwór” to jasny panel). Wersja 2 filmu: w murze jest prawdziwy
	-- otwór 10,4 × 7,4 (Plany.zbuduj chowa mur gry i stawia własny z filarami), wrota stoją we wnęce 0,4 studa
	-- za licem i otwierają się do środka, ku Lasowi — jak w scence bramy gry. `x` = płaszczyzna wrót.
	brama = { x = 64.6, lico = 64.2, tyl = 67.2, z = 4800, szer = 10.3, otwor = 10.4, polMuru = 6.8, gora = 412.6,
		lukY = 407.4, szczyt = 416.0 },
	kot1 = Vector3.new(57.5, 400, 4800),
	-- wierzch bruku placu leży 0,33 nad trawą (płyty przy bramie 0,22–0,27, droga za bramą 0,16): tron, kowadło
	-- i pulpit stoją na bruku, a postacie stają na prawdziwej powierzchni (Ujecia.grunt), nie na poziomie 400
	bruk = 400.33,
	tron = Vector3.new(55.0, 400.33, 4789.6),
	kowadlo = Vector3.new(54.5, 400.33, 4810.6),
	pulpit = Vector3.new(50.0, 400.33, 4787.2),
	-- pulpit: środek blatu nad brukiem — dobrany do stojącego maga (twarz leży na księdze, nie w blacie)
	pulpitWys = 2.44,
	-- las (trawa 0; wierzch ścieżki, na której stoją aktorzy: 0,30–0,31)
	walka = Vector3.new(1131, 0.31, -2000),
	gniazdo = Vector3.new(1119.5, 0.31, -2000),
	straznik = Vector3.new(1261, 0.31, -2000),
	brama2 = { x = 1271, z = -2000, szer = 10.4, wys = 12 },
}
Plany.P = P

local function blok(rodzic: Instance, nazwa: string, rozmiar: Vector3, cf: CFrame, kolor: string, mat: Enum.Material?,
	ksztalt: Enum.PartType?): Part
	local p = Instance.new("Part")
	p.Name = nazwa
	p.Anchored = true
	p.CanCollide = false
	p.CanTouch = false
	p.CanQuery = true
	p.Size = rozmiar
	p.CFrame = cf
	p.Color = Color3.fromHex(kolor)
	p.Material = mat or Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	if ksztalt then
		p.Shape = ksztalt
	end
	p.Parent = rodzic
	return p
end
Plany.blok = blok

local function folder(rodzic: Instance, nazwa: string): Folder
	local f = Instance.new("Folder")
	f.Name = nazwa
	f.Parent = rodzic
	return f
end

local function siatka(nazwa: string): MeshPart
	local m = RS.FilmRekwizyty[nazwa]
	local mp = m:FindFirstChildWhichIsA("MeshPart", true) :: MeshPart
	local k = mp:Clone()
	k.Anchored = true
	k.CanCollide = false
	k.CanTouch = false
	-- SurfaceAppearance kłódki i ogniwa nie rysuje się w pliku filmowym (wychodziły całe szare) — kolor z mapy
	-- koloru idzie do TextureID siatki, wtedy widać żołądź ze złotą czapką i dziurką oraz mech na ogniwach, jak w grze
	local sa = k:FindFirstChildOfClass("SurfaceAppearance")
	if sa then
		if k.TextureID == "" then
			k.TextureID = sa.ColorMap
		end
		k.Color = Color3.new(1, 1, 1)
		sa:Destroy()
	end
	return k
end
Plany.siatka = siatka

-- Skrzydło wrót: deski pionowe, kontur, dwie okute listwy. Model z PrimaryPart = zawias (oś pionowa).
local function skrzydlo(rodzic: Instance, nazwa: string, zawias: CFrame, szer: number, wys: number, kierunek: number)
	local m = Instance.new("Model")
	m.Name = nazwa
	local z = blok(m, "Zawias", Vector3.new(0.2, wys, 0.2), zawias, "6F789C")
	z.Transparency = 1
	m.PrimaryPart = z
	-- lokalnie: oś Z skrzydła biegnie od zawiasu w stronę środka bramy (kierunek = +1 albo −1)
	local function w(dz: number, dy: number, dx: number): CFrame
		return zawias * CFrame.new(dx, dy, dz * kierunek)
	end
	blok(m, "Kontur", Vector3.new(0.5, wys, szer), w(szer / 2, 0, 0), "6B4220")
	blok(m, "Wrota", Vector3.new(0.62, wys - 0.36, szer - 0.36), w(szer / 2, 0, 0), "C27F2C")
	local desek = 5
	for i = 1, desek - 1 do
		blok(m, "Deska", Vector3.new(0.66, wys - 0.5, 0.09), w(szer * i / desek, 0, 0), "976322")
	end
	for _, dy in { -wys * 0.32, wys * 0.12, wys * 0.38 } do
		blok(m, "Okucie", Vector3.new(0.7, 0.42, szer - 0.2), w(szer / 2, dy, 0), "6F789C", Enum.Material.Metal)
		for _, dz in { 0.5, szer - 0.6 } do
			blok(m, "Nit", Vector3.new(0.78, 0.22, 0.22), w(dz, dy, 0), "4A4E5A", Enum.Material.Metal)
		end
	end
	m.Parent = rodzic
	return m
end

-- Łańcuch z ogniw gry od punktu a do b (ogniwa na przemian obrócone o 90°). Zwraca model.
local function lancuch(rodzic: Instance, nazwa: string, a: Vector3, b: Vector3, skala: number)
	local m = Instance.new("Model")
	m.Name = nazwa
	local wzor = siatka("ogniwo")
	local krok = wzor.Size.Y * skala * 0.72
	local dl = (b - a).Magnitude
	local n = math.max(2, math.floor(dl / krok))
	local os = CFrame.lookAt(a, b)
	for i = 0, n do
		local o = wzor:Clone()
		o.Size = wzor.Size * skala
		local poz = a:Lerp(b, i / n)
		-- długa oś ogniwa (Y siatki) wzdłuż łańcucha; co drugie obrócone wokół tej osi
		o.CFrame = CFrame.new(poz) * (os - os.Position) * CFrame.Angles(math.rad(90), 0, 0)
			* CFrame.Angles(0, if i % 2 == 0 then 0 else math.rad(90), 0)
		o.Name = "Ogniwo"
		o.Parent = m
	end
	m.Parent = rodzic
	return m
end
Plany.lancuch = lancuch

-- Zamknięta brama: skrzydła + łańcuchy na krzyż + kłódka. `cf` = środek bramy na ziemi, oś −Z = strona widza
-- (plac), +Z = za bramą. Zwraca folder z nazwanymi częściami (ujęcia je animują).
local function zamknietaBrama(rodzic: Instance, nazwa: string, cf: CFrame, szer: number, wys: number, skalaKlodki: number,
	gora: number?, przodL: number?, polLancucha: number?, dolL: number?)
	local f = folder(rodzic, nazwa)
	local pol = szer / 2
	local polL = polLancucha or (pol - 0.5)
	-- w układzie cf: X = w poprzek bramy, Y w górę, Z w głąb; skrzydła stoją w płaszczyźnie X-Y
	local obrot = CFrame.Angles(0, math.rad(90), 0) -- skrzydło ma oś Z wzdłuż szerokości bramy
	skrzydlo(f, "SkrzydloL", cf * CFrame.new(-pol, wys / 2, 0) * obrot, pol, wys, 1)
	skrzydlo(f, "SkrzydloP", cf * CFrame.new(pol, wys / 2, 0) * obrot, pol, wys, -1)
	local przod = przodL or -0.55
	local g = gora or math.min(wys - 2.2, 10.2)
	local dol = dolL or 0.6
	local yKrzyz = (g + dol) / 2
	lancuch(f, "LancuchA", (cf * CFrame.new(-polL, g, przod)).Position, (cf * CFrame.new(polL, dol, przod)).Position, 1.8)
	lancuch(f, "LancuchB", (cf * CFrame.new(polL, g, przod)).Position, (cf * CFrame.new(-polL, dol, przod)).Position, 1.8)
	local k = siatka("klodka")
	k.Size = k.Size * skalaKlodki
	k.Name = "Klodka"
	-- przód kłódki (dziurka, lokalnie −Z) ku widzowi; punkt dziurki z danych modelu gry (klucze_bram_zasoby.json)
	k.CFrame = cf * CFrame.new(0, yKrzyz - k.Size.Y / 2 + 0.3, przod - 0.35)
	local dz = Instance.new("Attachment")
	dz.Name = "Dziurka"
	dz.Position = Vector3.new(0, -0.305, -0.5) * skalaKlodki
	dz.Parent = k
	k.Parent = f
	return f
end
Plany.zamknietaBrama = zamknietaBrama

local function swiatlo()
	Lighting.ClockTime = 17.3
	Lighting.GeographicLatitude = 23
	Lighting.Brightness = 2.6
	Lighting.EnvironmentDiffuseScale = 0.55
	Lighting.EnvironmentSpecularScale = 0.4
	Lighting.Ambient = Color3.fromRGB(70, 62, 78)
	Lighting.OutdoorAmbient = Color3.fromRGB(150, 128, 150)
	Lighting.ColorShift_Top = Color3.fromRGB(255, 196, 140)
	Lighting.ColorShift_Bottom = Color3.fromRGB(70, 60, 110)
	Lighting.ShadowSoftness = 0.25
	Lighting.GlobalShadows = true
	local function efekt(klasa: string, nazwa: string): Instance
		local e = Lighting:FindFirstChild(nazwa) or Instance.new(klasa)
		e.Name = nazwa
		e.Parent = Lighting
		return e
	end
	local a = efekt("Atmosphere", "FilmAtmosfera") :: Atmosphere
	a.Density = 0.2
	a.Offset = 0.05
	a.Color = Color3.fromRGB(255, 214, 180)
	a.Decay = Color3.fromRGB(140, 110, 150)
	a.Glare = 0
	a.Haze = 0.4
	local b = efekt("BloomEffect", "FilmBloom") :: BloomEffect
	b.Intensity = 0.3
	b.Size = 20
	b.Threshold = 2.2
	local c = efekt("ColorCorrectionEffect", "FilmKolor") :: ColorCorrectionEffect
	c.Saturation = 0.08
	c.Contrast = 0.06
	c.Brightness = 0.02
	c.TintColor = Color3.fromRGB(255, 244, 236)
	local s = efekt("SunRaysEffect", "FilmPromienie") :: SunRaysEffect
	s.Intensity = 0
	s.Spread = 0.6
	return Lighting:GetSunDirection()
end
Plany.swiatlo = swiatlo

-- wysokość stawów postaci w spoczynku (nad ziemią): biodro i kolano — do wysokości siedzisk
local function wysokoscStawu(model: Model, czesc: string): number
	local _, rozmiar = model:GetBoundingBox()
	local cf = model:GetBoundingBox()
	local dol = cf.Position.Y - rozmiar.Y / 2
	for _, d in model:GetDescendants() do
		if d:IsA("Motor6D") and d.Part1 and d.Part1.Name == czesc then
			return (d.Part0.CFrame * d.C0).Position.Y - dol
		end
	end
	return 0
end
Plany.wysokoscStawu = wysokoscStawu

function Plany.zbuduj(): string
	local w = workspace:FindFirstChild("FilmZapowiedz") or Instance.new("Folder")
	w.Name = "FilmZapowiedz"
	w:SetAttribute("Wygenerowane", true)
	w.Parent = workspace
	local stare = w:FindFirstChild("Plany")
	if stare then
		stare:Destroy()
	end
	for _, n in { "Proba", "Podglad" } do
		local x = w:FindFirstChild(n)
		if x then
			x:Destroy()
		end
	end
	local plany = folder(w, "Plany")
	-- 1. Brama Leśna gry: chowamy otwarte wrota i ciemny prześwit (do ServerStorage, nic nie ginie)
	local schowek = game.ServerStorage:FindFirstChild("FilmSchowane") or folder(game.ServerStorage, "FilmSchowane")
	local miasto = workspace:FindFirstChild("MiasteczkoJasnePodglad")
	local schowane = 0
	if miasto then
		for _, d in miasto:GetDescendants() do
			if d:IsA("BasePart") then
				local p = d.Position
				local n = d.Name
				local B0 = P.brama
				local wOtworze = p.X > 63.2 and p.X < 69.8 and math.abs(p.Z - B0.z) < B0.otwor / 2 - 0.05
					and p.Y > P.ziemiaMiasta + 0.35 and p.Y < B0.lukY - 0.1
				if
					p.X > 60 and p.X < 70 and p.Z > 4790 and p.Z < 4810
					and (string.sub(n, 1, 5) == "Wrota" or string.find(n, "Prze", 1, true) == 1 or n == "Mur bramy"
						or string.find(n, "Łuk bramy", 1, true) == 1 or wOtworze)
				then
					d.Parent = schowek
					schowane += 1
				end
			end
		end
	end
	local B = P.brama
	local A = folder(plany, "A")
	-- brama: środek na ziemi, oś −Z w stronę placu (−X świata)
	local cfBramy = CFrame.lookAt(Vector3.new(B.x, P.ziemiaMiasta, B.z), Vector3.new(B.x + 10, P.ziemiaMiasta, B.z))
		* CFrame.Angles(0, math.rad(180), 0)
	local wysWrot = B.lukY - P.ziemiaMiasta -- do linii wezgłowia łuku (7,4)
	-- mur z prawdziwym otworem (w miejscu muru gry): dwa filary i nadmurze, kolory klocków gry
	local mur = folder(A, "Mur")
	local MUR, JASNY, KONTUR = "ADA79F", "D6D1C9", "6B4220"
	local xs, grub = (B.lico + B.tyl) / 2, B.tyl - B.lico
	local dolY = P.ziemiaMiasta + 0.2
	local polO = B.otwor / 2
	for _, s in { -1, 1 } do
		blok(mur, "Filar", Vector3.new(grub, B.lukY - dolY, B.polMuru - polO),
			CFrame.new(xs, (dolY + B.lukY) / 2, B.z + s * (polO + (B.polMuru - polO) / 2)), MUR)
		-- jasna rama otworu z konturem (jak łuk bramy w grze)
		blok(mur, "Rama", Vector3.new(0.3, B.lukY - dolY, 1.4), CFrame.new(B.lico - 0.15, (dolY + B.lukY) / 2, B.z + s * (polO + 0.7)), JASNY)
		blok(mur, "RamaKontur", Vector3.new(0.2, B.lukY - dolY, 0.12), CFrame.new(B.lico - 0.1, (dolY + B.lukY) / 2, B.z + s * (polO + 1.46)), KONTUR)
		-- ościeże: jasny pas na wewnętrznej ścianie przejścia
		blok(mur, "Oscieze", Vector3.new(grub - 0.2, B.lukY - dolY, 0.08), CFrame.new(xs, (dolY + B.lukY) / 2, B.z + s * (polO - 0.04)), "9C968F")
	end
	blok(mur, "Nadmurze", Vector3.new(grub, B.szczyt - B.lukY, B.polMuru * 2), CFrame.new(xs, (B.szczyt + B.lukY) / 2, B.z), MUR)
	blok(mur, "Sufit", Vector3.new(grub - 0.2, 0.08, B.otwor), CFrame.new(xs, B.lukY - 0.04, B.z), "9C968F")
	-- próg i bruk w przejściu
	blok(mur, "Prog", Vector3.new(grub + 0.6, 0.24, B.otwor), CFrame.new(xs, P.ziemiaMiasta + 0.1, B.z), "8E97B5")
	-- wrota we wnęce, łańcuchy przed licem (końce na ramie), kłódka na krzyżu
	-- krzyż łańcuchów wysoko (końce na kamiennym łuku i ramie): kłódka wisi nad głową kota, dziurka ok. 4,6 studa
	-- nad ziemią — kot musi do niej skoczyć i zawisnąć na kluczu, jak w scence bramy gry
	local brama = zamknietaBrama(A, "Brama", cfBramy, B.szer, wysWrot, 1.25, 9.8, -1.25, polO + 0.3, 3.4)
	-- nadproże: półkole z desek (schodkowo, jak klocki gry) nad wrotami + kamienny łuk dookoła, na licu muru
	local nad = Instance.new("Model")
	nad.Name = "Nadproze"
	local function polkole(nazwa: string, r: number, x: number, gr: number, kolA: string, kolB: string, mat: Enum.Material?)
		local krok = 0.45
		local h = 0
		while h < r do
			local polSz = math.sqrt(math.max(0, r * r - (h + krok / 2) ^ 2))
			blok(nad, nazwa, Vector3.new(gr, krok, polSz * 2), CFrame.new(x, B.lukY + h + krok / 2, B.z),
				if math.floor(h / krok) % 2 == 0 then kolA else kolB, mat)
			h += krok
		end
	end
	polkole("LukKontur", polO + 1.52, B.lico - 0.06, 0.12, KONTUR, KONTUR)
	polkole("LukKamien", polO + 1.4, B.lico - 0.14, 0.28, JASNY, "CFC9C0")
	polkole("Deska", polO, B.lico - 0.3, 0.5, "976322", "A8743A", Enum.Material.Wood)
	blok(nad, "Okucie", Vector3.new(0.62, 0.35, B.otwor), CFrame.new(B.lico - 0.3, B.lukY + 0.17, B.z), "6F789C", Enum.Material.Metal)
	nad.Parent = brama
	-- 2. tron króla
	local krol = RS.FilmAktorzy:FindFirstChild("Krol") :: Model
	local kolano = if krol then wysokoscStawu(krol, "LeftLowerLeg") else 1.6
	local tron = folder(A, "Tron")
	local ct = CFrame.lookAt(P.tron, P.tron + Vector3.new(-1, 0, 0.55))
	local siedz = kolano - 0.62
	blok(tron, "Siedzisko", Vector3.new(3.6, 0.7, 3.2), ct * CFrame.new(0, siedz - 0.35, 0.2), "8E2C3A")
	blok(tron, "Poduszka", Vector3.new(3.2, 0.35, 2.8), ct * CFrame.new(0, siedz + 0.1, 0.1), "C2314A")
	blok(tron, "Oparcie", Vector3.new(3.6, 6.4, 0.7), ct * CFrame.new(0, 3.2, 1.75), "8E2C3A")
	blok(tron, "OparcieAksamit", Vector3.new(2.8, 4.6, 0.2), ct * CFrame.new(0, 3.6, 1.35), "C2314A")
	blok(tron, "Korona", Vector3.new(3.9, 0.5, 0.9), ct * CFrame.new(0, 6.5, 1.75), "F2C230", Enum.Material.Metal)
	for _, dx in { -1.6, 0, 1.6 } do
		blok(tron, "Zab", Vector3.new(0.5, 0.8, 0.5), ct * CFrame.new(dx, 7.1, 1.75), "F2C230", Enum.Material.Metal)
		blok(tron, "Kulka", Vector3.new(0.45, 0.45, 0.45), ct * CFrame.new(dx, 7.65, 1.75), "FFE38A", Enum.Material.Metal, Enum.PartType.Ball)
	end
	for _, dx in { -1.85, 1.85 } do
		blok(tron, "Porecz", Vector3.new(0.45, 0.4, 3.0), ct * CFrame.new(dx, siedz + 1.0, 0.2), "F2C230", Enum.Material.Metal)
		blok(tron, "Bok", Vector3.new(0.45, siedz + 0.8, 0.45), ct * CFrame.new(dx, (siedz + 0.8) / 2, -1.1), "6B1E2A")
		blok(tron, "BokT", Vector3.new(0.45, siedz, 0.45), ct * CFrame.new(dx, siedz / 2, 1.45), "6B1E2A")
	end
	blok(tron, "Stopien", Vector3.new(4.6, 0.3, 4.4), ct * CFrame.new(0, 0.15, 0.4), "B7A7C8")
	tron:SetAttribute("Siedzisko", siedz + 0.27)
	-- 3. kowadło
	local kow = folder(A, "Kowadlo")
	local ck = CFrame.lookAt(P.kowadlo, P.kowadlo + Vector3.new(0, 0, -1)) -- róg w stronę −X, płaski koniec przy kowalu
	blok(kow, "Pien", Vector3.new(2.2, 1.0, 2.2), ck * CFrame.new(0, 0.5, 0), "8A5A2B", Enum.Material.Wood, Enum.PartType.Cylinder).CFrame =
		ck * CFrame.new(0, 0.5, 0) * CFrame.Angles(0, 0, math.rad(90))
	blok(kow, "Podstawa", Vector3.new(1.5, 0.45, 1.2), ck * CFrame.new(0, 1.22, 0), "3E4250", Enum.Material.Metal)
	blok(kow, "Talia", Vector3.new(0.8, 0.55, 0.75), ck * CFrame.new(0, 1.72, 0), "3E4250", Enum.Material.Metal)
	blok(kow, "Blat", Vector3.new(2.7, 0.55, 1.15), ck * CFrame.new(0.15, 2.25, 0), "565B6B", Enum.Material.Metal)
	blok(kow, "Rog", Vector3.new(0.9, 0.5, 1.0), ck * CFrame.new(-1.75, 2.25, 0) * CFrame.Angles(0, math.rad(-90), 0), "565B6B",
		Enum.Material.Metal)
	local rog = kow:FindFirstChild("Rog") :: Part
	rog:Destroy()
	local w2 = Instance.new("WedgePart")
	w2.Name = "Rog"
	w2.Anchored = true
	w2.CanCollide = false
	w2.Size = Vector3.new(1.0, 0.55, 1.1)
	w2.CFrame = ck * CFrame.new(-1.75, 2.25, 0) * CFrame.Angles(0, math.rad(90), math.rad(180))
	w2.Color = Color3.fromHex("565B6B")
	w2.Material = Enum.Material.Metal
	w2.Parent = kow
	kow:SetAttribute("Blat", 2.52)
	-- 4. pulpit maga z otwartą księgą
	local pul = folder(A, "Pulpit")
	local cp = CFrame.lookAt(P.pulpit, P.pulpit + Vector3.new(1, 0, -0.35))
	local hp = P.pulpitWys
	blok(pul, "Noga", Vector3.new(0.6, hp - 0.25, 0.6), cp * CFrame.new(0, (hp - 0.25) / 2, 0), "6B4220", Enum.Material.Wood)
	blok(pul, "Stopa", Vector3.new(2.2, 0.3, 1.6), cp * CFrame.new(0, 0.15, 0), "6B4220", Enum.Material.Wood)
	local blat = blok(pul, "Blat", Vector3.new(2.8, 0.25, 2.0), cp * CFrame.new(0, hp, 0) * CFrame.Angles(math.rad(-18), 0, 0), "8A5A2B",
		Enum.Material.Wood)
	local kb = blat.CFrame * CFrame.new(0, 0.2, 0)
	blok(pul, "Okladka", Vector3.new(2.5, 0.12, 1.7), kb, "6A3FA0")
	blok(pul, "StronaL", Vector3.new(1.15, 0.12, 1.55), kb * CFrame.new(-0.6, 0.1, 0) * CFrame.Angles(0, 0, math.rad(-6)), "F4E9CF")
	blok(pul, "StronaP", Vector3.new(1.15, 0.12, 1.55), kb * CFrame.new(0.6, 0.1, 0) * CFrame.Angles(0, 0, math.rad(6)), "F4E9CF")
	blok(pul, "Runa", Vector3.new(0.5, 0.02, 0.5), kb * CFrame.new(0.6, 0.18, 0), "7FE3FF", Enum.Material.Neon)
	pul:SetAttribute("Ksiega", (kb * CFrame.new(0, 0.2, 0)).Position.Y - P.ziemiaMiasta)
	-- 5. gniazdo jajka: jajko leśne z gry ma własne gniazdo z liśćmi (FilmRekwizyty.jajko_las), stawia je ujęcie 8
	-- 6. druga brama (za Strażnikiem): kamienne słupy, belka, zamknięte wrota
	local D = folder(plany, "D")
	local B2 = P.brama2
	local c2 = CFrame.lookAt(Vector3.new(B2.x, 0, B2.z), Vector3.new(B2.x + 10, 0, B2.z))
	for _, s in { -1, 1 } do
		local slup = c2 * CFrame.new(s * (B2.szer / 2 + 1.2), B2.wys / 2 + 0.5, 0)
		blok(D, "Slup", Vector3.new(2.4, B2.wys + 1, 2.4), slup, "9C93A8")
		for i = 0, 4 do
			blok(D, "Kamien", Vector3.new(2.55, 0.22, 2.55), slup * CFrame.new(0, -B2.wys / 2 + 1.5 + i * 2.3, 0), "7E7590")
		end
		blok(D, "Czapa", Vector3.new(3.0, 0.8, 3.0), slup * CFrame.new(0, B2.wys / 2 + 0.9, 0), "6F8F4A")
	end
	blok(D, "Belka", Vector3.new(B2.szer + 4.8, 1.6, 2.6), c2 * CFrame.new(0, B2.wys + 1.4, 0), "8A5A2B", Enum.Material.Wood)
	blok(D, "Godlo", Vector3.new(1.8, 1.8, 0.4), c2 * CFrame.new(0, B2.wys + 1.4, -1.4), "F2C230", Enum.Material.Metal, Enum.PartType.Ball)
	zamknietaBrama(D, "Brama", c2 * CFrame.Angles(0, math.rad(180), 0), B2.szer, B2.wys, 1.45)
	local slonce = swiatlo()
	return string.format("plany: schowane %d części bramy gry; siedzisko tronu %.2f; słońce %.2f %.2f %.2f", schowane,
		tron:GetAttribute("Siedzisko") :: number, slonce.X, slonce.Y, slonce.Z)
end

return Plany
