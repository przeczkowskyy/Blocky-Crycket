--[[
	EquipmentPanelClient — okno ekwipunku (Character + Backpack).
	GUI: src/gui/EquipmentPanel.model.json (StarterGui.EquipmentPanel, Enabled = false),
	generowane przez tools/eq_candy_build_gui.py — okno w stylu Candy Sky (makieta 02, D-255; od 9.12.2026).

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

local QUICK = TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local HOVER_SCALE, PRESS_SCALE = 1.08, 1.0 -- wciśnięcie nie zmniejsza poniżej 1 (nic spod przycisku nie wychodzi)

local player = Players.LocalPlayer
local gui = player:WaitForChild("PlayerGui"):WaitForChild("EquipmentPanel")
local panel = gui:WaitForChild("Panel")
local backdrop = gui:WaitForChild("Backdrop")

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

------------------------------------------------ okno Candy Sky (9.12.2026; makieta 02, decyzje D-254, D-255, D-257)
-- Okno jest zbudowane w pikselach projektu (tools/eq_candy_build_gui.py) i zmniejszane do ekranu jednym UIScale
-- (Shared.CandyOkno) — obrysy, rogi i cienkie ramki rzadkości chudną razem z nim. Broń i tarcza mają własne sloty
-- w modelu, pasek poziomu też, więc nie ma już nakładek klas ani paska rysowanego w kodzie. Mikstur w oknie nie ma.
local CandyOkno = require(RS:WaitForChild("Shared"):WaitForChild("CandyOkno")) :: any
local Liczby = require(RS:WaitForChild("Shared"):WaitForChild("Liczby")) :: any
-- Karol 17.12 (zadanie: napisy w EQ na telefonie, pytanie 246 a): na telefonie panel wypełnia ekran własnym rozmiarem
-- 1620 × 872 (Galaxy A06: skala 0,37 zamiast 0,31) — na komputerze bez zmian
CandyOkno.dopasuj(panel, true)

local fill = panel.Character:WaitForChild("LevelBar"):WaitForChild("Fill") :: Frame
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

------------------------------------------------ zakładki boczne plecaka (makieta 02)
-- Karol 2.01.2027 (zadanie: uwagi z gry, „Kolory zakładek”): wybrana żółta, pozostałe niebieskie, jak w każdym innym
-- oknie. Wcześniej kolory były stałe (broń żółta, biżuteria różowa…), więc broń zawsze wyglądała na wybraną.
-- Aktywna leży na ramie okna i dochodzi do karty plecaka (ZIndex 2), pozostałe chowają się pod ramę (ZIndex 0) —
-- tło okna ma ZIndex 1. Grafiki { żółta, niebieska }: CandyKit.ZakladkiPlecaka (tools/eq_zakladki_kolory.py).
local OBRAZY_TAB = (require(RS:WaitForChild("Shared"):WaitForChild("CandyKit")) :: any).ZakladkiPlecaka or {}
local KROPKA_ON, KROPKA_OFF = Color3.fromRGB(255, 210, 62), Color3.fromRGB(111, 174, 221)
local KROPKA_ON_OBRYS, KROPKA_OFF_OBRYS = Color3.fromRGB(168, 130, 30), Color3.fromRGB(78, 134, 184)
local TAB_NAZWY = { "TabWeapons", "TabArmor", "TabJewelry", "TabOthers" }
local TAB_IN = TweenInfo.new(0.18, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
local function tabButton(btn: ImageButton, onClick: () -> ()): (boolean) -> ()
	local sc = btn:FindFirstChildWhichIsA("UIScale")
	local active, hovering = false, false
	local obrazy = OBRAZY_TAB[btn.Name]
	local function apply()
		btn.ZIndex = if active then 2 else 0
		if obrazy then
			btn.Image = if active then obrazy[1] else obrazy[2]
		end
		if sc then
			TS:Create(sc, TAB_IN, { Scale = if hovering and not active then 1.06 else 1 }):Play()
		end
	end
	if useHover then
		btn.MouseEnter:Connect(function()
			hovering = true
			apply()
		end)
		btn.MouseLeave:Connect(function()
			hovering = false
			apply()
		end)
	end
	btn.Activated:Connect(function()
		onClick()
		if sc then
			sc.Scale = 1.1
			TS:Create(sc, TAB_IN, { Scale = 1 }):Play()
		end
	end)
	return function(on: boolean)
		active = on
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

------------------------------------------------ zakładki plecaka
do
	local setters = {}
	local function activate(nazwa: string)
		for n, ustaw in pairs(setters) do
			ustaw(n == nazwa)
		end
	end
	for _, nazwa in ipairs(TAB_NAZWY) do
		local t = panel:FindFirstChild(nazwa)
		if t and t:IsA("ImageButton") then
			setters[nazwa] = tabButton(t, function()
				activate(nazwa)
				action:Fire("Tab", nazwa)
			end)
		end
	end
	activate("TabWeapons")
end

------------------------------------------------ statystyki
-- agent Pawła, 14.12 (playtest #14a): bazowy kolor liczb z okna (EquipmentPanel StatValue) i ten sam kolor przy premii
-- (prawie każda statystyka ma premię z rasy albo sprzętu, więc osobny kolor zalałby całą kartę). Paweł 14.12: „statystyki
-- może zróbmy na biało z czarną obwódką” — biel (obwódka 16, 14, 20 z okna)
local KOLOR_PREMII = Color3.new(1, 1, 1)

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
		local valueLbl, subLbl = card.StatValue, card:FindFirstChild("StatSub")
		local bazowyKolor: Color3? = nil
		local function refresh(animate)
			local v = player:GetAttribute(stat)
			if typeof(v) ~= "number" then
				return
			end
			-- premia z drzewka: płaskie punkty STP_<stat> (Paweł 10.12, pytanie 211 wariant b — src/server/SkillTree.server.luau);
			-- karta pokazuje statystykę już z premią, tak jak liczy ją walka; wartość z premią jest błękitna
			local punkty = player:GetAttribute("STP_" .. stat)
			local procent = if typeof(punkty) == "number" then punkty else 0
			if procent > 0 then
				v += procent
			end
			if bazowyKolor == nil then
				bazowyKolor = valueLbl.TextColor3
			end
			local baza = player:GetAttribute(stat) :: number
			local zWalki = podglad and podglad.statystyki and podglad.statystyki[stat]
			if type(zWalki) == "number" then
				-- wartość z walki; błękit = podniesiona premią (drzewko, pet, przedmiot)
				valueLbl.TextColor3 = if zWalki > baza then KOLOR_PREMII else bazowyKolor
				valueLbl.Text = Liczby.skrot(zWalki)
				if subLbl then
					subLbl.Text = if PODPISY[stat] then PODPISY[stat](podglad) else subLbl.Text
				end
			else
				valueLbl.TextColor3 = if procent > 0 then KOLOR_PREMII else bazowyKolor
				valueLbl.Text = Liczby.skrot(v)
				if subLbl and DERIVED[stat] then
					subLbl.Text = DERIVED[stat](v)
				end
			end
			if animate then
				pop(valueLbl, 1.4)
				if subLbl then
					pop(subLbl, 1.15)
				end
			end
		end
		for _, a in ipairs({ stat, "STP_" .. stat }) do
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
-- biżuteria z sakiew maga (Paweł 12.12): egzemplarze z serwera biżuterii w zakładce JEWELRY i w slotach Amulet / Ring / Trinket
task.spawn(function()
	local ok, BizEq = pcall(function()
		return require(script.Parent:WaitForChild("BizuteriaEkwipunek", 10)) :: any
	end)
	if ok and type(BizEq) == "table" then
		BizEq.start(Stan)
	end
end)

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
			-- PodpowiedzPrzedmiotu.staty: liczby w walce (sprzęt × mnożnik D-272), jak liczy serwer
			local st = if okP and PodpowiedzS.staty then PodpowiedzS.staty(id) elseif d and d.staty then d.staty else nil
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
			-- Karol 19.12 (zadanie: regresja, próba S04): podgląd tylko przy otwartym oknie. Zapytanie idzie przez
			-- StanGracza/Sygnaly/Bohater, które wypłaca łup poprzedniej walki — wołane w tle (zmiana atrybutu, synchronizacja
			-- kuźni) wypłacało łup jeszcze w trakcie walki. Po otwarciu okna pobierz(0) i tak przychodzi.
			if not gui.Enabled then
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
-- D-255 (8.12): zakładki boczne broń / pancerz / naszyjnik / torba, strony po 18 slotów; SKILLS zostaje tu tymczasowo,
-- dopóki listy umiejętności nie przejmie okno z przycisku SKILLS w HUD
local BAG_TABS = { TabWeapons = "Weapons", TabArmor = "Armor", TabJewelry = "Jewelry", TabOthers = "Others" }

local equipFolder, bagFolder = panel.Character.EquipSlots, panel.BackpackGrid
local equip = Stan.equip -- nazwa slotu ("Slot_Trinket") -> id przedmiotu
local bag = Stan.bag -- kategoria -> [numer slotu 1–25] -> id
local bagTab = "Weapons" -- aktywna zakładka plecaka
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

local sprzedaz: any = nil -- MULTI SELL (SprzedazEQ, D-277): tworzony przy liczniku Rybek niżej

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
	if sprzedaz then
		sprzedaz.rysujSlot(slot, id) -- czerwony X zaznaczonych do sprzedaży
	end
end
local function renderAll()
	for _, s in ipairs(allSlots) do
		render(s)
	end
end

-- agent Pawła, 14.12 (playtest #36: „mag i zwiadowca nie mają mieć slota tarczy w EQ”): tarcze ma tylko Wojownik —
-- u innych klas slot drugiej ręki znika, a slot broni staje na środku pod portretem
do
	local tarcza = equipFolder:FindFirstChild("Slot_OffHand") :: GuiObject?
	local bron = equipFolder:FindFirstChild("Slot_Weapon") :: GuiObject?
	local portret = panel.Character:FindFirstChild("Portrait") :: GuiObject?
	if tarcza and bron then
		local pozBroni = bron.Position
		local function odswiezSlotTarczy()
			local klasa = player:GetAttribute("Class")
			local zTarcza = klasa == nil or klasa == "Warrior"
			tarcza.Visible = zTarcza
			if zTarcza or not portret then
				bron.Position = pozBroni
			else
				local srodek = portret.Position.X.Scale + portret.Size.X.Scale / 2
				bron.Position = UDim2.new(srodek - bron.Size.X.Scale / 2, 0, pozBroni.Y.Scale, pozBroni.Y.Offset)
			end
		end
		odswiezSlotTarczy()
		player:GetAttributeChangedSignal("Class"):Connect(odswiezSlotTarczy)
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
	local tab = panel:FindFirstChild("Tab" .. category)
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

-- Paweł 22.12.2026: „podczas holdowania itemu powinno się podświetlać miejsce, gdzie mogę umieścić ten item”.
-- Przedmiot z plecaka: sloty, do których pasuje; założony: cały plecak (zdjęcie) — rysuje moduł CelPrzeciagania
local Cel = require(script.Parent:WaitForChild("CelPrzeciagania")) :: any
-- w czasie przeciągania karta przedmiotu znika: na telefonie zasłaniała podświetlony slot
local function bezKarty()
	(require(script.Parent:WaitForChild("PodpowiedzPrzedmiotu")) :: any).schowaj()
end
local function celePrzedmiotu(from)
	local id, w = get(from), {}
	if not id then
		return w
	end
	if not isBag(from) then
		-- jedna ramka wokół slotów plecaka (sam BackpackGrid ma rozmiar całego panelu)
		local sloty = {}
		for _, s in ipairs(bagFolder:GetChildren()) do
			if s:IsA("GuiButton") then
				table.insert(sloty, s)
			end
		end
		return { sloty }
	end
	for _, s in ipairs(equipFolder:GetChildren()) do
		if s:IsA("GuiButton") and s.Visible and fitsEquip(s, id) then
			table.insert(w, s)
		end
	end
	return w
end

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
	-- Karol 22.12 (zadanie: karta przedmiotu na telefonie): stuknięcie w przypiętą kartę tylko ją zamyka
	if (require(script.Parent:WaitForChild("PodpowiedzPrzedmiotu")) :: any).naKarcie(pos) then
		return
	end
	local s = slotAt(pos)
	-- tryb MULTI SELL: klik zaznacza / odznacza przedmiot, bez przeciągania i dwukliku
	if sprzedaz and sprzedaz.aktywny() then
		if s then
			sprzedaz.klik(s)
		end
		return
	end
	if s and get(s) then
		drag = { from = s, start = pos }
		Cel.nad(pos)
		Cel.przytrzymanie(gui, function()
			return celePrzedmiotu(s)
		end)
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
				local kopia = c:Clone()
				if kopia:IsA("ImageLabel") and kopia.ScaleType == Enum.ScaleType.Slice then
					-- Karol 17.12 (zadanie: napisy w EQ na telefonie, pytanie 246 a): skala panelu, bo na telefonie jest większa od CandyOkno.skala()
					local skalaPanelu = panel:FindFirstChild("UIScale")
					kopia.SliceScale *= if skalaPanelu and skalaPanelu:IsA("UIScale") then skalaPanelu.Scale else CandyOkno.skala()
				end
				kopia.Parent = g
			end
		end
		local skala = Instance.new("UIScale")
		skala.Parent = g
		g.Parent = gui
		TS:Create(skala, TweenInfo.new(0.12, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1.12 }):Play()
		drag.ghost = g
		drag.skala = skala
		Cel.pokaz(gui, celePrzedmiotu(from), bezKarty)
		from.Icon.ImageTransparency = 0.6
		local ramka = from:FindFirstChild("RamkaRzadkosci")
		if ramka and ramka:IsA("ImageLabel") then
			ramka.ImageTransparency = 0.6
		end
	end
	Cel.nad(pos)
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
	Cel.schowaj()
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
	levelLbl.Text = tostring(player:GetAttribute("Level") or 1)
end
player:GetAttributeChangedSignal("Level"):Connect(refreshLevel)

------------------------------------------------ portret rasy: popiersie kota na tle nieba (te same obrazy co w HUD)
do
	local glowa = panel.Character:WaitForChild("Portrait"):WaitForChild("Head") :: ImageLabel
	local okR, Portrety = pcall(function()
		return require(RS:WaitForChild("Shared"):WaitForChild("RacePortraits")) :: any
	end)
	local function refreshPortrait()
		local g = if okR and type(Portrety) == "table" then Portrety.Glowa else nil
		local rasa = player:GetAttribute("Race")
		glowa.Image = if type(g) == "table" then (g[rasa] or g.Human or "") else ""
	end
	refreshPortrait()
	player:GetAttributeChangedSignal("Race"):Connect(refreshPortrait)
end
refreshLevel()

------------------------------------------------ układ na telefon
-- Karol 17.12 (zadanie: napisy w EQ na telefonie co najmniej ok. 11 px, pytanie 246 a): kafle kart statystyk są
-- narysowane w tle okna, więc karty zostają na miejscu; plakietka poziomu jest o 30% większa wokół swojego środka.
-- Karol 18.12 (zadanie: EQ na telefonie): panel ma na Galaxy A06 skalę ok. 0,37 (CandyOkno.dopasuj „ciasno”), więc
-- napisy ≥ 31 px projektu (≥ 11 px ekranu) o stałym rozmiarze — TextScaled w wąskich polach ścinał skróty STR/LUCK/ARM
-- do 8–9 px. W karcie mniejsza ikona, szersze pola skrótu (LUCK) i liczby; licznik Rybek i jego „+” większe (≥ 32 px),
-- strzałka „poprzednia strona” i kropki o 32/26 px w prawo, żeby zrobić miejsce na większy MULTI SELL (SprzedazEQ).
-- Ustawiane przy każdym otwarciu; na komputerze wszystko wraca do wartości z modelu (OknoTelefon.przywroc).
local OknoTelefon = require(script.Parent:WaitForChild("OknoTelefon")) :: any -- Karol 18.12 (zadanie: EQ na telefonie)
local T = OknoTelefon.nowy()
local licznikRybek: GuiObject? = nil -- ustawiany niżej, przy tworzeniu licznika
local function ukladTelefonu()
	T:przywroc()
	if not CandyOkno.telefon() then
		return
	end
	T.aktywny = true
	for _, card in ipairs(panel.Stats:GetChildren()) do
		-- Karol 18.12 (zgłoszenie z testu na telefonie: „ucina tekst przy statach i duże są te cyfry”): mniejsza ikona,
		-- szersze pole skrótu (CON / DEX / LUCK / ARM w całości), cyfry 30 px projektu zamiast 34; było: ikona 0.165,
		-- skrót 0.195–0.62 (32 px), liczba 0.625–0.99 (34 px)
		T:ustaw(card:FindFirstChild("Icon"), { Position = UDim2.fromScale(0.02, 0.22), Size = UDim2.fromScale(0.145, 0.56) })
		local nazwa = card:FindFirstChild("StatName")
		if nazwa and nazwa:IsA("TextLabel") then
			T:napis(nazwa, 31, 26, { Position = UDim2.fromScale(0.175, 0.08), Size = UDim2.fromScale(0.475, 0.84) })
		end
		local wartosc = card:FindFirstChild("StatValue")
		if wartosc and wartosc:IsA("TextLabel") then
			T:napis(wartosc, 30, 26, { Position = UDim2.fromScale(0.655, 0.12), Size = UDim2.fromScale(0.335, 0.76) })
		end
	end
	local plakietka = panel.Character:FindFirstChild("LevelBadge")
	if plakietka and plakietka:IsA("GuiObject") then
		local s = plakietka.Size
		local d = UDim2.new(s.X.Scale * 0.3, 0, s.Y.Scale * 0.3, 0)
		T:ustaw(plakietka, { Size = s + d, Position = plakietka.Position - UDim2.new(d.X.Scale / 2, 0, d.Y.Scale / 2, 0) })
		T:ustaw(levelLbl:FindFirstChildOfClass("UITextSizeConstraint"), { MaxTextSize = 34 })
	end
	local rybki = licznikRybek
	if rybki then
		T:ustaw(rybki, { Position = UDim2.fromOffset(1276, 104), Size = UDim2.fromOffset(300, 88) })
		T:napis(rybki:FindFirstChild("Liczba"), 36, 31)
		T:ustaw(rybki:FindFirstChild("Plus"), { Size = UDim2.fromOffset(90, 96) })
	end
	local strony = panel:FindFirstChild("Pages")
	if strony then
		local wstecz = strony:FindFirstChild("PrevPage")
		if wstecz and wstecz:IsA("GuiObject") then
			T:ustaw(wstecz, { Position = wstecz.Position + UDim2.fromScale(0.02, 0) })
		end
		local kropki = strony:FindFirstChild("Dots")
		if kropki and kropki:IsA("GuiObject") then
			T:ustaw(kropki, { Position = kropki.Position + UDim2.fromScale(0.016, 0) })
		end
	end
end

------------------------------------------------ otwieranie / zamykanie
local isOpen = false

local function open()
	if isOpen then
		return
	end
	isOpen = true
	ukladTelefonu() -- Karol 17.12 (zadanie: napisy w EQ na telefonie, pytanie 246 a)
	gui.Enabled = true
	backdrop.BackgroundTransparency = 0.45
	action:Fire("Opened")
end

local function close()
	if not isOpen then
		return
	end
	isOpen = false
	gui.Enabled = false
	action:Fire("Closed")
end

bounce(panel.CloseButton, close)
backdrop.Activated:Connect(close)

-- licznik Rybek przed X (Paweł 14.12.2026: „dodaj w prawym rogu tam przed X w oknach ile rybek ma gracz”) — ta sama
-- pigułka co w oknach Candy (CandyRama.licznikRybek); panel EQ 1620 × 872, X na (1489, 76) o boku 92 → licznik 250 × 73
-- z prawym brzegiem 14 px przed X. „+”: zamyka EQ i otwiera sklep.
do
	local CandyRama = require(script.Parent:WaitForChild("CandyRama")) :: any
	-- Paweł 14.12: „licznik rybek wychodzi poza okno” — środek niżej (rama okna zaczyna się ok. 50 px od góry panelu),
	-- trochę mniejszy, cały wewnątrz ramy i z lewej strony X
	local licznik = CandyRama.licznikRybek(panel, { Position = UDim2.fromOffset(1318, 102), Size = UDim2.fromOffset(220, math.round(220 * 120 / 409)) }, function()
		close()
		CandyRama.otworzSklep()
	end)
	licznikRybek = licznik -- Karol 18.12 (zadanie: EQ na telefonie): układ telefonu powiększa licznik i „+”
	-- MULTI SELL pod plecakiem (Paweł 15.12.2026, D-277): zaznaczanie czerwonym X, suma Rybek, SELL / CANCEL, Rybki lecą do licznika
	local ok, Modul = pcall(function()
		return require(script.Parent:WaitForChild("SprzedazEQ", 10)) :: any
	end)
	if ok and Modul then
		sprzedaz = Modul.nowy({ panel = panel, gui = gui, sloty = allSlots, get = get, isBag = isBag, licznik = licznik,
			pages = panel:FindFirstChild("Pages") })
	else
		warn("[EQ] SprzedazEQ:", Modul)
	end
end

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
	Strength = { "*Hit damage*: every point adds +0.75 to each weapon hit.", "Skills that strike use your hit, so they grow too." },
	Constitution = { "*Max health*: every point adds +11.5 HP.", "Your class multiplies it (warriors get the most)." },
	Intelligence = { "*Magic resistance*: every point blocks 1 magic damage per hit.", "*Skill power*: your skills hit harder, up to +180%." },
	Dexterity = { "*Dodge chance*: grows toward your class limit (60% at most).", "*Critical hits* deal more damage." },
	Luck = { "*Critical hit chance*: from 5% up to 65% (75% at most)." },
	Armor = { "*Physical defense*: every point blocks 1.4 physical damage per hit.", "Defense never stops more than 75% of a hit." },
}
local function proc(x: number?): string
	return string.format("%d%%", math.floor((x or 0) * 100 + 0.5))
end
local LICZBA_Z_WALKI: { [string]: (any) -> { string }? } = {
	Strength = function(p)
		if not p.ciosOd then return nil end
		return { "Your *hit*: " .. Liczby.skrot(p.ciosOd) .. "-" .. Liczby.skrot(p.ciosDo) .. " damage (before enemy defense)." }
	end,
	Constitution = function(p)
		if not p.zycie then return nil end
		return { "Your *health* in battle: " .. Liczby.skrot(math.floor(p.zycie + 0.5)) .. " HP." }
	end,
	Intelligence = function(p)
		if not p.odpornosc then return nil end
		local l = { "You block " .. Liczby.skrot(math.floor(p.odpornosc + 0.5)) .. " *magic damage* per hit." }
		if type(p.moc) == "number" and p.moc > 1 then
			table.insert(l, "Your *skills* hit " .. proc(p.moc - 1) .. " harder.")
		end
		return l
	end,
	Dexterity = function(p)
		if not p.unik then return nil end
		return { "Your *dodge chance*: " .. proc(p.unik) .. "." }
	end,
	Luck = function(p)
		if not p.krytyk then return nil end
		local l = { "Your *critical hit chance*: " .. proc(p.krytyk) .. "." }
		if type(p.mnoznikKrytyka) == "number" then
			local x = string.format("%.2f", p.mnoznikKrytyka)
			x = (string.gsub(x, "0+$", ""))
			x = (string.gsub(x, "%.$", ""))
			table.insert(l, "A *critical hit* deals x" .. x .. " damage.")
		end
		return l
	end,
	Armor = function(p)
		if not p.pancerz then return nil end
		local l = { "You block " .. Liczby.skrot(math.floor(p.pancerz + 0.5)) .. " *physical damage* per hit." }
		if type(p.blok) == "number" and p.blok > 0 then
			table.insert(l, "Your *chance to block* a hit: " .. proc(p.blok) .. ".")
		end
		return l
	end,
}
-- D-320 (Karol 22.12.2026): heksy walki z drzewka mają w oknie postaci własne wiersze „Skill tree: …” — liczby z
-- atrybutów ST_<stat> serwera drzewka (SkillTreeData.FIGHT); wartości z walki wyżej już je zawierają
local Z_DRZEWKA: { [string]: { { string } } } = {
	-- Damage, ManaGain, PoisonPower, PoisonStacks, BurnCrit: heksy ścieżek klas (Karol 22.12, tylko z aktywnej ścieżki)
	Strength = { { "Damage", "+%s%% damage from every hit and skill" }, { "BasicHits", "+%s%% basic hit damage" }, { "EnemyArmor", "enemy Armor -%s%%" } },
	Constitution = { { "MaxHp", "+%s%% max HP" }, { "NineLives", "heals %s%% HP once, below 35%% HP" } },
	Intelligence = { { "SpellPower", "+%s%% skill damage" }, { "StartMana", "+%s mana at the start of a fight" },
		{ "ManaCost", "skills cost %s%% less mana" }, { "ManaGain", "+%s%% mana from every hit" },
		{ "PoisonPower", "+%s%% poison damage" }, { "PoisonStacks", "poison stacks %s more times" } },
	Dexterity = { { "Dodge", "+%s%% dodge chance" }, { "CritDamage", "+%s%% crit damage" } },
	Luck = { { "CritChance", "+%s%% crit chance" }, { "BurnCrit", "%s%% of your crits set the enemy on fire" } },
	Armor = { { "ArmorBonus", "+%s%% Armor" }, { "BlockChance", "+%s%% block chance" } },
}
local function zDrzewka(stat: string): { string }
	local w = {}
	for _, para in ipairs(Z_DRZEWKA[stat] or {}) do
		local v = player:GetAttribute("ST_" .. para[1])
		if type(v) == "number" and v > 0 then
			local s = string.format("%.1f", v)
			table.insert(w, "Skill tree: " .. string.format(para[2], (string.gsub(s, "%.0$", ""))) .. ".")
		end
	end
	local punkty = player:GetAttribute("STP_" .. stat) -- ALL STATS: punkty statystyki
	if type(punkty) == "number" and punkty > 0 then
		table.insert(w, "Skill tree: +" .. Liczby.skrot(punkty) .. " " .. string.upper(stat) .. ".")
	end
	return w
end
-- Paweł 22.12 (uwaga Karola: „ważne info w opisach, typu szansa na dodge, DMG, magic resist, powinny być wyjątkowo
-- pogrubione i wyróżnione”): *nazwa* w tekstach wyżej = grubiej i na niebiesko; liczby gracza (wiersze z walki
-- i z drzewka) = grubiej, większe i na pomarańczowo. Karta składa to jako RichText (info.rich)
local function wyroznij(linia: string, liczby: boolean): string
	if liczby then
		linia = string.gsub(linia, "[%+%-x]?%d[%d%.%-KMBT]*%%?", function(l)
			local kropka = string.match(l, "%.$") or "" -- kropka kończąca zdanie zostaje poza wyróżnieniem
			return '<font weight="heavy" size="20" color="#C2410C">' .. string.sub(l, 1, #l - #kropka) .. "</font>" .. kropka
		end)
	end
	return (string.gsub(linia, "%*(.-)%*", '<font weight="heavy" color="#1D4ED8">%1</font>'))
end
for _, card in ipairs(panel.Stats:GetChildren()) do
	local stat = card.Name:match("^Card_(.+)$")
	if stat and OPIS_STATYSTYK[stat] and card:IsA("GuiObject") then
		Podpowiedz.podepnijUmiejetnosc(card, function()
			-- Paweł, playtest #14b i #19: najpierw prawdziwa liczba z walki (podgląd bohatera z serwera — ten sam silnik,
			-- te same premie przedmiotów, drzewka i petów), potem co daje punkt statystyki
			local linie = {}
			local w = podglad
			if w and w.ok ~= false then
				local tekst = LICZBA_Z_WALKI[stat] and LICZBA_Z_WALKI[stat](w)
				if tekst then
					for _, l in ipairs(tekst) do
						table.insert(linie, wyroznij(l, true))
					end
				end
			end
			for _, l in ipairs(zDrzewka(stat)) do
				table.insert(linie, wyroznij(l, true))
			end
			for _, l in ipairs(OPIS_STATYSTYK[stat]) do
				table.insert(linie, wyroznij(l, false))
			end
			-- unik, krytyk i moc umiejętności rosną z malejącym przyrostem (punkty / (punkty + połowa drogi))
			if stat == "Dexterity" or stat == "Luck" or stat == "Intelligence" then
				table.insert(linie, "Each point gives a bit less the closer you get to the limit.")
			end
			return {
				nazwa = string.upper(stat),
				rodzaj = "STAT",
				opis = linie,
				rich = true,
				stopka = "Items, pets and the skill tree add to it",
			}
		end)
	end
end
for _, s in ipairs(allSlots) do
	Podpowiedz.podepnij(s, function()
		-- bezPrzypiecia: na telefonie karta nie zostaje po stuknięciu, gdy zaznacza się do sprzedaży (22.12)
		return get(s), { zalozony = not isBag(s), bezPrzypiecia = sprzedaz ~= nil and sprzedaz.aktywny() }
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
	if strip and strip:IsA("GuiObject") then
		strip.Visible = bagTab == "Skills"
	end
	local kropki = pages:FindFirstChild("Dots")
	if kropki then
		for i = 1, 5 do
			local k = kropki:FindFirstChild("Dot" .. i)
			if k and k:IsA("GuiObject") then
				k.Visible = i <= Stan.STRONY
				local on = i == strona + 1
				k.BackgroundColor3 = if on then KROPKA_ON else KROPKA_OFF
				local obrys = k:FindFirstChildWhichIsA("UIStroke")
				if obrys then
					obrys.Color = if on then KROPKA_ON_OBRYS else KROPKA_OFF_OBRYS
				end
			end
		end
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
-- otwarte sloty pasa, na które można położyć trzymaną umiejętność (22.12, jak celePrzedmiotu)
local function celeUmiejetnosci(zPasa: number?): { GuiObject }
	local w: { GuiObject } = {}
	for i = 1, math.min(3, if stanSkilli then stanSkilli.slotow or 0 else 0) do
		local s = strip and strip:FindFirstChild("SkillSlot" .. i) :: GuiObject?
		if s and i ~= zPasa then
			table.insert(w, s)
		end
	end
	return w
end
local function trzymaUmiejetnosc(id: string, zPasa: number?, pos: Vector2)
	skillDrag = { id = id, zPasa = zPasa, start = pos }
	Cel.nad(pos)
	Cel.przytrzymanie(gui, function()
		return celeUmiejetnosci(zPasa)
	end)
end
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
	if Podpowiedz.naKarcie(pos) then -- jak wyżej (22.12)
		return
	end
	local naPasie = slotPasaPod(pos)
	if naPasie then
		local id = stanSkilli.wybrane[naPasie]
		if id and id ~= "" then
			trzymaUmiejetnosc(id, naPasie, pos)
		end
		return
	end
	local s = slotAt(pos)
	if s and isBag(s) then
		local u = umiejetnoscWBagu(s)
		if u then
			trzymaUmiejetnosc(u.id, nil, pos)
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
		Cel.pokaz(gui, celeUmiejetnosci(skillDrag.zPasa), bezKarty)
		Podpowiedz.schowaj()
	end
	Cel.nad(pos)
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
	Cel.schowaj()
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
-- Prawy przycisk myszy na przedmiocie w plecaku albo w slocie: menu kołowe SELL / CANCEL — bez ENCHANT (D-255:
-- zaklęcia ulepsza się u maga w świecie). SELL sprzedaje tę jedną sztukę za Rybki przez serwer kuźni albo biżuterii
-- (D-277, podpis = cena); Epic i wyżej przechodzi w MULTI SELL z CONFIRM. Od 16.12 (Karol, D-292) także przedmioty kowala
-- (sklep SklepProba „sprzedaj”, ¼ ceny) i składniki (cały stos przez kuźnię) — SprzedazEQ.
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
			local c = if sprzedaz then sprzedaz.cena(id) else nil
			local pola = {
				{ ikona = Menu.Candy.Rybka, napis = "SELL", podpis = if c then "+" .. Liczby.skrot(c) else "NO", kat = 90, onClick = function(gdzie)
					local blad = if sprzedaz then sprzedaz.sprzedajJeden(s) else "SELLING IS CLOSED"
					if blad then
						Menu.napis(gdzie, blad, Color3.fromRGB(255, 200, 110))
					end
				end },
			}
			table.insert(pola, { ikona = Menu.Candy.Anuluj, napis = "CANCEL", kat = 270, skalaIkony = 0.62 })
			-- makieta 04 (D-255): błękitny pierścień Candy Sky, na ekranie 1080p ok. 21% wysokości (skala 0.6)
			Menu.otworz({ przy = s, styl = "candy", srodek = d.icon, skala = 0.6, pola = pola })
		end)
	end
end)

-- Karol 17.12 (D-300, odpowiedź na pytanie 249): podgląd slotów umiejętności w nagłówku plecaka usunięty — sloty
-- umiejętności są tylko w zakładce SKILLS drzewka (D-279), tytuł BACKPACK znów pełnej szerokości.
