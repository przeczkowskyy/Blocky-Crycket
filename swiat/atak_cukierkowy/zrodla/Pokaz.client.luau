-- SZKIC: odtwarzacz „Epickiego Ataku” (stała kamera, ciemne studio, przyciski tempa).
local RunService = game:GetService("RunService")
local Players = game:GetService("Players")
local Lighting = game:GetService("Lighting")
local Atak = require(game:GetService("ReplicatedStorage"):WaitForChild("Atak"))

require(game:GetService("ReplicatedStorage").Atak.Studio)(workspace, Lighting)

local kamera = workspace.CurrentCamera
kamera.CameraType = Enum.CameraType.Scriptable
kamera.FieldOfView = 42
kamera.CFrame = CFrame.lookAt(Vector3.new(0.6, 6.8, 23), Vector3.new(0.6, 5, 0))

local efekt = Atak.nowy(workspace)
if workspace:GetAttribute("Tempo") == nil then workspace:SetAttribute("Tempo", 1) end

local ekran = Instance.new("ScreenGui")
ekran.Name, ekran.ResetOnSpawn = "Sterowanie", false
local pasek = Instance.new("Frame")
pasek.AnchorPoint, pasek.Position, pasek.Size = Vector2.new(0.5, 1), UDim2.new(0.5, 0, 1, -16), UDim2.fromOffset(380, 40)
pasek.BackgroundTransparency = 1
pasek.Parent = ekran
local uklad = Instance.new("UIListLayout")
uklad.FillDirection, uklad.HorizontalAlignment, uklad.Padding = Enum.FillDirection.Horizontal, Enum.HorizontalAlignment.Center, UDim.new(0, 8)
uklad.Parent = pasek
for _, d in { { "Normalnie", 1 }, { "Wolno", 0.25 }, { "Bardzo wolno", 0.08 }, { "Pauza", 0 } } do
	local b = Instance.new("TextButton")
	b.Text, b.Size = d[1], UDim2.fromOffset(88, 36)
	b.BackgroundColor3, b.TextColor3 = Color3.fromRGB(74, 44, 130), Color3.fromRGB(255, 235, 252)
	b.Font, b.TextSize = Enum.Font.FredokaOne, 14
	local r = Instance.new("UICorner")
	r.CornerRadius, r.Parent = UDim.new(0, 12), b
	b.Activated:Connect(function() workspace:SetAttribute("Tempo", d[2]) end)
	b.Parent = pasek
end
ekran.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")

local t = 0
RunService.PreRender:Connect(function(dt)
	ekran.Enabled = not workspace:GetAttribute("BezPrzyciskow")
	local skok = workspace:GetAttribute("UstawCzas")
	if skok then
		t = skok
		workspace:SetAttribute("UstawCzas", nil)
	end
	local tempo = workspace:GetAttribute("Tempo")
	local n = (t + math.min(dt, 0.1) * tempo) % Atak.DLUGOSC
	efekt:pylDo(t, n, tempo)
	t = n
	efekt:ustaw(t, kamera.CFrame)
	workspace:SetAttribute("Czas", t)
end)
