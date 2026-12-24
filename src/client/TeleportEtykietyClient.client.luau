--!strict
--[[
	TeleportEtykietyClient — guziki i napisy Candy Sky na teleporcie przez chmury (makieta 12, D-261; Paweł 9.12:
	„zostawiamy to, co zrobił Karol, tylko dodajmy tam nasze przyciski i opcje jak na makiecie”).

	Teleport (kamera, chmury, makieta pasa, wybór, odmowa, przeniesienie) to pakiet Karola swiat/teleport_chmury —
	ten skrypt niczego w nim nie zmienia: tylko patrzy i rysuje własną nakładkę w PlayerGui.
	- Faza wyboru krainy = w PlayerGui jest ScreenGui Karola „TeleportChmuryPodpowiedz” z napisem krain (przy wyborze
	  punktu w krainie ten sam ekran ma napis punktów — wtedy nakładki nie ma). Jego jednolinijkowa podpowiedź jest
	  na ten czas chowana (tylko Visible u gracza), zastępuje ją podtytuł PICK A LAND TO TRAVEL.
	- Pod każdą płytką pigułka z nazwą krainy: wskazana — żółta, obecna — zielona z YOU ARE HERE, Miasteczko —
	  pomarańczowa, otwarta — niebieska, zamknięta — szara z granatową plakietką LOCKED i kłódką.
	- Wskazana zamknięta kraina: biały dymek BEAT THE <poprzednia> BOSS FIRST ze strzałką.
	- BACK: czerwona pigułka na dole.
	- 24.12.2026 (Paweł: „przyciski przy przejściu przez krainy są tylko rysowane”): pigułki krain, plakietki pod nimi
	  i BACK to prawdziwe przyciski (ImageButton: najechanie, wciśnięcie). Dawniej były obrazami i stuknięcie w nazwę
	  krainy przechodziło do klienta Karola jako „obok pasa” = rezygnacja. Kliknięcie zgłaszamy zdarzeniem „Wybor”
	  w ekranie podpowiedzi (tworzy je KlientTeleportu); bez niego zostają zwykłe obrazy. Selectable = false: pad
	  i klawiatura sterują jak dotąd (strzałki, A, B).
	Stan czytany z makiety Karola: płytki Makieta/Krainy/<id>, kłódki (atrybut Klodka, widoczne = zamknięta),
	wskazanie (jego Highlight „TeleportChmuryPodswietlenie” na płytce), obecna kraina z Dane.krainy[].obszary_xz.
]]
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local C = require(script.Parent:WaitForChild("CandyMale")) :: any
local Kit = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("CandyKit")) :: any

local gracz = Players.LocalPlayer
local ekrany = gracz:WaitForChild("PlayerGui")
local CZERWONY_TXT = Color3.fromRGB(240, 84, 72)

local kontener = workspace:WaitForChild("TeleportChmury", 120)
if not kontener then
	return
end
local okDane, Dane = pcall(function()
	return require(kontener:WaitForChild("Dane", 30) :: ModuleScript) :: any
end)
if not okDane or type(Dane) ~= "table" then
	return
end
local TEKSTY_PUNKTOW = {}
if type(Dane.punkty) == "table" then
	for _, k in ipairs({ "podpowiedz", "podpowiedz_dotyk", "podpowiedz_pad" }) do
		if type(Dane.punkty[k]) == "string" then
			TEKSTY_PUNKTOW[Dane.punkty[k]] = true
		end
	end
end

type Kraina = { id: string, napis: string, model: Model?, klodki: { BasePart }, pig: any, txt: TextLabel,
	pod: any, podTxt: TextLabel, klodka: ImageLabel? }

local function obecnaKraina(): string?
	local postac = gracz.Character
	local hrp = postac and postac:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not hrp then
		return nil
	end
	local p = hrp.Position
	for _, dk in ipairs(Dane.krainy) do
		for _, o in ipairs(dk.obszary_xz or {}) do
			if p.X >= o[1] and p.X <= o[2] and p.Z >= o[3] and p.Z <= o[4] then
				return dk.id
			end
		end
	end
	return nil
end

local aktywna: { gui: ScreenGui, polaczenie: RBXScriptConnection, podpowiedz: GuiObject? }? = nil

local function zakoncz()
	if aktywna then
		aktywna.polaczenie:Disconnect()
		aktywna.gui:Destroy()
		aktywna = nil
	end
end

local function zacznij(podpowiedzGui: ScreenGui)
	zakoncz()
	-- Karol 18.12 (zadanie: otwarcie Pustyni, D-302): od podpowiedzi w stylu Candy Sky „Podpowiedz” to pigułka
	-- (ImageLabel z TextLabel „Tekst” w środku), a .Text na ImageLabel rzucał błąd i nakładka TELEPORT nie powstawała
	local napisKarola = podpowiedzGui:FindFirstChild("Podpowiedz") :: GuiObject?
	local tekstKarola: TextLabel? = nil
	if napisKarola and napisKarola:IsA("TextLabel") then
		tekstKarola = napisKarola :: any
	elseif napisKarola then
		tekstKarola = napisKarola:FindFirstChildWhichIsA("TextLabel", true) :: TextLabel?
	end
	if tekstKarola and TEKSTY_PUNKTOW[tekstKarola.Text] then
		return -- wybór punktu w krainie: bez nakładki
	end
	local makieta = kontener:FindFirstChild("Makieta")
	local folder = makieta and makieta:FindFirstChild("Krainy")
	if not folder then
		return
	end
	if napisKarola then
		napisKarola.Visible = false
	end
	local obecna = obecnaKraina()

	local gui = Instance.new("ScreenGui")
	gui.Name = "TeleportEtykiety"
	gui.ResetOnSpawn, gui.IgnoreGuiInset, gui.DisplayOrder = false, true, 6
	gui.Parent = ekrany

	-- tytuł i podtytuł (ułamki ekranu, wysokość z proporcji)
	local function wProporcji(o: GuiObject, ar: number)
		local c = Instance.new("UIAspectRatioConstraint")
		c.AspectRatio, c.DominantAxis = ar, Enum.DominantAxis.Width
		c.Parent = o
	end
	-- prawdziwe przyciski tylko, gdy klient teleportu przyjmuje zgłoszenia
	local zdarzenie = podpowiedzGui:FindFirstChild("Wybor") :: BindableEvent?
	local KLASA = if zdarzenie then "ImageButton" else "ImageLabel"
	local function guzik(o: any, co: string, id: string?)
		if not zdarzenie then
			return
		end
		local skala = Instance.new("UIScale")
		skala.Parent = o
		local function do_(v: number)
			TweenService:Create(skala, TweenInfo.new(0.09), { Scale = v }):Play()
		end
		o.MouseEnter:Connect(function()
			do_(1.05)
			if id then
				zdarzenie:Fire("wskaz", id)
			end
		end)
		o.MouseLeave:Connect(function()
			do_(1)
		end)
		o.MouseButton1Down:Connect(function()
			do_(0.93)
		end)
		o.MouseButton1Up:Connect(function()
			do_(1)
		end)
		o.Activated:Connect(function()
			do_(1)
			zdarzenie:Fire(co, id)
		end)
	end

	local tytul = C.pigulka(gui, "Zolta", { Name = "Tytul", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.04),
		Size = UDim2.fromScale(0.27, 1) })
	wProporcji(tytul, 5.9)
	C.napis(tytul, "TELEPORT", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.46),
		Size = UDim2.fromScale(0.8, 0.64) }, 64, 4)
	local pod = C.pigulka(gui, "Granatowa", { Name = "Podtytul", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.135),
		Size = UDim2.fromScale(0.22, 1) })
	wProporcji(pod, 9)
	C.napis(pod, "PICK A LAND TO TRAVEL", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.48),
		Size = UDim2.fromScale(0.84, 0.56) }, 28, 2)
	local back = C.pigulka(gui, "Czerwona", { Name = "Back", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 0.95),
		Size = UDim2.fromScale(0.155, 1), Selectable = false }, KLASA)
	wProporcji(back, 3.8)
	-- na telefonie BACK nie mniejszy niż cel dotyku (44 pkt wysokości)
	local minimum = Instance.new("UISizeConstraint")
	minimum.MinSize = Vector2.new(152, 40)
	minimum.Parent = back
	if gui.AbsoluteSize.Y > 0 and gui.AbsoluteSize.Y < 500 then
		back.Position = UDim2.fromScale(0.5, 0.98) -- niski ekran: pod plakietkami LOCKED
	end
	guzik(back, "wstecz")
	C.napis(back, "BACK", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.45),
		Size = UDim2.fromScale(0.7, 0.6) }, 56, 4)

	-- dymek odmowy nad wskazaną zamkniętą krainą
	local dymek = C.dymek(gui, { Name = "Odmowa", AnchorPoint = Vector2.new(0.5, 1), Visible = false, ZIndex = 4 })
	local dymekTxt = C.napis(dymek, "", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.48),
		Size = UDim2.fromScale(0.88, 0.5), ZIndex = 4 }, 30, 2)
	dymekTxt.TextColor3 = CZERWONY_TXT
	local strzalka = C.obraz(gui, "StrzalkaDol", { Name = "OdmowaStrzalka", AnchorPoint = Vector2.new(0.5, 0), Visible = false, ZIndex = 5 })

	local krainy: { Kraina } = {}
	for _, dk in ipairs(Dane.krainy) do
		local model = folder:FindFirstChild(dk.id)
		local k: any = { id = dk.id, napis = tostring(dk.napis or dk.nazwa or dk.id), model = model, klodki = {} }
		if model then
			for _, d in ipairs(model:GetDescendants()) do
				if d:IsA("BasePart") and d:GetAttribute("Klodka") then
					table.insert(k.klodki, d)
				end
			end
		end
		k.pig = C.pigulka(gui, "Szara", { Name = "Kraina_" .. dk.id, AnchorPoint = Vector2.new(0.5, 0), ZIndex = 2,
			Selectable = false }, KLASA)
		guzik(k.pig, "wybierz", dk.id)
		k.txt = C.napis(k.pig, string.upper(k.napis), { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.46),
			Size = UDim2.fromScale(0.84, 0.6), ZIndex = 2 }, 40, 3)
		k.pod = C.pigulka(gui, "Granatowa", { Name = "Stan_" .. dk.id, AnchorPoint = Vector2.new(0.5, 0), ZIndex = 2,
			Selectable = false }, KLASA)
		guzik(k.pod, "wybierz", dk.id)
		k.podTxt = C.napis(k.pod, "LOCKED", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.58, 0.48),
			Size = UDim2.fromScale(0.6, 0.62), ZIndex = 2 }, 26, 2)
		local kl = Instance.new("ImageLabel")
		kl.Name = "Klodka"
		kl.BackgroundTransparency, kl.Image, kl.ScaleType = 1, Kit.Ikona.Klodka, Enum.ScaleType.Fit
		kl.AnchorPoint, kl.Position, kl.Size = Vector2.new(0, 0.5), UDim2.fromScale(0.03, 0.46), UDim2.fromScale(0.26, 1.2)
		kl.ZIndex = 3
		kl.Parent = k.pod
		k.klodka = kl
		table.insert(krainy, k :: Kraina)
	end

	local kam = workspace.CurrentCamera
	local function naEkran(p: Vector3): Vector2
		local s = kam:WorldToViewportPoint(p)
		return Vector2.new(s.X, s.Y)
	end
	-- obrys płytki na ekranie (8 rogów pudełka) i środek dolnej krawędzi
	local function obrys(model: Model): (number, number, number, number)
		local cf, roz = model:GetBoundingBox()
		local x0, y0, x1, y1 = math.huge, math.huge, -math.huge, -math.huge
		for _, sx in ipairs({ -0.5, 0.5 }) do
			for _, sy in ipairs({ -0.5, 0.5 }) do
				for _, sz in ipairs({ -0.5, 0.5 }) do
					local s = naEkran((cf * CFrame.new(roz.X * sx, roz.Y * sy, roz.Z * sz)).Position)
					x0, y0, x1, y1 = math.min(x0, s.X), math.min(y0, s.Y), math.max(x1, s.X), math.max(y1, s.Y)
				end
			end
		end
		return x0, y0, x1, y1
	end

	local polaczenie = RunService.RenderStepped:Connect(function()
		-- krok między płytkami na ekranie (szerokość pigułek)
		local srodki = {}
		for i, k in ipairs(krainy) do
			if k.model then
				local cf = k.model:GetBoundingBox()
				srodki[i] = naEkran(cf.Position)
			end
		end
		local krok = math.huge
		for i = 2, #krainy do
			if srodki[i] and srodki[i - 1] then
				krok = math.min(krok, (srodki[i] - srodki[i - 1]).Magnitude)
			end
		end
		if krok == math.huge then
			krok = 200
		end
		local szer = krok * 0.94
		-- na telefonie pigułka co najmniej 26 px wysokości (napisy czytelne, łatwiej trafić palcem)
		local wys = math.max(szer / 3.7, 26)
		local dymekPokaz: Kraina? = nil
		local dymekNad = 0
		local dymekX = 0
		local poprzednia: Kraina? = nil
		for _, k in ipairs(krainy) do
			local m = k.model
			if not m then
				k.pig.Visible, k.pod.Visible = false, false
				continue
			end
			local x0, y0, x1, y1 = obrys(m)
			local sx = (x0 + x1) / 2
			local zamknieta = false
			for _, p in ipairs(k.klodki) do
				if p.Transparency < 0.5 then
					zamknieta = true
					break
				end
			end
			local h = m:FindFirstChild("TeleportChmuryPodswietlenie") :: Highlight?
			local wskazana = h ~= nil and h:IsA("Highlight")
			local kolor = if wskazana then "Zolta"
				elseif k.id == obecna then "Zielona"
				elseif zamknieta then "Szara"
				elseif k.id == "miasteczko" then "Pomaranczowa"
				else "Niebieska"
			C.ustawKolor(k.pig, kolor)
			k.pig.Visible = true
			k.pig.Position = UDim2.fromOffset(sx, y1 + wys * 0.05)
			k.pig.Size = UDim2.fromOffset(szer, wys)
			-- plakietka pod nazwą: LOCKED (zamknięta) albo YOU ARE HERE (obecna)
			local podPokaz = zamknieta or k.id == obecna
			k.pod.Visible = podPokaz
			if podPokaz then
				local tu = k.id == obecna and not zamknieta
				local kolorPod = if tu then "Zolta" else "Granatowa"
				C.ustawKolor(k.pod, kolorPod)
				k.podTxt.Text = if tu then "YOU ARE HERE" else "LOCKED"
				k.podTxt.Position = if tu then UDim2.fromScale(0.5, 0.48) else UDim2.fromScale(0.6, 0.48)
				k.podTxt.Size = if tu then UDim2.fromScale(0.86, 0.6) else UDim2.fromScale(0.6, 0.62);
				(k.klodka :: ImageLabel).Visible = not tu
				k.pod.Position = UDim2.fromOffset(sx, y1 + wys * 1.12)
				k.pod.Size = UDim2.fromOffset(szer * (if tu then 0.92 else 0.72), wys * 0.62)
			end
			if wskazana and zamknieta then
				dymekPokaz, dymekNad, dymekX = k, y0, sx
				dymekTxt.Text = "BEAT THE " .. (if poprzednia then string.upper(poprzednia.napis) else "LAST") .. " BOSS FIRST"
			end
			poprzednia = k
		end
		dymek.Visible = dymekPokaz ~= nil
		strzalka.Visible = dymekPokaz ~= nil
		if dymekPokaz then
			local dw, dh = szer * 2.1, wys * 1.05
			local sw = wys * 0.75
			strzalka.Size = UDim2.fromOffset(sw, sw)
			strzalka.Position = UDim2.fromOffset(dymekX, dymekNad - sw * 1.1)
			dymek.Size = UDim2.fromOffset(dw, dh)
			dymek.Position = UDim2.fromOffset(dymekX, dymekNad - sw * 1.05)
		end
	end)
	aktywna = { gui = gui, polaczenie = polaczenie, podpowiedz = napisKarola }
	podpowiedzGui.AncestryChanged:Connect(function(_, rodzic)
		if rodzic == nil and aktywna and aktywna.gui == gui then
			zakoncz()
		end
	end)
end

local function sprawdz(d: Instance)
	if d:IsA("ScreenGui") and d.Name == "TeleportChmuryPodpowiedz" then
		task.defer(function()
			if d.Parent then
				zacznij(d)
			end
		end)
	end
end
ekrany.ChildAdded:Connect(sprawdz)
for _, d in ipairs(ekrany:GetChildren()) do
	sprawdz(d)
end
