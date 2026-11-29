-- Podgląd przebudowy jednego peta z jajka Lasu w nowym duchu „epicko i śmiesznie” (Paweł 29.11: „przebuduj dla mnie
-- 1 peta z jajka lasu… daj mi na razie podgląd, jak by mógł zostać przebudowany, żeby nie wyglądał tak zwyczajnie”).
-- Wybrany: Glow Owl (świetlikówka, epicki) — pet, którego Paweł nosi w grze. Dotychczasowy wzór:
-- assets/refs/pety_las/swietlikowka_obroty.jpg (fioletowa sówka z kremową twarzą, pomarańczowe oczy, lampion na brzuchu).
-- Co zostaje: kolory (fiolet, krem, pomarańcz), uszy-pędzelki, lampion ze świetlikami, świetliki dookoła.
-- Co dochodzi: poza bohatera (skrzydła rozłożone jak peleryna, świecące końce lotek), jeden żart — za duży kapelusz
-- nocnego stróża zsunięty na jedno oko, z lampionem dyndającym na czubku — jedno oko wielkie, drugie przymknięte,
-- krzaczaste brwi, złoty półksiężyc na piersi.
-- Drugi pet (Paweł: „zrób na razie Acorny tylko”): Acorny (żołędziak, pospolity), wzór dotychczasowy
-- assets/refs/pety_las/zoledziak_obroty.jpg (żołądź w czapce z daszkiem, listek, ręce-patyczki). Zostaje wszystko to,
-- dochodzi mały leśny rycerz: miecz z patyka trzymany jak broń u kotów (do przodu, lekko w dół), pas, peleryna
-- z liścia, zadziorna mina z jedną brwią
-- w górze i szczerbatym uśmiechem; żart — plaster na brzuchu i kawałek czapki odgryziony przez wiewiórkę.
-- Pospolity, więc bez świateł i iskier.
-- Modele poglądowe bez szkieletu, w kontenerze Workspace/PetLasuPodglad (atrybut Wygenerowane), obok petów Bagna.
--   Uruchomienie: python tools/studio_mcp.py luau tools/studio/pet_lasu_podglad.luau   (ponowne = odbudowa)
local CHS = game:GetService("ChangeHistoryService")
local RunService = game:GetService("RunService")
local NAZWA = "PetLasuPodglad"
local X0, Z0 = 950, -416 -- rząd petów Lasu: przed rzędem petów Bagna (z = −438), co 13 studów
local ODSTEP = 13
local bp = workspace:FindFirstChild("Baseplate")
local Y0 = (bp and bp:IsA("BasePart")) and (bp.Position.Y + bp.Size.Y / 2) or 0
local stary = workspace:FindFirstChild(NAZWA)
if stary and not stary:GetAttribute("Wygenerowane") then
	return "W Workspace jest kontener " .. NAZWA .. " bez atrybutu Wygenerowane — nie ruszam"
end
local rec = CHS:TryBeginRecording("Podgląd peta Lasu")
if stary then
	stary:Destroy()
end
local kont = Instance.new("Folder")
kont.Name = NAZWA
kont:SetAttribute("Wygenerowane", true)
kont:SetAttribute("Autor", "Paweł (Claude Code), 2026-11-29")
kont:SetAttribute("Opis", "Podgląd przebudowy pięciu petów jajka Lasu; nie jest częścią gry")
kont.Parent = workspace

local function C(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end
local BIALY = Color3.new(1, 1, 1)
local NEON, SZKLO = Enum.Material.Neon, Enum.Material.Glass
local pety = Instance.new("Model")
pety.Name = "Pety"
local kontur = Instance.new("Highlight")
kontur.Name = "Kontur"
kontur.FillTransparency, kontur.OutlineTransparency, kontur.OutlineColor = 1, 0, C(50, 30, 60)
kontur.DepthMode = Enum.HighlightDepthMode.Occluded
kontur.Parent = pety
pety.Parent = kont
local m = Instance.new("Model")
m.Name = "Glow Owl"
m.Parent = pety

local o = CFrame.new(X0 + 3 * ODSTEP, Y0 + 1.08, Z0) -- Glow Owl: czwarty (epicki)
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
local function swiatlo(c: Part, kol: Color3, zasieg: number, moc: number)
	local l = Instance.new("PointLight")
	l.Color, l.Range, l.Brightness = kol, zasieg, moc
	l.Parent = c
end

-- postument w kolorze rzadkości z podpisem
local function postument(x: number, kol: Color3, tytul: string, podtytul: string)
	local X0 = X0 + x
	local post = Instance.new("Part")
	post.Name, post.Shape = "Postument", Enum.PartType.Cylinder
	post.Size, post.CFrame = Vector3.new(0.9, 9, 9), CFrame.new(X0, Y0 + 0.45, Z0) * CFrame.Angles(0, 0, math.pi / 2)
	post.Color, post.Material, post.Anchored = kol, Enum.Material.SmoothPlastic, true
	post.Parent = kont
	local blat = post:Clone()
	blat.Name, blat.Size, blat.CFrame = "Blat", Vector3.new(0.25, 8, 8), CFrame.new(X0, Y0 + 0.95, Z0) * CFrame.Angles(0, 0, math.pi / 2)
	blat.Color = kol:Lerp(BIALY, 0.45)
	blat.Parent = kont
	local bb = Instance.new("BillboardGui")
	bb.Size, bb.StudsOffsetWorldSpace, bb.LightInfluence, bb.Adornee = UDim2.fromScale(11, 2.4), Vector3.new(0, -2, 4.9), 0, blat
	for i, t in ipairs({ tytul, podtytul }) do
		local l = Instance.new("TextLabel")
		l.BackgroundTransparency, l.TextScaled = 1, true
		l.FontFace = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
		l.Size, l.Position = UDim2.fromScale(1, if i == 1 then 0.58 else 0.4), UDim2.fromScale(0, if i == 1 then 0 else 0.6)
		l.Text, l.TextColor3 = t, if i == 1 then BIALY else kol
		local s = Instance.new("UIStroke")
		s.Thickness, s.Color = 2.5, C(46, 32, 34)
		s.Parent = l
		l.Parent = bb
	end
	bb.Parent = blat
end
postument(3 * ODSTEP, C(176, 110, 240), "Glow Owl", "EPIC · FOREST EGG")

local FIOLET, FIOLET_C, FIOLET_J = C(96, 68, 150), C(66, 46, 110), C(140, 110, 200)
local KREM, POMAR, ZLOTO, NOC = C(244, 228, 196), C(255, 160, 40), C(255, 204, 64), C(44, 54, 130)
local SWIETLIK = C(214, 255, 110)

-- skrzydła rozłożone jak peleryna bohatera: po trzy lotki ze świecącymi końcami
for _, s in ipairs({ -1, 1 }) do
	for i, kat in ipairs({ 28, 52, 76 }) do
		local dl = 3.6 - i * 0.35
		local rot = RZ(s * kat) -- lotki rozchodzą się na zewnątrz i w dół
		local srodek = CFrame.new(s * 1.5, 3.2, -0.5) * rot * CFrame.new(0, -dl / 2, 0)
		czesc("Lotka", Vector3.new(1.1, dl, 0.4), srodek, if i == 2 then FIOLET else FIOLET_C)
		czesc("Lotka koniec", Vector3.new(1.0, 0.7, 0.42), srodek * CFrame.new(0, -dl / 2 + 0.2, 0.02), C(120, 255, 220), nil, NEON)
	end
	K("Bark", 1.5, 1.5, 1.3, s * 1.45, 3.3, -0.2, FIOLET)
	-- łapki z pazurkami
	K("Łapka", 1.0, 0.6, 1.4, s * 0.8, 0.3, 0.4, POMAR)
	for k = -1, 1 do
		B("Pazurek", 0.2, 0.3, 0.5, s * 0.8 + k * 0.32, 0.2, 1.1, C(214, 120, 30))
	end
	-- uszy-pędzelki z jaśniejszymi końcami
	B("Ucho", 0.9, 2.0, 0.6, s * 1.95, 7.3, 0, FIOLET_C, RZ(s * -24))
	B("Ucho koniec", 0.6, 0.8, 0.5, s * 2.35, 8.25, 0, FIOLET_J, RZ(s * -30))
	-- krzaczaste brwi bohatera
	B("Brew", 1.7, 0.5, 0.5, s * 0.95, 6.55, 1.75, FIOLET_J, RZ(s * -16))
	K("Policzek", 0.6, 0.36, 0.2, s * 1.75, 4.7, 1.72, C(255, 170, 170))
end
-- tułów i brzuch z „V” z piórek oraz złotym półksiężycem
K("Tułów", 3.5, 3.5, 3.0, 0, 2.3, 0, FIOLET)
K("Brzuch", 2.5, 2.6, 0.9, 0, 2.1, 1.15, KREM)
for i, y in ipairs({ 2.9, 2.3, 1.7 }) do
	B("Piórko", 0.5, 0.14, 0.12, -0.28, y, 1.62 - i * 0.03, FIOLET_J, RZ(-30))
	B("Piórko", 0.5, 0.14, 0.12, 0.28, y, 1.62 - i * 0.03, FIOLET_J, RZ(30))
end
W("Półksiężyc", 1.0, 0.16, -0.9, 3.25, 1.5, ZLOTO, CFrame.Angles(math.rad(90), 0, 0))
W("Półksiężyc wycięcie", 0.8, 0.2, -0.72, 3.38, 1.52, KREM, CFrame.Angles(math.rad(90), 0, 0))
-- głowa i twarz
K("Głowa", 4.8, 4.0, 4.1, 0, 5.3, 0.1, FIOLET)
K("Połysk głowy", 0.9, 0.45, 0.3, -1.5, 6.6, 1.4, FIOLET_J)
K("Twarz", 2.5, 2.8, 0.8, -0.95, 5.15, 1.62, KREM)
K("Twarz", 2.5, 2.8, 0.8, 0.95, 5.15, 1.62, KREM)
-- lewe oko (dla patrzącego) wielkie i świecące, prawe przymknięte pod kapeluszem
local okoL = K("Oko", 1.7, 1.7, 0.5, -0.95, 5.3, 2.0, POMAR)
K("Oko środek", 1.2, 1.2, 0.4, -0.95, 5.3, 2.14, C(255, 214, 90))
K("Źrenica", 0.6, 0.7, 0.3, -0.9, 5.3, 2.28, C(40, 24, 30))
K("Błysk", 0.4, 0.4, 0.2, -1.2, 5.65, 2.36, BIALY)
swiatlo(okoL, C(255, 190, 80), 9, 1.2)
K("Oko", 1.5, 1.5, 0.5, 0.95, 5.25, 2.0, POMAR)
K("Źrenica", 0.4, 0.5, 0.3, 1.05, 5.05, 2.24, C(40, 24, 30))
K("Powieka", 1.7, 1.0, 0.7, 0.95, 5.7, 2.0, FIOLET, RZ(-10))
B("Dziób", 0.7, 0.8, 0.7, 0, 4.6, 2.15, C(255, 140, 40), CFrame.Angles(math.rad(45), 0, math.rad(45)))
B("Uśmieszek", 0.7, 0.1, 0.1, 0.55, 4.05, 2.02, C(60, 36, 60), RZ(22))
-- za duży kapelusz nocnego stróża, zsunięty na prawe oko; czubek opada w bok z lampionem na końcu
local kap = CFrame.new(0.5, 7.15, 0.2) * RZ(-14) * CFrame.Angles(math.rad(8), 0, 0)
czesc("Rondo", Vector3.new(6.4, 0.5, 6.4), kap, NOC, "walec")
czesc("Rondo pasek", Vector3.new(4.5, 0.7, 4.5), kap * CFrame.new(0, 0.5, 0), ZLOTO, "walec")
local stozek = { { 4.2, 1.2, 0, 1.3, 0 }, { 3.4, 1.2, 0.15, 2.4, -8 }, { 2.6, 1.2, 0.5, 3.4, -20 }, { 1.9, 1.1, 1.1, 4.25, -38 }, { 1.3, 1.0, 1.9, 4.8, -58 }, { 0.8, 0.9, 2.7, 5.0, -80 } }
for _, q in ipairs(stozek) do
	czesc("Kapelusz", Vector3.new(q[1], q[2], q[1]), kap * CFrame.new(q[3], q[4], 0) * RZ(q[5]), NOC, "walec")
end
for _, g in ipairs({ { -1.2, 1.5, 1.75 }, { 0.9, 2.3, 1.45 }, { -0.4, 3.0, 1.2 }, { 1.4, 3.7, 0.95 } }) do -- gwiazdki na kapeluszu
	czesc("Gwiazdka", Vector3.new(0.5, 0.16, 0.1), kap * CFrame.new(g[1], g[2], g[3]), C(255, 226, 110), nil, NEON)
	czesc("Gwiazdka", Vector3.new(0.16, 0.5, 0.1), kap * CFrame.new(g[1], g[2], g[3]), C(255, 226, 110), nil, NEON)
end
-- lampion ze świetlikami na czubku kapelusza
local czubek = kap * CFrame.new(3.2, 4.95, 0)
czesc("Sznurek", Vector3.new(0.1, 1.2, 0.1), CFrame.new(czubek.Position) * CFrame.new(0, -0.7, 0), C(60, 50, 60))
local sloik = czesc("Lampion", Vector3.new(1.3, 1.5, 1.3), CFrame.new(czubek.Position) * CFrame.new(0, -1.9, 0), SWIETLIK, "kula", SZKLO, 0.35)
czesc("Lampion światło", Vector3.new(0.7, 0.8, 0.7), CFrame.new(czubek.Position) * CFrame.new(0, -1.9, 0), SWIETLIK, "kula", NEON)
czesc("Lampion wieczko", Vector3.new(1.0, 0.3, 1.0), CFrame.new(czubek.Position) * CFrame.new(0, -1.15, 0), C(110, 80, 60), "walec")
swiatlo(sloik, C(214, 255, 130), 14, 1.6)
-- świetliki dookoła
for i, q in ipairs({ { -3.6, 5.6, 1.0 }, { 3.9, 3.6, 1.2 }, { -3.2, 2.2, 1.6 }, { 2.6, 8.6, 0.4 } }) do
	K("Świetlik", 0.4, 0.4, 0.4, q[1], q[2], q[3], SWIETLIK, nil, NEON)
	K("Skrzydełko", 0.3, 0.14, 0.2, q[1] - 0.22, q[2] + 0.2, q[3], BIALY, RZ(30), nil, 0.3)
	K("Skrzydełko", 0.3, 0.14, 0.2, q[1] + 0.22, q[2] + 0.2, q[3], BIALY, RZ(-30), nil, 0.3)
end
m.WorldPivot = o

------------------------------------------------------------ Acorny — pospolity: mały leśny rycerz
m = Instance.new("Model")
m.Name = "Acorny"
m.Parent = pety
o = CFrame.new(X0, Y0 + 1.08, Z0)
postument(0, C(170, 176, 190), "Acorny", "COMMON · FOREST EGG")
do
	local SKORA, SKORA_J, CZAPKA, CZAPKA_J, PATYK, LISC, TUSZ = C(226, 156, 82), C(246, 200, 124), C(118, 74, 46), C(160, 106, 66), C(104, 66, 44), C(96, 172, 80), C(70, 40, 30)
	-- peleryna z liścia: duży liść na plecach i róg odwiany w bok
	B("Peleryna", 3.6, 3.8, 0.24, 0, 2.9, -1.75, LISC, CFrame.Angles(math.rad(-8), 0, 0))
	B("Peleryna żyłka", 0.16, 3.4, 0.1, 0, 2.9, -1.9, C(150, 214, 110), CFrame.Angles(math.rad(-8), 0, 0))
	B("Peleryna róg", 1.8, 2.6, 0.22, -2.5, 2.5, -1.3, C(84, 156, 72), CFrame.Angles(0, math.rad(-35), math.rad(-24)))
	B("Peleryna czubek", 1.0, 1.0, 0.22, -3.3, 1.5, -0.95, C(84, 156, 72), CFrame.Angles(0, math.rad(-35), math.rad(20)))
	K("Węzeł", 0.7, 0.55, 0.5, 0, 4.65, 1.45, LISC)
	B("Węzeł koniec", 0.3, 0.7, 0.14, -0.3, 4.2, 1.5, LISC, RZ(-22))
	B("Węzeł koniec", 0.3, 0.6, 0.14, 0.3, 4.25, 1.5, LISC, RZ(24))
	-- nóżki i czubek żołędzia między nimi
	for _, s in ipairs({ -1, 1 }) do
		K("Nóżka", 0.95, 1.4, 0.95, s * 0.8, 0.7, 0, SKORA)
		K("Stopa", 1.1, 0.5, 1.3, s * 0.85, 0.25, 0.25, C(206, 138, 70))
	end
	K("Czubek żołędzia", 1.0, 1.0, 1.0, 0, 1.05, 0, SKORA_J)
	-- żołądź: korpus, jaśniejszy dół, połysk
	K("Korpus", 3.8, 4.4, 3.5, 0, 3.2, 0, SKORA)
	K("Korpus dół", 3.2, 2.6, 3.0, 0, 2.2, 0.12, SKORA_J)
	K("Połysk", 0.5, 1.4, 0.3, -1.25, 3.7, 1.25, C(255, 222, 160))
	W("Pas", 3.62, 0.34, 0, 2.05, 0.05, C(104, 66, 44))
	K("Klamra", 0.7, 0.6, 0.3, 0.2, 2.05, 1.72, C(246, 200, 124))
	-- zadziorna twarz: jedna brew w górze, druga zmarszczona, szczerbaty uśmiech, rumieńce
	for _, s in ipairs({ -1, 1 }) do
		K("Oko", 0.86, 0.95, 0.4, s * 0.72, 3.85, 1.62, BIALY)
		K("Tęczówka", 0.6, 0.68, 0.3, s * 0.72, 3.82, 1.76, C(96, 54, 36))
		K("Źrenica", 0.32, 0.38, 0.2, s * 0.72, 3.82, 1.86, C(40, 24, 22))
		K("Błysk", 0.2, 0.2, 0.12, s * 0.72 - 0.14, 3.98, 1.92, BIALY)
		K("Rumieniec", 0.55, 0.32, 0.2, s * 1.25, 3.3, 1.5, C(255, 150, 140))
	end
	B("Brew w górze", 0.85, 0.2, 0.2, -0.72, 4.62, 1.6, TUSZ, RZ(14))
	B("Brew zmarszczona", 0.85, 0.2, 0.2, 0.72, 4.36, 1.66, TUSZ, RZ(18))
	B("Uśmiech", 1.3, 0.14, 0.14, 0.05, 3.05, 1.72, TUSZ, RZ(6))
	B("Uśmiech kącik", 0.4, 0.14, 0.14, 0.78, 3.2, 1.66, TUSZ, RZ(40))
	B("Ząb", 0.3, 0.3, 0.14, -0.2, 2.88, 1.74, BIALY)
	B("Ząb", 0.3, 0.3, 0.14, 0.35, 2.9, 1.73, BIALY)
	-- plaster na brzuchu (twardziel po przejściach)
	B("Plaster", 0.95, 0.3, 0.12, -1.05, 2.25, 1.68, C(250, 222, 190), RZ(40))
	B("Plaster", 0.95, 0.3, 0.12, -1.05, 2.25, 1.7, C(250, 222, 190), RZ(-40))
	-- czapka z daszkiem naciągnięta zawadiacko, z prążkami; kawałek odgryziony przez wiewiórkę
	local cz = CFrame.new(0, 5.55, 0) * RZ(-7)
	czesc("Czapka", Vector3.new(4.5, 2.7, 4.3), cz, CZAPKA, "kula")
	czesc("Czapka spód", Vector3.new(4.5, 0.5, 4.3), cz * CFrame.new(0, -0.55, 0), CZAPKA, "walec")
	czesc("Daszek", Vector3.new(4.2, 0.4, 3.4), cz * CFrame.new(0.3, -0.7, 1.5), C(96, 60, 38), "walec")
	for i = -2, 2 do
		czesc("Prążek", Vector3.new(0.3, 2.3, 0.2), cz * CFrame.Angles(0, math.rad(i * 26), 0) * CFrame.new(0, 0.25, 2.02) * CFrame.Angles(math.rad(-24), 0, 0), CZAPKA_J, "kula")
	end
	czesc("Odgryziony kawałek", Vector3.new(1.5, 1.35, 1.0), cz * CFrame.new(-1.55, -0.2, 1.38), SKORA, "kula")
	czesc("Wyszczerbienie", Vector3.new(0.4, 0.5, 0.3), cz * CFrame.new(-1.0, 0.35, 1.78) * RZ(35), CZAPKA)
	czesc("Wyszczerbienie", Vector3.new(0.4, 0.5, 0.3), cz * CFrame.new(-1.6, 0.52, 1.62) * RZ(-10), CZAPKA)
	czesc("Wyszczerbienie", Vector3.new(0.4, 0.5, 0.3), cz * CFrame.new(-2.1, 0.3, 1.28) * RZ(-40), CZAPKA)
	czesc("Okruszek", Vector3.new(0.3, 0.3, 0.3), CFrame.new(-2.6, 4.4, 1.5), CZAPKA_J, "kula")
	czesc("Ogonek", Vector3.new(0.5, 1.3, 0.5), cz * CFrame.new(0.2, 1.75, 0) * RZ(-14), PATYK)
	czesc("Listek", Vector3.new(1.8, 1.0, 0.24), cz * CFrame.new(1.2, 2.3, 0) * RZ(24), LISC, "kula")
	czesc("Listek żyłka", Vector3.new(1.4, 0.1, 0.26), cz * CFrame.new(1.2, 2.3, 0) * RZ(24), C(150, 214, 110))
	-- prawa ręka-patyk (po prawej dla patrzącego) opuszczona; miecz z patyka trzymany jak broń u kotów ras:
	-- prawie poziomo, do przodu i lekko w dół, odchylony na zewnątrz (Paweł 29.11)
	B("Ramię", 0.32, 1.7, 0.32, 2.25, 3.05, 0.55, PATYK, CFrame.Angles(math.rad(-22), 0, math.rad(24)))
	local dlon = Vector3.new(2.6, 2.3, 0.95)
	local kier = Vector3.new(0.3, -0.34, 0.89).Unit
	for _, k in ipairs({ -1, 0, 1 }) do
		B("Paluszek", 0.16, 0.45, 0.16, dlon.X + k * 0.16, dlon.Y - 0.1, dlon.Z + 0.1, PATYK, CFrame.Angles(math.rad(40), 0, math.rad(k * 25)))
	end
	local function wzdluz(odl: number): CFrame -- ramka na osi miecza: lokalne Z = kierunek ostrza
		local punkt = dlon + kier * odl
		return CFrame.lookAt(punkt, punkt + kier) * CFrame.Angles(0, math.pi, 0)
	end
	-- mieczyk jak w wariancie v2 (gruby, zabawkowy), ale krótszy — Paweł 29.11
	czesc("Miecz głowica", Vector3.new(0.75, 0.75, 0.75), wzdluz(-0.7), C(138, 94, 60), "kula")
	czesc("Miecz rękojeść", Vector3.new(0.45, 0.45, 1.0), wzdluz(-0.1), C(138, 94, 60))
	czesc("Miecz jelec", Vector3.new(1.5, 0.5, 0.5), wzdluz(0.55), LISC)
	czesc("Miecz ostrze", Vector3.new(0.75, 0.5, 2.1), wzdluz(1.8), C(206, 170, 120))
	czesc("Miecz czubek", Vector3.new(0.53, 0.5, 0.53), wzdluz(2.85) * CFrame.Angles(0, math.rad(45), 0), C(206, 170, 120))
	-- lewa ręka oparta na biodrze: dwa odcinki
	B("Ramię", 0.32, 1.5, 0.32, -2.4, 3.1, 0.4, PATYK, RZ(-42))
	B("Przedramię", 0.32, 1.3, 0.32, -2.35, 2.2, 0.55, PATYK, RZ(48))
	for _, k in ipairs({ -30, 30 }) do
		B("Paluszek", 0.16, 0.45, 0.16, -1.85, 1.85, 0.7, PATYK, RZ(48 + k + 90))
	end
end
m.WorldPivot = o

local function RX(st: number): CFrame
	return CFrame.Angles(math.rad(st), 0, 0)
end
local function nowyPet(nazwa: string, miejsce: number, kolor: Color3, podpis: string, obrotY: number)
	m = Instance.new("Model")
	m.Name = nazwa
	m.Parent = pety
	o = CFrame.new(X0 + miejsce * ODSTEP, Y0 + 1.08, Z0) * CFrame.Angles(0, math.rad(obrotY), 0)
	postument(miejsce * ODSTEP, kolor, nazwa, podpis)
end
local function oczko(x: number, y: number, z: number, r: number, teczowka: Color3)
	K("Oko", r * 2, r * 2.2, r * 0.8, x, y, z, BIALY)
	K("Tęczówka", r * 1.4, r * 1.55, r * 0.6, x, y - r * 0.05, z + r * 0.26, teczowka)
	K("Źrenica", r * 0.75, r * 0.9, r * 0.4, x, y - r * 0.05, z + r * 0.44, C(40, 24, 22))
	K("Błysk", r * 0.5, r * 0.5, r * 0.25, x - r * 0.3, y + r * 0.38, z + r * 0.58, BIALY)
end

------------------------------------------------------------ Mossy Snail — niepospolity: ślimak-wyścigowiec
-- Zostaje z arkusza: jasnozielony ślimak, brązowa muszla ze spiralą, mech i muchomor na wierzchu, czułki.
-- Dochodzi: poza „na start” (uniesiony przód), gogle wyścigowe na czole, zacięta mina z językiem na wierzchu;
-- żart — dopalacz z szyszki przywiązany z tyłu muszli, a zamiast ognia lecą z niego jesienne liście.
nowyPet("Mossy Snail", 1, C(110, 196, 110), "UNCOMMON · FOREST EGG", -24)
do
	local SKORA, SKORA_J, MUSZLA, MUSZLA_J, MECH, TUSZ = C(160, 214, 150), C(204, 238, 190), C(128, 84, 56), C(176, 124, 82), C(96, 170, 80), C(60, 40, 34)
	K("Noga", 2.7, 1.1, 6.2, 0, 0.55, -0.5, SKORA)
	K("Koniec ogona", 1.7, 0.8, 1.8, 0, 0.45, -3.5, SKORA)
	K("Pierś", 3.1, 3.2, 2.8, 0, 1.9, 1.7, SKORA, RX(-14))
	K("Brzuszek", 2.2, 2.3, 0.9, 0, 1.8, 2.9, SKORA_J, RX(-14))
	K("Głowa", 3.9, 3.3, 3.3, 0, 4.05, 2.3, SKORA)
	K("Połysk", 0.7, 0.4, 0.3, -1.0, 5.1, 3.3, SKORA_J)
	for _, s in ipairs({ -1, 1 }) do
		oczko(s * 0.8, 4.25, 3.72, 0.5, C(70, 110, 60))
		B("Brew", 0.95, 0.22, 0.22, s * 0.8, 5.0, 3.72, C(70, 120, 66), RZ(s * -20))
		K("Rumieniec", 0.6, 0.34, 0.2, s * 1.35, 3.6, 3.45, C(255, 160, 160))
		-- czułki odchylone do tyłu jak od pędu
		K("Czułek", 0.6, 2.0, 0.6, s * 1.0, 6.05, 1.7, SKORA, CFrame.Angles(math.rad(-30), 0, math.rad(s * -10)))
		K("Czułek kulka", 1.0, 1.0, 1.0, s * 1.15, 7.0, 1.25, SKORA_J)
		K("Czułek kropka", 0.4, 0.4, 0.3, s * 1.15, 7.05, 1.68, TUSZ)
		-- gogle wyścigowe zsunięte na czoło
		W("Gogle oprawka", 1.15, 0.45, s * 0.62, 5.3, 3.28, C(96, 62, 44), RX(70))
		W("Gogle szkło", 0.85, 0.5, s * 0.62, 5.32, 3.32, C(170, 220, 240), RX(70))
		-- spirala na bokach muszli
		W("Spirala", 2.5, 0.2, s * 1.92, 3.0, -1.3, MUSZLA_J, RZ(90))
		W("Spirala", 1.6, 0.24, s * 1.94, 3.0, -1.3, MUSZLA, RZ(90))
		W("Spirala", 0.8, 0.28, s * 1.96, 3.0, -1.3, MUSZLA_J, RZ(90))
		K("Mech zwis", 1.2, 1.7, 1.2, s * 1.55, 4.3, -1.3 + s * 0.7, MECH)
		K("Mech zwis", 0.9, 1.2, 0.9, s * 1.3, 4.35, -2.5 + s * 0.3, C(120, 190, 96))
	end
	W("Pasek gogli", 2.6, 0.4, 0, 5.2, 2.3, C(96, 62, 44))
	B("Uśmiech", 1.2, 0.16, 0.14, 0, 3.3, 3.82, TUSZ, RZ(-6))
	K("Język", 0.5, 0.6, 0.3, 0.55, 3.1, 3.82, C(255, 130, 140), RZ(20))
	K("Muszla", 3.9, 3.9, 3.3, 0, 3.0, -1.3, MUSZLA)
	B("Muszla środek", 3.1, 3.1, 3.4, 0, 3.0, -1.3, MUSZLA)
	K("Mech", 3.7, 1.3, 3.3, 0, 4.8, -1.3, MECH)
	W("Muchomor nóżka", 0.65, 1.0, 0.4, 5.7, -1.5, C(250, 244, 226))
	K("Muchomor", 1.8, 1.0, 1.8, 0.4, 6.4, -1.5, C(220, 64, 58))
	for _, q in ipairs({ { 0.1, 6.82, -1.1 }, { 0.85, 6.7, -1.7 }, { 0.2, 6.75, -2.0 } }) do
		K("Kropka", 0.36, 0.2, 0.36, q[1], q[2], q[3], BIALY)
	end
	B("Pas wyścigowy", 0.7, 0.14, 3.2, 0, 4.98, -1.3, BIALY)
	B("Tyczka flagi", 0.3, 4.0, 0.3, 1.5, 6.6, -2.6, C(138, 94, 60))
	for w = 0, 1 do
		for k = 0, 2 do
			B("Flaga", 0.6, 0.6, 0.16, 1.5 - 0.45 - k * 0.6, 8.3 - w * 0.6, -2.6, if (w + k) % 2 == 0 then C(40, 36, 44) else BIALY)
		end
	end
	-- dopalacz z szyszki i „płomień” z jesiennych liści
	K("Szyszka", 1.7, 1.7, 1.4, 0, 2.6, -3.2, C(120, 78, 50))
	K("Szyszka", 1.3, 1.3, 1.1, 0, 2.6, -4.0, C(140, 94, 60))
	K("Szyszka", 0.9, 0.9, 0.8, 0, 2.6, -4.6, C(120, 78, 50))
	B("Sznurek", 4.0, 0.3, 0.3, 0, 2.6, -2.6, C(236, 222, 190))
	K("Liść-płomień", 1.0, 0.5, 1.6, 0, 2.6, -5.5, C(246, 150, 50), RX(8))
	K("Liść-płomień", 0.8, 0.45, 1.3, 0.5, 3.0, -5.3, C(250, 200, 70), CFrame.Angles(math.rad(-18), math.rad(20), 0))
	K("Liść-płomień", 0.8, 0.45, 1.3, -0.5, 2.2, -5.3, C(226, 90, 50), CFrame.Angles(math.rad(20), math.rad(-20), 0))
end
m.WorldPivot = o

------------------------------------------------------------ Leaf Fox — rzadki: lis-ninja
-- Zostaje z arkusza: pomarańczowy kanciasty lisek, uszy z liści, kołnierz z listków, liść na końcu ogona, ciemne łapki.
-- Dochodzi: jedna łapa uniesiona, zadowolone półprzymknięte oczy i kieł; żart — maska ninja z liścia z powiewającymi
-- końcami i miecz z patyka na plecach. Rzadki, więc świeci tylko liść na końcu ogona.
nowyPet("Leaf Fox", 2, C(86, 150, 240), "RARE · FOREST EGG", -32)
do
	local RUDY, RUDY_C, KREM, LAPA, LISC, LISC_C, TUSZ = C(242, 140, 56), C(214, 112, 44), C(252, 232, 204), C(84, 52, 40), C(100, 176, 82), C(58, 128, 64), C(60, 36, 30)
	for _, k in ipairs({ { -1, 1 }, { -1, -1 }, { 1, -1 } }) do
		W("Noga", 1.05, 1.7, k[1] * 0.95, 1.0, k[2] * 1.25, RUDY)
		K("Łapa", 1.25, 0.8, 1.35, k[1] * 0.95, 0.4, k[2] * 1.25 + 0.1, LAPA)
	end
	W("Noga uniesiona", 1.05, 1.6, 0.95, 1.6, 1.7, RUDY, RX(-48))
	K("Łapa uniesiona", 1.25, 0.9, 1.3, 0.95, 1.25, 2.45, LAPA)
	K("Tułów", 3.0, 2.7, 4.2, 0, 2.6, 0, RUDY)
	K("Pierś", 2.1, 2.1, 1.3, 0, 2.4, 1.7, KREM)
	-- puszysty ogon ze świecącym liściem
	K("Ogon", 1.9, 1.9, 3.2, 0, 3.4, -2.9, RUDY, RX(38))
	K("Ogon koniec", 1.5, 1.5, 1.8, 0, 4.6, -3.9, KREM, RX(38))
	local lisc = K("Liść ogona", 1.3, 2.1, 0.5, 0, 5.8, -4.3, C(150, 236, 120), RX(-12))
	swiatlo(lisc, C(170, 255, 130), 8, 0.8)
	-- głowa
	K("Głowa", 4.1, 3.5, 3.5, 0, 5.1, 1.7, RUDY)
	K("Połysk", 0.8, 0.4, 0.3, -1.2, 6.3, 2.7, C(255, 190, 120))
	K("Pyszczek", 1.7, 1.2, 1.3, 0, 4.3, 3.05, KREM)
	K("Nos", 0.5, 0.38, 0.38, 0, 4.68, 3.66, TUSZ)
	K("Uśmieszek", 0.85, 0.5, 0.3, 0.12, 4.0, 3.6, TUSZ, RZ(12))
	K("Języczek", 0.4, 0.22, 0.2, 0.15, 3.88, 3.68, C(255, 130, 140))
	B("Kieł", 0.18, 0.26, 0.14, 0.4, 4.12, 3.72, BIALY)
	-- maska ninja z liścia dookoła głowy, końce powiewają z boku
	W("Opaska", 3.75, 0.75, 0, 6.05, 1.7, LISC_C)
	W("Opaska brzeg", 3.8, 0.2, 0, 6.05, 1.7, LISC)
	B("Opaska koniec", 0.55, 2.0, 0.3, -2.3, 5.75, 0.7, LISC_C, CFrame.Angles(math.rad(20), 0, math.rad(-62)))
	B("Opaska koniec", 0.5, 1.6, 0.3, -2.45, 5.2, 0.4, LISC, CFrame.Angles(math.rad(10), 0, math.rad(-82)))
	K("Węzeł opaski", 0.85, 0.85, 0.75, -1.9, 6.0, 1.1, LISC_C)
	for _, s in ipairs({ -1, 1 }) do
		-- półprzymknięte, zadowolone oczy w otworach maski
		oczko(s * 0.95, 5.15, 3.18, 0.48, C(120, 70, 30))
		K("Powieka", 1.2, 0.62, 0.7, s * 0.95, 5.55, 3.12, RUDY, RZ(s * -8))
		K("Policzek", 1.1, 0.9, 0.9, s * 1.85, 4.45, 2.0, KREM, RZ(s * 25))
		K("Policzek kosmyk", 0.7, 0.5, 0.6, s * 2.15, 4.15, 1.9, KREM, RZ(s * 40))
		-- uszy z liści
		K("Ucho-liść", 1.6, 2.6, 0.55, s * 1.45, 7.4, 1.5, LISC, RZ(s * -18))
		B("Ucho żyłka", 0.18, 2.0, 0.6, s * 1.45, 7.35, 1.52, LISC_C, RZ(s * -18))
	end
	for i = 0, 5 do -- kołnierz z listków
		local a = i * math.pi / 3
		czesc("Listek kołnierza", Vector3.new(0.9, 0.45, 1.2), CFrame.new(math.sin(a) * 1.25, 3.55, 1.2 + math.cos(a) * 1.1) * CFrame.Angles(0, a, 0) * RX(35), if i % 2 == 0 then LISC else LISC_C, "kula")
	end
	-- miecz z patyka na plecach
	B("Miecz na plecach", 0.5, 0.5, 4.6, 0.3, 4.4, -0.9, C(206, 170, 120), CFrame.Angles(math.rad(-52), 0, math.rad(20)))
	K("Jelec", 1.3, 0.45, 0.5, 0.75, 5.7, 0.05, LISC, CFrame.Angles(math.rad(-52), 0, math.rad(20)))
end
m.WorldPivot = o

------------------------------------------------------------ Grove Fawn — legendarny: książę gaju
-- Zostaje z arkusza: jasnobrązowy jelonek w białe plamki, świecące kryształowe poroże z różowymi kwiatkami,
-- naszyjnik z liści ze świecącym zielonym klejnotem, złote nóżki, wielkie uszy.
-- Dochodzi: dumna poza (pierś do przodu, jedna noga uniesiona), wielkie błyszczące oczy z rzęsami, złote iskry;
-- żart — na czubku głowy, między rogami, uwiło sobie gniazdo pisklę w malutkiej koronie i najwyraźniej uważa,
-- że to ono tu rządzi (Paweł 29.11: „daj gniazdo jelonka między jego rogami na głowie”).
-- Ruch (tylko w Play, skrypt RuchPeta): głowa się przechyla, uszy strzygą, oczy mrugają, ogonek merda, pisklę
-- podskakuje i macha skrzydełkami, co 5 s jelonek uderza kopytkiem — po ziemi idzie fala światła i kwiaty rosną.
nowyPet("Grove Fawn", 4, C(255, 200, 70), "LEGENDARY · FOREST EGG", -28)
do
	local BRAZ, BRAZ_C, KREM, ZLOTO, ZLOTO_C, KRYSZTAL, ROZ, LISC, TUSZ = C(198, 136, 84), C(168, 110, 68), C(250, 230, 198), C(240, 186, 70), C(206, 150, 44), C(110, 206, 250), C(255, 170, 204), C(100, 176, 82), C(70, 44, 34)
	-- A(część, animacja, numer): znacznik dla skryptu RuchPeta (atrybuty Anim i Nr)
	local function A(c: Part, anim: string, nr: number?): Part
		c:SetAttribute("Anim", anim)
		if nr then
			c:SetAttribute("Nr", nr)
		end
		return c
	end
	for _, k in ipairs({ { -1, 1 }, { -1, -1 }, { 1, -1 } }) do
		W("Udo", 0.9, 1.7, k[1] * 0.8, 2.5, k[2] * 1.35, BRAZ)
		W("Noga złota", 0.75, 1.6, k[1] * 0.8, 1.1, k[2] * 1.35, ZLOTO)
		K("Kopytko", 0.95, 0.55, 1.05, k[1] * 0.8, 0.3, k[2] * 1.35 + 0.05, ZLOTO_C)
	end
	A(W("Udo uniesione", 0.9, 1.6, 0.8, 2.6, 1.7, BRAZ, RX(-40)), "noga")
	A(W("Noga złota uniesiona", 0.75, 1.4, 0.8, 1.75, 2.35, ZLOTO, RX(35)), "noga")
	A(K("Kopytko uniesione", 0.95, 0.55, 1.05, 0.8, 1.05, 2.0, ZLOTO_C, RX(35)), "noga")
	K("Tułów", 2.7, 2.7, 4.4, 0, 3.8, 0, BRAZ)
	K("Brzuch", 2.0, 1.6, 3.4, 0, 3.15, 0.1, KREM)
	for _, q in ipairs({ { -0.8, 4.95, -0.9 }, { 0.75, 5.0, -0.2 }, { -0.5, 5.05, 0.5 }, { 0.6, 4.9, -1.5 }, { -1.05, 4.6, -0.2 }, { 1.05, 4.55, -0.9 } }) do
		K("Plamka", 0.5, 0.3, 0.5, q[1], q[2], q[3], BIALY)
	end
	A(K("Ogonek", 0.9, 1.0, 1.0, 0, 4.7, -2.3, BRAZ, RX(-30)), "ogon")
	A(K("Ogonek spód", 0.6, 0.7, 0.6, 0, 4.9, -2.65, KREM), "ogon")
	K("Szyja", 1.7, 2.6, 1.7, 0, 5.4, 1.7, BRAZ, RX(22))
	K("Pierś", 1.6, 1.9, 1.1, 0, 4.6, 2.3, KREM)
	-- głowa: wszystko stąd aż po gniazdo dostaje atrybut Glowa (skrypt ruchu przechyla całą głowę naraz)
	local g0 = #m:GetChildren()
	K("Głowa", 3.7, 3.3, 3.3, 0, 7.4, 2.4, BRAZ)
	K("Połysk", 0.8, 0.4, 0.3, -1.1, 8.5, 3.3, C(240, 196, 150))
	K("Buzia", 2.5, 2.3, 1.1, 0, 7.05, 3.5, KREM)
	K("Nos", 0.55, 0.42, 0.38, 0, 7.15, 4.1, TUSZ)
	B("Uśmiech", 0.5, 0.11, 0.11, -0.22, 6.72, 4.02, TUSZ, RZ(-25))
	B("Uśmiech", 0.5, 0.11, 0.11, 0.22, 6.72, 4.02, TUSZ, RZ(25))
	for _, s in ipairs({ -1, 1 }) do
		oczko(s * 0.95, 7.75, 3.72, 0.52, C(110, 66, 40))
		K("Błysk drugi", 0.2, 0.2, 0.15, s * 0.95 + 0.25, 7.5, 4.05, BIALY)
		A(K("Powieka", 1.16, 1.26, 0.8, s * 0.95, 7.75, 3.85, BRAZ, nil, nil, 1), "powieka") -- widoczna tylko przy mrugnięciu
		B("Rzęsa", 0.4, 0.1, 0.1, s * 1.5, 8.2, 3.7, TUSZ, RZ(s * 35))
		B("Rzęsa", 0.4, 0.1, 0.1, s * 1.6, 7.95, 3.68, TUSZ, RZ(s * 10))
		K("Rumieniec", 0.6, 0.34, 0.2, s * 1.4, 6.95, 3.62, C(255, 160, 160))
		A(K("Ucho", 2.0, 1.2, 0.65, s * 2.4, 7.95, 2.1, BRAZ, RZ(s * 22)), "ucho", s)
		A(K("Ucho środek", 1.35, 0.72, 0.5, s * 2.4, 7.95, 2.3, C(255, 196, 196), RZ(s * 22)), "ucho", s)
		-- kryształowe poroże z kwiatkami, rozstawione szerzej — między rogami siedzi gniazdo
		local glowne = B("Poroże", 0.75, 3.2, 0.75, s * 1.3, 10.3, 2.1, KRYSZTAL, RZ(s * -14), SZKLO, 0.12)
		B("Poroże odnoga", 0.65, 1.7, 0.65, s * 2.1, 10.5, 2.1, KRYSZTAL, RZ(s * -50), SZKLO, 0.12)
		B("Poroże połysk", 0.2, 2.2, 0.2, s * 1.3 - 0.2, 10.4, 2.5, C(220, 246, 255), RZ(s * -14))
		B("Poroże odnoga", 0.6, 1.4, 0.6, s * 0.9, 11.45, 2.1, KRYSZTAL, RZ(s * 28), SZKLO, 0.12)
		swiatlo(glowne, C(150, 230, 255), 7, 0.5)
		for _, q in ipairs({ { 2.0, 9.6 }, { 1.0, 10.7 } }) do
			K("Kwiatek", 0.7, 0.7, 0.45, s * q[1], q[2], 2.55, ROZ)
			K("Kwiatek środek", 0.3, 0.3, 0.3, s * q[1], q[2], 2.8, C(255, 226, 110))
		end
	end
	-- gniazdo wciśnięte między rogi na czubku głowy, a w nim pisklę w koronie
	W("Gniazdo", 2.0, 0.55, 0, 9.15, 2.4, C(150, 104, 66))
	W("Gniazdo środek", 1.45, 0.6, 0, 9.17, 2.4, C(120, 80, 52))
	for i = 0, 7 do
		local a = i * math.pi / 4 + 0.2
		local kolor = if i % 2 == 0 then C(120, 80, 52) else C(176, 128, 84)
		czesc("Gałązka gniazda", Vector3.new(0.14, 0.14, 0.95), CFrame.new(math.sin(a) * 0.95, 9.2 + (i % 3) * 0.09, 2.4 + math.cos(a) * 0.95) * CFrame.Angles(0, a + math.rad(70), math.rad(i % 2 * 24 - 12)), kolor)
	end
	A(K("Pisklę", 1.15, 1.1, 1.15, 0, 9.95, 2.4, C(255, 226, 110)), "piskle")
	A(B("Dziobek", 0.28, 0.2, 0.32, 0, 9.92, 3.02, C(255, 150, 50)), "piskle")
	for _, s in ipairs({ -1, 1 }) do
		A(K("Oczko pisklęcia", 0.17, 0.21, 0.12, s * 0.26, 10.12, 2.9, TUSZ), "piskle")
		A(K("Skrzydełko", 0.3, 0.6, 0.7, s * 0.6, 9.9, 2.35, C(250, 206, 84)), "skrzydelko", s)
	end
	A(W("Koronka", 0.62, 0.2, 0, 10.56, 2.4, ZLOTO), "piskle")
	for _, x in ipairs({ -0.2, 0, 0.2 }) do
		A(B("Ząbek koronki", 0.14, 0.24, 0.14, x, 10.76, 2.4, ZLOTO), "piskle")
	end
	for i, d in ipairs(m:GetChildren()) do
		if i > g0 then
			d:SetAttribute("Glowa", true)
		end
	end
	-- naszyjnik z liści ze świecącym klejnotem
	for i = 0, 6 do
		local a = math.rad(-75 + i * 25)
		czesc("Liść naszyjnika", Vector3.new(0.9, 0.5, 1.3), CFrame.new(math.sin(a) * 1.25, 4.95 - math.cos(a) * 0.35, 2.3 + math.cos(a) * 0.7) * CFrame.Angles(0, a, 0) * RX(40), LISC, "kula")
	end
	local klejnot = K("Klejnot", 0.75, 0.95, 0.5, 0, 4.25, 3.0, C(120, 236, 120))
	swiatlo(klejnot, C(150, 255, 150), 6, 0.6)
	local iskry = Instance.new("ParticleEmitter")
	iskry.Rate, iskry.Lifetime, iskry.Speed = 6, NumberRange.new(1, 1.6), NumberRange.new(0.6, 1.5)
	iskry.SpreadAngle = Vector2.new(180, 180)
	iskry.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(1, 0) })
	iskry.Color, iskry.LightEmission = ColorSequence.new(C(255, 230, 150)), 1
	iskry.Parent = klejnot
	-- EFEKTY LEGENDARNEGO PETA (Paweł 29.11: „dodaj jakieś efekty jelonkowi…”, potem „ulepsz te efekty, może zrób animacje”)
	-- 1. świetlisty krąg pod kopytkami: złote iskry w górę, osiem run krążących po obwodzie i fala światła po tupnięciu
	local krag = A(W("Krąg światła", 7.0, 0.1, 0, 0.05, 0.3, C(255, 226, 130), nil, NEON), "krag")
	krag.Transparency, krag.CastShadow = 0.72, false
	local wznoszace = Instance.new("ParticleEmitter")
	wznoszace.Rate, wznoszace.Lifetime, wznoszace.Speed = 16, NumberRange.new(1.8, 2.8), NumberRange.new(1.5, 3)
	wznoszace.EmissionDirection, wznoszace.SpreadAngle = Enum.NormalId.Right, Vector2.new(12, 12) -- oś walca: w górę
	wznoszace.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.1), NumberSequenceKeypoint.new(0.3, 0.4), NumberSequenceKeypoint.new(1, 0) })
	wznoszace.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.2), NumberSequenceKeypoint.new(1, 1) })
	wznoszace.Color, wznoszace.LightEmission = ColorSequence.new(C(255, 232, 150), C(190, 255, 190)), 1
	wznoszace.Parent = krag
	local fala = A(W("Fala światła", 1.5, 0.08, 0, 0.12, 0.3, C(255, 240, 170), nil, NEON), "fala")
	fala.Transparency, fala.CastShadow = 1, false
	for i = 0, 7 do
		local a = i * math.pi / 4
		local runa = A(czesc("Runa", Vector3.new(0.34, 0.1, 0.8), CFrame.new(math.sin(a) * 3.75, 0.16, 0.3 + math.cos(a) * 3.75) * CFrame.Angles(0, a, 0), C(255, 214, 110), nil, NEON, 0.2), "runa", i)
		runa.CastShadow = false
	end
	-- 2. tam, gdzie stanie, kwitną kwiaty: wianek kwiatków i kępek trawy wokół kopytek (kwiaty falują i rosną po tupnięciu)
	for i = 0, 9 do
		local a = i * math.pi / 5 + 0.3
		local r = if i % 2 == 0 then 2.9 else 2.5
		local x, z = math.sin(a) * r, 0.2 + math.cos(a) * r
		B("Łodyżka", 0.14, 0.6, 0.14, x, 0.3, z, LISC)
		A(K("Kwiat", 0.6, 0.4, 0.6, x, 0.7, z, if i % 3 == 0 then BIALY elseif i % 3 == 1 then ROZ else C(190, 170, 255)), "kwiat", i)
		A(K("Kwiat środek", 0.25, 0.25, 0.25, x, 0.85, z, C(255, 226, 110)), "kwiat", i)
		K("Kępka", 0.5, 0.35, 0.5, x + 0.4, 0.18, z + 0.2, C(120, 196, 96))
	end
	-- 3. snopy światła z góry (okrągłe, lekko się kołyszą); stoją za jelonkiem, żeby nie wybielały go od przodu
	for i, q in ipairs({ { -2.6, -1.2, 8 }, { 2.4, -1.8, -6 }, { 0.2, -2.9, 3 } }) do
		local snop = A(W("Snop światła", 1.6, 15, q[1], 8, q[2], C(255, 244, 200), RZ(q[3]), NEON), "snop", i)
		snop.Transparency, snop.CastShadow = 0.92, false
	end
	-- 4. płatki sypiące się z poroża
	for _, d in ipairs(m:GetChildren()) do
		if d.Name == "Poroże" then
			local platki = Instance.new("ParticleEmitter")
			platki.Rate, platki.Lifetime, platki.Speed = 2.5, NumberRange.new(2.5, 3.5), NumberRange.new(0.4, 1)
			platki.SpreadAngle, platki.Acceleration = Vector2.new(180, 180), Vector3.new(0, -1.4, 0)
			platki.Rotation, platki.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-90, 90)
			platki.Size = NumberSequence.new(0.32)
			platki.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.8, 0.1), NumberSequenceKeypoint.new(1, 1) })
			platki.Color, platki.LightEmission = ColorSequence.new(ROZ), 0.3
			platki.Parent = d
		end
	end
	-- 5. trzy świetliste duszki krążące po pochylonych orbitach
	for i = 0, 2 do
		local a = i * 2 * math.pi / 3
		local duszek = A(K("Duszek", 0.55, 0.55, 0.55, math.sin(a) * 4.3, 6 + i * 1.3, 0.3 + math.cos(a) * 4.3, C(190, 240, 255), nil, NEON), "duszek", i)
		duszek.CastShadow = false
		swiatlo(duszek, C(170, 230, 255), 4, 0.35)
		local slad = Instance.new("ParticleEmitter")
		slad.Rate, slad.Lifetime, slad.Speed = 14, NumberRange.new(0.6, 0.9), NumberRange.new(0, 0.2)
		slad.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(1, 0) })
		slad.Color, slad.LightEmission, slad.LockedToPart = ColorSequence.new(C(170, 230, 255)), 1, false
		slad.Parent = duszek
	end
	-- 6. wir liści i płatków wznoszący się spiralą wokół jelonka
	for i = 0, 5 do
		local a = i * 1.05
		local lisc = A(K("Wirujący liść", 0.7, 0.14, 0.42, math.sin(a) * 2.8, 1 + i * 1.7, 0.3 + math.cos(a) * 2.8, if i % 2 == 0 then C(140, 214, 110) else ROZ), "wir", i)
		lisc.CastShadow = false
	end
	-- 7. dwa motyle latające wokół poroża (Rola: 0 = tułów, −1 i 1 = skrzydła)
	for i = 0, 1 do
		local kol = if i == 0 then C(255, 190, 90) else C(170, 200, 255)
		local bx, by, bz = (i * 2 - 1) * 3.4, 9.5 + i * 1.4, 1.6
		A(B("Motyl", 0.14, 0.14, 0.5, bx, by, bz, TUSZ), "motyl", i):SetAttribute("Rola", 0)
		A(B("Motyl skrzydło", 0.6, 0.06, 0.55, bx - 0.33, by, bz, kol), "motyl", i):SetAttribute("Rola", -1)
		A(B("Motyl skrzydło", 0.6, 0.06, 0.55, bx + 0.33, by, bz, kol), "motyl", i):SetAttribute("Rola", 1)
	end
end
m.WorldPivot = o

-- Skrypt ruchu (działa w Play): każdy pet lekko podskakuje; części z atrybutem Anim albo Glowa dostają własny ruch
-- liczony względem miejsca, w którym zostały zbudowane (rel = położenie w układzie peta).
local RUCH = [[
local RunService = game:GetService("RunService")
local sin, cos, abs, rad, exp = math.sin, math.cos, math.abs, math.rad, math.exp
local SWIECACE = { ["Poroże"] = true, ["Klejnot"] = true, ["Duszek"] = true }
local lista = {}
for i, m in ipairs(script.Parent:WaitForChild("Pety"):GetChildren()) do
	if m:IsA("Model") then
		local p = { m = m, cf = m:GetPivot(), faza = i * 1.7, ruchome = {}, swiatla = {} }
		for _, d in ipairs(m:GetDescendants()) do
			if d:IsA("BasePart") and (d:GetAttribute("Anim") or d:GetAttribute("Glowa")) then
				table.insert(p.ruchome, {
					p = d,
					rel = p.cf:ToObjectSpace(d.CFrame),
					anim = d:GetAttribute("Anim") or "",
					nr = d:GetAttribute("Nr") or 0,
					rola = d:GetAttribute("Rola") or 0,
					glowa = d:GetAttribute("Glowa") == true,
					siatka = d:FindFirstChildOfClass("SpecialMesh"),
					rozmiar = d.Size,
				})
			elseif d:IsA("PointLight") and SWIECACE[d.Parent.Name] then
				table.insert(p.swiatla, { l = d, moc = d.Brightness, faza = #p.swiatla * 1.3 })
			end
		end
		table.insert(lista, p)
	end
end
local I = CFrame.new()
local function wokol(punkt, obrot) -- obrót wokół punktu w układzie peta
	return CFrame.new(punkt) * obrot * CFrame.new(-punkt)
end
local function torMotyla(k, nr)
	return Vector3.new(sin(k) * 3.4, 9.5 + nr * 1.4 + 0.9 * sin(k * 2.3 + nr), 1.6 + cos(k) * 3.0)
end
local SZYJA, OGON, BIODRO, PISKLE = Vector3.new(0, 6.3, 2.0), Vector3.new(0, 4.5, -1.9), Vector3.new(0.8, 3.3, 1.5), Vector3.new(0, 9.5, 2.4)
local CYKL = 5 -- co tyle sekund jelonek uderza kopytkiem
local t = 0
RunService.Heartbeat:Connect(function(dt)
	t += dt
	for _, p in ipairs(lista) do
		local teraz = p.cf * CFrame.new(0, 0.14 * abs(sin(t * 2.4 + p.faza)), 0) * CFrame.Angles(0, rad(9) * sin(t * 1.1 + p.faza), rad(3) * sin(t * 2 + p.faza))
		p.m:PivotTo(teraz)
		if #p.ruchome > 0 then
			local f = t % CYKL
			local tupniecie = if f < 0.6 then sin(f / 0.6 * math.pi) else 0
			local fala = math.clamp((f - 0.3) / 1.5, 0, 1)
			local blysk = exp(-((f - 0.45) / 0.22) ^ 2) -- chwila tuż po tupnięciu
			local glowa = wokol(SZYJA, CFrame.Angles(rad(4) * sin(t * 1.3) + rad(7) * tupniecie, rad(10) * sin(t * 0.7), rad(7) * sin(t * 0.9)))
			local mrugniecie = (t % 3.4) < 0.13
			local podskok = abs(sin(t * 3.2)) ^ 3
			local piskle = CFrame.new(0, 0.32 * podskok, 0) * wokol(PISKLE, CFrame.Angles(0, rad(28) * sin(t * 1.6), 0))
			for _, r in ipairs(p.ruchome) do
				local a, nr = r.anim, r.nr
				local baza = teraz
				local T = if r.glowa then glowa else I
				local cf = nil
				if a == "ucho" then
					local drgniecie = math.max(0, sin(t * 0.8 + nr)) ^ 14 * sin(t * 34) * rad(16)
					T = T * wokol(Vector3.new(nr * 1.5, 7.7, 2.1), CFrame.Angles(0, 0, nr * rad(9) * sin(t * 1.5 + nr) + drgniecie))
				elseif a == "powieka" then
					r.p.Transparency = if mrugniecie then 0 else 1
				elseif a == "piskle" then
					T = T * piskle
				elseif a == "skrzydelko" then
					T = T * piskle * wokol(Vector3.new(nr * 0.5, 10.1, 2.4), CFrame.Angles(0, 0, nr * rad(75) * podskok * (0.65 + 0.35 * sin(t * 30))))
				elseif a == "ogon" then
					T = wokol(OGON, CFrame.Angles(0, rad(24) * sin(t * 10) * (0.3 + 0.7 * math.max(0, sin(t * 0.9)) ^ 2), 0))
				elseif a == "noga" then
					T = CFrame.new(0, -0.6 * tupniecie, 0) * wokol(BIODRO, CFrame.Angles(rad(18) * tupniecie, 0, 0))
				elseif a == "kwiat" then
					local k = 1 + 0.2 * sin(t * 2.4 - nr * 0.63) + 0.7 * exp(-((f - 0.8) / 0.25) ^ 2)
					if r.siatka then
						r.siatka.Scale = Vector3.one * k
					end
					baza, T = p.cf, CFrame.new(0, (k - 1) * 0.25, 0)
				elseif a == "krag" then
					baza = p.cf
					r.p.Transparency = 0.72 + 0.08 * sin(t * 2.6) - 0.3 * blysk
				elseif a == "fala" then
					baza = p.cf
					local srednica = 1.5 + 6.3 * fala
					r.p.Size = Vector3.new(r.rozmiar.X, srednica, srednica)
					r.p.Transparency = if fala <= 0 or fala >= 1 then 1 else 0.4 + 0.6 * fala
				elseif a == "snop" then
					baza = p.cf
					r.p.Transparency = 0.9 + 0.04 * sin(t * 1.3 + nr * 2.1) - 0.1 * blysk
					T = wokol(Vector3.new(0, 15, 0), CFrame.Angles(0, 0, rad(3) * sin(t * 0.6 + nr * 2)))
				elseif a == "runa" then
					local kat = -t * 0.7 + nr * math.pi / 4
					cf = p.cf * CFrame.new(sin(kat) * 3.75, 0.16 + 0.1 * sin(t * 3 + nr) + 0.5 * blysk, 0.3 + cos(kat) * 3.75) * CFrame.Angles(0, kat, 0)
					r.p.Transparency = 0.1 + 0.3 * (0.5 + 0.5 * sin(t * 3 + nr * 0.8))
				elseif a == "wir" then
					local u = (t * 0.22 + nr / 6) % 1
					local kat = t * 2.2 + nr * 1.05
					local promien = 3.3 - 1.7 * u
					cf = p.cf * CFrame.new(sin(kat) * promien, 0.6 + u * 11.5, 0.3 + cos(kat) * promien) * CFrame.Angles(t * 3 + nr, kat, rad(30))
					r.p.Transparency = if u < 0.1 then 1 - u * 10 elseif u > 0.75 then (u - 0.75) * 4 else 0
				elseif a == "duszek" then
					local kat = t * 1.5 + nr * 2.0944
					cf = p.cf * CFrame.new(0, 6.4, 0.3) * CFrame.Angles(0, nr * 2.0944, 0) * CFrame.Angles(rad(32), 0, 0) * CFrame.new(sin(kat) * 4.3, 0, cos(kat) * 4.3)
				elseif a == "motyl" then
					local kier = if nr == 0 then 1 else -1
					local k = t * (0.9 + 0.25 * nr) * kier + nr * 2
					local lot = CFrame.lookAt(torMotyla(k, nr), torMotyla(k + 0.06 * kier, nr))
					local mach = rad(15) + rad(55) * sin(t * 24 + nr)
					cf = p.cf * lot * CFrame.Angles(0, 0, r.rola * mach) * CFrame.new(r.rola * 0.33, 0, 0)
				end
				r.p.CFrame = cf or (baza * T * r.rel)
			end
			for _, l in ipairs(p.swiatla) do
				l.l.Brightness = l.moc * (0.75 + 0.35 * sin(t * 2.2 + l.faza) + 0.8 * blysk)
			end
		end
	end
end)
]]
if not RunService:IsRunning() then
	local s = Instance.new("Script")
	s.Name = "RuchPeta"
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
