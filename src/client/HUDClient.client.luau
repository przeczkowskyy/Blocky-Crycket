--[[
	HUDClient — pełny HUD: panel gracza (Figma 14:145) + przyciski (Figma 9:1570), layout Figma 9:1571.
	GUI: src/gui/HUD.model.json (StarterGui.HUD, Enabled = false).

	Pokazuje HUD po loading screenie (atrybut gracza "LoadingDone" z ReplicatedFirst.LoadingClient).
	Dane: atrybuty gracza Level, XP, XPMax, Gold, Gems, Fish (serwer: src/server/PlayerStatsDefaults.server.luau).
	Kliknięcia: ReplicatedStorage.HUDButtonPressed (BindableEvent, tylko klient):

		RS:WaitForChild("HUDButtonPressed").Event:Connect(function(name) ... end)
		-- "Teleport" | "Equipment" | "Pets" | "Index" | "Shop"   (Guilds ukryty od 25.11)

	Vault: B&C/UI/HUD.md
]]

local Players = game:GetService("Players")
local TS = game:GetService("TweenService")
local UIS = game:GetService("UserInputService")
local RS = game:GetService("ReplicatedStorage")

-- === USTAWIENIA ===
local REF_H = 1080 -- grubości obrysów w modelu są podane w px @1080p
local COLUMN_H_MOBILE = 0.48 -- telefon: wysokość kolumny sześciu przycisków (Karol 17.12: było 0.62 — za duże, wchodziło w drążek)
local LOADING_TIMEOUT = 30
local AFTER_LOADING_FADE = 0.7 -- s: loading screen kończy fade-out (0.6 s)
local QUICK = TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local HOVER_SCALE, PRESS_SCALE = 1.08, 0.92

local player = Players.LocalPlayer
local hud = player:WaitForChild("PlayerGui"):WaitForChild("HUD")
local panel = hud:WaitForChild("PlayerPanel")
-- Candy Sky (D-249, tools/hud_candy_build_gui.py): pasek doświadczenia z poziomem leży w osobnym XPPanel na dole
-- ekranu, a w ramce portretu siedzi sama głowa rasy. Bez XPPanel działa dawny układ (pasek w ramce portretu).
local xpPanel = hud:FindFirstChild("XPPanel")
local candy = xpPanel ~= nil
local xpRoot = xpPanel or panel
local xpFill = xpRoot.XPBar.XPFill
local xpText = xpPanel and xpPanel:FindFirstChild("XPText") :: TextLabel?
-- Paweł 24.11 (z Karolem): Rybki zamiast złotej monety — licznik Rybek (Fish) z HUD usunięty, ikona Złota to rybka
local levelLbl, goldLbl, gemsLbl = xpRoot.Level, panel.Gold, panel.Gems
local fishLbl = panel:FindFirstChild("Fish")

local pressed = RS:FindFirstChild("HUDButtonPressed")
if not pressed then
	pressed = Instance.new("BindableEvent")
	pressed.Name = "HUDButtonPressed"
	pressed.Parent = RS
end

------------------------------------------------ skalowanie obrysów (model: px @1080p)
local baseThickness = {}
for _, d in ipairs(hud:GetDescendants()) do
	if d:IsA("UIStroke") then
		baseThickness[d] = d.Thickness
	end
end
local function rescale()
	local k = hud.AbsoluteSize.Y / REF_H
	if k <= 0 then
		return
	end
	for s, base in pairs(baseThickness) do
		s.Thickness = math.max(base * k, 1)
	end
end
hud:GetPropertyChangedSignal("AbsoluteSize"):Connect(rescale)

------------------------------------------------ znaczek klasy przy poziomie (emblemat z ekranu wyboru klasy)
local function refreshClassBadge(badge: ImageLabel)
	local ok, ClassData = pcall(function()
		return require(RS:WaitForChild("Shared"):WaitForChild("ClassData"))
	end)
	local ok2, Icons = pcall(function()
		return require(RS:WaitForChild("Shared"):WaitForChild("ClassSelectIcons"))
	end)
	local c = ok and ok2 and ClassData.byId(player:GetAttribute("Class") or "")
	badge.Image = c and Icons[c.emblem] or ""
	badge.Visible = c ~= nil
end
do
	local badge = panel:FindFirstChild("ClassBadge")
	if badge then
		refreshClassBadge(badge)
		player:GetAttributeChangedSignal("Class"):Connect(function()
			refreshClassBadge(badge)
		end)
	end
end

------------------------------------------------ portret rasy w ramce
if candy then
	-- Candy Sky: błękitna ramka jest stała, w jej oknie głowa wybranej rasy (Shared.RacePortraits.Glowa)
	pcall(function()
		local portret = panel:WaitForChild("Portrait") :: ImageLabel
		local glowy = (require(RS:WaitForChild("Shared"):WaitForChild("RacePortraits")) :: any).Glowa or {}
		local function odswiez()
			local rasa = player:GetAttribute("Race")
			local id = if typeof(rasa) == "string" then glowy[rasa] else nil
			portret.Image = if typeof(id) == "string" and id ~= "rbxassetid://0" then id else ""
		end
		odswiez()
		player:GetAttributeChangedSignal("Race"):Connect(odswiez)
	end)
end
-- dawny układ (Paweł 23.11): ramka z portretem rasy i torem paska
if not candy then pcall(function()
	-- ramka z portretem rasy przykrywa górną część grafiki ramki (FrameArt); pasek i poziom zostają na wierzchu
	-- Tor paska w ramce rasy (RaceFrame 512 × 556): x 0,158–0,843, y 0,832–0,966 obrazka. FrameArt (0,38298 × 0,9717
	-- panelu, proporcje 0,874) skaluje obrazek przez Fit, a ramka rasy ma proporcje 0,921 — obrazek jest niższy
	-- o 5 % i wyśrodkowany w pionie, stąd przesunięcie. Pasek o 1 px węższy od toru z każdej strony, bez obrysu.
	local fa = panel:WaitForChild("FrameArt") :: ImageLabel
	local rama = fa.Size
	local wys = 0.874 / 0.921 -- część wysokości FrameArt zajęta przez obrazek (Fit przy szerszym obrazku)
	local gora = (1 - wys) / 2
	local TOR = {
		fa.Position.X.Scale + rama.X.Scale * 0.158 + 0.0034,
		fa.Position.Y.Scale + rama.Y.Scale * (gora + 0.832 * wys) + 0.0076,
		rama.X.Scale * 0.685 - 0.0069,
		rama.Y.Scale * 0.134 * wys - 0.0152,
	}
	local xp = panel:WaitForChild("XPBar")
	-- cyferka poziomu: wyśrodkowana i w całości wewnątrz toru paska (Paweł 23.11), zapas na obrys liter
	local NAPIS = { TOR[1], TOR[2] + TOR[4] * 0.08, TOR[3], TOR[4] * 0.84 }
	levelLbl.TextXAlignment = Enum.TextXAlignment.Center
	levelLbl.TextYAlignment = Enum.TextYAlignment.Center
	require(RS:WaitForChild("Shared"):WaitForChild("RacePortraitUI")).attach({
		podmien = fa,
		uklad = {
			{ obj = xp, rect = TOR },
			{ obj = levelLbl, rect = NAPIS },
			-- ikonka klasy (kotwica w środku, rozmiar z wysokości): większa, na lewym końcu paska (Paweł 23.11)
			{ obj = panel:WaitForChild("ClassBadge") :: GuiObject, rect = { TOR[1] + 0.004, TOR[2] + TOR[4] / 2, 0, TOR[4] * 1.6 } },
		},
		wylacz = { xp:FindFirstChildOfClass("UIStroke") },
	})
	-- ikonka klasy przed paskiem i liczbą poziomu (Paweł 23.11)
	local znak = panel:FindFirstChild("ClassBadge") :: GuiObject?
	if znak then
		znak.ZIndex = math.max(xp.ZIndex, levelLbl.ZIndex) + 2
	end
end) end

------------------------------------------------ staty
-- Candy Sky: duże liczby ze skrótem literowym (D-252, Shared.Liczby); dawny układ: pełna liczba z odstępem tysięcy
local Liczby = if candy then require(RS:WaitForChild("Shared"):WaitForChild("Liczby")) else nil
local function fmt(n)
	if Liczby then
		return Liczby.skrot(n)
	end
	local s = tostring(math.floor(n + 0.5))
	local out = s:reverse():gsub("(%d%d%d)", "%1 "):reverse()
	return (out:gsub("^ ", ""))
end

local function pop(label)
	local sc = label:FindFirstChildWhichIsA("UIScale")
	if sc then
		sc.Scale = 1.18
		TS:Create(sc, TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	end
end

local xpTween
local function updateXP(instant)
	local xp = player:GetAttribute("XP") or 0
	local max = math.max(player:GetAttribute("XPMax") or 100, 1)
	local p = math.clamp(xp / max, 0, 1)
	local goal = UDim2.fromScale(p, 1)
	if xpText and Liczby then
		xpText.Text = Liczby.ulamek(xp, max) .. " XP"
	end
	if xpTween then
		xpTween:Cancel()
	end
	if instant then
		xpFill.Size = goal
		xpFill.Visible = p > 0 -- przy 0 ukryty: UICorner na zerowej szerokości daje artefakt
		return
	end
	if p > 0 then
		xpFill.Visible = true
	end
	xpTween = TS:Create(xpFill, TweenInfo.new(0.4, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = goal })
	xpTween.Completed:Connect(function(state)
		if state == Enum.PlaybackState.Completed then
			xpFill.Visible = p > 0
		end
	end)
	xpTween:Play()
end

local function updateLevel(animate)
	levelLbl.Text = tostring(player:GetAttribute("Level") or 1)
	if animate then
		pop(levelLbl)
	end
end

local shown = { Gold = 0, Gems = 0, Fish = 0 }
local counters = {}
local function setCurrency(label, key, instant)
	local target = player:GetAttribute(key) or 0
	local from = shown[key]
	if counters[key] then
		counters[key].tween:Cancel()
		from = counters[key].nv.Value
		counters[key].nv:Destroy()
		counters[key] = nil
	end
	shown[key] = target
	if instant or from == target then
		label.Text = fmt(target)
		return
	end
	local nv = Instance.new("NumberValue")
	nv.Value = from
	nv.Changed:Connect(function(v)
		label.Text = fmt(v)
	end)
	local t = TS:Create(nv, TweenInfo.new(0.5, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Value = target })
	counters[key] = { tween = t, nv = nv }
	t.Completed:Connect(function(state)
		if state == Enum.PlaybackState.Completed then
			label.Text = fmt(target)
			nv:Destroy()
			counters[key] = nil
		end
	end)
	t:Play()
	pop(label)
end

local ready = false -- przed pokazaniem HUD zmiany ustawiamy bez animacji
player:GetAttributeChangedSignal("XP"):Connect(function()
	updateXP(not ready)
end)
player:GetAttributeChangedSignal("XPMax"):Connect(function()
	updateXP(not ready)
end)
player:GetAttributeChangedSignal("Level"):Connect(function()
	updateLevel(ready)
end)
player:GetAttributeChangedSignal("Gold"):Connect(function()
	setCurrency(goldLbl, "Gold", not ready)
end)
player:GetAttributeChangedSignal("Gems"):Connect(function()
	setCurrency(gemsLbl, "Gems", not ready)
end)
player:GetAttributeChangedSignal("Fish"):Connect(function()
	if not fishLbl then
		return
	end
	setCurrency(fishLbl, "Fish", not ready)
end)

------------------------------------------------ czekaj na koniec loadingu
local t0 = os.clock()
while not player:GetAttribute("LoadingDone") and os.clock() - t0 < LOADING_TIMEOUT do
	task.wait(0.1)
end
if not player:GetAttribute("LoadingDone") then
	warn("[HUD] Brak sygnału LoadingDone po", LOADING_TIMEOUT, "s — pokazuję HUD mimo to")
end
task.wait(AFTER_LOADING_FADE)

-- ekran wyboru klasy i rasy (ClassSelectClient): HUD dopiero po wyborze (atrybut "Race", a bez ekranu ras — "Class");
-- bez ekranu — po 10 min mimo to
if game:GetService("ReplicatedStorage"):FindFirstChild("WyborKlasyModele") then
	local tc = os.clock()
	local key = game:GetService("ReplicatedStorage"):FindFirstChild("ChooseRace") and "Race" or "Class"
	while not player:GetAttribute(key) and os.clock() - tc < 600 do
		task.wait(0.1)
	end
	task.wait(0.5)
end

-- stan początkowy bez animacji
updateXP(true)
updateLevel(false)
setCurrency(goldLbl, "Gold", true)
setCurrency(gemsLbl, "Gems", true)
if fishLbl then
	setCurrency(fishLbl, "Fish", true)
end

------------------------------------------------ kolumna przycisków
-- Paweł 25–26.11: pięć podłużnych przycisków jeden pod drugim (ikona + napis), bez gildii — tak samo na telefonie;
-- questy siedzą w wysuwanej szufladzie po prawej (QuestyClient). Kolumna nazywa się nadal LeftColumn (ścieżka, której
-- szukają wskazówki Karola: HUD/LeftColumn/TeleportSlot/Teleport). Układ i proporcje: tools/hud_pety_build_gui.py.
local column = hud:WaitForChild("LeftColumn") :: Frame
local columns = { column }
-- Karol 17.12 (zadanie: UI na telefonie — „bloki zakładek są trochę za duże, przez co niewygodnie się chodzi”):
-- kolumna o ok. 1/4 niższa (COLUMN_H_MOBILE 0.62 → 0.48), więc kończy się ok. 2/3 wysokości ekranu, nad miejscem,
-- gdzie kciuk zaczyna ruch drążkiem (drążek Robloxa łapie dotyk w lewych 40% ekranu poniżej jego górnej 1/3,
-- a przycisk przejmuje dotyk). Telefon rozpoznaje też PreferredInput = Touch; atrybut HUD „TelefonProba” (ustawiany
-- w Play przez próbę na symulatorze, gdzie Studio zgłasza klawiaturę) włącza ten sam układ.
local ukladKomputera = { anchor = column.AnchorPoint, size = column.Size, pos = column.Position }
-- Karol 19.12 (zadanie: czytelne napisy na telefonie): siatka ikon telefonu — funkcje niżej, po zebraniu przycisków
local ukladTelefonuHud: (() -> ())? = nil
local przywrocTelefonHud: (() -> ())? = nil
local function jestTelefon(): boolean
	if hud:GetAttribute("TelefonProba") == true then
		return true
	end
	local ok, pref = pcall(function()
		return (UIS :: any).PreferredInput
	end)
	if ok and pref == (Enum :: any).PreferredInput.Touch then
		return true
	end
	return UIS.TouchEnabled and not UIS.KeyboardEnabled
end
local function podPanel()
	if not jestTelefon() then
		return
	end
	local h = hud.AbsoluteSize.Y
	if h <= 0 then
		return
	end
	local dol = (panel.AbsolutePosition.Y + panel.AbsoluteSize.Y - hud.AbsolutePosition.Y) / h
	column.Position = UDim2.fromScale(column.Position.X.Scale, dol + 0.015)
end
local function ukladKolumny()
	if jestTelefon() then
		-- Telefon: kolumna zaczyna się tuż pod panelem gracza
		column.AnchorPoint = Vector2.new(0, 0)
		column.Size = UDim2.fromScale(1, COLUMN_H_MOBILE)
		if ukladTelefonuHud then
			ukladTelefonuHud() -- Karol 19.12: siatka 3 × 2 okrągłych ikon z napisami
		end
		podPanel()
	else
		if przywrocTelefonHud then
			przywrocTelefonHud()
		end
		column.AnchorPoint, column.Size, column.Position = ukladKomputera.anchor, ukladKomputera.size, ukladKomputera.pos
	end
end
ukladKolumny()
hud:GetPropertyChangedSignal("AbsoluteSize"):Connect(podPanel)
panel:GetPropertyChangedSignal("AbsoluteSize"):Connect(podPanel)
hud:GetAttributeChangedSignal("TelefonProba"):Connect(ukladKolumny)
pcall(function()
	UIS:GetPropertyChangedSignal("PreferredInput" :: any):Connect(ukladKolumny)
end)

------------------------------------------------ przyciski i panel: od razu na miejscu
-- Paweł 24.11: „żeby się wyświetlały natychmiast, a nie ze spowolnieniem” — dawniej panel zjeżdżał z góry (0,5 s),
-- a przyciski wlatywały z boków po kolei i rozjaśniały się z przezroczystości, co przy wejściu wyglądało jak miganie.
local buttons = {}
for _, row in ipairs(columns) do
	for _, slot in ipairs(row:GetChildren()) do
		local b = slot:IsA("Frame") and slot:FindFirstChildWhichIsA("ImageButton")
		if b then
			table.insert(buttons, { btn = b, order = slot.LayoutOrder })
			b.Position = UDim2.fromScale(0.5, 0.5)
			b.ImageTransparency = 0
		end
	end
end

------------------------------------------------ telefon: siatka okrągłych ikon, większy panel, pasek XP i szuflada
-- Karol 19.12 (zadanie: czytelne napisy na telefonie — „Musimy poprawić czcionki i ich wielkość na telefonie”): na
-- Galaxy A06 poziomo podłużne przyciski miały 71 × 20 px, a napisy na nich 6–10 px (pomiar
-- tools/studio/ui_okna_telefon.py --min-napis 14). Na telefonie kolumna staje się siatką 3 × 2 okrągłych ikon
-- (CandyHudIcon*, wycięte z grafik przycisków, ok. 13% wysokości ekranu = 47 px) z napisem pod każdą krojem Fredoka
-- (D-254: Luckiest Guy w tytułach, Fredoka w treści) we wspólnym rozmiarze dobranym do najdłuższego napisu. Siatka
-- kończy się mniej więcej w połowie ekranu, wyżej niż dawna kolumna, więc drążek ma więcej miejsca (Karol 17.12:
-- „bloki zakładek … niewygodnie się chodzi”). Panel gracza ×1,3, pasek XP ×1,25 z wyższym napisem, szuflada questów
-- ×1,35 (zakładka 22 px była za mała na palec). Na komputerze wszystko wraca do wartości z modelu.
do
	local TextService = game:GetService("TextService")
	local IKONY_TELEFON = {
		Teleport = "rbxassetid://85910015842568", Equipment = "rbxassetid://111396636625255",
		Skills = "rbxassetid://118365556807974", Pets = "rbxassetid://96025743560638",
		Index = "rbxassetid://78683479752974", Shop = "rbxassetid://92389540078201",
	}
	-- krótsze napisy na telefonie (jak skróty statystyk D-252): „EQUIPMENT” wymuszał 8 px na wszystkich napisach
	local NAPISY_TELEFON = { Equipment = "EQUIP" }
	local IKONA_H, NAPIS_H, ODSTEP_X, ODSTEP_Y = 0.13, 0.046, 0.05, 0.012 -- ułamki wysokości ekranu
	local PANEL_TEL, XP_TEL, SZUFLADA_TEL = 1.3, 1.25, 1.35
	local FREDOKA = Font.new("rbxasset://fonts/families/FredokaOne.json")
	local drawer = hud:FindFirstChild("QuestDrawer") :: GuiObject?
	local zakladka = drawer and drawer:FindFirstChild("Tab") :: GuiObject?
	local rozmiary0 = { panel = panel.Size, xp = xpPanel and xpPanel.Size, szuflada = drawer and drawer.Size,
		zakladka = zakladka and zakladka.Size }

	local zapis: { [Instance]: { [string]: any } } = {}
	local function ustaw(o: Instance?, props: { [string]: any })
		if not o then
			return
		end
		local z = zapis[o]
		if not z then
			z = {}
			zapis[o] = z
		end
		for k, v in pairs(props) do
			if z[k] == nil then
				z[k] = (o :: any)[k]
			end
			(o :: any)[k] = v
		end
	end
	local function razy(u: UDim2?, k: number): UDim2?
		return u and UDim2.new(u.X.Scale * k, u.X.Offset * k, u.Y.Scale * k, u.Y.Offset * k)
	end

	-- ikony telefonu wczytane z góry (inaczej pierwsze otwarcie HUD pokazuje puste kółka)
	local wczytane = false
	local function wczytajIkony()
		if wczytane then
			return
		end
		wczytane = true
		task.spawn(function()
			local lista = {}
			for _, id in pairs(IKONY_TELEFON) do
				local o = Instance.new("ImageLabel")
				o.Image = id
				table.insert(lista, o)
			end
			pcall(function()
				game:GetService("ContentProvider"):PreloadAsync(lista)
			end)
		end)
	end

	ukladTelefonuHud = function()
		-- wysokość całego ekranu (warstwa HUD bywa niższa o pasek Robloxa — na A06 ok. 280 zamiast 359 px)
		local kamera = workspace.CurrentCamera
		local H = if kamera then kamera.ViewportSize.Y else hud.AbsoluteSize.Y
		if H <= 2 then
			return
		end
		wczytajIkony()
		local D = math.floor(IKONA_H * H + 0.5)
		local L = math.floor(NAPIS_H * H + 0.5)
		local gx = math.floor(ODSTEP_X * H + 0.5)
		local gy = math.floor(ODSTEP_Y * H + 0.5)
		local szer, wys = 3 * D + 2 * gx, 2 * (D + L) + gy
		ustaw(column, { Size = UDim2.fromOffset(szer, wys) })
		ustaw(column:FindFirstChildWhichIsA("UIAspectRatioConstraint"), { AspectRatio = szer / wys })
		ustaw(column:FindFirstChildWhichIsA("UIGridLayout"), {
			CellSize = UDim2.fromOffset(D, D + L), CellPadding = UDim2.fromOffset(gx, gy),
			FillDirection = Enum.FillDirection.Horizontal, FillDirectionMaxCells = 3,
		})
		for _, e in ipairs(buttons) do
			local krotki = NAPISY_TELEFON[e.btn.Name]
			if krotki then
				for _, n in ipairs({ "Label", "LabelShadow" }) do
					local l = e.btn:FindFirstChild(n)
					if l and l:IsA("TextLabel") then
						ustaw(l, { Text = krotki })
					end
				end
			end
		end
		-- wspólny rozmiar napisu: największy ≤ 0,9 L, przy którym najdłuższy napis mieści się w D + gx
		local rozm = math.max(math.floor(L * 0.9), 8)
		while rozm > 8 do
			local miesci = true
			for _, e in ipairs(buttons) do
				local l = e.btn:FindFirstChild("Label")
				if l and l:IsA("TextLabel")
					and TextService:GetTextSize(l.Text, rozm, Enum.Font.FredokaOne, Vector2.new(1e4, 1e4)).X > (D + gx) * 0.96 then
					miesci = false
					break
				end
			end
			if miesci then
				break
			end
			rozm -= 1
		end
		for _, e in ipairs(buttons) do
			local b = e.btn
			ustaw(b, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0),
				Size = UDim2.fromScale(1, D / (D + L)), Image = IKONY_TELEFON[b.Name] or b.Image })
			for _, n in ipairs({ "Label", "LabelShadow" }) do
				local l = b:FindFirstChild(n)
				if l and l:IsA("TextLabel") then
					local dy = if n == "Label" then 1 else 1 + math.max(1, math.floor(rozm * 0.12 + 0.5))
					ustaw(l, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 1, dy),
						Size = UDim2.fromOffset(D + gx, L), TextScaled = false, TextSize = rozm, FontFace = FREDOKA,
						TextXAlignment = Enum.TextXAlignment.Center, TextYAlignment = Enum.TextYAlignment.Center })
				end
			end
		end
		ustaw(panel, { Size = razy(rozmiary0.panel, PANEL_TEL) })
		if xpPanel then
			ustaw(xpPanel, { Size = razy(rozmiary0.xp, XP_TEL) })
		end
		if xpText then
			-- napis XP wyższy niż sam pasek (0,62 zamiast 0,42 wysokości panelu), wyśrodkowany na pasku
			ustaw(xpText, { Size = UDim2.fromScale(0.7168, 0.62), Position = UDim2.fromScale(0.1696, 0.213), FontFace = FREDOKA })
		end
		if drawer then
			ustaw(drawer, { Size = razy(rozmiary0.szuflada, SZUFLADA_TEL) })
		end
		if zakladka then
			-- Karol 19.12: zakładka szuflady ×1,15 (29 × 31 px na A06, pod progiem 32 px na palec)
			ustaw(zakladka, { Size = razy(rozmiary0.zakladka, 1.15) })
		end
		-- Karol 19.12 (zadanie: uwagi z gry na telefonie, „przyciski z lewego górnego rogu nachodzą na chat robloxowy”):
		-- okno czatu Robloxa otwiera się domyślnie w lewym górnym rogu, na panelu gracza i siatce ikon — na telefonie
		-- przesunięte na środek u góry (tam HUD nie ma nic); na komputerze wraca na miejsce
		local oknoCzatu = game:GetService("TextChatService"):FindFirstChildOfClass("ChatWindowConfiguration")
		ustaw(oknoCzatu, { HorizontalAlignment = Enum.HorizontalAlignment.Center })
	end

	przywrocTelefonHud = function()
		for o, z in pairs(zapis) do
			for k, v in pairs(z) do
				(o :: any)[k] = v
			end
		end
		table.clear(zapis)
	end

	ukladKolumny()
	hud:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
		if jestTelefon() then
			ukladKolumny()
		end
	end)
	local kamera = workspace.CurrentCamera
	if kamera then
		kamera:GetPropertyChangedSignal("ViewportSize"):Connect(function()
			if jestTelefon() then
				ukladKolumny()
			end
		end)
	end
end

------------------------------------------------ Teleport wyszarzony, dopóki portal jest zablokowany
-- Karol 17.12 (zadanie: TELEPORT w HUD wyszarzony, gdy TeleportOdblokowany = false; D-205 z 1.12): nowy gracz ma
-- Teleport zablokowany do odblokowania portalu (atrybut pisze serwer Teleportu, swiat/teleport_chmury). Przycisk tylko
-- szarzeje — kliknięcie dalej idzie do klienta Teleportu, który pokazuje napis, czemu jeszcze nie. Brak atrybutu
-- (starszy serwer) = odblokowany.
do
	local tp = column:FindFirstChild("Teleport", true)
	if tp and tp:IsA("ImageButton") then
		local SZARY_OBRAZ = Color3.fromRGB(150, 150, 160)
		local SZARY_NAPIS = Color3.fromRGB(205, 205, 212)
		local napisy: { [TextLabel]: Color3 } = {}
		for _, d in ipairs(tp:GetDescendants()) do
			if d:IsA("TextLabel") and d.Name ~= "LabelShadow" then
				napisy[d] = d.TextColor3
			end
		end
		local function odswiezTeleport()
			local zablokowany = player:GetAttribute("TeleportOdblokowany") == false
			tp.ImageColor3 = if zablokowany then SZARY_OBRAZ else Color3.new(1, 1, 1)
			tp.ImageTransparency = if zablokowany then 0.15 else 0
			for l, kolor in pairs(napisy) do
				l.TextColor3 = if zablokowany then SZARY_NAPIS else kolor
			end
		end
		odswiezTeleport()
		player:GetAttributeChangedSignal("TeleportOdblokowany"):Connect(odswiezTeleport)
	end
end

hud.Enabled = true
rescale()
ready = true

------------------------------------------------ hover / wciśnięcie / klik
local useHover = UIS.MouseEnabled
for _, e in ipairs(buttons) do
	local b = e.btn
	local sc = b:FindFirstChildWhichIsA("UIScale")
	local hovering = false
	local function to(v)
		TS:Create(sc, QUICK, { Scale = v }):Play()
	end
	if useHover then
		b.MouseEnter:Connect(function()
			hovering = true
			to(HOVER_SCALE)
		end)
		b.MouseLeave:Connect(function()
			hovering = false
			to(1)
		end)
	end
	b.MouseButton1Down:Connect(function()
		to(PRESS_SCALE)
	end)
	b.MouseButton1Up:Connect(function()
		to(hovering and HOVER_SCALE or 1)
	end)
	b.Activated:Connect(function()
		to(hovering and HOVER_SCALE or 1)
		pressed:Fire(b.Name)
		print("[HUD] pressed:", b.Name)
	end)
end

------------------------------------------------ Tab otwiera i zamyka ekwipunek
-- Paweł 26.12.2026: „ekwipunek można otwierać pod Tab też, żeby był też mini napis Tab na przycisku ekwipunku”.
-- Tab jest w Robloxie zarezerwowany dla listy graczy, dopóki ta lista jest włączona — przy klawiaturze jest ukryta (gra
-- nie ma na niej wyników, a gracze są też w menu Esc). Walka i cutscenki oddają stan listy taki, jaki zastały, a ekran
-- wyboru rasy (ClassSelectClient) pilnuje tego sam. Tab działa tylko wtedy, gdy przycisk dałoby się kliknąć myszką.
do
	local StarterGui = game:GetService("StarterGui")
	local GuiService = game:GetService("GuiService")
	local playerGui = player:WaitForChild("PlayerGui")
	local eq = column:FindFirstChild("Equipment", true)
	if eq and eq:IsA("ImageButton") then
		local function schowajListe()
			if not (UIS.KeyboardEnabled and hud.Enabled) then
				return
			end
			pcall(function()
				StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.PlayerList, false)
			end)
		end
		schowajListe()
		hud:GetPropertyChangedSignal("Enabled"):Connect(function()
			task.defer(schowajListe)
		end)

		-- klawisz „TAB” w prawym górnym rogu przycisku (tylko komputer z klawiaturą)
		local klawisz = Instance.new("TextLabel")
		klawisz.Name = "KlawiszTab"
		klawisz.AnchorPoint = Vector2.new(1, 0)
		klawisz.Position = UDim2.fromScale(0.985, -0.1)
		klawisz.Size = UDim2.fromScale(0.21, 0.4)
		klawisz.BackgroundColor3 = Color3.fromRGB(255, 255, 255)
		klawisz.BorderSizePixel = 0
		klawisz.Text = "TAB"
		klawisz.TextColor3 = Color3.fromRGB(38, 52, 92)
		klawisz.FontFace = Font.new("rbxasset://fonts/families/FredokaOne.json")
		klawisz.TextScaled = true
		klawisz.Active = false
		klawisz.ZIndex = 5
		local rog = Instance.new("UICorner")
		rog.CornerRadius = UDim.new(0.3, 0)
		rog.Parent = klawisz
		local obrys = Instance.new("UIStroke")
		obrys.Color = Color3.fromRGB(16, 14, 20)
		obrys.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
		obrys.Thickness = math.max(1, 2.7 * hud.AbsoluteSize.Y / REF_H)
		obrys.Parent = klawisz
		baseThickness[obrys] = 2.7
		local odstep = Instance.new("UIPadding")
		odstep.PaddingTop, odstep.PaddingBottom = UDim.new(0.08, 0), UDim.new(0.08, 0)
		odstep.PaddingLeft, odstep.PaddingRight = UDim.new(0.1, 0), UDim.new(0.1, 0)
		odstep.Parent = klawisz
		local function pokazKlawisz()
			klawisz.Visible = UIS.KeyboardEnabled and not jestTelefon()
		end
		pokazKlawisz()
		klawisz.Parent = eq
		hud:GetAttributeChangedSignal("TelefonProba"):Connect(pokazKlawisz)
		pcall(function()
			UIS:GetPropertyChangedSignal("PreferredInput" :: any):Connect(pokazKlawisz)
		end)

		local function otwarty(): boolean
			local g = playerGui:FindFirstChild("EquipmentPanel")
			return g ~= nil and g:IsA("ScreenGui") and g.Enabled
		end
		-- czy myszka trafiłaby teraz w przycisk (nic klikalnego ani nieprzezroczystego go nie zasłania)
		local function dostepny(): boolean
			if not hud.Enabled then
				return false
			end
			local s = eq.AbsolutePosition + eq.AbsoluteSize / 2
			for _, o in ipairs(playerGui:GetGuiObjectsAtPosition(s.X, s.Y)) do
				if o == eq then
					return true
				end
				if not o:IsDescendantOf(eq) and (o.Active or o:IsA("GuiButton") or o.BackgroundTransparency < 0.5) then
					return false
				end
			end
			return false
		end

		local kontekst = Instance.new("InputContext")
		kontekst.Name = "KlawiszeHUD"
		local akcja = Instance.new("InputAction")
		akcja.Name = "Ekwipunek"
		akcja.Type = Enum.InputActionType.Bool
		akcja.Parent = kontekst
		local przypisanie = Instance.new("InputBinding")
		przypisanie.Name = "Klawiatura"
		przypisanie.KeyCode = Enum.KeyCode.Tab
		przypisanie.Parent = akcja
		akcja.Pressed:Connect(function()
			if UIS:GetFocusedTextBox() or GuiService.MenuIsOpen then
				return
			end
			if otwarty() or dostepny() then
				pressed:Fire("Equipment")
			end
		end)
		kontekst.Parent = RS
	end
end
