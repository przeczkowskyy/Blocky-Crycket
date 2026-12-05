--[[
	WozHandlarzaClient — życie wozu handlarza na placu bazaru (D-202, Paweł 5.12.2026). Wóz z klocków buduje
	swiat/woz_handlarza/generuj.py → tools/studio_buduj.py (Workspace/WozHandlarza).

	- Ślepia w ciemnym okienku mrugają (czasem podwójnie), a źrenice wodzą za graczem.
	- Przy podejściu (bliżej niż 18 st) nad okienkiem wyskakuje komiksowy dymek „Pssst...” z cichym dźwiękiem;
	  następny dopiero po oddaleniu się i powrocie (najwyżej raz na 20 s).
	- E przy ladzie wozu otwiera okno sklepu za Robuxy (SklepRobuxClient słucha ReplicatedStorage.HUDButtonPressed
	  „Shop” — ten sam sygnał co przycisk Shop w HUD).
	Wszystko lokalne u gracza; części wozu są wspólne i ten skrypt ich nie przestawia na serwerze.
]]
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TS = game:GetService("TweenService")

local gracz = Players.LocalPlayer
local INK = Color3.fromRGB(34, 20, 26)
local FONT = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
local ZASIEG_PSST, ODEJSCIE, PRZERWA = 18, 26, 20
local SND_PSST = "rbxassetid://130378474223829" -- magiczne „dzyń” z okien losowania (zastępczo); docelowo szept

local woz: Instance? = nil
local czesci: { [string]: BasePart } = {}
local baza: { [string]: CFrame } = {}
local rozmiar: { [string]: Vector3 } = {}
local prompt: ProximityPrompt? = nil

local function znajdz(): boolean
	local w = workspace:FindFirstChild("WozHandlarza")
	if not w then
		return false
	end
	if w ~= woz then
		woz = w
		czesci, baza, rozmiar = {}, {}, {}
	end
	for _, n in { "Oko L", "Oko P", "Źrenica L", "Źrenica P", "Lada wozu" } do
		local p = czesci[n]
		if not (p and p.Parent) then
			local f = w:FindFirstChild(n, true)
			if f and f:IsA("BasePart") then
				czesci[n] = f
				baza[n] = f.CFrame
				rozmiar[n] = f.Size
			end
		end
	end
	return czesci["Lada wozu"] ~= nil
end

------------------------------------------------------------ E przy ladzie → okno sklepu
local function podepnijPrompt()
	local lada = czesci["Lada wozu"]
	if not lada or (prompt and prompt.Parent == lada) then
		return
	end
	local p = Instance.new("ProximityPrompt")
	p.Name = "SklepHandlarza"
	p.ActionText = "Shop"
	p.ObjectText = "Merchant"
	p.KeyboardKeyCode = Enum.KeyCode.E
	p.HoldDuration = 0
	p.MaxActivationDistance = 11
	p.RequiresLineOfSight = false
	p.Parent = lada
	p.Triggered:Connect(function()
		local pg = gracz:FindFirstChildOfClass("PlayerGui")
		local okno = pg and pg:FindFirstChild("SklepRobux")
		if okno and okno:IsA("ScreenGui") and okno.Enabled then
			return
		end
		local e = RS:FindFirstChild("HUDButtonPressed")
		if e and e:IsA("BindableEvent") then
			e:Fire("Shop")
		end
	end)
	prompt = p
end

------------------------------------------------------------ dymek „Pssst...”
local function psst()
	local lada = czesci["Lada wozu"]
	if not lada then
		return
	end
	local b = Instance.new("BillboardGui")
	b.Name = "Psst"
	b.Size = UDim2.fromScale(5, 2)
	b.StudsOffsetWorldSpace = Vector3.new(0, 3.6, 0)
	b.LightInfluence = 0
	b.AlwaysOnTop = true
	b.MaxDistance = 60
	b.Adornee = lada
	local dymek = Instance.new("Frame")
	dymek.AnchorPoint = Vector2.new(0.5, 0.5)
	dymek.Position = UDim2.fromScale(0.5, 0.5)
	dymek.Size = UDim2.fromScale(0, 0)
	dymek.BackgroundColor3 = Color3.fromRGB(255, 250, 236)
	dymek.Parent = b
	local rog = Instance.new("UICorner")
	rog.CornerRadius = UDim.new(0.5, 0)
	rog.Parent = dymek
	local obrys = Instance.new("UIStroke")
	obrys.Thickness = 3
	obrys.Color = INK
	obrys.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	obrys.Parent = dymek
	-- ogonek dymka (romb pod spodem)
	local ogon = Instance.new("Frame")
	ogon.AnchorPoint = Vector2.new(0.5, 0.5)
	ogon.Position = UDim2.fromScale(0.36, 0.98)
	ogon.Size = UDim2.fromScale(0.09, 0.22)
	ogon.Rotation = 45
	ogon.BackgroundColor3 = dymek.BackgroundColor3
	ogon.ZIndex = 0
	ogon.Parent = dymek
	local o2 = obrys:Clone()
	o2.Parent = ogon
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency = 1
	t.Size = UDim2.fromScale(0.86, 0.7)
	t.Position = UDim2.fromScale(0.07, 0.15)
	t.Text = "Pssst..."
	t.FontFace = FONT
	t.TextScaled = true
	t.TextColor3 = Color3.fromRGB(120, 60, 150)
	t.ZIndex = 2
	t.Parent = dymek
	local ts = Instance.new("UIStroke")
	ts.Thickness = 2
	ts.Color = INK
	ts.Parent = t
	b.Parent = lada
	TS:Create(dymek, TweenInfo.new(0.35, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Size = UDim2.fromScale(0.62, 0.62) }):Play()
	local d = Instance.new("Sound")
	d.SoundId = SND_PSST
	d.Volume = 0.35
	d.PlaybackSpeed = 0.8
	d.RollOffMaxDistance = 40
	d.Parent = lada
	d:Play()
	task.delay(2.4, function()
		TS:Create(dymek, TweenInfo.new(0.3), { BackgroundTransparency = 1 }):Play()
		TS:Create(t, TweenInfo.new(0.3), { TextTransparency = 1 }):Play()
		TS:Create(ts, TweenInfo.new(0.3), { Transparency = 1 }):Play()
		TS:Create(obrys, TweenInfo.new(0.3), { Transparency = 1 }):Play()
		TS:Create(ogon, TweenInfo.new(0.3), { BackgroundTransparency = 1 }):Play()
		TS:Create(o2, TweenInfo.new(0.3), { Transparency = 1 }):Play()
		task.wait(0.35)
		b:Destroy()
		d:Destroy()
	end)
end

------------------------------------------------------------ pętla: ślepia, źrenice, „Pssst”
local mrug = 0.0 -- 0 = otwarte, 1 = zamknięte
local nastepneMrugniecie = os.clock() + 2
local mrugaDo = -1.0
local podwojne = false
local blisko = false
local ostatniPsst = -math.huge
local odszukano = 0.0

RunService.Heartbeat:Connect(function()
	local teraz = os.clock()
	if teraz - odszukano > 1 then
		odszukano = teraz
		if znajdz() then
			podepnijPrompt()
		end
	end
	local lada = czesci["Lada wozu"]
	if not (lada and lada.Parent) then
		return
	end
	local ch = gracz.Character
	local hrp = ch and ch:FindFirstChild("HumanoidRootPart") :: BasePart?

	-- mruganie: krótko zamknięte, czasem podwójnie
	if teraz >= nastepneMrugniecie then
		mrugaDo = teraz + 0.16
		podwojne = math.random() < 0.3
		nastepneMrugniecie = teraz + 1.8 + math.random() * 3
	end
	if teraz < mrugaDo then
		mrug = 1
	elseif podwojne and teraz < mrugaDo + 0.12 then
		mrug = 0
	elseif podwojne and teraz < mrugaDo + 0.26 then
		mrug = 1
	else
		mrug = 0
		if teraz > mrugaDo + 0.26 then
			podwojne = false
		end
	end
	for _, s in { "L", "P" } do
		local oko, zr = czesci["Oko " .. s], czesci["Źrenica " .. s]
		if oko and oko.Parent then
			local r = rozmiar["Oko " .. s]
			oko.Size = Vector3.new(r.X, math.max(r.Y * (1 - 0.88 * mrug), 0.03), r.Z)
		end
		if zr and zr.Parent then
			zr.Transparency = if mrug > 0.5 then 1 else 0
			-- źrenica wodzi za graczem (w płaszczyźnie okienka)
			local b = baza["Źrenica " .. s]
			local przes = Vector3.zero
			if hrp then
				local lok = b:PointToObjectSpace(hrp.Position + Vector3.new(0, 1.5, 0))
				local kier = Vector2.new(lok.X, lok.Y)
				if kier.Magnitude > 0.01 then
					kier = kier.Unit
				end
				przes = Vector3.new(math.clamp(kier.X, -1, 1) * 0.13, math.clamp(kier.Y, -1, 1) * 0.04, 0)
			end
			zr.CFrame = b * CFrame.new(przes)
		end
	end

	-- „Pssst...” przy podejściu
	if hrp then
		local d = (hrp.Position - lada.Position).Magnitude
		if not blisko and d < ZASIEG_PSST then
			blisko = true
			if teraz - ostatniPsst > PRZERWA then
				ostatniPsst = teraz
				psst()
			end
		elseif blisko and d > ODEJSCIE then
			blisko = false
		end
	end
end)
