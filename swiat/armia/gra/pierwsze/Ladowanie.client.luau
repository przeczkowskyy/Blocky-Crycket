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
local stan = napis("WAKING UP THE CATS", 24, 0.9, Color3.new(1, 1, 1))
-- pasek: rośnie z tym, co się naprawdę wczytało („ArmiaPostep” ustawia gra)
local tor = Instance.new("Frame")
tor.AnchorPoint, tor.Position, tor.BackgroundColor3, tor.BorderSizePixel, tor.Parent = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.8), hex("#3A2147"), 0, t
local pas = Instance.new("Frame")
pas.BackgroundColor3, pas.BorderSizePixel, pas.AnchorPoint, pas.Position, pas.Parent = hex("#FFE46B"), 0, Vector2.new(0, 0.5), UDim2.new(0, 4, 0.5, 0), tor
for _, x in { tor, pas } do local r = Instance.new("UICorner"); r.CornerRadius, r.Parent = UDim.new(1, 0), x end
-- kot biegnie po pasku (obraz: ikona bohatera z pierwszego arkusza ikon)
local kot = Instance.new("ImageLabel")
kot.BackgroundTransparency, kot.Image, kot.ImageRectSize = 1, "rbxassetid://72120566632768", Vector2.new(256, 256)
kot.AnchorPoint, kot.ZIndex, kot.Parent = Vector2.new(0.5, 1), 3, tor
task.spawn(function() pcall(function() game:GetService("ContentProvider"):PreloadAsync({ kot }) end) end)
local cam = workspace.CurrentCamera
local function licz()
	s.Scale = 1
	local v = cam.ViewportSize
	local q = math.clamp(math.min(v.X / 1100, v.Y / 620), 0.42, 1.4)
	tytul.TextSize, stan.TextSize, tor.Size = 120 * q, 24 * q, UDim2.fromOffset(420 * q, 26 * q)
	kot.Size = UDim2.fromOffset(112 * q, 112 * q)
end
licz()
g.Parent = gui
RF:RemoveDefaultLoadingScreen()
local czas, u = 0, 0
while not gui:GetAttribute("ArmiaGotowa") do
	local dt = task.wait()
	czas += dt
	u += (math.max(math.min(0.12, czas * 0.05), gui:GetAttribute("ArmiaPostep") or 0) - u) * math.min(1, dt * 7)
	pas.Size = UDim2.new(math.max(0.06, u), -8, 1, -8)
	kot.Position, kot.Rotation = UDim2.new(math.max(0.06, u), -4, 0, kot.Size.Y.Offset * (0.17 - math.abs(math.sin(czas * 9)) * 0.14)), math.sin(czas * 9) * 9
	tytul.Rotation = math.sin(czas * 2.2) * 2.5
	tytul.Position = UDim2.new(0.5, 0, 0.4, math.abs(math.sin(czas * 3)) * -14)
	stan.Text = "WAKING UP THE CATS" .. string.rep(".", math.floor(czas * 2) % 4)
end
for _, x in t:GetDescendants() do
	if x:IsA("Frame") then TweenService:Create(x, TweenInfo.new(0.25), { BackgroundTransparency = 1 }):Play() elseif x:IsA("ImageLabel") then TweenService:Create(x, TweenInfo.new(0.25), { ImageTransparency = 1 }):Play() elseif x:IsA("TextLabel") then TweenService:Create(x, TweenInfo.new(0.25), { TextTransparency = 1 }):Play() elseif x:IsA("UIStroke") then TweenService:Create(x, TweenInfo.new(0.25), { Transparency = 1 }):Play() end
end
TweenService:Create(t, TweenInfo.new(0.35), { BackgroundTransparency = 1 }):Play()
task.wait(0.4)
g:Destroy()
