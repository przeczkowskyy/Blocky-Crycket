-- Podgląd przebudowy pięciu petów jajka Dżungli w duchu „epicko i śmiesznie” (Paweł 29.11: „przerób mi jeszcze pety
-- dżungli; legendarne i epickie pety niech mają jakieś fajne animacje świadczące o ich rzadkości — legendarne lepsze,
-- epickie mniejsze, pozostałe tylko niezbędne animacje ruchu”).
-- Wzór: dotychczasowe modele z swiat/pety_proba/podglad/pety_dzungli.jpg i opisy „wyglad” w DanePetow. Każdy pet
-- zachowuje to, co na wzorze, i dostaje pozę oraz jeden żart:
--   Pineapplet (pospolity)  — ananas-urlopowicz: okulary na czole, parasolka w liściach, kubek soku ze słomką;
--   Lazy Sloth (niepospolity) — śpi na stojąco: szlafmyca, poduszka pod pachą, ślinka i „Z z z”;
--   Toucanet (rzadki)       — odkrywca w hełmie korkowym; dziób tak ciężki, że jedzie na podpórce z kółkiem;
--   Ruin Idol (epicki)      — głowa lewituje nad tułowiem, wąsy z mchu, tabliczka „DO NOT TOUCH” jak w muzeum;
--   Jaguar Cub (legendarny) — mały król dżungli: skacze i ryczy „ROAR!”, po czym wychodzi mu ciche „mew”.
-- Stopnie ruchu (skrypt RuchPetow w kontenerze, działa tylko w Play):
--   pospolity, niepospolity, rzadki — samo kołysanie w miejscu (leniwiec dodatkowo „Z z z”, tukan mruga i kiwa głową);
--   epicki  — głowa unosi się i obraca, cztery kamienie z runami krążą wokół niej, oczy i runy pulsują, co 7 s głowa
--             robi pełny obrót, a po ziemi idzie mała fala;
--   legendarny — krąg mocy z iskrami, świecące tropy łap zapalające się po kolei, rozety na futrze świecą falą, kwiaty,
--             snopy światła, wir liści, świetliki; ogon macha, uszy strzygą, oczy mrugają; co 6 s przysiad, skok,
--             zamach łapą, lądowanie z falą światła i dymek „ROAR!”, a potem mały dymek „mew”.
-- Modele poglądowe bez szkieletu w Workspace/PetyDzungliPodglad (atrybut Wygenerowane), rząd przed petami Lasu.
--   Uruchomienie: python tools/studio_mcp.py luau tools/studio/pety_dzungli_podglad.luau   (ponowne = odbudowa)
local CHS = game:GetService("ChangeHistoryService")
local RunService = game:GetService("RunService")
local NAZWA = "PetyDzungliPodglad"
local X0, Z0 = 950, -394 -- rząd petów Dżungli: przed rzędem petów Lasu (z = −416), co 13 studów
local ODSTEP = 13
local DYMEK = "rbxassetid://105383434661458" -- DymekKomiks (grafika Pawła)
local bp = workspace:FindFirstChild("Baseplate")
local Y0 = (bp and bp:IsA("BasePart")) and (bp.Position.Y + bp.Size.Y / 2) or 0
local stary = workspace:FindFirstChild(NAZWA)
if stary and not stary:GetAttribute("Wygenerowane") then
	return "W Workspace jest kontener " .. NAZWA .. " bez atrybutu Wygenerowane — nie ruszam"
end
local okRec, rec = pcall(function()
	return CHS:TryBeginRecording("Podgląd petów Dżungli")
end)
rec = if okRec then rec else nil
if stary then
	stary:Destroy()
end
local kont = Instance.new("Folder")
kont.Name = NAZWA
kont:SetAttribute("Wygenerowane", true)
kont:SetAttribute("Autor", "Paweł (Claude Code), 2026-11-29")
kont:SetAttribute("Opis", "Podgląd przebudowy pięciu petów jajka Dżungli; nie jest częścią gry")
kont.Parent = workspace

local function C(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end
local BIALY = Color3.new(1, 1, 1)
local NEON, SZKLO = Enum.Material.Neon, Enum.Material.Glass
local LUCKIEST = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
local pety = Instance.new("Model")
pety.Name = "Pety"
local kontur = Instance.new("Highlight")
kontur.Name = "Kontur"
kontur.FillTransparency, kontur.OutlineTransparency, kontur.OutlineColor = 1, 0, C(50, 30, 60)
kontur.DepthMode = Enum.HighlightDepthMode.Occluded
kontur.Parent = pety
pety.Parent = kont

local m: Model = nil :: any
local o = CFrame.new()
local g1: string? = nil -- grupa ruchu nadawana częściom budowanym wewnątrz G(...)
local kosc = "Tulow" -- kość rigu w grze (atrybut Kosc): po niej tools/studio/pety_dzungli_eksport.luau dzieli części
local efekt = false -- części efektów (krąg, snopy, dymki…) — tylko w podglądzie, nie idą do modelu w grze
local function czesc(nazwa: string, s: Vector3, cf: CFrame, kol: Color3, ksztalt: string?, mat: Enum.Material?, przezr: number?): Part
	local c = Instance.new("Part")
	c.Name, c.Size, c.Color = nazwa, s, kol
	c.Material, c.Transparency = mat or Enum.Material.SmoothPlastic, przezr or 0
	c.Anchored, c.CanCollide, c.CastShadow = true, false, (przezr or 0) < 0.3
	c.TopSurface, c.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	if ksztalt == "kula" then
		local sm = Instance.new("SpecialMesh")
		sm.MeshType = Enum.MeshType.Sphere
		sm.Parent = c
		c.CFrame = o * cf
	elseif ksztalt == "walec" then
		c.Shape = Enum.PartType.Cylinder
		c.Size = Vector3.new(s.Y, s.X, s.Z)
		c.CFrame = o * cf * CFrame.Angles(0, 0, math.pi / 2)
	else
		c.CFrame = o * cf
	end
	if g1 then
		c:SetAttribute("G1", g1)
	end
	c:SetAttribute("Kosc", kosc)
	if efekt then
		c:SetAttribute("Efekt", true)
	end
	c.Parent = m
	return c
end
local function K(n: string, sx: number, sy: number, sz: number, x: number, y: number, z: number, kol: Color3, rot: CFrame?, mat: Enum.Material?, t: number?): Part
	return czesc(n, Vector3.new(sx, sy, sz), CFrame.new(x, y, z) * (rot or CFrame.new()), kol, "kula", mat, t)
end
local function B(n: string, sx: number, sy: number, sz: number, x: number, y: number, z: number, kol: Color3, rot: CFrame?, mat: Enum.Material?, t: number?): Part
	return czesc(n, Vector3.new(sx, sy, sz), CFrame.new(x, y, z) * (rot or CFrame.new()), kol, nil, mat, t)
end
local function W(n: string, srednica: number, wys: number, x: number, y: number, z: number, kol: Color3, rot: CFrame?, mat: Enum.Material?): Part
	return czesc(n, Vector3.new(srednica, wys, srednica), CFrame.new(x, y, z) * (rot or CFrame.new()), kol, "walec", mat)
end
local function RZ(st: number): CFrame
	return CFrame.Angles(0, 0, math.rad(st))
end
local function RX(st: number): CFrame
	return CFrame.Angles(math.rad(st), 0, 0)
end
local function swiatlo(c: Part, kol: Color3, zasieg: number, moc: number)
	local l = Instance.new("PointLight")
	l.Color, l.Range, l.Brightness = kol, zasieg, moc
	l.Parent = c
end
-- A(część, animacja, numer): znacznik dla skryptu RuchPetow (atrybuty Anim i Nr)
local function A(c: Part, anim: string, nr: number?): Part
	c:SetAttribute("Anim", anim)
	if nr then
		c:SetAttribute("Nr", nr)
	end
	return c
end
-- G(grupa, budowa): części zbudowane w środku ruszają się razem (głowa, ogon, łapa)
local function G(nazwa: string, budowa: () -> ())
	local stara = g1
	g1 = nazwa
	budowa()
	g1 = stara
end
-- Ko(kość, budowa): części zbudowane w środku należą w grze do tej kości; GK = grupa ruchu podglądu + kość naraz
local function Ko(nazwa: string, budowa: () -> ())
	local stara = kosc
	kosc = nazwa
	budowa()
	kosc = stara
end
local function GK(grupa: string, nazwaKosci: string, budowa: () -> ())
	G(grupa, function()
		Ko(nazwaKosci, budowa)
	end)
end
local function oczko(x: number, y: number, z: number, r: number, teczowka: Color3)
	K("Oko", r * 2, r * 2.2, r * 0.8, x, y, z, BIALY)
	K("Tęczówka", r * 1.4, r * 1.55, r * 0.6, x, y - r * 0.05, z + r * 0.26, teczowka)
	K("Źrenica", r * 0.75, r * 0.9, r * 0.4, x, y - r * 0.05, z + r * 0.44, C(40, 24, 22))
	K("Błysk", r * 0.5, r * 0.5, r * 0.25, x - r * 0.3, y + r * 0.38, z + r * 0.58, BIALY)
end

-- postument w kolorze rzadkości z podpisem
local function postument(x: number, kol: Color3, tytul: string, podtytul: string)
	local px = X0 + x
	local post = Instance.new("Part")
	post.Name, post.Shape = "Postument", Enum.PartType.Cylinder
	post.Size, post.CFrame = Vector3.new(0.9, 9, 9), CFrame.new(px, Y0 + 0.45, Z0) * CFrame.Angles(0, 0, math.pi / 2)
	post.Color, post.Material, post.Anchored = kol, Enum.Material.SmoothPlastic, true
	post.Parent = kont
	local blat = post:Clone()
	blat.Name, blat.Size, blat.CFrame = "Blat", Vector3.new(0.25, 8, 8), CFrame.new(px, Y0 + 0.95, Z0) * CFrame.Angles(0, 0, math.pi / 2)
	blat.Color = kol:Lerp(BIALY, 0.45)
	blat.Parent = kont
	local bb = Instance.new("BillboardGui")
	bb.Size, bb.StudsOffsetWorldSpace, bb.LightInfluence, bb.Adornee = UDim2.fromScale(11, 2.4), Vector3.new(0, -2, 4.9), 0, blat
	for i, t in ipairs({ tytul, podtytul }) do
		local l = Instance.new("TextLabel")
		l.BackgroundTransparency, l.TextScaled = 1, true
		l.FontFace = LUCKIEST
		l.Size, l.Position = UDim2.fromScale(1, if i == 1 then 0.58 else 0.4), UDim2.fromScale(0, if i == 1 then 0 else 0.6)
		l.Text, l.TextColor3 = t, if i == 1 then BIALY else kol
		local s = Instance.new("UIStroke")
		s.Thickness, s.Color = 2.5, C(46, 32, 34)
		s.Parent = l
		l.Parent = bb
	end
	bb.Parent = blat
end
local function nowyPet(nazwa: string, miejsce: number, kolor: Color3, podpis: string, obrotY: number)
	m = Instance.new("Model")
	m.Name = nazwa
	m.Parent = pety
	kosc, efekt, g1 = "Tulow", false, nil
	o = CFrame.new(X0 + miejsce * ODSTEP, Y0 + 1.08, Z0) * CFrame.Angles(0, math.rad(obrotY), 0)
	postument(miejsce * ODSTEP, kolor, nazwa, podpis)
end
-- komiksowy dymek nad petem (BillboardGui na niewidocznej kotwicy); skalą steruje skrypt ruchu
local function dymek(nr: number, tekst: string, kolor: Color3, x: number, y: number, z: number, szer: number)
	efekt = true
	local kotwica = A(B("Dymek", 0.2, 0.2, 0.2, x, y, z, BIALY, nil, nil, 1), "dymek", nr)
	local bb = Instance.new("BillboardGui")
	bb.Size, bb.LightInfluence, bb.Adornee = UDim2.fromScale(szer, szer / 1.3154), 0, kotwica
	local f = Instance.new("Frame")
	f.BackgroundTransparency, f.Size = 1, UDim2.fromScale(1, 1)
	local im = Instance.new("ImageLabel")
	im.BackgroundTransparency, im.Size, im.Image = 1, UDim2.fromScale(1, 1), DYMEK
	im.Parent = f
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency, t.TextScaled, t.FontFace = 1, true, LUCKIEST
	t.AnchorPoint, t.Position, t.Size = Vector2.new(0.5, 0.5), UDim2.fromScale(0.52, 0.43), UDim2.fromScale(0.5, 0.3)
	t.Text, t.TextColor3 = tekst, kolor
	local st = Instance.new("UIStroke")
	st.Thickness, st.Color = 2.5, C(26, 20, 16)
	st.Parent = t
	t.Parent = f
	local sc = Instance.new("UIScale")
	sc.Scale = 0
	sc.Parent = f
	f.Parent = bb
	bb.Parent = kotwica
end

------------------------------------------------------------ Pineapplet — pospolity: ananas-urlopowicz
nowyPet("Pineapplet", 0, C(184, 194, 204), "COMMON · JUNGLE EGG", -24)
do
	local ZLOTY, ZLOTY_C, ZLOTY_J, ZIEL, ZIEL_C, ZIEL_J, TUSZ, CZERW = C(240, 180, 56), C(206, 132, 36), C(255, 218, 112), C(86, 170, 74), C(56, 128, 58), C(132, 206, 96), C(60, 40, 30), C(230, 70, 60)
	for _, s in ipairs({ -1, 1 }) do
		Ko(if s == 1 then "NogaL" else "NogaP", function()
			W("Nóżka", 0.85, 1.5, s * 0.9, 0.9, 0, ZIEL_C)
			K("Stopa", 1.3, 0.6, 1.6, s * 0.95, 0.3, 0.3, ZIEL)
		end)
	end
	K("Korpus", 4.7, 5.6, 4.4, 0, 4.3, 0, ZLOTY)
	K("Brzuszek", 3.3, 3.5, 1.2, 0, 3.9, 1.65, ZLOTY_J)
	-- łuski-romby dookoła całego owocu, także z tyłu (z przodu zostaje gładka buzia)
	for rzad = 0, 6 do
		local y = 2.0 + rzad * 0.72
		local ry = (y - 4.3) / 2.8
		local poziom = math.sqrt(math.max(0.03, 1 - ry * ry))
		for i = 0, 8 do
			local a = (i + (rzad % 2) * 0.5) * 2 * math.pi / 9
			local x, z = math.sin(a) * 2.35 * poziom, math.cos(a) * 2.2 * poziom
			local wTwarzy = z > 0 and math.abs(x) < 1.8 and y > 3.0 and y < 6.0
			if not wTwarzy then
				czesc("Łuska", Vector3.new(0.62, 0.62, 0.16), CFrame.new(x, y, z) * CFrame.Angles(0, a, 0) * CFrame.Angles(math.rad(-ry * 55), 0, 0) * RZ(45), ZLOTY_C)
			end
		end
	end
	-- buzia: oczy patrzą znad okularów zsuniętych na czubek nosa, brwi w górze, uśmieszek na bok
	for _, s in ipairs({ -1, 1 }) do
		oczko(s * 0.85, 4.85, 2.02, 0.44, C(96, 54, 36))
		B("Brew", 0.7, 0.14, 0.14, s * 0.85, 5.62, 1.84, TUSZ, RZ(s * -8))
		K("Rumieniec", 0.62, 0.36, 0.2, s * 1.5, 3.85, 1.74, C(255, 150, 140))
		W("Oprawka okularów", 1.2, 0.1, s * 0.8, 4.3, 2.14, CZERW, RX(90))
		W("Szkło okularów", 0.98, 0.16, s * 0.8, 4.3, 2.2, C(40, 40, 58), RX(90))
		B("Błysk szkła", 0.26, 0.09, 0.05, s * 0.8 - 0.18, 4.45, 2.3, BIALY, RZ(35))
		B("Zausznik", 0.12, 0.12, 2.0, s * 1.78, 4.4, 1.2, CZERW, CFrame.Angles(0, math.rad(s * 20), 0))
	end
	B("Mostek okularów", 0.5, 0.16, 0.16, 0, 4.36, 2.26, CZERW)
	B("Uśmiech", 1.5, 0.5, 0.12, 0.05, 3.3, 2.27, TUSZ, RZ(5))
	B("Zęby", 1.3, 0.3, 0.12, 0.05, 3.3, 2.33, BIALY, RZ(5))
	B("Uśmiech kącik", 0.42, 0.14, 0.13, 0.9, 3.5, 2.2, TUSZ, RZ(40))
	Ko("Korona", function()
		local ZIELENIE = { ZIEL, ZIEL_C, ZIEL_J }
		for i, q in ipairs({ { 0, 0, 4.4 }, { -16, 10, 3.9 }, { 16, -10, 3.9 }, { -34, -8, 3.3 }, { 34, 8, 3.3 }, { -10, 34, 3.2 }, { 10, -34, 3.2 }, { -52, 4, 2.5 }, { 52, -4, 2.5 } }) do
			local cf = CFrame.new(0, 6.7, 0) * RZ(q[1]) * RX(q[2]) * CFrame.new(0, q[3] / 2, 0)
			czesc("Liść korony", Vector3.new(1.05, q[3], 0.5), cf, ZIELENIE[i % 3 + 1], "kula")
		end
		-- żart: parasolka do drinków wetknięta w liście
		czesc("Patyczek parasolki", Vector3.new(0.12, 2.6, 0.12), CFrame.new(1.5, 8.6, 0.6) * RZ(-25), C(214, 180, 130))
		czesc("Parasolka", Vector3.new(2.5, 0.7, 2.5), CFrame.new(2.03, 9.7, 0.6) * RZ(-25), C(255, 120, 170), "kula")
		for i = 0, 3 do
			czesc("Parasolka pasek", Vector3.new(0.28, 0.5, 1.3), CFrame.new(2.03, 9.7, 0.6) * RZ(-25) * CFrame.Angles(0, i * math.pi / 2 + 0.4, 0) * CFrame.new(0, 0.1, 0.62), BIALY, "kula")
		end
		czesc("Parasolka czubek", Vector3.new(0.3, 0.3, 0.3), CFrame.new(2.2, 10.08, 0.6), C(255, 226, 110), "kula")
	end)
	-- listki-rączki: jedna macha, druga trzyma kubek soku ze słomką
	Ko("RekaP", function()
		czesc("Rączka", Vector3.new(0.6, 2.2, 1.0), CFrame.new(-2.9, 5.1, 0.2) * RZ(38), ZIEL, "kula")
	end)
	Ko("RekaL", function()
		czesc("Rączka", Vector3.new(0.6, 2.0, 1.0), CFrame.new(2.8, 3.95, 0.8) * RZ(-72), ZIEL, "kula")
		W("Kubek", 1.05, 1.35, 3.65, 4.0, 1.15, C(255, 244, 214))
		W("Kubek pasek", 1.08, 0.3, 3.65, 3.8, 1.15, C(120, 200, 230))
		W("Sok", 0.9, 0.16, 3.65, 4.64, 1.15, C(255, 170, 60))
		B("Słomka", 0.12, 1.5, 0.12, 3.87, 5.15, 1.15, CZERW, RZ(-16))
		K("Plasterek cytryny", 0.75, 0.75, 0.14, 3.2, 4.72, 1.35, C(255, 226, 110))
	end)
end
m.WorldPivot = o

------------------------------------------------------------ Lazy Sloth — niepospolity: śpi na stojąco
nowyPet("Lazy Sloth", 1, C(107, 214, 107), "UNCOMMON · JUNGLE EGG", -24)
m:SetAttribute("BobAmp", 0.07)
m:SetAttribute("BobV", 1.1)
m:SetAttribute("Kolys", 3)
do
	local BRAZ, BRAZ_C, BRAZ_J, KREM, MASKA, ZIEL, ZIEL_C, TUSZ = C(160, 122, 90), C(122, 90, 66), C(190, 154, 120), C(236, 218, 188), C(84, 60, 48), C(86, 170, 74), C(58, 130, 58), C(50, 36, 30)
	for _, s in ipairs({ -1, 1 }) do
		Ko(if s == 1 then "NogaL" else "NogaP", function()
			K("Noga", 1.4, 1.6, 1.5, s * 1.0, 0.8, 0, BRAZ_C)
			K("Stopa", 1.5, 0.55, 1.8, s * 1.0, 0.28, 0.35, BRAZ_C)
			for k = -1, 1 do
				B("Pazur stopy", 0.2, 0.24, 0.6, s * 1.0 + k * 0.36, 0.22, 1.3, KREM)
			end
		end)
	end
	K("Tułów", 4.0, 3.9, 3.5, 0, 2.95, 0, BRAZ)
	K("Brzuch", 2.8, 2.7, 1.0, 0, 2.75, 1.42, BRAZ_J)
	K("Kępka futra", 1.1, 0.8, 0.5, 0, 4.1, 1.5, BRAZ_J)
	K("Grzbiet", 3.0, 2.6, 2.0, 0, 3.6, -0.95, BRAZ_C)
	for i = -1, 1 do
		K("Kudeł grzbietu", 0.7, 1.1, 0.5, i * 0.9, 3.3 - math.abs(i) * 0.2, -1.95, BRAZ, RX(-14))
	end
	-- szalik z liany (z arkusza)
	for i = 0, 7 do
		local a = i * math.pi / 4
		czesc("Liana", Vector3.new(0.9, 0.62, 0.9), CFrame.new(math.sin(a) * 1.75, 4.7, 0.35 + math.cos(a) * 1.6), if i % 2 == 0 then ZIEL else ZIEL_C, "kula")
	end
	B("Liana koniec", 0.5, 1.3, 0.3, -1.0, 3.95, 1.85, ZIEL, RZ(12))
	K("Listek liany", 0.75, 0.42, 0.3, -1.15, 3.25, 1.9, ZIEL_C, RZ(30))
	Ko("Glowa", function()
		K("Głowa", 4.4, 3.6, 3.6, 0, 6.2, 0.8, BRAZ)
		K("Twarz", 3.4, 2.8, 1.0, 0, 6.05, 2.12, KREM)
		for _, s in ipairs({ -1, 1 }) do
			czesc("Opaska oka", Vector3.new(1.6, 0.9, 0.45), CFrame.new(s * 1.0, 6.3, 2.5) * RZ(s * -20), MASKA, "kula")
			K("Rumieniec", 0.6, 0.36, 0.2, s * 1.45, 5.55, 2.42, C(255, 160, 150))
			K("Ucho", 0.8, 0.8, 0.5, s * 2.15, 6.9, 0.8, BRAZ_C)
			B("Uśmiech kącik", 0.32, 0.11, 0.11, s * 0.5, 5.37, 2.5, TUSZ, RZ(s * 35))
		end
		-- jedno oko śpi (łuk), drugie półprzymknięte — czuwa nawet przez sen
		B("Oko zamknięte", 0.6, 0.12, 0.12, -1.0, 6.24, 2.74, KREM)
		B("Oko zamknięte", 0.3, 0.12, 0.12, -1.4, 6.32, 2.7, KREM, RZ(-40))
		B("Oko zamknięte", 0.3, 0.12, 0.12, -0.6, 6.32, 2.74, KREM, RZ(40))
		K("Oko", 0.62, 0.38, 0.2, 1.0, 6.26, 2.72, BIALY)
		K("Źrenica", 0.28, 0.28, 0.14, 1.06, 6.22, 2.82, TUSZ)
		B("Powieka", 0.8, 0.2, 0.24, 1.0, 6.46, 2.74, MASKA, RZ(-6))
		K("Nos", 0.75, 0.5, 0.45, 0, 5.78, 2.62, TUSZ)
		B("Uśmiech", 0.8, 0.11, 0.11, 0, 5.3, 2.54, TUSZ)
		K("Ślinka", 0.24, 0.55, 0.2, 0.5, 4.98, 2.5, C(170, 220, 255)) -- żart: ślini się przez sen
		-- szlafmyca w paski, opadająca na bok, z pomponem i gwiazdkami
		local sm = CFrame.new(0, 7.75, 0.7)
		local NIEB, JASNY = C(90, 130, 220), C(240, 240, 250)
		czesc("Szlafmyca brzeg", Vector3.new(3.5, 0.7, 3.4), sm, BIALY, "kula")
		czesc("Szlafmyca", Vector3.new(3.0, 1.7, 2.9), sm * CFrame.new(0, 0.65, 0), NIEB, "kula")
		czesc("Szlafmyca", Vector3.new(2.2, 1.5, 2.1), sm * CFrame.new(-0.7, 1.5, 0) * RZ(30), JASNY, "kula")
		czesc("Szlafmyca", Vector3.new(1.5, 1.35, 1.4), sm * CFrame.new(-1.65, 1.95, 0) * RZ(60), NIEB, "kula")
		czesc("Szlafmyca", Vector3.new(1.0, 1.1, 1.0), sm * CFrame.new(-2.5, 1.75, 0) * RZ(100), JASNY, "kula")
		czesc("Pompon", Vector3.new(1.05, 1.05, 1.05), sm * CFrame.new(-3.1, 1.2, 0), BIALY, "kula")
		for _, q in ipairs({ { 0.7, 0.8, 1.32 }, { -0.5, 1.05, 1.22 }, { 0.1, 0.55, 1.42 } }) do
			czesc("Gwiazdka szlafmycy", Vector3.new(0.34, 0.34, 0.16), sm * CFrame.new(q[1], q[2], q[3]) * RZ(45), C(255, 226, 110))
		end
	end)
	Ko("Kwiat", function() -- kwiat za uchem (z arkusza)
		K("Kwiat", 1.0, 1.0, 0.5, 2.25, 7.0, 1.3, C(230, 60, 60))
		K("Kwiat środek", 0.4, 0.4, 0.3, 2.3, 7.02, 1.55, C(255, 226, 110))
	end)
	-- jedna ręka zwisa do ziemi, z trzema długimi pazurami
	Ko("RekaP", function()
		W("Ramię", 1.25, 3.9, -2.55, 2.8, 0.3, BRAZ, RZ(-7))
		K("Dłoń", 1.45, 1.0, 1.5, -2.75, 0.75, 0.5, BRAZ_C)
		for k = -1, 1 do
			B("Pazur", 0.26, 0.3, 0.9, -2.75 + k * 0.42, 0.32, 1.35, KREM, RX(18))
		end
	end)
	-- druga tuli poduszkę w paski
	local pd = CFrame.new(1.2, 2.9, 1.85) * RZ(-12)
	czesc("Poduszka", Vector3.new(2.9, 2.2, 1.1), pd, BIALY, "kula")
	for _, q in ipairs({ { -1, -1 }, { -1, 1 }, { 1, -1 }, { 1, 1 } }) do
		czesc("Róg poduszki", Vector3.new(0.6, 0.6, 0.45), pd * CFrame.new(q[1] * 1.15, q[2] * 0.85, 0), BIALY, "kula")
	end
	for i = -1, 1 do
		czesc("Pasek poduszki", Vector3.new(0.2, 1.7 - math.abs(i) * 0.3, 0.12), pd * CFrame.new(i * 0.75, 0, 0.5 - math.abs(i) * 0.08), C(150, 200, 255))
	end
	Ko("RekaL", function()
		W("Ramię", 1.25, 2.7, 2.45, 3.4, 1.0, BRAZ, RZ(18) * RX(-32))
		K("Dłoń", 1.4, 1.0, 1.3, 2.0, 2.35, 2.45, BRAZ_C)
		for k = -1, 1 do
			B("Pazur", 0.24, 0.75, 0.26, 1.6 + k * 0.36, 2.3, 2.95, KREM, RZ(62))
		end
	end)
	-- „Z z z” unoszące się znad głowy (ruch nadaje skrypt)
	efekt = true
	for i = 0, 2 do
		local kotwica = A(B("Zzz", 0.2, 0.2, 0.2, 2.2 + i * 0.5, 8.6 + i, 1.5, BIALY, nil, nil, 1), "zzz", i)
		local bb = Instance.new("BillboardGui")
		bb.Size, bb.LightInfluence, bb.Adornee = UDim2.fromScale(1.5, 1.5), 0, kotwica
		local l = Instance.new("TextLabel")
		l.BackgroundTransparency, l.TextScaled, l.FontFace = 1, true, LUCKIEST
		l.Size, l.Text, l.TextColor3 = UDim2.fromScale(1, 1), "Z", BIALY
		local st = Instance.new("UIStroke")
		st.Thickness, st.Color = 2, C(60, 90, 180)
		st.Parent = l
		l.Parent = bb
		bb.Parent = kotwica
	end
end
m.WorldPivot = o

------------------------------------------------------------ Toucanet — rzadki: odkrywca z dziobem na kółku
nowyPet("Toucanet", 2, C(79, 179, 255), "RARE · JUNGLE EGG", -30)
o = o * CFrame.new(0, 0, -0.6) -- dziób z podpórką sięga do przodu: pet stoi ciut bliżej tyłu postumentu
do
	local CZARNY, SZARY, KREM, TURKUS, NIEB, ZIEL, POMAR, CZERW, KHAKI, DREWNO, ZOLTY = C(40, 40, 50), C(70, 72, 86), C(246, 232, 196), C(64, 214, 206), C(70, 150, 230), C(110, 200, 80), C(250, 150, 50), C(230, 70, 60), C(214, 190, 140), C(150, 110, 70), C(255, 214, 74)
	for _, s in ipairs({ -1, 1 }) do
		Ko(if s == 1 then "NogaL" else "NogaP", function()
			W("Noga", 0.65, 1.7, s * 0.85, 0.95, 0, NIEB)
			K("Stopa", 1.4, 0.5, 1.7, s * 0.85, 0.25, 0.35, NIEB)
			for k = -1, 1 do
				K("Palec", 0.4, 0.36, 0.7, s * 0.85 + k * 0.42, 0.2, 1.05, NIEB)
			end
		end)
		Ko(if s == 1 then "SkrzydloL" else "SkrzydloP", function()
			czesc("Skrzydło", Vector3.new(0.9, 2.7, 2.1), CFrame.new(s * 2.1, 3.7, -0.1) * RZ(s * 10), SZARY, "kula")
			czesc("Skrzydło koniec", Vector3.new(0.7, 0.8, 1.3), CFrame.new(s * 2.32, 2.5, -0.1), TURKUS, "kula")
		end)
	end
	K("Tułów", 4.0, 4.3, 3.7, 0, 3.7, 0, CZARNY)
	K("Śliniaczek", 2.8, 2.7, 1.0, 0, 3.95, 1.5, KREM)
	for i = -1, 1 do
		czesc("Śliniaczek ząbek", Vector3.new(0.7, 0.7, 0.2), CFrame.new(i * 0.78, 2.78, 1.52) * RZ(45), KREM)
	end
	Ko("Ogon", function()
		for i = -1, 1 do
			czesc("Pióro ogona", Vector3.new(0.8, 0.4, 2.0), CFrame.new(i * 0.6, 2.7, -2.1) * CFrame.Angles(math.rad(25), math.rad(i * -16), 0), if i == 0 then TURKUS else CZARNY, "kula")
		end
	end)
	-- plecak odkrywcy ze zwiniętą mapą (widać go, gdy pet idzie przed graczem)
	B("Plecak", 2.0, 1.9, 0.9, 0, 4.1, -2.0, KHAKI)
	B("Klapa plecaka", 2.1, 0.7, 1.0, 0, 4.78, -2.0, DREWNO)
	K("Zapięcie plecaka", 0.34, 0.34, 0.2, 0, 4.5, -2.5, ZOLTY)
	W("Mapa", 0.5, 2.4, 0, 5.35, -2.0, KREM, RZ(90))
	B("Wstążka mapy", 0.2, 0.56, 0.56, 0, 5.35, -2.0, CZERW)
	GK("glowa", "Glowa", function()
		K("Głowa", 3.4, 3.1, 3.1, 0, 6.7, 0.3, CZARNY)
		for _, s in ipairs({ -1, 1 }) do
			K("Obwódka oka", 1.3, 1.35, 0.5, s * 0.98, 7.0, 1.45, TURKUS)
			oczko(s * 0.98, 7.0, 1.64, 0.42, C(60, 40, 30))
			A(K("Powieka", 1.05, 1.1, 0.72, s * 0.98, 7.0, 1.74, TURKUS, nil, nil, 1), "powieka")
		end
		-- hełm korkowy odkrywcy z kwiatem
		K("Hełm", 3.2, 2.0, 3.1, 0, 8.2, 0.3, KHAKI)
		W("Hełm rondo", 4.1, 0.25, 0, 7.75, 0.45, C(230, 210, 164))
		W("Hełm opaska", 3.25, 0.35, 0, 7.98, 0.3, DREWNO)
		K("Hełm guzik", 0.45, 0.3, 0.45, 0, 9.2, 0.3, DREWNO)
		K("Kwiat", 0.9, 0.9, 0.5, 1.35, 8.3, 1.3, CZERW)
		K("Kwiat środek", 0.36, 0.36, 0.3, 1.38, 8.32, 1.55, ZOLTY)
		Ko("Dziob", function()
			-- duży, ale krótszy i gładki dziób: zielona nasada, pomarańczowy środek, czerwony czubek, ciemna linia zamknięcia
			K("Dziób nasada", 2.05, 2.0, 1.3, 0, 6.3, 1.65, ZIEL)
			K("Dziób", 1.9, 1.85, 2.9, 0, 6.2, 2.55, POMAR)
			K("Dziób czubek", 1.45, 1.4, 1.3, 0, 5.98, 3.55, CZERW)
			K("Dziób połysk", 0.5, 0.3, 1.8, 0, 7.02, 2.4, ZOLTY)
			K("Dziób linia", 1.96, 0.14, 2.7, 0, 5.95, 2.6, C(120, 60, 30))
			-- żart: dziób jest tak ciężki, że jedzie na podpórce z kółkiem
			B("Widełki", 1.1, 0.2, 0.3, 0, 5.15, 3.5, DREWNO)
			B("Podpórka", 0.24, 3.8, 0.24, 0, 3.2, 3.5, DREWNO)
		end)
	end)
	Ko("Dziob", function()
		W("Kółko", 1.6, 0.45, 0, 0.8, 3.5, C(120, 84, 56), RZ(90))
		W("Kółko środek", 0.55, 0.5, 0, 0.8, 3.5, C(214, 180, 130), RZ(90))
		B("Widelec kółka", 0.9, 0.2, 0.2, 0, 1.3, 3.5, DREWNO)
	end)
end
m.WorldPivot = o

------------------------------------------------------------ Ruin Idol — epicki: lewitująca głowa bożka z ruin
nowyPet("Ruin Idol", 3, C(194, 123, 255), "EPIC · JUNGLE EGG", -22)
m:SetAttribute("BobAmp", 0)
m:SetAttribute("Kolys", 0)
do
	local KAM, KAM_C, KAM_J, TURKUS, MECH, LISC, LISC_C, ZLOTO = C(134, 136, 130), C(100, 102, 98), C(164, 166, 158), C(70, 236, 226), C(110, 170, 80), C(70, 150, 70), C(48, 112, 56), C(240, 190, 70)
	for _, s in ipairs({ -1, 1 }) do
		Ko(if s == 1 then "NogaL" else "NogaP", function()
			B("Noga", 1.2, 1.4, 1.4, s * 0.8, 0.7, 0, KAM_C)
			B("Stopa", 1.4, 0.5, 1.8, s * 0.8, 0.25, 0.25, KAM)
		end)
		Ko(if s == 1 then "RekaL" else "RekaP", function()
			B("Bark", 1.15, 0.8, 1.3, s * 2.1, 4.0, 0, KAM)
			B("Ramię", 0.95, 2.1, 1.1, s * 2.1, 2.75, 0, KAM_J)
			B("Bransoleta", 1.05, 0.3, 1.2, s * 2.1, 1.95, 0, ZLOTO)
			B("Pięść", 1.1, 0.9, 1.2, s * 2.1, 1.35, 0.1, KAM_C)
		end)
		K("Mech na barku", 0.9, 0.4, 0.9, s * 2.15, 4.45, -0.1, MECH)
	end
	B("Tułów", 3.2, 3.0, 2.3, 0, 2.9, 0, KAM)
	B("Pas", 3.3, 0.5, 2.4, 0, 1.65, 0, KAM_C)
	B("Klamra pasa", 0.9, 0.7, 0.2, 0, 1.65, 1.22, ZLOTO)
	A(B("Klejnot pasa", 0.4, 0.4, 0.12, 0, 1.65, 1.34, TURKUS, RZ(45), NEON), "puls", 2)
	-- świecąca runa na piersi i na plecach, liana przez ramię
	A(B("Runa piersi", 0.22, 1.0, 0.12, -0.28, 3.3, 1.2, TURKUS, RZ(25), NEON), "puls", 0)
	A(B("Runa piersi", 0.22, 1.0, 0.12, 0.28, 3.3, 1.2, TURKUS, RZ(-25), NEON), "puls", 0)
	A(B("Runa pleców", 0.22, 1.5, 0.12, 0, 3.1, -1.2, TURKUS, nil, NEON), "puls", 1)
	A(B("Runa pleców", 1.1, 0.22, 0.12, 0, 3.5, -1.2, TURKUS, nil, NEON), "puls", 1)
	A(B("Runa pleców", 0.7, 0.22, 0.12, 0, 2.6, -1.2, TURKUS, nil, NEON), "puls", 1)
	B("Liana", 0.45, 4.3, 0.3, 0, 3.0, 1.24, LISC, RZ(42))
	for i, q in ipairs({ { -1.2, 4.2 }, { 0.2, 2.9 }, { 1.3, 1.8 } }) do
		K("Listek liany", 0.8, 0.45, 0.3, q[1], q[2], 1.42, if i % 2 == 0 then LISC else LISC_C, RZ(-30))
	end
	-- żart: tabliczka muzealna na sznurku
	Ko("RekaL", function()
		B("Sznurek", 0.08, 0.9, 0.08, 2.1, 1.0, 0.75, C(214, 180, 130))
		local tabliczka = B("Tabliczka", 1.7, 1.1, 0.1, 2.15, 0.6, 0.85, C(250, 240, 214), RZ(-8))
		local sg = Instance.new("SurfaceGui")
		sg.Face, sg.SizingMode, sg.PixelsPerStud, sg.LightInfluence = Enum.NormalId.Back, Enum.SurfaceGuiSizingMode.PixelsPerStud, 60, 0
		local tl = Instance.new("TextLabel")
		tl.BackgroundTransparency, tl.TextScaled, tl.FontFace = 1, true, LUCKIEST
		tl.Size, tl.Position = UDim2.fromScale(0.9, 0.9), UDim2.fromScale(0.05, 0.05)
		tl.Text, tl.TextColor3 = "DO NOT\nTOUCH", C(200, 50, 50)
		tl.Parent = sg
		sg.Parent = tabliczka
		B("Tabliczka napis", 1.2, 0.14, 0.04, 2.15, 0.78, 0.92, C(200, 50, 50), RZ(-8))
		B("Tabliczka napis", 1.0, 0.14, 0.04, 2.13, 0.45, 0.92, C(200, 50, 50), RZ(-8))
	end)
	-- poduszka mocy, na której unosi się głowa
	local poduszka = A(W("Poduszka mocy", 2.4, 0.14, 0, 4.75, 0, TURKUS, nil, NEON), "puls", 1)
	poduszka.Transparency, poduszka.CastShadow = 0.35, false
	swiatlo(poduszka, TURKUS, 6, 0.5)
	local pyl = Instance.new("ParticleEmitter")
	pyl.Rate, pyl.Lifetime, pyl.Speed = 7, NumberRange.new(0.8, 1.3), NumberRange.new(0.3, 1)
	pyl.SpreadAngle, pyl.EmissionDirection = Vector2.new(180, 180), Enum.NormalId.Right
	pyl.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.3), NumberSequenceKeypoint.new(1, 0) })
	pyl.Color, pyl.LightEmission = ColorSequence.new(TURKUS), 1
	pyl.Parent = poduszka
	GK("glowa", "Glowa", function()
		B("Głowa", 4.8, 3.6, 3.5, 0, 7.0, 0, KAM_J)
		B("Szczęka", 3.6, 0.5, 3.0, 0, 5.05, 0, KAM)
		B("Czoło", 5.0, 0.7, 3.7, 0, 8.55, 0, KAM)
		B("Opaska czoła", 5.06, 0.26, 3.76, 0, 8.2, 0, ZLOTO)
		B("Łuk brwiowy", 4.4, 0.5, 0.5, 0, 7.9, 1.75, KAM_C)
		for _, s in ipairs({ -1, 1 }) do
			B("Oczodół", 1.4, 1.1, 0.2, s * 1.1, 7.2, 1.72, KAM_C)
			local oko = A(B("Oko", 1.05, 0.75, 0.2, s * 1.1, 7.2, 1.8, TURKUS, nil, NEON), "oko", s)
			swiatlo(oko, TURKUS, 5, 0.4)
			B("Ucho", 0.7, 1.7, 1.3, s * 2.7, 7.0, 0, KAM)
			W("Kolczyk", 0.9, 0.2, s * 2.95, 6.0, 0.1, ZLOTO, RZ(90))
			K("Wąs z mchu", 1.5, 0.6, 0.6, s * 0.85, 6.1, 1.95, MECH, RZ(s * -14)) -- żart
			A(B("Pęknięcie świecące", 0.1, 0.9, 0.06, s * 1.95, 6.1, 1.77, TURKUS, RZ(s * 22), NEON), "puls", 4)
		end
		B("Nos", 0.8, 1.4, 0.8, 0, 6.6, 1.95, KAM)
		B("Usta", 2.4, 0.55, 0.2, 0, 5.7, 1.72, KAM_C)
		for _, x in ipairs({ -0.84, -0.28, 0.28, 0.84 }) do
			B("Ząb", 0.42, 0.4, 0.2, x, 5.74, 1.8, KAM_J)
		end
		K("Mech", 1.6, 0.5, 1.4, -1.6, 8.95, 0.8, MECH)
		K("Mech", 1.0, 0.4, 1.0, 1.9, 8.9, -0.6, MECH)
		K("Mech", 1.8, 1.2, 0.5, 0.9, 6.3, -1.75, MECH)
		for i = -1, 1 do
			A(B("Runa czoła", 0.5, 0.14, 0.1, i * 0.95, 8.6, 1.88, TURKUS, nil, NEON), "puls", i + 3)
			A(B("Runa czoła", 0.14, 0.42, 0.1, i * 0.95, 8.6, 1.88, TURKUS, nil, NEON), "puls", i + 3)
		end
		-- spirala wyryta z tyłu głowy (widać ją, gdy pet idzie przed graczem)
		A(B("Runa potylicy", 1.6, 0.2, 0.1, 0, 7.6, -1.78, TURKUS, nil, NEON), "puls", 5)
		A(B("Runa potylicy", 0.2, 1.4, 0.1, -0.8, 7.0, -1.78, TURKUS, nil, NEON), "puls", 5)
		A(B("Runa potylicy", 1.1, 0.2, 0.1, -0.25, 6.4, -1.78, TURKUS, nil, NEON), "puls", 5)
		A(B("Runa potylicy", 0.2, 0.8, 0.1, 0.3, 6.7, -1.78, TURKUS, nil, NEON), "puls", 5)
		Ko("Pioropusz", function() -- pióropusz z liści z czerwonymi końcami i różowym kwiatkiem
			for i, q in ipairs({ { 0, 3.6 }, { -20, 3.2 }, { 20, 3.2 }, { -40, 2.7 }, { 40, 2.7 }, { -58, 2.1 }, { 58, 2.1 } }) do
				local cf = CFrame.new(0, 8.8, -0.3) * RZ(q[1]) * CFrame.new(0, q[2] / 2, 0)
				czesc("Liść pióropusza", Vector3.new(1.0, q[2], 0.4), cf, if i % 2 == 1 then LISC else LISC_C, "kula")
				czesc("Koniec pióra", Vector3.new(0.7, 0.9, 0.42), cf * CFrame.new(0, q[2] / 2 - 0.35, 0), if i % 2 == 1 then C(240, 90, 60) else C(250, 170, 60), "kula")
			end
			K("Kwiat", 1.0, 1.0, 0.5, -0.5, 9.3, 0.35, C(255, 150, 200))
			K("Kwiat środek", 0.4, 0.4, 0.3, -0.5, 9.3, 0.6, C(255, 226, 110))
		end)
	end)
	-- EFEKTY EPICKIEGO PETA (mniejsze niż u legendarnego): cztery kamienie z runami krążące wokół głowy
	efekt = true
	for i = 0, 3 do
		local a = i * math.pi / 2
		for cz = 1, 2 do
			local c = if cz == 1
				then czesc("Kamień runiczny", Vector3.new(0.9, 1.1, 0.5), CFrame.new(math.sin(a) * 3.9, 7, math.cos(a) * 3.9) * CFrame.Angles(0, a, 0), KAM)
				else czesc("Runa kamienia", Vector3.new(0.4, 0.6, 0.1), CFrame.new(math.sin(a) * 4.18, 7, math.cos(a) * 4.18) * CFrame.Angles(0, a, 0), TURKUS, nil, NEON)
			A(c, "orbita", i)
			c:SetAttribute("R", 3.9)
			c:SetAttribute("Y", 7)
			c:SetAttribute("V", 0.9)
			c:SetAttribute("Ile", 4)
			c:SetAttribute("Fala", 0.35)
			c:SetAttribute("Z0", 0)
			if cz == 2 then
				c:SetAttribute("Przes", Vector3.new(0, 0, 0.28))
			end
		end
	end
	-- mały krąg run pod stopami i fala po pełnym obrocie głowy
	local krag = A(W("Krąg run", 5.2, 0.08, 0, 0.05, 0, TURKUS, nil, NEON), "krag")
	krag.Transparency, krag.CastShadow = 0.8, false
	local fala = A(W("Fala", 1.5, 0.08, 0, 0.1, 0, TURKUS, nil, NEON), "fala")
	fala.Transparency, fala.CastShadow = 1, false
	fala:SetAttribute("Zasieg", 6.5)
end
m.WorldPivot = o

------------------------------------------------------------ Jaguar Cub — legendarny: mały król dżungli
nowyPet("Jaguar Cub", 4, C(255, 194, 61), "LEGENDARY · JUNGLE EGG", -26)
m:SetAttribute("BobAmp", 0.08)
m:SetAttribute("Kolys", 5)
do
	local ZLOTY, ZLOTY_C, KREM, CZARNY, TURKUS, ROZ, LISC, LISC_C, TUSZ = C(246, 172, 58), C(214, 136, 40), C(255, 238, 206), C(40, 34, 36), C(64, 224, 214), C(255, 150, 190), C(86, 170, 74), C(52, 120, 60), C(56, 36, 30)
	-- rozeta: czarna plama ze świecącym turkusowym środkiem (środki świecą falą od głowy do ogona)
	local function rozeta(p: Vector3, srodekBryly: Vector3, nr: number, wielkosc: number?)
		local w = wielkosc or 1
		local na = (p - srodekBryly).Unit
		czesc("Rozeta", Vector3.new(1.15, 1.15, 1.15) * w, CFrame.new(p - na * 0.2 * w), CZARNY, "kula")
		A(czesc("Rozeta środek", Vector3.new(0.62, 0.62, 0.62) * w, CFrame.new(p + na * 0.16 * w), TURKUS, "kula", NEON), "rozeta", nr)
	end
	-- cztery grube łapy; prawa przednia robi zamach przy skoku (grupa „lapa”)
	for _, q in ipairs({ { 1, 1.5, "LapaPrzodL" }, { -1, 1.5, "LapaPrzodP" }, { 1, -1.7, "LapaTylL" }, { -1, -1.7, "LapaTylP" } }) do
		local function noga()
			W("Noga", 1.15, 2.3, q[1] * 1.0, 1.35, q[2], if q[2] > 0 then ZLOTY else ZLOTY_C)
			K("Łapa", 1.5, 0.72, 1.7, q[1] * 1.0, 0.36, q[2] + 0.25, KREM)
			for k = -1, 1, 2 do
				B("Palec", 0.08, 0.32, 0.3, q[1] * 1.0 + k * 0.25, 0.32, q[2] + 1.0, ZLOTY_C)
			end
			rozeta(Vector3.new(q[1] * 1.56, 1.9, q[2]), Vector3.new(q[1] * 1.0, 1.9, q[2]), 5, 0.7)
		end
		if q[3] == "LapaPrzodP" then
			GK("lapa", q[3], noga)
		else
			Ko(q[3], noga)
		end
	end
	K("Tułów", 3.3, 3.1, 4.8, 0, 3.5, -0.2, ZLOTY)
	K("Brzuch", 2.3, 1.8, 3.6, 0, 2.75, 0, KREM)
	K("Pierś", 1.9, 2.0, 1.1, 0, 3.45, 1.95, KREM)
	K("Kępka na piersi", 0.7, 0.7, 0.45, 0, 4.2, 2.3, KREM, RZ(45))
	local ST = Vector3.new(0, 3.5, -0.2)
	for _, s in ipairs({ -1, 1 }) do
		rozeta(Vector3.new(s * 1.5, 3.9, 0.5), ST, 2)
		rozeta(Vector3.new(s * 1.5, 4.0, -1.1), ST, 3)
		rozeta(Vector3.new(s * 1.0, 4.55, -1.7), ST, 4, 0.85)
		rozeta(Vector3.new(s * 1.15, 3.6, -2.05), ST, 4, 0.85)
	end
	rozeta(Vector3.new(-0.55, 4.98, 0.55), ST, 2, 0.9)
	rozeta(Vector3.new(0.5, 5.02, -0.6), ST, 3, 0.9)
	rozeta(Vector3.new(-0.3, 4.75, -1.75), ST, 4, 0.8)
	GK("glowa", "Glowa", function()
		K("Głowa", 4.6, 3.9, 3.8, 0, 6.9, 1.9, ZLOTY)
		K("Pyszczek", 2.5, 1.6, 1.4, 0, 6.1, 3.45, KREM)
		K("Nos", 0.68, 0.48, 0.42, 0, 6.5, 4.1, C(200, 110, 110))
		K("Paszcza", 1.05, 0.8, 0.5, 0, 5.72, 3.86, C(150, 50, 60))
		K("Język", 0.62, 0.32, 0.4, 0, 5.5, 3.94, ROZ)
		local SG = Vector3.new(0, 6.9, 1.9)
		for _, s in ipairs({ -1, 1 }) do
			K("Policzek", 1.4, 1.2, 0.9, s * 2.05, 6.1, 2.5, KREM)
			K("Kosmyk policzka", 0.6, 0.42, 0.42, s * 2.5, 5.85, 2.35, KREM, RZ(s * 20))
			K("Kosmyk policzka", 0.5, 0.38, 0.38, s * 2.48, 6.4, 2.25, KREM, RZ(s * -15))
			B("Kieł", 0.17, 0.36, 0.17, s * 0.36, 5.96, 4.04, BIALY)
			for i = 0, 1 do
				B("Wąs", 0.95, 0.07, 0.07, s * 1.7, 6.2 - i * 0.28, 3.6, BIALY, RZ(s * (12 - i * 22)))
				K("Kropka wąsów", 0.14, 0.14, 0.1, s * (0.7 + i * 0.22), 6.12 - i * 0.2, 4.08 - i * 0.06, TUSZ)
			end
			oczko(s * 1.1, 7.3, 3.5, 0.6, TURKUS)
			A(K("Powieka", 1.34, 1.46, 0.9, s * 1.1, 7.3, 3.62, ZLOTY, nil, nil, 1), "powieka")
			B("Brew", 0.85, 0.17, 0.17, s * 1.1, 8.18, 3.5, TUSZ, RZ(s * -14)) -- zadziorna mina
			for _, u in ipairs({ K("Ucho", 1.6, 1.6, 0.75, s * 1.75, 8.65, 1.7, CZARNY), K("Ucho środek", 0.95, 0.95, 0.5, s * 1.75, 8.65, 1.97, ROZ) }) do
				A(u, "ucho", s)
				u:SetAttribute("Os", Vector3.new(s * 1.4, 8.2, 1.7))
			end
			rozeta(Vector3.new(s * 1.0, 8.4, 2.6), SG, 1, 0.8)
			rozeta(Vector3.new(s * 1.6, 7.3, 0.6), SG, 1, 0.8)
		end
		rozeta(Vector3.new(0, 7.2, 0.02), SG, 1, 0.9)
		-- wianek z kwiatów
		for i = 0, 8 do
			local a = i * 2 * math.pi / 9
			local x, z = math.sin(a) * 1.65, 1.8 + math.cos(a) * 1.5
			K("Liść wianka", 1.05, 0.48, 0.75, x, 8.52, z, if i % 2 == 0 then LISC else LISC_C, CFrame.Angles(0, a, 0))
			if i % 3 ~= 1 then
				K("Kwiat wianka", 0.8, 0.62, 0.8, x * 1.05, 8.8, z, if i % 2 == 0 then ROZ else BIALY)
				K("Kwiat wianka środek", 0.32, 0.32, 0.32, x * 1.05, 9.04, z, C(255, 226, 110))
			end
		end
	end)
	-- ogon w paski, owinięty lianą, z kwiatkiem na końcu (grupa „ogon”: macha)
	G("ogon", function()
		local punkty = { Vector3.new(0, 4.0, -2.5), Vector3.new(0, 4.7, -3.4), Vector3.new(0.1, 5.7, -4.0), Vector3.new(0.3, 6.8, -4.1), Vector3.new(0.6, 7.7, -3.7) }
		for i, p in ipairs(punkty) do
			Ko(if i <= 3 then "Ogon" else "OgonKoniec", function()
				czesc("Ogon", Vector3.new(1.0, 1.0, 1.0), CFrame.new(p), if i % 2 == 0 then CZARNY else ZLOTY, "kula")
				if i < #punkty then
					local n = punkty[i + 1]
					czesc("Ogon", Vector3.new(0.9, 0.9, (n - p).Magnitude), CFrame.lookAt((p + n) / 2, n), ZLOTY)
					czesc("Liana ogona", Vector3.new(1.15, 1.15, 0.26), CFrame.lookAt((p + n) / 2, n), LISC, "kula")
				end
			end)
		end
		Ko("OgonKoniec", function()
			K("Ogon koniec", 0.95, 0.95, 0.95, 0.9, 8.2, -3.1, CZARNY)
			K("Kwiat ogona", 0.95, 0.5, 0.95, 1.05, 8.66, -2.95, ROZ)
			K("Kwiat ogona środek", 0.38, 0.38, 0.38, 1.08, 8.92, -2.92, C(255, 226, 110))
		end)
	end)
	-- żart: ryk „ROAR!”, a po nim ciche „mew”
	dymek(0, "ROAR!", C(232, 69, 44), 3.4, 10.8, 2.4, 7.5)
	dymek(1, "mew", C(47, 155, 232), 2.8, 9.2, 3.6, 3.6)

	-- EFEKTY LEGENDARNEGO PETA
	efekt = true
	-- 1. krąg mocy pod łapami z unoszącymi się iskrami i fala światła po lądowaniu
	local krag = A(W("Krąg mocy", 7.0, 0.1, 0, 0.05, 0, C(110, 236, 214), nil, NEON), "krag")
	krag.Transparency, krag.CastShadow = 0.74, false
	local iskry = Instance.new("ParticleEmitter")
	iskry.Rate, iskry.Lifetime, iskry.Speed = 16, NumberRange.new(1.8, 2.8), NumberRange.new(1.5, 3)
	iskry.EmissionDirection, iskry.SpreadAngle = Enum.NormalId.Right, Vector2.new(12, 12) -- oś walca: w górę
	iskry.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.1), NumberSequenceKeypoint.new(0.3, 0.4), NumberSequenceKeypoint.new(1, 0) })
	iskry.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.2), NumberSequenceKeypoint.new(1, 1) })
	iskry.Color, iskry.LightEmission = ColorSequence.new(C(255, 226, 130), C(110, 236, 214)), 1
	iskry.Parent = krag
	local fala = A(W("Fala światła", 1.5, 0.08, 0, 0.12, 0, C(200, 255, 240), nil, NEON), "fala")
	fala.Transparency, fala.CastShadow = 1, false
	fala:SetAttribute("Zasieg", 7.8)
	-- 2. świecące tropy łap dookoła, zapalające się po kolei
	for i = 0, 7 do
		local a = i * math.pi / 4 + 0.39
		local cf = CFrame.new(math.sin(a) * 3.45, 0.13, math.cos(a) * 3.45) * CFrame.Angles(0, a + math.pi / 2, 0)
		local trop = A(czesc("Trop", Vector3.new(0.55, 0.08, 0.5), cf, TURKUS, "kula", NEON, 0.85), "trop", i)
		trop.CastShadow = false
		for k = -1, 1 do
			local palec = A(czesc("Trop palec", Vector3.new(0.22, 0.08, 0.22), cf * CFrame.new(k * 0.24, 0, -0.38 + math.abs(k) * 0.08), TURKUS, "kula", NEON, 0.85), "trop", i)
			palec.CastShadow = false
		end
	end
	-- 3. dżungla rośnie wokół niego: paprocie i kwiaty (kwiaty falują i rosną po ryku)
	for i = 0, 9 do
		local a = i * math.pi / 5 + 0.1
		local r = if i % 2 == 0 then 2.85 else 2.5
		local x, z = math.sin(a) * r, math.cos(a) * r
		if i % 2 == 0 then
			for k = -1, 1 do
				czesc("Paproć", Vector3.new(0.3, 1.3, 0.5), CFrame.new(x, 0.1, z) * CFrame.Angles(0, a, 0) * RZ(k * 32) * CFrame.new(0, 0.6, 0), if k == 0 then LISC else LISC_C, "kula")
			end
		else
			B("Łodyżka", 0.14, 0.6, 0.14, x, 0.3, z, LISC)
			A(K("Kwiat", 0.65, 0.42, 0.65, x, 0.7, z, if i % 4 == 1 then ROZ else C(255, 170, 70)), "kwiat", i)
			A(K("Kwiat środek", 0.26, 0.26, 0.26, x, 0.86, z, C(255, 240, 170)), "kwiat", i)
		end
	end
	-- 4. snopy zielonozłotego światła z góry — za plecami peta, żeby nie wybielały go od przodu
	for i, q in ipairs({ { -2.6, -1.2, 8 }, { 2.4, -1.8, -6 }, { 0.2, -2.9, 3 } }) do
		local snop = A(W("Snop światła", 1.6, 15, q[1], 8, q[2], C(226, 255, 200), RZ(q[3]), NEON), "snop", i)
		snop.Transparency, snop.CastShadow = 0.93, false
	end
	-- 5. cztery świetliki na pochylonych orbitach
	for i = 0, 3 do
		local a = i * math.pi / 2
		local sw = A(K("Świetlik", 0.5, 0.5, 0.5, math.sin(a) * 4.3, 5 + i, math.cos(a) * 4.3, C(226, 255, 130), nil, NEON), "duszek", i)
		sw.CastShadow = false
		sw:SetAttribute("Ile", 4)
		swiatlo(sw, C(214, 255, 130), 4, 0.35)
		local slad = Instance.new("ParticleEmitter")
		slad.Rate, slad.Lifetime, slad.Speed = 14, NumberRange.new(0.6, 0.9), NumberRange.new(0, 0.2)
		slad.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.32), NumberSequenceKeypoint.new(1, 0) })
		slad.Color, slad.LightEmission, slad.LockedToPart = ColorSequence.new(C(214, 255, 130)), 1, false
		slad.Parent = sw
	end
	-- 6. wir liści wznoszący się spiralą
	for i = 0, 5 do
		local a = i * 1.05
		local lisc = A(K("Wirujący liść", 0.75, 0.14, 0.45, math.sin(a) * 2.8, 1 + i * 1.7, math.cos(a) * 2.8, if i % 2 == 0 then C(120, 210, 100) else C(255, 190, 80)), "wir", i)
		lisc.CastShadow = false
	end
end
m.WorldPivot = o

-- Skrypt ruchu (działa w Play). Każdy pet kołysze się w miejscu (atrybuty modelu BobAmp, BobV, Kolys). Części
-- z atrybutem G1 ruszają się grupą (głowa, ogon, łapa) według tabeli RUCHY dla danego peta; części z atrybutem Anim
-- mają ruch własny (efekty, mruganie, uszy). Położenia liczone względem miejsca zbudowania (rel w układzie peta).
local RUCH = [=[
local RunService = game:GetService("RunService")
local sin, cos, abs, rad, exp, clamp, pi = math.sin, math.cos, math.abs, math.rad, math.exp, math.clamp, math.pi
local I = CFrame.new()
local BIALY = Color3.new(1, 1, 1)
local function wokol(punkt, obrot) -- obrót wokół punktu w układzie peta
	return CFrame.new(punkt) * obrot * CFrame.new(-punkt)
end
local function pyk(f, a, b) -- dymek: wyskakuje w chwili a, znika w chwili b
	if f < a or f > b then
		return 0
	end
	local w = math.min((f - a) / 0.18, 1)
	return math.min(1.25 * w, 1 + 0.25 * (1 - w)) * math.min((b - f) / 0.15, 1)
end

local RUCHY = {}
RUCHY["Toucanet"] = function(t)
	return { g = { glowa = wokol(Vector3.new(0, 5.4, 0.2), CFrame.Angles(rad(2) * sin(t * 1.4), rad(4) * sin(t * 0.8), 0)) } }
end
-- epicki: głowa unosi się i rozgląda; co 7 s pełny obrót z błyskiem i małą falą
RUCHY["Ruin Idol"] = function(t)
	local f = t % 7
	local obrot, unies = 0, 0
	if f < 1 then
		obrot = 2 * pi * f * f * (3 - 2 * f)
		unies = 0.7 * sin(f * pi)
	end
	return {
		blysk = exp(-((f - 1) / 0.25) ^ 2),
		fala = clamp((f - 1) / 1.1, 0, 1),
		g = { glowa = CFrame.new(0, 0.22 * sin(t * 1.6) + unies, 0) * wokol(Vector3.new(0, 7, 0), CFrame.Angles(0, rad(10) * sin(t * 0.7) + obrot, rad(2) * sin(t * 1.1))) },
	}
end
-- legendarny: co 6 s przysiad, skok z zamachem łapą, lądowanie z falą, „ROAR!”, a potem „mew”
RUCHY["Jaguar Cub"] = function(t)
	local f = t % 6
	local dy, pochyl = 0, 0
	if f < 0.5 then
		dy = -0.45 * sin(f / 0.5 * pi / 2)
	elseif f < 1.1 then
		local u = (f - 0.5) / 0.6
		dy = 1.9 * 4 * u * (1 - u) - 0.45 * (1 - u)
		pochyl = -rad(12) * sin(u * pi)
	elseif f < 1.3 then
		dy = -0.2 * sin((f - 1.1) / 0.2 * pi)
	end
	local ryk = clamp((f - 1.1) / 0.15, 0, 1) * clamp((2.5 - f) / 0.3, 0, 1)
	return {
		cialo = CFrame.new(0, dy, 0) * CFrame.Angles(pochyl, 0, 0),
		blysk = exp(-((f - 1.15) / 0.22) ^ 2),
		fala = clamp((f - 1.1) / 1.4, 0, 1),
		kwiat = exp(-((f - 1.5) / 0.3) ^ 2),
		dymki = { [0] = pyk(f, 1.12, 2.5) * (1 + 0.05 * sin(t * 16)), [1] = pyk(f, 3.0, 4.3) },
		g = {
			glowa = wokol(Vector3.new(0, 5.4, 1.4), CFrame.Angles(rad(3) * sin(t * 1.3) - rad(16) * ryk, rad(9) * sin(t * 0.8) * (1 - ryk), rad(6) * sin(t * 1.1) * (1 - ryk))),
			ogon = wokol(Vector3.new(0, 4.0, -2.4), CFrame.Angles(0, rad(20) * sin(t * 2.4) + rad(12) * ryk * sin(t * 16), rad(8) * sin(t * 1.7))),
			lapa = wokol(Vector3.new(-1, 2.5, 1.5), CFrame.Angles(-rad(75) * sin(clamp((f - 0.5) / 0.7, 0, 1) * pi), 0, 0)),
		},
	}
end

local SWIECACE = { ["Oko"] = true, ["Poduszka mocy"] = true, ["Świetlik"] = true }
local lista = {}
for i, m in ipairs(script.Parent:WaitForChild("Pety"):GetChildren()) do
	if m:IsA("Model") then
		local p = { m = m, cf = m:GetPivot(), faza = i * 1.7, ruchome = {}, swiatla = {}, ruch = RUCHY[m.Name],
			bobAmp = m:GetAttribute("BobAmp") or 0.14, bobV = m:GetAttribute("BobV") or 2.4, kolys = m:GetAttribute("Kolys") or 9 }
		for _, d in ipairs(m:GetDescendants()) do
			if d:IsA("BasePart") and (d:GetAttribute("Anim") or d:GetAttribute("G1")) then
				local gui = d:FindFirstChildOfClass("BillboardGui")
				table.insert(p.ruchome, {
					p = d,
					rel = p.cf:ToObjectSpace(d.CFrame),
					anim = d:GetAttribute("Anim") or "",
					nr = d:GetAttribute("Nr") or 0,
					g1 = d:GetAttribute("G1"),
					siatka = d:FindFirstChildOfClass("SpecialMesh"),
					rozmiar = d.Size,
					przezr = d.Transparency,
					kolor = d.Color,
					gui = gui,
					napis = gui and gui:FindFirstChildWhichIsA("TextLabel", true),
					skala = gui and gui:FindFirstChildWhichIsA("UIScale", true),
				})
			elseif d:IsA("PointLight") and SWIECACE[d.Parent.Name] then
				table.insert(p.swiatla, { l = d, moc = d.Brightness, faza = #p.swiatla * 1.3 })
			end
		end
		table.insert(lista, p)
	end
end

local t = 0
RunService.Heartbeat:Connect(function(dt)
	t += dt
	for _, p in ipairs(lista) do
		local st = if p.ruch then p.ruch(t) else nil
		local teraz = p.cf * CFrame.new(0, p.bobAmp * abs(sin(t * p.bobV + p.faza)), 0)
			* CFrame.Angles(0, rad(p.kolys) * sin(t * 1.1 + p.faza), rad(p.kolys / 3) * sin(t * 2 + p.faza))
		if st and st.cialo then
			teraz = teraz * st.cialo
		end
		p.m:PivotTo(teraz)
		local blysk, fala, kwiat = st and st.blysk or 0, st and st.fala or 0, st and st.kwiat or 0
		local mrugniecie = ((t + p.faza) % 3.4) < 0.13
		for _, r in ipairs(p.ruchome) do
			local a, nr = r.anim, r.nr
			local baza = teraz
			local T = if r.g1 and st and st.g then (st.g[r.g1] or I) else I
			local cf = nil
			if a == "powieka" then
				r.p.Transparency = if mrugniecie then 0 else 1
			elseif a == "ucho" then
				local drgniecie = math.max(0, sin(t * 0.8 + nr)) ^ 14 * sin(t * 34) * rad(16)
				T = T * wokol(r.p:GetAttribute("Os") or Vector3.zero, CFrame.Angles(0, 0, nr * rad(8) * sin(t * 1.5 + nr) + drgniecie))
			elseif a == "rozeta" then
				local w = clamp(0.5 + 0.5 * sin(t * 4 - nr * 1.1) + blysk, 0, 1)
				r.p.Color = r.kolor:Lerp(BIALY, 0.75 * w)
				if r.siatka then
					r.siatka.Scale = Vector3.one * (1 + 0.3 * w)
				end
			elseif a == "oko" then
				r.p.Color = r.kolor:Lerp(BIALY, clamp(0.2 + 0.2 * sin(t * 3) + blysk, 0, 1))
			elseif a == "puls" then
				r.p.Transparency = clamp(r.przezr + 0.25 + 0.25 * sin(t * 2.5 + nr) - 0.6 * blysk, 0, 1)
			elseif a == "kwiat" then
				local k = 1 + 0.2 * sin(t * 2.4 - nr * 0.63) + 0.7 * kwiat
				if r.siatka then
					r.siatka.Scale = Vector3.one * k
				end
				baza, T = p.cf, CFrame.new(0, (k - 1) * 0.25, 0)
			elseif a == "krag" then
				baza = p.cf
				r.p.Transparency = clamp(r.przezr + 0.08 * sin(t * 2.6) - 0.3 * blysk, 0, 1)
			elseif a == "fala" then
				baza = p.cf
				local srednica = 1.5 + ((r.p:GetAttribute("Zasieg") or 7.8) - 1.5) * fala
				r.p.Size = Vector3.new(r.rozmiar.X, srednica, srednica)
				r.p.Transparency = if fala <= 0 or fala >= 1 then 1 else 0.4 + 0.6 * fala
			elseif a == "snop" then
				baza = p.cf
				r.p.Transparency = clamp(r.przezr + 0.04 * sin(t * 1.3 + nr * 2.1) - 0.1 * blysk, 0, 1)
				T = wokol(Vector3.new(0, 15, 0), CFrame.Angles(0, 0, rad(3) * sin(t * 0.6 + nr * 2)))
			elseif a == "trop" then
				local zar = math.max(0, 1 - ((t * 3 - nr) % 8) / 2.5)
				baza = p.cf
				r.p.Transparency = clamp(0.88 - 0.78 * zar - 0.5 * blysk, 0, 1)
			elseif a == "orbita" then
				local ile = r.p:GetAttribute("Ile") or 4
				local kat = t * (r.p:GetAttribute("V") or 1) + nr * 2 * pi / ile
				local R = r.p:GetAttribute("R") or 3.5
				cf = p.cf * CFrame.new(sin(kat) * R, (r.p:GetAttribute("Y") or 5) + (r.p:GetAttribute("Fala") or 0) * sin(t * 2.2 + nr * 1.6) + 0.6 * blysk,
					(r.p:GetAttribute("Z0") or 0) + cos(kat) * R) * CFrame.Angles(0, kat, 0) * CFrame.new(r.p:GetAttribute("Przes") or Vector3.zero)
			elseif a == "wir" then
				local u = (t * 0.22 + nr / 6) % 1
				local kat = t * 2.2 + nr * 1.05
				local promien = 3.3 - 1.7 * u
				cf = p.cf * CFrame.new(sin(kat) * promien, 0.6 + u * 11.5, cos(kat) * promien) * CFrame.Angles(t * 3 + nr, kat, rad(30))
				r.p.Transparency = if u < 0.1 then 1 - u * 10 elseif u > 0.75 then (u - 0.75) * 4 else 0
			elseif a == "duszek" then
				local ile = r.p:GetAttribute("Ile") or 3
				local kat = t * 1.5 + nr * 2 * pi / ile
				cf = p.cf * CFrame.new(0, 6, 0.3) * CFrame.Angles(0, nr * 2 * pi / ile, 0) * CFrame.Angles(rad(32), 0, 0) * CFrame.new(sin(kat) * 4.3, 0, cos(kat) * 4.3)
			elseif a == "zzz" then
				local u = (t * 0.3 + nr / 3) % 1
				cf = p.cf * CFrame.new(2.0 + u * 1.8, 8.6 + u * 3.2, 1.5)
				if r.gui and r.napis then
					r.gui.Size = UDim2.fromScale(0.8 + u * 1.4, 0.8 + u * 1.4)
					r.napis.TextTransparency = if u < 0.15 then 1 - u / 0.15 elseif u > 0.7 then (u - 0.7) / 0.3 else 0
					local obrys = r.napis:FindFirstChildOfClass("UIStroke")
					if obrys then
						obrys.Transparency = r.napis.TextTransparency
					end
				end
			elseif a == "dymek" then
				if r.skala then
					r.skala.Scale = st and st.dymki and st.dymki[nr] or 0
				end
			end
			r.p.CFrame = cf or (baza * T * r.rel)
		end
		for _, l in ipairs(p.swiatla) do
			l.l.Brightness = l.moc * (0.75 + 0.35 * sin(t * 2.2 + l.faza) + 0.8 * blysk)
		end
	end
end)
]=]
if not RunService:IsRunning() then
	local s = Instance.new("Script")
	s.Name = "RuchPetow"
	s.Source = RUCH
	s.Parent = kont
end
if rec then
	CHS:FinishRecording(rec, Enum.FinishRecordingOperation.Commit)
end
local n = 0
for _, d in ipairs(kont:GetDescendants()) do
	if d:IsA("BasePart") then
		n += 1
	end
end
return string.format("%s: %d części w (%d; %.1f; %d)", NAZWA, n, X0, Y0, Z0)
