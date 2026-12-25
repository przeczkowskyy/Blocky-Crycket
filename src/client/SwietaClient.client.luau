--[[
	SwietaClient — świąteczne wydarzenie (Karol 24.12.2026, D-335): pada śnieg, na placu miasta stoi choinka, postacie
	noszą czapki Mikołaja. Tylko u klienta i tylko wygląd; daty i natężenie: Shared/Swieta, bryły: SwietaModele.
	Po dacie końca (także w trakcie gry) wszystko znika samo. Nie zmienia Lighting ani cudzych obiektów na stałe:
	na czas świąt chowa tylko nakrycia głowy postaci zbudowanych u tego samego klienta.

	Atrybuty folderu Workspace/Swieta dla prób: Czynne, Snieg (płatki na sekundę), PodDachem, Czapki, Czesci.
]]
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Swieta = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Swieta"))
if not Swieta.czynne() then
	return
end
local Modele = require(script.Parent:WaitForChild("SwietaModele"))

local gracz = Players.LocalPlayer
local folder = Instance.new("Folder")
folder.Name = "Swieta"
folder:SetAttribute("Czynne", true)
folder.Parent = workspace

local polaczenia: { RBXScriptConnection } = {}
local schowane: { BasePart } = {}

------------------------------------------------------------------ ŚNIEG
local chmura = Instance.new("Part")
chmura.Name = "ChmuraSniegu"
chmura.Size = Vector3.new(Swieta.SNIEG.pole, 1, Swieta.SNIEG.pole)
chmura.Transparency = 1
chmura.Anchored = true
chmura.CanCollide = false
chmura.CanTouch = false
chmura.CanQuery = false
chmura.CastShadow = false
chmura.Parent = folder

local function platki(nazwa: string, od: number, do_: number, predkosc: NumberRange): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Name = nazwa
	e.Texture = "rbxasset://textures/smallWhiteCircle.png" -- pełne białe kółko z samego Roblox (poświaty z particles/ w dzień nie widać)
	e.Color = ColorSequence.new(Color3.new(1, 1, 1))
	e.LightEmission = 0.1
	e.LightInfluence = 0
	e.Brightness = 1.6
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, od, (do_ - od) / 2), NumberSequenceKeypoint.new(1, od, (do_ - od) / 2) })
	e.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.08, 0.05), NumberSequenceKeypoint.new(0.88, 0.05), NumberSequenceKeypoint.new(1, 1),
	})
	e.EmissionDirection = Enum.NormalId.Bottom
	e.Shape = Enum.ParticleEmitterShape.Box
	e.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
	e.SpreadAngle = Vector2.new(14, 14)
	e.Speed = predkosc
	e.Acceleration = Vector3.new(0.5, 0, 0.25) -- lekki wiatr
	e.Lifetime = NumberRange.new(5, 6.5)
	e.Rate = 0
	e.Parent = chmura
	return e
end
local duze = platki("Duze", 0.24, 0.37, NumberRange.new(5.5, 7))
local male = platki("Male", 0.15, 0.27, NumberRange.new(6, 8.5))

local function niskaJakosc(): boolean
	local ok, q = pcall(function()
		return (UserSettings():GetService("UserGameSettings") :: any).SavedQualityLevel.Value
	end)
	return ok and q >= 1 and q <= 3
end

-- dach: nad głową i nad co najmniej trzema z czterech punktów wokół jest coś widocznego (same korony drzew to nie dach)
local promien = RaycastParams.new()
promien.FilterType = Enum.RaycastFilterType.Exclude
local function podDachem(p: Vector3): boolean
	local cos = gracz.Character
	promien.FilterDescendantsInstances = if cos then { cos, folder } else { folder }
	local ile = 0
	for i, q in { Vector3.zero, Vector3.new(5, 0, 0), Vector3.new(-5, 0, 0), Vector3.new(0, 0, 5), Vector3.new(0, 0, -5) } do
		local r = workspace:Raycast(p + q + Vector3.new(0, 3, 0), Vector3.new(0, 60, 0), promien)
		if r and r.Instance.Transparency < 0.9 then
			ile += 1
		elseif i == 1 then
			return false
		end
	end
	return ile >= 4
end

local mnoznik, dach, nastepnySprawdz = -1, false, 0
local podDachemRazy = 0 -- ile sprawdzeń z rzędu (co 0,5 s) gracz jest pod dachem
local function snieg(teraz: number)
	local kam = workspace.CurrentCamera
	if not kam then
		return
	end
	local srodek = kam.Focus.Position
	if (srodek - kam.CFrame.Position).Magnitude > 60 then
		srodek = kam.CFrame.Position + kam.CFrame.LookVector * 20
	end
	-- chmura wyprzedza spojrzenie, żeby przy biegu śnieg padał też przed graczem
	local przod = kam.CFrame.LookVector * Vector3.new(1, 0, 1)
	chmura.CFrame = CFrame.new(srodek + (if przod.Magnitude > 0.1 then przod.Unit * 14 else Vector3.zero) + Vector3.new(0, Swieta.SNIEG.wysoko, 0))
	if teraz < nastepnySprawdz then
		return
	end
	nastepnySprawdz = teraz + 0.5
	local ile = Swieta.ileSniegu(srodek)
	dach = ile > 0 and podDachem(srodek)
	if dach then
		ile = 0
		podDachemRazy += 1
		-- płatki wypuszczone przed wejściem żyją jeszcze parę sekund i spadałyby do środka budynku; samo przejście pod
		-- bramą albo daszkiem (jedno sprawdzenie) niczego nie gasi
		if podDachemRazy == 2 then
			duze:Clear()
			male:Clear()
		end
	else
		podDachemRazy = 0
	end
	if UserInputService.PreferredInput == Enum.PreferredInput.Touch then
		ile *= Swieta.SNIEG.telefon
	end
	if niskaJakosc() then
		ile *= Swieta.SNIEG.niska
	end
	if ile ~= mnoznik then
		mnoznik = ile
		duze.Rate = Swieta.SNIEG.duze * ile
		male.Rate = Swieta.SNIEG.male * ile
		folder:SetAttribute("Snieg", math.round((Swieta.SNIEG.duze + Swieta.SNIEG.male) * ile))
	end
	folder:SetAttribute("PodDachem", dach)
end

------------------------------------------------------------------ CHOINKA
local choinka, swiatelka = Modele.choinka(CFrame.new(Swieta.CHOINKA) * CFrame.Angles(0, math.rad(Swieta.CHOINKA_OBROT), 0))
folder:SetAttribute("Czesci", #choinka:GetChildren())

local grupa = -1
local function miganie(teraz: number)
	local kam = workspace.CurrentCamera
	local blisko = kam ~= nil and (kam.CFrame.Position - Swieta.CHOINKA).Magnitude < Swieta.CHOINKA_WIDAC
	local rodzic = if blisko then folder else nil
	if choinka.Parent ~= rodzic then
		choinka.Parent = rodzic
	end
	-- co 0,45 s gaśnie następna z trzech grup światełek
	local g = math.floor(teraz / 0.45) % 3
	if blisko and g ~= grupa then
		grupa = g
		for _, p in swiatelka do
			p.Transparency = if p:GetAttribute("Grupa") == g then 0.72 else 0
		end
	end
end

------------------------------------------------------------------ CZAPKI
local CHOWANE = { "^Kapelusz", "^Beret", "^Gogle", "^Helm" } -- nakrycia, które czapka zastępuje
local ZOSTAW = "Kapelusz stozek" -- mag zostaje w swoim spiczastym kapeluszu
local ubrane: { [BasePart]: boolean } = {}

local function ubierz(glowa: Instance)
	if not (glowa:IsA("BasePart") and glowa.Name == "Head" and glowa.Transparency >= 1) or ubrane[glowa] then
		return
	end
	ubrane[glowa] = true
	task.delay(0.5, function() -- bryły kowala dochodzą z serwera po kości
		if not glowa:IsDescendantOf(workspace) or glowa:FindFirstChild(ZOSTAW) or not glowa:FindFirstChild("Nos") then
			return
		end
		local czapka = Modele.czapka(glowa)
		if not czapka or not folder.Parent then
			return
		end
		for _, p in glowa:GetChildren() do
			for _, wzor in CHOWANE do
				if p:IsA("BasePart") and p.Name:match(wzor) then
					p.Transparency = 1
					table.insert(schowane, p)
				end
			end
		end
		czapka.Parent = glowa
		folder:SetAttribute("Czapki", (folder:GetAttribute("Czapki") or 0) + 1)
	end)
end

local function pilnuj(kontener: Instance)
	table.insert(polaczenia, kontener.DescendantAdded:Connect(ubierz))
	for _, d in kontener:GetDescendants() do
		ubierz(d)
	end
end
for _, nazwa in { "NpcLokalni", "KowalProba" } do -- postacie bazaru (budowane u klienta) i kowal (z serwera)
	task.spawn(function()
		local k = workspace:WaitForChild(nazwa, 60)
		if k and folder.Parent then
			pilnuj(k)
		end
	end)
end

------------------------------------------------------------------ PĘTLA I KONIEC WYDARZENIA
local nastepny = 0
local petla: RBXScriptConnection
petla = RunService.Heartbeat:Connect(function()
	local teraz = os.clock()
	if teraz < nastepny then
		return
	end
	nastepny = teraz + 0.1
	if not Swieta.czynne() or folder:GetAttribute("Koniec") then -- Koniec: tylko próba sprzątania (tools/proba_swieta.py)
		petla:Disconnect()
		for _, p in polaczenia do
			p:Disconnect()
		end
		for glowa in ubrane do
			local c = glowa:FindFirstChild("CzapkaMikolaja")
			if c then
				c:Destroy()
			end
		end
		for _, p in schowane do
			p.Transparency = 0
		end
		choinka:Destroy()
		folder:Destroy()
		return
	end
	snieg(teraz)
	miganie(teraz)
end)
