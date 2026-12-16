--[[
	KrolPortalu — król przy gnieździe portalu po pierwszym bossie (D-292, Karol 16.12.2026: „po pokonaniu pierwszego
	bossa król znów się pojawia i wskazuje gniazdo portalu, gdzie wkłada się Forest Gem”). Script, RunContext = Client,
	w kontenerze Workspace/Poradnik (osobno od KlientPoradnika — ten po końcu poradnika sprząta swoje GUI; król portalu
	czeka też na graczy, którzy poradnik skończyli dawno temu). Budowa: swiat/poradnik/zbuduj.py.

	Wszystko lokalne, niczego nie rozstrzyga: stan portalu trzyma swiat/teleport_chmury (atrybuty gracza z jego Dane.portal:
	atrybut_gemu = gem z bossa, atrybut_odblokowania = gem już w gnieździe). Gdy gracz ma gem, a portal jeszcze zamknięty,
	król (rig NPC jak w poradniku) staje obok gniazda (D.krol_portalu: bok, przód względem kier_gniazda), z „!” nad głową
	i dymkiem „Put the Forest Gem here!”, gdy gracz jest bliżej niż mowi_z; macha przy wita_z. Strzałkę „GEM SOCKET”
	nad gniazdem rysuje już KlientPortalu pakietu teleportu. Po włożeniu gemu król mówi „gotowe”, wiruje i znika w iskrach.
	Nie w czasie poradnika (atrybut gracza D.atrybuty.trwa) i nie w czasie scenek (kamera nie Custom).
]]
if not game:GetService("RunService"):IsStudio() then
	return
end

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local gracz = Players.LocalPlayer
local kontener = script.Parent
local moduly = kontener:WaitForChild("Moduly")
local D = require(moduly:WaitForChild("DanePoradnika"))
local RigNpc = require(moduly:WaitForChild("RigNpc"))
local RIG = require(moduly:WaitForChild("RigKrola"))

local KP, U = D.krol_portalu, D.ui
local UP = Vector3.yAxis
local ISKRY = "rbxasset://textures/particles/sparkles_main.dds"
local FONT = Font.new(U.czcionka)
local TUSZ, GRANAT, ZOLTY, BIALY = Color3.fromHex(U.tusz), Color3.fromHex(U.granat), Color3.fromHex(U.zolty), Color3.fromHex(U.bialy)

-- dane portalu (pakiet teleportu, tylko odczyt); kontener może dojść później (strumieniowanie)
local PO = nil
while not PO do
	local k = workspace:FindFirstChild(KP.kontener)
	local m = k and k:FindFirstChild(KP.dane)
	if m and m:IsA("ModuleScript") then
		local ok, w = pcall(require, m)
		PO = if ok and type(w) == "table" then w.portal else nil
		if not PO then
			return -- brak danych portalu — nie ma czego pokazywać
		end
	else
		task.wait(2)
	end
end
if PO.wlaczony == false or type(PO.gniazdo) ~= "table" then
	return
end

local GNIAZDO = Vector3.new(PO.gniazdo[1], PO.gniazdo[2], PO.gniazdo[3])
local KIER = Vector3.new(PO.kier_gniazda and PO.kier_gniazda[1] or 0, 0, PO.kier_gniazda and PO.kier_gniazda[3] or 1)
KIER = if KIER.Magnitude > 1e-3 then KIER.Unit else Vector3.zAxis

local function nowy(klasa, wl, rodzic)
	local o = Instance.new(klasa)
	for k, v in wl do
		o[k] = v
	end
	if rodzic then
		o.Parent = rodzic
	end
	return o
end

local function obrys(o, g)
	return nowy("UIStroke", { Thickness = g, Color = TUSZ, LineJoinMode = Enum.LineJoinMode.Round,
		ApplyStrokeMode = if o:IsA("TextLabel") then Enum.ApplyStrokeMode.Contextual else Enum.ApplyStrokeMode.Border }, o)
end

local lokalne = nil
local function folderLokalny()
	if not (lokalne and lokalne.Parent) then
		lokalne = nowy("Folder", { Name = "KrolPortaluLokalne" }, workspace)
	end
	return lokalne
end

local function iskry(cf, ile)
	local a = nowy("Part", { Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, Transparency = 1,
		Size = Vector3.new(0.2, 0.2, 0.2), CFrame = cf }, folderLokalny())
	local e = nowy("ParticleEmitter", { Texture = ISKRY, Rate = 0, Lifetime = NumberRange.new(0.5, 1.1),
		Speed = NumberRange.new(4, 9), SpreadAngle = Vector2.new(180, 180), LightEmission = 1,
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.9), NumberSequenceKeypoint.new(1, 0) }),
		Color = ColorSequence.new(Color3.fromRGB(255, 226, 120)) }, a)
	e:Emit(ile)
	task.delay(1.6, function()
		a:Destroy()
	end)
end

-- miejsce króla: obok gniazda (bok w prawo od kierunku gniazda, trochę do przodu), na ziemi
local function miejsce()
	local prawo = KIER:Cross(UP)
	local m = GNIAZDO + prawo * KP.bok + KIER * KP.przod
	local par = RaycastParams.new()
	local bez = { folderLokalny() }
	for _, g in Players:GetPlayers() do
		if g.Character then
			table.insert(bez, g.Character)
		end
	end
	par.FilterDescendantsInstances = bez
	par.FilterType = Enum.RaycastFilterType.Exclude
	local r = workspace:Raycast(m + UP * 14, -UP * 40, par)
	local p = if r then r.Position else m
	return CFrame.lookAt(p, p + KIER), r ~= nil
end

local krol = nil -- { model, u, cf, dymek, dymekSkala, napis, wykrzyknik, powital, tulow, glowa, znika, naZiemi }

local function dymek(k)
	local glowa = k.u.kosci[RIG.glowa]
	local bb = nowy("BillboardGui", { Name = "KrolPortaluDymek", Adornee = glowa, AlwaysOnTop = true, LightInfluence = 0,
		ResetOnSpawn = false, Size = UDim2.fromOffset(300, 104), StudsOffsetWorldSpace = Vector3.new(0, 3.2 * D.krol.skala, 0),
		MaxDistance = 200, Enabled = false }, k.model)
	local wn = nowy("Frame", { BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1) }, bb)
	local s = nowy("UIScale", { Scale = 0.2 }, wn)
	local chmura = nowy("Frame", { Size = UDim2.new(1, 0, 1, -18), BackgroundColor3 = BIALY }, wn)
	nowy("UICorner", { CornerRadius = UDim.new(0, 24) }, chmura)
	obrys(chmura, 3)
	local ogon = nowy("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 1, -20),
		Size = UDim2.fromOffset(24, 24), Rotation = 45, BackgroundColor3 = BIALY, ZIndex = 0 }, wn)
	obrys(ogon, 3)
	nowy("Frame", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -16), Size = UDim2.fromOffset(40, 16),
		BackgroundColor3 = BIALY, BorderSizePixel = 0, ZIndex = 2 }, wn)
	local l = nowy("TextLabel", { BackgroundTransparency = 1, FontFace = FONT, TextScaled = true, TextWrapped = true,
		Text = string.upper(KP.teksty.czeka), TextColor3 = GRANAT, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.new(0.5, 0, 0.5, -9), Size = UDim2.new(1, -30, 1, -40), ZIndex = 3 }, wn)
	k.dymek, k.dymekSkala, k.napis = bb, s, l
	-- „!” nad głową (widać z daleka, chowa się, gdy król mówi)
	local wk = nowy("BillboardGui", { Name = "KrolPortaluWykrzyknik", Adornee = glowa, AlwaysOnTop = true, LightInfluence = 0,
		ResetOnSpawn = false, Size = UDim2.fromOffset(54, 72), StudsOffsetWorldSpace = Vector3.new(0, 3.0 * D.krol.skala, 0),
		MaxDistance = KP.widac_z }, k.model)
	local t = nowy("TextLabel", { BackgroundTransparency = 1, FontFace = FONT, TextScaled = true, Text = "!", TextColor3 = ZOLTY,
		Size = UDim2.fromScale(1, 1) }, wk)
	obrys(t, 3)
	k.wykrzyknik = wk
end

local function usun(efekt)
	local k = krol
	krol = nil
	if not k then
		return
	end
	if efekt and k.model.Parent then
		iskry(k.cf + UP * 3, 26)
	end
	k.model:Destroy()
end

local function postaw()
	if krol then
		return
	end
	local cf, naZiemi = miejsce()
	local model, u = RigNpc.zbuduj(RIG, D.krol.skala, "KrolPortalu")
	RigNpc.ustaw(u, cf)
	RigNpc.graj(u, "spoczynek")
	RigNpc.krok(u, 0)
	local k = { model = model, u = u, cf = cf, tulow = 0, glowa = 0, powital = false, naZiemi = naZiemi }
	dymek(k)
	model.Parent = folderLokalny()
	krol = k
	iskry(cf + UP * 3, 18)
	kontener:SetAttribute("KrolPortalu", "czeka")
end

local function pozegnaj()
	local k = krol
	if not k or k.znika then
		return
	end
	k.znika = true
	k.napis.Text = string.upper(KP.teksty.gotowe)
	k.wykrzyknik.Enabled = false
	k.dymek.Enabled = true
	k.dymekSkala.Scale = 0.2
	TweenService:Create(k.dymekSkala, TweenInfo.new(0.28, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	RigNpc.graj(k.u, "powitanie", 0.2)
	kontener:SetAttribute("KrolPortalu", "gotowe")
	task.wait(KP.pozegnanie_s)
	if krol ~= k then
		return
	end
	k.dymek.Enabled = false
	iskry(k.cf + UP * 3, 30)
	k.model.WorldPivot = k.cf
	local t0 = os.clock()
	while os.clock() - t0 < 0.6 and k.model.Parent do
		local e = ((os.clock() - t0) / 0.6) ^ 2
		pcall(function()
			k.model:ScaleTo(math.max(0.05, D.krol.skala * (1 - e)))
		end)
		k.model:PivotTo(k.cf * CFrame.Angles(0, e * math.pi * 4, 0) + UP * (e * 2))
		RunService.Heartbeat:Wait()
	end
	usun(false)
	kontener:SetAttribute("KrolPortalu", "zniknal")
end

local function maGem()
	return gracz:GetAttribute(PO.atrybut_gemu) == true
end
local function otwarty()
	return gracz:GetAttribute(PO.atrybut_odblokowania) == true
end
local function poradnikTrwa()
	return gracz:GetAttribute(D.atrybuty.trwa) == true
end

-- stan: postaw, gdy gracz ma gem i portal zamknięty; pożegnaj, gdy portal otwarty przy stojącym królu
local function sprawdz()
	if krol and otwarty() then
		task.spawn(pozegnaj)
	elseif not krol and maGem() and not otwarty() and not poradnikTrwa() then
		postaw()
	elseif krol and not krol.znika and (not maGem() or poradnikTrwa()) then
		usun(true)
	end
end
gracz:GetAttributeChangedSignal(PO.atrybut_gemu):Connect(sprawdz)
gracz:GetAttributeChangedSignal(PO.atrybut_odblokowania):Connect(sprawdz)
gracz:GetAttributeChangedSignal(D.atrybuty.trwa):Connect(sprawdz)
sprawdz()

local function korzen()
	local c = gracz.Character
	local r = c and c:FindFirstChild("HumanoidRootPart")
	return if r and r:IsA("BasePart") then r else nil
end

local function wzrok(k, cel)
	if not cel then
		return 0, 0
	end
	local lp = k.cf:PointToObjectSpace(cel)
	local kat = math.clamp(math.atan2(-lp.X, -lp.Z), -math.rad(80), math.rad(80))
	return math.clamp(kat * 0.3, -math.rad(20), math.rad(20)), math.clamp(kat * 0.7, -math.rad(60), math.rad(60))
end

local odNowa = 0
RunService.Heartbeat:Connect(function(dt)
	local k = krol
	if not (k and k.model.Parent) then
		return
	end
	-- teren mógł dojść strumieniem dopiero teraz — raz na 2 s próba postawienia na ziemi
	if not k.naZiemi and not k.znika and os.clock() - odNowa > 2 then
		odNowa = os.clock()
		local cf, ok = miejsce()
		if ok then
			k.cf, k.naZiemi = cf, true
			RigNpc.ustaw(k.u, cf)
		end
	end
	if k.znika then
		RigNpc.krok(k.u, dt, k.tulow, k.glowa)
		return
	end
	local r = korzen()
	local d = if r then (r.Position - k.cf.Position).Magnitude else math.huge
	if d < KP.widac_z then
		local tl, gl = wzrok(k, if r and d < 28 then r.Position else nil)
		k.tulow += (tl - k.tulow) * math.min(1, dt * 4)
		k.glowa += (gl - k.glowa) * math.min(1, dt * 4)
		RigNpc.krok(k.u, dt, k.tulow, k.glowa)
		if d < KP.wita_z and not k.powital then
			k.powital = true
			RigNpc.graj(k.u, "powitanie", 0.2)
			task.delay(RigNpc.dlugosc(RIG, "powitanie"), function()
				if krol == k and not k.znika then
					RigNpc.graj(k.u, "spoczynek", 0.3)
				end
			end)
		elseif d > KP.wita_z * 2 then
			k.powital = false
		end
	end
	local kam = workspace.CurrentCamera
	local scenka = kam ~= nil and kam.CameraType ~= Enum.CameraType.Custom
	local mowi = d < KP.mowi_z and not scenka
	if mowi and not k.dymek.Enabled then
		k.dymek.Enabled = true
		k.dymekSkala.Scale = 0.2
		TweenService:Create(k.dymekSkala, TweenInfo.new(0.28, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	elseif not mowi and k.dymek.Enabled then
		k.dymek.Enabled = false
	end
	k.wykrzyknik.Enabled = not mowi and not scenka
	k.wykrzyknik.StudsOffsetWorldSpace = Vector3.new(0, 3.0 * D.krol.skala + math.abs(math.sin(os.clock() * 3)) * 0.6, 0)
end)
