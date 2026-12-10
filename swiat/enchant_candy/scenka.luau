--[[
	PODGLĄD scenki enchantu w stylu Candy Sky (Paweł 9.12.2026: „przerób naszą animację maga pod ten styl… nie
	dodawaj do gry, tylko zrób poglądową”). Nie jest częścią gry: uruchamia go swiat/enchant_candy/pokaz.py w trybie
	Edit przez Studio MCP (podstawia __TRYB__ i __T__). Wszystko trafia do Workspace/EnchantCandyPodglad/Scenka.

	Fazy jak w D-238 (scenka maga w grze, src/client/ScenkaMaga.luau), w stylu referencji
	assets/makiety/enchant-candy/00_referencja.jpg:
	  0–0,9 s     zapowiedź — mag unosi kostur, fioletowy wir ściąga się do kryształu, miecz opada nad krąg run;
	  0,9–2,3 s   kanał     — różowy promień z obwódką z kryształu w miecz, kulki energii po promieniu, runy z kręgu;
	  2,3–3,6 s   napięcie  — miecz staje pionowo i wiruje, trzy kule z ogonami krążą coraz ciaśniej, słup światła;
	  3,6 s–koniec wynik     — biały błysk, złoty rozbłysk z promieniami i gwiazdkami, miecz w złotej aurze, mag
	              pokazuje kciuk w górę.
	Wszystko liczone z czasu t (bez cząsteczek), więc każdy kadr da się zrobić zrzutem w trybie Edit.
	Mag: rig NPC Karola zbudowany jego RigNpc (Workspace/NpcGra/Moduly) — pozy przez C0 (w Edit Transform nie działa).
]]
local TRYB = "__TRYB__" -- "kadr" (jeden kadr w chwili T) albo "graj" (cała scenka w pętli w tle)
local T_KADR = __T__
local BRON = "__BRON__" -- id broni z ReplicatedStorage/BronieKlas; puste = kryształowy miecz z części

local SRODEK = CFrame.new(0, 400, 5600) -- to samo co PRZESUNIECIE w generuj.py
local KAMERA = SRODEK * Vector3.new(0.6, 6.6, 9.6)
local T1, T2, T3, TK = 0.9, 2.3, 3.6, 5.6

local CIEMNY = Color3.fromHex("3A1850")
local MAGENTA = Color3.fromHex("FF4FD8")
local FIOLET = Color3.fromHex("A65BFF")
local FIOLET_J = Color3.fromHex("E2C6FF")
local TURKUS = Color3.fromHex("5CF2FF")
local BIEL = Color3.new(1, 1, 1)
local ZLOTO = Color3.fromHex("FFC93C")
local ZLOTO_J = Color3.fromHex("FFF2B0")
local KULE = { Color3.fromHex("52E07A"), Color3.fromHex("FF6A3D"), Color3.fromHex("3FB8FF") }

local kontener = workspace:FindFirstChild("EnchantCandyPodglad")
assert(kontener and kontener:GetAttribute("Wygenerowane"), "brak kontenera EnchantCandyPodglad (zbuduj czesci.json)")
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
local hl = Instance.new("Highlight")
hl.Name = "ObrysEfektow"
hl.Adornee = efekty
hl.OutlineColor = CIEMNY
hl.OutlineTransparency = 0
hl.FillTransparency = 1
hl.DepthMode = Enum.HighlightDepthMode.Occluded
hl.Parent = folder

local function czesc(rodzic, ksztalt, cf, rozmiar, kolor, przezr)
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Material = Enum.Material.Neon
	p.Shape = ksztalt
	p.Size = rozmiar
	p.CFrame = cf
	p.Color = kolor
	p.Transparency = przezr or 0
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Parent = rodzic
	return p
end
local function kula(pos, d, kolor, przezr, rodzic)
	return czesc(rodzic or efekty, Enum.PartType.Ball, CFrame.new(pos), Vector3.new(d, d, d), kolor, przezr)
end
local function blok(cf, rozmiar, kolor, przezr, rodzic)
	return czesc(rodzic or efekty, Enum.PartType.Block, cf, rozmiar, kolor, przezr)
end
local function krazek(cf, r, grub, kolor, przezr, rodzic) -- płaski krążek w płaszczyźnie XZ ramki cf
	return czesc(rodzic or efekty, Enum.PartType.Cylinder, cf * CFrame.Angles(0, 0, math.rad(90)), Vector3.new(grub, 2 * r, 2 * r), kolor, przezr)
end
local function doKamery(pos)
	return CFrame.lookAt(pos, KAMERA) -- −Z ramki patrzy w kamerę
end
local gwiazdkiRodzic = nil
local function gwiazdka(pos, d, kolor, obrot) -- czteroramienna iskra zwrócona do kamery (bez ciemnego obrysu)
	local cf = doKamery(pos) * CFrame.Angles(0, 0, obrot or 0)
	for _, k in { { 0.22, 1 }, { 1, 0.22 } } do
		blok(cf, Vector3.new(d * k[1], d * k[2], 0.05), kolor, 0, gwiazdkiRodzic)
		blok(cf, Vector3.new(d * k[1] * 0.45, d * k[2] * 1.45, 0.05), kolor, 0.25, gwiazdkiRodzic)
	end
	kula(pos, d * 0.34, BIEL, 0, gwiazdkiRodzic)
end
local function pierscien(cf, r, szer, wys, n, kolor, przezr, rodzic) -- pierścień z odcinków w płaszczyźnie XZ ramki cf
	local dl = 2 * math.pi * r / n * 1.08
	for i = 0, n - 1 do
		local a = 2 * math.pi * i / n
		blok(cf * CFrame.new(r * math.cos(a), 0, r * math.sin(a)) * CFrame.Angles(0, -a, 0), Vector3.new(szer, wys, dl), kolor, przezr, rodzic)
	end
end
local function linia(p0, p1, szer, kolor, przezr, rodzic) -- płaska kreska między punktami (w płaszczyźnie poziomej)
	local d = (p1 - p0)
	return blok(CFrame.lookAt((p0 + p1) / 2, p1), Vector3.new(szer, 0.04, d.Magnitude), kolor, przezr, rodzic)
end
local function bezier(p0, c0, c1, p1, u)
	local a = 1 - u
	return p0 * (a * a * a) + c0 * (3 * a * a * u) + c1 * (3 * a * u * u) + p1 * (u * u * u)
end

------------------------------------------------------------ mag (rig NPC Karola)
local Mod = workspace:WaitForChild("NpcGra"):WaitForChild("Moduly")
local R = require(Mod.RigNpc)
local mag, uchwyt = R.zbuduj(require(Mod.Rigi.Rig_mag), nil, "Mag")
mag.Parent = folder
local MAG_POZ = SRODEK * Vector3.new(-3.4, 1.2, -2.4) -- na podeście za ladą
local MAG_CF = CFrame.lookAt(MAG_POZ, SRODEK * Vector3.new(3.0, 1.2, 7.5))
R.ustaw(uchwyt, MAG_CF)
local korzen = mag.PrimaryPart
local korzenCF = korzen.CFrame
local motory, bazaC0 = {}, {}
for _, d in mag:GetDescendants() do
	if d:IsA("Motor6D") then
		motory[d.Name] = d
		bazaC0[d.Name] = d.C0
	end
end
local krysztal = mag:FindFirstChild("Krysztal", true)
local hlMag = Instance.new("Highlight")
hlMag.Adornee = mag
hlMag.OutlineColor = CIEMNY
hlMag.FillTransparency = 1
hlMag.DepthMode = Enum.HighlightDepthMode.Occluded
hlMag.Parent = folder

-- pozy (stopnie; oś X: + = ramię do przodu i w górę) — z ScenkaMaga.luau, plus „kciuk”
local POZY = {
	spocz = { UpperTorso = { 0, 0, 0 }, Head = { 0, 0, 0 }, LeftUpperArm = { 0, 0, -6 }, LeftLowerArm = { 12, 0, 0 },
		LeftHand = { 0, 0, 0 }, RightUpperArm = { 10, 0, 8 }, RightLowerArm = { 80, 0, 0 }, RightHand = { 0, 0, 0 } },
	unies = { UpperTorso = { 7, 0, 0 }, Head = { 18, 0, 0 }, LeftUpperArm = { 128, 0, -30 }, LeftLowerArm = { 40, 0, 0 },
		LeftHand = { 0, 0, 0 }, RightUpperArm = { 140, 0, 12 }, RightLowerArm = { 15, 0, 0 }, RightHand = { -65, 0, 0 } },
	kanal = { UpperTorso = { -8, 0, 0 }, Head = { -14, 0, 0 }, LeftUpperArm = { 78, 0, -24 }, LeftLowerArm = { 24, 0, 0 },
		LeftHand = { 0, 0, 0 }, RightUpperArm = { 86, 0, -10 }, RightLowerArm = { 10, 0, 0 }, RightHand = { -21, 0, 0 } },
	napiecie = { UpperTorso = { -14, 0, 0 }, Head = { -18, 0, 0 }, LeftUpperArm = { 94, 0, -14 }, LeftLowerArm = { 8, 0, 0 },
		LeftHand = { 0, 0, 0 }, RightUpperArm = { 98, 0, -8 }, RightLowerArm = { 4, 0, 0 }, RightHand = { -32, 0, 0 } },
	szarp = { UpperTorso = { 9, 0, 0 }, Head = { 20, 0, 0 }, LeftUpperArm = { 150, 0, -36 }, LeftLowerArm = { 10, 0, 0 },
		LeftHand = { 0, 0, 0 }, RightUpperArm = { 160, 0, 10 }, RightLowerArm = { 6, 0, 0 }, RightHand = { -76, 0, 0 } },
	kciuk = { UpperTorso = { 5, 0, 0 }, Head = { 10, 0, 10 }, LeftUpperArm = { 62, 0, -32 }, LeftLowerArm = { 88, 0, 0 },
		LeftHand = { 0, 0, 0 }, RightUpperArm = { 14, 0, 10 }, RightLowerArm = { 70, 0, 0 }, RightHand = { 0, 0, 0 } },
}
local KOSCI = { "UpperTorso", "Head", "LeftUpperArm", "LeftLowerArm", "LeftHand", "RightUpperArm", "RightLowerArm", "RightHand" }
local KLUCZE = { { 0, "spocz" }, { 0.45, "unies" }, { 0.9, "unies" }, { 1.2, "kanal" }, { 2.3, "kanal" }, { 2.6, "napiecie" },
	{ 3.45, "napiecie" }, { 3.6, "szarp" }, { 3.75, "szarp" }, { 4.15, "kciuk" }, { 99, "kciuk" } }

local function ustawMaga(t)
	local a, b, w = KLUCZE[1], KLUCZE[1], 0
	for i = 1, #KLUCZE - 1 do
		if t >= KLUCZE[i][1] and t < KLUCZE[i + 1][1] then
			a, b = KLUCZE[i], KLUCZE[i + 1]
			w = gladko((t - a[1]) / (b[1] - a[1]))
			break
		end
	end
	for _, n in KOSCI do
		local pa, pb = POZY[a[2]][n], POZY[b[2]][n]
		local rx = pa[1] + (pb[1] - pa[1]) * w
		local ry = pa[2] + (pb[2] - pa[2]) * w
		local rz = pa[3] + (pb[3] - pa[3]) * w
		if n == "UpperTorso" then
			rx += math.sin(t * 2.2) * 1.2
		end
		if t > T1 and t < T2 and (n == "RightHand" or n == "LeftLowerArm") then
			rx += math.sin(t * 9) * 3
		elseif t > T2 and t < T3 then
			local x = odc(t, T2, T3)
			rx += math.sin(t * 61 + #n) * (1 + 3 * x)
		elseif t < T1 and n == "LeftLowerArm" then
			rx += math.sin(t * 14) * 8
		elseif t > 4.15 and n == "LeftLowerArm" then
			rx += math.sin(t * 7) * 4 -- kciuk podryguje
		end
		local m = motory[n]
		if m then
			m.C0 = bazaC0[n] * CFrame.fromOrientation(math.rad(rx), math.rad(ry), math.rad(rz))
		end
	end
	local h = 0
	if t > T3 + 0.2 then
		local tw = t - T3 - 0.2
		h = if tw < 0.9 then math.abs(math.sin(tw * math.pi / 0.45)) * 0.45 * (1 - tw / 0.9) else 0
	end
	korzen.CFrame = korzenCF + Vector3.new(0, h, 0)
end

------------------------------------------------------------ miecz (kryształowe ostrze jak na referencji, z części)
local miecz = Instance.new("Model")
miecz.Name = "Miecz"
local akc = BRON ~= "" and game:GetService("ReplicatedStorage"):FindFirstChild("BronieKlas")
akc = akc and akc:FindFirstChild(BRON)
if akc and akc:FindFirstChild("Handle") then
	-- prawdziwy model broni z gry: sama siatka, bez zaczepów i spawów akcesorium
	local h = akc.Handle:Clone()
	for _, d in h:GetDescendants() do
		if not d:IsA("SpecialMesh") and not d:IsA("SurfaceAppearance") then d:Destroy() end
	end
	h.Name = "Bron"
	h.Anchored, h.CanCollide, h.CanQuery, h.CanTouch, h.CastShadow = true, false, false, false, false
	local dl = math.max(h.Size.X, h.Size.Y, h.Size.Z)
	local skala = 3.3 / dl -- długość jak kryształowy miecz
	if math.abs(skala - 1) > 0.05 then h.Size = h.Size * skala end
	-- ostrze wzdłuż +Y jak w szablonach broni; ObrotImportu Y180 → przód siatki obrócony do kamery
	local obrot = if akc:GetAttribute("ObrotImportu") == "Y180" then CFrame.Angles(0, math.pi, 0) else CFrame.new()
	h.CFrame = CFrame.new(0, -0.15, 0) * obrot
	h.Parent = miecz
	miecz.WorldPivot = CFrame.new()
	miecz.Parent = folder
else
	local function p(nazwa, ksz, cf, rozm, kol, neon)
		local x = czesc(miecz, ksz, cf, rozm, kol, 0)
		x.Name = nazwa
		x.Material = if neon then Enum.Material.Neon else Enum.Material.SmoothPlastic
		return x
	end
	local B, K, C = Enum.PartType.Block, Enum.PartType.Ball, Enum.PartType.Cylinder
	p("Ostrze", B, CFrame.new(0, 0.3, 0), Vector3.new(0.56, 2.1, 0.14), Color3.fromHex("C4ECFF"))
	p("Czubek", B, CFrame.new(0, 1.35, 0) * CFrame.Angles(0, 0, math.rad(45)), Vector3.new(0.396, 0.396, 0.14), Color3.fromHex("C4ECFF"))
	p("Zbrocze", B, CFrame.new(0, 0.32, 0), Vector3.new(0.14, 1.85, 0.16), Color3.fromHex("86CFFF"))
	p("Blik", B, CFrame.new(-0.15, 0.55, 0.02), Vector3.new(0.07, 1.1, 0.14), BIEL)
	p("Jelec", B, CFrame.new(0, -0.84, 0), Vector3.new(1.3, 0.26, 0.26), ZLOTO)
	for _, x in { -0.7, 0.7 } do
		p("Jelec kulka", K, CFrame.new(x, -0.84, 0), Vector3.new(0.34, 0.34, 0.34), ZLOTO)
	end
	p("Klejnot", K, CFrame.new(0, -0.84, 0.1), Vector3.new(0.24, 0.24, 0.24), TURKUS, true)
	p("Rękojeść", C, CFrame.new(0, -1.25, 0) * CFrame.Angles(0, 0, math.rad(90)), Vector3.new(0.66, 0.22, 0.22), Color3.fromHex("7A4BD6"))
	p("Głowica", K, CFrame.new(0, -1.66, 0), Vector3.new(0.36, 0.36, 0.36), ZLOTO)
	miecz.WorldPivot = CFrame.new()
	miecz.Parent = folder
end
local hlMiecz = Instance.new("Highlight")
hlMiecz.OutlineColor = CIEMNY
hlMiecz.FillColor = MAGENTA
hlMiecz.FillTransparency = 1
hlMiecz.DepthMode = Enum.HighlightDepthMode.Occluded
hlMiecz.Adornee = miecz
hlMiecz.Parent = folder

local KRAG = SRODEK * CFrame.new(1.7, 3.88, 0.25) -- środek kręgu run na blacie
-- Światła stoją na stałe w folderze „Swiatla” kontenera (nie w „Scenka”, którą każdy kadr stawia od nowa): silnik
-- zapala nowe światło z opóźnieniem, więc odtwarzane w każdej klatce lampy dawały na filmie raz jasne, raz ciemne
-- klatki (Paweł 10.12: „epilepsja ze światła”). Kadr zmienia tylko jasność i kolor. Lighting gry bez zmian.
local swiatla = kontener:FindFirstChild("Swiatla")
if not swiatla then
	swiatla = Instance.new("Folder")
	swiatla.Name = "Swiatla"
	local swiatloCzaru = blok(KRAG + Vector3.new(0, 2, 0), Vector3.new(0.1, 0.1, 0.1), BIEL, 1, swiatla)
	swiatloCzaru.Name = "Swiatlo"
	local l0 = Instance.new("PointLight")
	l0.Range = 10 -- mały zasięg: światło czaru ma muskać ladę, nie zalewać całej ściany
	l0.Shadows = false
	l0.Brightness = 0
	l0.Parent = swiatloCzaru
	-- ciepłe światło sklepu
	for _, d in { { Vector3.new(-6, 9, 2), 0.35 }, { Vector3.new(6, 9, 2), 0.35 }, { Vector3.new(0, 7, 6), 0.25 } } do
		local lampa = blok(SRODEK * CFrame.new(d[1]), Vector3.new(0.1, 0.1, 0.1), BIEL, 1, swiatla)
		lampa.Name = "LampaSklepu"
		local l = Instance.new("PointLight")
		l.Color = Color3.fromHex("FFD49A")
		l.Brightness = d[2]
		l.Range = 22
		l.Shadows = false
		l.Parent = lampa
	end
	swiatla.Parent = kontener
end
local pl = swiatla.Swiatlo:FindFirstChildOfClass("PointLight") :: PointLight

local function ramkaMiecza(t)
	-- (pozycja środka, kąt ostrza w płaszczyźnie kamery: 0 = czubek w górę, obrót wokół pionu)
	local h, fi, spin = 0.9, math.rad(150), 0
	if t < T1 then
		local e = backOut(odc(t, 0.05, 0.85))
		h = 0.9 + 3.6 * (1 - e)
		fi = math.rad(150 + 25 * (1 - e))
	elseif t < T2 then
		local u = odc(t, T1, T2)
		h = 0.9 + 0.35 * u + math.sin(t * 5) * 0.06
		fi = math.rad(150 - 12 * u + math.sin(t * 7) * 3)
	elseif t < T3 then
		local u = odc(t, T2, T3)
		h = 1.25 + 1.0 * gladko(u * 2)
		fi = math.rad(150 * (1 - gladko(u * 2.2)))
		spin = (u * u) * 18
	else
		local u = odc(t, T3, T3 + 0.6)
		h = 2.25 + 0.25 * backOut(u) + math.sin(t * 2.6) * 0.08
		fi = 0
		spin = 18 + (t - T3) * 1.2
	end
	local pos = KRAG.Position + Vector3.new(0, h + 0.75, 0)
	local f = CFrame.lookAt(pos, Vector3.new(KAMERA.X, pos.Y, KAMERA.Z)) * CFrame.Angles(0, spin, 0) * CFrame.Angles(0, 0, fi)
	return f, pos
end

------------------------------------------------------------ jeden kadr
local function rysuj(t)
	efekty:ClearAllChildren()
	poswiaty:ClearAllChildren()
	ustawMaga(t)
	local mf, mpos = ramkaMiecza(t)
	miecz:PivotTo(mf)
	local kp = if krysztal then krysztal.Position else MAG_POZ + Vector3.new(1, 6, 0)
	pl.Brightness, pl.Color = 0, MAGENTA

	-- kryształ kostura: poświata i wir
	local ladow = if t < T1 then odc(t, 0.1, T1) elseif t < T3 then 1 else math.max(0, 1 - (t - T3) * 2)
	if ladow > 0 then
		kula(kp, 0.55 + 0.35 * ladow + math.sin(t * 6) * 0.04, if t < T3 then TURKUS else ZLOTO_J)
		if t < T1 + 0.3 then
			kula(kp, 0.9 + 0.7 * ladow, FIOLET_J, 0.8, poswiaty)
		end
	end
	if t < T1 + 0.2 then
		local u = odc(t, 0, T1 + 0.2)
		for i = 0, 11 do
			local a = t * 7.5 + i * 0.52
			local r = 1.7 * (1 - u) + 0.35
			local p = kp + Vector3.new(math.cos(a) * r, (i / 11 - 0.5) * 1.3 * (1 - u), math.sin(a) * r)
			kula(p, 0.24 - i * 0.008, if i % 3 == 0 then MAGENTA else FIOLET)
		end
		local ringCF = CFrame.new(kp) * CFrame.Angles(math.rad(70), t * 3, 0)
		pierscien(ringCF, 1.0 + 0.6 * (1 - u), 0.1, 0.06, 22, FIOLET, 0.1)
	end

	-- krąg run na blacie
	local wid = if t < T1 then gladko(odc(t, 0.15, 0.85)) elseif t < T3 + 0.4 then 1 else 1 - gladko(odc(t, T3 + 0.4, T3 + 1.2))
	if wid > 0.01 then
		local sc = 0.4 + 0.6 * backOut(math.min(1, wid * 1.2))
		local jas = if t > T1 and t < T3 then 1 else wid
		local cf = KRAG * CFrame.Angles(0, t * 0.7, 0)
		krazek(KRAG + Vector3.new(0, 0.02, 0), 2.05 * sc, 0.04, MAGENTA, 1 - 0.35 * jas, poswiaty)
		pierscien(cf + Vector3.new(0, 0.05, 0), 1.95 * sc, 0.14, 0.05, 40, MAGENTA, 1 - jas)
		pierscien(cf + Vector3.new(0, 0.05, 0), 1.45 * sc, 0.08, 0.05, 34, FIOLET_J, 1 - jas)
		for i = 0, 11 do -- znaki run między pierścieniami
			local a = 2 * math.pi * i / 12
			local c = cf * CFrame.new(1.7 * sc * math.cos(a), 0.06, 1.7 * sc * math.sin(a)) * CFrame.Angles(0, -a, 0)
			blok(c, Vector3.new(0.07, 0.04, 0.3 * sc), BIEL, 1 - jas)
			blok(c * CFrame.new(0, 0, 0.06) * CFrame.Angles(0, math.rad(45 + 30 * (i % 3)), 0), Vector3.new(0.06, 0.04, 0.2 * sc), BIEL, 1 - jas)
		end
		local pk = {}
		for i = 0, 4 do
			local a = 2 * math.pi * i / 5 + t * 0.7
			pk[i] = (KRAG * CFrame.new(1.4 * sc * math.cos(a), 0.07, 1.4 * sc * math.sin(a))).Position
		end
		for i = 0, 4 do
			linia(pk[i], pk[(i + 2) % 5], 0.07, MAGENTA, 1 - jas)
		end
		if t > T1 and t < T3 + 0.4 then
			pl.Brightness, pl.Color = 0.5 * jas, MAGENTA
		end
	end

	-- kanał: promień z kryształu w miecz, kulki energii, runy
	local kan = if t < T1 then 0 elseif t < T2 + 0.35 then gladko(odc(t, T1, T1 + 0.2)) * (1 - gladko(odc(t, T2, T2 + 0.35))) else 0
	if kan > 0.01 then
		local cel = mpos
		local kot = blok(CFrame.new(kp), Vector3.new(0.05, 0.05, 0.05), BIEL, 1, poswiaty)
		local a0 = Instance.new("Attachment")
		a0.Parent = kot
		a0.WorldCFrame = CFrame.fromMatrix(kp, Vector3.yAxis, Vector3.xAxis) -- oś załącznika (X) w górę: łuk promienia
		local a1 = Instance.new("Attachment")
		a1.Parent = kot
		a1.WorldCFrame = CFrame.fromMatrix(cel, Vector3.yAxis, Vector3.xAxis)
		local c0, c1 = kp + a0.WorldAxis * 2.2, cel - a1.WorldAxis * -2.2
		local puls = 1 + math.sin(t * 7) * 0.08
		for i, d in { { CIEMNY, 0.5, 0, 0 }, { MAGENTA, 0.36, 1, 0.4 }, { FIOLET_J, 0.17, 2, 0.6 }, { BIEL, 0.06, 3, 0.9 } } do
			local b = Instance.new("Beam")
			b.Attachment0, b.Attachment1 = a0, a1
			b.CurveSize0, b.CurveSize1 = 2.2, -2.2
			b.Color = ColorSequence.new(d[1])
			b.Transparency = NumberSequence.new(1 - kan)
			b.LightEmission = d[4]
			b.LightInfluence = 0
			b.FaceCamera = true
			b.Segments = 30
			b.Width0, b.Width1 = d[2] * puls, d[2] * puls * 0.55 -- zwęża się przy mieczu, żeby go nie zasłaniać
			b.ZOffset = d[3] * 0.01
			b.Parent = kot
		end
		for i = 0, 6 do -- kulki energii płynące po promieniu
			local u = ((t * 1.6) + i / 7) % 1
			kula(bezier(kp, c0, c1, cel, u), 0.26 + 0.08 * math.sin(i + t * 9), if i % 2 == 0 then BIEL else FIOLET_J)
		end
		kula(cel, 1.0 + 0.12 * math.sin(t * 6), MAGENTA, 0.6, poswiaty)
		for i = 0, 7 do -- runy wznoszące się wokół miecza
			local u = ((t - T1) * 0.55 + hasz(i)) % 1
			local a = i * 0.785 + t * 0.4
			local p = KRAG.Position + Vector3.new(math.cos(a) * 2.4, 0.4 + u * 3.6, math.sin(a) * 1.4)
			local d = 0.55 * math.sin(u * math.pi)
			if d > 0.08 then
				local cf = doKamery(p)
				local z = i % 3
				blok(cf, Vector3.new(0.09, d, 0.04), MAGENTA)
				if z == 0 then
					blok(cf * CFrame.new(d * 0.22, d * 0.22, 0) * CFrame.Angles(0, 0, math.rad(-45)), Vector3.new(0.08, d * 0.55, 0.04), MAGENTA)
				elseif z == 1 then
					blok(cf * CFrame.new(0, d * 0.25, 0) * CFrame.Angles(0, 0, math.rad(50)), Vector3.new(0.08, d * 0.7, 0.04), MAGENTA)
					blok(cf * CFrame.new(0, d * 0.25, 0) * CFrame.Angles(0, 0, math.rad(-50)), Vector3.new(0.08, d * 0.7, 0.04), MAGENTA)
				else
					blok(cf * CFrame.new(d * 0.2, 0, 0), Vector3.new(d * 0.45, 0.08, 0.04), MAGENTA)
					blok(cf * CFrame.new(d * 0.42, -d * 0.18, 0), Vector3.new(0.08, d * 0.4, 0.04), MAGENTA)
				end
			end
		end
		pl.Brightness = math.max(pl.Brightness, 0.7 * kan)
	end
	do
		if t > T1 and t < T3 then
			hlMiecz.FillColor = MAGENTA
			hlMiecz.FillTransparency = 0.78 + 0.08 * math.sin(t * (4 + 5 * odc(t, T1, T3)))
		elseif t >= T3 then
			hlMiecz.FillColor = ZLOTO
			hlMiecz.FillTransparency = (if akc then 0.78 else 0.6) + 0.1 * math.sin(t * 4) -- prawdziwa broń: kolory modelu mają być widać
		else
			hlMiecz.FillTransparency = 1
		end
	end

	-- napięcie: słup światła i kule z ogonami
	if t > T2 - 0.1 and t < T3 + 0.15 then
		local u = odc(t, T2 - 0.1, T3)
		local wys = 9 * gladko(u * 1.6)
		if wys > 0.2 then
			local srod = KRAG.Position + Vector3.new(0, wys / 2, 0)
			czesc(poswiaty, Enum.PartType.Cylinder, CFrame.new(srod) * CFrame.Angles(0, 0, math.rad(90)), Vector3.new(wys, 3.6, 3.6), FIOLET, 0.86)
			czesc(poswiaty, Enum.PartType.Cylinder, CFrame.new(srod) * CFrame.Angles(0, 0, math.rad(90)), Vector3.new(wys, 1.5, 1.5), FIOLET_J, 0.8)
			for i = 0, 7 do
				local a = i * 0.785 + t * 1.5
				local v = ((t * 2.2 + hasz(i + 3)) % 1)
				blok(CFrame.new(KRAG.Position + Vector3.new(math.cos(a) * 1.75, 0.5 + v * wys * 0.8, math.sin(a) * 1.75)), Vector3.new(0.08, 0.9, 0.08), BIEL, 0.1)
			end
		end
		local zbieg = gladko(odc(t, T3 - 0.25, T3))
		local r = (1.8 - 0.9 * u) * (1 - zbieg)
		local w = 4 + 14 * u * u
		local sr = mpos
		local nach = CFrame.Angles(math.rad(22), 0, math.rad(-12))
		for k = 1, 3 do
			local kol = KULE[k]
			for j = 0, 7 do
				local a = (t - T2) * w + (k - 1) * 2.094 - j * 0.16
				local p = sr + nach:VectorToWorldSpace(Vector3.new(math.cos(a) * r, 0, math.sin(a) * r))
				if j == 0 then
					kula(p, 0.82, kol)
					kula(p + Vector3.new(-0.14, 0.14, 0.16), 0.26, BIEL)
				else
					kula(p, 0.66 - j * 0.06, kol, 0.1 + j * 0.1, poswiaty)
				end
			end
		end
		pl.Brightness, pl.Color = 0.8, FIOLET
	end

	-- wynik: błysk, złoty rozbłysk, gwiazdki
	if t >= T3 then
		local tw = t - T3
		if tw < 0.35 then
			kula(mpos, 1 + tw * 22, BIEL, gladko(tw / 0.35), poswiaty)
		end
		local e = backOut(odc(tw, 0.05, 0.55))
		local tlo = doKamery(mpos) * CFrame.new(0, 0, 1.2) -- promienie tuż za mieczem
		local n = 16
		for i = 0, n - 1 do
			local a = 2 * math.pi * i / n + tw * 0.35
			local dl = (if i % 2 == 0 then 4.4 else 3.0) * e * (1 + 0.06 * math.sin(tw * 5 + i))
			if dl > 0.2 then
				local c = tlo * CFrame.Angles(0, 0, a)
				local kol = if i % 2 == 0 then ZLOTO else ZLOTO_J
				blok(c * CFrame.new(0, 0.8 + dl * 0.25, 0), Vector3.new(0.62, dl * 0.5, 0.04), kol, 0.25, poswiaty)
				blok(c * CFrame.new(0, 0.8 + dl * 0.62, 0), Vector3.new(0.34, dl * 0.34, 0.04), kol, 0.4, poswiaty)
				blok(c * CFrame.new(0, 0.8 + dl * 0.88, 0), Vector3.new(0.14, dl * 0.2, 0.04), kol, 0.55, poswiaty)
			end
		end
		krazek(tlo * CFrame.Angles(math.rad(90), 0, 0), 2.2 * e, 0.04, ZLOTO_J, 0.35, poswiaty)
		kula(mpos, 2.6 * e, ZLOTO_J, 0.6, poswiaty)
		-- fala uderzeniowa na blacie
		local fu = odc(tw, 0, 0.8)
		if fu < 1 then
			pierscien(KRAG + Vector3.new(0, 0.08, 0), 1 + 4.5 * gladko(fu), 0.16, 0.05, 48, ZLOTO, gladko(fu))
		end
		-- gwiazdki
		gwiazdkiRodzic = poswiaty
		for i = 0, 15 do
			local start = hasz(i) * 0.5
			local u = tw - start
			if u > 0 then
				local a = hasz(i + 20) * 2 * math.pi
				local rr = 1.6 + hasz(i + 40) * 2.8
				local p = mpos + doKamery(mpos):VectorToWorldSpace(Vector3.new(math.cos(a) * rr, math.sin(a) * rr * 0.8, 0.6))
				p += Vector3.new(0, u * 0.35, 0)
				local mig = 0.55 + 0.45 * math.abs(math.sin(u * 5 + i))
				gwiazdka(p, (0.45 + hasz(i + 60) * 0.5) * mig * math.min(1, u * 5), if i % 3 == 0 then BIEL else ZLOTO, math.rad(hasz(i + 80) * 40))
			end
		end
		pl.Brightness, pl.Color = 1.4 * (1 - 0.5 * odc(tw, 0.3, 1.5)), ZLOTO
	end
end

------------------------------------------------------------ start
if TRYB == "graj" then
	task.spawn(function()
		local t0 = os.clock()
		while folder.Parent do
			local t = os.clock() - t0
			if t > TK + 0.4 then
				rysuj(TK)
				break
			end
			rysuj(t)
			task.wait()
		end
	end)
	return "gra: scenka " .. TK .. " s"
end
rysuj(T_KADR)
local n = 0
for _, d in folder:GetDescendants() do
	if d:IsA("BasePart") then
		n += 1
	end
end
return string.format("kadr t=%.2f, części %d, miecz %s, kryształ %s", T_KADR, n, tostring(miecz ~= nil), tostring(krysztal ~= nil))
