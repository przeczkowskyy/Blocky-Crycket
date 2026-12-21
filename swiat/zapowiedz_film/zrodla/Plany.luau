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
	-- mur bramy gry jest pełny (lico x ≈ 64,2; „otwór” to był ciemny panel) — wrota stoją przed licem
	brama = { x = 63.75, lico = 64.2, z = 4800, szer = 10.4, gora = 412.6, lukY = 407.4, grub = 0.6 },
	kot1 = Vector3.new(57.5, 400, 4800),
	tron = Vector3.new(55.0, 400, 4789.6),
	kowadlo = Vector3.new(54.5, 400, 4810.6),
	pulpit = Vector3.new(50.0, 400, 4787.2),
	-- las (ziemia ok. 0)
	walka = Vector3.new(1131, 0, -2000),
	gniazdo = Vector3.new(1119.5, 0, -2000),
	straznik = Vector3.new(1261, 0, -2000),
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
	gora: number?, przodL: number?)
	local f = folder(rodzic, nazwa)
	local pol = szer / 2
	-- w układzie cf: X = w poprzek bramy, Y w górę, Z w głąb; skrzydła stoją w płaszczyźnie X-Y
	local obrot = CFrame.Angles(0, math.rad(90), 0) -- skrzydło ma oś Z wzdłuż szerokości bramy
	skrzydlo(f, "SkrzydloL", cf * CFrame.new(-pol, wys / 2, 0) * obrot, pol, wys, 1)
	skrzydlo(f, "SkrzydloP", cf * CFrame.new(pol, wys / 2, 0) * obrot, pol, wys, -1)
	local przod = przodL or -0.55
	local g = gora or math.min(wys - 2.2, 10.2)
	local dol = 0.6
	local yKrzyz = (g + dol) / 2
	lancuch(f, "LancuchA", (cf * CFrame.new(-pol + 0.5, g, przod)).Position, (cf * CFrame.new(pol - 0.5, dol, przod)).Position, 1.8)
	lancuch(f, "LancuchB", (cf * CFrame.new(pol - 0.5, g, przod)).Position, (cf * CFrame.new(-pol + 0.5, dol, przod)).Position, 1.8)
	local k = siatka("klodka")
	k.Size = k.Size * skalaKlodki
	k.Name = "Klodka"
	k.CFrame = cf * CFrame.new(0, yKrzyz - k.Size.Y / 2 + 0.3, przod - 0.35) * CFrame.Angles(0, math.rad(180), 0)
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
				if
					p.X > 60 and p.X < 70 and p.Z > 4790 and p.Z < 4810
					and (string.sub(n, 1, 5) == "Wrota" or string.find(n, "Prze", 1, true) == 1)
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
	local brama = zamknietaBrama(A, "Brama", cfBramy, B.szer, wysWrot, 1.0, 6.9, -0.75)
	-- nadproże: półkole z desek (schodkowo, jak klocki gry) nad wrotami, przed licem muru
	local nad = Instance.new("Model")
	nad.Name = "Nadproze"
	local r = B.szer / 2
	local krok = 0.45
	local h = 0
	while h < r do
		local polSz = math.sqrt(math.max(0, r * r - (h + krok / 2) ^ 2))
		blok(nad, "Deska", Vector3.new(0.5, krok, polSz * 2), CFrame.new(B.x + 0.05, B.lukY + h + krok / 2, B.z),
			if math.floor(h / krok) % 2 == 0 then "976322" else "A8743A", Enum.Material.Wood)
		h += krok
	end
	blok(nad, "Okucie", Vector3.new(0.62, 0.35, B.szer), CFrame.new(B.x, B.lukY + 0.17, B.z), "6F789C", Enum.Material.Metal)
	nad.Parent = brama
	-- prześwit: ciepłe światło za wrotami (widać je dopiero po otwarciu)
	local sw = blok(brama, "Swiatlo", Vector3.new(0.1, wysWrot, B.szer), CFrame.new(B.lico - 0.06, P.ziemiaMiasta + wysWrot / 2, B.z),
		"FFE9C4", Enum.Material.Neon)
	sw.Transparency = 0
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
	blok(pul, "Noga", Vector3.new(0.6, 3.0, 0.6), cp * CFrame.new(0, 1.5, 0), "6B4220", Enum.Material.Wood)
	blok(pul, "Stopa", Vector3.new(2.2, 0.3, 1.6), cp * CFrame.new(0, 0.15, 0), "6B4220", Enum.Material.Wood)
	local blat = blok(pul, "Blat", Vector3.new(2.8, 0.25, 2.0), cp * CFrame.new(0, 3.25, 0) * CFrame.Angles(math.rad(-18), 0, 0), "8A5A2B",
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
