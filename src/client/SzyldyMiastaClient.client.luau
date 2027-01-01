--!strict
--[[
	SzyldyMiastaClient — świecące szyldy nad domkami miasteczka: QUESTS, DICE, FORGE, ENCHANT, PETS, SHOP, TRAVEL, FOREST
	(Paweł 23.12.2026: „dodanie podpisów / banerów na domach, widocznych, świecących, nad domkami danych miejsc”).

	- Szyld to BillboardGui u gracza (nic nie dokłada do mapy Karola): pigułka Candy z ikoną i nazwą, za nią pulsująca
	  poświata, na niej przebiega błysk. LightInfluence = 0 i Brightness > 1, więc świeci tak samo w cieniu i w nocy.
	- Miejsce liczone od punktu E danego miejsca (te same części, przy których gracz wciska E), więc po przestawieniu
	  budynku szyld idzie za nim. `od` = przesunięcie od punktu E: przed ścianę budynku i nad markizę.
	- Wielkość w studach; z daleka szyld rośnie (najwyżej × ROSNIE), żeby napis dał się przeczytać na telefonie.
	- Znika, gdy kamerą steruje skrypt (walka, scenki kowala i maga, teleport) — nie wchodzi w kadr.
	- Karol 26.12.2026 (zadanie: uwagi z telefonu): `alert` = nazwa atrybutu gracza; gdy jest true, na rogu szyldu stoi
	  czerwone „!” (QUESTS: jest co odebrać albo wziąć; DICE: Mistrz Gier ma darmowy rzut).
	Nowe miejsce = jeden wpis w SZYLDY. Wyłączenie: atrybut gracza SzyldyMiasta = false.
]]
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local RS = game:GetService("ReplicatedStorage")

local gracz = Players.LocalPlayer
local Shared = RS:WaitForChild("Shared")
local Kit = require(Shared:WaitForChild("CandyKit")) :: any
local Icons = require(Shared:WaitForChild("SkillTreeIcons")) :: any
local Rama = require(script.Parent:WaitForChild("CandyRama")) :: any

local SZER, WYS = 15, 7 -- całe pole w studach: pigułka 9 × 2,35 i duży zapas na poświatę
local PIG = Vector2.new(9 / SZER, 2.35 / WYS)
local ZASIEG = 190
local BLISKO, ROSNIE = 26, 1.4 -- do BLISKO studów wielkość podstawowa, dalej rośnie do × ROSNIE

-- `kolko` = ikona to okrągły początek przycisku z HUD (te same obrazki, które gracz zna z menu): bok wycinka w pikselach
type Szyld = { nazwa: string, napis: string, kolor: string, blask: string, ikona: string, kolko: number?, sciezka: { string }, od: Vector3,
	alert: string? }
local PUNKTY = { "MiasteczkoBazarGra", "Punkty" }
local function punkt(id: string): { string }
	return { PUNKTY[1], PUNKTY[2], "E " .. id }
end
local SZYLDY: { Szyld } = {
	{ nazwa = "Questy", napis = "QUESTS", kolor = "Zolta", blask = "FFD84A", ikona = "rbxassetid://100512230417219", sciezka = punkt("karczma"), od = Vector3.new(0, 9.2, 29), alert = "Wykrzyknik_Questy" },
	{ nazwa = "Kosci", napis = "DICE", kolor = "Czerwona", blask = "FF6A5A", ikona = Kit.Male.Kostka[1], sciezka = punkt("mistrz_gier"), od = Vector3.new(7.5, 5.6, 29.5), alert = "Wykrzyknik_Mistrz" },
	{ nazwa = "Enchant", napis = "ENCHANT", kolor = "Fioletowa", blask = "C77BFF", ikona = Icons.MenuIkonaEnchant, sciezka = punkt("sklep_magiczny"), od = Vector3.new(-2, 8.5, 25.5) },
	{ nazwa = "Kuznia", napis = "FORGE", kolor = "Pomaranczowa", blask = "FF9A3C", ikona = Icons.NodeFortTimeHammer, sciezka = { "KowalProba", "Kuznia", "E" }, od = Vector3.new(-1, 10.6, 15.5) },
	{ nazwa = "Pety", napis = "PETS", kolor = "Zielona", blask = "7CF06A", ikona = "rbxassetid://136772494675768", kolko = 227, sciezka = punkt("zagroda_petow"), od = Vector3.new(0, 7.2, 1) },
	{ nazwa = "Honor", napis = "RANKING", kolor = "Zolta", blask = "FFD84A", ikona = Icons.NodeFortTrainSwords, sciezka = { "MiasteczkoBazarGra", "Tablica", "Lico" }, od = Vector3.new(0, 6, 1) }, -- D-373
	{ nazwa = "Portal", napis = "TRAVEL", kolor = "Niebieska", blask = "5CE8FF", ikona = "rbxassetid://118451754553194", kolko = 227, sciezka = punkt("portal_krain"), od = Vector3.new(0, 19, 3) },
	{ nazwa = "Las", napis = "FOREST", kolor = "Zielona", blask = "7CF06A", ikona = Icons.NodeFortTrainSwords, sciezka = punkt("brama_lesna"), od = Vector3.new(-11, 11, 0) },
	{ nazwa = "Sklep", napis = "SHOP", kolor = "Rozowa", blask = "FF7AC2", ikona = "rbxassetid://116721023002589", kolko = 227, sciezka = { "WozHandlarza", "Woz", "Lada wozu" }, od = Vector3.new(0, 9, 0) },
}

-- barwy, których nie ma wśród gotowych pigułek: biała pigułka zabarwiona kolorem
local BARWY: { [string]: Color3 } = { Fioletowa = Color3.fromHex("A65BF0"), Rozowa = Color3.fromHex("F0569E") }

local ekran = Instance.new("ScreenGui") -- pojemnik: BillboardGui z Adornee musi leżeć w PlayerGui
ekran.Name = "SzyldyMiasta"
ekran.ResetOnSpawn = false
ekran.Parent = gracz:WaitForChild("PlayerGui")

type Zywy = { gui: BillboardGui, blask: ImageLabel, blysk: UIGradient, faza: number, poz: Vector3 }
local zywe: { Zywy } = {}

local function zbuduj(s: Szyld, poz: Vector3, nr: number)
	local kotwica = Instance.new("Attachment")
	kotwica.Name = "Szyld " .. s.nazwa
	kotwica.Parent = workspace.Terrain
	kotwica.WorldPosition = poz

	-- prawdziwe światło w kolorze szyldu: barwi ścianę i markizę pod napisem (bez cieni, żeby nie obciążać telefonu)
	local swiatlo = Instance.new("PointLight")
	swiatlo.Name = "Swiatlo"
	swiatlo.Color, swiatlo.Brightness, swiatlo.Range, swiatlo.Shadows = Color3.fromHex(s.blask), 2.2, 13, false
	swiatlo.Parent = kotwica

	local b = Instance.new("BillboardGui")
	b.Name = s.nazwa
	b.Adornee = kotwica
	b.Size = UDim2.fromScale(SZER, WYS)
	b.LightInfluence, b.Brightness = 0, 1.7
	b.AlwaysOnTop, b.ResetOnSpawn, b.Active = false, false, false
	b.MaxDistance = ZASIEG
	b.Parent = ekran

	local srodek = Vector2.new(0.5, 0.5)
	local blask = Instance.new("ImageLabel")
	blask.Name = "Blask"
	blask.BackgroundTransparency, blask.Image = 1, Icons.KuzniaPoswiata
	blask.ImageColor3 = Color3.fromHex(s.blask)
	blask.AnchorPoint, blask.Position, blask.Size = srodek, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1, 1)
	blask.ZIndex = 1
	blask.Parent = b
	-- druga, mniejsza i jaśniejsza poświata tuż przy tablicy: w słońcu sama kolorowa ginie na jasnej ścianie
	local rdzen = blask:Clone()
	rdzen.Name = "Rdzen"
	rdzen.ImageColor3 = Color3.fromHex(s.blask):Lerp(Color3.new(1, 1, 1), 0.65)
	rdzen.Size = UDim2.fromScale(0.86, 0.68)
	rdzen.ImageTransparency = 0.1
	rdzen.Parent = b

	-- pigułka w proporcjach obrazka (bez cięcia na kawałki: wielkość zmienia się z odległością w każdej klatce)
	local cz = Kit.Male.Pigulka[s.kolor] or Kit.Male.Pigulka.Biala
	local pig = Instance.new("ImageLabel")
	pig.Name = "Tablica"
	pig.BackgroundTransparency, pig.Image, pig.ScaleType = 1, cz[1], Enum.ScaleType.Stretch
	pig.ImageColor3 = BARWY[s.kolor] or Color3.new(1, 1, 1)
	pig.AnchorPoint, pig.Position, pig.Size = srodek, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(PIG.X, PIG.Y)
	pig.ZIndex = 2
	pig.Parent = b
	-- przebiegający błysk: jaśniejszy pas w gradiencie pigułki
	local blysk = Instance.new("UIGradient")
	blysk.Rotation = 20
	blysk.Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, Color3.fromRGB(222, 222, 222)), ColorSequenceKeypoint.new(0.42, Color3.fromRGB(222, 222, 222)),
		ColorSequenceKeypoint.new(0.5, Color3.new(1, 1, 1)), ColorSequenceKeypoint.new(0.58, Color3.fromRGB(222, 222, 222)), ColorSequenceKeypoint.new(1, Color3.fromRGB(222, 222, 222)) })
	blysk.Parent = pig

	local ikona = Instance.new("ImageLabel")
	ikona.Name = "Ikona"
	ikona.BackgroundTransparency, ikona.Image, ikona.ScaleType = 1, s.ikona, Enum.ScaleType.Fit
	ikona.AnchorPoint, ikona.Position, ikona.Size = srodek, UDim2.fromScale(0.5 - PIG.X * 0.37, 0.495), UDim2.fromScale(0.2, PIG.Y * 1.35)
	if s.kolko then
		ikona.ImageRectSize = Vector2.new(s.kolko, s.kolko)
		ikona.Size = UDim2.fromScale(0.2, PIG.Y * 1.12)
	end
	ikona.ZIndex = 4
	ikona.Parent = b

	local t = Instance.new("TextLabel")
	t.Name = "Napis"
	t.BackgroundTransparency, t.Text, t.FontFace = 1, s.napis, Rama.LG
	t.TextScaled, t.TextColor3 = true, Color3.new(1, 1, 1)
	t.AnchorPoint, t.Position, t.Size = srodek, UDim2.fromScale(0.5 + PIG.X * 0.1, 0.493), UDim2.fromScale(PIG.X * 0.64, PIG.Y * 0.64)
	t.ZIndex = 5
	local obrys = Instance.new("UIStroke")
	obrys.Color, obrys.LineJoinMode = Rama.INK, Enum.LineJoinMode.Round
	-- grubość w ułamku wielkości napisu, żeby obrys malał razem z szyldem
	local ok = pcall(function()
		(obrys :: any).StrokeSizingMode = (Enum :: any).StrokeSizingMode.ScaledSize
	end)
	obrys.Thickness = if ok then 0.09 else 2
	obrys.Parent = t
	t.Parent = b

	local alert = s.alert
	if alert then
		-- białe koło, w nim czerwone: brzeg maleje razem z szyldem (UIStroke w BillboardGui ma stałą grubość w pikselach)
		local function kolo(rodzic: Instance, kolor: Color3, z: number): Frame
			local f = Instance.new("Frame")
			f.BackgroundColor3, f.BorderSizePixel, f.ZIndex = kolor, 0, z
			f.AnchorPoint = srodek
			local r = Instance.new("UICorner")
			r.CornerRadius = UDim.new(0.5, 0)
			r.Parent = f
			f.Parent = rodzic
			return f
		end
		local znak = kolo(b, Color3.new(1, 1, 1), 6)
		znak.Name = "Wykrzyknik"
		znak.SizeConstraint = Enum.SizeConstraint.RelativeYY
		znak.Position, znak.Size = UDim2.fromScale(0.5 + PIG.X * 0.49, 0.5 - PIG.Y * 0.46), UDim2.fromScale(0.27, 0.27)
		local srod = kolo(znak, Color3.fromRGB(232, 56, 64), 7)
		srod.Position, srod.Size = UDim2.fromScale(0.5, 0.5), UDim2.fromScale(0.84, 0.84)
		local w = Instance.new("TextLabel")
		w.BackgroundTransparency, w.Text, w.FontFace, w.TextScaled = 1, "!", Rama.LG, true
		w.TextColor3, w.ZIndex = Color3.new(1, 1, 1), 8
		w.AnchorPoint, w.Position, w.Size = srodek, UDim2.fromScale(0.5, 0.52), UDim2.fromScale(0.8, 0.8)
		w.Parent = srod
		local function pokaz()
			znak.Visible = gracz:GetAttribute(alert) == true
		end
		pokaz()
		gracz:GetAttributeChangedSignal(alert):Connect(pokaz)
	end
	table.insert(zywe, { gui = b, blask = blask, blysk = blysk, faza = nr * 0.7, poz = poz })
end

for nr, s in ipairs(SZYLDY) do
	task.spawn(function()
		local o: Instance? = workspace
		for _, n in ipairs(s.sciezka) do
			o = o and o:WaitForChild(n, 60)
		end
		if o and o:IsA("BasePart") then
			zbuduj(s, o.Position + s.od, nr)
		end
	end)
end

RunService.RenderStepped:Connect(function()
	local kam = workspace.CurrentCamera
	if not kam then
		return
	end
	local widac = kam.CameraType ~= Enum.CameraType.Scriptable and gracz:GetAttribute("SzyldyMiasta") ~= false
	if ekran.Enabled ~= widac then
		ekran.Enabled = widac
	end
	if not widac then
		return
	end
	local t, oko = os.clock(), kam.CFrame.Position
	for _, z in ipairs(zywe) do
		local d = (z.poz - oko).Magnitude
		if d < ZASIEG + 10 then
			local k = math.clamp(d / BLISKO, 1, ROSNIE)
			z.gui.Size = UDim2.fromScale(SZER * k, WYS * k)
			-- kołysanie; dół szyldu zostaje na miejscu, więc rosnąc nie wchodzi w drzwi. Przesunięcie do kamery, żeby
			-- obrócony szyld nie wbijał się w ścianę
			z.gui.StudsOffset = Vector3.new(0, 0, 3)
			z.gui.StudsOffsetWorldSpace = Vector3.new(0, 2.35 * (k - 1) * 0.5 + 0.16 * math.sin(t * 1.6 + z.faza), 0)
			local puls = 0.5 + 0.5 * math.sin(t * 2.4 + z.faza)
			z.blask.ImageTransparency = 0.3 - 0.3 * puls
			z.blask.Size = UDim2.fromScale(0.88 + 0.12 * puls, 0.8 + 0.2 * puls)
			z.blysk.Offset = Vector2.new(((t * 0.45 + z.faza) % 2.4) * 1.4 - 1.2, 0)
		end
	end
end)
