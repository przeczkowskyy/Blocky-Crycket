--!strict
--[[
	HighlightySaliWyboru — obrysy sali wyboru klasy tylko wtedy, gdy kamera jest przy sali (agent Karola, 28.11.2026,
	lista Pawła z 28.11 i uwaga przy D-172).

	Silnik rysuje naraz najwyżej 31 obiektów Highlight. Sala wyboru klasy (Workspace/WyborKlasy, swiat/wybor_klasy,
	tools/studio/deploy_classselect.py --obrysy) ma ich 17 i były włączone także wtedy, gdy gracz jest w miasteczku albo
	w lesie i sali nie widzi — zabierały limit obrysom w grze (kot i pet gracza, plansza mistrza gier). Tu, tylko u gracza:
	gdy kamera jest dalej niż ZAPAS studów od skrzynki sali, włączone Highlighty sali gasną (atrybut WylaczonyPozaSala),
	a gdy kamera wraca, zapalają się dokładnie te same. Wyglądu obrysów (kolor, przezroczystość) i tekstur sali skrypt nie
	zmienia; Highlighty dodane później (np. przez ClassSelectClient) też są objęte. Bez sali w Workspace nic nie robi.
]]

local RunService = game:GetService("RunService")

local NAZWA_SALI = "WyborKlasy"
local ZAPAS = 60 -- studów poza skrzynką sali, w których obrysy jeszcze świecą
local CO_ILE = 0.5 -- s między sprawdzeniami
local ATRYBUT = "WylaczonyPozaSala"

local sala: Instance? = nil
local srodek, polowa = Vector3.zero, Vector3.zero
local blisko: boolean? = nil

local function skrzynka(s: Instance)
	if s:IsA("Model") then
		local cf, rozmiar = s:GetBoundingBox()
		return cf.Position, rozmiar / 2
	end
	local mn, mx = Vector3.one * math.huge, -Vector3.one * math.huge
	for _, d in ipairs(s:GetDescendants()) do
		if d:IsA("BasePart") then
			mn = mn:Min(d.Position)
			mx = mx:Max(d.Position)
		end
	end
	if mn.X > mx.X then
		return Vector3.zero, Vector3.zero
	end
	return (mn + mx) / 2, (mx - mn) / 2
end

local function ustaw(h: Highlight, wlacz: boolean)
	if wlacz then
		if h:GetAttribute(ATRYBUT) then
			h:SetAttribute(ATRYBUT, nil)
			h.Enabled = true
		end
	elseif h.Enabled then
		h:SetAttribute(ATRYBUT, true)
		h.Enabled = false
	end
end

local function przelacz(wlacz: boolean)
	if not sala then
		return
	end
	for _, d in ipairs((sala :: Instance):GetDescendants()) do
		if d:IsA("Highlight") then
			ustaw(d, wlacz)
		end
	end
end

local function podepnij(s: Instance)
	sala = s
	srodek, polowa = skrzynka(s)
	blisko = nil
	s.DescendantAdded:Connect(function(d)
		if d:IsA("Highlight") and blisko == false then
			task.defer(ustaw, d, false)
		end
		if d:IsA("BasePart") and polowa == Vector3.zero then
			srodek, polowa = skrzynka(s)
		end
	end)
end

local s0 = workspace:FindFirstChild(NAZWA_SALI)
if s0 then
	podepnij(s0)
end
workspace.ChildAdded:Connect(function(c)
	if c.Name == NAZWA_SALI then
		podepnij(c)
	end
end)

local czas = 0
RunService.Heartbeat:Connect(function(dt)
	czas += dt
	if czas < CO_ILE or not sala or not sala.Parent then
		return
	end
	czas = 0
	local kam = workspace.CurrentCamera
	if not kam then
		return
	end
	local d = (kam.CFrame.Position - srodek):Abs() - polowa
	local nowe = math.max(d.X, d.Y, d.Z) <= ZAPAS
	if nowe ~= blisko then
		blisko = nowe
		przelacz(nowe)
	end
end)
