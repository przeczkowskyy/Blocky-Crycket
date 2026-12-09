--[[
	EquipmentPanelClient — okno ekwipunku (Character + Backpack).
	GUI: src/gui/EquipmentPanel.model.json (StarterGui.EquipmentPanel, Enabled = false),
	generowane przez tools/eq_build_gui.py z Figmy (strona „Equipment Panel”, node 23:74).

	Otwieranie: przycisk „Equipment” w HUD (ReplicatedStorage.HUDButtonPressed z HUDClient).
	Zamykanie: przycisk X albo kliknięcie w przyciemnione tło.

	Zdarzenia dla innych skryptów (BindableEvent, tylko klient):
		RS.EquipmentPanelAction.Event:Connect(function(action, arg) ... end)
		action: "Opened" | "Closed" | "Tab" (arg = nazwa zakładki) | "Slot" (arg = np. "Slot_Helmet")
		        | "BagSlot" (arg = numer 1–25) | "Potion" (arg = "Potion1") | "AddStat" (arg = "Strength")
		        | "Move" (arg = { from, to, item }) — przeciągnięcie przedmiotu (Shared.Items)

	Dane (tymczasowo, do czasu modułu statystyk): atrybuty gracza Level oraz
	Strength/Constitution/Intelligence/Dexterity/Luck/Armor; brak atrybutu = wartość z projektu.

	Vault: B&C/UI/Okno ekwipunku.md
]]

local Players = game:GetService("Players")
local TS = game:GetService("TweenService")
local UIS = game:GetService("UserInputService")
local RS = game:GetService("ReplicatedStorage")

local DESIGN_W = 1376 -- szerokość ramki w Figmie; grubości obrysów w modelu są podane dla tej szerokości
local QUICK = TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local HOVER_SCALE, PRESS_SCALE = 1.08, 1.0 -- wciśnięcie nie zmniejsza poniżej 1 (nic spod przycisku nie wychodzi)
local INACTIVE_TAB = Color3.fromRGB(150, 150, 150)

local player = Players.LocalPlayer
local gui = player:WaitForChild("PlayerGui"):WaitForChild("EquipmentPanel")
local panel = gui:WaitForChild("Panel")
local backdrop = gui:WaitForChild("Backdrop")
local panelScale = panel:WaitForChild("UIScale")

local function bindable(name)
	local e = RS:FindFirstChild(name)
	if not e then
		e = Instance.new("BindableEvent")
		e.Name = name
		e.Parent = RS
	end
	return e
end
local hudPressed = bindable("HUDButtonPressed")
local action = bindable("EquipmentPanelAction")

------------------------------------------------ sloty broni według klasy (Paweł 18.11)
-- Tło okna ma wypalony slot broni z mieczem. Nakładka (obrazek z ramką wyciętą z tego samego tła,
-- tools/slot_placeholders.py) leży w Background nad tłem, pod przyciskami:
--   Wojownik — para: slot broni (miecz) przesunięty w lewo + nowy slot tarczy Slot_OffHand obok, razem na środku;
--   Mag — slot broni z sylwetką kostura; Zwiadowca — z sylwetką procy. Bez klasy: tło jak dawniej.
-- Położenia w pikselach pełnego tła 2048 × 1166 (ramki z czarnym obrysem); przycisk leży 12/7 px w głąb ramki.
local BG_W, BG_H = 2048, 1166
local function px(x, y, w, h)
	return UDim2.fromScale(x / BG_W, y / BG_H), UDim2.fromScale(w / BG_W, h / BG_H)
end
local CLASS_SLOTS = {
	Warrior = { image = "rbxassetid://89240592397124", frame = { 397, 455, 282, 135 }, weaponX = 397, offHandX = 543 },
	Mage = { image = "rbxassetid://127743263185862", frame = { 470, 455, 136, 135 }, weaponX = 470 },
	Scout = { image = "rbxassetid://75330052223718", frame = { 470, 455, 136, 135 }, weaponX = 470 },
}
local SLOT_DX, SLOT_DY, SLOT_SIZE = 12, 7, 116
local weaponSlot = panel.Character.EquipSlots:WaitForChild("Slot_Weapon")
local offHandSlot = panel.Character.EquipSlots:FindFirstChild("Slot_OffHand")
if not offHandSlot then
	offHandSlot = weaponSlot:Clone() -- ta sama budowa (Cover, Icon), przedmioty ze slot = "OffHand" (tarcze)
	offHandSlot.Name = "Slot_OffHand"
	offHandSlot.Visible = false
	offHandSlot.Parent = weaponSlot.Parent
end
local classOverlay = Instance.new("ImageLabel")
classOverlay.Name = "ClassSlots"
classOverlay.BackgroundTransparency = 1
classOverlay.ZIndex = 2 -- nad kafelkami tła (Background, ZIndexBehavior Sibling)
classOverlay.Visible = false
classOverlay.Parent = panel:WaitForChild("Background")
local function applyClassSlots()
	local cfg = CLASS_SLOTS[player:GetAttribute("Class") or ""]
	local slotY = 455 + SLOT_DY
	if not cfg then
		classOverlay.Visible = false
		offHandSlot.Visible = false
		weaponSlot.Position = (px(470 + SLOT_DX, slotY, 0, 0))
		return
	end
	local f = cfg.frame
	classOverlay.Image = cfg.image
	classOverlay.Position, classOverlay.Size = px(f[1], f[2], f[3], f[4])
	classOverlay.Visible = true
	weaponSlot.Position = (px(cfg.weaponX + SLOT_DX, slotY, 0, 0))
	offHandSlot.Visible = cfg.offHandX ~= nil
	if cfg.offHandX then
		offHandSlot.Position, offHandSlot.Size = px(cfg.offHandX + SLOT_DX, slotY, SLOT_SIZE, SLOT_SIZE)
	end
end
applyClassSlots()
player:GetAttributeChangedSignal("Class"):Connect(applyClassSlots)

------------------------------------------------ pasek doświadczenia (Paweł 18.11: wypalony w tle był rozmazany i miał
-- łatę po usuniętym napisie) — natywny pasek na wnętrzu złotej ramki z tła, wypełnienie = XP / XPMax
local expBar = Instance.new("Frame")
expBar.Name = "ExpBar"
expBar.BorderSizePixel = 0
expBar.BackgroundColor3 = Color3.fromRGB(14, 10, 16)
expBar.ZIndex = 3 -- nad ramką rasy (2), pod napisem i ikonką klasy (LevelBadge 4) — Paweł 23.11
expBar.Position, expBar.Size = px(444, 378, 189, 50)
expBar.Parent = panel.Character -- ta sama warstwa co LevelBadge, żeby ikonka klasy była PRZED paskiem
local function corner(parent: Instance, r: number)
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(r, 0)
	c.Parent = parent
end
corner(expBar, 0.3)
local track = Instance.new("Frame")
track.Name = "Track"
track.BorderSizePixel = 0
track.BackgroundColor3 = Color3.fromRGB(36, 38, 60)
track.Position = UDim2.fromScale(0.016, 0.06)
track.Size = UDim2.fromScale(0.968, 0.88)
track.ZIndex = 2
track.ClipsDescendants = true
track.Parent = expBar
corner(track, 0.3)
local fill = Instance.new("Frame")
fill.Name = "Fill"
fill.BorderSizePixel = 0
fill.BackgroundColor3 = Color3.new(1, 1, 1)
fill.Size = UDim2.fromScale(0, 1)
fill.ZIndex = 2
fill.Parent = track
corner(fill, 0.3)
local grad = Instance.new("UIGradient")
grad.Rotation = 90
grad.Color = ColorSequence.new({
	ColorSequenceKeypoint.new(0, Color3.fromRGB(150, 236, 120)),
	ColorSequenceKeypoint.new(0.35, Color3.fromRGB(70, 196, 74)),
	ColorSequenceKeypoint.new(1, Color3.fromRGB(34, 140, 52)),
})
grad.Parent = fill
local shine = Instance.new("Frame") -- połysk w górnej części wypełnienia (styl Glossy Ink)
shine.Name = "Shine"
shine.BorderSizePixel = 0
shine.BackgroundColor3 = Color3.new(1, 1, 1)
shine.BackgroundTransparency = 0.55
shine.Position = UDim2.fromScale(0.04, 0.12)
shine.Size = UDim2.fromScale(0.92, 0.2)
shine.ZIndex = 2
shine.Parent = fill
corner(shine, 0.5)
local function refreshExp(animate: boolean)
	local xp = player:GetAttribute("XP") or 0
	local maxXp = math.max(player:GetAttribute("XPMax") or 100, 1)
	local goal = UDim2.fromScale(math.clamp(xp / maxXp, 0, 1), 1)
	if animate then
		TS:Create(fill, TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = goal }):Play()
	else
		fill.Size = goal
	end
end
refreshExp(false)
player:GetAttributeChangedSignal("XP"):Connect(function()
	refreshExp(true)
end)
player:GetAttributeChangedSignal("XPMax"):Connect(function()
	refreshExp(true)
end)

------------------------------------------------ skalowanie obrysów tekstu
local baseThickness = {}
for _, d in ipairs(panel:GetDescendants()) do
	if d:IsA("UIStroke") and d.ApplyStrokeMode == Enum.ApplyStrokeMode.Contextual then
		baseThickness[d] = d.Thickness
	end
end
local function rescale()
	local k = panel.AbsoluteSize.X / DESIGN_W
	if k <= 0 then
		return
	end
	for s, base in pairs(baseThickness) do
		s.Thickness = math.max(base * k, 1)
	end
end
panel:GetPropertyChangedSignal("AbsoluteSize"):Connect(rescale)

------------------------------------------------ przyciski graficzne: hover / wciśnięcie
local useHover = UIS.MouseEnabled
local function bounce(btn, onClick)
	local sc = btn:FindFirstChildWhichIsA("UIScale")
	local hovering = false
	local function to(v)
		if sc then
			TS:Create(sc, QUICK, { Scale = v }):Play()
		end
	end
	if useHover then
		btn.MouseEnter:Connect(function()
			hovering = true
			to(HOVER_SCALE)
		end)
		btn.MouseLeave:Connect(function()
			hovering = false
			to(1)
		end)
	end
	btn.MouseButton1Down:Connect(function()
		to(PRESS_SCALE)
	end)
	btn.MouseButton1Up:Connect(function()
		to(hovering and HOVER_SCALE or 1)
	end)
	btn.Activated:Connect(function()
		to(hovering and HOVER_SCALE or 1)
		onClick()
	end)
end

------------------------------------------------ przyciski „wypalone” w tle (zakładki, X): bez skalowania i przesuwania
-- Przycisk leży co do piksela na swojej kopii w grafice tła — każde powiększenie, zmniejszenie albo przyciemnienie samego
-- obrazka odsłaniało kopię pod spodem (uwaga Pawła 16–17.11). Reakcja na mysz: nakładka-cień w kształcie przycisku
-- (ten sam obrazek na czarno; dla pola bez obrazka — zaokrąglony prostokąt) i podskok napisu.
-- przezroczystość cienia (1 = brak cienia): spoczynek lekko przygaszony, najechanie = rozjaśnienie (Paweł 18.11: napis
-- się nie animuje — przy skalowaniu wyjeżdżał za przycisk — tylko przycisk się podświetla)
-- Paweł 18.11: bez ciemnej nakładki na przyciskach — aktywny czysty, nieaktywna zakładka tylko lekko przygaszona
local SHADE_ON, SHADE_OFF, SHADE_HOVER_OFF, SHADE_PRESS = 1, 0.8, 0.92, 0.85
local function flatButton(btn: ImageButton, onClick: () -> ()): (boolean) -> ()
	local sc = btn:FindFirstChildWhichIsA("UIScale")
	if sc then
		sc.Scale = 1
	end
	local shade: GuiObject
	if btn.Image ~= "" and btn.ImageTransparency < 1 then
		local img = Instance.new("ImageLabel")
		img.Image = btn.Image
		img.ScaleType = btn.ScaleType
		img.ImageColor3 = Color3.new(0, 0, 0)
		img.ImageTransparency = 1
		img.BackgroundTransparency = 1
		shade = img
	else
		local f = Instance.new("Frame")
		f.BackgroundColor3 = Color3.new(0, 0, 0)
		f.BackgroundTransparency = 1
		f.BorderSizePixel = 0
		local c = Instance.new("UICorner")
		c.CornerRadius = UDim.new(0.22, 0)
		c.Parent = f
		shade = f
	end
	shade.Name = "Shade"
	shade.Size = UDim2.fromScale(1, 1)
	shade.ZIndex = 1
	shade.Parent = btn
	local label = btn:FindFirstChild("Label")
	local lsc: UIScale? = nil
	if label and label:IsA("GuiObject") then
		label.ZIndex = math.max(label.ZIndex, 2)
		lsc = label:FindFirstChildOfClass("UIScale")
		if not lsc then
			lsc = Instance.new("UIScale")
			lsc.Parent = label
		end
	end
	local base, hovering, pressed = SHADE_ON, false, false
	local function apply()
		local t = base
		if hovering then
			t = (base == SHADE_ON) and 1 or SHADE_HOVER_OFF -- aktywny: pełna jasność; nieaktywny: mniej cienia
		end
		if pressed then
			t = math.min(t, SHADE_PRESS)
		end
		local prop = shade:IsA("ImageLabel") and "ImageTransparency" or "BackgroundTransparency"
		TS:Create(shade, QUICK, { [prop] = t }):Play()
		if lsc then
			lsc.Scale = 1 -- napis bez animacji
		end
	end
	btn.MouseEnter:Connect(function()
		hovering = true
		apply()
	end)
	btn.MouseLeave:Connect(function()
		hovering, pressed = false, false
		apply()
	end)
	btn.MouseButton1Down:Connect(function()
		pressed = true
		apply()
	end)
	btn.MouseButton1Up:Connect(function()
		pressed = false
		apply()
	end)
	btn.Activated:Connect(function()
		pressed = false
		apply()
		onClick()
	end)
	apply() -- stan spoczynku od razu (lekko przygaszony), żeby najechanie było widać jako podświetlenie
	return function(active: boolean)
		base = active and SHADE_ON or SHADE_OFF
		apply()
	end
end

------------------------------------------------ zakładki: prawdziwa animacja (Paweł 23.11)
-- Zakładki są wymazane z tła (tools/eq_wymaz_zakladki.py), więc przycisk może się ruszać. Kotwica na dole (0.5, 1):
-- powiększenie rośnie w górę i na boki, nigdy w dół na ramkę statystyk / plecaka pod zakładką.
-- nigdy poniżej 1: pod przyciskiem w tle jest tylko obrys zakładki (środek wymazany), zmniejszenie by go odsłoniło
local TAB_ON, TAB_OFF, TAB_HOVER, TAB_PRESS = 1.05, 1, 0.03, 0.03
local TAB_IN = TweenInfo.new(0.22, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
local TAB_DOWN = TweenInfo.new(0.07, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local function tabButton(btn: ImageButton, onClick: () -> ()): (boolean) -> ()
	local sc = btn:FindFirstChildWhichIsA("UIScale") or Instance.new("UIScale")
	sc.Parent = btn
	local shade = Instance.new("ImageLabel") -- przygaszenie nieaktywnej: ten sam kształt na czarno
	shade.Name = "Shade"
	shade.Image = btn.Image
	shade.ScaleType = btn.ScaleType
	shade.ImageRectOffset = btn.ImageRectOffset -- z grafiki zakładki bierzemy tylko górę (bez ciemnego paska)
	shade.ImageRectSize = btn.ImageRectSize
	shade.SliceCenter = btn.SliceCenter -- szerokie zakładki (26.11) są rozciągane 9-slice
	shade.SliceScale = btn.SliceScale
	shade.ImageColor3 = Color3.new(0, 0, 0)
	shade.ImageTransparency = 1
	shade.BackgroundTransparency = 1
	shade.Size = UDim2.fromScale(1, 1)
	shade.ZIndex = 1
	shade.Parent = btn
	local label = btn:FindFirstChild("Label")
	if label and label:IsA("GuiObject") then
		label.ZIndex = math.max(label.ZIndex, 2)
	end
	local active, hovering, pressed = false, false, false
	local function apply(info: TweenInfo?)
		local s = active and TAB_ON or TAB_OFF
		if hovering then
			s += TAB_HOVER
		end
		if pressed then
			s = math.max(s - TAB_PRESS, 1)
		end
		TS:Create(sc, info or TAB_IN, { Scale = s }):Play()
		local cien = active and 1 or (hovering and 0.88 or 0.72)
		TS:Create(shade, QUICK, { ImageTransparency = cien }):Play()
	end
	btn.MouseEnter:Connect(function()
		hovering = true
		apply()
	end)
	btn.MouseLeave:Connect(function()
		hovering, pressed = false, false
		apply()
	end)
	btn.MouseButton1Down:Connect(function()
		pressed = true
		apply(TAB_DOWN)
	end)
	btn.MouseButton1Up:Connect(function()
		pressed = false
		apply()
	end)
	btn.Activated:Connect(function()
		pressed = false
		onClick()
		-- sprężyste „kliknięcie”: na chwilę większa, potem na swoje miejsce
		sc.Scale = TAB_ON + 0.06
		apply()
	end)
	apply()
	return function(on: boolean)
		active = on
		btn.ZIndex = on and 3 or 2 -- aktywna nad sąsiadkami (przy powiększeniu lekko na nie zachodzi)
		apply()
	end
end

------------------------------------------------ sloty (hotspoty): niewidoczne, tylko kliknięcie
local function hotspot(slot, kind, arg)
	slot.Activated:Connect(function()
		action:Fire(kind, arg)
	end)
end

for _, slot in ipairs(panel.Character.EquipSlots:GetChildren()) do
	if slot:IsA("GuiButton") then
		hotspot(slot, "Slot", slot.Name)
	end
end
for _, slot in ipairs(panel.BackpackGrid:GetChildren()) do
	if slot:IsA("GuiButton") then
		hotspot(slot, "BagSlot", tonumber(slot.Name:match("%d+")))
	end
end
for _, slot in ipairs(panel.Potions:GetChildren()) do
	if slot:IsA("GuiButton") then
		hotspot(slot, "Potion", slot.Name)
	end
end

------------------------------------------------ zakładki (osobno postać i plecak)
local function tabGroup(folder, default)
	local tabs = {}
	for _, t in ipairs(folder:GetChildren()) do
		if t:IsA("ImageButton") then
			table.insert(tabs, t)
		end
	end
	local setters = {}
	local function activate(active)
		for _, t in ipairs(tabs) do
			local on = t == active
			-- nieaktywna zakładka: cień-nakładka (nie ImageColor3 — przez miękki brzeg prześwitywała jasna kopia z tła)
			if setters[t] then
				setters[t](on)
			end
			t.ZIndex = on and 2 or 1
			local label = t:FindFirstChild("Label")
			if label then
				label.TextTransparency = on and 0 or 0.25
			end
		end
	end
	for _, t in ipairs(tabs) do
		setters[t] = tabButton(t, function()
			activate(t)
			action:Fire("Tab", t.Name)
		end)
	end
	activate(folder:FindFirstChild(default))
end
tabGroup(panel.CharacterTabs, "TabAttributes")
tabGroup(panel.BackpackTabs, "TabItems")

------------------------------------------------ statystyki
local function pop(obj, peak)
	local sc = obj:FindFirstChildWhichIsA("UIScale")
	if not sc then
		sc = Instance.new("UIScale")
		sc.Parent = obj
	end
	sc.Scale = peak
	TS:Create(sc, TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
end

-- PROPOZYCJA: wzory dobrane tak, żeby dawały wartości z projektu graficznego (STR 20 → DMG ~12 itd.).
-- Docelowe wzory: B&C/Gra/System RPG.md.
local DERIVED = {
	Strength = function(v) return "DMG ~" .. math.floor(v * 0.6) end,
	Constitution = function(v) return "HP " .. v * 12 end,
	Intelligence = function(v) return "DEF " .. math.floor(v / 2) end,
	Dexterity = function(v) return "DEF " .. math.floor(v / 2) end,
	Luck = function(v) return string.format("CRIT %.2f%%", v * 1.25) end,
	Armor = function(v) return "DMG RED " .. math.floor(v * 0.44) .. "%" end,
}


-- Paweł 2.12: karty pokazują wartości Z WALKI — serwer src/server/PodgladBohatera liczy je silnikiem walki z opisu
-- bohatera (atrybuty + drzewko + pety + przedmioty kowala i kuźni). Podpis pod kartą to to, co statystyka naprawdę
-- daje: Siła — przedział zwykłego ciosu z bronią, Kondycja — HP, Inteligencja — odporność na magię, Zręczność — unik,
-- Szczęście — krytyk, Pancerz — obrona fizyczna. Bez serwera (stary stan gry) — dawne wzory DERIVED.
local podglad: any = nil
local odswiezKarty: { (boolean) -> () } = {}
local PODPISY = {
	Strength = function(p) return "DMG " .. p.ciosOd .. "-" .. p.ciosDo end,
	Constitution = function(p) return "HP " .. tostring(p.zycie) end,
	Intelligence = function(p) return "M.DEF " .. math.floor(p.odpornosc + 0.5) end,
	Dexterity = function(p) return string.format("DODGE %.0f%%", p.unik * 100) end,
	Luck = function(p) return string.format("CRIT %.0f%%", p.krytyk * 100) end,
	Armor = function(p) return "DEF " .. math.floor(p.pancerz + 0.5) end,
}

for _, card in ipairs(panel.Stats:GetChildren()) do
	-- nazwa karty = statystyka: „Card_Strength” -> „Strength” (atrybuty z .model.json nie przechodzą przez Rojo)
	local stat = card.Name:match("^Card_(.+)$")
	if stat then
		local valueLbl, subLbl = card.StatValue, card.StatSub
		local bazowyKolor: Color3? = nil
		local function refresh(animate)
			local v = player:GetAttribute(stat)
			if typeof(v) ~= "number" then
				return
			end
			-- premia z drzewka (atrybuty ST_<stat> i ST_AllStats, w procentach — src/server/SkillTree.server.luau):
			-- karta pokazuje statystykę już z premią, tak jak liczy ją walka; wartość z premią jest błękitna
			local procent = 0
			for _, a in ipairs({ "ST_" .. stat, "ST_AllStats" }) do
				local p = player:GetAttribute(a)
				if typeof(p) == "number" then
					procent += p
				end
			end
			if procent > 0 then
				v = math.floor(v * (1 + procent / 100) + 0.5)
			end
			if bazowyKolor == nil then
				bazowyKolor = valueLbl.TextColor3
			end
			local baza = player:GetAttribute(stat) :: number
			local zWalki = podglad and podglad.statystyki and podglad.statystyki[stat]
			if type(zWalki) == "number" then
				-- wartość z walki; błękit = podniesiona premią (drzewko, pet, przedmiot)
				valueLbl.TextColor3 = if zWalki > baza then Color3.fromRGB(138, 240, 255) else bazowyKolor
				valueLbl.Text = tostring(zWalki)
				subLbl.Text = if PODPISY[stat] then PODPISY[stat](podglad) else subLbl.Text
			else
				valueLbl.TextColor3 = if procent > 0 then Color3.fromRGB(138, 240, 255) else bazowyKolor
				valueLbl.Text = tostring(v)
				if DERIVED[stat] then
					subLbl.Text = DERIVED[stat](v)
				end
			end
			if animate then
				pop(valueLbl, 1.4)
				pop(subLbl, 1.15)
			end
		end
		for _, a in ipairs({ stat, "ST_" .. stat, "ST_AllStats" }) do
			player:GetAttributeChangedSignal(a):Connect(function()
				refresh(gui.Enabled)
			end)
		end
		refresh(false)
		table.insert(odswiezKarty, refresh)
		-- Paweł 23.11: statystyki rosną tylko z treningu i przedmiotów — przyciski „+” (TEST: +1 bez kosztu) usunięte
		local plus = card:FindFirstChild("PlusButton")
		if plus and plus:IsA("GuiObject") then
			plus.Visible = false
			plus.Active = false
		end
	end
end

------------------------------------------------ przedmioty i przeciąganie (TEST: stan tylko po stronie klienta)
local GuiService = game:GetService("GuiService")
-- stan ekwipunku jest wspólny z oknem sklepu (ShopClient): moduł EkwipunekStan obok tego skryptu
local Stan = require(script.Parent:WaitForChild("EkwipunekStan"))

-- podgląd bohatera z serwera: przy otwarciu okna, po zmianie atrybutów i — NATYCHMIAST — gdy synchronizacja EQ ↔
-- serwery (KuzniaSerwer) skończy wysyłać założenie / zdjęcie (Paweł 2.12: „przeliczanie strasznie opóźnione”).
-- Do tej chwili karty pokazują PRZEWIDYWANIE: wartość z ostatniego podglądu ± statystyki przedmiotów, które weszły
-- do slotów albo z nich wyszły (bez mnożników drzewka i peta — serwer po chwili poprawia o resztę).
do
	local okP, PodpowiedzS = pcall(function()
		return require(script.Parent:WaitForChild("PodpowiedzPrzedmiotu", 10)) :: any
	end)
	local GLOWNE = { "Strength", "Constitution", "Intelligence", "Dexterity", "Luck" }
	local function sumaZalozonych(): { [string]: number }
		local w: { [string]: number } = {}
		for _, id in pairs(Stan.equip) do
			local d = Stan.definicja(id)
			local st = if d and d.staty then d.staty elseif okP and PodpowiedzS.staty then PodpowiedzS.staty(id) else nil
			for _, k in ipairs(GLOWNE) do
				local v = st and st[k]
				if type(v) == "number" then
					w[k] = (w[k] or 0) + v
				end
			end
		end
		return w
	end
	local sumaPodgladu: { [string]: number } = {}
	local function przewidz()
		if not podglad or not podglad.statystyki then
			return
		end
		local teraz = sumaZalozonych()
		local zmiana = false
		for _, k in ipairs(GLOWNE) do
			local roznica = (teraz[k] or 0) - (sumaPodgladu[k] or 0)
			if roznica ~= 0 then
				zmiana = true
			end
		end
		if not zmiana then
			return
		end
		local kopia = table.clone(podglad)
		kopia.statystyki = table.clone(podglad.statystyki)
		for _, k in ipairs(GLOWNE) do
			kopia.statystyki[k] = (kopia.statystyki[k] or 0) + (teraz[k] or 0) - (sumaPodgladu[k] or 0)
		end
		local prawdziwy = podglad
		podglad = kopia
		for _, f in ipairs(odswiezKarty) do
			f(gui.Enabled)
		end
		podglad = prawdziwy
	end

	local czekaNa = 0
	local function pobierz(opoznienie: number)
		czekaNa += 1
		local moje = czekaNa
		task.delay(opoznienie, function()
			if moje ~= czekaNa then
				return
			end
			local rf = RS:FindFirstChild("PodgladBohatera")
			if not (rf and rf:IsA("RemoteFunction")) then
				return
			end
			local suma = sumaZalozonych()
			local ok, w = pcall(function()
				return (rf :: RemoteFunction):InvokeServer()
			end)
			if ok and type(w) == "table" and w.ok then
				podglad = w
				sumaPodgladu = suma
				for _, f in ipairs(odswiezKarty) do
					f(false)
				end
			elseif ok and type(w) == "table" and w.powod == "za_szybko" then
				pobierz(0.35)
			end
		end)
	end
	gui:GetPropertyChangedSignal("Enabled"):Connect(function()
		if gui.Enabled then
			pobierz(0)
		end
	end)
	Stan.Zmiana.Event:Connect(function()
		przewidz()
		pobierz(1) -- zapas, gdyby synchronizacja nie odpowiedziała
	end)
	task.spawn(function()
		local okS, Serwer = pcall(function()
			return require(script.Parent:WaitForChild("KuzniaSerwer", 10)) :: any
		end)
		if okS and type(Serwer) == "table" and Serwer.Zsynchronizowano then
			Serwer.Zsynchronizowano:Connect(function()
				pobierz(0)
			end)
		end
	end)
	for _, a in ipairs({ "Level", "Strength", "Constitution", "Intelligence", "Dexterity", "Luck", "Armor", "Class" }) do
		player:GetAttributeChangedSignal(a):Connect(function()
			pobierz(0.3)
		end)
	end
	pobierz(3)
end
local DRAG_START = 6 -- px ruchu, po których kliknięcie staje się przeciąganiem
-- Paweł 26.11: plecak = ITEMS / OTHERS (po 3 strony po 25 slotów) + SKILLS (umiejętności z drzewka)
local BAG_TABS = { TabItems = "Items", TabOthers = "Others", TabSkills = "Skills" }

local equipFolder, bagFolder = panel.Character.EquipSlots, panel.BackpackGrid
local equip = Stan.equip -- nazwa slotu ("Slot_Trinket") -> id przedmiotu
local bag = Stan.bag -- kategoria -> [numer slotu 1–25] -> id
local bagTab = "Items" -- aktywna zakładka plecaka
local strona = 0 -- strona plecaka (0 … Stan.STRONY - 1), strzałki pod plecakiem

local allSlots = {}
for _, folder in ipairs({ equipFolder, bagFolder }) do
	for _, s in ipairs(folder:GetChildren()) do
		if s:IsA("GuiButton") then
			table.insert(allSlots, s)
		end
	end
end

local function isBag(slot)
	return slot.Parent == bagFolder
end
local function bagIndex(slot)
	return tonumber(slot.Name:match("%d+")) + strona * Stan.NA_STRONE
end
local function get(slot)
	if isBag(slot) then
		local page = bag[bagTab]
		return page and page[bagIndex(slot)] -- zakładka SKILLS nie trzyma przedmiotów
	end
	return equip[slot.Name]
end
local function set(slot, id)
	if isBag(slot) then
		bag[bagTab][bagIndex(slot)] = id
	else
		equip[slot.Name] = id
	end
end

local function render(slot)
	local id = get(slot)
	Stan.rysujIkone(slot.Icon, id)
	slot.Icon.ImageTransparency = 0
	slot.Icon.Rotation = 0
	local ramka = slot:FindFirstChild("RamkaRzadkosci")
	if ramka and ramka:IsA("ImageLabel") then
		ramka.ImageTransparency = 0 -- po przeciąganiu (przygaszona w slocie źródłowym)
	end
	-- zasłonka wypalonej sylwetki (hełm, sakiewka…): tylko gdy w slocie leży przedmiot
	local cover = slot:FindFirstChild("Cover")
	if cover then
		cover.Visible = id ~= nil
	end
end
local function renderAll()
	for _, s in ipairs(allSlots) do
		render(s)
	end
end

local function fitsEquip(slot, id)
	local d = Stan.definicja(id)
	return id == nil or (d ~= nil and (d.slot == "Any" or "Slot_" .. d.slot == slot.Name))
end

local function shake(obj)
	-- „nie pasuje”: krótkie potrząśnięcie ikoną (bez ramek)
	task.spawn(function()
		for _, r in ipairs({ 12, -10, 7, -4, 0 }) do
			TS:Create(obj, TweenInfo.new(0.05), { Rotation = r }):Play()
			task.wait(0.05)
		end
	end)
end

-- odkłada przedmiot na stronę plecaka jego kategorii (preferowany numer slotu albo pierwszy wolny)
local storeInBag = Stan.doPlecaka

local function hintTab(category)
	local tab = panel.BackpackTabs:FindFirstChild("Tab" .. category)
	if tab then
		pop(tab, 1.2)
	end
end

local function move(from, target)
	local moving, there = get(from), get(target)
	if isBag(target) then
		local cat = Stan.zakladka(Stan.definicja(moving))
		if cat ~= bagTab then
			-- inna zakładka: przedmiot trafia na stronę swojej kategorii (tu znika z widoku)
			if not storeInBag(moving, bagIndex(target)) then
				return false
			end
			set(from, nil)
			hintTab(cat)
			return true
		end
		if there and not isBag(from) and not fitsEquip(from, there) then
			return false -- zamiana: przedmiot z plecaka nie pasuje do slotu, z którego przyszliśmy
		end
	elseif not fitsEquip(target, moving) then
		return false
	end
	set(target, moving)
	set(from, nil)
	if there then
		if isBag(from) or fitsEquip(from, there) then
			set(from, there)
		else
			storeInBag(there)
		end
	end
	return true
end

local function screenPos(input)
	-- Uwaga: AbsolutePosition w Roblox jest zawsze liczone POD paskiem Robloxa (także gdy ScreenGui ma
	-- IgnoreGuiInset = true), tak samo jak InputObject.Position. Porównujemy więc wprost, bez insetu.
	return Vector2.new(input.Position.X, input.Position.Y)
end

local function slotAt(pos)
	for _, s in ipairs(allSlots) do
		local p, z = s.AbsolutePosition, s.AbsoluteSize
		if pos.X >= p.X and pos.X <= p.X + z.X and pos.Y >= p.Y and pos.Y <= p.Y + z.Y then
			return s
		end
	end
	return nil
end

local drag -- { from = slot, start = Vector2, ghost = Frame?, skala = UIScale? }

-- puszczony duch dolatuje do slotu (cel) albo — bez celu — maleje w miejscu; potem znika (5.12.2026)
local ODLOT = TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local function odlotDucha(d, cel, potem: (() -> ())?)
	local g, skala = d.ghost, d.skala
	if cel then
		local inset = GuiService:GetGuiInset()
		local p = cel.AbsolutePosition + cel.AbsoluteSize / 2
		TS:Create(g, ODLOT, { Position = UDim2.fromOffset(p.X + inset.X, p.Y + inset.Y) }):Play()
		if skala then
			TS:Create(skala, ODLOT, { Scale = 1 }):Play()
		end
	elseif skala then
		TS:Create(skala, ODLOT, { Scale = 0.5 }):Play()
	end
	task.delay(ODLOT.Time, function()
		g:Destroy()
		if potem then
			potem()
		end
	end)
end

-- Karol 9.12.2026: „po szybkim dwukrotnym kliknięciu itemu w EQ — automatycznie się zakłada, bez konieczności
-- przeciągania”. Dwuklik (albo dwa szybkie dotknięcia) na przedmiocie w plecaku zakłada go do jego slotu — to, co tam
-- leżało, wraca na jego miejsce w plecaku; dwuklik na założonym przedmiocie zdejmuje go do plecaka. Ten sam ruch co
-- przeciągnięcie (move, Stan.zmieniono, akcja „Move”), więc serwer i postać widzą to samo.
local DWUKLIK = 0.4 -- s: najdłuższa przerwa między kliknięciami
local ostatnieKlikniecie -- { slot = GuiButton, id = string, czas = number }

local function slotDoZalozenia(id)
	local d = Stan.definicja(id)
	if not d then
		return nil
	end
	if d.slot ~= "Any" then
		local s = equipFolder:FindFirstChild("Slot_" .. d.slot)
		return if s and s:IsA("GuiButton") and s.Visible then s else nil
	end
	local wolny, pierwszy
	for _, s in ipairs(equipFolder:GetChildren()) do
		if s:IsA("GuiButton") and s.Visible and fitsEquip(s, id) then
			pierwszy = pierwszy or s
			if equip[s.Name] == nil then
				wolny = wolny or s
			end
		end
	end
	return wolny or pierwszy
end

local function wolnySlotPlecaka()
	local najlepszy, nr
	for _, s in ipairs(bagFolder:GetChildren()) do
		if s:IsA("GuiButton") and get(s) == nil then
			local n = tonumber(s.Name:match("%d+"))
			if n and (nr == nil or n < nr) then
				najlepszy, nr = s, n
			end
		end
	end
	return najlepszy
end

local function dwuklik(slot)
	local id = get(slot)
	if not id then
		return
	end
	if isBag(slot) then
		local cel = slotDoZalozenia(id)
		if cel and move(slot, cel) then
			Stan.zmieniono() -- przerysowuje okno (renderAll) i lewą stronę sklepu
			action:Fire("Move", { from = slot.Name, to = cel.Name, item = id })
			pop(cel.Icon, 1.15)
		else
			shake(slot.Icon) -- ta klasa nie ma takiego slotu (np. tarcza u maga) albo przedmiot się nie zakłada
		end
		return
	end
	local cel = wolnySlotPlecaka()
	local ok = false
	if cel then
		ok = move(slot, cel)
	elseif storeInBag(id) then -- strona plecaka pełna: pierwszy wolny slot na dalszych stronach
		set(slot, nil)
		ok = true
	end
	if ok then
		Stan.zmieniono()
		action:Fire("Move", { from = slot.Name, to = if cel then cel.Name else "Backpack", item = id })
		if cel and get(cel) == id then
			pop(cel.Icon, 1.15)
		end
	else
		shake(slot.Icon) -- plecak pełny
	end
end

UIS.InputBegan:Connect(function(input)
	local t = input.UserInputType
	if not gui.Enabled or drag or (t ~= Enum.UserInputType.MouseButton1 and t ~= Enum.UserInputType.Touch) then
		return
	end
	local pos = screenPos(input)
	local s = slotAt(pos)
	if s and get(s) then
		drag = { from = s, start = pos }
	end
end)

UIS.InputChanged:Connect(function(input)
	if not drag then
		return
	end
	local t = input.UserInputType
	if t ~= Enum.UserInputType.MouseMovement and t ~= Enum.UserInputType.Touch then
		return
	end
	local pos = screenPos(input)
	if not drag.ghost and (pos - drag.start).Magnitude >= DRAG_START then
		-- Karol 5.12.2026 (pierwszy przejazd): „podczas przenoszenia itemu ramka się nie rusza, a powinna … przeciągnięcia
		-- powinny działać płynnie”. Duch to cały kafelek wielkości slotu: kopia ramki rzadkości i ikony (ze znaczkami
		-- zaklęcia i poziomu) w tym samym układzie co w slocie; w slocie zostaje przygaszony kafelek. Unosi się (×1,12),
		-- a po puszczeniu dolatuje do celu albo wraca na miejsce (OdlotDucha niżej).
		local from = drag.from
		local g = Instance.new("Frame")
		g.Name = "DragGhost"
		g.BackgroundTransparency = 1
		g.AnchorPoint = Vector2.new(0.5, 0.5)
		g.Size = UDim2.fromOffset(from.AbsoluteSize.X, from.AbsoluteSize.Y)
		g.ZIndex = 50
		for _, nazwa in { "RamkaRzadkosci", "Icon" } do
			local c = from:FindFirstChild(nazwa)
			if c and c:IsA("GuiObject") and c.Visible then
				c:Clone().Parent = g
			end
		end
		local skala = Instance.new("UIScale")
		skala.Parent = g
		g.Parent = gui
		TS:Create(skala, TweenInfo.new(0.12, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1.12 }):Play()
		drag.ghost = g
		drag.skala = skala
		from.Icon.ImageTransparency = 0.6
		local ramka = from:FindFirstChild("RamkaRzadkosci")
		if ramka and ramka:IsA("ImageLabel") then
			ramka.ImageTransparency = 0.6
		end
	end
	if drag.ghost then
		-- ScreenGui ignoruje pasek, więc do pozycji rysowania dodajemy jego wysokość
		local inset = GuiService:GetGuiInset()
		drag.ghost.Position = UDim2.fromOffset(pos.X + inset.X, pos.Y + inset.Y)
	end
end)

UIS.InputEnded:Connect(function(input)
	local t = input.UserInputType
	if not drag or (t ~= Enum.UserInputType.MouseButton1 and t ~= Enum.UserInputType.Touch) then
		return
	end
	local d = drag
	drag = nil
	if not d.ghost then
		-- zwykłe kliknięcie (obsługuje hotspot); drugie szybkie kliknięcie w ten sam przedmiot = dwuklik
		local teraz, id = os.clock(), get(d.from)
		local o = ostatnieKlikniecie
		if o and o.slot == d.from and o.id == id and teraz - o.czas <= DWUKLIK then
			ostatnieKlikniecie = nil
			dwuklik(d.from)
		else
			ostatnieKlikniecie = { slot = d.from, id = id, czas = teraz }
		end
		return
	end
	ostatnieKlikniecie = nil
	local target = slotAt(screenPos(input))
	local item = get(d.from)
	if target and target ~= d.from and move(d.from, target) then
		Stan.zmieniono() -- przerysowuje to okno (renderAll) i lewą stronę sklepu
		action:Fire("Move", { from = d.from.Name, to = target.Name, item = item })
		if get(target) == item then
			-- kafelek w celu pokazuje się, gdy duch doleci (bez dwóch kopii naraz)
			target.Icon.ImageTransparency = 1
			local ramka = target:FindFirstChild("RamkaRzadkosci")
			if ramka and ramka:IsA("ImageLabel") then
				ramka.ImageTransparency = 1
			end
			odlotDucha(d, target, function()
				render(target)
				pop(target.Icon, 1.15)
			end)
		else
			odlotDucha(d, nil) -- przedmiot poszedł na stronę innej zakładki plecaka
		end
	else
		-- ten przedmiot tu nie pasuje (albo puszczony obok): wraca na miejsce, a przy złym slocie się trzęsie
		odlotDucha(d, d.from, function()
			render(d.from)
			if target and target ~= d.from then
				shake(d.from.Icon)
			end
		end)
	end
end)

-- zmiana zakładki plecaka = inna strona plecaka
action.Event:Connect(function(a, name)
	if a == "Tab" and BAG_TABS[name] then
		bagTab = BAG_TABS[name]
		strona = 0
		renderAll()
	end
end)

-- Karol 5.12.2026 (pierwszy przejazd: „dalej są stare itemy i stare dziwne modele w ręce”): bez przedmiotu
-- testowego „Scrap” w slocie talizmanu i bez starej broni startowej klasy z Shared.Items (Stone Club, Curly Staff,
-- Slingshot — ClassData.Classes[].weapon). Broń i strój na start daje zestaw podstawowy kowala (przedmioty z puli,
-- „podstawowy” w swiat/kowal_proba): przychodzi do okna przez Stan.zKowala jak każdy przedmiot kowala, założony.
-- Stara broń startowa nie miała odpowiednika u kowala, więc w świecie i w walce kot trzymał prosty model z klocków.
Stan.Zmiana.Event:Connect(renderAll)
renderAll()

local levelLbl = panel.Character.LevelBadge.LevelText
local function refreshLevel()
	levelLbl.Text = "LV " .. tostring(player:GetAttribute("Level") or 1)
end
player:GetAttributeChangedSignal("Level"):Connect(refreshLevel)

------------------------------------------------ znaczek klasy przy poziomie (emblemat z ekranu wyboru klasy)
local function refreshClassBadge(badge: ImageLabel)
	local ok, ClassData = pcall(function()
		return require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("ClassData"))
	end)
	local ok2, Icons = pcall(function()
		return require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("ClassSelectIcons"))
	end)
	local c = ok and ok2 and ClassData.byId(player:GetAttribute("Class") or "")
	badge.Image = c and Icons[c.emblem] or ""
	badge.Visible = c ~= nil
end
do
	local badge = panel.Character.LevelBadge:FindFirstChild("ClassBadge")
	if badge then
		refreshClassBadge(badge)
		player:GetAttributeChangedSignal("Class"):Connect(function()
			refreshClassBadge(badge)
		end)
	end
end
refreshLevel()

------------------------------------------------ portret rasy w ramce (Paweł 23.11)
pcall(function()
	-- ramka z portretem rasy w miejscu starej ramki (wymazanej z EqBg1); poziom i przycisk drzewka na wierzchu
	local ch = panel.Character
	-- ramka rasy w miejscu starej ramki; pasek, napis „LV” i ikonka klasy na jej torze (Paweł 23.11)
	local badge = ch:WaitForChild("LevelBadge")
	local napis = badge:WaitForChild("LevelText") :: TextLabel
	-- ikonka klasy może być większa niż pasek (ScaleWithParentSize ograniczało ją do wysokości LevelBadge)
	local ikonka = badge:WaitForChild("ClassBadge") :: GuiObject
	-- pasek bez własnego ciemnego tła; końce lekko zaokrąglone (Paweł 23.11: „bardziej prosty, żeby na fulla dopełniał”)
	expBar.BackgroundTransparency = 1
	for _, d in ipairs(expBar:GetDescendants()) do
		if d:IsA("UICorner") then
			d.CornerRadius = UDim.new(0.25, 0)
		elseif d.Name == "Track" and d:IsA("Frame") then
			d.BackgroundTransparency = 1
			d.Position, d.Size = UDim2.fromScale(0, 0), UDim2.fromScale(1, 1)
		end
	end
	local proporcje = ikonka:FindFirstChildOfClass("UIAspectRatioConstraint")
	if proporcje then
		proporcje.AspectType = Enum.AspectType.FitWithinMaxSize
	end
	local granica = napis:FindFirstChildOfClass("UITextSizeConstraint")
	if granica then
		granica.MaxTextSize = 60
	end
	local RAMKA_EQ = { 405 / BG_W, 145 / BG_H, 265 / BG_W, 292 / BG_H } -- ramka rasy na tle: px 405–670 × 145–437
	require(RS:WaitForChild("Shared"):WaitForChild("RacePortraitUI")).attach({
		rodzic = ch,
		prostokat = { 0.1981, 0.1246, 0.1296, 0.2508 }, -- stara ramka w EqBg1: px 405–670 × 145–437 z 2045 × 1164
		zindex = 2,
		nad = { badge, ch:WaitForChild("SkillTreeButton") },
		-- zielony pasek i kontener napisu w torze ramki WYBRANEJ rasy — wymiary z Figmy (Shared.RacePortraits.Tor;
		-- prostokąty ExpBar w ramkach RaceFrame<Id>, 4 px od złota obrazka ≈ 1 px w grze; Paweł 23.11)
		pasek = {
			{ obj = expBar, ramka = RAMKA_EQ },
			{ obj = badge, ramka = RAMKA_EQ },
		},
		uklad = {
			-- napis „LV” obniżony o kilka pikseli (Paweł 23.11), dalej w całości w pasku
			{ obj = napis, rect = { 0.03, 0.2, 0.94, 0.75 } },
			-- ikonka klasy: większa, na lewym końcu paska, przed nim (Paweł 23.11)
			{ obj = ikonka, rect = { 0.02, 0.5, 1.3 * 39 / 181, 1.3 } }, -- kwadrat 1,3 × wysokość toru
		},
	})
	badge.ZIndex = 4 -- napis „LV” i ikonka klasy (dziecko LevelBadge) przed paskiem (ExpBar 3)
end)

------------------------------------------------ otwieranie / zamykanie
local isOpen, busy = false, false

local function open()
	if isOpen or busy then
		return
	end
	isOpen = true
	gui.Enabled = true
	rescale()
	-- Paweł 24.11: okno od razu, bez wjazdu (wcześniej skalowanie 0,85 -> 1 przez 0,28 s i migało)
	backdrop.BackgroundTransparency = 0.45
	panelScale.Scale = 1
	action:Fire("Opened")
end

local function close()
	if not isOpen or busy then
		return
	end
	busy = true
	TS:Create(backdrop, TweenInfo.new(0.15), { BackgroundTransparency = 1 }):Play()
	local t = TS:Create(panelScale, TweenInfo.new(0.15, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Scale = 0.85 })
	t.Completed:Connect(function()
		gui.Enabled = false
		isOpen, busy = false, false
		action:Fire("Closed")
	end)
	t:Play()
end

flatButton(panel.CloseButton, close) -- X leży na swojej kopii w tle: bez skalowania
backdrop.Activated:Connect(close)

hudPressed.Event:Connect(function(name)
	if name == "Equipment" then
		if isOpen then
			close()
		else
			open()
		end
	end
end)

------------------------------------------------ podpowiedź przedmiotu i porównanie (Paweł 26.11)
-- Najechanie na przedmiot (sloty założone i plecak): nazwa, rzadkość, statystyki (PodpowiedzPrzedmiotu).
-- Lupa między slotem amuletu a plecakiem przełącza porównanie z przedmiotem założonym w tym samym slocie (+/−/0).
local Podpowiedz = require(script.Parent:WaitForChild("PodpowiedzPrzedmiotu"))

-- Paweł 2.12: najechanie na kartę statystyki mówi, co ta statystyka daje. Teksty według silnika walki
-- (src/server/Walka/Statystyki.luau i Umiejetnosci.luau, stałe w Dane.stale) — nie według podpisów pod kartami.
local OPIS_STATYSTYK = {
	Strength = { "Hit damage: every point adds +0.75 to each weapon hit.", "Skills that strike use your hit, so they grow too." },
	Constitution = { "Max health: every point adds +11.5 HP.", "Your class multiplies it (warriors get the most)." },
	Intelligence = { "Magic resistance: every point blocks 1 magic damage per hit.", "Skill power: your skills hit harder, up to +180%." },
	Dexterity = { "Dodge chance: grows toward your class limit (60% at most).", "Critical hits deal more damage." },
	Luck = { "Critical hit chance: from 5% up to 65% (75% at most)." },
	Armor = { "Physical defense: every point blocks 1.4 physical damage per hit.", "Defense never stops more than 75% of a hit." },
}
for _, card in ipairs(panel.Stats:GetChildren()) do
	local stat = card.Name:match("^Card_(.+)$")
	if stat and OPIS_STATYSTYK[stat] and card:IsA("GuiObject") then
		Podpowiedz.podepnijUmiejetnosc(card, function()
			local linie = table.clone(OPIS_STATYSTYK[stat])
			-- unik, krytyk i moc umiejętności rosną z malejącym przyrostem (punkty / (punkty + połowa drogi))
			if stat == "Dexterity" or stat == "Luck" or stat == "Intelligence" then
				table.insert(linie, "Each point gives a bit less the closer you get to the limit.")
			end
			return {
				nazwa = string.upper(stat),
				rodzaj = "STAT",
				opis = linie,
				stopka = "Items, pets and the skill tree add to it",
			}
		end)
	end
end
for _, s in ipairs(allSlots) do
	Podpowiedz.podepnij(s, function()
		return get(s), { zalozony = not isBag(s) }
	end)
end
local porownajEq = panel:FindFirstChild("CompareButton")
if porownajEq then
	local function pokazPorownanie()
		local on = porownajEq:FindFirstChild("On")
		if on then
			on.Visible = Podpowiedz.porownanie
		end
	end
	bounce(porownajEq, function()
		Podpowiedz.ustawPorownanie(not Podpowiedz.porownanie)
	end)
	Podpowiedz.Zmiana.Event:Connect(pokazPorownanie)
	pokazPorownanie()
end

------------------------------------------------ strony plecaka i umiejętności (Paweł 26.11, przebudowa po konsultacji)
-- Plecak: ITEMS / OTHERS mają po Stan.STRONY stron po 25 slotów (strzałki i tabliczka pod plecakiem), SKILLS — zdobyte
-- umiejętności (odblokowane w drzewku, gałąź SKILLS). Umiejętność przeciąga się z zakładki SKILLS na jeden z trzech
-- slotów w pasie między postacią a plecakiem (pod lupą); przeciągnięcie ze slotu poza pas zdejmuje ją. Sloty otwiera
-- drzewko (SKILL SLOT I–III) — zamknięty slot ma kłódkę na placeholderze kuli ognia. Serwer: SkillSloty.
-- Podpowiedź umiejętności: co robi, koszt many, obrażenia, efekty (dane walki Karola przez Shared.SkilleDane).
local pages = panel:FindFirstChild("Pages")
local strip = panel:FindFirstChild("SkillStrip")
local Shared = RS:WaitForChild("Shared")
local SkillIcons = require(Shared:WaitForChild("SkillTreeIcons")) :: any
local TreeData = require(Shared:WaitForChild("SkillTreeData")) :: any
local okSD, SkilleDane = pcall(function()
	return require(Shared:WaitForChild("SkilleDane"))
end)
if not okSD then
	SkilleDane = {}
end
local zdalneSkilli = RS:WaitForChild("SkillSloty", 30) :: RemoteFunction?
local stanSkilli: any = nil
local placeholder = if strip then (strip:WaitForChild("SkillSlot1"):WaitForChild("Icon") :: ImageLabel).Image else ""

local function infoUmiejetnosci(id: string?): any
	if not id or id == "" or not stanSkilli then
		return nil
	end
	for _, u in ipairs(stanSkilli.umiejetnosci) do
		if u.id == id then
			local node = TreeData.Nodes[id]
			local d = node and (SkilleDane :: any)[node.stat] or nil
			local okD, drz = pcall(function()
				return TreeData.describe(node, u.poziom or 1)
			end)
			return {
				nazwa = u.nazwa,
				rodzaj = d and d.rodzaj or "SKILL",
				mana = d and d.mana or 0,
				opis = d and d.opis or {},
				drzewko = if okD and type(drz) == "string" then "Tree lv " .. (u.poziom or 1) .. ": " .. drz else nil,
				stopka = "Drag onto a skill slot",
			}
		end
	end
	return nil
end

local function umiejetnoscWBagu(slot): any
	if bagTab ~= "Skills" or not stanSkilli then
		return nil
	end
	local nr = tonumber(slot.Name:match("%d+"))
	return nr and stanSkilli.umiejetnosci[nr] or nil
end

local function rysujStrony()
	if not pages then
		return
	end
	pages.Visible = bagTab ~= "Skills"
	local etykieta = pages:FindFirstChild("PageLabel")
	local t = etykieta and etykieta:FindFirstChild("Text")
	if t then
		t.Text = string.format("%d / %d", strona + 1, Stan.STRONY)
	end
end

local function rysujPas()
	if not strip then
		return
	end
	local s = stanSkilli
	for i = 1, 3 do
		local slot = strip:FindFirstChild("SkillSlot" .. i)
		if not slot then
			continue
		end
		local otwarty = s ~= nil and i <= (s.slotow or 0)
		local wybrany = if s then s.wybrane[i] else ""
		slot.Lock.Visible = not otwarty
		local node = otwarty and wybrany ~= "" and TreeData.Nodes[wybrany]
		if node then
			slot.Icon.Image = SkillIcons[node.icon] or placeholder
			slot.Icon.ImageTransparency = 0
		else
			slot.Icon.Image = placeholder
			slot.Icon.ImageTransparency = if otwarty then 0.8 else 0.25
		end
	end
end

local function rysujSkilleWPlecaku()
	if bagTab ~= "Skills" then
		return
	end
	for i = 1, Stan.NA_STRONE do
		local s = bagFolder:FindFirstChild(string.format("BagSlot%02d", i))
		local u = stanSkilli and stanSkilli.umiejetnosci[i]
		if s and u then
			s.Icon.Image = SkillIcons[u.ikona] or ""
			s.Icon.ImageTransparency = 0
			local naPasie = table.find(stanSkilli.wybrane, u.id) ~= nil
			s.Icon.ImageColor3 = if naPasie then Color3.fromRGB(150, 150, 150) else Color3.new(1, 1, 1)
		elseif s then
			s.Icon.ImageColor3 = Color3.new(1, 1, 1)
		end
	end
end

-- renderAll rysuje też strony, umiejętności w plecaku i pas (zmienna lokalna: wszystkie wywołania biorą nową wersję)
local renderPrzedmiotow = renderAll
renderAll = function()
	renderPrzedmiotow()
	if bagTab ~= "Skills" then
		for _, s in ipairs(bagFolder:GetChildren()) do
			local ik = s:FindFirstChild("Icon")
			if ik and ik:IsA("ImageLabel") then
				ik.ImageColor3 = Color3.new(1, 1, 1)
			end
		end
	end
	rysujSkilleWPlecaku()
	rysujStrony()
	rysujPas()
end

local function pobierzSkille(polecenie: string, a: any?, b: any?)
	if not zdalneSkilli then
		return
	end
	local ok, w = pcall(function()
		return (zdalneSkilli :: RemoteFunction):InvokeServer(polecenie, a, b)
	end)
	if ok and type(w) == "table" and w.ok then
		stanSkilli = w
	end
	renderAll()
end

-- strzałki stron
if pages then
	local function zmienStrone(o: number)
		strona = (strona + o) % Stan.STRONY
		renderAll()
	end
	bounce(pages:WaitForChild("PrevPage"), function()
		zmienStrone(-1)
	end)
	bounce(pages:WaitForChild("NextPage"), function()
		zmienStrone(1)
	end)
end

-- podpowiedzi umiejętności (plecak SKILLS i pas)
for _, s in ipairs(bagFolder:GetChildren()) do
	if s:IsA("GuiObject") then
		Podpowiedz.podepnijUmiejetnosc(s, function()
			local u = umiejetnoscWBagu(s)
			return u and infoUmiejetnosci(u.id) or nil
		end)
	end
end
if strip then
	for i = 1, 3 do
		local slot = strip:FindFirstChild("SkillSlot" .. i)
		if slot then
			Podpowiedz.podepnijUmiejetnosc(slot, function()
				local s = stanSkilli
				if not s then
					return nil
				end
				if i > (s.slotow or 0) then
					return { nazwa = "LOCKED SLOT", rodzaj = "SKILL SLOT",
						opis = { "Unlock it in the skill tree:", "SKILLS branch, SKILL SLOT " .. string.rep("I", i) } }
				end
				local info = infoUmiejetnosci(s.wybrane[i])
				if info then
					info.stopka = "Drag out of the slot to remove"
					return info
				end
				return { nazwa = "EMPTY SLOT", rodzaj = "SKILL SLOT", opis = { "Drag a skill here from the", "SKILLS tab of the backpack" } }
			end)
		end
	end
end

-- przeciąganie umiejętności: z plecaka (SKILLS) na slot pasa; ze slotu na inny slot (zamiana) albo poza pas (zdjęcie)
local skillDrag: any = nil
local function slotPasaPod(pos: Vector2): number?
	if not strip then
		return nil
	end
	for i = 1, 3 do
		local s = strip:FindFirstChild("SkillSlot" .. i) :: GuiObject?
		if s then
			local p, z = s.AbsolutePosition, s.AbsoluteSize
			if pos.X >= p.X and pos.X <= p.X + z.X and pos.Y >= p.Y and pos.Y <= p.Y + z.Y then
				return i
			end
		end
	end
	return nil
end

UIS.InputBegan:Connect(function(input)
	local t = input.UserInputType
	if not gui.Enabled or skillDrag or not stanSkilli or (t ~= Enum.UserInputType.MouseButton1 and t ~= Enum.UserInputType.Touch) then
		return
	end
	local pos = screenPos(input)
	local naPasie = slotPasaPod(pos)
	if naPasie then
		local id = stanSkilli.wybrane[naPasie]
		if id and id ~= "" then
			skillDrag = { id = id, zPasa = naPasie, start = pos }
		end
		return
	end
	local s = slotAt(pos)
	if s and isBag(s) then
		local u = umiejetnoscWBagu(s)
		if u then
			skillDrag = { id = u.id, start = pos }
		end
	end
end)

UIS.InputChanged:Connect(function(input)
	if not skillDrag then
		return
	end
	local t = input.UserInputType
	if t ~= Enum.UserInputType.MouseMovement and t ~= Enum.UserInputType.Touch then
		return
	end
	local pos = screenPos(input)
	if not skillDrag.ghost and (pos - skillDrag.start).Magnitude >= DRAG_START then
		local node = TreeData.Nodes[skillDrag.id]
		local g = Instance.new("ImageLabel")
		g.Name = "SkillGhost"
		g.BackgroundTransparency = 1
		g.Image = node and SkillIcons[node.icon] or ""
		g.AnchorPoint = Vector2.new(0.5, 0.5)
		local bok = if strip then strip.SkillSlot1.AbsoluteSize.X * 1.1 else 48
		g.Size = UDim2.fromOffset(bok, bok)
		g.ZIndex = 50
		g.Parent = gui
		skillDrag.ghost = g
		Podpowiedz.schowaj()
	end
	if skillDrag.ghost then
		local inset = GuiService:GetGuiInset()
		skillDrag.ghost.Position = UDim2.fromOffset(pos.X + inset.X, pos.Y + inset.Y)
	end
end)

UIS.InputEnded:Connect(function(input)
	local t = input.UserInputType
	if not skillDrag or (t ~= Enum.UserInputType.MouseButton1 and t ~= Enum.UserInputType.Touch) then
		return
	end
	local d = skillDrag
	skillDrag = nil
	if not d.ghost then
		return
	end
	d.ghost:Destroy()
	local cel = slotPasaPod(screenPos(input))
	if cel then
		if cel ~= d.zPasa then
			if stanSkilli and cel > (stanSkilli.slotow or 0) then
				shake(strip["SkillSlot" .. cel].Icon) -- zamknięty slot
				return
			end
			task.spawn(function()
				pobierzSkille("wybierz", cel, d.id)
				pop(strip["SkillSlot" .. cel].Icon, 1.25)
			end)
		end
	elseif d.zPasa then
		task.spawn(pobierzSkille, "wybierz", d.zPasa, "") -- przeciągnięta poza pas: zdejmujemy
	end
end)

action.Event:Connect(function(a)
	if a == "Opened" then
		task.spawn(pobierzSkille, "stan")
	end
end)
player:GetAttributeChangedSignal("SkillTree"):Connect(function()
	if gui.Enabled then
		task.spawn(pobierzSkille, "stan")
	end
end)
task.spawn(pobierzSkille, "stan")

------------------------------------------------ menu kołowe przedmiotu (Paweł 1.12.2026)
-- Prawy przycisk myszy na przedmiocie w plecaku albo w slocie: menu kołowe SELL / CANCEL, a dla broni także ENCHANT
-- (otwiera okno enchantera; przeniesienie gracza do maga dojdzie razem z jego miejscem w świecie). Sprzedaż za Rybki
-- (D-197) wymaga serwera — do tego czasu SELL tylko o tym informuje.
task.spawn(function()
	local okM, Menu = pcall(function()
		return require(script.Parent:WaitForChild("MenuKolowe", 15))
	end)
	if not okM or type(Menu) ~= "table" then
		return
	end
	for _, s in ipairs(allSlots) do
		s.MouseButton2Click:Connect(function()
			local id = get(s)
			local d = id and Stan.definicja(id)
			if not d or not gui.Enabled then
				return
			end
			local bron = d.slot == "Weapon"
			local pola = {
				{ ikona = Menu.Icons.MenuIkonaSprzedaj, napis = "SELL", podpis = "SOON", kat = bron and 150 or 90, onClick = function(gdzie)
					Menu.napis(gdzie, "SELLING ARRIVES WITH THE FORGE", Color3.fromRGB(255, 200, 110))
				end },
			}
			if bron then
				table.insert(pola, { ikona = Menu.Icons.MenuIkonaEnchant, napis = "ENCHANT", kat = 30, skalaIkony = 1.25, onClick = function()
					hudPressed:Fire("Enchanter")
				end })
			end
			table.insert(pola, { ikona = Menu.Icons.KuzniaX, napis = "CANCEL", kat = 270 })
			-- skala 0.65 (było 0.8 — Paweł 1.12: „zmniejsz trochę menu kołowe sprzedaży”)
			Menu.otworz({ przy = s, pierscien = Menu.Icons.MenuPierscienPrzedmiot, srodek = d.icon, skala = 0.65, pola = pola })
		end)
	end
end)
