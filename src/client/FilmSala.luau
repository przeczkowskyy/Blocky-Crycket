--!nonstrict
--[[
	FilmSala — scenografia filmu otwarcia (ModuleScript; używa jej FilmWstepu): sala tronowa czarnoksiężnika z komiksu
	„Zero to Hero” (gotyckie okno z księżycem, tron z czarnych kryształów, fioletowe pochodnie, złota klatka), turkusowy
	wir i portal nad miasteczkiem. Wszystko powstaje u gracza, daleko od mapy, na czas filmu.

		S.sala(rodzic, O) → sala   O = podłoga u stóp schodów, tron w stronę −Z; pola: tron, klatka, drzwi…, krok(t),
		                           krag(u, kolor) — świetlny krąg pod bohaterem, dziura(u) — otwarty portal w podłodze
		S.tunel(rodzic, O, dl) → { krok(t) }          wir, którym bohater spada (oś Y)
		S.portal(rodzic) → { ustaw(cf, średnica, t) } tarcza wiru na niebie
		S.nastroj("sala" | "salaTyl" | "wir" | nil)   światło tylko u tego gracza; nil oddaje ustawienia miejsca
		S.efekty(kamera) → { barwa, blask, glebia }    efekty obrazu na kamerze (nie w Lighting)
]]
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")
local A = require(script.Parent:WaitForChild("FilmAktorzy")) :: any

local S = {}
S.ZNAK = 8 -- z miejsca, w którym bohater staje (krąg i portal w podłodze)

S.OBRAZY = {
	poswiata = "rbxassetid://96899279047882",
	krag = "rbxassetid://81203021239702",
	wir = "rbxassetid://140277214440126",
	smuga = "rbxassetid://95807552731007",
}
local OGIEN = "rbxasset://textures/particles/fire_main.dds"
local DYM = "rbxasset://textures/particles/smoke_main.dds"
local ISKRY = "rbxasset://textures/particles/sparkles_main.dds"
local BIEL = Color3.new(1, 1, 1)
local FIOLET = Color3.fromRGB(196, 84, 255)
local ZIELEN = Color3.fromRGB(92, 255, 110)
local ZLOTO = Color3.fromRGB(232, 172, 64)
local TURKUS = Color3.fromRGB(72, 232, 220)
local UP = Vector3.yAxis

local rgb = Color3.fromRGB
local function nk(t: number, v: number): NumberSequenceKeypoint
	return NumberSequenceKeypoint.new(t, v)
end
local function losowy(ziarno: number): Random
	return Random.new(ziarno)
end

------------------------------------------------------------------ światło miejsca: zapisane, zmienione tylko u gracza, oddane
-- Lampy w miejscu świecą dookoła i bez cieni, więc obraz buduje „słońce”: kierunek z pory dnia i szerokości geograficznej.
-- "sala" = księżyc przez okno za tronem (kontra dla czarnoksiężnika), "salaTyl" = zza bohatera, od drzwi.
local NASTROJE: { [string]: any } = {
	sala = { ClockTime = 12.6, GeographicLatitude = -31, Brightness = 1.6, Ambient = rgb(38, 34, 54), OutdoorAmbient = rgb(28, 26, 42), EnvironmentDiffuseScale = 0.05,
		EnvironmentSpecularScale = 0.25, ExposureCompensation = 0, ColorShift_Top = Color3.new(0, 0, 0), ColorShift_Bottom = Color3.new(0, 0, 0) },
	wir = { ClockTime = 14, GeographicLatitude = 20, Brightness = 0.5, Ambient = rgb(112, 132, 138), OutdoorAmbient = rgb(112, 132, 138), EnvironmentDiffuseScale = 0.4,
		EnvironmentSpecularScale = 0.4, ExposureCompensation = 0, ColorShift_Top = Color3.new(0, 0, 0), ColorShift_Bottom = Color3.new(0, 0, 0) },
}
NASTROJE.salaTyl = table.clone(NASTROJE.sala)
NASTROJE.salaTyl.ClockTime, NASTROJE.salaTyl.GeographicLatitude, NASTROJE.salaTyl.Brightness = 13, 60, 1.5
local zapisane: any = nil
function S.nastroj(nazwa: string?)
	local L = Lighting :: any
	if nazwa then
		if not zapisane then
			zapisane = { pola = {}, dzieci = {} }
			for k in NASTROJE.sala do
				zapisane.pola[k] = L[k]
			end
		end
		for k, v in NASTROJE[nazwa] do
			L[k] = v
		end
		for _, d in Lighting:GetChildren() do
			if d:IsA("Atmosphere") or d:IsA("PostEffect") then
				table.insert(zapisane.dzieci, d)
				d.Parent = nil
			end
		end
	elseif zapisane then
		for k, v in zapisane.pola do
			L[k] = v
		end
		for _, d in zapisane.dzieci do
			pcall(function()
				d.Parent = Lighting
			end)
		end
		zapisane = nil
	end
end

function S.efekty(kamera: Camera): any
	local b = Instance.new("ColorCorrectionEffect")
	b.Name = "FilmBarwa"
	local bl = Instance.new("BloomEffect")
	bl.Name, bl.Intensity, bl.Size, bl.Threshold = "FilmBlask", 0.32, 22, 2
	bl.Enabled = false
	local g = Instance.new("DepthOfFieldEffect")
	g.Name, g.FarIntensity, g.NearIntensity, g.FocusDistance, g.InFocusRadius = "FilmGlebia", 0, 0, 20, 20
	g.Enabled = false
	local e = { barwa = b, blask = bl, glebia = g }
	for _, x in e do
		(x :: Instance).Parent = kamera
	end
	function e.koniec()
		for _, x in { b, bl, g } do
			x:Destroy()
		end
	end
	return e
end

------------------------------------------------------------------ drobiazgi scenografii
-- świecąca plama / krąg na niewidocznej płytce (twarz: Top, Bottom, Front…); obraz bez wpływu świateł
function S.plama(rodzic: Instance, obraz: string, rozmiar: Vector2, kolor: Color3, przezr: number, strona: Enum.NormalId?, jasnosc: number?): any
	local p = A.czesc(rodzic, "Swiatlo", Vector3.new(rozmiar.X, 0.05, rozmiar.Y), kolor)
	if strona == Enum.NormalId.Front or strona == Enum.NormalId.Back then
		p.Size = Vector3.new(rozmiar.X, rozmiar.Y, 0.05)
	end
	p.Transparency = 1
	local g = Instance.new("SurfaceGui")
	g.Face = strona or Enum.NormalId.Top
	g.SizingMode = Enum.SurfaceGuiSizingMode.FixedSize
	g.CanvasSize = Vector2.new(512, 512)
	g.LightInfluence, g.Brightness = 0, jasnosc or 1.5
	g.Adornee = p
	g.Parent = p
	local i = Instance.new("ImageLabel")
	i.BackgroundTransparency, i.AnchorPoint = 1, Vector2.new(0.5, 0.5)
	i.Position, i.Size = UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1, 1)
	i.Image, i.ImageColor3, i.ImageTransparency = obraz, kolor, przezr
	i.Parent = g
	return { czesc = p, gui = g, obraz = i }
end

local function emiter(rodzic: Instance, w: { [string]: any }): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	for k, v in w do
		(e :: any)[k] = v
	end
	e.LightInfluence = w.LightInfluence or 0
	e.Parent = rodzic
	return e
end
S.emiter = emiter

-- kolec: dwa kliny plecami do siebie — czarny kryształ o wysokości h, stoi na punkcie cf (oś Y w górę)
local function kolec(rodzic: Instance, cf: CFrame, h: number, szer: number, gr: number, kolor: Color3, mat: Enum.Material?)
	for _, zn in { -1, 1 } do
		local k = A.klin(rodzic, "Kolec", Vector3.new(gr, h, szer / 2), if zn > 0 then kolor else kolor:Lerp(BIEL, 0.06), mat)
		k.Reflectance = if mat == Enum.Material.Neon then 0 else 0.06
		k.CFrame = cf * CFrame.new(zn * szer / 4, h / 2, 0) * CFrame.Angles(0, -zn * math.pi / 2, 0)
	end
end

------------------------------------------------------------------ sala tronowa
function S.sala(rodzic: Instance, O: CFrame): any
	local m = Instance.new("Model")
	m.Name = "SalaTronowa"
	m.Parent = rodzic
	local sala: any = { model = m, O = O, ognie = {}, czas = 0 }
	local los = losowy(7)
	local licznik = 0
	local function cz(nazwa: string, x: number, y: number, z: number, sx: number, sy: number, sz: number, kolor: Color3, mat: Enum.Material?, obr: CFrame?, ksz: Enum.PartType?): Part
		local p = A.czesc(m, nazwa, Vector3.new(sx, sy, sz), kolor, mat, ksz)
		p.CFrame = O * CFrame.new(x, y, z) * (obr or CFrame.identity)
		p.CastShadow = true
		licznik += 1
		if licznik % 90 == 0 then
			RunService.Heartbeat:Wait() -- budowa w kawałkach: komiks na ekranie się nie zacina
		end
		return p
	end
	local function klin(nazwa: string, x: number, y: number, z: number, sx: number, sy: number, sz: number, kolor: Color3, obr: CFrame): WedgePart
		local p = A.klin(m, nazwa, Vector3.new(sx, sy, sz), kolor, Enum.Material.Slate)
		p.CFrame = O * CFrame.new(x, y, z) * obr
		p.CastShadow = true
		return p
	end
	local KAMIEN, KAMIEN2, SCIANA = rgb(86, 78, 112), rgb(70, 62, 94), rgb(44, 38, 62)
	local SLATE = Enum.Material.Slate
	-- podłoga z płyt, pod nią ciemność
	cz("Podloze", 0, -1.2, 8, 46, 2, 64, rgb(20, 16, 30))
	for ix = -3, 3 do
		for iz = -1, 5 do
			local j = los:NextNumber(0.86, 1.08)
			cz("Plyta", ix * 6, -0.24 + los:NextNumber(0, 0.05), 3 + iz * 6, 5.86, 0.5, 5.86, rgb(74 * j, 68 * j, 98 * j), SLATE)
		end
	end
	-- schody: 10 stopni (0,6 w górę, 1 w głąb), boki i dywan
	for i = 1, 10 do
		cz("Stopien", 0, 0.6 * i - 0.3, -3.5 - i - 0.35, 15, 0.6, 1.9, if i % 2 == 0 then KAMIEN else KAMIEN2, SLATE)
		cz("Dywan", 0, 0.6 * i + 0.02, -3.5 - i + 0.06, 4.6, 0.08, 1.12, rgb(104, 26, 74), Enum.Material.Fabric)
		cz("DywanPion", 0, 0.6 * i - 0.27, -3.5 - i + 0.62, 4.6, 0.6, 0.08, rgb(84, 20, 62), Enum.Material.Fabric)
		for _, zn in { -1, 1 } do
			cz("DywanBrzeg", zn * 2.42, 0.6 * i + 0.03, -3.5 - i + 0.06, 0.24, 0.09, 1.12, ZLOTO, Enum.Material.Metal)
		end
	end
	cz("DywanPodloga", 0, 0.06, 12, 4.6, 0.08, 31, rgb(104, 26, 74), Enum.Material.Fabric)
	for _, zn in { -1, 1 } do
		cz("DywanBrzeg", zn * 2.42, 0.07, 12, 0.24, 0.09, 31, ZLOTO, Enum.Material.Metal)
		local kat = math.atan2(6, 10)
		cz("Porecz", zn * 8.2, 3.5, -8.9, 1.5, 1.3, 12.6, KAMIEN2, SLATE, CFrame.Angles(kat, 0, 0))
		cz("Slupek", zn * 8.2, 1.5, -3.1, 2.1, 3.0, 2.1, KAMIEN, SLATE)
		cz("SlupekGora", zn * 8.2, 3.2, -3.1, 2.5, 0.5, 2.5, KAMIEN2, SLATE)
		for i = 1, 3 do
			kolec(m, O * CFrame.new(zn * (8.2 + (i - 2) * 0.55), 3.3, -3.1) * CFrame.Angles(0, los:NextNumber(0, 3), math.rad((2 - i) * 12 * zn)), 1.5 + (i % 2) * 1.0, 0.9, 0.5, rgb(40, 32, 58))
		end
	end
	-- podwyższenie tronu
	cz("Podwyzszenie", -14.6, 3, -23, 14, 6, 18.4, SCIANA, SLATE)
	cz("Podwyzszenie", 14.6, 3, -23, 14, 6, 18.4, SCIANA, SLATE)
	cz("Podwyzszenie", 0, 3, -23.4, 15.4, 5.98, 17.5, SCIANA, SLATE)
	for ix = -3, 3 do
		for iz = 0, 2 do
			local j = los:NextNumber(0.86, 1.08)
			cz("PlytaTronu", ix * 6, 6.02, -17.2 - iz * 5.6, 5.88, 0.16, 5.48, rgb(74 * j, 66 * j, 98 * j), SLATE)
		end
	end
	-- kolumny i łuki
	for _, z in { 30, 18, 6, -6, -18.5 } do
		local y0 = if z < -14 then 6 else 0
		for _, zn in { -1, 1 } do
			local x = zn * 12.6
			cz("KolumnaDol", x, y0 + 0.7, z, 4.4, 1.4, 4.4, KAMIEN2, SLATE)
			cz("KolumnaDol2", x, y0 + 1.7, z, 3.7, 0.7, 3.7, KAMIEN, SLATE)
			cz("Kolumna", x, (y0 + 2 + 16.4) / 2, z, 16.4 - y0 - 2, 2.7, 2.7, KAMIEN, SLATE, CFrame.Angles(0, 0, math.pi / 2), Enum.PartType.Cylinder)
			for _, d in { { 0.95, 0.55 }, { -0.95, 0.55 }, { 0.55, -0.95 }, { -0.55, -0.95 } } do -- służki: cieńsze wałki przy trzonie
				cz("Sluzka", x + d[1] * 1.25, (y0 + 2 + 16.4) / 2, z + d[2] * 1.25, 16.4 - y0 - 2, 0.7, 0.7, KAMIEN2, SLATE, CFrame.Angles(0, 0, math.pi / 2), Enum.PartType.Cylinder)
			end
			cz("Glowica", x, 16.7, z, 3.9, 0.8, 3.9, KAMIEN, SLATE)
			cz("Glowica2", x, 17.5, z, 4.7, 0.8, 4.7, KAMIEN2, SLATE)
			-- połówka ostrołuku do środka nawy
			local R, xs = 17, zn * (12.6 - 17)
			local pop: Vector3? = nil
			for i = 0, 6 do
				local kat = math.rad(i * 75 / 6)
				local pkt = Vector3.new(xs + zn * R * math.cos(kat), 17.9 + R * math.sin(kat), z)
				if zn * pkt.X < 0 then
					break
				end
				if pop then
					local d = pkt - pop
					local s = (pkt + pop) / 2
					cz("Luk", s.X, s.Y, s.Z, d.Magnitude + 0.5, 1.5, 1.9, KAMIEN2, SLATE, CFrame.Angles(0, 0, math.atan2(d.Y, d.X)))
				end
				pop = pkt
			end
		end
	end
	-- ściany boczne, tylna z wielkim ostrołukowym oknem, sufit
	for _, zn in { -1, 1 } do
		cz("Sciana", zn * 22, 18, 3, 2, 40, 72, SCIANA, SLATE)
		cz("ScianaTyl", zn * 15, 18, -31.5, 14, 40, 2, SCIANA, SLATE)
		cz("ScianaTylGora", zn * 4, 36, -31.5, 8.1, 8, 2, SCIANA, SLATE)
		klin("Ostroluk", zn * 6.1, 24.2, -31.5, 2, 7.4, 3.9, SCIANA, CFrame.Angles(0, zn * math.pi / 2, 0) * CFrame.Angles(math.pi, 0, 0))
		klin("Ostroluk", zn * 2.1, 29.6, -31.5, 2, 5.0, 4.3, SCIANA, CFrame.Angles(0, zn * math.pi / 2, 0) * CFrame.Angles(math.pi, 0, 0))
		cz("OstrolukBok", zn * 6.1, 30, -31.5, 4.0, 4.4, 2, SCIANA, SLATE)
		cz("RamaOkna", zn * 7.9, 14.5, -30.2, 1.0, 13.2, 1.2, KAMIEN, SLATE)
		cz("RamaLuk", zn * 6.0, 24.3, -30.2, 0.9, 8.6, 1.2, KAMIEN, SLATE, CFrame.Angles(0, 0, zn * math.rad(27)))
		cz("RamaLuk", zn * 2.1, 29.7, -30.2, 0.9, 6.8, 1.2, KAMIEN, SLATE, CFrame.Angles(0, 0, zn * math.rad(41)))
		cz("Szpros", zn * 2.6, 17.5, -30.8, 0.42, 21, 0.5, rgb(28, 22, 42), SLATE)
	end
	cz("ParapetOkna", 0, 7.6, -30.4, 17, 1.2, 2.2, KAMIEN, SLATE)
	cz("Szpros", 0, 18, -30.8, 15.4, 0.42, 0.5, rgb(28, 22, 42), SLATE)
	cz("Sufit", 0, 39, 2, 46, 2, 76, rgb(14, 11, 22))
	-- niebo za oknem: gradient, wielki księżyc, chmury
	do
		local p = cz("Niebo", 0, 20, -34, 24, 28, 0.2, rgb(60, 36, 110))
		p.CastShadow = false
		local g = Instance.new("SurfaceGui")
		g.Face, g.SizingMode, g.CanvasSize = Enum.NormalId.Back, Enum.SurfaceGuiSizingMode.FixedSize, Vector2.new(600, 700)
		g.LightInfluence, g.Brightness = 0, 1.25
		g.Parent = p
		local t = Instance.new("Frame")
		t.Size, t.BorderSizePixel, t.BackgroundColor3 = UDim2.fromScale(1, 1), 0, BIEL
		t.Parent = g
		local u = Instance.new("UIGradient")
		u.Rotation = 90
		u.Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, rgb(28, 20, 66)), ColorSequenceKeypoint.new(0.45, rgb(104, 60, 176)),
			ColorSequenceKeypoint.new(0.8, rgb(84, 190, 130)), ColorSequenceKeypoint.new(1, rgb(150, 255, 170)) })
		u.Parent = t
		local function krag(x: number, y: number, r: number, kolor: Color3, przezr: number, obraz: string?)
			local i: any = Instance.new(if obraz then "ImageLabel" else "Frame")
			i.AnchorPoint, i.Position, i.Size = Vector2.new(0.5, 0.5), UDim2.fromOffset(x, y), UDim2.fromOffset(r * 2, r * 2)
			i.BorderSizePixel, i.ZIndex = 0, 3
			if obraz then
				i.BackgroundTransparency, i.Image, i.ImageColor3, i.ImageTransparency = 1, obraz, kolor, przezr
			else
				i.BackgroundColor3, i.BackgroundTransparency = kolor, przezr
				local c = Instance.new("UICorner")
				c.CornerRadius = UDim.new(0.5, 0)
				c.Parent = i
			end
			i.Parent = g
		end
		krag(300, 250, 260, rgb(226, 200, 255), 0.25, S.OBRAZY.poswiata)
		krag(300, 250, 104, rgb(255, 244, 222), 0)
		krag(268, 222, 20, rgb(232, 214, 200), 0)
		krag(338, 282, 28, rgb(232, 214, 200), 0)
		krag(322, 204, 11, rgb(232, 214, 200), 0)
	end
	-- tron: podest, siedzisko, wachlarz czarnych kryształów
	local T = O * CFrame.new(0, 6.1, -21)
	sala.tron = T
	local CZERN, CZERN2 = rgb(44, 36, 62), rgb(58, 46, 84)
	cz("PodestTronu", 0, 6.35, -20.4, 9.4, 0.5, 7.4, KAMIEN, SLATE)
	cz("PodestTronu2", 0, 6.85, -20.8, 7.6, 0.5, 6.0, KAMIEN2, SLATE)
	cz("Siedzisko", 0, 7.95, -21.4, 4.4, 1.8, 3.4, CZERN)
	cz("Poduszka", 0, 8.95, -21.3, 3.7, 0.3, 3.1, rgb(112, 34, 130), Enum.Material.Fabric)
	cz("Oparcie", 0, 11.6, -23.3, 4.6, 6.0, 0.9, CZERN)
	for _, zn in { -1, 1 } do
		cz("Podlokietnik", zn * 2.75, 9.3, -21.3, 1.0, 0.8, 3.6, CZERN2)
		cz("PodlokietnikDol", zn * 2.75, 8.1, -21.3, 0.8, 2.0, 3.0, CZERN)
		kolec(m, O * CFrame.new(zn * 2.75, 9.5, -19.7) * CFrame.Angles(math.rad(14), 0, math.rad(-zn * 8)), 1.7, 0.8, 0.5, rgb(150, 70, 255), Enum.Material.Neon)
	end
	for i = -5, 5 do
		local kat = i * 13
		local h = 10.6 - math.abs(i) * 1.02 + (if i % 2 == 0 then 1.3 else -0.5)
		kolec(m, O * CFrame.new(i * 0.72, 8.6, -23.9 + math.abs(i) * 0.06) * CFrame.Angles(math.rad(4), math.rad(-i * 5), math.rad(-kat)), h, 2.2, 0.9, if i % 2 == 0 then CZERN else CZERN2)
		if i % 2 ~= 0 then
			kolec(m, O * CFrame.new(i * 0.9, 9.0, -23.3) * CFrame.Angles(math.rad(6), math.rad(-i * 5), math.rad(-kat - 4)), h * 0.5, 1.0, 0.5, rgb(122, 50, 220), Enum.Material.Neon)
		end
	end
	for i = 1, 16 do -- kryształy u stóp ścian i przy tronie
		local zn = if i % 2 == 0 then 1 else -1
		local z = if i <= 6 then -18 - i * 1.5 else 34 - i * 2.4
		local x = if i <= 6 then zn * los:NextNumber(7.5, 10) else zn * los:NextNumber(15.5, 18)
		local y = if z < -14 then 6 else 0
		for j = 1, 3 do
			kolec(m, O * CFrame.new(x + (j - 2) * 0.8, y, z + los:NextNumber(-0.5, 0.5)) * CFrame.Angles(0, los:NextNumber(0, 3), math.rad(los:NextNumber(-24, 24))),
				los:NextNumber(1.4, 4.2), los:NextNumber(0.9, 1.5), 0.6, if j == 2 and i % 3 == 0 then rgb(138, 58, 240) else CZERN, if j == 2 and i % 3 == 0 then Enum.Material.Neon else nil)
		end
	end
	-- drzwi za bohaterem: uchylone, za nimi zimne światło
	for _, zn in { -1, 1 } do
		cz("ScianaDrzwi", zn * 13.4, 18, 37, 18.6, 40, 2, SCIANA, SLATE)
		cz("OdrzwiaBok", zn * 4.9, 7, 36.2, 1.4, 14, 1.6, KAMIEN, SLATE)
		local s = CFrame.new(zn * 4.2, 0, 36.6) * CFrame.Angles(0, zn * math.rad(74), 0) -- skrzydło na zawiasie, otwarte do środka: światło za plecami bohatera
		local d = cz("Skrzydlo", 0, 0, 0, 4.1, 13.4, 0.5, rgb(64, 46, 58), Enum.Material.WoodPlanks)
		d.CFrame = O * s * CFrame.new(-zn * 2.05, 6.7, 0)
		for _, y in { 2.4, 7, 11.4 } do
			local b = cz("Okucie", 0, 0, 0, 4.2, 0.5, 0.64, rgb(42, 38, 54), Enum.Material.Metal)
			b.CFrame = O * s * CFrame.new(-zn * 2.05, y, 0)
		end
	end
	cz("ScianaDrzwiGora", 0, 26, 37, 9, 24, 2, SCIANA, SLATE)
	cz("Nadproze", 0, 14.3, 36.2, 11.4, 1.4, 1.8, KAMIEN, SLATE)
	local blask = cz("BlaskDrzwi", 0, 7, 39.4, 9, 14, 0.3, rgb(96, 140, 210), Enum.Material.Neon)
	blask.CastShadow = false
	local sm = S.plama(m, S.OBRAZY.poswiata, Vector2.new(9, 30), rgb(176, 226, 255), 0.42, Enum.NormalId.Top, 1)
	sm.czesc.CFrame = O * CFrame.new(0, 0.16, 27)
	for i = 1, 2 do -- słup światła w szparze
		local sl = S.plama(m, S.OBRAZY.poswiata, Vector2.new(9 + i * 5, 24), rgb(176, 226, 255), 0.55, Enum.NormalId.Front, 1)
		sl.czesc.CFrame = O * CFrame.new(0, 7.5, 35.4 - i * 1.4)
	end
	-- pochodnie na kolumnach
	local function pochodnia(x: number, y: number, z: number, zn: number, moc: number)
		cz("Uchwyt", x, y - 0.5, z, 0.9, 0.3, 0.3, rgb(40, 34, 50), Enum.Material.Metal)
		cz("Czasza", x - zn * 0.55, y, z, 0.5, 1.1, 1.1, rgb(56, 46, 70), Enum.Material.Metal, CFrame.Angles(0, 0, math.pi / 2), Enum.PartType.Cylinder)
		cz("Trzon", x - zn * 0.55, y - 0.8, z, 1.3, 0.36, 0.36, rgb(40, 34, 50), Enum.Material.Metal, CFrame.Angles(0, 0, math.pi / 2), Enum.PartType.Cylinder)
		local zar = cz("Zar", x - zn * 0.55, y + 0.5, z, 0.62, 0.62, 0.62, rgb(255, 170, 255), Enum.Material.Neon, nil, Enum.PartType.Ball)
		zar.CastShadow = false
		emiter(zar, { Texture = OGIEN, Rate = 26, Lifetime = NumberRange.new(0.45, 0.85), Speed = NumberRange.new(2.2, 4), SpreadAngle = Vector2.new(9, 9),
			Size = NumberSequence.new({ nk(0, 1.5), nk(0.35, 1.75), nk(1, 0.2) }), Transparency = NumberSequence.new({ nk(0, 0.15), nk(0.6, 0.35), nk(1, 1) }),
			Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, rgb(255, 214, 255)), ColorSequenceKeypoint.new(0.3, rgb(240, 110, 255)), ColorSequenceKeypoint.new(1, rgb(110, 30, 220)) }),
			LightEmission = 1, Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-60, 60), Acceleration = UP * 2.5 })
		emiter(zar, { Texture = ISKRY, Rate = 4, Lifetime = NumberRange.new(0.9, 1.6), Speed = NumberRange.new(2, 4.5), SpreadAngle = Vector2.new(26, 26),
			Size = NumberSequence.new({ nk(0, 0.22), nk(1, 0) }), Color = ColorSequence.new(rgb(255, 170, 255)), LightEmission = 1, Drag = 1, Acceleration = UP * 2 })
		local l = Instance.new("PointLight")
		l.Color, l.Range, l.Brightness = rgb(208, 124, 255), 15, moc
		l.Parent = zar
		table.insert(sala.ognie, { l = l, moc = moc, faza = los:NextNumber(0, 9) })
	end
	for _, zn in { -1, 1 } do
		for _, z in { 18, 6, -6 } do
			pochodnia(zn * (12.6 - 1.75), 7.2, z, zn, 0.66)
		end
		pochodnia(zn * (12.6 - 1.75), 12.6, -18.5, zn, 0.62)
	end
	-- mgła: zielona na schodach, fioletowa przy podłodze
	local function mgla(x: number, y: number, z: number, sx: number, sz: number, kolor: Color3, ile: number, przezr: number)
		local p = cz("Mgla", x, y, z, sx, 0.5, sz, kolor)
		p.Transparency, p.CastShadow = 1, false
		emiter(p, { Texture = DYM, Rate = ile, Lifetime = NumberRange.new(5, 8), Speed = NumberRange.new(0.2, 0.7), SpreadAngle = Vector2.new(180, 30),
			Size = NumberSequence.new({ nk(0, 4), nk(0.5, 7.5), nk(1, 9) }), Transparency = NumberSequence.new({ nk(0, 1), nk(0.25, przezr), nk(0.7, przezr), nk(1, 1) }),
			Color = ColorSequence.new(kolor), LightEmission = 0.35, LightInfluence = 0.2, Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-8, 8) }):Emit(math.floor(ile * 4))
	end
	mgla(0, 6.3, -22, 30, 8, rgb(84, 226, 120), 4, 0.88)
	mgla(0, 0.6, -5, 30, 6, rgb(70, 196, 110), 4, 0.9)
	mgla(-13, 0.8, 14, 8, 30, rgb(150, 80, 220), 4, 0.86)
	mgla(13, 0.8, 14, 8, 30, rgb(150, 80, 220), 4, 0.86)
	local kurz = cz("Kurz", 0, 7, 8, 26, 12, 34, BIEL)
	kurz.Transparency, kurz.CastShadow = 1, false
	emiter(kurz, { Texture = ISKRY, Rate = 9, Lifetime = NumberRange.new(4, 7), Speed = NumberRange.new(0.1, 0.5), SpreadAngle = Vector2.new(180, 180),
		Size = NumberSequence.new({ nk(0, 0), nk(0.3, 0.13), nk(1, 0) }), Color = ColorSequence.new(rgb(206, 255, 200), rgb(230, 180, 255)), LightEmission = 1 }):Emit(40)
	-- światła: kontra z okna, zieleń przy tronie, łagodne światło na bohatera
	local function swiatlo(klasa: string, cf: CFrame, kolor: Color3, zasieg: number, moc: number, kat: number?): any
		local p = cz("Lampa", 0, 0, 0, 0.2, 0.2, 0.2, kolor)
		p.Transparency, p.CastShadow = 1, false
		p.CFrame = O * cf
		local l: any = Instance.new(klasa)
		l.Color, l.Range, l.Brightness = kolor, zasieg, moc
		if kat then
			l.Angle, l.Face = kat, Enum.NormalId.Front
		end
		l.Parent = p
		return l
	end
	sala.swOkno = swiatlo("SpotLight", CFrame.lookAt(Vector3.new(0, 24, -29), Vector3.new(0, 0, 4)), rgb(150, 255, 190), 60, 0.1, 62)
	sala.swTron = swiatlo("PointLight", CFrame.new(0, 7.4, -17.2), rgb(96, 255, 120), 16, 0.5)
	sala.swDrzwi = swiatlo("SpotLight", CFrame.lookAt(Vector3.new(0, 9, 34), Vector3.new(0, 1.5, S.ZNAK)), rgb(186, 226, 255), 46, 0.5, 46)
	sala.swBohater = swiatlo("SpotLight", CFrame.lookAt(Vector3.new(-7, 8, S.ZNAK - 11), Vector3.new(0, 2.4, S.ZNAK)), rgb(232, 222, 255), 30, 0.15, 50)
	-- smugi światła z okna
	for i, w in { { -3, -7, 3 }, { 1, 1, 9 }, { 4, 9, 0 } } do
		local a0 = Instance.new("Attachment")
		local a1 = Instance.new("Attachment")
		local p = cz("Smuga", 0, 0, 0, 0.2, 0.2, 0.2, BIEL)
		p.Transparency, p.CastShadow = 1, false
		p.CFrame = O
		a0.Position, a1.Position = Vector3.new(w[1], 25, -29), Vector3.new(w[2], -1, w[3])
		a0.Parent, a1.Parent = p, p
		local b = Instance.new("Beam")
		b.Attachment0, b.Attachment1 = a0, a1
		b.Texture, b.TextureMode, b.TextureLength, b.TextureSpeed = S.OBRAZY.poswiata, Enum.TextureMode.Stretch, 1, 0
		b.Width0, b.Width1, b.FaceCamera, b.Segments = 4, 8 + i, true, 1
		b.Color = ColorSequence.new(rgb(170, 255, 196))
		b.Transparency = NumberSequence.new({ nk(0, 0.72), nk(0.6, 0.82), nk(1, 1) })
		b.LightEmission, b.LightInfluence = 1, 0
		b.Parent = p
	end
	-- złota klatka z kotką po prawej ręce tronu (od strony widza)
	sala.klatka = O * CFrame.new(6.1, 6.1, -16.6) * CFrame.Angles(0, math.rad(164), 0)
	do
		local K, R, H = sala.klatka, 1.75, 5.5
		local function zl(nazwa: string, cf: CFrame, roz: Vector3, ksz: Enum.PartType?, kolor: Color3?): Part
			local p = A.czesc(m, nazwa, roz, kolor or ZLOTO, Enum.Material.Metal, ksz)
			p.CFrame = K * cf
			p.Reflectance = 0.08
			p.CastShadow = true
			return p
		end
		local function pret(a: Vector3, b: Vector3, gr: number)
			zl("Pret", CFrame.lookAt((a + b) / 2, b) * CFrame.Angles(0, math.pi / 2, 0), Vector3.new((b - a).Magnitude + gr * 0.6, gr, gr), Enum.PartType.Cylinder)
		end
		local lez = CFrame.Angles(0, 0, math.pi / 2)
		zl("DnoKlatki", CFrame.new(0, 0.16, 0) * lez, Vector3.new(0.32, R * 2.24, R * 2.24), Enum.PartType.Cylinder)
		zl("DnoKlatki2", CFrame.new(0, 0.42, 0) * lez, Vector3.new(0.22, R * 2.04, R * 2.04), Enum.PartType.Cylinder, rgb(196, 134, 44))
		zl("PoduszkaKlatki", CFrame.new(0, 0.62, 0) * lez, Vector3.new(0.3, R * 1.7, R * 1.7), Enum.PartType.Cylinder, rgb(176, 30, 62)).Material = Enum.Material.Fabric
		local N = 10
		local function pkt(kat: number, u: number): Vector3 -- u 0–1: od dna po kopułę
			if u <= 0.55 then
				return Vector3.new(math.cos(kat) * R, 0.5 + (H * 0.62 - 0.5) * u / 0.55, math.sin(kat) * R)
			end
			local v = (u - 0.55) / 0.45 * math.pi / 2
			return Vector3.new(math.cos(kat) * R * math.cos(v), H * 0.62 + H * 0.34 * math.sin(v), math.sin(kat) * R * math.cos(v))
		end
		for i = 0, N - 1 do
			local kat = math.rad(-72) + i * 2 * math.pi / N -- na wprost kamery jest przerwa, nie pręt
			pret(pkt(kat, 0), pkt(kat, 0.55), 0.10)
			for j = 0, 3 do
				pret(pkt(kat, 0.55 + 0.45 * j / 4), pkt(kat, 0.55 + 0.45 * (j + 1) / 4), 0.10)
			end
			local k2 = kat + 2 * math.pi / N
			pret(pkt(kat, 0.55), pkt(k2, 0.55), 0.17)
			pret(pkt(kat, 0.02), pkt(k2, 0.02), 0.13)
		end
		zl("GalkaKlatki", CFrame.new(0, H * 0.97, 0), Vector3.one * 0.5, Enum.PartType.Ball)
		for i = 0, 7 do
			local a, b = i * math.pi / 4, (i + 1) * math.pi / 4
			pret(Vector3.new(math.cos(a) * 0.3, H * 0.97 + 0.5 + math.sin(a) * 0.3, 0), Vector3.new(math.cos(b) * 0.3, H * 0.97 + 0.5 + math.sin(b) * 0.3, 0), 0.10)
		end
		local l = swiatlo("PointLight", CFrame.identity, rgb(255, 214, 250), 8, 0.15)
		l.Parent.CFrame = K * CFrame.new(0, 2.6, -3.2)
		sala.siedziKotka = K * CFrame.new(0, 0.77, 0.15)
	end
	-- krąg pod bohaterem i portal w podłodze (miejsce ustawia film)
	local kr = S.plama(m, S.OBRAZY.krag, Vector2.new(10, 10), ZIELEN, 1, Enum.NormalId.Top, 2)
	local wi = S.plama(m, S.OBRAZY.wir, Vector2.new(8.4, 8.4), rgb(214, 255, 210), 1, Enum.NormalId.Top, 2)
	local dno = cz("DnoPortalu", 0, 0, 0, 0.06, 0.1, 0.1, rgb(22, 150, 70), Enum.Material.Neon, CFrame.Angles(0, 0, math.pi / 2), Enum.PartType.Cylinder)
	dno.Transparency, dno.CastShadow = 1, false
	local sluz = S.plama(m, S.OBRAZY.poswiata, Vector2.new(16, 16), ZIELEN, 1, Enum.NormalId.Top, 1.2)
	local swKrag = swiatlo("PointLight", CFrame.identity, ZIELEN, 22, 0)
	local slup = cz("SlupSwiatla", 0, 0, 0, 0.2, 0.2, 0.2, ZIELEN)
	slup.Transparency, slup.CastShadow = 1, false
	local iskryKregu = emiter(slup, { Texture = ISKRY, Rate = 0, Lifetime = NumberRange.new(0.6, 1.1), Speed = NumberRange.new(7, 15), SpreadAngle = Vector2.new(14, 14),
		Size = NumberSequence.new({ nk(0, 0.3), nk(1, 0) }), Color = ColorSequence.new(rgb(210, 255, 200), ZIELEN), LightEmission = 1, Drag = 1.5 })
	sala.iskryKregu = iskryKregu
	sala.miejsceKregu = O * CFrame.new(0, 0, S.ZNAK)
	-- u: 0–1 rozmiar i jasność, obr: obrót w stopniach
	function sala.krag(u: number, obr: number)
		local cf = sala.miejsceKregu
		kr.czesc.CFrame, sluz.czesc.CFrame = cf * CFrame.new(0, 0.20, 0), cf * CFrame.new(0, 0.14, 0)
		kr.obraz.Size, kr.obraz.Rotation = UDim2.fromScale(math.max(0.001, u), math.max(0.001, u)), obr
		kr.obraz.ImageTransparency = 1 - math.min(1, u * 1.6)
		sluz.obraz.ImageTransparency = 1 - 0.55 * u
		swKrag.Parent.CFrame = cf * CFrame.new(0, 1.2, 0)
		swKrag.Brightness = 0.8 * u
		slup.CFrame = cf * CFrame.new(0, 0.3, 0)
		slup.Size = Vector3.new(7 * u + 0.1, 0.2, 7 * u + 0.1)
	end
	function sala.dziura(u: number, obr: number)
		local cf = sala.miejsceKregu
		local d = 7.5 * u
		dno.Transparency = if u > 0.01 then 0 else 1
		dno.Size = Vector3.new(0.06, d + 0.05, d + 0.05)
		dno.CFrame = cf * CFrame.new(0, 0.16, 0) * CFrame.Angles(0, 0, math.pi / 2)
		wi.czesc.CFrame = cf * CFrame.new(0, 0.24, 0)
		wi.obraz.Size, wi.obraz.Rotation = UDim2.fromScale(u, u), obr
		wi.obraz.ImageTransparency = if u > 0.01 then 0.05 else 1
	end
	-- mury i sufit przepuszczają to światło; cienie rzucają tron, kolumny, schody i postacie
	for _, d in m:GetChildren() do
		if d:IsA("BasePart") and (d.Name:find("^Sciana") or d.Name:find("^Ostroluk") or d.Name == "Sufit") then
			d.CastShadow = false
		end
	end
	sala.krag(0, 0)
	sala.dziura(0, 0)
	-- migotanie ognia
	function sala.krok(t: number)
		for _, o in sala.ognie do
			o.l.Brightness = o.moc * (0.86 + 0.24 * math.noise(t * 3.1, o.faza) + 0.10 * math.noise(t * 9, o.faza + 5))
		end
	end
	sala.krok(0)
	return sala
end

------------------------------------------------------------------ turkusowy wir: bohater wisi na osi, skręcone pasy uciekają w górę
function S.tunel(rodzic: Instance, O: CFrame, dl: number): any
	local m = Instance.new("Model")
	m.Name = "Wir"
	m.Parent = rodzic
	local w: any = { model = m, O = O }
	local N, R, H = 18, 15, 5.2 -- ścianek w obwodzie, promień, wysokość ścianki
	local PASY = { rgb(6, 66, 82), rgb(10, 102, 112), rgb(26, 162, 158), rgb(112, 240, 208), rgb(26, 162, 158), rgb(10, 102, 112) }
	local GLAB = rgb(84, 226, 200) -- w głębi pasy zlewają się w miętę
	local czesci, rel = {}, {}
	local szer = 2 * R * math.tan(math.pi / N) + 0.25
	local M = math.ceil((dl / 2 + 16) / H)
	for j = 0, M - 1 do
		for i = 0, N - 1 do
			-- kolor idzie po spirali: obrót rury wygląda jak lot w dół
			local nr = (i + j * 2) % #PASY + 1
			local p = A.czesc(m, "Pas", Vector3.new(szer, H + 0.1, 0.5), PASY[nr]:Lerp(GLAB, 0.7 * (j / (M - 1)) ^ 2.4), Enum.Material.Neon)
			local cf = CFrame.Angles(0, i * 2 * math.pi / N, 0) * CFrame.new(0, 16 - j * H, -R) * CFrame.Angles(0, 0, math.rad(-20))
			table.insert(czesci, p)
			table.insert(rel, cf)
		end
		if j % 5 == 4 then
			RunService.Heartbeat:Wait()
		end
	end
	-- ciemna rura za pasami: w szczelinach nie widać miasta
	local dlR = dl / 2 + 20
	for i = 0, 11 do
		local p = A.czesc(m, "Rura", Vector3.new(9.5, dlR, 0.4), rgb(8, 52, 66))
		p.CFrame = O * CFrame.Angles(0, i * math.pi / 6, 0) * CFrame.new(0, 18 - dlR / 2, -(R + 1.9))
	end
	local wieko = A.czesc(m, "Wieko", Vector3.new(0.5, 36, 36), rgb(10, 120, 134), Enum.Material.Neon, Enum.PartType.Cylinder)
	wieko.CFrame = O * CFrame.new(0, 18, 0) * CFrame.Angles(0, 0, math.pi / 2)
	local tlo = A.czesc(m, "DnoWiru", Vector3.new(0.4, 35, 35), rgb(64, 210, 188), Enum.Material.Neon, Enum.PartType.Cylinder)
	tlo.CFrame = O * CFrame.new(0, -dl / 2 + 1, 0) * CFrame.Angles(0, 0, math.pi / 2)
	local dno = S.plama(m, S.OBRAZY.wir, Vector2.new(32, 32), BIEL, 0.15, Enum.NormalId.Top, 1.2)
	dno.czesc.CFrame = O * CFrame.new(0, -dl / 2 + 1.6, 0)
	-- kreski pędu: cienkie pręty lecące w górę obok bohatera
	local kreski = {}
	for i = 1, 18 do
		local r = losowy(i * 11)
		local kat, pr = i * 2.399, r:NextNumber(4.4, 10.5)
		kreski[i] = { p = A.czesc(m, "Ped", Vector3.new(0.10, r:NextNumber(4, 9), 0.10), rgb(206, 255, 240), Enum.Material.Neon),
			x = math.cos(kat) * pr, z = math.sin(kat) * pr, f = r:NextNumber(0, 1), v = r:NextNumber(1.2, 1.8) }
	end
	local osL = A.czesc(m, "Lampa", Vector3.new(0.2, 0.2, 0.2), BIEL)
	osL.Transparency = 1
	osL.CFrame = O * CFrame.new(3, 7, 2)
	local l = Instance.new("PointLight")
	l.Color, l.Range, l.Brightness = rgb(255, 246, 226), 24, 0.9
	l.Parent = osL
	local cele = table.create(#czesci)
	function w.krok(t: number)
		local obr = O * CFrame.Angles(0, t * 2.3, 0)
		for i, cf in rel do
			cele[i] = obr * cf
		end
		workspace:BulkMoveTo(czesci, cele, Enum.BulkMoveMode.FireCFrameChanged)
		dno.obraz.Rotation = -t * 210
		for _, k in kreski do
			k.p.CFrame = O * CFrame.new(k.x, -46 + 62 * ((k.f + t * k.v) % 1), k.z)
		end
	end
	w.krok(0)
	return w
end

-- tarcza wiru (portal) — obraz z obu stron i świecąca obręcz
function S.portal(rodzic: Instance): any
	local m = Instance.new("Model")
	m.Name = "PortalNiebo"
	m.Parent = rodzic
	local tlo = A.czesc(m, "PortalTlo", Vector3.new(0.1, 1, 1), rgb(36, 190, 196), Enum.Material.Neon, Enum.PartType.Cylinder)
	local gora = S.plama(m, S.OBRAZY.wir, Vector2.new(1, 1), BIEL, 0, Enum.NormalId.Top, 1.6)
	local dol = S.plama(m, S.OBRAZY.wir, Vector2.new(1, 1), BIEL, 0, Enum.NormalId.Bottom, 1.6)
	local po = S.plama(m, S.OBRAZY.poswiata, Vector2.new(1, 1), TURKUS, 0.2, Enum.NormalId.Bottom, 1.4)
	local p: any = { model = m }
	function p.ustaw(cf: CFrame, sr: number, t: number) -- sr = średnica (0 = schowany)
		local d = math.max(0.05, sr)
		local w = sr > 0.05
		tlo.Transparency = if w then 0.1 else 1
		tlo.Size = Vector3.new(0.1, d, d)
		tlo.CFrame = cf * CFrame.Angles(0, 0, math.pi / 2)
		gora.czesc.Size, dol.czesc.Size, po.czesc.Size = Vector3.new(d, 0.05, d), Vector3.new(d, 0.05, d), Vector3.new(d * 1.9, 0.05, d * 1.9)
		gora.czesc.CFrame, dol.czesc.CFrame, po.czesc.CFrame = cf * CFrame.new(0, 0.12, 0), cf * CFrame.new(0, -0.12, 0), cf * CFrame.new(0, 0.3, 0)
		gora.obraz.Rotation, dol.obraz.Rotation = t * 300, -t * 300
		for _, x in { gora, dol, po } do
			x.gui.Enabled = w
		end
	end
	p.ustaw(CFrame.identity, 0, 0)
	return p
end

return S
