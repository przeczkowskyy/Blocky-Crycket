--!nonstrict
--[[
	PODGLĄD scenki kucia w stylu Candy Sky (Paweł 10.12.2026: „przygotuj mi poglądową animację wykuwania w tym stylu
	w oparciu o referencję”; referencja assets/makiety/kucie-candy/00_referencja.jpg; kowal ma JEDEN młot). Nie gra —
	podgląd w Workspace/KucieCandyPodglad (scenografia: swiat/kucie_candy/generuj.py). Przebieg jak w grze (D-239,
	src/client/ScenkaKowala.luau), wygląd według referencji:
	  0–0,6 s      zamach — kowal unosi młot nad bark, na kowadle sztaba pod różową chmurką z „?”;
	  0,6–2,8 s    kucie  — 7 uderzeń coraz szybciej (0,52 → 0,21 s): iskry-gwiazdki z ciemnym obrysem, pierścień
	               uderzenia, „CLANG!”, sztaba żarzy się od ciemnej czerwieni do żółtej bieli, chmurka puchnie;
	  2,8–3,3 s    wielki zamach — młot nad głową, kowal drży, chmurka mieni się kolorami rzadkości, słup światła;
	  3,3 s–koniec finał — „KA-BLANG!”, złoty rozbłysk z promieniami, chmurka pęka, broń unosi się pionowo nad kowadłem
	               w złotej aurze, kowal wznosi młot i podskakuje z radości.
	Każda klatka jest liczona wprost z czasu (bez cząsteczek), więc kadry w Edit da się zrzucać w dowolnej chwili.
	Uruchamia: swiat/kucie_candy/pokaz.py (podstawia __TRYB__, __T__, __BRON__).
	Kowal: kopia NPC Karola (Workspace/KowalProba/Kuznia/Kowal) w folderze scenki — oryginał nietknięty. Pozy i punkt
	trafienia z ScenkaKowala (Paweł), pozy przez C0 (w Edit Transform nie działa).
]]
local TRYB = "__TRYB__"
local T_KADR = __T__
local BRON = "__BRON__" -- id broni z ReplicatedStorage/BronieKlas (wynik kucia); puste = dzungla_ostrze_slonca

local SRODEK = CFrame.new(0, 400, 5680) -- to samo co PRZESUNIECIE w generuj.py
local KAMERA = SRODEK * Vector3.new(0.4, 5.0, 7.6)
local KOWADLO = SRODEK * Vector3.new(1.2, 0, 0.9) -- KOWADLO w generuj.py
local T = 3.3 -- czas bębna (OknaLosowania.CZAS_BEBNA)
local TK = 5.8

local CIEMNY = Color3.fromHex("3A1E14")
local BIEL = Color3.new(1, 1, 1)
local ZLOTO = Color3.fromHex("FFC93C")
local ZLOTO_J = Color3.fromHex("FFF2B0")
local ROZ = Color3.fromHex("F7A8F0")
local ROZ_C = Color3.fromHex("D873E8")
local FIOLET_J = Color3.fromHex("E9C9FF")
local ZAR = { Color3.fromRGB(120, 24, 16), Color3.fromRGB(232, 84, 24), Color3.fromRGB(255, 170, 60), Color3.fromRGB(255, 236, 170) }
local ISKRY = { Color3.fromRGB(255, 246, 200), Color3.fromRGB(255, 206, 80), Color3.fromRGB(255, 140, 40) }
local RZADKOSCI = { Color3.fromHex("4FA8FF"), Color3.fromHex("B05CFF"), Color3.fromHex("FFC93C") }
local NAPISY = { "CLANG!", "CLINK!", "BANG!", "CLANG!" }
local FONT = Font.new("rbxasset://fonts/families/LuckiestGuy.json")

local kontener = workspace:FindFirstChild("KucieCandyPodglad")
assert(kontener and kontener:GetAttribute("Wygenerowane"), "brak kontenera KucieCandyPodglad (zbuduj czesci.json)")
local stary = kontener:FindFirstChild("Scenka")
if stary then
	stary:Destroy()
end
-- Roblox liczy światła tylko wokół Camera.Focus; zrzut ekranu przestawia kamerę, ale nie punkt skupienia — bez tego
-- lampy scenki raz świeciły, raz nie, i film „mrugał” (Paweł 10.12)
workspace.CurrentCamera.Focus = SRODEK
local folder = Instance.new("Folder")
folder.Name = "Scenka"
folder.Parent = kontener

------------------------------------------------------------ pomocnicze
local function gladko(x)
	x = math.clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end
local function backOut(x)
	x = math.clamp(x, 0, 1)
	return 1 + 2.7 * (x - 1) ^ 3 + 1.7 * (x - 1) ^ 2
end
local function odc(t, a, b)
	return math.clamp((t - a) / (b - a), 0, 1)
end
local function hasz(i)
	local x = math.sin(i * 12.9898 + 4.1414) * 43758.5453
	return x - math.floor(x)
end

local efekty = Instance.new("Model")
efekty.Name = "Efekty"
efekty.Parent = folder
local poswiaty = Instance.new("Model")
poswiaty.Name = "Poswiaty"
poswiaty.Parent = folder
local function obrys(cel)
	local h = Instance.new("Highlight")
	h.Adornee = cel
	h.OutlineColor = CIEMNY
	h.OutlineTransparency = 0
	h.FillTransparency = 1
	h.DepthMode = Enum.HighlightDepthMode.Occluded
	h.Parent = folder
	return h
end
obrys(efekty)

local function czesc(rodzic, ksztalt, cf, rozmiar, kolor, przezr, mat)
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Material = mat or Enum.Material.Neon
	p.Shape = ksztalt
	p.Size = rozmiar
	p.CFrame = cf
	p.Color = kolor
	p.Transparency = przezr or 0
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Parent = rodzic
	return p
end
local function kula(pos, d, kolor, przezr, rodzic, mat)
	return czesc(rodzic or efekty, Enum.PartType.Ball, CFrame.new(pos), Vector3.new(d, d, d), kolor, przezr, mat)
end
local function blok(cf, rozmiar, kolor, przezr, rodzic, mat)
	return czesc(rodzic or efekty, Enum.PartType.Block, cf, rozmiar, kolor, przezr, mat)
end
local function krazek(cf, r, grub, kolor, przezr, rodzic)
	return czesc(rodzic or efekty, Enum.PartType.Cylinder, cf * CFrame.Angles(0, 0, math.rad(90)), Vector3.new(grub, 2 * r, 2 * r), kolor, przezr)
end
local function doKamery(pos)
	return CFrame.lookAt(pos, KAMERA)
end
local function gwiazdka(pos, d, kolor, obrot, rodzic, przezr) -- czteroramienna iskra zwrócona do kamery
	local cf = doKamery(pos) * CFrame.Angles(0, 0, obrot or 0)
	for _, k in { { 0.24, 1 }, { 1, 0.24 } } do
		blok(cf, Vector3.new(d * k[1], d * k[2], 0.05), kolor, przezr or 0, rodzic)
	end
	kula(pos, d * 0.32, BIEL, przezr or 0, rodzic)
end
local function pierscien(cf, r, szer, wys, n, kolor, przezr, rodzic)
	local dl = 2 * math.pi * r / n * 1.08
	for i = 0, n - 1 do
		local a = 2 * math.pi * i / n
		blok(cf * CFrame.new(r * math.cos(a), 0, r * math.sin(a)) * CFrame.Angles(0, -a, 0), Vector3.new(szer, wys, dl), kolor, przezr, rodzic)
	end
end
local function napis(pos, tekst, rozmiar, kolor, obrot)
	local kotwica = blok(CFrame.new(pos), Vector3.new(0.05, 0.05, 0.05), BIEL, 1, poswiaty)
	local g = Instance.new("BillboardGui")
	g.Size = UDim2.fromScale(rozmiar * 1.9, rozmiar * 0.62)
	g.AlwaysOnTop = true
	g.LightInfluence = 0
	g.Parent = kotwica
	local l = Instance.new("TextLabel")
	l.Size = UDim2.fromScale(1, 1)
	l.BackgroundTransparency = 1
	l.FontFace = FONT
	l.Text = tekst
	l.TextScaled = true
	l.TextColor3 = kolor
	l.Rotation = obrot or 0
	l.Parent = g
	local s = Instance.new("UIStroke")
	s.Color = CIEMNY
	s.Thickness = 3
	s.Parent = l
	return g
end

------------------------------------------------------------ uderzenia (jak ScenkaKowala w grze)
local U = {}
do
	local tu, odstep = 0.6, 0.52
	while tu <= T - 0.5 do
		table.insert(U, tu)
		tu += odstep
		odstep = math.max(0.21, odstep * 0.84)
	end
end
local function ileUderzen(t)
	local n = 0
	for _, u in U do
		if u <= t then
			n += 1
		end
	end
	return n
end

------------------------------------------------------------ kowal (kopia NPC Karola)
local oryginal = workspace:WaitForChild("KowalProba"):WaitForChild("Kuznia"):WaitForChild("Kowal")
local kowal = oryginal:Clone()
for _, d in kowal:GetDescendants() do
	if d:IsA("Script") or d:IsA("LocalScript") or d:IsA("ModuleScript") or d:IsA("Highlight") or d:IsA("ProximityPrompt") then
		d:Destroy()
	end
end
kowal.Name = "Kowal"
local korzen = kowal:FindFirstChild("Korzen")
for _, d in kowal:GetDescendants() do
	if d:IsA("BasePart") then
		d.Anchored = (d == korzen)
		d.CanCollide, d.CanQuery, d.CanTouch = false, false, false
	end
end
kowal.PrimaryPart = korzen
kowal.Parent = folder
-- twarz obucha w pozie „uderz” względem korzenia (pomiar z ScenkaKowala): sztaba na kowadle leży dokładnie tam
local TRAFIENIE = Vector3.new(0.58, 1.16, -2.4)
local NAD_PODLOGA = 1.65 -- korzeń nad podłogą (stopy kowala na 0)
local PRZOD = Vector3.new(0.86, 0, 0.51).Unit -- kowal patrzy w stronę kamery, kowadło po jego prawej ręce w kadrze
local PRAWO = PRZOD:Cross(Vector3.yAxis)
local SZTABA_GORA = KOWADLO + Vector3.new(0, NAD_PODLOGA + TRAFIENIE.Y, 0)
local korzenPoz = Vector3.new(KOWADLO.X, KOWADLO.Y + NAD_PODLOGA, KOWADLO.Z)
	- PRZOD * -TRAFIENIE.Z - PRAWO * TRAFIENIE.X
local korzenCF = CFrame.lookAt(korzenPoz, korzenPoz + PRZOD)
local przesun = korzen.CFrame:ToObjectSpace(kowal:GetPivot())
kowal:PivotTo(korzenCF * przesun)
local motory, bazaC0 = {}, {}
for _, d in kowal:GetDescendants() do
	if d:IsA("Motor6D") then
		motory[d.Name] = d
		bazaC0[d.Name] = d.C0
	end
end
obrys(kowal)

local POZY = { -- ze ScenkaKowala.luau (Paweł, D-239)
	spocz = { UpperTorso = { 0, 0, 0 }, Head = { 0, 0, 0 }, LeftUpperArm = { 28, 0, -8 }, LeftLowerArm = { 42, 0, 0 },
		LeftHand = { 0, 0, 0 }, RightUpperArm = { 8, 0, 6 }, RightLowerArm = { 6, 0, 0 }, RightHand = { 0, 0, 0 } },
	gora = { UpperTorso = { 6, -8, 0 }, Head = { 4, 0, 0 }, LeftUpperArm = { 55, 0, 25 }, LeftLowerArm = { 55, 0, 0 },
		LeftHand = { -75, 0, 0 }, RightUpperArm = { 160, 0, -5 }, RightLowerArm = { 35, 0, 0 }, RightHand = { -10, 0, 0 } },
	wielka = { UpperTorso = { 13, -14, 0 }, Head = { 10, 0, 0 }, LeftUpperArm = { 55, 0, 25 }, LeftLowerArm = { 55, 0, 0 },
		LeftHand = { -75, 0, 0 }, RightUpperArm = { 176, 0, -4 }, RightLowerArm = { 22, 0, 0 }, RightHand = { -4, 0, 0 } },
	uderz = { UpperTorso = { -10, 12, 0 }, Head = { -8, 0, 0 }, LeftUpperArm = { 75, 0, 30 }, LeftLowerArm = { 65, 0, 0 },
		LeftHand = { -80, 0, 0 }, RightUpperArm = { 80, 0, -25 }, RightLowerArm = { 65, 0, 0 }, RightHand = { -80, 0, 0 } },
	radosc = { UpperTorso = { 6, 0, 0 }, Head = { 12, 0, 0 }, LeftUpperArm = { 30, 0, -40 }, LeftLowerArm = { 60, 0, 0 },
		LeftHand = { 0, 0, 0 }, RightUpperArm = { 172, 0, 24 }, RightLowerArm = { 12, 0, 0 }, RightHand = { 0, 0, 0 } },
}
local KOSCI = { "UpperTorso", "Head", "LeftUpperArm", "LeftLowerArm", "LeftHand", "RightUpperArm", "RightLowerArm", "RightHand" }
local function mieszaj(a, b, w)
	local o = {}
	for _, n in KOSCI do
		local x, y = a[n], b[n]
		o[n] = { x[1] + (y[1] - x[1]) * w, x[2] + (y[2] - x[2]) * w, x[3] + (y[3] - x[3]) * w }
	end
	return o
end

-- poza w chwili t (wprost z czasu) i czy młot leci w dół
local function poza(t)
	local DOL = 0.09
	if t >= T then -- finał: uderzenie razem z końcem bębna, potem radość
		local tw = t - T
		if tw < 0.28 then
			return POZY.uderz, false
		end
		return mieszaj(POZY.uderz, POZY.radosc, backOut(odc(tw, 0.28, 0.6))), false
	end
	if t < U[1] - DOL then
		return mieszaj(POZY.spocz, POZY.gora, gladko(t / (U[1] - DOL))), false
	end
	if t >= U[#U] then -- wielki zamach i trzymanie nad głową, potem zamach w dół na koniec bębna
		local u = t - U[#U]
		if t >= T - DOL then
			local x = (t - (T - DOL)) / DOL
			return mieszaj(POZY.wielka, POZY.uderz, x * x), true
		end
		if u < 0.07 then
			return POZY.uderz, false
		end
		return mieszaj(POZY.uderz, POZY.wielka, gladko((u - 0.07) / 0.3)), false
	end
	local i = 0
	while i < #U and U[i + 1] <= t do
		i += 1
	end
	local nast = U[i + 1]
	local pop = U[i] or (U[1] - 0.6)
	local u = t - pop
	if i > 0 and u < 0.06 then
		return POZY.uderz, false
	end
	if t >= nast - DOL then
		local x = (t - (nast - DOL)) / DOL
		return mieszaj(POZY.gora, POZY.uderz, x * x), true
	end
	local start = if i > 0 then 0.06 else 0
	local x = (u - start) / math.max(nast - pop - DOL - start, 0.05)
	return mieszaj(POZY.uderz, POZY.gora, 1 - (1 - math.clamp(x, 0, 1)) ^ 3), false
end

local function ustawKowala(t)
	local p, wDol = poza(t)
	local napiecie = t < T and t > U[#U] + 0.35
	for _, n in KOSCI do
		local rx, ry, rz = p[n][1], p[n][2], p[n][3]
		if n == "UpperTorso" then
			rx += math.sin(t * 2.4) * 1.2
		end
		if napiecie and (n == "RightUpperArm" or n == "UpperTorso" or n == "Head") then
			rx += math.sin(t * 70 + #n) * (1.5 + 3 * odc(t, U[#U] + 0.35, T))
		end
		if t > T + 0.6 and n == "RightUpperArm" then
			rz += math.sin((t - T) * 12) * 8 -- wymachuje młotem
		end
		local m = motory[n]
		if m then
			m.C0 = bazaC0[n] * CFrame.fromOrientation(math.rad(rx), math.rad(ry), math.rad(rz))
		end
	end
	-- przysiad przy trafieniu, podskoki z radości
	local h = 0
	local ostatnie = nil
	for _, u in U do
		if u <= t then
			ostatnie = u
		end
	end
	if t >= T then
		ostatnie = T
	end
	if ostatnie and t - ostatnie < 0.16 then
		h = -0.18 * math.sin((t - ostatnie) / 0.16 * math.pi) * (if t >= T then 1.8 else 1)
	end
	if t > T + 0.45 then
		local tw = t - T - 0.45
		h = math.abs(math.sin(tw * math.pi / 0.42)) * 0.55 * math.max(0, 1 - tw / 1.7)
	end
	korzen.CFrame = korzenCF + Vector3.new(0, h, 0)
	return wDol
end

------------------------------------------------------------ broń z kucia (wynik)
local bron = Instance.new("Model")
bron.Name = "Bron"
do
	local id = if BRON ~= "" then BRON else "dzungla_ostrze_slonca"
	local kat = game:GetService("ReplicatedStorage"):FindFirstChild("BronieKlas")
	local akc = kat and kat:FindFirstChild(id)
	if akc and akc:FindFirstChild("Handle") then
		local h = akc.Handle:Clone()
		for _, d in h:GetDescendants() do
			if not d:IsA("SpecialMesh") and not d:IsA("SurfaceAppearance") then
				d:Destroy()
			end
		end
		h.Anchored, h.CanCollide, h.CanQuery, h.CanTouch, h.CastShadow = true, false, false, false, false
		local dl = math.max(h.Size.X, h.Size.Y, h.Size.Z)
		h.Size = h.Size * (2.8 / dl)
		local obrot = if akc:GetAttribute("ObrotImportu") == "Y180" then CFrame.Angles(0, math.pi, 0) else CFrame.new()
		h.CFrame = obrot
		h.Parent = bron
	else
		blok(CFrame.new(0, 0.3, 0), Vector3.new(0.5, 2.0, 0.14), Color3.fromHex("C4ECFF"), 0, bron, Enum.Material.SmoothPlastic)
		blok(CFrame.new(0, -0.8, 0), Vector3.new(1.2, 0.24, 0.24), ZLOTO, 0, bron, Enum.Material.SmoothPlastic)
		blok(CFrame.new(0, -1.2, 0), Vector3.new(0.22, 0.6, 0.22), Color3.fromHex("7A4BD6"), 0, bron, Enum.Material.SmoothPlastic)
	end
	bron.WorldPivot = CFrame.new()
	bron.Parent = folder
end
local hlBron = obrys(bron)
hlBron.FillColor = ZLOTO
local UKRYTE = CFrame.new(0, -500, 0)

------------------------------------------------------------ światła (tylko w folderze scenki)
local function lampa(pos, kolor, jas, zasieg)
	local p = blok(CFrame.new(pos), Vector3.new(0.1, 0.1, 0.1), BIEL, 1, folder)
	local l = Instance.new("PointLight")
	l.Color, l.Brightness, l.Range, l.Shadows = kolor, jas, zasieg, false
	l.Parent = p
	return l
end
local swiatloPieca = lampa(SRODEK * Vector3.new(8.6, 2.6, -2.6), Color3.fromHex("FF9A3C"), 0.8, 18)
for _, p in { Vector3.new(-5, 9, 3), Vector3.new(4, 9, 4), Vector3.new(0.5, 6, 7), Vector3.new(-9, 6, -2) } do
	lampa(SRODEK * p, Color3.fromHex("FFC98A"), 0.35, 22) -- ciepłe światło kuźni (Lighting gry bez zmian)
end
local swiatloKowadla = lampa(SZTABA_GORA + Vector3.new(0, 1.2, 0.6), ZAR[3], 0, 14)

------------------------------------------------------------ jeden kadr
local function rysuj(t)
	efekty:ClearAllChildren()
	poswiaty:ClearAllChildren()
	local wDol = ustawKowala(t)
	local n = ileUderzen(t)
	local zar = math.clamp(n / #U, 0, 1)
	local final = t >= T
	local tw = t - T

	-- iskry z paleniska (tło, cały czas)
	for i = 1, 6 do
		local f = ((t * 0.35) + hasz(i)) % 1
		local p = SRODEK * Vector3.new(8.6 + (hasz(i + 9) - 0.5) * 3 + math.sin(t * 3 + i) * 0.3, 2.6 + f * 6, -1.1)
		kula(p, 0.16 * (1 - f) + 0.05, ISKRY[(i % 3) + 1], 0.1 + 0.6 * f, poswiaty)
	end
	swiatloPieca.Brightness = 0.8 + math.sin(t * 13) * 0.15 + math.sin(t * 29) * 0.12

	-- sztaba na kowadle: żarzy się z każdym uderzeniem i lekko spłaszcza
	if not final or tw < 0.12 then
		local kol = ZAR[1]
		local s = zar * (#ZAR - 1)
		local i0 = math.floor(s)
		local a = s - i0
		kol = ZAR[math.min(i0 + 1, #ZAR)]:Lerp(ZAR[math.min(i0 + 2, #ZAR)], a)
		local grub = 0.3 - 0.08 * zar
		local cf = CFrame.new(SZTABA_GORA - Vector3.new(0, grub / 2, 0)) * CFrame.Angles(0, math.rad(-20), 0)
		blok(cf, Vector3.new(1.4 + 0.3 * zar, grub, 0.5), kol, 0, efekty, Enum.Material.Neon)
		swiatloKowadla.Color = kol
		swiatloKowadla.Brightness = 0.6 + 1.6 * zar
	else
		swiatloKowadla.Brightness = 0
	end

	-- chmurka z „?” na sztabie (puchnie przy każdym trafieniu; w napięciu mieni się kolorami rzadkości)
	if not final then
		local wejscie = backOut(odc(t, 0.05, 0.5))
		local puch = 0
		for _, u in U do
			if t >= u and t - u < 0.18 then
				puch = math.max(puch, 1 - (t - u) / 0.18)
			end
		end
		local skala = wejscie * (0.75 + 0.05 * n + 0.18 * puch)
		local kolor, kolor2 = ROZ, ROZ_C
		local napiecie = odc(t, U[#U] + 0.1, T)
		if napiecie > 0 then
			local c = (t * 7) % 3
			local i0 = math.floor(c)
			kolor = RZADKOSCI[i0 + 1]:Lerp(RZADKOSCI[(i0 + 1) % 3 + 1], c - i0):Lerp(BIEL, 0.25)
			kolor2 = kolor:Lerp(CIEMNY, 0.18)
		end
		local srodek = SZTABA_GORA + Vector3.new(0, 0.35 * skala, 0)
		local KLEBY = { { 0, 0.2, 0, 1.2 }, { -0.62, 0, 0.05, 0.9 }, { 0.62, 0, 0.05, 0.95 }, { -0.3, 0.42, 0.1, 0.85 },
			{ 0.32, 0.44, 0.1, 0.8 }, { 0, -0.12, 0.25, 0.9 } }
		for i, k in KLEBY do
			local drz = math.sin(t * 5 + i) * 0.04
			kula(srodek + (doKamery(srodek).RightVector * k[1] + Vector3.new(0, k[2] + drz, 0) + (KAMERA - srodek).Unit * k[3]) * skala,
				k[4] * skala, if i % 2 == 0 then kolor2 else kolor, 0.08, efekty, Enum.Material.SmoothPlastic)
		end
		-- żar prześwituje przez chmurkę
		kula(srodek + (KAMERA - srodek).Unit * 0.5 * skala + Vector3.new(0, -0.15, 0), 0.6 * skala, ZAR[math.clamp(n, 1, 4)], 0.55, poswiaty)
		napis(srodek + (KAMERA - srodek).Unit * 0.9 * skala + Vector3.new(0, 0.12, 0), "?", 0.9 * skala + 0.15 * puch, BIEL)
		if napiecie > 0 then -- słup światła i linie pędu
			local h = 7
			krazek(CFrame.new(SZTABA_GORA + Vector3.new(0, h / 2, 0)), 0.9 + 0.1 * math.sin(t * 20), h,
				kolor, 1 - 0.22 * napiecie, poswiaty)
			for i = 1, 6 do
				local a = i * 1.05 + t * 2
				local f = ((t * 2.2) + hasz(i)) % 1
				local p = SZTABA_GORA + Vector3.new(math.cos(a) * 1.4, 0.4 + f * 4, math.sin(a) * 1.4)
				blok(CFrame.new(p), Vector3.new(0.07, 0.9, 0.07), BIEL, 0.15 + 0.6 * f, poswiaty)
			end
		end
	end

	-- trafienia: iskry-gwiazdki, pierścień, błysk, napis
	local function trafienie(u, nr, wielkie)
		local d = t - u
		local dlugo = if wielkie then 0.8 else 0.42
		if d < 0 or d > dlugo then
			return
		end
		local x = d / dlugo
		local P = SZTABA_GORA + Vector3.new(0, 0.1, 0)
		local ile = if wielkie then 16 else 9
		for i = 1, ile do
			local a = (i / ile) * math.pi * 2 + hasz(nr * 31 + i) * 0.6
			local v = (if wielkie then 7 else 4.2) * (0.6 + 0.6 * hasz(nr * 7 + i))
			local p = P + Vector3.new(math.cos(a) * v * d, (2.6 + 2 * hasz(i + nr)) * d * 2.2 - 9 * d * d, math.sin(a) * v * d * 0.6)
			local r = (if wielkie then 0.5 else 0.36) * (1 - x) + 0.08
			gwiazdka(p, r, ISKRY[(i % 3) + 1], a + t * 6, efekty)
		end
		pierscien(CFrame.new(P), 0.4 + (if wielkie then 3.2 else 1.6) * backOut(x), 0.12 * (1 - x) + 0.04, 0.06, 28, BIEL, x * 0.9, efekty)
		if d < 0.1 then
			gwiazdka(P + Vector3.new(0, 0.3, 0), (if wielkie then 2.6 else 1.5) * (1 - d / 0.1) + 0.3, ZLOTO_J, math.rad(45), poswiaty)
		end
		local strona = if nr % 2 == 0 then 1 else -1
		local pn = P + doKamery(P).RightVector * (1.4 * strona) + Vector3.new(0, 1.1 + d * 1.4, 0)
		local pop = backOut(odc(d, 0, 0.12))
		napis(pn, if wielkie then "KA-BLANG!" else NAPISY[(nr - 1) % #NAPISY + 1], (if wielkie then 2.6 else 1.25) * pop,
			if wielkie then ZLOTO else ZLOTO_J, strona * 8)
	end
	for i, u in U do
		trafienie(u, i, false)
	end
	trafienie(T, 99, true)

	-- linie pędu przy zamachu w dół
	if wDol then
		for i = 1, 4 do
			local p = SZTABA_GORA + doKamery(SZTABA_GORA).RightVector * (-0.6 + i * 0.3) + Vector3.new(0, 1.6 + (i % 2) * 0.3, 0)
			blok(CFrame.new(p), Vector3.new(0.06, 1.1, 0.06), BIEL, 0.2, poswiaty)
		end
	end

	-- finał: chmurka pęka, złoty rozbłysk, broń unosi się pionowo
	if final then
		local P = SZTABA_GORA + Vector3.new(0, 0.2, 0)
		for i = 1, 8 do -- kłęby chmurki rozlatują się
			local a = i / 8 * math.pi * 2
			local x = odc(tw, 0, 0.6)
			if x < 1 then
				kula(P + Vector3.new(math.cos(a) * 2.2 * x, 0.4 + math.sin(a) * 1.2 * x, 0.3), 0.7 * (1 - x) + 0.1, ROZ, 0.2 + 0.7 * x,
					efekty, Enum.Material.SmoothPlastic)
			end
		end
		local wej = backOut(odc(tw, 0.05, 0.55))
		local poz = P + Vector3.new(0, 0.5 + 2.1 * wej + math.sin(t * 2.6) * 0.07, 0)
		local tlo = doKamery(poz) * CFrame.new(0, 0, 1.0)
		local blysk = 1 - odc(tw, 0, 0.25)
		if blysk > 0 then
			kula(poz, 5 * blysk + 1, BIEL, 0.15 + 0.6 * (1 - blysk), poswiaty)
		end
		local zanik = odc(tw, 1.6, 2.5)
		if zanik < 1 then -- promienie
			for i = 0, 15 do
				local a = i / 16 * math.pi * 2 + tw * 0.25
				local dl = (if i % 2 == 0 then 4.2 else 2.8) * backOut(odc(tw, 0, 0.35))
				for s = 0, 2 do
					local r0 = 0.6 + s * dl / 3
					local w = (0.5 - s * 0.14)
					local srod = tlo * CFrame.Angles(0, 0, a) * CFrame.new(0, r0 + dl / 6, 0)
					blok(srod, Vector3.new(w, dl / 3 + 0.05, 0.05), if s == 0 then ZLOTO_J else ZLOTO, 0.15 + zanik * 0.8 + s * 0.12, poswiaty)
				end
			end
			krazek(tlo * CFrame.Angles(math.rad(90), 0, 0), 1.1 + 0.15 * math.sin(t * 9), 0.05, ZLOTO_J, 0.5 + 0.45 * zanik, poswiaty)
			pierscien(CFrame.new(KOWADLO + Vector3.new(0, 0.1, 0)), 1 + 5 * odc(tw, 0, 0.7), 0.18, 0.06, 36, ZLOTO_J,
				odc(tw, 0.2, 0.8), poswiaty)
		end
		for i = 1, 14 do -- gwiazdki krążą wokół broni
			local a = i / 14 * math.pi * 2 + tw * (0.6 + 0.3 * hasz(i))
			local r = 1.4 + 1.6 * hasz(i + 3) + 0.5 * odc(tw, 0, 0.5)
			local p = poz + doKamery(poz).RightVector * math.cos(a) * r + Vector3.new(0, math.sin(a) * r * 0.8, 0)
			gwiazdka(p, 0.32 + 0.22 * math.abs(math.sin(t * 5 + i)), if i % 3 == 0 then BIEL else ZLOTO_J, t * 2 + i, poswiaty)
		end
		bron:PivotTo(CFrame.lookAt(poz, Vector3.new(KAMERA.X, poz.Y, KAMERA.Z)) * CFrame.Angles(0, math.sin(t * 1.6) * 0.5, 0))
		hlBron.FillTransparency = 0.72 + 0.1 * math.sin(t * 4)
		swiatloKowadla.Color = ZLOTO
		swiatloKowadla.Brightness = 2.5 * (1 - 0.4 * odc(tw, 0.3, 1.5))
	else
		bron:PivotTo(UKRYTE)
		hlBron.FillTransparency = 1
	end
end

------------------------------------------------------------ tryby
if TRYB == "graj" then
	task.spawn(function()
		local kam = workspace.CurrentCamera
		local bazaKam = kam.CFrame
		local t0 = os.clock()
		while true do
			local t = os.clock() - t0
			if t > TK + 0.4 then
				break
			end
			rysuj(math.min(t, TK))
			-- wstrząs kamery przy trafieniach (mocniejszy przy finale)
			local wstrzas = 0
			for _, u in U do
				if t >= u and t - u < 0.14 then
					wstrzas = math.max(wstrzas, 0.07 * (1 - (t - u) / 0.14))
				end
			end
			if t >= T and t - T < 0.35 then
				wstrzas = math.max(wstrzas, 0.2 * (1 - (t - T) / 0.35))
			end
			kam.CFrame = bazaKam * CFrame.new((math.random() - 0.5) * wstrzas, (math.random() - 0.5) * wstrzas, 0)
			task.wait()
		end
		kam.CFrame = bazaKam
	end)
	return string.format("gra: scenka %.1f s, uderzeń %d", TK, #U)
end
rysuj(T_KADR)
local n = 0
for _, d in folder:GetDescendants() do
	if d:IsA("BasePart") then
		n += 1
	end
end
return string.format("kadr t=%.2f, części %d, uderzeń %d, trafienie %s", T_KADR, n, #U, tostring(SZTABA_GORA))
