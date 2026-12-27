--!nonstrict
-- Kocia armia: stała część miejsca (uruchamia wdroz.py w trybie edycji). Kuchnia, zderzenia, światło, postać, ustawienia.
--[[ZASOBY]]
local RS, L = game:GetService("ReplicatedStorage"), game:GetService("Lighting")
local StarterPlayer, StarterGui = game:GetService("StarterPlayer"), game:GetService("StarterGui")
local SP = StarterPlayer:FindFirstChildOfClass("StarterPlayerScripts")
local kopia = SP.Armia.DaneModeli:Clone()
kopia.Parent = RS
local DM = require(kopia)
kopia:Destroy()
local S = RS.ArmiaModele.Siatki
local V3, CF, ANG, pi = Vector3.new, CFrame.new, CFrame.Angles, math.pi
local function url(n) return "rbxassetid://" .. string.format("%d", Z[n]) end
local los = Random.new(20261227)

local stara = workspace:FindFirstChild("Kuchnia")
if stara then stara:Destroy() end
for _, n in { "Baseplate", "SpawnLocation" } do local x = workspace:FindFirstChild(n); if x then x:Destroy() end end
local K = Instance.new("Folder"); K.Name = "Kuchnia"; K:SetAttribute("Wygenerowane", true)
local function folder(n) local f = Instance.new("Folder"); f.Name, f.Parent = n, K; return f end
local fMeble, fTory, fRzeczy, fZderz, fPlansza = folder("Meble"), folder("Tory"), folder("Rzeczy"), folder("Zderzenia"), folder("Pokoj")

-- jedna rzecz z kuchni; obrot w radianach (pi = przodem do gracza)
local function rzecz(id, x, y, z, obrot, s, o)
	o = o or {}
	local d = DM.kuchnia[id].cz.Rzecz
	local p = S[d[1]]:Clone()
	s = s or 1
	p.Name = id
	p.Size = V3(d[5], d[6], d[7]) * s
	p.CFrame = CF(x, y, z) * ANG(0, obrot or 0, 0) * CF(V3(d[2], d[3], d[4]) * s) * ANG(0, pi, 0)
	p.CastShadow = o.cien ~= false
	p.CanCollide = o.twarde == true
	p.Parent = o.rodzic or fRzeczy
	return p
end
local function klocek(n, rozmiar, cf, rodzic, o)
	local p = Instance.new("Part")
	p.Name, p.Size, p.CFrame, p.Anchored, p.CanTouch, p.CanQuery = n, rozmiar, cf, true, false, false
	p.TopSurface, p.BottomSurface, p.Material = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth, Enum.Material.SmoothPlastic
	p.CastShadow = false
	for k, v in o or {} do (p :: any)[k] = v end
	p.Parent = rodzic
	return p
end
-- gładki krążek jednego koloru
local function krag(srednica: number, gr: number, kolor: Color3, cf: CFrame, rodzic)
	local p = S.krag:Clone()
	p.Name, p.Size, p.Color, p.CFrame, p.Parent = "krag", V3(srednica, gr, srednica), kolor, cf, rodzic
	return p
end
local function tekstura(p, obraz, sciana, plytka, o)
	local t = Instance.new("Texture")
	t.Texture, t.Face, t.StudsPerTileU, t.StudsPerTileV = url(obraz), sciana, plytka, plytka
	for k, v in o or {} do (t :: any)[k] = v end
	t.Parent = p
end
local TOP, FRONT, BACK, LEFT, RIGHT = Enum.NormalId.Top, Enum.NormalId.Front, Enum.NormalId.Back, Enum.NormalId.Left, Enum.NormalId.Right
local X, ZP, ZT, WYS = 356, -268, 176, 250 -- pół szerokości, ściana z szafkami, ściana za stołem, wysokość

-- podłoga i ściany
local pod = klocek("Podloga", V3(X * 2, 4, ZT - ZP), CF(0, -2, (ZT + ZP) / 2), fPlansza, { CanCollide = true, Color = Color3.fromRGB(246, 226, 196) })
tekstura(pod, "podloga", TOP, 56)
local kolorS = Color3.fromRGB(255, 226, 200)
local s1 = klocek("ScianaPrzod", V3(X * 2, WYS, 4), CF(0, WYS / 2, ZP - 2), fPlansza, { Color = kolorS })
tekstura(s1, "tapeta", BACK, 72)
local s2 = klocek("ScianaTyl", V3(X * 2, WYS, 4), CF(0, WYS / 2, ZT + 2), fPlansza, { Color = kolorS })
tekstura(s2, "tapeta", FRONT, 72)
local s3 = klocek("ScianaL", V3(4, WYS, ZT - ZP), CF(-X - 2, WYS / 2, (ZT + ZP) / 2), fPlansza, { Color = kolorS })
tekstura(s3, "tapeta", RIGHT, 72)
local s4 = klocek("ScianaP", V3(4, WYS, ZT - ZP), CF(X + 2, WYS / 2, (ZT + ZP) / 2), fPlansza, { Color = kolorS })
tekstura(s4, "tapeta", LEFT, 72)
klocek("Sufit", V3(X * 2, 4, ZT - ZP), CF(0, WYS + 2, (ZT + ZP) / 2), fPlansza, { Color = Color3.fromRGB(255, 246, 232) })
local plytki = klocek("Plytki", V3(512, 46, 1), CF(0, 109, ZP + 0.4), fPlansza, { Color = Color3.fromRGB(255, 250, 240) })
tekstura(plytki, "sciana", BACK, 46)
-- listwy przy podłodze
for _, q in { { V3(X * 2, 9, 2), CF(0, 4.5, ZT - 1) }, { V3(2, 9, ZT - ZP), CF(-X + 1, 4.5, (ZT + ZP) / 2) }, { V3(2, 9, ZT - ZP), CF(X - 1, 4.5, (ZT + ZP) / 2) } } do
	klocek("Listwa", q[1], q[2], fPlansza, { Color = Color3.fromRGB(255, 252, 244) })
end

-- szafki: spiżarnia na końcu każdego toru
for i = 1, 8 do rzecz("sciana", (i - 4.5) * 64, 0, -224, pi, 1, { rodzic = fMeble }) end
for _, i in { 1, 2, 7, 8 } do rzecz("gorna", (i - 4.5) * 64, 132, ZP + 26.6, pi, 1, { rodzic = fMeble }) end
rzecz("okno", 0, 122, ZP + 3.4, pi, 1, { rodzic = fMeble })
rzecz("zegar", 113, 196, ZP + 3, pi, 1, { rodzic = fMeble })
rzecz("piekarnik", -307, 0, ZP + 62, pi, 1, { rodzic = fMeble })
rzecz("lodowka", 307, 0, ZP + 71, pi, 1, { rodzic = fMeble })
rzecz("polka", -X + 10.5, 92, -120, pi / 2 + pi, 1, { rodzic = fMeble })
rzecz("polka", X - 10.5, 92, -90, -pi / 2 + pi, 1, { rodzic = fMeble })
rzecz("polka", -X + 10.5, 92, 40, pi / 2 + pi, 1, { rodzic = fMeble })
rzecz("stol", 0, 0, 130, 0, 1, { rodzic = fMeble })
rzecz("krzeslo", -190, 0, 128, -pi / 2, 1, { rodzic = fMeble })
rzecz("krzeslo", 190, 0, 132, pi / 2, 1, { rodzic = fMeble })

-- tory: płytki, ogrodzenie z rzeczy kuchennych, dywan i brama przy domu
local PLOT = { "linijka", "olowek", "lyzka", "slomka" }
for i = 1, 8 do
	local x0 = (i - 4.5) * 64
	local t = klocek("Tor" .. i, V3(30, 0.3, 224), CF(x0, 0.15, -112), fTory, { CanCollide = true, Color = Color3.fromRGB(150, 224, 210) })
	tekstura(t, "tor", TOP, 30)
	for bok = -1, 1, 2 do
		for k = 0, 4 do
			rzecz(PLOT[(i * 2 + k + (if bok > 0 then 1 else 0)) % 4 + 1], x0 + bok * 16.8, 0, -20.6 - 41 * k, if (i + k) % 2 == 0 then 0 else pi, 1, { rodzic = fTory, cien = false })
		end
	end
	rzecz("dywan", x0, 0, 26, 0, 1.12, { rodzic = fTory, cien = false })
	for _, q in { { 19.55, 0.49, "#FF6F8E" }, { 17.5, 0.54, "#FFE1E8" }, { 16.35, 0.592, "#FF8FA8" } } do krag(q[1] * 2, q[2], Color3.fromHex(q[3]), CF(x0, q[2] / 2, 26), fTory) end
	local b = rzecz("brama", x0, 0, 2, 0, 1, { rodzic = fTory })
	b:SetAttribute("Tor", i)
	b.Name = "Brama" .. i
end

-- wielkie rzeczy między torami: każda przerwa inna, zawsze przodem do gracza
local DUZE = { { "platki", 1.75 }, { "mleko", 1.7 }, { "puszka_psia", 1.75 }, { "klebek", 1.5 }, { "kubek", 1.8 }, { "jablko", 1.7 }, { "ciastka", 1.6 }, { "ser", 1.7 }, { "myszka", 1.45 }, { "miska", 1.4 }, { "klebek2", 1.7 }, { "nakretki", 1.7 }, { "osc", 1.5 } }
local nr = 0
for i = 0, 8 do
	local x = -256 + i * 64
	for k = 0, 4 do
		nr += 1
		local d = DUZE[(nr * 5 + i * 3) % #DUZE + 1]
		local s = d[2] * los:NextNumber(0.9, 1.12)
		local wx = x + los:NextNumber(-3, 3) + (if i == 0 then -4 elseif i == 8 then 4 else 0)
		rzecz(d[1], wx, 0, -26 - k * 40 + los:NextNumber(-5, 5), pi + los:NextNumber(-0.5, 0.5), s, {})
	end
end
-- na blacie, półkach i stole
for i, q in { { "mleko", -240, 1.6 }, { "platki", -196, 1.7 }, { "jablko", -150, 1.7 }, { "kubek", -118, 1.7 }, { "ciastka", 116, 1.8 }, { "platki", 158, 1.8 }, { "puszka_psia", 200, 1.7 }, { "mleko", 238, 1.7 } } do
	rzecz(q[1], q[2], 87, ZP + 16, pi + (i % 3 - 1) * 0.3, q[3], {})
end
-- przy ścianach w głębi domu: miejsca do biegania między torami
for _, q in { { "szczotka", -276, 40, 0.4, 1.7 }, { "klebek", 282, 30, 2, 2 }, { "miska", -278, 74, 0, 1.7 }, { "puszka_psia", 284, 76, -0.4, 2 } } do
	rzecz(q[1], q[2], 0, q[3], q[4], q[5], {})
end
-- dwie tablice na promenadzie: najlepsi i kod
for n, x in { -64, 64 } do
	local p = rzecz("tablica", x, 0, 88, 0, 1, {})
	p.Name = "Tablica" .. n
end

-- niewidzialne ściany: gracz biega po domu, promenadzie i własnym torze
local function mur(rozmiar, cf) klocek("Mur", rozmiar, cf, fZderz, { CanCollide = true, Transparency = 1 }) end
mur(V3(560, 60, 2), CF(0, 30, 97))
for bok = -1, 1, 2 do mur(V3(2, 60, 100), CF(bok * 266, 30, 48)) end
for i = 1, 8 do
	local x0 = (i - 4.5) * 64
	for bok = -1, 1, 2 do mur(V3(1.5, 60, 224), CF(x0 + bok * 16.4, 30, -112)) end
	mur(V3(32, 60, 1.5), CF(x0, 30, -218))
end
for i = 0, 8 do mur(V3(if i == 0 or i == 8 then 24 else 31.4, 60, 1.5), CF(-256 + i * 64 + (if i == 0 then -4 elseif i == 8 then 4 else 0), 30, -0.8)) end
K.Parent = workspace

------------------------------------------------------------------ światło
for _, x in L:GetChildren() do if not x:IsA("Sky") then x:Destroy() end end
L.ClockTime, L.GeographicLatitude = 13.4, 22
L.Brightness, L.ExposureCompensation = 2.3, 0.05
L.Ambient, L.OutdoorAmbient = Color3.fromRGB(150, 140, 146), Color3.fromRGB(150, 140, 146)
L.EnvironmentDiffuseScale, L.EnvironmentSpecularScale = 0.55, 0.45
L.ShadowSoftness = 0.45
L.ColorShift_Top = Color3.fromRGB(255, 236, 206)
local cc = Instance.new("ColorCorrectionEffect")
cc.Name, cc.Saturation, cc.Contrast, cc.Brightness, cc.TintColor, cc.Parent = "Barwa", 0.14, 0.06, 0.01, Color3.fromRGB(255, 250, 244), L
local bl = Instance.new("BloomEffect")
bl.Name, bl.Intensity, bl.Size, bl.Threshold, bl.Parent = "Poswiata", 0.45, 22, 1.35, L

------------------------------------------------------------------ postać i ustawienia
local stary = StarterPlayer:FindFirstChild("StarterCharacter")
if stary then stary:Destroy() end
local M = Instance.new("Model"); M.Name = "StarterCharacter"
local hrp = Instance.new("Part")
hrp.Name, hrp.Size, hrp.Transparency, hrp.CanCollide, hrp.CanQuery, hrp.CastShadow = "HumanoidRootPart", V3(2, 2, 1), 1, true, false, false
hrp.TopSurface, hrp.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
hrp.CustomPhysicalProperties = PhysicalProperties.new(1, 0, 0, 100, 1)
local PS = game:GetService("PhysicsService")
pcall(function() PS:RegisterCollisionGroup("Koty") end)
PS:CollisionGroupSetCollidable("Koty", "Koty", false)
hrp.CollisionGroup = "Koty"
hrp.Parent = M
local h = Instance.new("Humanoid")
h.RigType, h.HipHeight, h.RequiresNeck, h.BreakJointsOnDeath, h.UseJumpPower, h.JumpHeight, h.WalkSpeed = Enum.HumanoidRigType.R15, 1, false, false, false, 9, 26
h.DisplayDistanceType, h.HealthDisplayType, h.NameOcclusion = Enum.HumanoidDisplayDistanceType.None, Enum.HumanoidHealthDisplayType.AlwaysOff, Enum.NameOcclusion.NoOcclusion
h.Parent = M
M.PrimaryPart = hrp
M.Parent = StarterPlayer
local SCS = StarterPlayer:FindFirstChildOfClass("StarterCharacterScripts")
for _, q in { { SCS, "Animate", "LocalScript" }, { SCS, "Health", "Script" }, { SP, "RbxCharacterSounds", "LocalScript" } } do
	local x = q[1]:FindFirstChild(q[2])
	if not x then x = Instance.new(q[3]); x.Name = q[2]; x.Parent = q[1] end
	x.Source = "-- celowo puste: zastępuje domyślny skrypt Robloxa\n"
end
local w = {}
local function ustaw(o, k, v)
	local ok, b = pcall(function() o[k] = v end)
	if not ok then table.insert(w, k .. ": " .. string.sub(tostring(b), 1, 80)) end
end
ustaw(StarterPlayer, "LoadCharacterAppearance", false)
ustaw(StarterPlayer, "EnableMouseLockOption", false)
ustaw(StarterPlayer, "AutoJumpEnabled", false)
ustaw(StarterPlayer, "CharacterUseJumpPower", false)
ustaw(StarterPlayer, "CameraMaxZoomDistance", 62)
ustaw(StarterPlayer, "CameraMinZoomDistance", 16)
ustaw(StarterPlayer, "NameDisplayDistance", 0)
ustaw(StarterPlayer, "HealthDisplayDistance", 0)
ustaw(StarterGui, "ScreenOrientation", Enum.ScreenOrientation.LandscapeSensor)
ustaw(StarterGui, "ShowDevelopmentGui", true)
ustaw(workspace, "StreamingEnabled", false)
ustaw(game:GetService("Players"), "CharacterAutoLoads", false)
ustaw(game:GetService("Players"), "RespawnTime", 1)
ustaw(game:GetService("SoundService"), "DefaultListenerLocation", Enum.ListenerLocation.Camera)
local n = 0
for _, x in K:GetDescendants() do if x:IsA("BasePart") then n += 1 end end
return string.format("części %d; streaming %s; nieudane: %s", n, tostring(workspace.StreamingEnabled), table.concat(w, " | "))
