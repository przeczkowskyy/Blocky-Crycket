-- Podgląd przebudowy jednego peta z jajka Lasu w nowym duchu „epicko i śmiesznie” (Paweł 29.11: „przebuduj dla mnie
-- 1 peta z jajka lasu… daj mi na razie podgląd, jak by mógł zostać przebudowany, żeby nie wyglądał tak zwyczajnie”).
-- Wybrany: Glow Owl (świetlikówka, epicki) — pet, którego Paweł nosi w grze. Dotychczasowy wzór:
-- assets/refs/pety_las/swietlikowka_obroty.jpg (fioletowa sówka z kremową twarzą, pomarańczowe oczy, lampion na brzuchu).
-- Co zostaje: kolory (fiolet, krem, pomarańcz), uszy-pędzelki, lampion ze świetlikami, świetliki dookoła.
-- Co dochodzi: poza bohatera (skrzydła rozłożone jak peleryna, świecące końce lotek), jeden żart — za duży kapelusz
-- nocnego stróża zsunięty na jedno oko, z lampionem dyndającym na czubku — jedno oko wielkie, drugie przymknięte,
-- krzaczaste brwi, złoty półksiężyc na piersi.
-- Model poglądowy bez szkieletu, w kontenerze Workspace/PetLasuPodglad (atrybut Wygenerowane), obok petów Bagna.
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
kont:SetAttribute("Opis", "Podgląd przebudowy Glow Owl; nie jest częścią gry")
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

-- postument epickiego peta z podpisem
do
	local kol = C(176, 110, 240)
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
	for i, t in ipairs({ "Glow Owl — new look", "EPIC · FOREST EGG" }) do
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

local RUCH = [[
local RunService = game:GetService("RunService")
local m = script.Parent:WaitForChild("Pety"):WaitForChild("Glow Owl")
local cf = m:GetPivot()
local t = 0
RunService.Heartbeat:Connect(function(dt)
	t += dt
	m:PivotTo(cf * CFrame.new(0, 0.14 * math.abs(math.sin(t * 2.4)), 0) * CFrame.Angles(0, math.rad(9) * math.sin(t * 1.1), math.rad(3) * math.sin(t * 2)))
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
