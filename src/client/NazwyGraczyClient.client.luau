--!strict
--[[
	NazwyGraczyClient — nick i poziom nad głową każdego gracza (Paweł 1.01.2027: „nick i poziom nad graczem”).

	Tabliczka w świecie (BillboardGui) nad kotem: nick, pigułka „LV n”, złota gwiazdka przy VIP i „#n” przy pierwszej trójce
	rankingu pojedynków (atrybut MiejsceRankingu). Domyślna nazwa Robloxa jest wyłączona (DisplayDistanceType = None).
	Karol 2.01.2027 (zadanie: kody z filmów): gracz z numerem miejsca (atrybut Miejsce100, src/server/Opcje) ma nad nickiem
	jeszcze wiersz „FIRST 100 · #37”; nick i poziom zostają na swoim miejscu, tabliczka rośnie w górę.
	Znika w walce, scenkach i wtedy, gdy znika sam kot (LocalTransparencyModifier głowy — widok z pierwszej osoby, walka).
]]
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")

local Kit = require(RS:WaitForChild("Shared"):WaitForChild("CandyKit")) :: any
local Rama = require(script.Parent:WaitForChild("CandyRama")) :: any

local player = Players.LocalPlayer
local pg = player:WaitForChild("PlayerGui")
local ZLOTY = Color3.fromRGB(255, 214, 74)
local PODIUM = { ZLOTY, Color3.fromRGB(206, 220, 238), Color3.fromRGB(240, 168, 108) }
local WYSOKOSC = 4.7 -- studów nad HumanoidRootPart: nad uszami i nad najwyższym kapeluszem
local WIDAC_Z = 75
local SZER, WYS = UDim.new(4.4, 70), UDim.new(0.95, 15) -- tabliczka bez wiersza miejsca
local WIERSZ = 0.46 -- wiersz miejsca: ułamek wysokości tabliczki dokładany nad nickiem
local ROZOWY = Color3.fromRGB(255, 158, 226)

local folder = pg:FindFirstChild("NazwyGraczy")
if folder then
	folder:Destroy()
end
folder = Rama.new("Folder", { Name = "NazwyGraczy" }, pg)

type Tabliczka = { gui: BillboardGui, polaczenia: { RBXScriptConnection } }
local tabliczki: { [Player]: Tabliczka } = {}

local function rysuj(g: Player, t: any)
	local m = g:GetAttribute("MiejsceRankingu")
	local podium = type(m) == "number" and m <= 3
	t.nick.Text = (if podium then "#" .. m .. " " else "") .. g.DisplayName
	t.nick.TextColor3 = if podium then PODIUM[m] elseif g:GetAttribute("Vip") == true then ZLOTY else Color3.new(1, 1, 1)
	local lv = g:GetAttribute("Level")
	t.poziom.Text = "LV " .. tostring(if type(lv) == "number" then math.floor(lv) else 1)
	t.vip.Visible = g:GetAttribute("Vip") == true
	local nr = g:GetAttribute("Miejsce100")
	local e = if type(nr) == "number" then WIERSZ else 0
	t.miejsce.Visible = e > 0
	t.miejsce.Text = if e > 0 then "FIRST 100 · #" .. nr else ""
	t.gui.Size = UDim2.new(SZER, UDim.new(WYS.Scale * (1 + e), math.round(WYS.Offset * (1 + e))))
	t.gui.SizeOffset = Vector2.new(0, e / (2 * (1 + e))) -- dolna krawędź stoi tam, gdzie bez wiersza
	t.dol.Size = UDim2.fromScale(1, 1 / (1 + e))
end

local function zbuduj(g: Player)
	if tabliczki[g] then
		return
	end
	-- rozmiar mieszany: z bliska rośnie z kotem, z daleka litery nie spadają poniżej czytelnych
	local gui = Rama.new("BillboardGui", { Name = tostring(g.UserId), Size = UDim2.new(SZER, WYS), StudsOffsetWorldSpace = Vector3.new(0, WYSOKOSC, 0),
		MaxDistance = WIDAC_Z, LightInfluence = 0, AlwaysOnTop = false, ResetOnSpawn = false, Enabled = false }) :: BillboardGui
	local dol = Rama.new("Frame", { Name = "Dol", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1),
		Size = UDim2.fromScale(1, 1) }, gui)
	local t = {
		gui = gui,
		dol = dol,
		miejsce = Rama.napis(gui, "", { Name = "Miejsce", Size = UDim2.fromScale(1, 0.43 / (1 + WIERSZ)), TextColor3 = ROZOWY, Visible = false }, 32, 2),
		nick = Rama.napis(dol, "", { Name = "Nick", Size = UDim2.fromScale(1, 0.56), TextTruncate = Enum.TextTruncate.AtEnd }, 40, 2.5),
		poziom = Rama.napis(dol, "", { Name = "Level", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 1), Size = UDim2.fromScale(0.6, 0.42),
			TextColor3 = Color3.fromRGB(140, 226, 255) }, 32, 2),
		vip = Rama.new("ImageLabel", { Name = "Vip", BackgroundTransparency = 1, Image = Kit.Ikona.Gwiazda, ScaleType = Enum.ScaleType.Fit,
			AnchorPoint = Vector2.new(1, 1), Position = UDim2.fromScale(0.3, 1), Size = UDim2.fromScale(0.16, 0.42), Visible = false }, dol),
	}
	local w: Tabliczka = { gui = gui, polaczenia = {} }
	for _, a in { "Level", "Vip", "MiejsceRankingu", "Miejsce100" } do
		table.insert(w.polaczenia, g:GetAttributeChangedSignal(a):Connect(function()
			rysuj(g, t)
		end))
	end
	rysuj(g, t)
	gui.Parent = folder
	tabliczki[g] = w
end

Players.PlayerAdded:Connect(zbuduj)
for _, g in ipairs(Players:GetPlayers()) do
	zbuduj(g)
end
Players.PlayerRemoving:Connect(function(g)
	local w = tabliczki[g]
	tabliczki[g] = nil
	if w then
		for _, c in ipairs(w.polaczenia) do
			c:Disconnect()
		end
		w.gui:Destroy()
	end
end)

while true do
	local hud = pg:FindFirstChild("HUD")
	local scena = workspace.CurrentCamera.CameraType == Enum.CameraType.Scriptable or not (hud and hud:IsA("ScreenGui") and hud.Enabled)
	for g, w in tabliczki do
		local c = g.Character
		local hrp = c and c:FindFirstChild("HumanoidRootPart")
		local glowa = c and c:FindFirstChild("Head")
		local hum = c and c:FindFirstChildOfClass("Humanoid")
		if hum and hum.DisplayDistanceType ~= Enum.HumanoidDisplayDistanceType.None then
			hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
		end
		local widac = not scena and hrp ~= nil and hrp:IsA("BasePart") and type(g:GetAttribute("Class")) == "string"
			and not (glowa and glowa:IsA("BasePart") and glowa.LocalTransparencyModifier >= 0.5)
		if widac and w.gui.Adornee ~= hrp then
			w.gui.Adornee = hrp :: BasePart
		end
		w.gui.Enabled = widac
	end
	task.wait(0.15)
end
