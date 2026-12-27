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
	l.Size, l.Position, l.AnchorPoint, l.ZIndex = UDim2.new(1, 0, 0, roz + 20), UDim2.fromScale(0.5, y), Vector2.new(0.5, 0.5), 5
	local o = Instance.new("UIStroke")
	o.Thickness, o.Color, o.Parent = math.max(3, roz / 14), hex("#3A2147"), l
	l.Parent = t
	return l
end
-- scena z ikon gry: promienie w tle, Król po prawej, rakieta po lewej, armia skacze u dołu
local pro = Instance.new("ImageLabel")
pro.BackgroundTransparency, pro.Image, pro.ImageTransparency, pro.AnchorPoint, pro.Position, pro.Parent = 1, "rbxassetid://91717401116689", 0.72, Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.42), t
local ARKUSZE = { "rbxassetid://72120566632768", "rbxassetid://83559174050156", "rbxassetid://92967622595579" }
local postacie = {}
for i, o in { -- arkusz, x, y, wielkość, miejsce na ekranie, ruch
	{ 3, 512, 768, 330, 0.86, 0.6, "krol" }, { 1, 768, 768, 250, 0.14, 0.56, "leci" },
	{ 1, 256, 0, 165, 0.07, 1.045 }, { 1, 0, 256, 165, 0.21, 1.045 }, { 1, 0, 512, 165, 0.355, 1.045 }, { 1, 512, 512, 168, 0.5, 1.045 },
	{ 2, 0, 0, 165, 0.645, 1.045 }, { 2, 512, 256, 175, 0.79, 1.045 }, { 1, 512, 0, 165, 0.93, 1.045 },
} do
	local p = Instance.new("ImageLabel")
	p.BackgroundTransparency, p.Image, p.ImageRectSize, p.ImageRectOffset = 1, ARKUSZE[o[1]], Vector2.new(256, 256), Vector2.new(o[2], o[3])
	p.AnchorPoint, p.Position, p.ZIndex, p.Parent = Vector2.new(0.5, 1), UDim2.fromScale(o[5], o[6]), 3, t
	postacie[i] = { p = p, roz = o[4], x = o[5], y = o[6], ruch = o[7] or "skacze" }
end
local tytul = napis("CAT ARMY", 120, 0.27, hex("#FFE46B"))
local tytulS = Instance.new("UIScale") -- litery mają w Robloksie najwyżej 100, resztę dokłada skala
tytulS.Parent = tytul
local podtytul = napis("LEAD YOUR CATS. SMASH THE BASE.", 30, 0.405, Color3.new(1, 1, 1))
local stan = napis("WAKING UP THE CATS", 24, 0.72, Color3.new(1, 1, 1))
-- pasek: rośnie z tym, co się naprawdę wczytało („ArmiaPostep” ustawia gra)
local tor = Instance.new("Frame")
tor.AnchorPoint, tor.Position, tor.BackgroundColor3, tor.BorderSizePixel, tor.Parent = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.64), hex("#3A2147"), 0, t
tor.ZIndex = 4 -- kolejność jest wspólna dla całego ekranu, więc wypełnienie musi mieć wyższą
local pas = Instance.new("Frame")
pas.BackgroundColor3, pas.BorderSizePixel, pas.AnchorPoint, pas.Position, pas.Parent = hex("#FFE46B"), 0, Vector2.new(0, 0.5), UDim2.new(0, 4, 0.5, 0), tor
pas.ZIndex = 5
for _, x in { tor, pas } do local r = Instance.new("UICorner"); r.CornerRadius, r.Parent = UDim.new(1, 0), x end
-- kot biegnie po pasku (obraz: ikona bohatera z pierwszego arkusza ikon)
local kot = Instance.new("ImageLabel")
kot.BackgroundTransparency, kot.Image, kot.ImageRectSize = 1, "rbxassetid://72120566632768", Vector2.new(256, 256)
kot.AnchorPoint, kot.ZIndex, kot.Parent = Vector2.new(0.5, 1), 6, tor
task.spawn(function() pcall(function() game:GetService("ContentProvider"):PreloadAsync({ kot, pro, postacie[1].p, postacie[7].p }) end) end)
local cam = workspace.CurrentCamera
local q = 1
local function licz()
	s.Scale = 1
	local v = cam.ViewportSize
	q = math.clamp(math.min(v.X / 1100, v.Y / 620), 0.42, 1.4)
	tytul.TextSize, podtytul.TextSize, stan.TextSize, tor.Size = math.min(100, 120 * q), 30 * q, 24 * q, UDim2.fromOffset(420 * q, 26 * q)
	tytulS.Scale = math.max(1, 1.2 * q)
	pro.Size = UDim2.fromOffset(math.max(v.X, v.Y) * 1.7, math.max(v.X, v.Y) * 1.7)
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
	tytul.Position = UDim2.new(0.5, 0, 0.27, math.abs(math.sin(czas * 3)) * -14)
	pro.Rotation = czas * 9
	for i, o in postacie do
		local r, dy, ob = o.roz * q, 0, 0
		if o.ruch == "krol" then r *= 1 + math.sin(czas * 7) * 0.025; ob = math.sin(czas * 19) * 1.6
		elseif o.ruch == "leci" then dy, ob = math.sin(czas * 2.4) * -16 * q, 9 + math.sin(czas * 1.9) * 7
		else dy, ob = math.abs(math.sin(czas * 5.2 + i * 0.8)) * -24 * q, math.sin(czas * 5.2 + i * 0.8) * 6 end
		o.p.Size, o.p.Position, o.p.Rotation = UDim2.fromOffset(r, r), UDim2.new(o.x, 0, o.y, dy), ob
	end
	stan.Text = "WAKING UP THE CATS" .. string.rep(".", math.floor(czas * 2) % 4)
end
for _, x in t:GetDescendants() do
	if x:IsA("Frame") then TweenService:Create(x, TweenInfo.new(0.25), { BackgroundTransparency = 1 }):Play() elseif x:IsA("ImageLabel") then TweenService:Create(x, TweenInfo.new(0.25), { ImageTransparency = 1 }):Play() elseif x:IsA("TextLabel") then TweenService:Create(x, TweenInfo.new(0.25), { TextTransparency = 1 }):Play() elseif x:IsA("UIStroke") then TweenService:Create(x, TweenInfo.new(0.25), { Transparency = 1 }):Play() end
end
TweenService:Create(t, TweenInfo.new(0.35), { BackgroundTransparency = 1 }):Play()
task.wait(0.4)
g:Destroy()
