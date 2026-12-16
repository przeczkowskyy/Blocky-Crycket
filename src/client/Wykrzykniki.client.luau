--!strict
--[[
	Wykrzykniki — czerwone „!” na przyciskach HUD (Karol 16.12.2026, D-292: „Taki sam wykrzyknik powinien się znaleźć,
	jak jest jakiś quest zrobiony”; łączenie petów też ma mieć „!”).

	Jeden wspólny mechanizm: atrybut gracza Wykrzyknik_<Nazwa> = true pokazuje znaczek, false / brak go chowa.
	  Wykrzyknik_Questy — zakładka szuflady questów (HUD/QuestDrawer/Tab); ustawia src/client/OknoQuestowClient
	                      (jakieś zadanie wykonane, a nieodebrane przy tablicy w karczmie)
	  Wykrzyknik_Pety   — przycisk Pets w lewej kolumnie HUD; ustawia src/server/OknoPetow.server.luau (da się połączyć peta)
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

local function zrobZnak(b: GuiObject): Frame
	local f = Instance.new("Frame")
	f.Name = NAZWA_ZNAKU
	f.AnchorPoint = Vector2.new(0.5, 0.5)
	f.Position = UDim2.fromScale(0.86, 0.14)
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
		zrobZnak(b)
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
