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
local X0, Z0 = 1016, -438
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
kont:SetAttribute("Opis", "Podgląd przebudowy petów Lasu (Glow Owl, Acorny); nie jest częścią gry")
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

local o = CFrame.new(X0, Y0 + 1.08, Z0)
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
postument(0, C(176, 110, 240), "Glow Owl — new look", "EPIC · FOREST EGG")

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
o = CFrame.new(X0 + 13, Y0 + 1.08, Z0)
postument(13, C(170, 176, 190), "Acorny — new look", "COMMON · FOREST EGG")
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
	czesc("Miecz rękojeść", Vector3.new(0.34, 0.34, 1.1), wzdluz(-0.15), PATYK)
	czesc("Miecz głowica", Vector3.new(0.5, 0.5, 0.5), wzdluz(-0.8), C(206, 138, 70), "kula")
	czesc("Jelec z listka", Vector3.new(1.7, 0.3, 0.5), wzdluz(0.55), LISC, "kula")
	czesc("Miecz", Vector3.new(0.3, 0.3, 3.6), wzdluz(2.45), C(206, 170, 120))
	czesc("Miecz czubek", Vector3.new(0.3, 0.3, 0.3), wzdluz(4.35) * CFrame.Angles(math.rad(45), 0, 0), C(226, 196, 150))
	czesc("Sęk", Vector3.new(0.36, 0.2, 0.2), wzdluz(2.9), PATYK)
	czesc("Pęd na mieczu", Vector3.new(0.5, 0.12, 0.3), wzdluz(1.6) * CFrame.new(0.3, 0.1, 0) * CFrame.Angles(0, 0, math.rad(30)), LISC, "kula")
	-- lewa ręka oparta na biodrze: dwa odcinki
	B("Ramię", 0.32, 1.5, 0.32, -2.4, 3.1, 0.4, PATYK, RZ(-42))
	B("Przedramię", 0.32, 1.3, 0.32, -2.35, 2.2, 0.55, PATYK, RZ(48))
	for _, k in ipairs({ -30, 30 }) do
		B("Paluszek", 0.16, 0.45, 0.16, -1.85, 1.85, 0.7, PATYK, RZ(48 + k + 90))
	end
end
m.WorldPivot = o

local RUCH = [[
local RunService = game:GetService("RunService")
local lista = {}
for i, m in ipairs(script.Parent:WaitForChild("Pety"):GetChildren()) do
	if m:IsA("Model") then
		table.insert(lista, { m = m, cf = m:GetPivot(), faza = i * 1.7 })
	end
end
local t = 0
RunService.Heartbeat:Connect(function(dt)
	t += dt
	for _, p in ipairs(lista) do
		p.m:PivotTo(p.cf * CFrame.new(0, 0.14 * math.abs(math.sin(t * 2.4 + p.faza)), 0) * CFrame.Angles(0, math.rad(9) * math.sin(t * 1.1 + p.faza), math.rad(3) * math.sin(t * 2 + p.faza)))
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
