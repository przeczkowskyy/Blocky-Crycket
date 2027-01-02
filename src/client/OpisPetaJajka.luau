--!strict
--[[
	OpisPetaJajka — opis peta z karty szans nad jajkiem (JajkoKoroweClient). Karol 2.01.2027 (zadanie: uwagi graczy):
	„przy jajku nie widać, co dają pety”. Najechanie myszą na wiersz karty, a na telefonie stuknięcie, otwiera obok karty
	okienko z premią i dochodem w zagrodzie — te same teksty co w oknie petów (serwer: OpisPetow i LogikaPetow.rybkiTekst).

	Karta wisi w świecie i na telefonie jej wiersz ma ok. 15 punktów wysokości, więc:
	  - okienko jest zwykłym ekranem (ScreenGui), nie tablicą w świecie;
	  - dotykiem otwiera je stuknięcie gdziekolwiek w kartę, a wybór peta to rząd dużych ikon w okienku.
	Zamyka je: zjazd myszą z wiersza, X, drugie stuknięcie w ten sam wiersz, odejście od jajka, scenka (karta albo kamera).

	podepnij(karta, projekt, rzedy, wysokosc, opisy): opisy[i] = { rz, nazwa, szansa, ikona, skill, rybki } — tabela karty,
	uzupełniana przy każdym odświeżeniu szans (bez wpisu wiersz nic nie robi).
]]
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local UIS = game:GetService("UserInputService")

local Kit = require(RS:WaitForChild("Shared"):WaitForChild("CandyKit")) :: any
local Rama = require(script.Parent:WaitForChild("CandyRama")) :: any
local new = Rama.new

local M = {}

local W, H_IKON, H_TRESCI = 380, 78, 172 -- piksele projektu okienka: pasek ikon (tylko dotyk) i treść
local DALEKO = 24 -- studów od jajka: dalej okienko samo znika
local BIEL = Color3.fromRGB(248, 254, 255)

type Otwarte = { karta: BillboardGui, i: number, dotykiem: boolean, opisy: { [number]: any } }
type Okienko = { gui: ScreenGui, panel: Frame, skala: UIScale, obrys: UIStroke, tresc: Frame, naglowek: Frame,
	nazwa: TextLabel, szansa: TextLabel, premia: TextLabel, dochod: TextLabel, x: ImageButton, ikony: { ImageButton } }
local okienko: Okienko? = nil
local otwarte: Otwarte? = nil
local wersja = 0
local pokaz: (Otwarte) -> ()

local function dotyk(): boolean
	return UIS.PreferredInput == Enum.PreferredInput.Touch or UIS:GetLastInputType() == Enum.UserInputType.Touch
end

function M.ukryj()
	otwarte = nil
	if okienko then
		-- także sam panel: scenki zapamiętują włączone ekrany i po sobie je przywracają, więc samo Enabled nie wystarcza
		okienko.gui.Enabled, okienko.panel.Visible = false, false
	end
end

local function zbuduj(): Okienko
	local gui = new("ScreenGui", { Name = "OpisPetaJajka", ResetOnSpawn = false, IgnoreGuiInset = true, Enabled = false,
		DisplayOrder = 6, ZIndexBehavior = Enum.ZIndexBehavior.Sibling }, nil) :: ScreenGui
	local panel = new("Frame", { Name = "Opis", BackgroundColor3 = BIEL, BorderSizePixel = 0 }, gui) :: Frame
	new("UICorner", { CornerRadius = UDim.new(0, 20) }, panel)
	local obrys = new("UIStroke", { Thickness = 4 }, panel) :: UIStroke
	local skala = new("UIScale", {}, panel) :: UIScale
	local tresc = new("Frame", { Name = "Tresc", BackgroundTransparency = 1, Size = UDim2.fromOffset(W, H_TRESCI) }, panel) :: Frame
	local naglowek = new("Frame", { Name = "Naglowek", BorderSizePixel = 0, Position = UDim2.fromOffset(10, 10),
		Size = UDim2.fromOffset(W - 20, 44) }, tresc) :: Frame
	new("UICorner", { CornerRadius = UDim.new(0, 13) }, naglowek)
	local lewo, prawo = Enum.TextXAlignment.Left, Enum.TextXAlignment.Right
	local nazwa = Rama.napis(naglowek, "", { Name = "Nazwa", Position = UDim2.fromOffset(12, 7), Size = UDim2.fromOffset(250, 30),
		TextXAlignment = lewo }, 28, 2.5)
	local szansa = Rama.napis(naglowek, "", { Name = "Szansa", Position = UDim2.fromOffset(266, 7), Size = UDim2.fromOffset(82, 30),
		TextXAlignment = prawo }, 28, 2.5)
	-- wiersze nazwane jak na karcie w oknie petów: BONUS i IN PET PEN
	local function wiersz(podpis: string, y: number, h: number): TextLabel
		Rama.napis(tresc, podpis, { Name = podpis, Position = UDim2.fromOffset(16, y), Size = UDim2.fromOffset(104, h),
			TextXAlignment = lewo, TextColor3 = Color3.fromHex("7C8AA8") }, 18, 0)
		return Rama.tresc(tresc, "", { Name = "Wartosc " .. podpis, Position = UDim2.fromOffset(128, y),
			Size = UDim2.fromOffset(W - 144, h), TextXAlignment = lewo, TextWrapped = true }, 20)
	end
	local premia = wiersz("BONUS", 62, 48)
	local dochod = wiersz("IN PET PEN", 118, 40)
	local o: Okienko = { gui = gui, panel = panel, skala = skala, obrys = obrys, tresc = tresc, naglowek = naglowek, nazwa = nazwa,
		szansa = szansa, premia = premia, dochod = dochod, ikony = {},
		x = new("ImageButton", { Name = "Zamknij", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromOffset(W - 2, 0), Size = UDim2.fromOffset(58, 58), ZIndex = 5 }, panel) }
	new("ImageLabel", { BackgroundTransparency = 1, Image = Kit.X, ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(38, 38), ZIndex = 5 }, o.x)
	o.x.Activated:Connect(M.ukryj)
	for i = 1, 5 do
		local b = new("ImageButton", { Name = "Pet" .. i, BackgroundTransparency = 1, AutoButtonColor = false,
			ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(46 + (i - 1) * 72, 44) },
			panel) :: ImageButton
		new("ImageLabel", { Name = "Ikona", BackgroundTransparency = 1, ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.78, 0.78) }, b)
		b.Activated:Connect(function()
			local s = otwarte
			if s and s.opisy[i] then
				pokaz({ karta = s.karta, i = i, dotykiem = true, opisy = s.opisy })
			end
		end)
		o.ikony[i] = b
	end
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	okienko = o
	return o
end

-- okienko obok karty: po prawej, a gdy się nie mieści — po lewej; zawsze całe na ekranie
local function ustaw(o: Okienko, s: Otwarte, h: number)
	local kam = workspace.CurrentCamera
	local punkt = s.karta.Adornee
	if not (kam and punkt and punkt:IsA("BasePart")) then
		return
	end
	local vp = kam.ViewportSize
	local sk = math.clamp(vp.Y / 620, 0.82, 1.3) -- telefon (390 punktów wysokości): ikony 49 punktów, tekst 16
	o.skala.Scale = sk
	local cf, p = kam.CFrame, s.karta.StudsOffset
	local srodek = kam:WorldToViewportPoint(punkt.Position + cf.RightVector * p.X + cf.UpVector * p.Y)
	local pol, sz, wys = s.karta.AbsoluteSize.X / 2 + 14, W * sk, h * sk
	local brzeg = if s.dotykiem then 56 else 12 -- telefon: miejsce na wcięcie ekranu i X
	local x = srodek.X + pol
	if x + sz > vp.X - brzeg then
		x = srodek.X - pol - sz
	end
	o.panel.Position = UDim2.fromOffset(math.clamp(x, brzeg, math.max(brzeg, vp.X - sz - brzeg)),
		math.clamp(srodek.Y - wys / 2, 30, math.max(30, vp.Y - wys - 12)))
end

local function aktualne(s: Otwarte): boolean
	local kam = workspace.CurrentCamera
	local punkt = s.karta.Adornee
	local postac = Players.LocalPlayer.Character
	local hrp = postac and postac:FindFirstChild("HumanoidRootPart")
	return s.karta.Parent ~= nil and s.karta.Enabled and kam ~= nil and kam.CameraType ~= Enum.CameraType.Scriptable
		and punkt ~= nil and punkt:IsA("BasePart") and hrp ~= nil and hrp:IsA("BasePart")
		and (hrp.Position - punkt.Position).Magnitude <= DALEKO
end

pokaz = function(s: Otwarte)
	local d = s.opisy[s.i]
	if not d or not aktualne(s) then
		return
	end
	local o = okienko or zbuduj()
	local kolor = Color3.fromHex(Kit.Kolor[d.rz] or Kit.Kolor.common)
	o.obrys.Color, o.naglowek.BackgroundColor3 = kolor, kolor
	o.nazwa.Text, o.szansa.Text = d.nazwa, d.szansa
	o.premia.Text = if d.skill ~= "" then d.skill else "None yet"
	o.dochod.Text = (string.gsub(d.rybki, "/s", " fish / s"))
	local gora = if s.dotykiem then H_IKON else 0
	o.tresc.Position = UDim2.fromOffset(0, gora)
	o.panel.Size = UDim2.fromOffset(W, gora + H_TRESCI)
	o.panel.Active = s.dotykiem -- myszy okienko nie zatrzymuje, inaczej wiersz pod nim traciłby najechanie
	o.x.Visible = s.dotykiem
	for i, b in ipairs(o.ikony) do
		local e = s.opisy[i]
		b.Visible = s.dotykiem and e ~= nil
		if e then
			local ik = b:FindFirstChild("Ikona") :: ImageLabel
			b.Image, ik.Image = Kit.Ramka[e.rz] or Kit.Ramka.common, e.ikona
			b.Size = UDim2.fromOffset(if i == s.i then 68 else 60, if i == s.i then 68 else 60)
			b.ImageTransparency, ik.ImageTransparency = if i == s.i then 0 else 0.45, if i == s.i then 0 else 0.45
		end
	end
	ustaw(o, s, gora + H_TRESCI)
	otwarte = s
	o.gui.Enabled, o.panel.Visible = true, true
	wersja += 1
	local moja = wersja
	task.spawn(function()
		while otwarte == s and wersja == moja do
			task.wait(0.2)
			if otwarte == s and not aktualne(s) then
				M.ukryj()
			end
		end
	end)
end

function M.podepnij(karta: BillboardGui, projekt: Frame, rzedy: { number }, wysokosc: number, opisy: { [number]: any })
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
		nakladka.Enabled = karta.Enabled -- scenka wyklucia chowa kartę
	end)
	karta.Destroying:Connect(function()
		nakladka:Destroy()
	end)
	nakladka.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	local function pole(nazwa: string, y: number, h: number, z: number): TextButton
		return new("TextButton", { Name = nazwa, Text = "", AutoButtonColor = false, BackgroundColor3 = Color3.fromRGB(255, 214, 90),
			BackgroundTransparency = 1, BorderSizePixel = 0, Position = UDim2.fromOffset(60, y),
			Size = UDim2.fromOffset(520, h), ZIndex = z }, plansza) :: TextButton
	end
	-- stuknięcie (tylko dotyk): ten sam pet drugi raz = zamknij; obok wierszy — otwiera od pierwszego peta
	local function stukniecie(i: number, obok: boolean)
		if not dotyk() then
			return
		end
		local s = otwarte
		if s and s.karta == karta and (obok or s.i == i) then
			M.ukryj()
		else
			pokaz({ karta = karta, i = i, dotykiem = true, opisy = opisy })
		end
	end
	pole("StuknijKarte", 0, projekt.Size.Y.Offset, 6).Activated:Connect(function()
		stukniecie(1, true)
	end)
	for i, y in ipairs(rzedy) do
		local b = pole("Wiersz" .. i, y, wysokosc, 7)
		b.Activated:Connect(function()
			stukniecie(i, false)
		end)
		b.MouseEnter:Connect(function()
			if not dotyk() then
				b.BackgroundTransparency = 0.8
				pokaz({ karta = karta, i = i, dotykiem = false, opisy = opisy })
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
