--[[
	EfektyPortalu — efekty portalu krain u klienta (ModuleScript w Workspace/MiasteczkoBazarGra/Moduly; woła go tylko
	KlientBazaru). 29.11.2026, sesja główna Karola i Pawła: portal „dużo większy… żeby był wyraz”, z cząsteczkami
	i animacją; Paweł: „jak gracz kliknie E na portal, to go tak wciąga, pożera”.

	Wszystko jest LOKALNE (nic nie idzie na serwer, nikogo nie przenosi):
		• ramiona spirali wiru z mapy są u gracza schowane (LocalTransparencyModifier), a w ich miejscu obracają się
		  własne kopie (folder Workspace/MiasteczkoBazarEfektyPortalu); lewitujące odłamki — też kopie, kołyszą się;
		• z brzegu wiru do środka płyną iskry, nad dyskiem snuje się mgiełka (ParticleEmitter na własnej płytce);
		• wciagnij(): po E postać jest spiralą wciągana w wir (D.portal.czas_wciagania s, obrót, szersza kamera, błysk),
		  a pod błyskiem wraca na punkt E, w którym stała — dopiero wtedy KlientBazaru woła przejście przez chmury
		  (rezygnacja z wyboru krainy zostawia gracza przed portalem jak dotąd). Kamera zostaje Custom (warunek
		  przejścia przez chmury), zmienia się tylko FieldOfView i wraca.
	Wyłącznik: atrybut kontenera EfektyPortalu = false. Liczby w D.portal (dane.py ze znacznika portal_krain_wir).
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local E = {}
local D, kontener, gracz
local stan = { kopie = {}, odlamki = {}, plytka = nil, folder = nil, wciaga = false, gotowy = false }

local function v3(t): Vector3
	return Vector3.new(t[1], t[2], t[3])
end

local function ramaWiru(): CFrame
	local s = v3(D.portal.srodek)
	return CFrame.lookAt(s, s + v3(D.portal.kier))
end

local function grupaPortalu(): Instance?
	local o: Instance? = workspace
	for _, n in string.split(D.portal.grupa, "/") do
		o = o and o:FindFirstChild(n)
	end
	return o
end

local function wylaczone(): boolean
	return kontener:GetAttribute("EfektyPortalu") == false
end

-- własna kopia części mapy (bez kolizji i zapytań), oryginał chowany u gracza
local function kopiuj(oryginal: BasePart): BasePart
	local kopia = oryginal:Clone()
	for _, dziecko in kopia:GetChildren() do
		dziecko.Parent = nil
	end
	kopia.Anchored = true
	kopia.CanCollide = false
	kopia.CanQuery = false
	kopia.CanTouch = false
	kopia.Parent = stan.folder
	oryginal.LocalTransparencyModifier = 1
	return kopia
end

local function przygotuj(): boolean
	local grupa = grupaPortalu()
	if not grupa then
		return false
	end
	local folder = Instance.new("Folder")
	folder.Name = "MiasteczkoBazarEfektyPortalu"
	folder.Parent = workspace
	stan.folder = folder
	local rama = ramaWiru()
	for _, czesc in grupa:GetDescendants() do
		if czesc:IsA("BasePart") then
			if czesc.Name == D.portal.ramie then
				local kopia = kopiuj(czesc)
				table.insert(stan.kopie, { kopia = kopia, wzgl = rama:ToObjectSpace(czesc.CFrame) })
			elseif czesc.Name == D.portal.odlamek or czesc.Name == D.portal.krysztal_odlamka then
				local kopia = kopiuj(czesc)
				table.insert(stan.odlamki, { kopia = kopia, cf = czesc.CFrame, faza = (czesc.Position.X + czesc.Position.Z) * 0.37 })
			end
		end
	end
	local k = Instance.new("Part")
	k.Name = "Iskry"
	k.Anchored = true
	k.CanCollide = false
	k.CanQuery = false
	k.CanTouch = false
	k.Transparency = 1
	k.Size = Vector3.new(D.portal.promien * 2, D.portal.promien * 2, 0.2)
	k.CFrame = rama
	local iskry = Instance.new("ParticleEmitter")
	iskry.Name = "Iskry"
	iskry.Shape = Enum.ParticleEmitterShape.Disc
	iskry.ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface
	iskry.ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward
	iskry.ShapePartial = 0.15
	iskry.Rate = D.portal.iskry_na_s
	iskry.Lifetime = NumberRange.new(0.9, 1.4)
	iskry.Speed = NumberRange.new(5, 8)
	iskry.RotSpeed = NumberRange.new(-90, 90)
	iskry.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.5), NumberSequenceKeypoint.new(1, 0.05) })
	iskry.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.2), NumberSequenceKeypoint.new(1, 1) })
	iskry.Color = ColorSequence.new(Color3.fromHex(D.portal.kolor_iskier), Color3.fromHex(D.portal.kolor_iskier_2))
	iskry.LightEmission = 0.8
	iskry.Parent = k
	local mgla = Instance.new("ParticleEmitter")
	mgla.Name = "Mgla"
	mgla.Shape = Enum.ParticleEmitterShape.Disc
	mgla.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
	mgla.Rate = 6
	mgla.Lifetime = NumberRange.new(1.5, 2.5)
	mgla.Speed = NumberRange.new(0.3, 0.8)
	mgla.Rotation = NumberRange.new(-90, 90)
	mgla.RotSpeed = NumberRange.new(-40, 40)
	mgla.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 2.5), NumberSequenceKeypoint.new(1, 5) })
	mgla.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.4, 0.75),
		NumberSequenceKeypoint.new(1, 1) })
	mgla.Color = ColorSequence.new(Color3.fromHex(D.portal.kolor_mgly))
	mgla.LightEmission = 0.6
	mgla.Parent = k
	k.Parent = folder
	stan.plytka = k
	return #stan.kopie > 0
end

local function krok(t: number)
	local rama = ramaWiru()
	local obrot = rama * CFrame.Angles(0, 0, t * (if stan.wciaga then D.portal.obroty_wciagania else D.portal.obroty))
	for _, r in stan.kopie do
		r.kopia.CFrame = obrot * r.wzgl
	end
	for _, o in stan.odlamki do
		o.kopia.CFrame = o.cf + Vector3.new(0, math.sin(t * 0.9 + o.faza) * D.portal.kolysanie, 0)
	end
end

function E.uruchom(dane, k, g)
	D, kontener, gracz = dane, k, g
	if not D.portal then
		return
	end
	task.spawn(function()
		local t0 = os.clock()
		while kontener.Parent do
			local postac = gracz.Character
			local korzen = postac and postac:FindFirstChild("HumanoidRootPart")
			local blisko = korzen and korzen:IsA("BasePart") and (korzen.Position - v3(D.portal.srodek)).Magnitude < D.portal.zasieg
			if blisko and not stan.gotowy and not wylaczone() then
				stan.gotowy = przygotuj()
			end
			if blisko and stan.gotowy then
				krok(os.clock() - t0)
				RunService.RenderStepped:Wait()
			else
				task.wait(0.5)
			end
		end
	end)
end

function E.trwa(): boolean
	return stan.wciaga
end

-- wciągnięcie w wir; wraca, gdy postać stoi z powrotem na punkcie E (pod gasnącym błyskiem)
function E.wciagnij()
	local postac = gracz and gracz.Character
	local korzen = postac and postac:FindFirstChild("HumanoidRootPart")
	local hum = postac and postac:FindFirstChildOfClass("Humanoid")
	local kam = workspace.CurrentCamera
	if not D or not D.portal or not korzen or not korzen:IsA("BasePart") or not hum or hum.Health <= 0 or not kam
		or wylaczone() then
		return
	end
	stan.wciaga = true
	local start = korzen.CFrame
	local rama = ramaWiru()
	local cel = rama.Position + rama.LookVector * 0.8
	local fov = kam.FieldOfView
	local blysk = Instance.new("ScreenGui")
	blysk.Name = "MiasteczkoBazarBlyskPortalu"
	blysk.IgnoreGuiInset = true
	blysk.DisplayOrder = 50
	blysk.ResetOnSpawn = false
	local biel = Instance.new("Frame")
	biel.Size = UDim2.fromScale(1, 1)
	biel.BackgroundColor3 = Color3.fromHex(D.portal.kolor_blysku)
	biel.BackgroundTransparency = 1
	biel.BorderSizePixel = 0
	biel.Parent = blysk
	blysk.Parent = gracz:WaitForChild("PlayerGui")
	hum.PlatformStand = true
	korzen.Anchored = true
	local czas = D.portal.czas_wciagania
	local t0 = os.clock()
	while true do
		local f = math.clamp((os.clock() - t0) / czas, 0, 1)
		local e = f * f * (3 - 2 * f) * 0.35 + f ^ 2.4 * 0.65 -- wolno na początku, szybko na końcu
		local promien = (1 - e) * D.portal.promien_spirali
		local a = e * math.pi * 4
		local poz = start.Position:Lerp(cel, e) + (rama.RightVector * math.cos(a) + rama.UpVector * math.sin(a)) * promien * f
		korzen.CFrame = CFrame.new(poz) * CFrame.Angles(0, a * 1.5, 0) * CFrame.Angles(-e * 0.9, 0, 0)
		kam.FieldOfView = fov + D.portal.poszerzenie_kamery * e
		biel.BackgroundTransparency = 1 - math.clamp((f - 0.7) / 0.3, 0, 1)
		if f >= 1 then
			break
		end
		RunService.RenderStepped:Wait()
	end
	korzen.CFrame = start
	korzen.AssemblyLinearVelocity = Vector3.zero
	korzen.Anchored = false
	hum.PlatformStand = false
	kam.FieldOfView = fov
	stan.wciaga = false
	TweenService:Create(biel, TweenInfo.new(0.6, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { BackgroundTransparency = 1 })
		:Play()
	task.delay(0.8, function()
		blysk:Destroy()
	end)
end

return E
