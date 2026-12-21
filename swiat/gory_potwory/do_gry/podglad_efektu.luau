--[[
	Podgląd efektu Gór w trybie Edit, klatka po klatce (bez Play): stawia potwora i cel w zagrodzie szkicu pasa,
	odpala jeden efekt z EfektyGor.luau i przewija go do chwili T.

	Uruchamianie: wkleić do execute_luau (Edit) z podmienionym wierszem USTAW, potem zrzut screen_capture z kamerą
	zwróconą w wyniku. Sprzątanie: USTAW.usun = true (kontener Workspace/GoryEfektyPodglad nie może zostać w miejscu).

	rodzaj = "wybuch" | "pocisk"; nazwa z EfektyGor; kto = potwór (źródło pocisku); t = sekundy od startu efektu.
]]
local USTAW = { rodzaj = "wybuch", nazwa = "zaspa", kto = "kopczyk_wichrow", t = 0.5, usun = false } --USTAW

local RS = game:GetService("ReplicatedStorage")
local stary = workspace:FindFirstChild("GoryEfektyPodglad")
if stary then
	if not stary:GetAttribute("Wygenerowane") then
		return "STOP: Workspace/GoryEfektyPodglad nie jest nasz"
	end
	stary:Destroy()
end
if USTAW.usun then
	return "usunięte"
end
local K = Instance.new("Folder")
K.Name = "GoryEfektyPodglad"
K:SetAttribute("Wygenerowane", true)
K.Parent = workspace

local baza = RS:FindFirstChild("GoryPotwory")
local Efekty = require(workspace.TestWalki2.Moduly.Efekty3D)
local EG = require(baza.EfektyGor:Clone()) -- kopia: require w Edit pamięta starą wersję modułu
EG.zarejestruj(Efekty)

-- zagroda pierwszego barana na szkicu pasa
local X, Z = 5568, -711.5
local par = RaycastParams.new()
par.FilterType = Enum.RaycastFilterType.Include
par.FilterDescendantsInstances = { workspace:FindFirstChild("GoryPasSzkic") }
local traf = workspace:Raycast(Vector3.new(X, 60, Z), Vector3.new(0, -120, 0), par)
local Y = if traf then traf.Position.Y else 0

local function postaw(szablon: Model, x: number, obrot: number): Model
	local m = szablon:Clone()
	m.Parent = K
	local cf, rozm = m:GetBoundingBox()
	m:PivotTo(m:GetPivot() + Vector3.new(x - cf.Position.X, Y - (cf.Position.Y - rozm.Y / 2), Z - cf.Position.Z))
	m:PivotTo(CFrame.new(m:GetPivot().Position) * CFrame.Angles(0, obrot, 0) * m:GetPivot().Rotation)
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") then
			p.Anchored = true
		end
	end
	return m
end

local potwor = postaw(baza.Aktorzy[USTAW.kto], X + 7, math.rad(-90))
local bohater = workspace.TestWalki2.Aktorzy:FindFirstChild("mag") or workspace.TestWalki2.Aktorzy:FindFirstChild("wojownik")
local cel = postaw(bohater, X - 7, math.rad(90))

local fx = Efekty.nowe(K, nil)
local function srodek(m: Model): Vector3
	local cf = m:GetBoundingBox()
	return cf.Position
end
local opis
if USTAW.rodzaj == "pocisk" then
	local zrodlo = srodek(potwor) + Vector3.new(-2, 1, 0)
	fx:pocisk(USTAW.nazwa, zrodlo, srodek(cel), USTAW.czas or 0.55, { grot = USTAW.grot or 0.5, naKoniec = function() end })
	opis = "pocisk"
else
	fx:wybuch(USTAW.nazwa, srodek(if USTAW.naSiebie then potwor else cel), USTAW.skala or 1)
	opis = "wybuch"
end
local n = math.floor(USTAW.t * 60 + 0.5)
for _ = 1, n do
	fx:krok(1 / 60)
end
return string.format("%s %s t=%.2f · części efektu: %d · ziemia y=%.2f · kamera [%d, %.1f, %.1f] patrzy [%d, %.1f, %.1f]", opis, USTAW.nazwa, USTAW.t,
	fx.utworzono, Y, X, Y + 7, Z + 24, X, Y + 3, Z)
