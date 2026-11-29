-- Poglądowe, poprawione pety z jajka Bagna (Paweł 29.11: „poprawić modele petów, żeby wyglądały bardziej epicko
-- i w naszym poly-kreskówkowym stylu… zrób poglądowo pety z jajka bagna”). To NIE są modele z gry: pety w grze buduje
-- pakiet Karola swiat/pety_proba (bez zmian). Tu stoi pięć nowych wersji na postumentach w kolorach rzadkości,
-- w kontenerze Workspace/PetyBagnaPodglad (atrybut Wygenerowane), tuż na południe od podglądu miasteczka.
--   Uruchomienie: python tools/studio_mcp.py luau tools/studio/pety_bagna_podglad.luau   (ponowne = odbudowa)
-- Zasady wyglądu: duża głowa i duże oczy z błyskiem, 2–3 czyste kolory na peta, jeden mocny znak rozpoznawczy,
-- poświata i iskry rosną z rzadkością (epicki i legendarny świecą), ciemny kontur, lekkie kołysanie w miejscu.
-- Skala poglądowa: ok. 1,6 × większe niż pet idący za graczem.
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
local rec = CHS:TryBeginRecording("Podgląd petów Bagna")
if stary then
	stary:Destroy()
end
local kont = Instance.new("Folder")
kont.Name = NAZWA
kont:SetAttribute("Wygenerowane", true)
kont:SetAttribute("Autor", "Paweł (Claude Code), 2026-11-29")
kont:SetAttribute("Opis", "Poglądowe poprawione pety jajka Bagna; nie są częścią gry")
kont.Parent = workspace

local function C(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end
local TUSZ = C(46, 32, 34)
local pety = Instance.new("Model")
pety.Name = "Pety"
local kontur = Instance.new("Highlight")
kontur.Name = "Kontur"
kontur.FillTransparency, kontur.OutlineTransparency, kontur.OutlineColor = 1, 0.05, TUSZ
kontur.DepthMode = Enum.HighlightDepthMode.Occluded
kontur.Parent = pety
pety.Parent = kont

type Pet = { m: Model, o: CFrame }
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
	elseif ksztalt == "walec" then
		c.Shape = Enum.PartType.Cylinder
		c.Size = Vector3.new(s.Y, s.X, s.Z)
		c.CFrame = p.o * cf * CFrame.Angles(0, 0, math.pi / 2)
	else
		c.CFrame = p.o * cf
	end
	c.Parent = p.m
	return c
end
local function K(p: Pet, n: string, sx: number, sy: number, sz: number, x: number, y: number, z: number, kol: Color3, mat: Enum.Material?, t: number?, rot: CFrame?): Part
	return czesc(p, n, Vector3.new(sx, sy, sz), CFrame.new(x, y, z) * (rot or CFrame.new()), kol, "kula", mat, t)
end
local function B(p: Pet, n: string, sx: number, sy: number, sz: number, x: number, y: number, z: number, kol: Color3, rot: CFrame?, mat: Enum.Material?, t: number?): Part
	return czesc(p, n, Vector3.new(sx, sy, sz), CFrame.new(x, y, z) * (rot or CFrame.new()), kol, nil, mat, t)
end
local function W(p: Pet, n: string, srednica: number, wys: number, x: number, y: number, z: number, kol: Color3, mat: Enum.Material?): Part
	return czesc(p, n, Vector3.new(srednica, wys, srednica), CFrame.new(x, y, z), kol, "walec", mat)
end
local function oko(p: Pet, x: number, y: number, z: number, r: number)
	K(p, "Oko", r * 2, r * 2.2, r * 1.2, x, y, z, Color3.new(1, 1, 1))
	K(p, "Źrenica", r * 1.25, r * 1.5, r * 0.8, x * 0.94, y - r * 0.08, z + r * 0.42, C(34, 26, 40))
	K(p, "Błysk", r * 0.5, r * 0.5, r * 0.3, x * 0.94 - r * 0.25, y + r * 0.42, z + r * 0.72, Color3.new(1, 1, 1), Enum.Material.Neon)
end
local function policzki(p: Pet, x: number, y: number, z: number, r: number)
	for _, s in ipairs({ -1, 1 }) do
		K(p, "Policzek", r, r * 0.7, r * 0.4, s * x, y, z, C(255, 150, 160))
	end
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

local RZADKOSC = {
	pospolity = { C(170, 176, 190), "COMMON" }, zwykly = { C(110, 196, 110), "UNCOMMON" }, rzadki = { C(86, 150, 240), "RARE" },
	epicki = { C(176, 110, 240), "EPIC" }, legendarny = { C(255, 200, 70), "LEGENDARY" },
}
local function nowy(nazwa: string, rzadkosc: string, x: number, unoszenie: number): Pet
	local o = CFrame.new(X0 + x, Y0, Z0)
	local r = RZADKOSC[rzadkosc]
	-- postument w kolorze rzadkości z podpisem
	local post = Instance.new("Part")
	post.Name, post.Shape = "Postument " .. nazwa, Enum.PartType.Cylinder
	post.Size, post.CFrame = Vector3.new(0.9, 7, 7), o * CFrame.new(0, 0.45, 0) * CFrame.Angles(0, 0, math.pi / 2)
	post.Color, post.Material, post.Anchored = r[1] :: Color3, Enum.Material.SmoothPlastic, true
	post.Parent = kont
	local blat = post:Clone()
	blat.Name, blat.Size, blat.CFrame = "Blat", Vector3.new(0.25, 6.2, 6.2), o * CFrame.new(0, 0.95, 0) * CFrame.Angles(0, 0, math.pi / 2)
	blat.Color = (r[1] :: Color3):Lerp(Color3.new(1, 1, 1), 0.45)
	blat.Parent = kont
	local bb = Instance.new("BillboardGui")
	bb.Size, bb.StudsOffsetWorldSpace, bb.LightInfluence = UDim2.fromScale(8, 2.2), Vector3.new(0, -1.9, 3.9), 0
	bb.Adornee = blat
	for i, t in ipairs({ nazwa, r[2] :: string }) do
		local l = Instance.new("TextLabel")
		l.BackgroundTransparency, l.TextScaled = 1, true
		l.FontFace = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
		l.Size, l.Position = UDim2.fromScale(1, if i == 1 then 0.58 else 0.4), UDim2.fromScale(0, if i == 1 then 0 else 0.6)
		l.Text, l.TextColor3 = t, if i == 1 then Color3.new(1, 1, 1) else r[1] :: Color3
		local s = Instance.new("UIStroke")
		s.Thickness, s.Color = 2.5, TUSZ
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

------------------------------------------------------------ 1. Cattail — pospolity: pałka wodna z listkami
do
	local p = nowy("Cattail", "pospolity", -20, 0)
	local ZIEL, ZIEL_J, BRAZ = C(96, 168, 84), C(170, 220, 124), C(150, 94, 58)
	for _, s in ipairs({ -1, 1 }) do
		K(p, "Stopa", 1, 0.7, 1.3, s * 0.65, 0.35, 0.25, C(70, 130, 70))
		B(p, "Liść-ręka", 0.3, 2.1, 1, s * 1.35, 2.0, 0, ZIEL, CFrame.Angles(0, 0, s * math.rad(-38)))
		B(p, "Liść-ręka czubek", 0.3, 0.9, 0.7, s * 2.0, 3.0, 0, ZIEL_J, CFrame.Angles(0, 0, s * math.rad(-62)))
	end
	K(p, "Tułów", 2.1, 2.3, 1.9, 0, 1.6, 0, ZIEL)
	K(p, "Brzuszek", 1.3, 1.5, 0.6, 0, 1.5, 0.78, ZIEL_J)
	K(p, "Głowa-pałka", 2.6, 3.3, 2.5, 0, 4.0, 0, BRAZ)
	K(p, "Połysk pałki", 0.7, 1.3, 0.3, -0.7, 4.7, 1.0, C(206, 150, 104))
	K(p, "Czapeczka", 1.3, 0.9, 1.3, 0, 5.55, 0, C(110, 66, 40))
	B(p, "Czubek", 0.26, 1.2, 0.26, 0, 6.3, 0, C(214, 196, 130))
	B(p, "Listek", 0.9, 0.2, 0.5, 0.45, 6.5, 0, ZIEL_J, CFrame.Angles(0, 0, math.rad(25)))
	oko(p, -0.6, 4.1, 1.08, 0.36)
	oko(p, 0.6, 4.1, 1.08, 0.36)
	policzki(p, 1.0, 3.55, 1.02, 0.5)
	K(p, "Uśmiech", 0.6, 0.22, 0.2, 0, 3.4, 1.2, C(70, 40, 30))
	gotowy(p)
end

------------------------------------------------------------ 2. Lily Turtle — niepospolity: żółw z liściem lilii i kwiatem
do
	local p = nowy("Lily Turtle", "zwykly", -10, 0)
	local SKORA, SKORA_J, LISC = C(132, 204, 122), C(190, 236, 160), C(60, 146, 86)
	for _, sx in ipairs({ -1, 1 }) do
		for _, sz in ipairs({ -1, 1 }) do
			K(p, "Łapka", 1.1, 1, 1.2, sx * 1.35, 0.5, sz * 1.0, SKORA)
		end
	end
	K(p, "Tułów", 3.6, 2, 3.3, 0, 1.3, 0, SKORA)
	K(p, "Brzuch", 2.6, 0.8, 2.5, 0, 0.75, 0, SKORA_J)
	W(p, "Skorupa-liść", 4.4, 0.55, 0, 2.3, 0, LISC)
	W(p, "Skorupa środek", 3.5, 0.6, 0, 2.34, 0, C(96, 182, 100))
	B(p, "Wcięcie liścia", 1.1, 0.7, 1.4, 0, 2.3, -1.9, SKORA, CFrame.Angles(0, math.rad(45), 0))
	for i = 0, 5 do -- kwiat lotosu
		local a = i * math.pi / 3
		B(p, "Płatek", 0.55, 1.2, 0.22, math.sin(a) * 0.6, 3.1, math.cos(a) * 0.6, C(255, 150, 196), CFrame.Angles(0, a, 0) * CFrame.Angles(math.rad(32), 0, 0))
		B(p, "Płatek mały", 0.4, 0.9, 0.2, math.sin(a + 0.5) * 0.3, 3.25, math.cos(a + 0.5) * 0.3, C(255, 196, 222), CFrame.Angles(0, a + 0.5, 0) * CFrame.Angles(math.rad(14), 0, 0))
	end
	K(p, "Środek kwiatu", 0.6, 0.6, 0.6, 0, 3.2, 0, C(255, 220, 90), Enum.Material.Neon)
	K(p, "Głowa", 2.2, 2, 2.1, 0, 2.0, 2.1, SKORA)
	oko(p, -0.52, 2.3, 2.95, 0.34)
	oko(p, 0.52, 2.3, 2.95, 0.34)
	policzki(p, 0.85, 1.8, 2.9, 0.45)
	K(p, "Uśmiech", 0.6, 0.2, 0.2, 0, 1.65, 3.1, C(50, 90, 50))
	B(p, "Ogonek", 0.5, 0.4, 0.9, 0, 1.0, -1.9, SKORA, CFrame.Angles(math.rad(20), 0, 0))
	gotowy(p)
end

------------------------------------------------------------ 3. Dragonfly — rzadki: ważka z wielkimi oczami i szklanymi skrzydłami
do
	local p = nowy("Dragonfly", "rzadki", 0, 1.3)
	local TURKUS, NIEB = C(60, 196, 206), C(60, 120, 220)
	K(p, "Tułów", 1.7, 1.6, 1.9, 0, 2.2, 0.1, NIEB)
	K(p, "Brzuszek", 1.1, 0.9, 1.2, 0, 1.75, 0.3, C(255, 220, 110))
	K(p, "Głowa", 2.1, 1.9, 1.9, 0, 2.6, 1.5, TURKUS)
	oko(p, -0.7, 2.8, 2.15, 0.5)
	oko(p, 0.7, 2.8, 2.15, 0.5)
	K(p, "Uśmiech", 0.5, 0.18, 0.2, 0, 2.05, 2.35, C(30, 70, 90))
	for _, s in ipairs({ -1, 1 }) do
		B(p, "Czułek", 0.14, 0.9, 0.14, s * 0.45, 3.7, 1.6, C(30, 70, 110), CFrame.Angles(0, 0, s * math.rad(-20)))
		K(p, "Czułek kulka", 0.3, 0.3, 0.3, s * 0.62, 4.15, 1.6, C(255, 220, 110), Enum.Material.Neon)
		B(p, "Skrzydło przednie", 4, 0.12, 1.4, s * 2.5, 3.0, 0.5, C(206, 246, 255), CFrame.Angles(0, s * math.rad(-12), s * math.rad(20)), nil, 0.4)
		B(p, "Skrzydło tylne", 3.3, 0.12, 1.1, s * 2.1, 2.7, -0.7, C(180, 232, 255), CFrame.Angles(0, s * math.rad(18), s * math.rad(10)), nil, 0.45)
		B(p, "Żyłka", 3.6, 0.14, 0.14, s * 2.4, 3.02, 0.9, TURKUS, CFrame.Angles(0, s * math.rad(-12), s * math.rad(20)))
	end
	local koniec
	for i = 1, 5 do -- odwłok z segmentów
		local r = 1.25 - i * 0.16
		koniec = K(p, "Segment", r, r, 1.1, 0, 2.15 + i * 0.12, -0.6 - i * 0.8, if i % 2 == 0 then TURKUS else NIEB)
	end
	local ogon = K(p, "Świetlik ogona", 0.7, 0.7, 0.7, 0, 2.95, -5.1, C(180, 255, 240), Enum.Material.Neon)
	swiatlo(ogon, C(120, 240, 230), 10, 1.2)
	local _ = koniec
	gotowy(p)
end

------------------------------------------------------------ 4. Wisp — epicki: błędny ognik
do
	local p = nowy("Wisp", "epicki", 10, 1.0)
	local JASNY, ZIEL = C(190, 255, 236), C(96, 230, 200)
	local rdzen = K(p, "Rdzeń", 2.3, 2.6, 2.3, 0, 2.6, 0, JASNY, Enum.Material.Neon)
	K(p, "Płaszcz", 3.3, 3.8, 3.3, 0, 2.7, 0, ZIEL, Enum.Material.Glass, 0.55)
	B(p, "Płomień", 1, 1.6, 1, 0, 4.6, 0, JASNY, CFrame.Angles(0.3, 0.6, math.rad(45)), Enum.Material.Neon)
	B(p, "Płomień mały", 0.7, 1.1, 0.7, -0.9, 4.1, 0.1, ZIEL, CFrame.Angles(0.2, 0.3, math.rad(60)), Enum.Material.Neon, 0.2)
	B(p, "Płomień mały", 0.6, 1, 0.6, 0.95, 4.0, -0.1, ZIEL, CFrame.Angles(0.4, 0.2, math.rad(30)), Enum.Material.Neon, 0.2)
	K(p, "Ogon", 1.6, 1.8, 1.6, 0.2, 0.9, -0.2, ZIEL, Enum.Material.Neon, 0.35)
	K(p, "Ogon koniec", 0.9, 1.1, 0.9, 0.6, -0.1, -0.3, ZIEL, Enum.Material.Neon, 0.5)
	for _, s in ipairs({ -1, 1 }) do
		K(p, "Oko", 0.55, 0.9, 0.3, s * 0.52, 2.8, 1.08, C(24, 60, 70))
		K(p, "Błysk", 0.22, 0.22, 0.15, s * 0.52 - 0.1, 3.05, 1.2, Color3.new(1, 1, 1), Enum.Material.Neon)
		K(p, "Rączka", 0.7, 0.7, 0.7, s * 1.75, 2.3, 0.4, JASNY, Enum.Material.Neon, 0.2)
	end
	K(p, "Uśmiech", 0.5, 0.2, 0.15, 0, 2.25, 1.14, C(24, 60, 70))
	policzki(p, 0.95, 2.4, 1.0, 0.4)
	swiatlo(rdzen, C(120, 255, 220), 16, 2)
	iskry(rdzen, C(150, 255, 220), 10)
	gotowy(p)
end

------------------------------------------------------------ 5. Pearl Otter — legendarny: wydra z perłą i koroną z muszli
do
	local p = nowy("Pearl Otter", "legendarny", 20, 0)
	local FUTRO, KREM, CIEMNE, ZLOTO = C(156, 104, 68), C(246, 222, 180), C(96, 62, 44), C(255, 204, 64)
	for _, s in ipairs({ -1, 1 }) do
		K(p, "Stopa", 1.1, 0.7, 1.5, s * 0.75, 0.35, 0.35, CIEMNE)
		K(p, "Łapka", 0.9, 1.5, 0.9, s * 1.15, 2.3, 0.85, FUTRO, nil, nil, CFrame.Angles(math.rad(-50), 0, s * math.rad(22)))
		K(p, "Ucho", 0.7, 0.7, 0.4, s * 1.1, 5.55, 0, CIEMNE)
		for k = 0, 1 do
			B(p, "Wąs", 1, 0.07, 0.07, s * 1.2, 4.2 - k * 0.25, 1.05, CIEMNE, CFrame.Angles(0, s * math.rad(-14), s * math.rad(8 - k * 16)))
		end
	end
	K(p, "Tułów", 2.8, 3.3, 2.5, 0, 2.0, 0, FUTRO)
	K(p, "Brzuch", 1.9, 2.4, 0.8, 0, 1.9, 0.95, KREM)
	K(p, "Ogon", 1.1, 1, 3, 0, 0.75, -1.9, FUTRO, nil, nil, CFrame.Angles(math.rad(-12), 0, 0))
	K(p, "Ogon koniec", 0.8, 0.7, 1.3, 0, 1.2, -3.3, CIEMNE, nil, nil, CFrame.Angles(math.rad(-30), 0, 0))
	K(p, "Głowa", 2.9, 2.5, 2.6, 0, 4.5, 0.1, FUTRO)
	K(p, "Pyszczek", 1.6, 1.1, 1, 0, 4.05, 1.1, KREM)
	K(p, "Nos", 0.5, 0.36, 0.3, 0, 4.4, 1.6, C(40, 28, 30))
	K(p, "Uśmiech", 0.5, 0.18, 0.2, 0, 3.8, 1.55, C(70, 40, 30))
	oko(p, -0.68, 4.85, 1.15, 0.36)
	oko(p, 0.68, 4.85, 1.15, 0.36)
	policzki(p, 1.15, 4.25, 1.0, 0.5)
	-- perła w łapkach
	local perla = K(p, "Perła", 1.5, 1.5, 1.5, 0, 2.6, 1.75, C(255, 236, 250), Enum.Material.Neon)
	K(p, "Perła połysk", 0.45, 0.45, 0.25, -0.35, 3.0, 2.3, Color3.new(1, 1, 1), Enum.Material.Neon)
	swiatlo(perla, C(255, 220, 240), 14, 1.6)
	iskry(perla, C(255, 230, 150), 8)
	-- korona z muszli i naszyjnik
	W(p, "Korona", 1.4, 0.35, 0, 5.85, 0.1, ZLOTO)
	for i = 0, 4 do
		local a = i * 2 * math.pi / 5
		B(p, "Ząb korony", 0.3, 0.6, 0.3, math.sin(a) * 0.55, 6.25, 0.1 + math.cos(a) * 0.55, ZLOTO, CFrame.Angles(0, a, 0))
	end
	K(p, "Klejnot korony", 0.36, 0.36, 0.3, 0, 5.9, 0.82, C(110, 220, 255), Enum.Material.Neon)
	for i = -2, 2 do
		K(p, "Muszelka naszyjnika", 0.36, 0.36, 0.3, i * 0.5, 3.45 - math.abs(i) * 0.08, 1.12 - math.abs(i) * 0.12, if i == 0 then C(110, 220, 255) else KREM)
	end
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
return string.format("%s: %d części w (%d; %.1f; %d); kamera z (%d; 9; %d) na (%d; 4; %d)", NAZWA, n, X0, Y0, Z0, X0, Z0 + 26, X0, Z0)
