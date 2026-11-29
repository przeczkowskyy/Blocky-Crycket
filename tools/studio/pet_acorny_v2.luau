--!strict
-- Acorny v2 — wariant zbudowany według wytycznych „chunky toy / low-poly cartoon” (Paweł 29.11: „jak byś przebudował
-- go, nie usuwając tego starego, z takimi wytycznymi?”). Stary podgląd (Workspace/PetLasuPodglad/Pety/Acorny) i model
-- z gry (swiat/postacie/zoledziak.py, pakiet Karola) zostają nietknięte — ten wariant stoi OBOK, w osobnym kontenerze
-- Workspace/PetAcornyV2Podglad (atrybut Wygenerowane).
--   Uruchomienie: python tools/studio_mcp.py luau tools/studio/pet_acorny_v2.luau   (ponowne = odbudowa)
--
-- Zasady, których ten plik pilnuje:
--   1. Proporcje w jednym miejscu (PROPORCJE): głowa ok. połowy wysokości, krótki krępy tułów, krótkie kończyny.
--   2. Żadnych „igieł”: najcieńszy wymiar części to MIN_GRUBOSC — ręce, miecz, ogonek i liść są grube jak w zabawce.
--   3. Jeden akcent: za duży drewniany miecz trzymany jak broń u kotów (do przodu, lekko w dół). Reszta to sylwetka.
--   4. Jedna paleta (PALETA) i jeden materiał (SmoothPlastic); pospolity pet — bez Neonu i świateł.
--   5. Hierarchia pod rig: HumanoidRootPart (PrimaryPart) + grupy Head, Body, LeftArm, RightArm, LeftLeg, RightLeg,
--      Accessories; każda grupa ma atrybut „Kosc” z nazwą kości z modelu w grze (Czapka, Tulow, RekaL, RekaP, NogaL,
--      NogaP), więc przeniesienie do swiat/postacie nie zmienia nazw kości ani klipów (spoczynek, chod, radosc,
--      wyklucie). Części są spięte WeldConstraint z korzeniem; zakotwiczony jest tylko korzeń.
-- Przód modelu = +Z (jak w swiat/postacie: „patrzy w +Z”).
local CHS = game:GetService("ChangeHistoryService")

local NAZWA = "PetAcornyV2Podglad"
local MIEJSCE = Vector3.new(1040, 0, -438) -- obok starego podglądu Acorny (1029; −438)
local WYSOKOSC = 7.0 -- skala poglądowa; pet w grze ma ok. 2,2 studa (mnożnik 0,31)
local MIN_GRUBOSC = 0.5

-- udziały w wysokości całej figurki (suma = 1)
local PROPORCJE = { nogi = 0.13, tulow = 0.27, glowa = 0.5, ogonek = 0.1 }

local function hex(h: string): Color3
	return Color3.fromHex(h)
end
local PALETA = {
	orzech = hex("E29A4E"), orzech_jasny = hex("F6C87A"), orzech_ciemny = hex("C27E3C"),
	czapka = hex("7A4E30"), czapka_jasna = hex("A06A42"), czapka_ciemna = hex("5C3922"),
	lisc = hex("62B052"), lisc_ciemny = hex("4C943F"),
	drewno = hex("CDAA78"), drewno_ciemne = hex("8A5E3C"),
	oko = hex("FFFFFF"), teczowka = hex("5E3824"), tusz = hex("46281E"), rumieniec = hex("FF9A8E"),
	postument = hex("AAB0BE"),
}

local bp = workspace:FindFirstChild("Baseplate")
local Y0 = if bp and bp:IsA("BasePart") then bp.Position.Y + bp.Size.Y / 2 else 0
local stary = workspace:FindFirstChild(NAZWA)
if stary and not stary:GetAttribute("Wygenerowane") then
	return "W Workspace jest kontener " .. NAZWA .. " bez atrybutu Wygenerowane — nie ruszam"
end
local rec = CHS:TryBeginRecording("Acorny v2 według wytycznych")
if stary then
	stary:Destroy()
end
local kont = Instance.new("Folder")
kont.Name = NAZWA
kont:SetAttribute("Wygenerowane", true)
kont:SetAttribute("Autor", "Paweł (Claude Code), 2026-11-29")
kont:SetAttribute("Opis", "Acorny v2 według wytycznych chunky toy; stary podgląd i model z gry zostają")
kont.Parent = workspace

-- postument i podpis
local STOPY = CFrame.new(MIEJSCE.X, Y0 + 1.08, MIEJSCE.Z)
do
	local function dysk(nazwa: string, srednica: number, wys: number, y: number, kolor: Color3): Part
		local p = Instance.new("Part")
		p.Name, p.Shape, p.Anchored = nazwa, Enum.PartType.Cylinder, true
		p.Size = Vector3.new(wys, srednica, srednica)
		p.CFrame = CFrame.new(MIEJSCE.X, Y0 + y, MIEJSCE.Z) * CFrame.Angles(0, 0, math.pi / 2)
		p.Color, p.Material = kolor, Enum.Material.SmoothPlastic
		p.Parent = kont
		return p
	end
	dysk("Postument", 7, 0.9, 0.45, PALETA.postument)
	local blat = dysk("Blat", 6.2, 0.25, 0.95, PALETA.postument:Lerp(Color3.new(1, 1, 1), 0.45))
	local bb = Instance.new("BillboardGui")
	bb.Size, bb.StudsOffsetWorldSpace, bb.LightInfluence, bb.Adornee = UDim2.fromScale(10, 2.4), Vector3.new(0, -2, 4.4), 0, blat
	for i, t in ipairs({ "Acorny v2 — chunky toy", "COMMON · FOREST EGG" }) do
		local l = Instance.new("TextLabel")
		l.BackgroundTransparency, l.TextScaled = 1, true
		l.FontFace = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
		l.Size, l.Position = UDim2.fromScale(1, if i == 1 then 0.58 else 0.4), UDim2.fromScale(0, if i == 1 then 0 else 0.6)
		l.Text, l.TextColor3 = t, if i == 1 then Color3.new(1, 1, 1) else PALETA.postument
		local s = Instance.new("UIStroke")
		s.Thickness, s.Color = 2.5, Color3.fromRGB(46, 32, 34)
		s.Parent = l
		l.Parent = bb
	end
	bb.Parent = blat
end

------------------------------------------------------------ model
local pet = Instance.new("Model")
pet.Name = "Acorny"
local korzen = Instance.new("Part")
korzen.Name = "HumanoidRootPart"
korzen.Size, korzen.Transparency = Vector3.new(1, 1, 1), 1
korzen.Anchored, korzen.CanCollide, korzen.CanQuery = true, false, false
korzen.CFrame = STOPY * CFrame.new(0, WYSOKOSC * (PROPORCJE.nogi + PROPORCJE.tulow / 2), 0)
korzen.Parent = pet
pet.PrimaryPart = korzen

local function grupa(nazwa: string, kosc: string): Model
	local g = Instance.new("Model")
	g.Name = nazwa
	g:SetAttribute("Kosc", kosc)
	g.Parent = pet
	return g
end
local GRUPY = {
	Head = grupa("Head", "Czapka"), Body = grupa("Body", "Tulow"),
	LeftArm = grupa("LeftArm", "RekaL"), RightArm = grupa("RightArm", "RekaP"),
	LeftLeg = grupa("LeftLeg", "NogaL"), RightLeg = grupa("RightLeg", "NogaP"),
	Accessories = grupa("Accessories", "Tulow"),
}

type Ksztalt = "kula" | "walec" | "blok"
-- jedna funkcja na wszystkie części: pilnuje minimalnej grubości, materiału i spawu z korzeniem
local function czesc(g: Model, nazwa: string, ksztalt: Ksztalt, rozmiar: Vector3, cf: CFrame, kolor: Color3, plaska: boolean?): Part
	local p = Instance.new("Part")
	p.Name = nazwa
	local r = rozmiar
	if not plaska then -- detale twarzy (oczy, brwi, uśmiech) mogą być cieńsze, bo leżą na bryle
		r = Vector3.new(math.max(r.X, MIN_GRUBOSC), math.max(r.Y, MIN_GRUBOSC), math.max(r.Z, MIN_GRUBOSC))
	end
	p.Color, p.Material = kolor, Enum.Material.SmoothPlastic
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Anchored, p.CanCollide, p.Massless = false, false, true
	if ksztalt == "kula" then
		local sm = Instance.new("SpecialMesh")
		sm.MeshType = Enum.MeshType.Sphere
		sm.Parent = p
		p.Size, p.CFrame = r, STOPY * cf
	elseif ksztalt == "walec" then -- oś walca = lokalne Y podanej ramki
		p.Shape = Enum.PartType.Cylinder
		p.Size, p.CFrame = Vector3.new(r.Y, r.X, r.Z), STOPY * cf * CFrame.Angles(0, 0, math.pi / 2)
	else
		p.Size, p.CFrame = r, STOPY * cf
	end
	local spaw = Instance.new("WeldConstraint")
	spaw.Part0, spaw.Part1 = korzen, p
	spaw.Parent = p
	p.Parent = g
	return p
end
local function V(x: number, y: number, z: number): Vector3
	return Vector3.new(x, y, z)
end
local function RZ(st: number): CFrame
	return CFrame.Angles(0, 0, math.rad(st))
end

-- poziomy liczone z PROPORCJI
local H = WYSOKOSC
local Y_NOGI = H * PROPORCJE.nogi
local Y_TULOW = Y_NOGI + H * PROPORCJE.tulow
local Y_GLOWA = Y_TULOW + H * PROPORCJE.glowa
local SZER = H * 0.56 -- szerokość głowy: prawie tyle co jej wysokość — „krępa” sylwetka
local G = H * PROPORCJE.glowa -- wysokość głowy
local SRODEK_GLOWY = Y_TULOW + G * 0.36 -- twarz nisko, żeby czapka jej nie zasłaniała

-- nogi: krótkie, grube, ze stopą
for strona, g in { [1] = GRUPY.LeftLeg, [-1] = GRUPY.RightLeg } do
	czesc(g, "Noga", "walec", V(1.0, Y_NOGI + 0.3, 1.0), CFrame.new(strona * 0.7, Y_NOGI / 2 + 0.1, 0), PALETA.orzech_ciemny)
	czesc(g, "Stopa", "kula", V(1.25, 0.6, 1.5), CFrame.new(strona * 0.75, 0.3, 0.25), PALETA.orzech_ciemny)
end
-- tułów: mały, krępy, jaśniejszy z przodu
czesc(GRUPY.Body, "Tułów", "kula", V(SZER * 0.72, H * PROPORCJE.tulow * 1.25, SZER * 0.66), CFrame.new(0, Y_NOGI + H * PROPORCJE.tulow * 0.5, 0), PALETA.orzech)
czesc(GRUPY.Body, "Brzuszek", "kula", V(SZER * 0.52, H * PROPORCJE.tulow * 0.9, 0.6), CFrame.new(0, Y_NOGI + H * PROPORCJE.tulow * 0.45, SZER * 0.27), PALETA.orzech_jasny)
-- ręce: grube „rękawiczki”, lewa na biodrze, prawa trzyma miecz
czesc(GRUPY.LeftArm, "Ręka", "kula", V(0.95, 1.7, 0.95), CFrame.new(1.55, Y_NOGI + 1.25, 0.15) * RZ(28), PALETA.orzech_ciemny)
czesc(GRUPY.LeftArm, "Dłoń", "kula", V(1.0, 1.0, 1.0), CFrame.new(1.35, Y_NOGI + 0.6, 0.45), PALETA.orzech)
czesc(GRUPY.RightArm, "Ręka", "kula", V(0.95, 1.7, 0.95), CFrame.new(-1.6, Y_NOGI + 1.2, 0.35) * CFrame.Angles(math.rad(-25), 0, math.rad(-22)), PALETA.orzech_ciemny)
local DLON = V(-1.95, Y_NOGI + 0.65, 0.95)
czesc(GRUPY.RightArm, "Dłoń", "kula", V(1.05, 1.05, 1.05), CFrame.new(DLON), PALETA.orzech)

-- głowa: wielki żołądź z twarzą, na nim czapka z daszkiem
czesc(GRUPY.Head, "Głowa", "kula", V(SZER, G * 0.9, SZER * 0.94), CFrame.new(0, Y_TULOW + G * 0.42, 0), PALETA.orzech)
czesc(GRUPY.Head, "Policzki", "kula", V(SZER * 0.86, G * 0.5, SZER * 0.6), CFrame.new(0, SRODEK_GLOWY - G * 0.16, SZER * 0.2), PALETA.orzech_jasny)
czesc(GRUPY.Head, "Połysk", "kula", V(0.6, 1.1, 0.5), CFrame.new(-SZER * 0.3, SRODEK_GLOWY + G * 0.12, SZER * 0.37), PALETA.orzech_jasny)
local Z_TWARZ = SZER * 0.45
for strona = -1, 1, 2 do
	local x = strona * SZER * 0.2
	czesc(GRUPY.Head, "Oko", "kula", V(1.05, 1.2, 0.5), CFrame.new(x, SRODEK_GLOWY + 0.1, Z_TWARZ), PALETA.oko, true)
	czesc(GRUPY.Head, "Tęczówka", "kula", V(0.72, 0.86, 0.4), CFrame.new(x, SRODEK_GLOWY + 0.06, Z_TWARZ + 0.14), PALETA.teczowka, true)
	czesc(GRUPY.Head, "Źrenica", "kula", V(0.38, 0.46, 0.3), CFrame.new(x, SRODEK_GLOWY + 0.06, Z_TWARZ + 0.25), PALETA.tusz, true)
	czesc(GRUPY.Head, "Błysk", "kula", V(0.26, 0.26, 0.2), CFrame.new(x - 0.18, SRODEK_GLOWY + 0.28, Z_TWARZ + 0.32), PALETA.oko, true)
	czesc(GRUPY.Head, "Rumieniec", "kula", V(0.7, 0.4, 0.3), CFrame.new(strona * SZER * 0.34, SRODEK_GLOWY - 0.62, Z_TWARZ - 0.18), PALETA.rumieniec, true)
	-- jedna brew wyżej, druga zmarszczona: zadziorna mina
	local wysoko = strona == -1
	czesc(GRUPY.Head, "Brew", "blok", V(1.0, 0.3, 0.3), CFrame.new(x, SRODEK_GLOWY + (if wysoko then 1.0 else 0.82), Z_TWARZ + 0.02) * RZ(if wysoko then 12 else 20), PALETA.tusz, true)
end
czesc(GRUPY.Head, "Uśmiech", "blok", V(1.3, 0.22, 0.25), CFrame.new(0.05, SRODEK_GLOWY - 0.82, Z_TWARZ + 0.1) * RZ(6), PALETA.tusz, true)
czesc(GRUPY.Head, "Uśmiech kącik", "blok", V(0.45, 0.22, 0.25), CFrame.new(0.78, SRODEK_GLOWY - 0.68, Z_TWARZ + 0.04) * RZ(42), PALETA.tusz, true)
czesc(GRUPY.Head, "Ząb", "blok", V(0.42, 0.42, 0.25), CFrame.new(-0.12, SRODEK_GLOWY - 1.06, Z_TWARZ + 0.1), PALETA.oko, true)
-- czapka: kopuła, grube pasy, daszek naciągnięty zawadiacko
local CZAPKA = CFrame.new(0, Y_TULOW + G * 0.82, 0) * RZ(-6)
czesc(GRUPY.Head, "Czapka", "kula", V(SZER * 1.12, G * 0.62, SZER * 1.08), CZAPKA, PALETA.czapka)
czesc(GRUPY.Head, "Czapka brzeg", "walec", V(SZER * 1.12, 0.55, SZER * 1.08), CZAPKA * CFrame.new(0, -G * 0.13, 0), PALETA.czapka_ciemna)
czesc(GRUPY.Head, "Daszek", "walec", V(SZER * 1.0, 0.5, SZER * 0.8), CZAPKA * CFrame.new(0.2, -G * 0.16, SZER * 0.36), PALETA.czapka_ciemna)
for i = -1, 1 do -- trzy grube pasy zamiast wielu cienkich
	czesc(GRUPY.Head, "Pas czapki", "kula", V(0.6, G * 0.5, 0.5), CZAPKA * CFrame.Angles(0, math.rad(i * 34), 0) * CFrame.new(0, 0.12, SZER * 0.5) * CFrame.Angles(math.rad(-26), 0, 0), PALETA.czapka_jasna)
end
-- ogonek i jeden gruby liść
local Y_OGONEK = Y_GLOWA - 0.1
czesc(GRUPY.Head, "Ogonek", "walec", V(0.7, H * PROPORCJE.ogonek + 0.4, 0.7), CZAPKA * CFrame.new(0.1, G * 0.36, 0) * RZ(-12), PALETA.drewno_ciemne)
czesc(GRUPY.Head, "Liść", "kula", V(2.0, 1.2, MIN_GRUBOSC), CFrame.new(1.25, Y_OGONEK + 0.75, 0) * RZ(22), PALETA.lisc)

-- dodatki: peleryna z jednego liścia (sylwetka) i za duży drewniany miecz (akcent)
czesc(GRUPY.Accessories, "Peleryna", "kula", V(SZER * 0.95, H * 0.46, MIN_GRUBOSC), CFrame.new(0, Y_NOGI + H * 0.2, -SZER * 0.36) * CFrame.Angles(math.rad(-10), 0, 0), PALETA.lisc)
czesc(GRUPY.Accessories, "Peleryna róg", "kula", V(1.7, 2.0, MIN_GRUBOSC), CFrame.new(2.0, Y_NOGI + 0.5, -SZER * 0.3) * CFrame.Angles(0, math.rad(30), math.rad(24)), PALETA.lisc_ciemny)
czesc(GRUPY.Accessories, "Węzeł", "kula", V(0.9, 0.7, 0.6), CFrame.new(0, Y_TULOW - 0.15, SZER * 0.3), PALETA.lisc_ciemny)
local KIERUNEK = V(-0.28, -0.3, 0.91).Unit -- do przodu, lekko w dół i na zewnątrz — jak broń u kotów ras
local function naMieczu(odl: number): CFrame
	local punkt = DLON + KIERUNEK * odl
	return CFrame.lookAt(punkt, punkt + KIERUNEK)
end
czesc(GRUPY.Accessories, "Miecz głowica", "kula", V(0.9, 0.9, 0.9), naMieczu(-0.95), PALETA.drewno_ciemne)
czesc(GRUPY.Accessories, "Miecz rękojeść", "blok", V(0.55, 0.55, 1.3), naMieczu(-0.2), PALETA.drewno_ciemne)
czesc(GRUPY.Accessories, "Miecz jelec", "blok", V(2.0, 0.6, 0.6), naMieczu(0.7), PALETA.lisc_ciemny)
czesc(GRUPY.Accessories, "Miecz ostrze", "blok", V(0.95, 0.6, 3.6), naMieczu(2.75), PALETA.drewno)
czesc(GRUPY.Accessories, "Miecz czubek", "blok", V(0.68, 0.6, 0.68), naMieczu(4.55) * CFrame.Angles(0, math.rad(45), 0), PALETA.drewno)

-- kontur: jeden Highlight na cały model (gra ma limit 31 naraz; w grze lepszy kontur z geometrii)
local kontur = Instance.new("Highlight")
kontur.Name = "Kontur"
kontur.FillTransparency, kontur.OutlineTransparency, kontur.OutlineColor = 1, 0, PALETA.tusz
kontur.DepthMode = Enum.HighlightDepthMode.Occluded
kontur.Parent = pet
pet.Parent = kont

if rec then
	CHS:FinishRecording(rec, Enum.FinishRecordingOperation.Commit)
end
local czesci, najciensza = 0, math.huge
for _, d in ipairs(pet:GetDescendants()) do
	if d:IsA("BasePart") and d ~= korzen then
		czesci += 1
		if d.Parent ~= GRUPY.Head or d.Name == "Głowa" or d.Name == "Czapka" then
			najciensza = math.min(najciensza, d.Size.X, d.Size.Y, d.Size.Z)
		end
	end
end
return string.format("%s: %d części, 7 grup, głowa %d%% wysokości, najcieńsza bryła poza twarzą %.2f", NAZWA, czesci, PROPORCJE.glowa * 100, najciensza)
