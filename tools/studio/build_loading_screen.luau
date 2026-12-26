--[[
	BLOCKY & CRYCKET — ekran ładowania w stylu Candy Sky (makieta assets/makiety/candy-sky/15_ekran_ladowania.jpg,
	Paweł 10.12.2026: „założyć nowego loading screena […] z makiety”; nazwy gry jeszcze nie ma — miejsce na logo puste).
	WYGENEROWANE przez: python tools/wybor_candy_gui.py ladowanie  (GUI z drzewa w tym narzędziu, klient z
	tools/studio/ekran_ladowania_klient.luau) — nie edytuj ręcznie. Uruchom w Studio (Edit):
		python tools/studio_mcp.py luau tools/studio/build_loading_screen.luau
	Tworzy TYLKO ReplicatedFirst.LoadingScreen (szablon ScreenGui) i ReplicatedFirst.LoadingClient (LocalScript).
	ReplicatedFirst nie jest mapowany przez Rojo. Notatka: B&C/UI/Ekran ładowania.md
]]
local CHS = game:GetService("ChangeHistoryService")
local RF = game:GetService("ReplicatedFirst")
CHS:SetWaypoint("Ekran ladowania: przed")
for _, n in ipairs({ "LoadingScreen", "LoadingClient" }) do
	local o = RF:FindFirstChild(n)
	if o then o:Destroy() end
end
local o1 = Instance.new("ScreenGui")
o1.Name = "LoadingScreen"
o1.Enabled = true
o1.ResetOnSpawn = false
o1.IgnoreGuiInset = true
o1.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
o1.DisplayOrder = 100
local o2 = Instance.new("ImageLabel")
o2.Name = "Background"
o2.Position = UDim2.new(0.0, 0, 0.0, 0)
o2.Size = UDim2.new(1.0, 0, 1.0, 0)
o2.BorderSizePixel = 0
o2.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o2.BackgroundTransparency = 1
o2.ZIndex = 1
o2.Image = "rbxassetid://114606283590758"
o2.ScaleType = Enum.ScaleType.Crop
local o3 = Instance.new("Frame")
o3.Name = "Kafle"
o3.Position = UDim2.new(0.5, 0, 0.5, 0)
o3.Size = UDim2.new(1.0, 0, 1.0, 0)
o3.BorderSizePixel = 0
o3.AnchorPoint = Vector2.new(0.5, 0.5)
o3.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o3.BackgroundTransparency = 1
o3.ZIndex = 1
local o4 = Instance.new("ImageLabel")
o4.Name = "K1"
o4.ImageTransparency = 0.99
o4.Position = UDim2.new(0.0, 0, 0.0, 0)
o4.Size = UDim2.new(0.33385, 0, 0.50093, 0)
o4.BorderSizePixel = 0
o4.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o4.BackgroundTransparency = 1
o4.ZIndex = 1
o4.Image = "rbxassetid://131385030805134"
o4.ScaleType = Enum.ScaleType.Stretch
o4.Parent = o3
local o5 = Instance.new("ImageLabel")
o5.Name = "K2"
o5.ImageTransparency = 0.99
o5.Position = UDim2.new(0.33333, 0, 0.0, 0)
o5.Size = UDim2.new(0.33385, 0, 0.50093, 0)
o5.BorderSizePixel = 0
o5.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o5.BackgroundTransparency = 1
o5.ZIndex = 1
o5.Image = "rbxassetid://105059975720146"
o5.ScaleType = Enum.ScaleType.Stretch
o5.Parent = o3
local o6 = Instance.new("ImageLabel")
o6.Name = "K3"
o6.ImageTransparency = 0.99
o6.Position = UDim2.new(0.66667, 0, 0.0, 0)
o6.Size = UDim2.new(0.33385, 0, 0.50093, 0)
o6.BorderSizePixel = 0
o6.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o6.BackgroundTransparency = 1
o6.ZIndex = 1
o6.Image = "rbxassetid://123835176028769"
o6.ScaleType = Enum.ScaleType.Stretch
o6.Parent = o3
local o7 = Instance.new("ImageLabel")
o7.Name = "K4"
o7.ImageTransparency = 0.99
o7.Position = UDim2.new(0.0, 0, 0.5, 0)
o7.Size = UDim2.new(0.33385, 0, 0.50093, 0)
o7.BorderSizePixel = 0
o7.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o7.BackgroundTransparency = 1
o7.ZIndex = 1
o7.Image = "rbxassetid://87175832822203"
o7.ScaleType = Enum.ScaleType.Stretch
o7.Parent = o3
local o8 = Instance.new("ImageLabel")
o8.Name = "K5"
o8.ImageTransparency = 0.99
o8.Position = UDim2.new(0.33333, 0, 0.5, 0)
o8.Size = UDim2.new(0.33385, 0, 0.50093, 0)
o8.BorderSizePixel = 0
o8.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o8.BackgroundTransparency = 1
o8.ZIndex = 1
o8.Image = "rbxassetid://71356642428019"
o8.ScaleType = Enum.ScaleType.Stretch
o8.Parent = o3
local o9 = Instance.new("ImageLabel")
o9.Name = "K6"
o9.ImageTransparency = 0.99
o9.Position = UDim2.new(0.66667, 0, 0.5, 0)
o9.Size = UDim2.new(0.33385, 0, 0.50093, 0)
o9.BorderSizePixel = 0
o9.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o9.BackgroundTransparency = 1
o9.ZIndex = 1
o9.Image = "rbxassetid://138815190783353"
o9.ScaleType = Enum.ScaleType.Stretch
o9.Parent = o3
o3.Parent = o2
o2.Parent = o1
local o10 = Instance.new("ImageLabel")
o10.Name = "Logo"
o10.Position = UDim2.new(0.5, 0, 0.01667, 0)
o10.Size = UDim2.new(0.4, 0, 0.22014, 0)
o10.BorderSizePixel = 0
o10.AnchorPoint = Vector2.new(0.5, 0)
o10.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o10.BackgroundTransparency = 1
o10.ZIndex = 3
o10.Image = "rbxassetid://127850841732687"
o10.ScaleType = Enum.ScaleType.Stretch
local o11 = Instance.new("UIAspectRatioConstraint")
o11.Name = "UIAspectRatioConstraint"
o11.AspectRatio = 3.2303
o11.AspectType = Enum.AspectType.FitWithinMaxSize
o11.Parent = o10
o10.Parent = o1
local o12 = Instance.new("Frame")
o12.Name = "BottomShade"
o12.Position = UDim2.new(0.0, 0, 0.7963, 0)
o12.Size = UDim2.new(1.0, 0, 0.2037, 0)
o12.BorderSizePixel = 0
o12.BackgroundColor3 = Color3.new(0.0431, 0.0627, 0.1882)
o12.BackgroundTransparency = 0.35
o12.ZIndex = 2
local o13 = Instance.new("UIGradient")
o13.Name = "UIGradient"
o13.Rotation = 90
o13.Transparency = NumberSequence.new({NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(1, 0)})
o13.Parent = o12
o12.Parent = o1
local o14 = Instance.new("Frame")
o14.Name = "ProgressBar"
o14.Position = UDim2.new(0.5, 0, 0.97222, 0)
o14.Size = UDim2.new(0.6125, 0, 0.15556, 0)
o14.BorderSizePixel = 0
o14.AnchorPoint = Vector2.new(0.5, 1)
o14.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o14.BackgroundTransparency = 1
o14.ZIndex = 3
local o15 = Instance.new("UIAspectRatioConstraint")
o15.Name = "UIAspectRatioConstraint"
o15.AspectRatio = 7.0
o15.AspectType = Enum.AspectType.FitWithinMaxSize
o15.Parent = o14
local o16 = Instance.new("TextLabel")
o16.Name = "Loading"
o16.Position = UDim2.new(0.0085, 0, 0.02381, 0)
o16.Size = UDim2.new(0.22109, 0, 0.20238, 0)
o16.BorderSizePixel = 0
o16.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o16.BackgroundTransparency = 1
o16.Text = "LOADING..."
o16.TextScaled = true
o16.TextColor3 = Color3.new(1.0, 1.0, 1.0)
o16.TextXAlignment = Enum.TextXAlignment.Center
o16.FontFace = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
local o17 = Instance.new("UIStroke")
o17.Name = "UIStroke"
o17.Color = Color3.new(0.102, 0.1059, 0.2275)
o17.Thickness = 3
o17.LineJoinMode = Enum.LineJoinMode.Round
o17:SetAttribute("BaseThickness", 3)
o17.Parent = o16
o16.Parent = o14
local o18 = Instance.new("Frame")
o18.Name = "Track"
o18.Position = UDim2.new(0.0, 0, 0.2619, 0)
o18.Size = UDim2.new(1.0, 0, 0.36905, 0)
o18.BorderSizePixel = 0
o18.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o18.BackgroundTransparency = 1
o18:SetAttribute("KapL", 0.02596)
o18:SetAttribute("KapP", 0.02596)
local o19 = Instance.new("ImageLabel")
o19.Name = "L"
o19.Position = UDim2.new(0.0, 0, 0.0, 0)
o19.Size = UDim2.new(0.02596, 1, 1.0, 0)
o19.BorderSizePixel = 0
o19.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o19.BackgroundTransparency = 1
o19.Image = "rbxassetid://111339441852480"
o19.ScaleType = Enum.ScaleType.Stretch
o19.ImageRectOffset = Vector2.new(0, 0)
o19.ImageRectSize = Vector2.new(97, 197)
o19.Parent = o18
local o20 = Instance.new("ImageLabel")
o20.Name = "M"
o20.Position = UDim2.new(0.02596, 0, 0.0, 0)
o20.Size = UDim2.new(0.94808, 1, 1.0, 0)
o20.BorderSizePixel = 0
o20.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o20.BackgroundTransparency = 1
o20.Image = "rbxassetid://111339441852480"
o20.ScaleType = Enum.ScaleType.Stretch
o20.ImageRectOffset = Vector2.new(97, 0)
o20.ImageRectSize = Vector2.new(830, 197)
o20.Parent = o18
local o21 = Instance.new("ImageLabel")
o21.Name = "R"
o21.Position = UDim2.new(0.97404, 0, 0.0, 0)
o21.Size = UDim2.new(0.02596, 0, 1.0, 0)
o21.BorderSizePixel = 0
o21.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o21.BackgroundTransparency = 1
o21.Image = "rbxassetid://111339441852480"
o21.ScaleType = Enum.ScaleType.Stretch
o21.ImageRectOffset = Vector2.new(927, 0)
o21.ImageRectSize = Vector2.new(97, 197)
o21.Parent = o18
local o22 = Instance.new("Frame")
o22.Name = "Fill"
o22.Position = UDim2.new(0.00685, 0, 0.13, 0)
o22.Size = UDim2.new(0.63123, 0, 0.74, 0)
o22.BorderSizePixel = 0
o22.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o22.BackgroundTransparency = 1
o22:SetAttribute("KapL", 0.01958)
o22:SetAttribute("KapP", 0.0)
o22:SetAttribute("Pelna", 0.98629)
local o23 = Instance.new("ImageLabel")
o23.Name = "L"
o23.Position = UDim2.new(0.0, 0, 0.0, 0)
o23.Size = UDim2.new(0.0306, 1, 1.0, 0)
o23.BorderSizePixel = 0
o23.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o23.BackgroundTransparency = 1
o23.Image = "rbxassetid://125038876276051"
o23.ScaleType = Enum.ScaleType.Stretch
o23.ImageRectOffset = Vector2.new(0, 0)
o23.ImageRectSize = Vector2.new(101, 204)
o23.Parent = o22
local o24 = Instance.new("ImageLabel")
o24.Name = "M"
o24.Position = UDim2.new(0.0306, 0, 0.0, 0)
o24.Size = UDim2.new(0.9694, 0, 1.0, 0)
o24.BorderSizePixel = 0
o24.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o24.BackgroundTransparency = 1
o24.Image = "rbxassetid://125038876276051"
o24.ScaleType = Enum.ScaleType.Stretch
o24.ImageRectOffset = Vector2.new(101, 0)
o24.ImageRectSize = Vector2.new(923, 204)
o24.Parent = o22
o22.Parent = o18
o18.Parent = o14
local o25 = Instance.new("ImageLabel")
o25.Name = "Knob"
o25.Position = UDim2.new(0.63808, 0, 0.44643, 0)
o25.Size = UDim2.new(0.06959, 0, 0.48714, 0)
o25.BorderSizePixel = 0
o25.AnchorPoint = Vector2.new(0.5, 0.5)
o25.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o25.BackgroundTransparency = 1
o25.Image = "rbxassetid://78060377191019"
o25.ScaleType = Enum.ScaleType.Stretch
o25.Parent = o14
local o26 = Instance.new("TextLabel")
o26.Name = "Percent"
o26.Position = UDim2.new(0.43197, 0, 0.32833, 0)
o26.Size = UDim2.new(0.13605, 0, 0.23619, 0)
o26.BorderSizePixel = 0
o26.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o26.BackgroundTransparency = 1
o26.Text = "64%"
o26.TextScaled = true
o26.TextColor3 = Color3.new(1.0, 1.0, 1.0)
o26.TextXAlignment = Enum.TextXAlignment.Center
o26.FontFace = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
local o27 = Instance.new("UIStroke")
o27.Name = "UIStroke"
o27.Color = Color3.new(0.102, 0.1059, 0.2275)
o27.Thickness = 3
o27.LineJoinMode = Enum.LineJoinMode.Round
o27:SetAttribute("BaseThickness", 3)
o27.Parent = o26
o26.Parent = o14
local o28 = Instance.new("Frame")
o28.Name = "TipBar"
o28.Position = UDim2.new(0.11735, 0, 0.70238, 0)
o28.Size = UDim2.new(0.76531, 0, 0.29762, 0)
o28.BorderSizePixel = 0
o28.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o28.BackgroundTransparency = 1
o28:SetAttribute("KapL", 0.08375)
o28:SetAttribute("KapP", 0.02736)
local o29 = Instance.new("ImageLabel")
o29.Name = "L"
o29.Position = UDim2.new(0.0, 0, 0.0, 0)
o29.Size = UDim2.new(0.08375, 1, 1.0, 0)
o29.BorderSizePixel = 0
o29.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o29.BackgroundTransparency = 1
o29.Image = "rbxassetid://106698880426546"
o29.ScaleType = Enum.ScaleType.Stretch
o29.ImageRectOffset = Vector2.new(0, 0)
o29.ImageRectSize = Vector2.new(300, 199)
o29.Parent = o28
local o30 = Instance.new("ImageLabel")
o30.Name = "M"
o30.Position = UDim2.new(0.08375, 0, 0.0, 0)
o30.Size = UDim2.new(0.88889, 1, 1.0, 0)
o30.BorderSizePixel = 0
o30.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o30.BackgroundTransparency = 1
o30.Image = "rbxassetid://106698880426546"
o30.ScaleType = Enum.ScaleType.Stretch
o30.ImageRectOffset = Vector2.new(300, 0)
o30.ImageRectSize = Vector2.new(626, 199)
o30.Parent = o28
local o31 = Instance.new("ImageLabel")
o31.Name = "R"
o31.Position = UDim2.new(0.97264, 0, 0.0, 0)
o31.Size = UDim2.new(0.02736, 0, 1.0, 0)
o31.BorderSizePixel = 0
o31.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o31.BackgroundTransparency = 1
o31.Image = "rbxassetid://106698880426546"
o31.ScaleType = Enum.ScaleType.Stretch
o31.ImageRectOffset = Vector2.new(926, 0)
o31.ImageRectSize = Vector2.new(98, 199)
o31.Parent = o28
local o32 = Instance.new("TextLabel")
o32.Name = "TipTag"
o32.Position = UDim2.new(0.00391, 0, 0.22111, 0)
o32.Size = UDim2.new(0.05583, 0, 0.50251, 0)
o32.BorderSizePixel = 0
o32.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o32.BackgroundTransparency = 1
o32.Text = "TIP"
o32.TextScaled = true
o32.TextColor3 = Color3.new(0.1176, 0.1451, 0.3451)
o32.TextXAlignment = Enum.TextXAlignment.Center
o32.FontFace = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
o32.Parent = o28
local o33 = Instance.new("TextLabel")
o33.Name = "Tip"
o33.Position = UDim2.new(0.08444, 0, 0.24, 0)
o33.Size = UDim2.new(0.87556, 0, 0.52, 0)
o33.BorderSizePixel = 0
o33.BackgroundColor3 = Color3.new(1.0, 1.0, 1.0)
o33.BackgroundTransparency = 1
o33.Text = "Pets in your team give bonuses in every fight"
o33.TextScaled = true
o33.TextColor3 = Color3.new(1.0, 1.0, 1.0)
o33.TextXAlignment = Enum.TextXAlignment.Center
o33.FontFace = Font.new("rbxasset://fonts/families/FredokaOne.json")
o33.Parent = o28
o28.Parent = o14
o14.Parent = o1
o1.Parent = RF
local client = Instance.new("LocalScript")
client.Name = "LoadingClient"
client.Source = [==[
local RF = game:GetService("ReplicatedFirst")
local Players = game:GetService("Players")
local CP = game:GetService("ContentProvider")
local TS = game:GetService("TweenService")
local RS = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

-- === USTAWIENIA ===
local MIN_DURATION = 3.5  -- s: pasek napełnia się co najmniej tyle (nawet gdy wszystko jest już załadowane)
local TIP_INTERVAL = 3.2  -- s: co ile zmienia się tekst pod paskiem
local HOLD_AT_100 = 0.6   -- s: pauza na 100% przed wygaszeniem
local MAX_REAL = 15       -- s: najdłużej czekamy na prawdziwe wczytywanie; co nie zdążyło, dociąga się w tle w grze
local CZEKAJ_NA_PROFIL = 60 -- s: najdłużej czekamy na zapis gracza (od niego zależy, co zobaczy najpierw). Zwykle 1–3 s;
-- dłużej, gdy zapis trzyma jeszcze poprzedni serwer (szybkie wyjście i wejście: serwer próbuje do 45 s, potem prosi
-- o ponowne wejście). Karol 25.12.2026: bez tego wracający gracz widział wybór klasy i licznik „od zera”.
local NAPIS_ZAPISU_S = 4  -- s: po tylu sekundach czekania zamiast wskazówek stoi napis o wczytywaniu zapisu
local NAPIS_ZAPISU = "Loading your save..."
local NAJDLUZEJ = 90      -- s: ekran nigdy nie stoi dłużej
local BEZ_PROFILU_S = 2   -- s: brak atrybutu StanGraczaWczytany po tylu sekundach = gra bez zapisu
-- 25.12.2026 (Karol, wielki przegląd przed premierą): przed wejściem wczytujemy tylko PIERWSZY WIDOK tego gracza —
-- nowy: sala wyboru kota (GUI ClassSelect, RS.WyborKlasyModele), wracający: HUD i kot jego rasy. Wcześniej szło całe
-- ReplicatedStorage (ponad 2400 różnych siatek i tekstur, w tym zbroje wszystkich klas i krain): do 38 s, ekran
-- zamykał się w połowie, a reszta zapychała łącze i pamięć telefonu już w grze. Rzeczy na później wczytuje po wejściu
-- src/client/DoczytywanieZasobow (własna klasa, obecna kraina), pozostałe dociąga Roblox, gdy się pokażą.
-- 9.12.2026 (Karol: „to ważne”): wczytujemy tylko obiekty z treścią do pobrania. Zwykłe klocki modeli (ok. 100 tys.
-- w ReplicatedStorage: koty ras, modele sali wyboru) nie mają czego pobierać, a paczki po 25 z nich robiły minuty.
local Z_TRESCIA = {
	MeshPart = true, SpecialMesh = true, Decal = true, Texture = true, SurfaceAppearance = true,
	ImageLabel = true, ImageButton = true, Sound = true, Animation = true, MaterialVariant = true,
	Shirt = true, Pants = true, ShirtGraphic = true,
}

-- Wskazówki pod paskiem (makieta 15: „TIP” + jedno zdanie po angielsku, jak reszta UI). Propozycja treści agenta
-- (10.12.2026) według dzisiejszych systemów gry — do zmiany bez przebudowy GUI. Losowo, bez powtórek do wyczerpania puli.
local TIPS = {
	"Pets in your team give bonuses in every fight",
	"Forge new weapons at the blacksmith",
	"The enchanter can add a spell to your weapon",
	"Every class has its own starting weapon",
	"Hatch eggs to find rare pets",
	"Upgrade your stats grade by grade",
	"Explore new islands as you level up",
	"Unique items glow and sparkle",
}

local gui = RF:WaitForChild("LoadingScreen"):Clone()
-- Karol 26.12.2026 (zadanie: uwagi z telefonu, „na brzegach ekran jest zdublowany”): na telefonie z wycięciem Roblox sam
-- rozciąga pełnoekranowy obraz (SafeAreaCompatibility.FullscreenExtension) na cały ekran, ale jego dzieci (ostre kafle)
-- zostawia w obszarze bezpiecznym — po bokach widać było to samo tło w innej skali. Tło, kafle i dolny cień leżą teraz
-- w osobnym ScreenGui bez wcięć i mają jedną skalę; logo i pasek zostają w obszarze bezpiecznym.
local guiTlo = Instance.new("ScreenGui")
guiTlo.Name = "LoadingScreenTlo"
guiTlo.ResetOnSpawn = false
guiTlo.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
guiTlo.ScreenInsets = Enum.ScreenInsets.None
guiTlo.SafeAreaCompatibility = Enum.SafeAreaCompatibility.None
guiTlo.ClipToDeviceSafeArea = false
guiTlo.DisplayOrder = gui.DisplayOrder - 1
gui.SafeAreaCompatibility = Enum.SafeAreaCompatibility.None
for _, nazwa in { "Background", "BottomShade" } do
	local o = gui:FindFirstChild(nazwa)
	if o then o.Parent = guiTlo end
end
guiTlo.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
gui.Parent = guiTlo.Parent

-- Karol 17.12 (zadanie: grafiki w niskiej rozdzielczości): ostre tło z 6 kafli (oryginał 2752×1536; Roblox tnie
-- każdy obraz do 1024 px). Ramka kafli pokrywa ekran jak ScaleType Crop; kafle pokazują się dopiero, gdy wczytają
-- się wszystkie — do tego czasu widać stare tło 1024 px pod spodem.
local tlo = guiTlo:FindFirstChild("Background")
local kafle = tlo and tlo:FindFirstChild("Kafle")
if tlo then -- Karol 26.12: zanim obraz się wczyta, ekran jest jednolity (błękit tła), a nie przezroczysty
	tlo.BackgroundColor3, tlo.BackgroundTransparency = Color3.fromRGB(140, 196, 214), 0
end
if kafle then
	local function okryj()
		local s = tlo.AbsoluteSize
		if s.X <= 0 or s.Y <= 0 then return end
		local k = math.max(s.X / 2752, s.Y / 1536)
		kafle.Size = UDim2.fromOffset(math.ceil(2752 * k), math.ceil(1536 * k))
	end
	okryj()
	tlo:GetPropertyChangedSignal("AbsoluteSize"):Connect(okryj)
	task.spawn(function()
		local t0 = os.clock()
		while kafle.Parent and os.clock() - t0 < 20 do
			local gotowe = true
			for _, d in kafle:GetChildren() do
				if d:IsA("ImageLabel") and not d.IsLoaded then gotowe = false break end
			end
			if gotowe then
				for _, d in kafle:GetChildren() do
					if d:IsA("ImageLabel") then TS:Create(d, TweenInfo.new(0.25), { ImageTransparency = 0 }):Play() end
				end
				gui:SetAttribute("KafleMs", math.floor((os.clock() - t0) * 1000))
				return
			end
			task.wait(0.05)
		end
	end)
end

local bar = gui.ProgressBar
local track = bar.Track
local fill = track.Fill
local knob, pct, tip = bar.Knob, bar.Percent, bar.TipBar.Tip
local PELNA = fill:GetAttribute("Pelna") or 1
local KAP = fill:GetAttribute("KapL") or 0.03
local X0 = fill.Position.X.Scale -- lewy brzeg wypełnienia w ułamku toru
local knobY = knob.Position.Y

-- obrysy napisów rosną z ekranem (projekt: 1920 px szerokości)
local function rescale()
	local k = gui.AbsoluteSize.X / 1920
	for _, d in ipairs(gui:GetDescendants()) do
		if d:IsA("UIStroke") then d.Thickness = (d:GetAttribute("BaseThickness") or 1) * k end
	end
end
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(rescale)
rescale()

-- wypełnienie z dwóch kawałków (lewy koniec + środek; prawy koniec chowa łapka)
local function setProgress(p)
	p = math.clamp(p, 0, 1)
	local q = math.max(p, KAP * 1.6)
	fill.Size = UDim2.fromScale(PELNA * q, fill.Size.Y.Scale)
	local l = KAP / q
	fill.L.Size = UDim2.new(l, 1, 1, 0)
	fill.M.Position = UDim2.fromScale(l, 0)
	fill.M.Size = UDim2.fromScale(1 - l, 1)
	-- łapka na końcu wypełnienia (ułamki toru → ułamki paska)
	local tx = track.Position.X.Scale + (X0 + PELNA * q) * track.Size.X.Scale
	knob.Position = UDim2.new(tx, 0, knobY.Scale, knobY.Offset)
	pct.Text = math.floor(p * 100 + 0.5) .. "%"
end

-- === Wskazówki ===
local pool = {}
local last
local function nextTip()
	if #pool == 0 then
		for _, t in ipairs(TIPS) do table.insert(pool, t) end
	end
	local i = math.random(#pool)
	if pool[i] == last and #pool > 1 then i = i % #pool + 1 end
	last = table.remove(pool, i)
	return last
end

local fadeInfo = TweenInfo.new(0.25)
local function showTip(text, instant)
	if not instant then
		TS:Create(tip, fadeInfo, { TextTransparency = 1 }):Play()
		task.wait(0.25)
	end
	tip.Text = text
	TS:Create(tip, fadeInfo, { TextTransparency = 0 }):Play()
end

local czekaZapis = false -- true: zamiast wskazówek stoi NAPIS_ZAPISU
showTip(nextTip(), true)
task.spawn(function()
	while gui.Parent do
		task.wait(TIP_INTERVAL)
		if gui.Parent and not (czekaZapis and tip.Text == NAPIS_ZAPISU) then
			showTip(if czekaZapis then NAPIS_ZAPISU else nextTip())
		end
	end
end)

setProgress(0)
-- najpierw tło i części ekranu; domyślny ekran Robloxa znika dopiero potem (inaczej przez chwilę widać miasto z
-- samymi napisami — test Play 10.12)
-- (Karol 17.12) bez kafli ostrego tła: dociągają się w tle i nie opóźniają zejścia domyślnego ekranu
local czesci = {}
for _, g in { guiTlo, gui } do
	for _, d in g:GetDescendants() do
		if (d:IsA("ImageLabel") or d:IsA("ImageButton")) and not (kafle and d:IsDescendantOf(kafle)) then
			table.insert(czesci, d)
		end
	end
end
pcall(function() CP:PreloadAsync(czesci) end)
RF:RemoveDefaultLoadingScreen()
-- kafle zaraz po ekranie, przed zasobami gry (próba 17.12: w kolejce za ok. 1000 zasobami wczytały się po 8 s z 9)
local kafleWczytane = kafle == nil
if kafle then
	task.spawn(function()
		pcall(function() CP:PreloadAsync(kafle:GetChildren()) end)
		kafleWczytane = true
	end)
end

-- === Prawdziwe ładowanie: pierwszy widok gracza ===
local real = 0
local tProfil: number? = nil -- chwila, w której wiadomo, kto wchodzi (nowy czy wracający)
local tStart = os.clock()
task.spawn(function()
	if not game:IsLoaded() then game.Loaded:Wait() end
	local tk = os.clock()
	while not kafleWczytane and os.clock() - tk < 3 do task.wait(0.05) end -- (Karol 17.12) najpierw ostre tło
	-- nowy czy wracający? Serwer ustawia StanGraczaWczytany: false = zapis się wczytuje, true = gotowy, brak = bez zapisu
	local ja = Players.LocalPlayer
	local tp = os.clock()
	while os.clock() - tp < CZEKAJ_NA_PROFIL do
		local w = ja:GetAttribute("StanGraczaWczytany")
		if w == true or (w == nil and os.clock() - tp > BEZ_PROFILU_S) then break end
		czekaZapis = w == false and os.clock() - tp > NAPIS_ZAPISU_S
		task.wait(0.05)
	end
	czekaZapis = false
	tProfil = os.clock()
	local rasa = ja:GetAttribute("Race")
	local nowy = not (ja:GetAttribute("Class") and rasa)
	local korzenie = {}
	local function korzen(rodzic, nazwa)
		local o = rodzic and rodzic:FindFirstChild(nazwa)
		if o then table.insert(korzenie, o) end
	end
	local SG = game:GetService("StarterGui")
	table.insert(korzenie, game:GetService("MaterialService")) -- deski, bruk i cegła miasta (36 tekstur)
	if nowy then
		korzen(SG, "ClassSelect")
		korzen(RS, "WyborKlasyModele")
	else
		korzen(SG, "HUD")
		korzen(RS:FindFirstChild("KotyRasSwiat"), "Race_" .. tostring(rasa))
	end
	local assets = {}
	for _, k in korzenie do
		for _, d in k:GetDescendants() do
			if Z_TRESCIA[d.ClassName] then table.insert(assets, d) end
		end
	end
	local profil, gotowych, tw = os.clock() - tStart, 0, os.clock()
	if #assets > 0 then
		-- jedna lista: Roblox pobiera wiele plików naraz, a pasek liczy każdy gotowy plik
		pcall(function()
			CP:PreloadAsync(assets, function()
				gotowych += 1
				real = math.min(gotowych / #assets, 0.99)
			end)
		end)
	end
	real = 1
	print(("[Ladowanie] pierwszy widok (%s): %d obiektów w %.1f s, zapis gracza po %.1f s"):format(
		if nowy then "nowy gracz" else "powrót", #assets, os.clock() - tw, profil))
end)

-- === Krzywa "udawanego" postępu: kilka losowych przystanków, płynne zwalnianie między nimi ===
local curve = { { 0, 0 } }
local STEPS = 5
for i = 1, STEPS - 1 do
	local t = i / STEPS + (math.random() - 0.5) * 0.1
	local v = math.clamp(i / STEPS + (math.random() - 0.5) * 0.25, curve[#curve][2] + 0.03, 0.95)
	table.insert(curve, { t, v })
end
table.insert(curve, { 1, 1 })
local function fake(x)
	if x >= 1 then return 1 end
	for i = 2, #curve do
		local a, b = curve[i - 1], curve[i]
		if x <= b[1] then
			local u = (x - a[1]) / (b[1] - a[1])
			u = u * u * (3 - 2 * u) -- smoothstep: przyspiesza i zwalnia przy każdym przystanku
			return a[2] + (b[2] - a[2]) * u
		end
	end
	return 1
end

local t0, shown = os.clock(), 0
while shown < 1 do
	local dt = RunService.RenderStepped:Wait()
	-- limit MAX_REAL dopiero, gdy wiadomo, kto wchodzi (a po późnym zapisie jeszcze 6 s na pierwszy widok)
	local teraz = os.clock()
	local po = teraz - t0 > NAJDLUZEJ or (tProfil ~= nil and teraz > math.max(t0 + MAX_REAL, tProfil + 6))
	local gotowe = if po then 1 else real
	local target = math.min(gotowe, fake((os.clock() - t0) / MIN_DURATION))
	shown += (target - shown) * math.min(1, dt * 10)
	if target >= 1 and shown > 0.995 then shown = 1 end
	setProgress(shown)
end
task.wait(HOLD_AT_100)
Players.LocalPlayer:SetAttribute("LoadingDone", true) -- sygnał dla HUDClient
print(("[Ladowanie] ekran zamknięty po %.1f s (wczytane %d%%)"):format(os.clock() - tStart, math.floor(real * 100)))

for _, g in { guiTlo, gui } do
	local cg = Instance.new("CanvasGroup")
	cg.Size, cg.BackgroundTransparency = UDim2.fromScale(1, 1), 1
	cg.Parent = g
	for _, c in ipairs(g:GetChildren()) do if c ~= cg then c.Parent = cg end end
	TS:Create(cg, TweenInfo.new(0.6), { GroupTransparency = 1 }):Play()
end
task.wait(0.65)
gui:Destroy()
guiTlo:Destroy()
]==]
client.Parent = RF
CHS:SetWaypoint("Ekran ladowania: po")
return "OK: ReplicatedFirst.LoadingScreen + LoadingClient (Candy Sky)"
