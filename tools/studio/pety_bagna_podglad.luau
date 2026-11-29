-- Pety jajka Bagna według arkuszy Pawła (29.11: „przebuduj mi modele petów według załączonych referencji, mają jak
-- najlepiej im odpowiadać”). Arkusze: assets/refs/pety_bagno/<id>_obroty.jpg (pałkuś, nenufarek, ważeczka, ognik,
-- perłowa wydra). To modele poglądowe w kontenerze Workspace/PetyBagnaPodglad (atrybut Wygenerowane), na postumentach
-- w kolorach rzadkości, tuż na południe od podglądu miasteczka. Pety w grze buduje pakiet Karola swiat/pety_proba
-- (szkielet, klipy, logika) — tu jest wzór wyglądu do przeniesienia tam.
--   Uruchomienie: python tools/studio_mcp.py luau tools/studio/pety_bagna_podglad.luau   (ponowne = odbudowa)
-- Co wzięte z arkuszy: proporcje (wielka głowa), kolory, miny i jeden żart każdego peta —
--   Cattail: głowa-pałka, napięte bicepsy, ważka na listku · Lily Turtle: liść lilii jak za duży kapelusz z lotosem,
--   senne oczy, ząb, kropla u nosa, trzcina w łapce · Dragonfly: kanciasta głowa, kuliste oczy, gogle, szal, ręce
--   skrzyżowane, ogon z lampką · Wisp: płomyk w za dużej zardzewiałej latarni, kciuk w górę · Pearl Otter: zamknięte
--   oczy, perła w łapach, korona z muszli, za krótka peleryna.
-- Przód peta = +Z (do kamery z południa). Skala poglądowa: ok. 2 × większe niż pet idący za graczem.
local CHS = game:GetService("ChangeHistoryService")
local RunService = game:GetService("RunService")
local NAZWA = "PetyBagnaPodglad"
local X0, Z0 = 976, -438
local bp = workspace:FindFirstChild("Baseplate")
local Y0 = (bp and bp:IsA("BasePart")) and (bp.Position.Y + bp.Size.Y / 2) or 0
local stary = workspace:FindFirstChild(NAZWA)
if stary and not stary:GetAttribute("Wygenerowane") then
	return "W Workspace jest kontener " .. NAZWA .. " bez atrybutu Wygenerowane — nie ruszam"
end
local rec = CHS:TryBeginRecording("Pety Bagna według arkuszy")
if stary then
	stary:Destroy()
end
local kont = Instance.new("Folder")
kont.Name = NAZWA
kont:SetAttribute("Wygenerowane", true)
kont:SetAttribute("Autor", "Paweł (Claude Code), 2026-11-29")
kont:SetAttribute("Opis", "Pety jajka Bagna według arkuszy Pawła — wzór wyglądu; nie są częścią gry")
kont.Parent = workspace

local function C(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end
local TUSZ, BIALY = C(72, 44, 36), Color3.new(1, 1, 1)
local pety = Instance.new("Model")
pety.Name = "Pety"
local kontur = Instance.new("Highlight")
kontur.Name = "Kontur"
kontur.FillTransparency, kontur.OutlineTransparency, kontur.OutlineColor = 1, 0, C(70, 40, 30)
kontur.DepthMode = Enum.HighlightDepthMode.Occluded
kontur.Parent = pety
pety.Parent = kont

type Pet = { m: Model, o: CFrame }
local NEON, SZKLO = Enum.Material.Neon, Enum.Material.Glass
local function czesc(p: Pet, nazwa: string, s: Vector3, cf: CFrame, kol: Color3, ksztalt: string?, mat: Enum.Material?, przezr: number?): Part
	local c = Instance.new("Part")
	c.Name, c.Size, c.Color = nazwa, s, kol
	c.Material, c.Transparency = mat or Enum.Material.SmoothPlastic, przezr or 0
	c.Anchored, c.CanCollide, c.CastShadow = true, false, (przezr or 0) < 0.3
	c.TopSurface, c.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	if ksztalt == "kula" then
		local sm = Instance.new("SpecialMesh")
		sm.MeshType = Enum.MeshType.Sphere
		sm.Parent = c
		c.CFrame = p.o * cf
	elseif ksztalt == "walec" then -- oś walca = lokalne Y podanej ramki
		c.Shape = Enum.PartType.Cylinder
		c.Size = Vector3.new(s.Y, s.X, s.Z)
		c.CFrame = p.o * cf * CFrame.Angles(0, 0, math.pi / 2)
	else
		c.CFrame = p.o * cf
	end
	c.Parent = p.m
	return c
end
local function K(p: Pet, n: string, sx: number, sy: number, sz: number, x: number, y: number, z: number, kol: Color3, rot: CFrame?, mat: Enum.Material?, t: number?): Part
	return czesc(p, n, Vector3.new(sx, sy, sz), CFrame.new(x, y, z) * (rot or CFrame.new()), kol, "kula", mat, t)
end
local function B(p: Pet, n: string, sx: number, sy: number, sz: number, x: number, y: number, z: number, kol: Color3, rot: CFrame?, mat: Enum.Material?, t: number?): Part
	return czesc(p, n, Vector3.new(sx, sy, sz), CFrame.new(x, y, z) * (rot or CFrame.new()), kol, nil, mat, t)
end
local function W(p: Pet, n: string, srednica: number, wys: number, x: number, y: number, z: number, kol: Color3, rot: CFrame?, mat: Enum.Material?, t: number?): Part
	return czesc(p, n, Vector3.new(srednica, wys, srednica), CFrame.new(x, y, z) * (rot or CFrame.new()), kol, "walec", mat, t)
end
local function RZ(st: number): CFrame
	return CFrame.Angles(0, 0, math.rad(st))
end
local function RX(st: number): CFrame
	return CFrame.Angles(math.rad(st), 0, 0)
end
-- duże oko z arkuszy: białko, brązowa tęczówka, źrenica, dwa błyski
local function oko(p: Pet, x: number, y: number, z: number, r: number, teczowka: Color3)
	K(p, "Oko", r * 2, r * 2.15, r * 0.9, x, y, z, BIALY)
	K(p, "Tęczówka", r * 1.45, r * 1.6, r * 0.6, x, y - r * 0.05, z + r * 0.28, teczowka)
	K(p, "Źrenica", r * 0.8, r * 0.95, r * 0.4, x, y - r * 0.05, z + r * 0.46, C(40, 24, 22))
	K(p, "Błysk", r * 0.5, r * 0.5, r * 0.25, x - r * 0.3, y + r * 0.38, z + r * 0.6, BIALY)
	K(p, "Błysk mały", r * 0.25, r * 0.25, r * 0.2, x + r * 0.32, y - r * 0.35, z + r * 0.6, BIALY)
end
local function swiatlo(c: Part, kol: Color3, zasieg: number, moc: number)
	local l = Instance.new("PointLight")
	l.Color, l.Range, l.Brightness = kol, zasieg, moc
	l.Parent = c
end
local function iskry(c: Part, kol: Color3, ile: number)
	local e = Instance.new("ParticleEmitter")
	e.Rate, e.Lifetime, e.Speed = ile, NumberRange.new(0.9, 1.5), NumberRange.new(0.6, 1.6)
	e.SpreadAngle = Vector2.new(180, 180)
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(1, 0) })
	e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.1), NumberSequenceKeypoint.new(1, 1) })
	e.Color, e.LightEmission = ColorSequence.new(kol), 1
	e.Parent = c
end
local function gwiazdka(p: Pet, x: number, y: number, z: number, r: number)
	B(p, "Iskra", r, r * 0.3, 0.1, x, y, z, C(255, 214, 90), nil, NEON).CastShadow = false
	B(p, "Iskra", r * 0.3, r, 0.1, x, y, z, C(255, 214, 90), nil, NEON).CastShadow = false
end

local RZADKOSC = {
	pospolity = { C(170, 176, 190), "COMMON" }, zwykly = { C(110, 196, 110), "UNCOMMON" }, rzadki = { C(86, 150, 240), "RARE" },
	epicki = { C(176, 110, 240), "EPIC" }, legendarny = { C(255, 200, 70), "LEGENDARY" },
}
local function nowy(nazwa: string, rzadkosc: string, x: number, unoszenie: number): Pet
	local o = CFrame.new(X0 + x, Y0, Z0)
	local r = RZADKOSC[rzadkosc]
	local post = Instance.new("Part")
	post.Name, post.Shape = "Postument " .. nazwa, Enum.PartType.Cylinder
	post.Size, post.CFrame = Vector3.new(0.9, 8, 8), o * CFrame.new(0, 0.45, 0) * CFrame.Angles(0, 0, math.pi / 2)
	post.Color, post.Material, post.Anchored = r[1] :: Color3, Enum.Material.SmoothPlastic, true
	post.Parent = kont
	local blat = post:Clone()
	blat.Name, blat.Size, blat.CFrame = "Blat", Vector3.new(0.25, 7.1, 7.1), o * CFrame.new(0, 0.95, 0) * CFrame.Angles(0, 0, math.pi / 2)
	blat.Color = (r[1] :: Color3):Lerp(BIALY, 0.45)
	blat.Parent = kont
	local bb = Instance.new("BillboardGui")
	bb.Size, bb.StudsOffsetWorldSpace, bb.LightInfluence = UDim2.fromScale(9, 2.4), Vector3.new(0, -2, 4.4), 0
	bb.Adornee = blat
	for i, t in ipairs({ nazwa, r[2] :: string }) do
		local l = Instance.new("TextLabel")
		l.BackgroundTransparency, l.TextScaled = 1, true
		l.FontFace = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
		l.Size, l.Position = UDim2.fromScale(1, if i == 1 then 0.58 else 0.4), UDim2.fromScale(0, if i == 1 then 0 else 0.6)
		l.Text, l.TextColor3 = t, if i == 1 then BIALY else r[1] :: Color3
		local s = Instance.new("UIStroke")
		s.Thickness, s.Color = 2.5, C(46, 32, 34)
		s.Parent = l
		l.Parent = bb
	end
	bb.Parent = blat
	local m = Instance.new("Model")
	m.Name = nazwa
	m:SetAttribute("Unoszenie", unoszenie)
	m.Parent = pety
	return { m = m, o = o * CFrame.new(0, 1.08 + unoszenie, 0) }
end
local function gotowy(p: Pet)
	p.m.WorldPivot = p.o
	task.wait()
end

------------------------------------------------------------ 1. Cattail (pałkuś) — pospolity
do
	local p = nowy("Cattail", "pospolity", -26, 0)
	local BRAZ, BRAZ_J = C(178, 104, 64), C(226, 160, 116)
	local JASNY, CIEMNY = C(196, 214, 120), C(120, 176, 84)
	-- nogi w szerokim rozkroku ze stopami na zewnątrz
	for _, s in ipairs({ -1, 1 }) do
		B(p, "Udo", 0.6, 1.5, 0.6, s * 0.75, 1.15, 0, JASNY, RZ(s * 32))
		B(p, "Łydka", 0.55, 0.9, 0.55, s * 1.25, 0.5, 0, JASNY, RZ(s * 8))
		B(p, "Stopa", 1.2, 0.4, 0.7, s * 1.75, 0.2, 0.1, JASNY, RZ(s * -8))
		-- ręce: ramię w bok, przedramię w górę, pięść i biceps
		B(p, "Ramię", 1.7, 0.7, 0.7, s * 1.45, 2.75, 0, CIEMNY, RZ(s * 14))
		K(p, "Biceps", 1.0, 0.8, 0.8, s * 1.55, 3.2, 0, CIEMNY)
		B(p, "Przedramię", 0.7, 1.5, 0.7, s * 2.35, 3.6, 0, CIEMNY, RZ(s * -6))
		K(p, "Pięść", 1.0, 1.0, 0.9, s * 2.4, 4.5, 0, CIEMNY)
		-- twarz
		oko(p, s * 0.62, 5.0, 1.12, 0.36, C(120, 70, 46))
		B(p, "Brew", 0.9, 0.2, 0.2, s * 0.62, 5.5, 1.22, C(92, 50, 34), RZ(s * -22))
		K(p, "Policzek", 0.5, 0.32, 0.2, s * 0.98, 4.5, 1.2, C(255, 150, 150))
	end
	K(p, "Tułów", 1.25, 2.1, 1.1, 0, 2.2, 0, JASNY)
	K(p, "Biodra", 1.2, 0.9, 1.0, 0, 1.6, 0, JASNY)
	-- głowa-pałka: walec z kulistymi końcami
	W(p, "Głowa", 2.8, 2.6, 0, 5.3, 0, BRAZ)
	K(p, "Głowa góra", 2.8, 2.2, 2.8, 0, 6.6, 0, BRAZ)
	K(p, "Głowa dół", 2.8, 2.0, 2.8, 0, 4.0, 0, BRAZ)
	K(p, "Połysk", 0.55, 1.5, 0.3, -0.8, 6.3, 1.12, BRAZ_J)
	K(p, "Połysk mały", 0.4, 0.5, 0.25, -0.95, 5.3, 1.25, BRAZ_J)
	B(p, "Uśmieszek", 0.6, 0.12, 0.12, 0.05, 4.35, 1.34, C(92, 50, 34), RZ(10))
	-- listki i ważka na czubku
	B(p, "Łodyżka", 0.16, 0.6, 0.16, 0, 7.85, 0, C(110, 160, 70))
	B(p, "Listek", 0.5, 1.1, 0.16, -0.32, 8.25, 0, C(110, 170, 72), RZ(28))
	B(p, "Listek", 0.5, 1.0, 0.16, 0.34, 8.2, 0, C(96, 156, 64), RZ(-30))
	B(p, "Ważka tułów", 0.9, 0.16, 0.16, 0.1, 8.95, 0, C(70, 130, 190), RZ(8))
	K(p, "Ważka głowa", 0.26, 0.26, 0.26, -0.4, 8.9, 0, C(70, 130, 190))
	for _, s in ipairs({ -1, 1 }) do
		K(p, "Ważka skrzydło", 0.3, 0.6, 0.06, 0.0 + s * 0.02, 9.25, s * 0.12, C(206, 240, 250), RZ(s * 30 + 10), nil, 0.3)
		K(p, "Ważka skrzydło", 0.26, 0.5, 0.06, 0.25, 9.2, s * 0.12, C(206, 240, 250), RZ(-35), nil, 0.3)
	end
	gotowy(p)
end

------------------------------------------------------------ 2. Lily Turtle (nenufarek) — niepospolity
do
	local p = nowy("Lily Turtle", "zwykly", -13, 0)
	local MIETA, MIETA_C, BRZUCH, SKORUPA, LISC = C(140, 216, 178), C(110, 190, 150), C(196, 228, 170), C(84, 150, 88), C(64, 150, 70)
	for _, s in ipairs({ -1, 1 }) do
		K(p, "Nóżka", 1.0, 1.2, 1.1, s * 0.75, 0.6, 0.1, MIETA)
		K(p, "Rączka", 0.85, 1.4, 0.85, s * 1.45, 2.0, 0.3, MIETA, RZ(s * 18))
		-- senne oczy: duże, z opuszczoną powieką
		oko(p, s * 0.95, 4.75, 1.72, 0.6, C(96, 56, 40))
		K(p, "Powieka", 1.35, 0.75, 0.75, s * 0.95, 5.25, 1.62, MIETA, RZ(s * 6))
		K(p, "Rumieniec", 0.6, 0.3, 0.2, s * 1.55, 4.0, 1.5, C(170, 226, 196))
	end
	K(p, "Tułów", 2.5, 2.5, 2.1, 0, 1.85, 0, MIETA)
	K(p, "Plastron", 1.9, 2.0, 0.9, 0, 1.75, 0.72, BRZUCH)
	B(p, "Plastron linia", 1.5, 0.08, 0.1, 0, 1.95, 1.17, MIETA_C)
	B(p, "Plastron linia", 1.3, 0.08, 0.1, 0, 1.4, 1.12, MIETA_C)
	K(p, "Skorupa", 2.8, 2.6, 1.7, 0, 1.9, -0.75, SKORUPA)
	for _, k in ipairs({ { 0, 2.1 }, { -0.7, 1.4 }, { 0.7, 1.4 }, { 0, 0.95 } }) do
		K(p, "Skorupa łuska", 0.9, 0.8, 0.3, k[1], k[2], -1.55, C(70, 130, 76))
	end
	B(p, "Ogonek", 0.4, 0.5, 0.6, 0, 0.7, -1.1, MIETA, RX(-30))
	-- głowa
	K(p, "Głowa", 4.4, 4.0, 4.0, 0, 4.4, 0.1, MIETA)
	K(p, "Połysk głowy", 0.9, 0.5, 0.3, -1.3, 5.6, 1.5, C(200, 240, 220))
	B(p, "Nozdrze", 0.1, 0.14, 0.1, -0.13, 4.25, 2.08, MIETA_C)
	B(p, "Nozdrze", 0.1, 0.14, 0.1, 0.13, 4.25, 2.08, MIETA_C)
	K(p, "Kropla", 0.26, 0.42, 0.26, 0.16, 3.9, 2.12, C(120, 200, 240))
	B(p, "Uśmiech", 1.5, 0.12, 0.12, 0, 3.55, 1.92, TUSZ)
	B(p, "Uśmiech kącik", 0.4, 0.12, 0.12, -0.9, 3.66, 1.82, TUSZ, RZ(-35))
	B(p, "Uśmiech kącik", 0.4, 0.12, 0.12, 0.9, 3.66, 1.82, TUSZ, RZ(35))
	B(p, "Ząb", 0.32, 0.34, 0.14, 0.3, 3.34, 1.94, BIALY)
	-- trzcina w łapce (po lewej dla patrzącego)
	B(p, "Trzcina", 0.12, 2.6, 0.12, -1.75, 2.5, 0.75, C(150, 110, 60), RZ(12))
	K(p, "Trzcina pałka", 0.36, 0.9, 0.36, -1.98, 3.6, 0.75, C(120, 72, 44), RZ(12))
	-- liść lilii jak za duży, przekrzywiony kapelusz, na nim lotos
	local kap = CFrame.new(0.15, 6.3, 0.2) * RZ(-7) * RX(16)
	czesc(p, "Liść lilii", Vector3.new(6.0, 0.7, 6.0), kap, LISC, "walec")
	czesc(p, "Liść środek", Vector3.new(5.2, 0.74, 5.2), kap * CFrame.new(0, 0.03, 0), C(84, 170, 84), "walec")
	czesc(p, "Liść wcięcie", Vector3.new(1.3, 0.6, 1.5), kap * CFrame.new(1.5, 0.02, 2.5) * CFrame.Angles(0, math.rad(35), 0), MIETA)
	for i = 0, 6 do
		local a = i * 2 * math.pi / 7
		czesc(p, "Płatek", Vector3.new(0.7, 1.3, 0.3), kap * CFrame.new(math.sin(a) * 0.62, 1.05, math.cos(a) * 0.62) * CFrame.Angles(0, a, 0) * RX(34), C(250, 150, 190))
	end
	for i = 0, 4 do
		local a = i * 2 * math.pi / 5 + 0.4
		czesc(p, "Płatek środkowy", Vector3.new(0.5, 1.1, 0.28), kap * CFrame.new(math.sin(a) * 0.3, 1.3, math.cos(a) * 0.3) * CFrame.Angles(0, a, 0) * RX(14), C(255, 196, 216))
	end
	local srodek = czesc(p, "Lotos środek", Vector3.new(0.6, 0.6, 0.6), kap * CFrame.new(0, 1.5, 0), C(255, 226, 110), "kula")
	swiatlo(srodek, C(255, 226, 150), 8, 1)
	gotowy(p)
end

------------------------------------------------------------ 3. Dragonfly (ważeczka) — rzadki
do
	local p = nowy("Dragonfly", "rzadki", 0, 2.6)
	local MORSKI, MORSKI_C, OKO, NIEB, ZOLTY, SKORA_G = C(50, 132, 130), C(34, 100, 102), C(40, 184, 176), C(56, 84, 204), C(250, 206, 90), C(132, 86, 56)
	-- skrzydła w płaszczyźnie do patrzącego (za plecami)
	for _, s in ipairs({ -1, 1 }) do
		K(p, "Skrzydło górne", 4.3, 1.9, 0.14, s * 2.9, 3.2, -0.6, C(196, 240, 226), RZ(s * 20), nil, 0.15)
		B(p, "Żyłka", 3.6, 0.09, 0.06, s * 2.8, 3.18, -0.5, MORSKI, RZ(s * 20))
		B(p, "Żyłka", 1.6, 0.08, 0.06, s * 3.3, 3.7, -0.5, MORSKI, RZ(s * 38))
		K(p, "Skrzydło dolne", 3.3, 1.4, 0.14, s * 2.4, 1.6, -0.6, C(196, 240, 226), RZ(s * -24), nil, 0.2)
		B(p, "Żyłka", 2.8, 0.08, 0.06, s * 2.35, 1.62, -0.5, MORSKI, RZ(s * -24))
		-- kuliste oczy owada na górnych rogach głowy
		K(p, "Oko", 2.1, 2.1, 2.0, s * 1.2, 5.85, 0.95, OKO)
		K(p, "Błysk oka", 0.5, 0.55, 0.2, s * 1.2 - 0.38, 6.3, 1.86, BIALY)
		K(p, "Błysk oka mały", 0.24, 0.24, 0.15, s * 1.2 + 0.35, 5.5, 1.9, C(190, 250, 240))
		-- gogle na czole
		W(p, "Gogle oprawka", 1.25, 0.4, s * 0.72, 7.05, 0.35, SKORA_G, RX(62))
		W(p, "Gogle szkło", 0.95, 0.44, s * 0.72, 7.07, 0.39, C(190, 226, 236), RX(62))
		-- nóżki
		K(p, "Nóżka", 0.7, 1.0, 0.7, s * 0.5, 0.75, 0.2, NIEB, RZ(s * 12))
	end
	-- kanciasta głowa z niższą szczęką
	B(p, "Głowa", 3.5, 2.5, 3.0, 0, 5.35, 0, MORSKI)
	B(p, "Szczęka", 3.1, 1.0, 2.7, 0, 3.95, 0, MORSKI)
	B(p, "Linia szczęki", 3.3, 0.1, 2.86, 0, 4.42, 0.01, MORSKI_C)
	B(p, "Pasek gogli", 3.6, 0.36, 3.1, 0, 6.72, -0.05, SKORA_G)
	B(p, "Mostek gogli", 0.5, 0.25, 0.3, 0, 7.02, 0.42, SKORA_G)
	B(p, "Uśmiech", 1.7, 0.1, 0.1, 0, 3.95, 1.38, C(30, 70, 70), RZ(2))
	B(p, "Uśmiech kącik", 0.4, 0.1, 0.1, 0.95, 4.06, 1.36, C(30, 70, 70), RZ(32))
	for _, x in ipairs({ -0.5, 0, 0.5 }) do
		czesc(p, "Ząbek", Vector3.new(0.1, 0.26, 0.22), CFrame.new(x, 3.8, 1.38) * CFrame.Angles(0, math.rad(90), math.rad(180)), BIALY).Name = "Ząbek"
	end
	-- szal pilota
	B(p, "Szal", 2.0, 0.55, 1.8, 0, 3.25, 0, BIALY)
	B(p, "Szal koniec", 1.6, 0.45, 0.14, 1.5, 3.3, 0.35, BIALY, RZ(12))
	B(p, "Szal koniec", 1.2, 0.4, 0.14, 1.6, 2.95, 0.3, BIALY, RZ(-14))
	-- tułów z żółtym brzuszkiem i skrzyżowanymi rękami
	K(p, "Tułów", 2.5, 2.9, 2.0, 0, 1.95, 0, NIEB)
	K(p, "Brzuszek", 1.6, 2.0, 0.8, 0, 1.55, 0.75, ZOLTY)
	B(p, "Brzuszek linia", 1.2, 0.07, 0.1, 0, 1.6, 1.15, C(214, 160, 60))
	B(p, "Brzuszek linia", 1.0, 0.07, 0.1, 0, 1.1, 1.08, C(214, 160, 60))
	B(p, "Ręka", 2.1, 0.6, 0.6, -0.15, 2.55, 1.0, NIEB, RZ(-16))
	B(p, "Ręka", 2.1, 0.6, 0.6, 0.15, 2.55, 1.12, C(64, 96, 216), RZ(16))
	K(p, "Bark", 0.9, 1.0, 0.9, -1.2, 2.8, 0.35, NIEB)
	K(p, "Bark", 0.9, 1.0, 0.9, 1.2, 2.8, 0.35, NIEB)
	-- ogon w kształcie litery J z lampką na końcu
	local J = { { 0, 0.5, 1.0 }, { 0, -0.3, 0.95 }, { -0.15, -1.05, 0.9 }, { -0.55, -1.7, 0.85 }, { -1.2, -2.05, 0.8 }, { -1.9, -1.95, 0.72 }, { -2.4, -1.5, 0.64 } }
	for i, q in ipairs(J) do
		K(p, "Ogon", q[3], q[3], q[3], q[1], q[2], -0.1, if i % 2 == 0 then MORSKI_C else MORSKI)
	end
	local lampka = K(p, "Lampka ogona", 1.3, 1.3, 1.3, -2.6, -0.75, -0.1, C(140, 246, 196), nil, nil, 0.1)
	swiatlo(lampka, C(120, 255, 214), 12, 1.6)
	gotowy(p)
end

------------------------------------------------------------ 4. Wisp (ognik) — epicki: płomyk w za dużej latarni
do
	local p = nowy("Wisp", "epicki", 13, 2.2)
	local MIETA, TURKUS, RDZA, RDZA_J = C(126, 236, 170), C(58, 150, 124), C(92, 54, 40), C(124, 74, 50)
	-- płomyk-duszek
	local rdzen = K(p, "Płomyk", 3.0, 3.6, 3.0, 0, 3.25, 0, MIETA)
	K(p, "Płaszcz", 3.35, 4.0, 3.35, 0, 3.3, 0, TURKUS, nil, SZKLO, 0.6)
	K(p, "Połysk płomyka", 0.5, 1.1, 0.3, -0.95, 4.0, 1.3, C(210, 255, 232))
	K(p, "Czubek płomienia", 1.1, 2.2, 1.1, 0.05, 5.5, 0, MIETA, RZ(-8))
	K(p, "Czubek mały", 0.6, 1.2, 0.6, 0.2, 6.6, 0, TURKUS, RZ(-18))
	for _, s in ipairs({ -1, 1 }) do
		K(p, "Oko", 0.62, 0.95, 0.3, s * 0.62, 3.4, 1.4, C(30, 46, 50))
		K(p, "Błysk", 0.24, 0.26, 0.15, s * 0.6 - 0.1, 3.6, 1.52, BIALY)
	end
	K(p, "Buzia", 0.5, 0.36, 0.2, 0, 2.7, 1.46, C(30, 46, 50))
	K(p, "Języczek", 0.26, 0.16, 0.12, 0, 2.6, 1.54, C(255, 150, 150))
	-- ogon płomienia pod latarnią, zwinięty w ślimaka
	local OG = { { 0, 0.55, 1.7 }, { 0.1, -0.25, 1.45 }, { 0.05, -1.0, 1.2 }, { -0.25, -1.65, 1.0 }, { -0.8, -2.05, 0.85 }, { -1.4, -1.95, 0.7 }, { -1.65, -1.45, 0.58 }, { -1.3, -1.1, 0.45 } }
	for i, q in ipairs(OG) do
		K(p, "Ogon płomienia", q[3], q[3], q[3], q[1], q[2], 0, if i % 2 == 0 then TURKUS else C(96, 206, 160))
	end
	-- za duża zardzewiała latarnia: podstawa, cztery pręty, daszek, ucho
	W(p, "Podstawa", 4.6, 0.5, 0, 1.2, 0, RDZA)
	W(p, "Podstawa góra", 3.8, 0.4, 0, 1.6, 0, RDZA_J)
	W(p, "Daszek", 4.0, 0.45, 0, 5.2, 0, RDZA)
	W(p, "Daszek stożek", 2.6, 0.6, 0, 5.7, 0, RDZA_J)
	W(p, "Daszek czubek", 1.3, 0.4, 0, 6.1, 0, RDZA)
	for _, k in ipairs({ { -1, 1 }, { 1, 1 }, { -1, -1 }, { 1, -1 } }) do
		B(p, "Pręt", 0.3, 3.5, 0.3, k[1] * 1.72, 3.4, k[2] * 1.72, RDZA, RZ(k[1] * -3))
		K(p, "Plama rdzy", 0.4, 0.7, 0.34, k[1] * 1.72, 3.0 + k[2] * 0.6, k[2] * 1.72, C(170, 104, 60))
	end
	for i = 0, 8 do -- ucho latarni: łuk z klocków
		local a = math.rad(i * 22.5)
		B(p, "Ucho", 0.42, 0.66, 0.42, math.cos(a) * 1.5, 6.3 + math.sin(a) * 1.5, 0, RDZA, RZ(i * 22.5 - 90))
	end
	-- rączki-płomyki, kciuk w górę, płomyki dookoła, złote iskierki
	K(p, "Rączka", 0.8, 0.95, 0.7, -2.75, 2.6, 0.4, MIETA)
	K(p, "Rączka płomyk", 0.4, 0.6, 0.4, -2.75, 3.25, 0.4, MIETA)
	K(p, "Pięść", 0.85, 0.8, 0.7, 2.75, 2.6, 0.4, MIETA)
	B(p, "Kciuk", 0.32, 0.7, 0.32, 2.6, 3.25, 0.4, MIETA, RZ(8))
	for _, q in ipairs({ { -3.2, 4.3 }, { 3.1, 4.6 }, { 3.3, 1.6 } }) do
		K(p, "Płomyczek", 0.6, 0.75, 0.5, q[1], q[2], 0.2, MIETA)
		K(p, "Płomyczek czubek", 0.3, 0.5, 0.3, q[1] + 0.05, q[2] + 0.5, 0.2, MIETA)
	end
	gwiazdka(p, 3.2, 3.5, 0.6, 0.5)
	gwiazdka(p, -3.3, 1.9, 0.6, 0.4)
	swiatlo(rdzen, C(120, 255, 190), 14, 1.2)
	iskry(rdzen, C(150, 255, 210), 8)
	gotowy(p)
end

------------------------------------------------------------ 5. Pearl Otter (perłowa wydra) — legendarny
do
	local p = nowy("Pearl Otter", "legendarny", 26, 0)
	local FUTRO, FUTRO_C, KREM, ZLOTO, NIEB = C(158, 100, 76), C(124, 74, 56), C(240, 212, 166), C(250, 190, 70), C(64, 84, 190)
	-- peleryna (za krótka) i ogon w bok
	B(p, "Peleryna", 3.2, 2.5, 0.22, 0, 3.6, -1.45, NIEB, RX(-6))
	B(p, "Peleryna bok", 0.6, 1.9, 0.22, -1.85, 3.0, -0.75, NIEB, CFrame.Angles(0, math.rad(-40), math.rad(8)))
	B(p, "Peleryna bok", 0.6, 1.9, 0.22, 1.85, 3.0, -0.75, NIEB, CFrame.Angles(0, math.rad(40), math.rad(-8)))
	K(p, "Ogon", 1.5, 1.2, 2.0, -1.5, 1.1, -0.9, FUTRO, CFrame.Angles(0, math.rad(55), math.rad(-12)))
	K(p, "Ogon środek", 1.2, 1.0, 1.9, -2.7, 1.45, -0.55, FUTRO, CFrame.Angles(0, math.rad(75), math.rad(-22)))
	K(p, "Ogon koniec", 0.8, 0.7, 1.4, -3.75, 2.0, -0.4, FUTRO, CFrame.Angles(0, math.rad(80), math.rad(-34)))
	-- nogi i stopy
	for _, s in ipairs({ -1, 1 }) do
		K(p, "Noga", 1.2, 1.4, 1.3, s * 0.85, 0.75, 0.05, FUTRO)
		K(p, "Stopa", 1.25, 0.5, 1.5, s * 0.9, 0.25, 0.45, FUTRO)
		for i = -1, 1 do
			B(p, "Palec", 0.06, 0.26, 0.1, s * 0.9 + i * 0.3, 0.2, 1.17, FUTRO_C)
		end
	end
	K(p, "Tułów", 3.4, 4.0, 2.8, 0, 2.7, 0, FUTRO)
	K(p, "Brzuch", 2.6, 3.1, 1.1, 0, 2.35, 1.0, KREM)
	-- głowa z kremowym pyskiem
	K(p, "Głowa", 4.3, 3.7, 3.7, 0, 5.85, 0.1, FUTRO)
	K(p, "Połysk głowy", 0.9, 0.45, 0.3, -1.2, 7.05, 1.2, C(206, 150, 124))
	K(p, "Pysk", 3.4, 1.9, 1.5, 0, 5.2, 1.25, KREM)
	K(p, "Nos", 0.95, 0.6, 0.5, 0, 5.75, 2.0, C(74, 44, 40))
	K(p, "Nos połysk", 0.26, 0.16, 0.12, -0.18, 5.9, 2.22, C(200, 170, 160))
	B(p, "Pyszczek", 0.1, 0.36, 0.1, 0, 5.3, 2.02, TUSZ)
	B(p, "Uśmiech", 0.55, 0.1, 0.1, -0.3, 5.08, 1.98, TUSZ, RZ(-28))
	B(p, "Uśmiech", 0.55, 0.1, 0.1, 0.3, 5.08, 1.98, TUSZ, RZ(28))
	for _, s in ipairs({ -1, 1 }) do
		-- zamknięte, zadowolone oczy: łuk z dwóch kresek
		B(p, "Oko łuk", 0.5, 0.13, 0.12, s * 1.05 - 0.2, 6.35, 1.78, TUSZ, RZ(32))
		B(p, "Oko łuk", 0.5, 0.13, 0.12, s * 1.05 + 0.2, 6.35, 1.78, TUSZ, RZ(-32))
		K(p, "Ucho", 1.0, 1.0, 0.55, s * 1.75, 7.25, 0, FUTRO)
		K(p, "Ucho środek", 0.55, 0.55, 0.3, s * 1.75, 7.25, 0.2, FUTRO_C)
		for i = -1, 1 do
			B(p, "Wąs", 1.3, 0.06, 0.06, s * 2.2, 5.25 + i * 0.28, 1.4, TUSZ, CFrame.Angles(0, math.rad(s * -18), math.rad(s * i * 12)))
		end
		-- łapki obejmujące perłę
		K(p, "Ramię", 1.1, 2.1, 1.1, s * 1.55, 3.55, 1.0, FUTRO, CFrame.Angles(math.rad(-38), 0, math.rad(s * 30)))
		K(p, "Dłoń", 1.0, 1.0, 0.8, s * 0.95, 3.75, 2.25, FUTRO)
		-- naszyjnik z muszelek po bokach
		K(p, "Muszelka naszyjnika", 0.5, 0.42, 0.3, s * 1.35, 4.55, 1.5, C(240, 226, 220))
		K(p, "Muszelka naszyjnika", 0.42, 0.36, 0.3, s * 1.75, 4.5, 1.15, C(226, 206, 206))
	end
	-- perła
	local perla = K(p, "Perła", 2.3, 2.3, 2.3, 0, 4.1, 2.05, C(255, 214, 226))
	K(p, "Perła poświata", 2.7, 2.7, 2.7, 0, 4.1, 2.05, C(255, 236, 200), nil, SZKLO, 0.8)
	K(p, "Perła połysk", 0.7, 0.55, 0.3, -0.5, 4.65, 3.02, BIALY)
	swiatlo(perla, C(255, 222, 236), 10, 0.8)
	iskry(perla, C(255, 230, 150), 6)
	gwiazdka(p, -1.9, 4.6, 2.6, 0.6)
	gwiazdka(p, 1.8, 3.3, 2.6, 0.5)
	gwiazdka(p, 1.7, 5.0, 2.4, 0.35)
	-- korona: złota obręcz, trzy muszle, turkusowy klejnot
	W(p, "Korona", 2.2, 0.42, 0, 7.75, 0.1, ZLOTO)
	for i, x in ipairs({ -0.8, 0, 0.8 }) do
		local wys = if i == 2 then 1.15 else 0.9
		K(p, "Muszla", 0.95, wys, 0.4, x, 8.05 + wys / 2 - 0.1, 0.35, C(246, 226, 214), RZ(x * -18))
		for k = -1, 1 do
			B(p, "Muszla żeberko", 0.05, wys * 0.7, 0.06, x + k * 0.22, 8.1 + wys / 2 - 0.1, 0.56, C(206, 170, 160), RZ(x * -18 + k * -14))
		end
	end
	K(p, "Klejnot", 0.5, 0.58, 0.3, 0, 7.78, 1.18, C(60, 200, 190), nil, NEON)
	gotowy(p)
end

-- lekkie kołysanie w miejscu (skrypt w kontenerze; działa w Play)
local RUCH = [[
local RunService = game:GetService("RunService")
local pety = script.Parent:WaitForChild("Pety")
local lista = {}
for i, m in ipairs(pety:GetChildren()) do
	if m:IsA("Model") then
		table.insert(lista, { m = m, cf = m:GetPivot(), faza = i * 1.3, lot = (m:GetAttribute("Unoszenie") or 0) > 0 })
	end
end
local t = 0
RunService.Heartbeat:Connect(function(dt)
	t += dt
	for _, p in ipairs(lista) do
		local wys = if p.lot then 0.35 * math.sin(t * 2 + p.faza) else 0.12 * math.abs(math.sin(t * 2.4 + p.faza))
		p.m:PivotTo(p.cf * CFrame.new(0, wys, 0) * CFrame.Angles(0, math.rad(8) * math.sin(t * 1.1 + p.faza), math.rad(3) * math.sin(t * 2 + p.faza)))
	end
end)
]]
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
