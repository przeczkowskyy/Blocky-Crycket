--!nonstrict
-- Pety leśnego jajka na próbę w stylu próbnej sowy (Paweł 14.12: „spróbuj pod ten styl zrobić tak z każdym petem
-- lasu” — przy otwartej makiecie karty jajka assets/makiety/candy-sky/29_jajko_karta.jpg). Pięć modeli od zera, w tej
-- samej technice co tools/studio/pet_sowa_proba.luau („chunky toy”: głowa ok. połowy wysokości, grube bryły, jedna
-- paleta na peta, SmoothPlastic, jeden–dwa akcenty), a wygląd każdego według ikony z karty jajka:
--   Acorny — żołądź z peleryną z liścia i drewnianym mieczem; Mossy Snail — ślimak-wyścigowiec z goglami, grzybkiem
--   i flagą w szachownicę; Leaf Fox — lis z opaską i kryzą z liści; Glow Owl — sowa w kapeluszu czarodzieja
--   z monoklem i latarenką; Grove Fawn — jelonek z kryształowym porożem i koroną.
-- Grupy każdego modelu mają atrybut „Kosc” z nazwą kości peta z gry (swiat/postacie/przebudowa_pawla.py), więc
-- przeniesienie do pipeline'u petów nie zmienia kości ani klipów. Przód modeli = +Z.
-- Osobny kontener Workspace/PetyLasuProbaPodglad (atrybut Wygenerowane); pety z gry i starsze podglądy zostają.
--   Uruchomienie: python tools/studio_mcp.py luau tools/studio/pety_lasu_proba.luau   (ponowne = odbudowa)
local CHS = game:GetService("ChangeHistoryService")

local NAZWA = "PetyLasuProbaPodglad"
local X0, Z0, ODSTEP = 992, -466, 12 -- wolny pas na południe od podglądów petów (na wschód od x 1085 stoi tło lasu)
local MIN_GRUBOSC = 0.4
local TUSZ = Color3.fromHex("2A2140")
local POSTUMENT = Color3.fromHex("AAB0BE")

local function hex(h)
	return Color3.fromHex(h)
end
local bp = workspace:FindFirstChild("Baseplate")
local Y0 = if bp and bp:IsA("BasePart") then bp.Position.Y + bp.Size.Y / 2 else 0
local stary = workspace:FindFirstChild(NAZWA)
if stary and not stary:GetAttribute("Wygenerowane") then
	return "W Workspace jest kontener " .. NAZWA .. " bez atrybutu Wygenerowane — nie ruszam"
end
local okRec, rec = pcall(function()
	return CHS:TryBeginRecording("Pety lasu na próbę")
end)
if stary then
	stary:Destroy()
end
local kont = Instance.new("Folder")
kont.Name = NAZWA
kont:SetAttribute("Wygenerowane", true)
kont:SetAttribute("Autor", "Paweł (Claude Code), 2026-12-14")
kont:SetAttribute("Opis", "Pięć petów leśnego jajka na próbę w stylu próbnej sowy; pety z gry zostają")
local pety = Instance.new("Model")
pety.Name = "Pety"
pety.Parent = kont

local function V(x, y, z)
	return Vector3.new(x, y, z)
end
local function P(x, y, z, rx, ry, rz)
	return CFrame.new(x, y, z) * CFrame.Angles(math.rad(rx or 0), math.rad(ry or 0), math.rad(rz or 0))
end

local licznik = {}
-- nowy pet na postumencie nr; grupy = { { nazwa grupy, kość }, … }; zwraca tabelę grup i funkcję c(…) do brył
local function nowyPet(nr, nazwa, rzadkosc, kolorRzadkosci, grupy)
	local x = X0 + (nr - 1) * ODSTEP
	local STOPY = CFrame.new(x, Y0 + 1.08, Z0)
	local function dysk(n, srednica, wys, y, kolor)
		local p = Instance.new("Part")
		p.Name, p.Shape, p.Anchored = n, Enum.PartType.Cylinder, true
		p.Size = Vector3.new(wys, srednica, srednica)
		p.CFrame = CFrame.new(x, Y0 + y, Z0) * CFrame.Angles(0, 0, math.pi / 2)
		p.Color, p.Material = kolor, Enum.Material.SmoothPlastic
		p.Parent = kont
		return p
	end
	dysk("Postument " .. nazwa, 8, 0.9, 0.45, POSTUMENT)
	local blat = dysk("Blat " .. nazwa, 7.2, 0.25, 0.95, kolorRzadkosci:Lerp(Color3.new(1, 1, 1), 0.55))
	local bb = Instance.new("BillboardGui")
	bb.Size, bb.StudsOffsetWorldSpace, bb.LightInfluence, bb.Adornee = UDim2.fromScale(10, 2.4), Vector3.new(0, -2, 5), 0, blat
	bb.MaxDistance = 120
	for i, t in ipairs({ nazwa, rzadkosc .. " · FOREST EGG" }) do
		local l = Instance.new("TextLabel")
		l.BackgroundTransparency, l.TextScaled = 1, true
		l.FontFace = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
		l.Size, l.Position = UDim2.fromScale(1, if i == 1 then 0.58 else 0.4), UDim2.fromScale(0, if i == 1 then 0 else 0.6)
		l.Text, l.TextColor3 = t, if i == 1 then Color3.new(1, 1, 1) else kolorRzadkosci
		local s = Instance.new("UIStroke")
		s.Thickness, s.Color = 2.5, Color3.fromRGB(46, 32, 34)
		s.Parent = l
		l.Parent = bb
	end
	bb.Parent = blat

	local pet = Instance.new("Model")
	pet.Name = nazwa
	local korzen = Instance.new("Part")
	korzen.Name = "HumanoidRootPart"
	korzen.Size, korzen.Transparency = Vector3.new(1, 1, 1), 1
	korzen.Anchored, korzen.CanCollide, korzen.CanQuery = true, false, false
	korzen.CFrame = STOPY * CFrame.new(0, 2, 0)
	korzen.Parent = pet
	pet.PrimaryPart = korzen
	local G = {}
	for _, g in ipairs(grupy) do
		local m = Instance.new("Model")
		m.Name = g[1]
		m:SetAttribute("Kosc", g[2])
		m.Parent = pet
		G[g[1]] = m
	end
	licznik[nazwa] = 0
	-- jedna funkcja na wszystkie bryły: minimalna grubość, materiał, spaw z korzeniem
	local function c(g, n, ksztalt, rozmiar, cf, kolor, plaska, neon)
		local p = Instance.new("Part")
		p.Name = n
		local r = rozmiar
		if not plaska then
			r = Vector3.new(math.max(r.X, MIN_GRUBOSC), math.max(r.Y, MIN_GRUBOSC), math.max(r.Z, MIN_GRUBOSC))
		end
		p.Color = if type(kolor) == "string" then hex(kolor) else kolor
		p.Material = if neon then Enum.Material.Neon else Enum.Material.SmoothPlastic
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
		p.Parent = G[g]
		licznik[nazwa] += 1
		return p
	end
	pet.Parent = pety
	return c
end

-- oko: białko, tęczówka z ciemną obwódką, źrenica i dwa błyski; zn = strona (−1 / 1), s = skala
local function oko(c, g, zn, x, y, z, s, teczowka, obwodka, odchyl)
	local ry = zn * (odchyl or 10)
	c(g, "Białko", "kula", V(1.85 * s, 1.95 * s, 0.6), P(zn * x, y, z, 0, ry), "FFFFFF", true)
	c(g, "Tęczówka obwódka", "kula", V(1.5 * s, 1.58 * s, 0.5), P(zn * (x - 0.04), y, z + 0.18, 0, ry), obwodka, true)
	c(g, "Tęczówka", "kula", V(1.28 * s, 1.34 * s, 0.5), P(zn * (x - 0.05), y, z + 0.26, 0, ry), teczowka, true)
	c(g, "Źrenica", "kula", V(0.78 * s, 0.84 * s, 0.45), P(zn * (x - 0.1), y, z + 0.38, 0, ry), TUSZ, true)
	c(g, "Błysk", "kula", V(0.34 * s, 0.34 * s, 0.3), P(zn * (x - 0.1) - 0.22 * s, y + 0.28 * s, z + 0.54), "FFFFFF", true)
	c(g, "Błysk mały", "kula", V(0.18 * s, 0.18 * s, 0.2), P(zn * (x - 0.1) + 0.2 * s, y - 0.22 * s, z + 0.56), "FFFFFF", true)
end
local STRONY = { -1, 1 }

------------------------------------------------------------ 1. ACORNY (pospolity) — żołądź-rycerz
do
	local c = nowyPet(1, "Acorny", "COMMON", hex("B8C2CC"), { { "Body", "Tulow" }, { "Cap", "Czapka" }, { "Stem", "Ogonek" },
		{ "LeftArm", "RekaL" }, { "RightArm", "RekaP" }, { "LeftLeg", "NogaL" }, { "RightLeg", "NogaP" }, { "Accessories", "Tulow" } })
	c("Body", "Orzech", "kula", V(4.5, 4.6, 4.1), P(0, 2.95, 0), "E29A4E")
	c("Body", "Brzuszek", "kula", V(2.9, 2.5, 1.0), P(0, 2.3, 1.62), "F6C87A")
	c("Cap", "Czapka", "kula", V(5.0, 2.9, 4.6), P(0, 4.75, 0), "7A4E30")
	c("Cap", "Czapka rant", "walec", V(4.85, 0.5, 4.45), P(0, 4.22, 0), "5C3922")
	for i = 0, 5 do -- łuski czapki
		local a = math.rad(i * 60 + 30)
		c("Cap", "Łuska", "kula", V(1.3, 0.5, 1.3), P(math.sin(a) * 1.55, 5.75, math.cos(a) * 1.4), "A06A42", true)
	end
	c("Stem", "Ogonek", "walec", V(0.65, 0.9, 0.65), P(0, 6.35, 0, 0, 0, -8), "5C3922")
	c("Stem", "Listek", "kula", V(1.8, 0.5, 1.0), P(0.85, 6.85, 0, 0, 0, 24), "62B052")
	c("Stem", "Listek żyłka", "kula", V(1.5, 0.52, 0.2), P(0.85, 6.86, 0, 0, 0, 24), "4C943F", true)
	for _, zn in ipairs(STRONY) do
		oko(c, "Body", zn, 0.98, 3.4, 1.72, 0.66, "8A5A34", "5E3824", 12)
		c("Body", "Rumieniec", "kula", V(0.6, 0.36, 0.2), P(zn * 1.75, 2.75, 1.62, 0, zn * 28), "FF9A8E", true)
		c(if zn < 0 then "RightLeg" else "LeftLeg", "Nóżka", "kula", V(1.15, 1.0, 1.4), P(zn * 0.9, 0.5, 0.3), "8A5A34")
		c(if zn < 0 then "RightArm" else "LeftArm", "Rączka", "kula", V(0.95, 1.6, 0.95), P(zn * 2.35, 2.55, 0.35, 0, 0, zn * 22), "C27E3C")
	end
	c("Body", "Uśmiech", "kula", V(1.0, 0.3, 0.3), P(0, 2.62, 2.0), "5E3824", true)
	c("Body", "Ząbki", "blok", V(0.55, 0.42, 0.25), P(0, 2.42, 2.02), "FFFFFF", true)
	-- akcent 1: peleryna z liścia; akcent 2: gruby drewniany miecz w prawej rączce
	c("Accessories", "Peleryna", "kula", V(4.3, 3.6, 0.7), P(0, 2.5, -1.95, -8), "62B052")
	c("Accessories", "Peleryna żyłka", "kula", V(0.3, 3.2, 0.75), P(0, 2.5, -1.98, -8), "4C943F", true)
	for _, zn in ipairs(STRONY) do
		c("Accessories", "Peleryna róg", "kula", V(1.5, 1.9, 0.6), P(zn * 2.1, 1.5, -1.45, 0, zn * -25, zn * -22), "4C943F")
	end
	-- (węzeł peleryny na czole wyglądał jak plama na twarzy — peleryna trzyma się bez niego)
	local dlon, kier = V(-2.6, 2.2, 0.8), V(-0.22, 0.5, 0.84).Unit
	local function naMieczu(odl)
		local punkt = dlon + kier * odl
		return CFrame.lookAt(punkt, punkt + kier)
	end
	c("Accessories", "Miecz głowica", "kula", V(0.8, 0.8, 0.8), naMieczu(-0.8), "8A5E3C")
	c("Accessories", "Miecz rękojeść", "blok", V(0.5, 0.5, 1.2), naMieczu(-0.1), "8A5E3C")
	c("Accessories", "Miecz jelec", "blok", V(1.8, 0.55, 0.55), naMieczu(0.7), "4C943F")
	c("Accessories", "Miecz ostrze", "blok", V(0.9, 0.5, 3.0), naMieczu(2.45), "CDAA78")
	c("Accessories", "Miecz czubek", "blok", V(0.64, 0.5, 0.64), naMieczu(3.95) * CFrame.Angles(0, math.rad(45), 0), "CDAA78")
end

------------------------------------------------------------ 2. MOSSY SNAIL (zwykły) — ślimak-wyścigowiec
do
	local c = nowyPet(2, "Mossy Snail", "UNCOMMON", hex("6BD66B"), { { "Body", "Cialo" }, { "Head", "Glowa" }, { "LeftStalk", "CzulekL" },
		{ "RightStalk", "CzulekP" }, { "Shell", "Muszla" }, { "Mushroom", "Grzybek" }, { "Accessories", "Muszla" } })
	c("Body", "Noga", "kula", V(3.4, 1.6, 6.4), P(0, 0.8, 0.1), "8CCB5E")
	c("Body", "Spód", "kula", V(2.9, 0.7, 5.9), P(0, 0.38, 0.1), "C9E89A")
	c("Body", "Ogonek", "kula", V(1.7, 1.0, 1.8), P(0, 0.62, -3.1), "8CCB5E")
	c("Head", "Głowa", "kula", V(2.9, 3.3, 2.7), P(0, 2.45, 2.3), "8CCB5E")
	c("Head", "Uśmiech", "kula", V(1.0, 0.3, 0.3), P(0, 1.85, 3.58), "3F7F2C", true)
	for _, zn in ipairs(STRONY) do
		local g = if zn < 0 then "RightStalk" else "LeftStalk"
		c(g, "Czułek", "walec", V(0.6, 1.6, 0.6), P(zn * 0.85, 4.45, 2.3, 0, 0, zn * -10), "8CCB5E")
		c(g, "Gałka", "kula", V(1.4, 1.4, 1.4), P(zn * 1.02, 5.45, 2.35), "FFFFFF")
		c(g, "Tęczówka", "kula", V(0.9, 0.95, 0.45), P(zn * 1.0, 5.45, 2.88), "3F7F2C", true)
		c(g, "Źrenica", "kula", V(0.55, 0.6, 0.4), P(zn * 0.98, 5.45, 3.0), TUSZ, true)
		c(g, "Błysk", "kula", V(0.24, 0.24, 0.25), P(zn * 0.98 - 0.15, 5.65, 3.1), "FFFFFF", true)
		c("Head", "Rumieniec", "kula", V(0.55, 0.34, 0.2), P(zn * 1.05, 2.1, 3.36, 0, zn * 25), "FF9A8E", true)
		-- gogle lotnicze zsunięte na czoło
		c("Accessories", "Gogle ramka", "walec", V(1.25, 0.35, 1.25), P(zn * 0.68, 3.3, 3.42, 90), "B8862D")
		c("Accessories", "Gogle szkło", "walec", V(0.92, 0.4, 0.92), P(zn * 0.68, 3.3, 3.46, 90), "9FD8F0")
	end
	c("Accessories", "Gogle pasek", "walec", V(3.05, 0.4, 2.85), P(0, 3.2, 2.3, -12), "6B4A2B")
	-- muszla jak koło wyścigowe: spirala z pierścieni po obu bokach
	c("Shell", "Muszla", "kula", V(3.0, 4.5, 4.5), P(0, 3.15, -1.0), "A9713C")
	c("Shell", "Spirala 1", "walec", V(3.4, 3.1, 3.4), P(0, 3.15, -1.0, 0, 0, 90), "8A5A34")
	c("Shell", "Spirala 2", "walec", V(2.2, 3.25, 2.2), P(0, 3.15, -1.0, 0, 0, 90), "C99458")
	c("Shell", "Spirala 3", "walec", V(1.0, 3.4, 1.0), P(0, 3.15, -1.0, 0, 0, 90), "5E3A1F")
	c("Shell", "Mech", "kula", V(2.4, 1.0, 2.2), P(0, 5.15, -1.0), "5FAE3C")
	c("Shell", "Mech kępka", "kula", V(1.3, 0.8, 1.2), P(-0.5, 4.9, -2.3), "4C943F")
	c("Mushroom", "Nóżka", "walec", V(0.62, 0.9, 0.62), P(0.6, 5.85, -0.9), "FBF0D6")
	c("Mushroom", "Kapelusz", "kula", V(1.7, 1.0, 1.7), P(0.6, 6.5, -0.9), "D8483A")
	for _, kr in ipairs({ { 0.2, 6.86, -0.6 }, { 0.95, 6.82, -1.2 }, { 0.75, 6.7, -0.35 } }) do
		c("Mushroom", "Kropka", "kula", V(0.36, 0.2, 0.36), P(kr[1], kr[2], kr[3]), "FFFFFF", true)
	end
	-- flaga w szachownicę (wyścigowiec)
	c("Accessories", "Maszt", "walec", V(0.42, 2.6, 0.42), P(-0.9, 6.1, -1.7, 0, 0, 10), "5E3A1F")
	for w = 0, 1 do
		for k = 0, 2 do
			c("Accessories", "Pole flagi", "blok", V(0.6, 0.6, 0.42), P(-1.5 - k * 0.6, 7.0 - w * 0.6, -1.7),
				if (w + k) % 2 == 0 then "2B2B30" else "FFFFFF")
		end
	end
end

------------------------------------------------------------ 3. LEAF FOX (rzadki) — lis z liśćmi
do
	local c = nowyPet(3, "Leaf Fox", "RARE", hex("4FB3FF"), { { "Body", "Tulow" }, { "Head", "Glowa" }, { "LeftEar", "UchoL" }, { "RightEar", "UchoP" },
		{ "FrontLeftPaw", "LapaPrzodL" }, { "FrontRightPaw", "LapaPrzodP" }, { "BackLeftPaw", "LapaTylL" },
		{ "BackRightPaw", "LapaTylP" }, { "Tail", "Ogon" }, { "TailLeaf", "OgonLisc" }, { "Accessories", "Glowa" } })
	c("Body", "Tułów", "kula", V(3.3, 3.2, 3.0), P(0, 1.85, 0), "F2852E")
	c("Body", "Pierś", "kula", V(2.3, 2.4, 1.0), P(0, 1.85, 1.15), "FFF4E0")
	c("Head", "Głowa", "kula", V(4.8, 3.9, 4.0), P(0, 4.6, 0.3), "F2852E")
	c("Head", "Pyszczek", "kula", V(1.8, 1.25, 1.5), P(0, 3.95, 1.95), "FFF4E0")
	c("Head", "Nosek", "kula", V(0.55, 0.42, 0.42), P(0, 4.3, 2.68), TUSZ, true)
	c("Head", "Uśmiech", "kula", V(0.8, 0.26, 0.3), P(0, 3.72, 2.6), "5E3A1F", true)
	for _, zn in ipairs(STRONY) do
		c("Head", "Policzek", "kula", V(2.1, 1.7, 1.3), P(zn * 1.4, 3.95, 1.45), "FFF4E0")
		c("Head", "Policzek kosmyk", "kula", V(1.0, 0.85, 0.8), P(zn * 2.45, 3.85, 0.85, 0, 0, zn * -20), "FFF4E0")
		oko(c, "Head", zn, 1.1, 4.95, 1.92, 0.68, "4FA83C", "2F6E2B", 12)
		c("Head", "Rumieniec", "kula", V(0.6, 0.36, 0.2), P(zn * 1.95, 4.25, 2.02, 0, zn * 28), "FF9A8E", true)
		local ucho = if zn < 0 then "RightEar" else "LeftEar"
		c(ucho, "Ucho", "kula", V(1.25, 2.9, 0.9), P(zn * 1.65, 6.7, 0.2, 0, 0, zn * -20), "F2852E")
		c(ucho, "Ucho środek", "kula", V(0.7, 1.9, 0.5), P(zn * 1.63, 6.65, 0.48, 0, 0, zn * -20), "5E3A1F", true)
		c(ucho, "Ucho czubek", "kula", V(0.6, 0.8, 0.6), P(zn * 2.05, 7.85, 0.2, 0, 0, zn * -20), "5E3A1F")
		c(if zn < 0 then "BackRightPaw" else "BackLeftPaw", "Łapa tylna", "kula", V(1.35, 0.85, 1.8), P(zn * 1.3, 0.42, 0.6), "D96A1C")
		local przod = if zn < 0 then "FrontRightPaw" else "FrontLeftPaw"
		c(przod, "Łapa przednia", "kula", V(0.9, 1.8, 0.95), P(zn * 0.68, 1.05, 1.38), "F2852E")
		c(przod, "Skarpetka", "kula", V(0.98, 0.75, 1.1), P(zn * 0.68, 0.38, 1.5), "5E3A1F")
	end
	-- akcent: opaska z trzema liśćmi i kryza z liści na szyi
	c("Accessories", "Opaska", "walec", V(4.05, 0.5, 3.45), P(0, 5.72, 0.3), "62B052")
	c("Accessories", "Liść opaski", "kula", V(0.95, 1.8, 0.45), P(0, 6.65, 1.6, -8), "7CC84E")
	for _, zn in ipairs(STRONY) do
		c("Accessories", "Liść opaski bok", "kula", V(0.85, 1.5, 0.45), P(zn * 0.85, 6.4, 1.45, -8, 0, zn * -26), "4C943F")
	end
	for i = -2, 2 do
		c("Accessories", "Liść kryzy", "kula", V(0.95, 1.2, 0.5), P(i * 0.62, 3.0 - math.abs(i) * 0.06, 1.55 - math.abs(i) * 0.22, 20, 0, i * -14),
			if i % 2 == 0 then "62B052" else "4C943F")
	end
	c("Tail", "Ogon", "kula", V(2.3, 2.3, 3.3), P(1.95, 1.6, -1.6, 0, 30), "F2852E")
	c("Tail", "Ogon końcówka", "kula", V(1.7, 1.7, 1.7), P(2.95, 2.2, -2.75), "FFF4E0")
	c("TailLeaf", "Listek ogona", "kula", V(0.8, 1.2, 0.45), P(3.25, 3.25, -2.85, 0, 0, -20), "7CC84E")
end

------------------------------------------------------------ 4. GLOW OWL (epicki) — sowa-czarodziej
do
	local c = nowyPet(4, "Glow Owl", "EPIC", hex("C27BFF"), { { "Body", "Tulow" }, { "Head", "Glowa" }, { "LeftTuft", "PiorkoL" }, { "RightTuft", "PiorkoP" },
		{ "LeftWing", "SkrzydloL" }, { "RightWing", "SkrzydloP" }, { "Firefly1", "Swietlik1" }, { "Firefly2", "Swietlik2" },
		{ "Firefly3", "Swietlik3" }, { "Accessories", "Glowa" } })
	local PIORO, CIEMNE, JASNE = "8E5BD0", "6A3FB0", "C6A8F0"
	c("Body", "Tułów", "kula", V(4.5, 3.7, 3.9), P(0, 2.05, 0), PIORO)
	c("Body", "Brzuch", "kula", V(3.3, 3.0, 1.4), P(0, 1.9, 1.38), "F4E3BE")
	for rzad, y in ipairs({ 2.55, 1.95, 1.35 }) do
		local ile = if rzad == 2 then 2 else 3
		for i = 1, ile do
			local x = (i - (ile + 1) / 2) * 0.82
			c("Body", "Piórko brzucha", "kula", V(0.62, 0.36, 0.2), P(x, y, 2.04 - math.abs(x) * 0.12), "E3CC9C", true)
		end
	end
	c("Body", "Ogon", "kula", V(1.9, 0.9, 1.7), P(0, 0.95, -1.75, 24), CIEMNE)
	c("Head", "Głowa", "kula", V(5.4, 4.4, 4.5), P(0, 4.75, 0.1), PIORO)
	c("Head", "Maska dół", "kula", V(1.7, 1.2, 0.9), P(0, 3.95, 1.98), "FBF0D6")
	c("Head", "Dziób", "blok", V(0.62, 0.62, 0.62), P(0, 4.22, 2.42, 0, 0, 45), "F28C28")
	c("Head", "Dziób cień", "blok", V(0.42, 0.42, 0.5), P(0, 4.02, 2.44, 0, 0, 45), "C96A14")
	for _, zn in ipairs(STRONY) do
		c("Body", "Łapka", "kula", V(1.15, 0.6, 1.3), P(zn * 0.95, 0.3, 0.75), "F28C28")
		for i = -1, 1 do
			c("Body", "Palec", "kula", V(0.48, 0.48, 0.7), P(zn * 0.95 + i * 0.36, 0.26, 1.4), "C96A14")
		end
		c("Head", "Maska", "kula", V(2.6, 2.75, 1.0), P(zn * 1.08, 4.7, 1.82, 0, zn * 12), "FBF0D6")
		oko(c, "Head", zn, 1.08, 4.82, 2.12, 1, "39B8C8", "1E8898", 12)
		c("Head", "Rumieniec", "kula", V(0.66, 0.38, 0.2), P(zn * 1.92, 4.05, 1.92, 0, zn * 30), "FF9A8E", true)
		local piorko = if zn < 0 then "RightTuft" else "LeftTuft"
		c(piorko, "Piórko", "kula", V(1.2, 1.5, 0.95), P(zn * 2.35, 6.05, 0.15, 0, 0, zn * -48), CIEMNE)
		c(piorko, "Piórko koniec", "kula", V(0.7, 0.8, 0.65), P(zn * 2.85, 6.45, 0.15, 0, 0, zn * -48), JASNE)
		local skrzydlo = if zn < 0 then "RightWing" else "LeftWing"
		c(skrzydlo, "Skrzydło", "kula", V(1.25, 2.7, 2.3), P(zn * 2.28, 2.3, -0.1, 0, 0, zn * 14), CIEMNE)
		c(skrzydlo, "Lotka", "kula", V(0.9, 1.1, 1.5), P(zn * 2.55, 1.25, 0.25, 0, 0, zn * 14), JASNE)
		c(skrzydlo, "Lotka tylna", "kula", V(0.8, 0.95, 1.2), P(zn * 2.5, 1.2, -0.75, 0, 0, zn * 14), JASNE)
	end
	-- akcent 1: kapelusz czarodzieja z klamrą, gwiazdkami i latarenką na czubku
	local GRANAT, GRANAT_C = "3B3F9A", "2B2E78"
	c("Accessories", "Rondo", "walec", V(5.6, 0.36, 5.2), P(0, 6.5, 0.1, -6), GRANAT)
	c("Accessories", "Wstążka", "walec", V(3.5, 0.46, 3.3), P(0, 6.86, 0.12, -6), "F2C230")
	c("Accessories", "Klamra", "blok", V(0.8, 0.6, 0.3), P(0, 6.9, 1.72, -6), "C9951A")
	c("Accessories", "Stożek 1", "walec", V(3.3, 1.0, 3.1), P(0, 7.5, 0.05, -4), GRANAT)
	c("Accessories", "Stożek 2", "walec", V(2.5, 0.95, 2.4), P(0, 8.35, -0.1, 8), GRANAT)
	c("Accessories", "Stożek 3", "walec", V(1.7, 0.9, 1.65), P(0.05, 9.1, -0.4, 20, 0, -6), GRANAT)
	c("Accessories", "Stożek 4", "walec", V(1.0, 0.8, 1.0), P(0.15, 9.7, -0.85, 42, 0, -12), GRANAT_C)
	c("Accessories", "Czubek", "walec", V(0.6, 0.7, 0.6), P(0.28, 10.0, -1.45, 76, 0, -14), GRANAT_C)
	for _, gw in ipairs({ { -0.9, 7.55, 1.4, 0.42 }, { 0.85, 7.95, 1.2, 0.34 }, { -0.2, 8.6, 0.95, 0.3 } }) do
		c("Accessories", "Gwiazdka", "blok", V(gw[4], gw[4], 0.2), P(gw[1], gw[2], gw[3], 0, 0, 45), "F2C230", true)
	end
	c("Accessories", "Latarenka łańcuszek", "walec", V(0.4, 0.7, 0.4), P(0.34, 9.6, -1.95), "C9951A")
	c("Accessories", "Latarenka daszek", "kula", V(0.9, 0.45, 0.9), P(0.34, 9.25, -1.95), "C9951A")
	c("Accessories", "Latarenka światło", "kula", V(0.7, 0.75, 0.7), P(0.34, 8.85, -1.95), "FFE27A", false, true)
	c("Accessories", "Latarenka dno", "walec", V(0.7, 0.4, 0.7), P(0.34, 8.45, -1.95), "C9951A")
	-- akcent 2: złoty monokl na prawym oku (pierścień za białkiem) z łańcuszkiem
	c("Accessories", "Monokl", "walec", V(2.3, 0.4, 2.35), P(-1.08, 4.82, 2.02, 90, 0, -12), "F2C230")
	for i = 0, 3 do
		c("Accessories", "Ogniwo monokla", "kula", V(0.3, 0.3, 0.3), P(-2.0 - i * 0.12, 3.75 - i * 0.42, 1.75 - i * 0.12), "C9951A", true)
	end
	-- świetliki: trzy świecące kulki (osobne kości — w grze krążą)
	for i, sw in ipairs({ { -3.4, 6.0, 1.2 }, { 3.5, 4.2, 1.4 }, { 3.0, 7.6, -0.6 } }) do
		c("Firefly" .. i, "Świetlik", "kula", V(0.5, 0.5, 0.5), P(sw[1], sw[2], sw[3]), "E8FF7A", false, true)
		c("Firefly" .. i, "Świetlik poświata", "kula", V(0.9, 0.9, 0.9), P(sw[1], sw[2], sw[3]), "F6FFB0", false, true).Transparency = 0.7
	end
end

------------------------------------------------------------ 5. GROVE FAWN (legendarny) — jelonek z kryształowym porożem
do
	local c = nowyPet(5, "Grove Fawn", "LEGENDARY", hex("FFC23D"), { { "Body", "Tulow" }, { "Neck", "Szyja" }, { "Head", "Glowa" }, { "LeftEar", "UchoL" },
		{ "RightEar", "UchoP" }, { "FrontLeftLeg", "NogaPrzodL" }, { "FrontRightLeg", "NogaPrzodP" }, { "BackLeftLeg", "NogaTylL" },
		{ "BackRightLeg", "NogaTylP" }, { "Antlers", "Poroze" }, { "Tail", "Ogonek" }, { "Accessories", "Glowa" } })
	local SIERSC, CIEN, KREM = "D9A066", "B8804A", "FBEBD0"
	c("Body", "Tułów", "kula", V(3.1, 2.9, 4.3), P(0, 2.45, -0.7), SIERSC)
	c("Body", "Brzuch", "kula", V(2.3, 1.6, 3.5), P(0, 1.8, -0.6), KREM)
	for _, pl in ipairs({ { 0.95, 3.45, -0.2 }, { -0.8, 3.6, -1.0 }, { 0.5, 3.65, -1.7 }, { -1.25, 3.15, 0.1 }, { 1.3, 3.05, -1.4 }, { -0.3, 3.75, -0.2 } }) do
		c("Body", "Plamka", "kula", V(0.5, 0.3, 0.5), P(pl[1], pl[2], pl[3]), "FFFFFF", true)
	end
	for _, zn in ipairs(STRONY) do
		for _, para in ipairs({ { "Front", 0.75 }, { "Back", -2.05 } }) do
			local g = para[1] .. (if zn < 0 then "Right" else "Left") .. "Leg"
			c(g, "Noga", "walec", V(0.9, 1.7, 0.9), P(zn * 0.95, 0.95, para[2]), CIEN)
			c(g, "Kopytko", "kula", V(1.0, 0.55, 1.1), P(zn * 0.95, 0.28, para[2] + 0.05), "6B4A2B")
		end
	end
	c("Neck", "Szyja", "kula", V(1.7, 2.2, 1.7), P(0, 3.65, 0.95, 20), SIERSC)
	c("Head", "Głowa", "kula", V(4.4, 3.8, 3.9), P(0, 5.35, 1.3), SIERSC)
	c("Head", "Pyszczek", "kula", V(2.0, 1.45, 1.6), P(0, 4.6, 2.8), KREM)
	c("Head", "Nosek", "kula", V(0.6, 0.45, 0.45), P(0, 4.95, 3.52), "5E3A1F", true)
	c("Head", "Uśmiech", "kula", V(0.8, 0.26, 0.3), P(0, 4.35, 3.48), "5E3A1F", true)
	for _, pl in ipairs({ { -0.55, 6.75, 2.3 }, { 0.5, 6.85, 2.2 }, { 0, 6.55, 2.75 } }) do
		c("Head", "Plamka czoła", "kula", V(0.42, 0.42, 0.25), P(pl[1], pl[2], pl[3]), "FFFFFF", true)
	end
	for _, zn in ipairs(STRONY) do
		oko(c, "Head", zn, 1.05, 5.6, 2.88, 0.72, "8A5A34", "5E3824", 14)
		c("Head", "Rzęsa", "kula", V(0.7, 0.2, 0.25), P(zn * 1.72, 6.2, 2.3, 0, zn * 35, zn * 28), "5E3824", true)
		c("Head", "Rumieniec", "kula", V(0.62, 0.36, 0.2), P(zn * 1.5, 4.8, 2.68, 0, zn * 38), "FF9A8E", true)
		local ucho = if zn < 0 then "RightEar" else "LeftEar"
		c(ucho, "Ucho", "kula", V(2.0, 1.05, 0.7), P(zn * 2.55, 5.95, 1.0, 0, 0, zn * 22), SIERSC)
		c(ucho, "Ucho środek", "kula", V(1.3, 0.6, 0.5), P(zn * 2.55, 5.95, 1.25, 0, 0, zn * 22), "FFB8A8", true)
		-- akcent 1: kryształowe poroże (jedyna świecąca rzecz na pecie)
		c("Antlers", "Poroże pień", "walec", V(0.6, 2.0, 0.6), P(zn * 0.95, 7.75, 0.9, 0, 0, zn * -14), "5FE0D0")
		c("Antlers", "Poroże gałąź", "walec", V(0.5, 1.2, 0.5), P(zn * 1.65, 8.15, 0.9, 0, 0, zn * -58), "5FE0D0")
		c("Antlers", "Poroże odnoga", "walec", V(0.45, 1.0, 0.45), P(zn * 0.7, 8.85, 0.9, 0, 0, zn * 22), "8FF2E4")
		c("Antlers", "Kryształ", "kula", V(0.6, 0.8, 0.6), P(zn * 1.2, 8.85, 0.9, 0, 0, zn * -14), "C8FFF6", false, true)
		c("Antlers", "Kryształ boczny", "kula", V(0.5, 0.6, 0.5), P(zn * 2.2, 8.5, 0.9, 0, 0, zn * -58), "C8FFF6", false, true)
	end
	-- akcent 2: mała złota korona między porożem i kryza z liści
	c("Accessories", "Korona", "walec", V(1.5, 0.5, 1.5), P(0, 7.35, 1.2), "F2C230")
	for i = -1, 1 do
		c("Accessories", "Ząb korony", "blok", V(0.42, 0.42, 0.42), P(i * 0.5, 7.75, 1.2 + (1 - math.abs(i)) * 0.35, 0, 0, 45), "F2C230")
	end
	c("Accessories", "Klejnot korony", "kula", V(0.36, 0.36, 0.3), P(0, 7.38, 1.95), "E0507A", true)
	for i = -2, 2 do
		c("Accessories", "Liść kryzy", "kula", V(0.9, 1.1, 0.5), P(i * 0.55, 3.35 - math.abs(i) * 0.08, 2.05 - math.abs(i) * 0.3, 25, 0, i * -14),
			if i % 2 == 0 then "62B052" else "4C943F")
	end
	c("Tail", "Ogonek", "kula", V(1.0, 1.0, 1.0), P(0, 3.3, -2.85), KREM)
end

-- kontur: jeden Highlight na wszystkie pety (limit 31 naraz w całym miejscu)
local kontur = Instance.new("Highlight")
kontur.Name = "Kontur"
kontur.FillTransparency, kontur.OutlineTransparency, kontur.OutlineColor = 1, 0.25, TUSZ
kontur.DepthMode = Enum.HighlightDepthMode.Occluded
kontur.Parent = pety
kont.Parent = workspace

if okRec and rec then
	CHS:FinishRecording(rec, Enum.FinishRecordingOperation.Commit)
end
local opis = {}
for _, n in ipairs({ "Acorny", "Mossy Snail", "Leaf Fox", "Glow Owl", "Grove Fawn" }) do
	table.insert(opis, n .. " " .. tostring(licznik[n]))
end
return NAZWA .. ": " .. table.concat(opis, ", ") .. " brył; rząd od x " .. X0 .. " co " .. ODSTEP .. ", z " .. Z0
