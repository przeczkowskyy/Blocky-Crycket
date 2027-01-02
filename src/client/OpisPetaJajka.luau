--!strict
--[[
	OpisPetaJajka — opis peta z karty szans nad jajkiem (JajkoKoroweClient). Karol 2.01.2027 (zadanie: uwagi graczy):
	„przy jajku nie widać, co dają pety”. Teksty te same co w oknie petów (serwer: OpisPetow i LogikaPetow.rybkiTekst).

	Mysz: najechanie na wiersz karty otwiera obok niej okienko z premią i dochodem w zagrodzie, zjazd je chowa.

	Dotyk: karta wisi w świecie i ma na telefonie ok. 60 × 90 punktów, a na nią nachodzi jeszcze podpowiedź „Buy Egg”, więc
	nie da się jej czytać ani w nią trafić. Dlatego przy jajku (BLISKO studów) po prawej stronie ekranu sam pojawia się pasek:
	pięć petów z szansami i cena jajka. Stuknięcie w peta rozwija pod paskiem jego opis, drugie stuknięcie zwija, X chowa
	pasek do następnego podejścia. Karta w świecie znika na ten czas, żeby nie było dwóch. Pasek stoi pod przyciskiem AUTO
	i zębatką, a chowa się przy otwartym oknie, szufladzie questów, walce, scence i w samouczku. Z większej odległości działa
	też stuknięcie w samą kartę.

	podepnij(karta, projekt, rzedy, wysokosc, opisy): opisy[i] = { rz, nazwa, szansa, ikona, skill, rybki }, opisy.cena = tekst
	— tabela karty, uzupełniana przy każdym odświeżeniu szans (bez wpisu wiersz nic nie robi).
]]
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local UIS = game:GetService("UserInputService")

local Kit = require(RS:WaitForChild("Shared"):WaitForChild("CandyKit")) :: any
local Rama = require(script.Parent:WaitForChild("CandyRama")) :: any
local new = Rama.new
local player = Players.LocalPlayer

local M = {}

local W, H_PASKA, H_TRESCI = 336, 124, 138 -- piksele projektu: szerokość, pasek z petami (tylko dotyk) i opis
local DALEKO = 24 -- studów od jajka: dalej opis otwarty z karty sam znika
local BLISKO, ZAPAS = 13, 3 -- studów: zasięg paska (podpowiedź „Buy Egg” ma 12) i o ile dalej dopiero znika
local BIEL = Color3.fromRGB(248, 254, 255)
local SZARY = Color3.fromHex("7C8AA8")
local RYBKA = "rbxassetid://140692028894580" -- CandyMenuRybka, jak na karcie
-- to, pod czym staje pasek na telefonie: górny rząd przycisków HUD i AUTO z napisem pod nim
local NAD_PASKIEM = { { "HUD", "OptionsButton" }, { "HUD", "DailyButton" }, { "AutoWalka", "Przycisk", "Napis" } }

-- i = 0: sam pasek (dotyk), 1–5: opis tego peta
type Otwarte = { karta: BillboardGui, i: number, dotykiem: boolean, opisy: any, zasieg: number }
type Ikona = { b: ImageButton, ikona: ImageLabel, szansa: TextLabel }
type Okienko = { gui: ScreenGui, panel: Frame, skala: UIScale, obrys: UIStroke, pasek: Frame, tresc: Frame, naglowek: Frame,
	nazwa: TextLabel, szansa: TextLabel, premia: TextLabel, dochod: TextLabel, cena: TextLabel, rybka: ImageLabel, ikony: { Ikona } }
type Zestaw = { karta: BillboardGui, projekt: Frame, nakladka: BillboardGui, opisy: any }
local zestawy: { Zestaw } = {}
local okienko: Okienko? = nil
local otwarte: Otwarte? = nil
local odprawiona: BillboardGui? = nil -- karta, przy której gracz zamknął pasek X-em: nie wraca, dopóki nie odejdzie
local wersja = 0
local pokaz: (Otwarte) -> ()

local function dotyk(): boolean
	return UIS.PreferredInput == Enum.PreferredInput.Touch or UIS:GetLastInputType() == Enum.UserInputType.Touch
end

-- karta w świecie i jej pola dotyku; karta = nil: wszystkie widoczne
local function schowajKarte(karta: BillboardGui?)
	for _, z in ipairs(zestawy) do
		local widac = z.karta ~= karta
		z.projekt.Visible = widac
		z.nakladka.Enabled = widac and z.karta.Enabled
	end
end

function M.ukryj()
	otwarte = nil
	schowajKarte(nil)
	if okienko then
		-- także sam panel: scenki zapamiętują włączone ekrany i po sobie je przywracają, więc samo Enabled nie wystarcza
		okienko.gui.Enabled, okienko.panel.Visible = false, false
	end
end

local function zbuduj(): Okienko
	local gui = new("ScreenGui", { Name = "OpisPetaJajka", ResetOnSpawn = false, IgnoreGuiInset = true, Enabled = false,
		DisplayOrder = 12, ZIndexBehavior = Enum.ZIndexBehavior.Sibling }, nil) :: ScreenGui
	local panel = new("Frame", { Name = "Opis", BackgroundColor3 = BIEL, BorderSizePixel = 0 }, gui) :: Frame
	new("UICorner", { CornerRadius = UDim.new(0, 20) }, panel)
	local obrys = new("UIStroke", { Thickness = 4 }, panel) :: UIStroke
	local skala = new("UIScale", {}, panel) :: UIScale
	local lewo, prawo = Enum.TextXAlignment.Left, Enum.TextXAlignment.Right

	-- pasek na telefon: podpowiedź i cena, pięć petów w ramkach rzadkości, pod nimi szanse
	local pasek = new("Frame", { Name = "Pasek", BackgroundTransparency = 1, Size = UDim2.fromOffset(W, H_PASKA), Visible = false }, panel) :: Frame
	Rama.tresc(pasek, "Tap a pet for its bonus", { Name = "Podpowiedz", Position = UDim2.fromOffset(14, 8),
		Size = UDim2.fromOffset(204, 24), TextXAlignment = lewo, TextColor3 = SZARY }, 19)
	local cena = Rama.tresc(pasek, "", { Name = "Cena", Position = UDim2.fromOffset(220, 8), Size = UDim2.fromOffset(50, 24),
		TextXAlignment = prawo }, 20)
	local rybka = new("ImageLabel", { Name = "Rybka", BackgroundTransparency = 1, Image = RYBKA, ScaleType = Enum.ScaleType.Fit,
		Position = UDim2.fromOffset(273, 7), Size = UDim2.fromOffset(27, 26) }, pasek) :: ImageLabel

	local tresc = new("Frame", { Name = "Tresc", BackgroundTransparency = 1, Size = UDim2.fromOffset(W, H_TRESCI) }, panel) :: Frame
	local naglowek = new("Frame", { Name = "Naglowek", BorderSizePixel = 0, Position = UDim2.fromOffset(10, 8),
		Size = UDim2.fromOffset(W - 20, 40) }, tresc) :: Frame
	new("UICorner", { CornerRadius = UDim.new(0, 13) }, naglowek)
	local nazwa = Rama.napis(naglowek, "", { Name = "Nazwa", Position = UDim2.fromOffset(12, 5), Size = UDim2.fromOffset(212, 30),
		TextXAlignment = lewo }, 28, 2.5)
	local szansa = Rama.napis(naglowek, "", { Name = "Szansa", Position = UDim2.fromOffset(226, 5), Size = UDim2.fromOffset(78, 30),
		TextXAlignment = prawo }, 28, 2.5)
	-- wiersze nazwane jak na karcie w oknie petów: BONUS i IN PET PEN
	local function wiersz(podpis: string, y: number, h: number): TextLabel
		Rama.napis(tresc, podpis, { Name = podpis, Position = UDim2.fromOffset(14, y), Size = UDim2.fromOffset(96, h),
			TextXAlignment = lewo, TextColor3 = SZARY }, 18, 0)
		return Rama.tresc(tresc, "", { Name = "Wartosc " .. podpis, Position = UDim2.fromOffset(118, y),
			Size = UDim2.fromOffset(W - 128, h), TextXAlignment = lewo, TextWrapped = true }, 20)
	end
	local premia = wiersz("BONUS", 53, 47)
	local dochod = wiersz("IN PET PEN", 103, 26)
	local o: Okienko = { gui = gui, panel = panel, skala = skala, obrys = obrys, pasek = pasek, tresc = tresc, naglowek = naglowek,
		nazwa = nazwa, szansa = szansa, premia = premia, dochod = dochod, cena = cena, rybka = rybka, ikony = {} }
	local x = new("ImageButton", { Name = "Zamknij", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromOffset(W - 4, 4), Size = UDim2.fromOffset(60, 60), ZIndex = 5 }, pasek) :: ImageButton
	new("ImageLabel", { BackgroundTransparency = 1, Image = Kit.X, ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(38, 38), ZIndex = 5 }, x)
	x.Activated:Connect(function()
		odprawiona = if otwarte then otwarte.karta else nil
		M.ukryj()
	end)
	for i = 1, 5 do
		local sx = 40 + (i - 1) * 64
		local b = new("ImageButton", { Name = "Pet" .. i, BackgroundTransparency = 1, AutoButtonColor = false,
			ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(sx, 67) }, pasek) :: ImageButton
		local ikona = new("ImageLabel", { Name = "Ikona", BackgroundTransparency = 1, ScaleType = Enum.ScaleType.Fit,
			AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.78, 0.78) }, b) :: ImageLabel
		local sz = Rama.tresc(pasek, "", { Name = "Szansa" .. i, AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromOffset(sx, 99),
			Size = UDim2.fromOffset(62, 21) }, 19)
		b.Activated:Connect(function()
			local s = otwarte
			if s and s.opisy[i] then -- ten sam pet drugi raz zwija opis
				pokaz({ karta = s.karta, i = if s.i == i then 0 else i, dotykiem = true, opisy = s.opisy, zasieg = s.zasieg })
			end
		end)
		o.ikony[i] = { b = b, ikona = ikona, szansa = sz }
	end
	gui.Parent = player:WaitForChild("PlayerGui")
	okienko = o
	return o
end

local function ustaw(o: Okienko, s: Otwarte, h: number)
	local kam = workspace.CurrentCamera
	local punkt = s.karta.Adornee
	if not (kam and punkt and punkt:IsA("BasePart")) then
		return
	end
	local vp = kam.ViewportSize
	if s.dotykiem then
		-- stałe miejsce: prawa strona, pod przyciskami HUD u góry i nad skokiem; dolna granica liczona dla rozwiniętego
		-- opisu, żeby pasek nie skakał przy każdym stuknięciu (Galaxy A06: 249 × 92 punkty, ikony 44, tekst 14; węższy, żeby nie nachodzić na „Buy Egg”)
		local szer, wys = o.gui.AbsoluteSize.X, o.gui.AbsoluteSize.Y
		local sk = math.min(math.clamp(wys / 520, 0.74, 1.1), (szer - 32) / W)
		o.skala.Scale = sk
		local y = 30
		local ekrany = player:FindFirstChildOfClass("PlayerGui")
		for _, sciezka in ipairs(NAD_PASKIEM) do
			local b: Instance? = ekrany
			for _, n in ipairs(sciezka) do
				b = b and b:FindFirstChild(n)
				if (b and b:IsA("GuiObject") and not b.Visible) or (b and b:IsA("ScreenGui") and not b.Enabled) then
					b = nil
				end
			end
			if b and b:IsA("GuiObject") then
				y = math.max(y, b.AbsolutePosition.Y + b.AbsoluteSize.Y - o.gui.AbsolutePosition.Y + 5)
			end
		end
		y = math.max(30, math.min(y, wys - (H_PASKA + H_TRESCI) * sk - 6))
		local cel = UDim2.fromOffset(math.floor(szer - W * sk - 18), math.floor(y))
		-- AUTO pulsuje, więc drobnych różnic nie gonimy
		if not o.panel.Visible or math.abs(o.panel.Position.Y.Offset - cel.Y.Offset) > 6 or o.panel.Position.X.Offset ~= cel.X.Offset then
			o.panel.Position = cel
		end
		return
	end
	-- mysz: obok karty, po prawej, a gdy się nie mieści — po lewej; zawsze całe na ekranie
	local sk = math.clamp(vp.Y / 620, 0.82, 1.3)
	o.skala.Scale = sk
	local cf, p = kam.CFrame, s.karta.StudsOffset
	local srodek = kam:WorldToViewportPoint(punkt.Position + cf.RightVector * p.X + cf.UpVector * p.Y)
	local pol, sz, wys = s.karta.AbsoluteSize.X / 2 + 14, W * sk, h * sk
	local x = srodek.X + pol
	if x + sz > vp.X - 12 then
		x = srodek.X - pol - sz
	end
	o.panel.Position = UDim2.fromOffset(math.clamp(x, 12, math.max(12, vp.X - sz - 12)),
		math.clamp(srodek.Y - wys / 2, 30, math.max(30, vp.Y - wys - 12)))
end

local function odleglosc(karta: BillboardGui): number
	local punkt = karta.Adornee
	local postac = player.Character
	local hrp = postac and postac:FindFirstChild("HumanoidRootPart")
	if not (karta.Parent and karta.Enabled and punkt and punkt:IsA("BasePart") and hrp and hrp:IsA("BasePart")) then
		return math.huge
	end
	return (hrp.Position - punkt.Position).Magnitude
end

-- pasek na telefonie: HUD widoczny (walka i scenki go chowają), po samouczku, bez otwartego okna i szuflady questów
local function wolnyEkran(): boolean
	local gui = player:FindFirstChildOfClass("PlayerGui")
	local hud = gui and gui:FindFirstChild("HUD")
	if not (gui and hud and hud:IsA("ScreenGui") and hud.Enabled) or player:GetAttribute("PoradnikTrwa") == true then
		return false
	end
	local szuflada = hud:FindFirstChild("QuestDrawer")
	if szuflada and szuflada:GetAttribute("Otwarta") == true then
		return false
	end
	for _, g in ipairs(gui:GetChildren()) do
		if g:IsA("ScreenGui") and g.Enabled and g:FindFirstChild("Backdrop") and (g:FindFirstChild("Holder") or g:FindFirstChild("Panel")) then
			return false -- okno gry (CandyRama: Holder, ekwipunek: Panel); HUD zostaje pod nim włączony
		end
	end
	return true
end

local function aktualne(s: Otwarte): boolean
	local kam = workspace.CurrentCamera
	return kam ~= nil and kam.CameraType ~= Enum.CameraType.Scriptable and odleglosc(s.karta) <= s.zasieg
		and (not s.dotykiem or wolnyEkran())
end

pokaz = function(s: Otwarte)
	local d = s.opisy[s.i]
	if (s.i > 0 and not d) or not aktualne(s) then
		return
	end
	local o = okienko or zbuduj()
	o.pasek.Visible, o.tresc.Visible = s.dotykiem, s.i > 0
	if d then
		local kolor = Color3.fromHex(Kit.Kolor[d.rz] or Kit.Kolor.common)
		o.obrys.Color, o.naglowek.BackgroundColor3 = kolor, kolor
		o.nazwa.Text, o.szansa.Text = d.nazwa, d.szansa
		o.premia.Text = if d.skill ~= "" then d.skill else "None yet"
		o.dochod.Text = (string.gsub(d.rybki, "/s", " fish / s"))
	else
		o.obrys.Color = Color3.fromHex("3E8FD8")
	end
	local gora = if s.dotykiem then H_PASKA else 0
	local h = gora + (if s.i > 0 then H_TRESCI else 0)
	o.tresc.Position = UDim2.fromOffset(0, gora - (if s.dotykiem then 4 else 0))
	o.panel.Size = UDim2.fromOffset(W, h)
	o.panel.Active = s.dotykiem -- myszy okienko nie zatrzymuje, inaczej wiersz pod nim traciłby najechanie
	if s.dotykiem then
		o.cena.Text = if type(s.opisy.cena) == "string" then s.opisy.cena else ""
		o.rybka.Visible = o.cena.Text ~= ""
		for i, ik in ipairs(o.ikony) do
			local e = s.opisy[i]
			local wybrany, przygas = i == s.i, if s.i > 0 and i ~= s.i then 0.45 else 0
			ik.b.Visible, ik.szansa.Visible = e ~= nil, e ~= nil
			if e then
				ik.b.Image, ik.ikona.Image, ik.szansa.Text = Kit.Ramka[e.rz] or Kit.Ramka.common, e.ikona, e.szansa
				ik.b.Size = UDim2.fromOffset(if wybrany then 66 else 60, if wybrany then 66 else 60)
				ik.b.ImageTransparency, ik.ikona.ImageTransparency = przygas, przygas
			end
		end
	end
	ustaw(o, s, h)
	otwarte = s
	schowajKarte(if s.dotykiem then s.karta else nil)
	o.gui.Enabled, o.panel.Visible = true, true
	wersja += 1
	local moja = wersja
	task.spawn(function()
		while otwarte == s and wersja == moja do
			task.wait(0.2)
			if otwarte == s and not aktualne(s) then
				M.ukryj()
			elseif otwarte == s and s.dotykiem then
				ustaw(o, s, h) -- obrót telefonu, AUTO pojawia się albo znika
			end
		end
	end)
end

-- telefon: pasek sam pojawia się przy najbliższym jajku
local pilnowanie = false
local function pilnuj()
	if pilnowanie then
		return
	end
	pilnowanie = true
	task.spawn(function()
		while true do
			task.wait(0.3)
			local o = odprawiona
			if o and odleglosc(o) > BLISKO + ZAPAS then
				odprawiona = nil
			end
			if otwarte == nil and dotyk() and wolnyEkran() then
				local z: Zestaw?, odl = nil, BLISKO
				for _, x in ipairs(zestawy) do
					local d = odleglosc(x.karta)
					if d <= odl and x.opisy[1] then
						z, odl = x, d
					end
				end
				if z and z.karta ~= odprawiona then
					pokaz({ karta = z.karta, i = 0, dotykiem = true, opisy = z.opisy, zasieg = BLISKO + ZAPAS })
				end
			end
		end
	end)
end

function M.podepnij(karta: BillboardGui, projekt: Frame, rzedy: { number }, wysokosc: number, opisy: any)
	-- Tablica w świecie bez AlwaysOnTop traci mysz i dotyk, gdy między kamerą a kartą stoi choćby niewidzialna ściana
	-- (próba 2.01.2027), dlatego pola są na osobnej, przezroczystej tablicy na wierzchu, położonej dokładnie na karcie.
	local nakladka = new("BillboardGui", { Name = "SzanseJajkaDotyk", AlwaysOnTop = true, Active = true, LightInfluence = 0,
		ResetOnSpawn = false, Size = karta.Size, StudsOffset = karta.StudsOffset, MaxDistance = karta.MaxDistance,
		Adornee = karta.Adornee, Enabled = karta.Enabled }, nil) :: BillboardGui
	local plansza = new("Frame", { Name = "Projekt", BackgroundTransparency = 1, Size = projekt.Size }, nakladka) :: Frame
	local skalaPol = new("UIScale", {}, plansza) :: UIScale
	local function dopasuj()
		skalaPol.Scale = math.max(0.01, nakladka.AbsoluteSize.X / projekt.Size.X.Offset)
	end
	nakladka:GetPropertyChangedSignal("AbsoluteSize"):Connect(dopasuj)
	dopasuj()
	karta:GetPropertyChangedSignal("Adornee"):Connect(function()
		nakladka.Adornee = karta.Adornee
	end)
	karta:GetPropertyChangedSignal("Enabled"):Connect(function()
		nakladka.Enabled = karta.Enabled and projekt.Visible -- scenka wyklucia chowa kartę
	end)
	local zestaw: Zestaw = { karta = karta, projekt = projekt, nakladka = nakladka, opisy = opisy }
	table.insert(zestawy, zestaw)
	pilnuj()
	karta.Destroying:Connect(function()
		nakladka:Destroy()
		local i = table.find(zestawy, zestaw)
		if i then
			table.remove(zestawy, i)
		end
	end)
	nakladka.Parent = player:WaitForChild("PlayerGui")
	local function pole(nazwa: string, y: number, h: number, z: number): TextButton
		return new("TextButton", { Name = nazwa, Text = "", AutoButtonColor = false, BackgroundColor3 = Color3.fromRGB(255, 214, 90),
			BackgroundTransparency = 1, BorderSizePixel = 0, Position = UDim2.fromOffset(60, y),
			Size = UDim2.fromOffset(520, h), ZIndex = z }, plansza) :: TextButton
	end
	-- stuknięcie w kartę (tylko dotyk, gdy paska nie ma: dalej od jajka albo po zamknięciu X-em)
	local function stukniecie(i: number)
		if dotyk() then
			pokaz({ karta = karta, i = i, dotykiem = true, opisy = opisy, zasieg = DALEKO })
		end
	end
	pole("StuknijKarte", 0, projekt.Size.Y.Offset, 6).Activated:Connect(function()
		stukniecie(0)
	end)
	for i, y in ipairs(rzedy) do
		local b = pole("Wiersz" .. i, y, wysokosc, 7)
		b.Activated:Connect(function()
			stukniecie(i)
		end)
		b.MouseEnter:Connect(function()
			if not dotyk() then
				b.BackgroundTransparency = 0.8
				pokaz({ karta = karta, i = i, dotykiem = false, opisy = opisy, zasieg = DALEKO })
			end
		end)
		b.MouseLeave:Connect(function()
			b.BackgroundTransparency = 1
			local s = otwarte
			if s and s.karta == karta and s.i == i and not s.dotykiem then
				M.ukryj()
			end
		end)
	end
end

return M
