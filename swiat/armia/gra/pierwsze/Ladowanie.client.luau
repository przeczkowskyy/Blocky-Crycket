--!nonstrict
-- Kocia armia: ekran ładowania. Znika, gdy gra ustawi na PlayerGui atrybut „ArmiaGotowa”.
local Players = game:GetService("Players")
local RF = game:GetService("ReplicatedFirst")
local TweenService = game:GetService("TweenService")
local gui = Players.LocalPlayer:WaitForChild("PlayerGui")
local hex = Color3.fromHex
local g = Instance.new("ScreenGui")
g.Name, g.DisplayOrder, g.IgnoreGuiInset, g.ResetOnSpawn, g.ScreenInsets = "ArmiaLadowanie", 100, true, false, Enum.ScreenInsets.None
local t = Instance.new("Frame")
t.Size, t.BackgroundColor3, t.BorderSizePixel, t.Parent = UDim2.fromScale(1, 1), hex("#FF9ECF"), 0, g
local gr = Instance.new("UIGradient")
gr.Color, gr.Rotation, gr.Parent = ColorSequence.new(hex("#FFFFFF"), hex("#FFB38A")), 90, t
local s = Instance.new("UIScale")
s.Parent = t
local function napis(txt, roz, y, kolor)
	local l = Instance.new("TextLabel")
	l.BackgroundTransparency, l.Text, l.TextSize, l.TextColor3 = 1, txt, roz, kolor
	l.FontFace = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
	l.Size, l.Position, l.AnchorPoint = UDim2.new(1, 0, 0, roz + 20), UDim2.fromScale(0.5, y), Vector2.new(0.5, 0.5)
	local o = Instance.new("UIStroke")
	o.Thickness, o.Color, o.Parent = math.max(3, roz / 14), hex("#3A2147"), l
	l.Parent = t
	return l
end
local tytul = napis("CAT ARMY", 120, 0.4, hex("#FFE46B"))
napis("LEAD YOUR CATS. SMASH THE BASE.", 30, 0.54, Color3.new(1, 1, 1))
local stan = napis("WAKING UP THE CATS", 24, 0.72, Color3.new(1, 1, 1))
local cam = workspace.CurrentCamera
local function licz() s.Scale = 1; local v = cam.ViewportSize; local q = math.clamp(math.min(v.X / 1100, v.Y / 620), 0.42, 1.4); tytul.TextSize = 120 * q; stan.TextSize = 24 * q end
licz()
g.Parent = gui
RF:RemoveDefaultLoadingScreen()
local czas = 0
while not gui:GetAttribute("ArmiaGotowa") do
	czas += task.wait()
	tytul.Rotation = math.sin(czas * 2.2) * 2.5
	tytul.Position = UDim2.new(0.5, 0, 0.4, math.abs(math.sin(czas * 3)) * -14)
	stan.Text = "WAKING UP THE CATS" .. string.rep(".", math.floor(czas * 2) % 4)
end
for _, x in t:GetDescendants() do
	if x:IsA("TextLabel") then TweenService:Create(x, TweenInfo.new(0.25), { TextTransparency = 1 }):Play() elseif x:IsA("UIStroke") then TweenService:Create(x, TweenInfo.new(0.25), { Transparency = 1 }):Play() end
end
TweenService:Create(t, TweenInfo.new(0.35), { BackgroundTransparency = 1 }):Play()
task.wait(0.4)
g:Destroy()
