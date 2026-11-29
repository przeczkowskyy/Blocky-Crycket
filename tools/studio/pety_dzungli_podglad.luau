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
local rec = CHS:TryBeginRecording("Podgląd petów Dżungli")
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
	o = CFrame.new(X0 + miejsce * ODSTEP, Y0 + 1.08, Z0) * CFrame.Angles(0, math.rad(obrotY), 0)
	postument(miejsce * ODSTEP, kolor, nazwa, podpis)
end
-- komiksowy dymek nad petem (BillboardGui na niewidocznej kotwicy); skalą steruje skrypt ruchu
local function dymek(nr: number, tekst: string, kolor: Color3, x: number, y: number, z: number, szer: number)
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
	local ZLOTY, ZLOTY_C, ZLOTY_J, ZIEL, ZIEL_C, TUSZ = C(238, 178, 62), C(204, 134, 40), C(252, 214, 110), C(86, 170, 74), C(58, 130, 58), C(60, 40, 30)
	for _, s in ipairs({ -1, 1 }) do
		W("Nóżka", 0.8, 1.5, s * 0.85, 0.85, 0, ZIEL_C)
		K("Stopa", 1.2, 0.55, 1.5, s * 0.9, 0.28, 0.3, ZIEL)
	end
	K("Korpus", 4.6, 5.2, 4.2, 0, 4.0, 0, ZLOTY)
	K("Brzuszek", 3.4, 3.4, 1.2, 0, 3.6, 1.55, ZLOTY_J)
	-- łuski-romby po bokach i na czole (twarz zostaje gładka)
	for _, q in ipairs({ { -1.75, 5.3 }, { 1.75, 5.3 }, { -2.0, 4.2 }, { 2.0, 4.2 }, { -1.8, 3.0 }, { 1.8, 3.0 }, { -1.2, 2.2 }, { 1.2, 2.2 },
		{ 0, 1.9 }, { -0.9, 6.05 }, { 0.9, 6.05 }, { 0, 6.3 } }) do
		local x, y = q[1], q[2]
		local z = 2.1 * math.sqrt(math.max(0.02, 1 - (x / 2.3) ^ 2 - ((y - 4) / 2.6) ^ 2))
		czesc("Łuska", Vector3.new(0.6, 0.6, 0.16), CFrame.new(x, y, z) * CFrame.Angles(math.rad((4 - y) * 18), math.rad(x * 24), 0) * RZ(45), ZLOTY_C)
	end
	-- buzia
	for _, s in ipairs({ -1, 1 }) do
		oczko(s * 0.8, 4.55, 1.98, 0.42, C(96, 54, 36))
		K("Rumieniec", 0.6, 0.34, 0.2, s * 1.45, 3.95, 1.68, C(255, 150, 140))
		B("Uśmiech kącik", 0.4, 0.12, 0.12, s * 0.5, 3.92, 2.08, TUSZ, RZ(s * 32))
	end
	B("Uśmiech", 0.7, 0.12, 0.12, 0, 3.82, 2.12, TUSZ)
	-- okulary przeciwsłoneczne zsunięte na czoło
	for _, s in ipairs({ -1, 1 }) do
		W("Szkło okularów", 1.05, 0.2, s * 0.68, 5.5, 1.72, C(44, 44, 60), RX(68))
	end
	B("Mostek okularów", 0.5, 0.14, 0.14, 0, 5.56, 1.86, C(230, 70, 60))
	-- korona z liści
	for i, q in ipairs({ { 0, 0, 4.2 }, { -18, 8, 3.7 }, { 18, -8, 3.7 }, { -38, -6, 3.1 }, { 38, 6, 3.1 }, { -8, 32, 3.0 }, { 8, -32, 3.0 } }) do
		local cf = CFrame.new(0, 6.3, 0) * RZ(q[1]) * RX(q[2]) * CFrame.new(0, q[3] / 2, 0)
		czesc("Liść korony", Vector3.new(1.0, q[3], 0.45), cf, if i % 2 == 0 then ZIEL else ZIEL_C, "kula")
	end
	-- żart: parasolka do drinków wetknięta w liście
	czesc("Patyczek parasolki", Vector3.new(0.12, 2.6, 0.12), CFrame.new(1.5, 8.2, 0.6) * RZ(-25), C(214, 180, 130))
	czesc("Parasolka", Vector3.new(2.5, 0.7, 2.5), CFrame.new(2.03, 9.3, 0.6) * RZ(-25), C(255, 120, 170), "kula")
	for i = 0, 3 do
		czesc("Parasolka pasek", Vector3.new(0.28, 0.5, 1.3), CFrame.new(2.03, 9.3, 0.6) * RZ(-25) * CFrame.Angles(0, i * math.pi / 2 + 0.4, 0) * CFrame.new(0, 0.1, 0.62), BIALY, "kula")
	end
	czesc("Parasolka czubek", Vector3.new(0.3, 0.3, 0.3), CFrame.new(2.2, 9.68, 0.6), C(255, 226, 110), "kula")
	-- listki-rączki: lewa macha, prawa trzyma kubek soku ze słomką
	czesc("Rączka", Vector3.new(0.55, 2.1, 0.95), CFrame.new(-2.8, 4.9, 0.2) * RZ(38), ZIEL, "kula")
	czesc("Rączka", Vector3.new(0.55, 1.9, 0.95), CFrame.new(2.7, 3.75, 0.8) * RZ(-72), ZIEL, "kula")
	W("Kubek", 1.0, 1.3, 3.5, 3.8, 1.15, C(255, 244, 214))
	W("Sok", 0.86, 0.16, 3.5, 4.42, 1.15, C(255, 170, 60))
	B("Słomka", 0.12, 1.5, 0.12, 3.72, 4.95, 1.15, C(230, 70, 60), RZ(-16))
	K("Plasterek cytryny", 0.7, 0.7, 0.14, 3.1, 4.5, 1.35, C(255, 226, 110))
end
m.WorldPivot = o

------------------------------------------------------------ Lazy Sloth — niepospolity: śpi na stojąco
nowyPet("Lazy Sloth", 1, C(107, 214, 107), "UNCOMMON · JUNGLE EGG", -24)
m:SetAttribute("BobAmp", 0.07)
m:SetAttribute("BobV", 1.1)
m:SetAttribute("Kolys", 3)
do
	local BRAZ, BRAZ_C, KREM, MASKA, ZIEL, ZIEL_C, TUSZ = C(156, 118, 88), C(120, 88, 64), C(232, 214, 184), C(84, 60, 48), C(86, 170, 74), C(58, 130, 58), C(50, 36, 30)
	for _, s in ipairs({ -1, 1 }) do
		K("Noga", 1.3, 1.6, 1.4, s * 0.95, 0.8, 0, BRAZ_C)
		K("Stopa", 1.4, 0.5, 1.7, s * 0.95, 0.25, 0.35, BRAZ_C)
		for k = -1, 1 do
			B("Pazur stopy", 0.16, 0.2, 0.5, s * 0.95 + k * 0.32, 0.2, 1.2, KREM)
		end
	end
	K("Tułów", 3.9, 4.2, 3.4, 0, 3.3, 0, BRAZ)
	K("Brzuch", 2.7, 2.8, 1.0, 0, 3.0, 1.35, C(186, 150, 116))
	-- głowa wysunięta do przodu (garb), ciemne opaski wokół oczu
	K("Głowa", 3.5, 2.9, 3.0, 0, 6.2, 0.9, BRAZ)
	K("Twarz", 2.7, 2.2, 0.9, 0, 6.1, 2.05, KREM)
	for _, s in ipairs({ -1, 1 }) do
		czesc("Opaska oka", Vector3.new(1.25, 0.7, 0.4), CFrame.new(s * 0.8, 6.3, 2.35) * RZ(s * -18), MASKA, "kula")
	end
	B("Oko zamknięte", 0.6, 0.1, 0.12, -0.8, 6.28, 2.56, KREM, RZ(8))
	K("Oko", 0.5, 0.3, 0.2, 0.8, 6.25, 2.55, BIALY)
	K("Źrenica", 0.22, 0.22, 0.14, 0.85, 6.22, 2.64, TUSZ)
	B("Powieka", 0.62, 0.14, 0.2, 0.8, 6.4, 2.58, MASKA)
	K("Nos", 0.6, 0.42, 0.4, 0, 5.85, 2.5, TUSZ)
	B("Uśmiech", 0.7, 0.1, 0.1, 0, 5.45, 2.45, TUSZ)
	for _, s in ipairs({ -1, 1 }) do
		B("Uśmiech kącik", 0.3, 0.1, 0.1, s * 0.45, 5.52, 2.42, TUSZ, RZ(s * 35))
	end
	K("Ślinka", 0.22, 0.5, 0.2, 0.42, 5.15, 2.42, C(170, 220, 255)) -- żart: ślini się przez sen
	-- szlafmyca w paski, opadająca na bok, z pomponem
	local sm = CFrame.new(0, 7.5, 0.7)
	czesc("Szlafmyca brzeg", Vector3.new(3.0, 0.6, 2.9), sm, BIALY, "kula")
	czesc("Szlafmyca", Vector3.new(2.6, 1.5, 2.5), sm * CFrame.new(0, 0.6, 0), C(90, 130, 220), "kula")
	czesc("Szlafmyca", Vector3.new(1.9, 1.3, 1.8), sm * CFrame.new(-0.6, 1.35, 0) * RZ(30), C(240, 240, 250), "kula")
	czesc("Szlafmyca", Vector3.new(1.3, 1.2, 1.2), sm * CFrame.new(-1.45, 1.75, 0) * RZ(60), C(90, 130, 220), "kula")
	czesc("Szlafmyca", Vector3.new(0.9, 1.0, 0.9), sm * CFrame.new(-2.2, 1.6, 0) * RZ(100), C(240, 240, 250), "kula")
	czesc("Pompon", Vector3.new(0.9, 0.9, 0.9), sm * CFrame.new(-2.75, 1.1, 0), BIALY, "kula")
	-- kwiat za uchem i szalik z liany (z arkusza)
	K("Kwiat", 0.9, 0.9, 0.5, 1.75, 6.9, 1.2, C(230, 60, 60))
	K("Kwiat środek", 0.36, 0.36, 0.3, 1.8, 6.92, 1.45, C(255, 226, 110))
	for i = 0, 7 do
		local a = i * math.pi / 4
		czesc("Liana", Vector3.new(0.85, 0.6, 0.85), CFrame.new(math.sin(a) * 1.55, 5.0, 0.5 + math.cos(a) * 1.45), if i % 2 == 0 then ZIEL else ZIEL_C, "kula")
	end
	B("Liana koniec", 0.5, 1.3, 0.3, -0.9, 4.3, 1.85, ZIEL, RZ(12))
	K("Listek liany", 0.7, 0.4, 0.3, -1.05, 3.6, 1.9, ZIEL_C, RZ(30))
	-- lewa ręka zwisa do ziemi, z pazurami
	W("Ramię", 1.0, 3.9, -2.35, 2.9, 0.3, BRAZ, RZ(-6))
	K("Dłoń", 1.2, 0.9, 1.3, -2.5, 0.75, 0.45, BRAZ_C)
	for k = -1, 1 do
		B("Pazur", 0.2, 0.25, 0.7, -2.5 + k * 0.35, 0.3, 1.1, KREM, RX(20))
	end
	-- prawa ręka tuli poduszkę
	K("Poduszka", 2.7, 2.1, 1.0, 1.1, 3.2, 1.75, BIALY, RZ(-12))
	K("Łatka poduszki", 0.6, 0.6, 0.2, 0.5, 3.6, 2.2, C(255, 170, 190))
	K("Łatka poduszki", 0.5, 0.5, 0.2, 1.5, 2.7, 2.2, C(150, 200, 255))
	W("Ramię", 1.0, 2.6, 2.3, 3.6, 0.9, BRAZ, RZ(20) * RX(-30))
	K("Dłoń", 1.2, 0.9, 1.2, 1.95, 2.6, 2.3, BRAZ_C)
	for k = -1, 1 do
		B("Pazur", 0.18, 0.6, 0.2, 1.6 + k * 0.3, 2.55, 2.8, KREM, RZ(60))
	end
	-- „Z z z” unoszące się znad głowy (ruch nadaje skrypt)
	for i = 0, 2 do
		local kotwica = A(B("Zzz", 0.2, 0.2, 0.2, 2.2 + i * 0.5, 8.2 + i, 1.5, BIALY, nil, nil, 1), "zzz", i)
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
o = o * CFrame.new(0, 0, -1.5) -- dziób z podpórką sięga daleko do przodu: cały pet stoi bliżej tyłu postumentu
do
	local CZARNY, SZARY, KREM, TURKUS, NIEB, ZIEL, POMAR, CZERW, KHAKI, DREWNO = C(40, 40, 50), C(70, 72, 86), C(246, 232, 196), C(64, 214, 206), C(70, 150, 230), C(110, 200, 80), C(250, 150, 50), C(230, 70, 60), C(214, 190, 140), C(150, 110, 70)
	for _, s in ipairs({ -1, 1 }) do
		W("Noga", 0.6, 1.7, s * 0.85, 0.95, 0, NIEB)
		K("Stopa", 1.3, 0.5, 1.6, s * 0.85, 0.25, 0.3, NIEB)
		czesc("Skrzydło", Vector3.new(0.9, 2.6, 2.0), CFrame.new(s * 2.05, 3.7, -0.1) * RZ(s * 10), SZARY, "kula")
		czesc("Skrzydło koniec", Vector3.new(0.7, 0.7, 1.2), CFrame.new(s * 2.25, 2.55, -0.1), TURKUS, "kula")
	end
	K("Tułów", 3.9, 4.3, 3.6, 0, 3.7, 0, CZARNY)
	K("Śliniaczek", 2.7, 2.6, 1.0, 0, 3.9, 1.45, KREM)
	for i = -1, 1 do
		czesc("Śliniaczek ząbek", Vector3.new(0.7, 0.7, 0.2), CFrame.new(i * 0.75, 2.75, 1.5) * RZ(45), KREM)
	end
	K("Ogonek", 1.2, 0.6, 1.8, 0, 2.6, -2.0, CZARNY, RX(25))
	G("glowa", function()
		K("Głowa", 3.3, 3.0, 3.0, 0, 6.7, 0.3, CZARNY)
		for _, s in ipairs({ -1, 1 }) do
			K("Obwódka oka", 1.25, 1.3, 0.5, s * 0.95, 7.0, 1.42, TURKUS)
			oczko(s * 0.95, 7.0, 1.6, 0.4, C(60, 40, 30))
			A(K("Powieka", 1.0, 1.05, 0.7, s * 0.95, 7.0, 1.7, TURKUS, nil, nil, 1), "powieka")
		end
		-- ogromny dziób: zielony u nasady, pomarańczowy, czerwony czubek
		K("Dziób zielony", 2.0, 1.9, 1.8, 0, 6.3, 2.0, ZIEL)
		K("Dziób pomarańczowy", 1.9, 1.75, 2.2, 0, 6.15, 3.3, POMAR)
		K("Dziób czerwony", 1.6, 1.45, 1.9, 0, 5.95, 4.6, CZERW)
		K("Dziób spód", 1.5, 0.5, 3.6, 0, 5.5, 3.2, C(214, 120, 40))
		-- hełm korkowy odkrywcy z kwiatem
		K("Hełm", 3.1, 1.9, 3.0, 0, 8.2, 0.3, KHAKI)
		W("Hełm rondo", 4.0, 0.25, 0, 7.75, 0.45, C(230, 210, 164))
		W("Hełm opaska", 3.15, 0.35, 0, 7.98, 0.3, DREWNO)
		K("Hełm guzik", 0.45, 0.3, 0.45, 0, 9.15, 0.3, DREWNO)
		K("Kwiat", 0.9, 0.9, 0.5, 1.3, 8.3, 1.3, CZERW)
		K("Kwiat środek", 0.36, 0.36, 0.3, 1.33, 8.32, 1.55, C(255, 226, 110))
		-- żart: dziób jest tak ciężki, że jedzie na podpórce z kółkiem
		B("Widełki", 1.1, 0.2, 0.3, 0, 5.2, 4.7, DREWNO)
		B("Podpórka", 0.24, 3.9, 0.24, 0, 3.25, 4.7, DREWNO)
	end)
	W("Kółko", 1.6, 0.45, 0, 0.8, 4.7, C(120, 84, 56), RZ(90))
	W("Kółko środek", 0.55, 0.5, 0, 0.8, 4.7, C(214, 180, 130), RZ(90))
	B("Widelec kółka", 0.9, 0.2, 0.2, 0, 1.3, 4.7, DREWNO)
end
m.WorldPivot = o

------------------------------------------------------------ Ruin Idol — epicki: lewitująca głowa bożka z ruin
nowyPet("Ruin Idol", 3, C(194, 123, 255), "EPIC · JUNGLE EGG", -22)
m:SetAttribute("BobAmp", 0)
m:SetAttribute("Kolys", 0)
do
	local KAM, KAM_C, KAM_J, TURKUS, MECH, LISC, LISC_C = C(134, 136, 130), C(100, 102, 98), C(164, 166, 158), C(70, 236, 226), C(110, 170, 80), C(70, 150, 70), C(48, 112, 56)
	for _, s in ipairs({ -1, 1 }) do
		B("Noga", 1.2, 1.4, 1.4, s * 0.8, 0.7, 0, KAM_C)
		B("Stopa", 1.4, 0.5, 1.8, s * 0.8, 0.25, 0.25, KAM)
		B("Ramię", 0.95, 2.5, 1.1, s * 2.1, 2.9, 0, KAM_J)
		B("Pięść", 1.1, 0.9, 1.2, s * 2.1, 1.35, 0.1, KAM_C)
	end
	B("Tułów", 3.2, 3.0, 2.3, 0, 2.9, 0, KAM)
	B("Pas", 3.3, 0.5, 2.4, 0, 1.65, 0, KAM_C)
	-- świecąca runa na piersi i liana przez ramię
	A(B("Runa piersi", 0.22, 1.0, 0.12, -0.28, 3.3, 1.2, TURKUS, RZ(25), NEON), "puls", 0)
	A(B("Runa piersi", 0.22, 1.0, 0.12, 0.28, 3.3, 1.2, TURKUS, RZ(-25), NEON), "puls", 0)
	B("Liana", 0.45, 4.3, 0.3, 0, 3.0, 1.24, LISC, RZ(42))
	for i, q in ipairs({ { -1.2, 4.2 }, { 0.2, 2.9 }, { 1.3, 1.8 } }) do
		K("Listek liany", 0.8, 0.45, 0.3, q[1], q[2], 1.42, if i % 2 == 0 then LISC else LISC_C, RZ(-30))
	end
	-- żart: tabliczka muzealna na sznurku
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
	G("glowa", function()
		B("Głowa", 4.8, 3.6, 3.5, 0, 7.0, 0, KAM_J)
		B("Szczęka", 3.6, 0.5, 3.0, 0, 5.05, 0, KAM)
		B("Czoło", 5.0, 0.7, 3.7, 0, 8.55, 0, KAM)
		B("Łuk brwiowy", 4.4, 0.5, 0.5, 0, 7.95, 1.75, KAM_C)
		for _, s in ipairs({ -1, 1 }) do
			B("Oczodół", 1.4, 1.1, 0.2, s * 1.1, 7.25, 1.72, KAM_C)
			local oko = A(B("Oko", 1.05, 0.75, 0.2, s * 1.1, 7.25, 1.8, TURKUS, nil, NEON), "oko", s)
			swiatlo(oko, TURKUS, 5, 0.4)
			B("Ucho", 0.7, 1.7, 1.3, s * 2.7, 7.0, 0, KAM)
			K("Wąs z mchu", 1.5, 0.6, 0.6, s * 0.85, 6.12, 1.95, MECH, RZ(s * -14)) -- żart
		end
		B("Nos", 0.8, 1.4, 0.8, 0, 6.65, 1.95, KAM)
		B("Usta", 2.4, 0.55, 0.2, 0, 5.72, 1.72, KAM_C)
		for _, x in ipairs({ -0.84, -0.28, 0.28, 0.84 }) do
			B("Ząb", 0.42, 0.4, 0.2, x, 5.76, 1.8, KAM_J)
		end
		K("Mech", 1.6, 0.5, 1.4, -1.6, 8.95, 0.8, MECH)
		K("Mech", 1.0, 0.4, 1.0, 1.9, 8.9, -0.6, MECH)
		B("Pęknięcie", 0.1, 1.2, 0.06, 1.75, 8.0, 1.77, KAM_C, RZ(20))
		B("Pęknięcie", 0.1, 0.8, 0.06, 1.98, 7.2, 1.77, KAM_C, RZ(-25))
		for i = -1, 1 do
			A(B("Runa czoła", 0.5, 0.14, 0.1, i * 0.95, 8.55, 1.88, TURKUS, nil, NEON), "puls", i + 3)
			A(B("Runa czoła", 0.14, 0.42, 0.1, i * 0.95, 8.55, 1.88, TURKUS, nil, NEON), "puls", i + 3)
		end
		-- pióropusz z liści z różowym kwiatkiem
		for i, q in ipairs({ { 0, 3.4 }, { -22, 3.0 }, { 22, 3.0 }, { -44, 2.5 }, { 44, 2.5 } }) do
			czesc("Liść pióropusza", Vector3.new(1.0, q[2], 0.4), CFrame.new(0, 8.8, -0.3) * RZ(q[1]) * CFrame.new(0, q[2] / 2, 0), if i % 2 == 1 then LISC else LISC_C, "kula")
		end
		K("Kwiat", 1.0, 1.0, 0.5, -0.5, 9.3, 0.35, C(255, 150, 200))
		K("Kwiat środek", 0.4, 0.4, 0.3, -0.5, 9.3, 0.6, C(255, 226, 110))
	end)
	-- EFEKTY EPICKIEGO PETA (mniejsze niż u legendarnego): cztery kamienie z runami krążące wokół głowy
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
	local ZLOTY, ZLOTY_C, KREM, CZARNY, TURKUS, ROZ, LISC, LISC_C, TUSZ = C(240, 180, 78), C(210, 146, 54), C(252, 236, 204), C(40, 34, 36), C(64, 224, 214), C(255, 150, 190), C(86, 170, 74), C(52, 120, 60), C(56, 36, 30)
	-- trzy łapy na ziemi
	for _, q in ipairs({ { -0.95, 1.5 }, { -1.05, -1.7 }, { 1.05, -1.7 } }) do
		W("Noga", 1.0, 2.2, q[1], 1.3, q[2], ZLOTY)
		K("Łapa", 1.3, 0.65, 1.5, q[1], 0.33, q[2] + 0.25, KREM)
		for k = -1, 1, 2 do
			B("Palec", 0.08, 0.3, 0.3, q[1] + k * 0.22, 0.3, q[2] + 0.92, ZLOTY_C)
		end
	end
	-- prawa przednia łapa uniesiona, z pazurkami (grupa „lapa”: zamach przy skoku)
	G("lapa", function()
		W("Noga uniesiona", 1.0, 2.0, 1.0, 2.9, 2.4, ZLOTY, RX(114))
		K("Łapa uniesiona", 1.35, 1.1, 1.25, 1.05, 2.5, 3.45, KREM)
		for k = -1, 1 do
			B("Pazurek", 0.12, 0.12, 0.5, 1.05 + k * 0.35, 2.5 + math.abs(k) * -0.05, 4.1, BIALY, CFrame.Angles(0, math.rad(k * 16), 0))
		end
	end)
	K("Tułów", 3.1, 3.0, 4.7, 0, 3.4, -0.2, ZLOTY)
	K("Brzuch", 2.2, 1.8, 3.6, 0, 2.7, 0, KREM)
	K("Pierś", 2.1, 2.3, 1.4, 0, 3.5, 1.85, KREM)
	-- rozety: czarna plama ze świecącym turkusowym środkiem (środki świecą falą od głowy do ogona)
	local function rozeta(p: Vector3, srodekBryly: Vector3, nr: number)
		local na = (p - srodekBryly).Unit
		czesc("Rozeta", Vector3.new(0.9, 0.9, 0.9), CFrame.new(p - na * 0.12), CZARNY, "kula")
		A(czesc("Rozeta środek", Vector3.new(0.5, 0.5, 0.5), CFrame.new(p + na * 0.17), TURKUS, "kula"), "rozeta", nr)
	end
	local ST = Vector3.new(0, 3.4, -0.2)
	for _, s in ipairs({ -1, 1 }) do
		rozeta(Vector3.new(s * 1.4, 3.8, 0.4), ST, 2)
		rozeta(Vector3.new(s * 1.4, 3.9, -1.0), ST, 3)
		rozeta(Vector3.new(s * 0.95, 4.35, -1.5), ST, 4)
	end
	rozeta(Vector3.new(-0.5, 4.8, 0.5), ST, 2)
	rozeta(Vector3.new(0.45, 4.85, -0.5), ST, 3)
	G("glowa", function()
		K("Głowa", 4.2, 3.6, 3.6, 0, 6.7, 1.9, ZLOTY)
		K("Pyszczek", 2.3, 1.5, 1.3, 0, 5.95, 3.35, KREM)
		K("Nos", 0.62, 0.44, 0.4, 0, 6.3, 3.95, C(200, 110, 110))
		K("Paszcza", 1.0, 0.75, 0.5, 0, 5.6, 3.75, C(150, 50, 60))
		K("Język", 0.6, 0.3, 0.4, 0, 5.4, 3.82, ROZ)
		local SG = Vector3.new(0, 6.7, 1.9)
		for _, s in ipairs({ -1, 1 }) do
			K("Policzek", 1.3, 1.1, 0.9, s * 1.85, 5.95, 2.5, KREM)
			B("Kieł", 0.16, 0.34, 0.16, s * 0.34, 5.84, 3.94, BIALY)
			oczko(s * 1.0, 7.05, 3.4, 0.56, TURKUS)
			A(K("Powieka", 1.25, 1.36, 0.85, s * 1.0, 7.05, 3.52, ZLOTY, nil, nil, 1), "powieka")
			B("Brew", 0.8, 0.16, 0.16, s * 1.0, 7.9, 3.42, TUSZ, RZ(s * -14)) -- zadziorna mina
			for _, u in ipairs({ K("Ucho", 1.5, 1.5, 0.7, s * 1.6, 8.35, 1.7, CZARNY), K("Ucho środek", 0.9, 0.9, 0.5, s * 1.6, 8.35, 1.95, ROZ) }) do
				A(u, "ucho", s)
				u:SetAttribute("Os", Vector3.new(s * 1.3, 7.9, 1.7))
			end
			rozeta(Vector3.new(s * 0.95, 8.1, 2.5), SG, 1)
		end
		-- wianek z kwiatów
		for i = 0, 8 do
			local a = i * 2 * math.pi / 9
			local x, z = math.sin(a) * 1.55, 1.75 + math.cos(a) * 1.45
			K("Liść wianka", 1.0, 0.45, 0.7, x, 8.22, z, if i % 2 == 0 then LISC else LISC_C, CFrame.Angles(0, a, 0))
			if i % 3 ~= 1 then
				K("Kwiat wianka", 0.75, 0.6, 0.75, x * 1.05, 8.5, z, if i % 2 == 0 then ROZ else BIALY)
				K("Kwiat wianka środek", 0.3, 0.3, 0.3, x * 1.05, 8.72, z, C(255, 226, 110))
			end
		end
	end)
	-- ogon w lianie z kwiatkiem na końcu (grupa „ogon”: macha)
	G("ogon", function()
		local punkty = { Vector3.new(0, 3.9, -2.4), Vector3.new(0, 4.6, -3.3), Vector3.new(0.1, 5.6, -3.9), Vector3.new(0.3, 6.7, -4.0), Vector3.new(0.6, 7.6, -3.6) }
		for i, p in ipairs(punkty) do
			czesc("Ogon", Vector3.new(0.95, 0.95, 0.95), CFrame.new(p), ZLOTY, "kula")
			if i < #punkty then
				local n = punkty[i + 1]
				czesc("Ogon", Vector3.new(0.85, 0.85, (n - p).Magnitude), CFrame.lookAt((p + n) / 2, n), if i % 2 == 0 then ZLOTY else ZLOTY_C)
				czesc("Liana ogona", Vector3.new(1.1, 1.1, 0.26), CFrame.lookAt((p + n) / 2, n), LISC, "kula")
			end
		end
		K("Ogon koniec", 0.9, 0.9, 0.9, 0.9, 8.1, -3.0, CZARNY)
		K("Kwiat ogona", 0.9, 0.5, 0.9, 1.05, 8.55, -2.85, ROZ)
		K("Kwiat ogona środek", 0.36, 0.36, 0.36, 1.08, 8.8, -2.82, C(255, 226, 110))
	end)
	-- żart: ryk „ROAR!”, a po nim ciche „mew”
	dymek(0, "ROAR!", C(232, 69, 44), 3.4, 10.4, 2.4, 7.5)
	dymek(1, "mew", C(47, 155, 232), 2.8, 8.8, 3.6, 3.6)

	-- EFEKTY LEGENDARNEGO PETA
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
		local r = if i % 2 == 0 then 2.75 else 2.35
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
			glowa = wokol(Vector3.new(0, 5.2, 1.4), CFrame.Angles(rad(3) * sin(t * 1.3) - rad(16) * ryk, rad(9) * sin(t * 0.8) * (1 - ryk), rad(6) * sin(t * 1.1) * (1 - ryk))),
			ogon = wokol(Vector3.new(0, 3.9, -2.3), CFrame.Angles(0, rad(20) * sin(t * 2.4) + rad(12) * ryk * sin(t * 16), rad(8) * sin(t * 1.7))),
			lapa = wokol(Vector3.new(1, 3.3, 1.5), CFrame.Angles(-rad(8) * sin(t * 2) - rad(45) * sin(clamp((f - 0.5) / 0.7, 0, 1) * pi), 0, 0)),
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
				cf = p.cf * CFrame.new(2.0 + u * 1.8, 8.0 + u * 3.2, 1.5)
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
