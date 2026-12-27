--!strict
--[[
	Wykrzykniki — czerwone „!” na przyciskach HUD (Karol 16.12.2026, D-292: „Taki sam wykrzyknik powinien się znaleźć,
	jak jest jakiś quest zrobiony”; łączenie petów też ma mieć „!”).

	Jeden wspólny mechanizm: atrybut gracza Wykrzyknik_<Nazwa> = true pokazuje znaczek, false / brak go chowa.
	  Wykrzyknik_Questy — zakładka szuflady questów (HUD/QuestDrawer/Tab); ustawia src/client/OknoQuestowClient
	                      (jakieś zadanie wykonane, a nieodebrane przy tablicy w karczmie; Karol 20.12 (zadanie: kropki
	                      alertów / strzałki poradnika): także szuflada pusta, a na karcie GOALS jest cel do wzięcia)
	  Wykrzyknik_Pety   — przycisk Pets w lewej kolumnie HUD; ustawia src/server/OknoPetow.server.luau (da się połączyć peta)
	  Wykrzyknik_Skills — Karol 20.12 (zadanie: kropki alertów / strzałki poradnika): przycisk Skills w lewej kolumnie HUD;
	                      ustawia ten skrypt (niżej) — Diamentów starcza na węzeł, który serwer drzewka teraz by sprzedał
	  Wykrzyknik_Mistrz — Karol 26.12.2026 (zadanie: uwagi z telefonu, „gdy mistrz gier ma darmową rolkę to pokazuj
	                      wykrzyknik”): znak nad Mistrzem Gier w karczmie (niżej) i na szyldzie DICE (SzyldyMiastaClient)
	  Wykrzyknik_<inna> — przycisk HUD o tej nazwie w lewej kolumnie (np. Wykrzyknik_Shop → HUD/LeftColumn/ShopSlot/Shop)

	Atrybut może ustawić serwer albo klient. HUD bywa budowany od nowa (odrodzenie), więc stan jest odświeżany także
	co 2 s — znaczek wraca na nowy przycisk.
]]
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local player = Players.LocalPlayer
local playerGui = player:WaitForChild("PlayerGui")
local PREFIKS = "Wykrzyknik_"
local NAZWA_ZNAKU = "WykrzyknikZnak"

-- gdzie rysować: nazwa z atrybutu → przycisk w HUD
local function przycisk(nazwa: string): GuiObject?
	local hud = playerGui:FindFirstChild("HUD")
	if not hud then
		return nil
	end
	if nazwa == "Questy" then
		local szuflada = hud:FindFirstChild("QuestDrawer")
		local tab = szuflada and szuflada:FindFirstChild("Tab")
		return if tab and tab:IsA("GuiObject") then tab else nil
	end
	local cel = if nazwa == "Pety" then "Pets" else nazwa
	local kolumna = hud:FindFirstChild("LeftColumn")
	local b = kolumna and kolumna:FindFirstChild(cel, true)
	return if b and b:IsA("GuiButton") then b else nil
end

local pulsy: { [Frame]: UIScale } = {}

-- Paweł 22.12 (uwaga Karola: „Kropka za boxem”): zakładka questów wchodzi prawą stroną pod ramkę szuflady, więc jej znak
-- stoi w lewym górnym rogu; przyciski lewej kolumny — w prawym
local function zrobZnak(b: GuiObject, poLewej: boolean): Frame
	local f = Instance.new("Frame")
	f.Name = NAZWA_ZNAKU
	f.AnchorPoint = Vector2.new(0.5, 0.5)
	f.Position = UDim2.fromScale(if poLewej then 0.2 else 0.86, 0.14)
	f.Size = UDim2.fromScale(0.36, 0.36)
	f.SizeConstraint = Enum.SizeConstraint.RelativeYY
	f.BackgroundColor3 = Color3.fromRGB(232, 56, 64)
	f.ZIndex = b.ZIndex + 5
	local rog = Instance.new("UICorner")
	rog.CornerRadius = UDim.new(0.5, 0)
	rog.Parent = f
	local obrys = Instance.new("UIStroke")
	obrys.Color = Color3.new(1, 1, 1)
	obrys.Thickness = 2
	obrys.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	obrys.Parent = f
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency = 1
	t.AnchorPoint = Vector2.new(0.5, 0.5)
	t.Position = UDim2.fromScale(0.5, 0.52)
	t.Size = UDim2.fromScale(0.8, 0.8)
	t.Text = "!"
	t.TextScaled = true
	t.TextColor3 = Color3.new(1, 1, 1)
	t.FontFace = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
	t.ZIndex = f.ZIndex + 1
	t.Parent = f
	local skala = Instance.new("UIScale")
	skala.Parent = f
	pulsy[f] = skala
	f.Destroying:Connect(function()
		pulsy[f] = nil
	end)
	f.Parent = b
	return f
end

local function odswiez(nazwa: string)
	local b = przycisk(nazwa)
	if not b then
		return
	end
	local jest = player:GetAttribute(PREFIKS .. nazwa) == true
	local znak = b:FindFirstChild(NAZWA_ZNAKU) :: Frame?
	if jest and not znak then
		zrobZnak(b, nazwa == "Questy")
	elseif znak then
		znak.Visible = jest
	end
end

local function wszystkie()
	for atr in player:GetAttributes() do
		if string.sub(atr, 1, #PREFIKS) == PREFIKS then
			odswiez(string.sub(atr, #PREFIKS + 1))
		end
	end
end

player.AttributeChanged:Connect(function(atr: string)
	if string.sub(atr, 1, #PREFIKS) == PREFIKS then
		odswiez(string.sub(atr, #PREFIKS + 1))
	end
end)

-- Karol 20.12 (zadanie: kropki alertów / strzałki poradnika) — testerzy: „więcej kropek alertów, np. gdy gracz ma dużo
-- niewykorzystanych Diamentów → zakładka Skille”. Wykrzyknik_Skills = true, gdy Diamentów (atrybut Gems) starcza na
-- co najmniej jeden węzeł, który serwer drzewka (src/server/SkillTree.server.luau) teraz by sprzedał: węzeł widoczny
-- i nie „wkrótce”, dla klasy gracza, rodzic kupiony, poziom poniżej maksimum, warunek węzła spełniony (Strażnik albo
-- poziom). Korzenie zakładek pomijamy (serwer daje je za darmo). W trakcie poradnika (PoradnikTrwa) bez znaku — krok
-- „drzewko” sam prowadzi strzałką do Skills, a serwer sprzedaje wtedy tylko węzły tego kroku. Liczone tylko przy zmianie
-- atrybutów (Gems, SkillTree, Class, Level, PoradnikTrwa i atrybuty warunków węzłów), jedno przeliczenie na serię.
-- Dane drzewka tylko czytane (SkillTreeData.Nodes, cost, isAvailable, reqMet, forClass); błąd danych = bez znaku.
task.spawn(function()
	local RS = game:GetService("ReplicatedStorage")
	local HttpService = game:GetService("HttpService")
	local okD, Data = pcall(function(): any
		return require(RS:WaitForChild("Shared"):WaitForChild("SkillTreeData") :: ModuleScript) :: any
	end)
	if not okD or type(Data) ~= "table" or type(Data.Nodes) ~= "table" then
		return
	end
	local ATRYBUT = PREFIKS .. "Skills"
	local sledzone: { [string]: boolean } = { Gems = true, SkillTree = true, Class = true, Level = true, PoradnikTrwa = true }
	for _, node in Data.Nodes do
		local req = type(Data.requirement) == "function" and Data.requirement(node) or nil
		if type(req) == "table" and type(req.attr) == "string" then
			sledzone[req.attr] = true
		end
	end

	local function stacNaWezel(): boolean
		local gems = player:GetAttribute("Gems")
		if typeof(gems) ~= "number" or player:GetAttribute("PoradnikTrwa") == true then
			return false
		end
		local okJ, levels = pcall(HttpService.JSONDecode, HttpService, player:GetAttribute("SkillTree") or "{}")
		if not okJ or type(levels) ~= "table" then
			return false
		end
		local klasa = player:GetAttribute("Class")
		for id, node in Data.Nodes do
			if node.depth > 0 and not node.soon and not node.hidden and not (Data.HiddenTabs and Data.HiddenTabs[node.tab])
				and Data.forClass(node, klasa) then
				local lvl = if type(levels[id]) == "number" then levels[id] else 0
				if lvl < node.max and Data.isAvailable(node, levels) and Data.reqMet(node, player)
					and gems >= Data.cost(node, lvl + 1) then
					return true
				end
			end
		end
		return false
	end

	local czeka = false
	local function przelicz()
		czeka = false
		local ok, tak = pcall(stacNaWezel)
		local jest = ok and tak == true
		if player:GetAttribute(ATRYBUT) ~= jest then
			player:SetAttribute(ATRYBUT, jest)
		end
	end
	player.AttributeChanged:Connect(function(atr: string)
		if sledzone[atr] and not czeka then
			czeka = true
			task.defer(przelicz)
		end
	end)
	przelicz()
end)

-- Karol 26.12.2026 (zadanie: uwagi z telefonu): Mistrz Gier ma dla gracza darmowy rzut. Stan z atrybutów, które serwer
-- (MistrzGier, MistrzGierZapis) i tak trzyma na graczu: MistrzDarmowy = czas następnego darmowego rzutu (brak = od razu),
-- MistrzGotowy = zapis licznika wczytany. W trakcie poradnika bez znaku — prowadzi strzałka poradnika.
local function darmowyRzut(): boolean
	if player:GetAttribute("PoradnikTrwa") == true or player:GetAttribute("Class") == nil then
		return false
	end
	if player:GetAttribute("StanGraczaWczytany") ~= nil and player:GetAttribute("MistrzGotowy") ~= true then
		return false
	end
	local kiedy = player:GetAttribute("MistrzDarmowy")
	return (if type(kiedy) == "number" then kiedy else 0) <= workspace:GetServerTimeNow()
end
-- Karol 27.12.2026 („dawaj alert jak mamy otwarte”): gdy podczas gry mija czas do rzutu, u góry ekranu pojawia się
-- komunikat z kostką. Czeka na HUD (koniec walki, scenki, okna planszy); gdy gracz w tym czasie rzucił — bez komunikatu.
-- Rzut gotowy już przy wejściu do gry pokazuje tylko „!” (nad mistrzem i na szyldzie DICE).
task.spawn(function()
	local czekal, doPokazania = false, false
	while true do
		local jest = darmowyRzut()
		if player:GetAttribute("Wykrzyknik_Mistrz") ~= jest then
			player:SetAttribute("Wykrzyknik_Mistrz", jest)
		end
		local kiedy = player:GetAttribute("MistrzDarmowy")
		if not jest then
			doPokazania = false
			czekal = type(kiedy) == "number" and kiedy > workspace:GetServerTimeNow()
		elseif czekal then
			czekal, doPokazania = false, true
		end
		local hud = playerGui:FindFirstChild("HUD")
		if doPokazania and hud and hud:IsA("ScreenGui") and hud.Enabled then
			doPokazania = false
			task.spawn(function() -- osobno: błąd komunikatu nie może zatrzymać „!”
				local Kom = require(script.Parent:WaitForChild("CandyKomunikaty")) :: any
				local Kit = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("CandyKit")) :: any
				Kom.pokaz("FREE ROLL IS READY!", { rodzaj = "nagroda", ikona = Kit.Male.Kostka[1], klucz = "darmowy_rzut", czas = 5 })
			end)
		end
		task.wait(1)
	end
end)
task.spawn(function()
	local gra = workspace:WaitForChild("MiasteczkoBazarGra", 120)
	local punkty = gra and gra:WaitForChild("Punkty", 30)
	if not punkty then
		return
	end
	-- Karol 26.12.2026 (zadanie: poprawki przed premierą): punkt E jest strumieniowany, więc czekamy bez limitu
	local e = punkty:WaitForChild("E mistrz_gier", 30)
	while not e do
		e = punkty:WaitForChild("E mistrz_gier", 30)
	end
	-- ten sam znak co nad karczmarzem (OknoQuestowClient); podczas gry w kości kamerą steruje skrypt — wtedy schowany
	-- bez AlwaysOnTop (z nim znaku nie było widać); PRZOD studów bliżej ulicy, bo przed postacią wisi lampa
	local GORA, PRZOD = 6.2, 5
	local bb = Instance.new("BillboardGui")
	bb.Name = "WykrzyknikMistrza"
	bb.Size = UDim2.fromScale(2.4, 2.4)
	bb.LightInfluence = 0
	bb.MaxDistance = 160
	bb.AlwaysOnTop = false
	bb.ResetOnSpawn = false
	bb.Enabled = false
	bb.Adornee = e :: BasePart
	punkty.ChildAdded:Connect(function(c) -- po powrocie z dalekiej krainy punkt jest nową częścią
		if c.Name == "E mistrz_gier" and c:IsA("BasePart") then
			bb.Adornee = c
		end
	end)
	bb.StudsOffsetWorldSpace = Vector3.new(0, GORA, PRZOD)
	local kolo = Instance.new("Frame")
	kolo.Size = UDim2.fromScale(1, 1)
	kolo.BackgroundColor3 = Color3.fromRGB(232, 56, 64)
	local rog = Instance.new("UICorner")
	rog.CornerRadius = UDim.new(0.5, 0)
	rog.Parent = kolo
	local obrys = Instance.new("UIStroke")
	obrys.Color, obrys.Thickness = Color3.new(1, 1, 1), 4
	obrys.Parent = kolo
	local znak = Instance.new("TextLabel")
	znak.BackgroundTransparency = 1
	znak.Size = UDim2.fromScale(1, 1)
	znak.Text, znak.TextScaled, znak.TextColor3 = "!", true, Color3.new(1, 1, 1)
	znak.FontFace = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
	znak.Parent = kolo
	kolo.Parent = bb
	bb.Parent = playerGui
	local t = 0
	while bb.Parent do
		t += task.wait(0.05)
		local kam = workspace.CurrentCamera
		bb.Enabled = player:GetAttribute("Wykrzyknik_Mistrz") == true and kam ~= nil
			and kam.CameraType ~= Enum.CameraType.Scriptable
		if bb.Enabled then
			bb.StudsOffsetWorldSpace = Vector3.new(0, GORA + math.abs(math.sin(t * 3)) * 0.5, PRZOD)
		end
	end
end)

-- lekkie pulsowanie widocznych znaków
local t0 = os.clock()
RunService.RenderStepped:Connect(function()
	local s = 1 + 0.12 * math.abs(math.sin((os.clock() - t0) * 3.2))
	for f, skala in pulsy do
		if f.Visible then
			skala.Scale = s
		end
	end
end)

task.spawn(function()
	while true do
		wszystkie()
		task.wait(2)
	end
end)
