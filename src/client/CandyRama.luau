--!strict
--[[
	CandyRama — wspólna rama okien Candy Sky złożona z części wygenerowanych według makiet (Index 08–09, sklep
	za Robuxy 11; Shared.CandyKit.Okna, tools/indeks_sklep_candy_czesci.py): płyta okna w 4 kaflach, tytuł na
	żółtym banerze, X (D-258), przyciemnione tło, animacja otwierania i zamykania, Esc.

	Panel jest w pikselach ekranu projektu 1920 × 1080 (jak makiety) i ma UIScale dopasowania do ekranu
	(Shared.CandyOkno). Zawartość okna kładzie się funkcją P(x, y) — punkt makiety -> przesunięcie w panelu.

	local r = CandyRama.zbuduj(gui, { tytul = "INDEX", przyZamknieciu = function() ... end })
	opcje.czyMozna (opcjonalnie) — funkcja; gdy zwraca false, X, Esc i kliknięcie tła nie zamykają okna (np. w trakcie kucia)
	r.panel, r.P, r.wnetrze (Frame w białym polu okna), r.otworz(), r.zamknij(), r.otwarte()
]]
local RS = game:GetService("ReplicatedStorage")
local TS = game:GetService("TweenService")
local UIS = game:GetService("UserInputService")

local Shared = RS:WaitForChild("Shared")
local Kit = require(Shared:WaitForChild("CandyKit")) :: any
local CandyOkno = require(Shared:WaitForChild("CandyOkno")) :: any
local Liczby = require(Shared:WaitForChild("Liczby")) :: any
local Players = game:GetService("Players")

local CandyRama = {}

CandyRama.INK = Color3.fromRGB(20, 14, 18)
CandyRama.GRANAT = Color3.fromHex("1A2C58")
CandyRama.NIEB_TXT = Color3.fromHex("4E7AAC")
CandyRama.LG = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
CandyRama.FREDOKA = Font.new("rbxasset://fonts/families/FredokaOne.json")
local QUICK = TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local POP = TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
local CZEKAJ_NA_GRAFIKI = 0.6 -- s: najdłuższe czekanie płyty okna na swoje obrazki (Karol 17.12, opis w zbuduj)

function CandyRama.new(class: string, props: { [string]: any }, parent: Instance?): any
	local o = Instance.new(class)
	for k, v in pairs(props) do
		(o :: any)[k] = v
	end
	if parent then
		o.Parent = parent
	end
	return o
end
local new = CandyRama.new

-- napis Luckiest Guy z ciemnym obrysem (obrys = 0: bez obrysu); px = najwyższa wysokość liter
function CandyRama.napis(parent: Instance, tekst: string, props: { [string]: any }, px: number, obrys: number?): TextLabel
	local t = new("TextLabel", { BackgroundTransparency = 1, FontFace = CandyRama.LG, Text = tekst, TextColor3 = Color3.new(1, 1, 1),
		TextScaled = true, Active = false }, nil)
	for k, v in pairs(props) do
		(t :: any)[k] = v
	end
	new("UITextSizeConstraint", { MaxTextSize = math.max(8, math.round(px)), MinTextSize = 6 }, t)
	local g = if obrys ~= nil then obrys else math.max(2, px * 0.09)
	if g > 0 then
		new("UIStroke", { Color = CandyRama.INK, Thickness = g, LineJoinMode = Enum.LineJoinMode.Round }, t)
	end
	t.Parent = parent
	return t
end

-- zwykły tekst Fredoka bez obrysu
function CandyRama.tresc(parent: Instance, tekst: string, props: { [string]: any }, px: number): TextLabel
	local p = { FontFace = CandyRama.FREDOKA, TextColor3 = CandyRama.GRANAT }
	for k, v in pairs(props) do
		p[k] = v
	end
	return CandyRama.napis(parent, tekst, p, px, 0)
end

-- część { obraz, szer, wys } jako obraz rozciągany 9-polowo (rogi o promieniu `rog` w pikselach obrazu zostają)
-- klasa: "ImageLabel" (domyślnie) albo "ImageButton"
function CandyRama.plytka(parent: Instance, czesc: { any }, props: { [string]: any }, rog: number?, skalaRogu: number?,
	klasa: string?): any
	local w, h = czesc[2], czesc[3]
	local r = rog or math.floor(math.min(w, h) / 2) - 2
	local p: { [string]: any } = { BackgroundTransparency = 1, Image = czesc[1], ScaleType = Enum.ScaleType.Slice,
		SliceCenter = Rect.new(r, r, math.max(r + 1, w - r), math.max(r + 1, h - r)), SliceScale = skalaRogu or 1 }
	if klasa == "ImageButton" then
		p.AutoButtonColor = false
	end
	for k, v in pairs(props) do
		p[k] = v
	end
	return new(klasa or "ImageLabel", p, parent)
end

-- przycisk z podskokiem przy najechaniu i wciśnięciu
-- wzrost: o ile rośnie po najechaniu (domyślnie 0,05); szerokie wiersze dostają mniej, żeby nie wychodziły za panel
function CandyRama.sprezyna(b: GuiButton, wzrost: number?)
	local duzy = 1 + (wzrost or 0.05)
	local sc = b:FindFirstChildOfClass("UIScale") or new("UIScale", {}, b)
	b.MouseEnter:Connect(function()
		TS:Create(sc, QUICK, { Scale = duzy }):Play()
	end)
	b.MouseLeave:Connect(function()
		TS:Create(sc, QUICK, { Scale = 1 }):Play()
	end)
	b.MouseButton1Down:Connect(function()
		TS:Create(sc, QUICK, { Scale = 0.94 }):Play()
	end)
	b.MouseButton1Up:Connect(function()
		TS:Create(sc, QUICK, { Scale = duzy }):Play()
	end)
end

--[[ Licznik Rybek gracza (Paweł 14.12.2026: „dodaj w prawym rogu tam przed X w oknach ile rybek ma gracz”): ta sama
	pigułka z „+”, co licznik Diamentów w sklepie (Kit.Okna.Sklep.Licznik, 409 × 120), z rybką z HUD (Kit.Menu.Rybka) na
	lewym końcu i liczbą przez Liczby.skrot. Liczba z atrybutu gracza Gold (z niego serwer pobiera opłaty kuźni i maga),
	odświeżana od razu przy zmianie. „+” woła naPlus (okna: zamknij i otwórz sklep — tam 2X GOLD). Rozmiar i położenie
	podaje okno w props (Position, Size w pikselach panelu: szerokość 250, wysokość 250 × 120 / 409). ]]
function CandyRama.licznikRybek(parent: Instance, props: { [string]: any }, naPlus: (() -> ())?): ImageLabel
	local S = Kit.Okna.Sklep
	local p: { [string]: any } = { Name = "Rybki", BackgroundTransparency = 1, Image = S.Licznik[1], AnchorPoint = Vector2.new(0.5, 0.5),
		ScaleType = Enum.ScaleType.Fit, ZIndex = 6 }
	for k, v in pairs(props) do
		p[k] = v
	end
	local licznik = new("ImageLabel", p, parent)
	local z = licznik.ZIndex
	new("ImageLabel", { Name = "Rybka", BackgroundTransparency = 1, Image = Kit.Menu.Rybka, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.005, 0.47), Size = UDim2.fromScale(0.3, 1.05), ScaleType = Enum.ScaleType.Fit, ZIndex = z + 1 }, licznik)
	local liczba = CandyRama.napis(licznik, "0", { Name = "Liczba", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.47, 0.5),
		Size = UDim2.fromScale(0.42, 0.6), ZIndex = z + 1 }, 32, 3) -- 22.12: węższa (było 0,5), bo „993.7K” dotykało „+”
	local plus = new("ImageButton", { Name = "Plus", BackgroundTransparency = 1, AutoButtonColor = false, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.865, 0.5), Size = UDim2.fromScale(0.25, 1.15), Image = "", ZIndex = z + 2 }, licznik)
	if naPlus then
		plus.Activated:Connect(naPlus)
	end
	local gracz = Players.LocalPlayer
	local function odswiez()
		if licznik:GetAttribute("Recznie") then
			return -- liczbę prowadzi animacja (np. Rybki lecące po sprzedaży w EQ); po niej atrybut znika i liczba wraca do Gold
		end
		local g = gracz:GetAttribute("Gold")
		liczba.Text = Liczby.skrot(if type(g) == "number" then g else 0)
	end
	gracz:GetAttributeChangedSignal("Gold"):Connect(odswiez)
	licznik:GetAttributeChangedSignal("Recznie"):Connect(odswiez)
	odswiez()
	return licznik
end

-- otwarcie sklepu z „+” licznika Rybek: ten sam sygnał co przycisk Shop w HUD (SklepRobuxClient go słucha)
function CandyRama.otworzSklep()
	local e = RS:FindFirstChild("HUDButtonPressed")
	if e and e:IsA("BindableEvent") then
		(e :: BindableEvent):Fire("Shop")
	end
end

export type Rama = {
	panel: Frame,
	wnetrze: Frame,
	P: (x: number, y: number) -> UDim2,
	W: { number },
	otworz: () -> (),
	zamknij: () -> (),
	otwarte: () -> boolean,
	zamknijPrzycisk: ImageButton,
}

function CandyRama.zbuduj(gui: ScreenGui, opcje: { tytul: string, przyZamknieciu: (() -> ())?, czyMozna: (() -> boolean)?,
	licznikRybek: boolean? }): Rama
	local O = Kit.Okna
	gui.Enabled = false
	gui.IgnoreGuiInset = true
	gui.ResetOnSpawn = false
	-- Karol 15.12, telefon: okno zostaje w obszarze bezpiecznym, a ściemnienie (Backdrop) wychodzi poza niego do krawędzi
	pcall(function()
		(gui :: any).ClipToDeviceSafeArea = false
	end)
	for _, c in ipairs(gui:GetChildren()) do
		c:Destroy() -- stara zawartość z pliku GUI — okno buduje się tutaj
	end
	local PX0, PY0 = O.Panel[1], O.Panel[2]
	local PW, PH = O.Panel[3] - O.Panel[1], O.Panel[4] - O.Panel[2]
	local function P(x: number, y: number): UDim2
		return UDim2.fromOffset(x - PX0, y - PY0)
	end

	local backdrop = new("TextButton", { Name = "Backdrop", Position = UDim2.fromOffset(-400, -400), Size = UDim2.new(1, 800, 1, 800),
		BackgroundColor3 = Color3.new(0, 0, 0), BackgroundTransparency = 0.45, Text = "", AutoButtonColor = false, BorderSizePixel = 0 }, gui)
	backdrop:SetAttribute("BezDzwieku", true)
	local holder = new("Frame", { Name = "Holder", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 }, gui)
	local animScale = new("UIScale", {}, holder)
	local panel = new("Frame", { Name = "Panel", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(PW, PH), BackgroundTransparency = 1, Active = true }, holder)
	new("UIScale", {}, panel)
	CandyOkno.dopasuj(panel)
	-- Karol 26.12.2026 (zadanie: zakupy przed premierą): dotknięcie tła albo obrazka w oknie nie może go zamknąć. Sam
	-- panel.Active nie zatrzymuje kliknięcia przed przyciskiem Backdrop pod spodem (próba 26.12), przycisk zatrzymuje
	-- (tak samo mają okna ekwipunku i petów).
	new("TextButton", { Name = "InputBlocker", BackgroundTransparency = 1, Text = "", AutoButtonColor = false, Selectable = false,
		Size = UDim2.fromScale(1, 1), ZIndex = 0 }, panel):SetAttribute("BezDzwieku", true)
	for i = 1, 4 do
		local cx, cy = (i - 1) % 2, (i - 1) // 2
		new("ImageLabel", { Name = "Art" .. i, BackgroundTransparency = 1, Image = O.Plyta[i], Position = UDim2.fromScale(cx * 0.5, cy * 0.5),
			Size = UDim2.new(0.5, 1, 0.5, 1), ZIndex = 1 }, panel)
	end
	local W = O.Wnetrze
	local wnetrze = new("Frame", { Name = "Wnetrze", Position = P(W[1], W[2]), Size = UDim2.fromOffset(W[3] - W[1], W[4] - W[2]),
		BackgroundTransparency = 1, ZIndex = 2 }, panel)

	local bx, by = (O.Baner[1] + O.Baner[3]) / 2, (O.Baner[2] + O.Baner[4]) / 2
	CandyRama.napis(panel, opcje.tytul, { Name = "Title", AnchorPoint = Vector2.new(0.5, 0.5), Position = P(bx, by - 2),
		Size = UDim2.fromOffset((O.Baner[3] - O.Baner[1]) * 0.78, (O.Baner[4] - O.Baner[2]) * 0.66), ZIndex = 6 }, 70, 4)

	local zamknijPrzycisk = new("ImageButton", { Name = "CloseButton", AnchorPoint = Vector2.new(0.5, 0.5), Position = P(1787, 113),
		Size = UDim2.fromOffset(96, 96), BackgroundTransparency = 1, Image = Kit.X, ScaleType = Enum.ScaleType.Fit,
		AutoButtonColor = false, ZIndex = 8 }, panel)
	CandyRama.sprezyna(zamknijPrzycisk)

	local otwarteF, zamykanie = false, false
	-- Karol 17.12 (zadanie: UI na telefonie — „wiele komponentów miga i buguje się podczas otwierania sklepu”).
	-- Pomiar 17.12 (telefon w Studio): przy pierwszym otwarciu sklepu 20 obrazków (tła kart, guziki cen, handlarz)
	-- doczytywało się jeszcze 0,4 s po pokazaniu okna, choć PreloadUI je rozgrzał — wypadły z pamięci, gdy po nich
	-- rozgrzewało się ok. 1000 ikon. Teraz tło ściemnia się od razu, a płyta okna wyskakuje dopiero, gdy jej widoczne
	-- obrazki są gotowe (rozgrzewane jak w PreloadUI: 1 × 1 px, prawie przezroczyste), najdłużej CZEKAJ_NA_GRAFIKI s.
	-- Gdy wszystko jest w pamięci, okno wyskakuje bez czekania. Atrybuty gui dla prób: CzekanieMs, BrakiGrafik.
	local nrOtwarcia, zleObrazki = 0, {} :: { [string]: boolean }
	local function brakujaceObrazki(): { string }
		local ids, byl = {}, {}
		for _, d in ipairs(panel:GetDescendants()) do
			if (d:IsA("ImageLabel") or d:IsA("ImageButton")) and not (d :: any).IsLoaded then
				local id = (d :: any).Image
				local widoczny = true
				local p: Instance? = d
				while p and p ~= panel do
					if p:IsA("GuiObject") and not p.Visible then
						widoczny = false
						break
					end
					p = p.Parent
				end
				if widoczny and id ~= "" and not byl[id] and not zleObrazki[id] then
					byl[id] = true
					table.insert(ids, id)
				end
			end
		end
		return ids
	end
	local function pop()
		holder.Visible = true
		animScale.Scale = 0.8
		TS:Create(animScale, POP, { Scale = 1 }):Play()
	end
	local function otworz()
		zamykanie = false
		otwarteF = true
		gui.Enabled = true
		backdrop.BackgroundTransparency = 1
		TS:Create(backdrop, TweenInfo.new(0.2), { BackgroundTransparency = 0.45 }):Play()
		nrOtwarcia += 1
		local nr = nrOtwarcia
		local braki = brakujaceObrazki()
		gui:SetAttribute("BrakiGrafik", #braki)
		if #braki == 0 then
			gui:SetAttribute("CzekanieMs", 0)
			pop()
			return
		end
		holder.Visible = false
		local etykiety = {}
		for _, id in ipairs(braki) do
			table.insert(etykiety, CandyRama.new("ImageLabel", { Name = "Podgrzewanie", BackgroundTransparency = 1,
				Size = UDim2.fromOffset(1, 1), ImageTransparency = 0.99, Image = id }, gui))
		end
		task.spawn(function()
			local t0 = os.clock()
			while os.clock() - t0 < CZEKAJ_NA_GRAFIKI do
				local gotowe = true
				for _, l in ipairs(etykiety) do
					if not l.IsLoaded then
						gotowe = false
						break
					end
				end
				if gotowe then
					break
				end
				task.wait()
			end
			for _, l in ipairs(etykiety) do
				if not l.IsLoaded then
					zleObrazki[l.Image] = true -- nie wczytał się w czasie: przy następnym otwarciu na niego nie czekamy
				end
				l:Destroy()
			end
			gui:SetAttribute("CzekanieMs", math.floor((os.clock() - t0) * 1000))
			if nr == nrOtwarcia and otwarteF then
				pop()
			end
		end)
	end
	local function zamknij()
		if zamykanie or not otwarteF then
			return
		end
		if opcje.czyMozna and not opcje.czyMozna() then
			return
		end
		zamykanie = true
		otwarteF = false
		TS:Create(backdrop, TweenInfo.new(0.15), { BackgroundTransparency = 1 }):Play()
		local t = TS:Create(animScale, TweenInfo.new(0.15, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Scale = 0.85 })
		t.Completed:Connect(function()
			if zamykanie then
				gui.Enabled = false
				zamykanie = false
			end
		end)
		t:Play()
		if opcje.przyZamknieciu then
			opcje.przyZamknieciu()
		end
	end
	zamknijPrzycisk.Activated:Connect(zamknij)
	backdrop.Activated:Connect(zamknij)
	-- licznik Rybek przed X (14.12.2026, Paweł) — w miejscu licznika Diamentów sklepu; okna włączają go opcją licznikRybek
	if opcje.licznikRybek then
		CandyRama.licznikRybek(panel, { Position = P(1530, 133), Size = UDim2.fromOffset(250, 250 * Kit.Okna.Sklep.Licznik[3] / Kit.Okna.Sklep.Licznik[2]) },
			function()
				if opcje.czyMozna and not opcje.czyMozna() then
					return
				end
				zamknij()
				CandyRama.otworzSklep()
			end)
	end
	UIS.InputBegan:Connect(function(input, przetworzone)
		if otwarteF and not przetworzone and input.KeyCode == Enum.KeyCode.Escape then
			zamknij()
		end
	end)

	return {
		panel = panel,
		wnetrze = wnetrze,
		P = P,
		W = W,
		otworz = otworz,
		zamknij = zamknij,
		otwarte = function()
			return otwarteF
		end,
		zamknijPrzycisk = zamknijPrzycisk,
	}
end

-- Granatowy obrys pola okna (Paweł 24.12.2026: „w karcie shop dodaj outline jak na każdym innym oknie”): leży na jasnej
-- linii wmalowanej w płytę (pomiar: x 101–1884, y 212–1036 z 1984 × 1150 px). Dla okien, których treść leży wprost na
-- płycie; tam, gdzie pole zakrywają panele, obrys dają im ObrysyOkienClient.
function CandyRama.obrysPola(r: Rama, z: number?): Frame
	local f = new("Frame", { Name = "ObrysPola", BackgroundTransparency = 1, Active = false, Position = r.P(189, 224),
		Size = UDim2.fromOffset(1544, 710), ZIndex = z or 2 }, r.panel)
	new("UICorner", { CornerRadius = UDim.new(0, 21) }, f)
	new("UIStroke", { Name = "ObrysOkna", Color = Color3.fromHex("1C2D57"), Thickness = 4, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, f)
	return f
end

return CandyRama
