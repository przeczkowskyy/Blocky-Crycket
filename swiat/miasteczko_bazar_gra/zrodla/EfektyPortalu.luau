--[[
	EfektyPortalu — efekty portalu krain u klienta (ModuleScript w Workspace/MiasteczkoBazarGra/Moduly; woła go tylko
	KlientBazaru). 29.11.2026, sesja główna Karola i Pawła: portal „dużo większy… żeby był wyraz”, z cząsteczkami
	i animacją; Paweł: „jak gracz kliknie E na portal, to go tak wciąga, pożera”.

	Wszystko jest LOKALNE (nic nie idzie na serwer, nikogo nie przenosi):
		• 1.12.2026 (Karol 30.11: „żeby do teleportu wpadały jakieś partikle… a nie takie żółte kreski, które się
		  kręcą”): złote ramiona spirali wiru z mapy są u gracza schowane (LocalTransparencyModifier) i nic ich nie
		  zastępuje — wir robią cząsteczki zasysane z brzegu dysku do środka (dwa emitery na własnej płytce, która
		  się obraca, a cząsteczki są do niej przypięte — LockedToPart — więc wpadają spiralą); lewitujące odłamki
		  to kopie, kołyszą się;
		• z brzegu wiru do środka płyną też iskry, nad dyskiem snuje się mgiełka;
		• stan portalu (D-205): gdy atrybut gracza D.portal.atrybut_odblokowania = false (Teleport zablokowany do
		  włożenia gemu) albo trwa scenka odblokowania (atrybut kontenera TeleportChmury D.portal.atrybut_scenki),
		  cząsteczki są ciemniejsze, rzadsze i wolniejsze; potem w D.portal.przejscie_s s jaśnieją;
		• wciagnij(): po E postać jest spiralą wciągana w wir (D.portal.czas_wciagania s, obrót, szersza kamera, błysk),
		  a pod błyskiem wraca na punkt E, w którym stała — dopiero wtedy KlientBazaru woła przejście przez chmury
		  (rezygnacja z wyboru krainy zostawia gracza przed portalem jak dotąd). Kamera zostaje Custom (warunek
		  przejścia przez chmury), zmienia się tylko FieldOfView i wraca. Przy zablokowanym portalu KlientBazaru nie
		  woła wciągnięcia (E.zablokowany()).
	Wyłącznik: atrybut kontenera EfektyPortalu = false. Liczby w D.portal (dane.py ze znacznika portal_krain_wir).
	Tekstury cząsteczek: domyślne, wbudowane w Robloxa (nic nie jest wgrywane).
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local E = {}
local D, kontener, gracz
local stan = { odlamki = {}, plytka = nil, wir = nil, emitery = {}, udzialy = {}, folder = nil, wciaga = false,
	gotowy = false, jasnosc = -1, kat = 0, ramion = 0 }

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

-- Teleport zablokowany do włożenia gemu (atrybut false pisze serwer teleportu; brak atrybutu = portal bez blokady)
function E.zablokowany(): boolean
	return D ~= nil and D.portal ~= nil and gracz ~= nil and gracz:GetAttribute(D.portal.atrybut_odblokowania) == false
end

local function ciemny(): boolean
	if E.zablokowany() then
		return true
	end
	local t = workspace:FindFirstChild(D.chmury.kontener)
	return t ~= nil and t:GetAttribute(D.portal.atrybut_scenki) == true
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

local function plytka(nazwa: string): Part
	local k = Instance.new("Part")
	k.Name = nazwa
	k.Anchored = true
	k.CanCollide = false
	k.CanQuery = false
	k.CanTouch = false
	k.Transparency = 1
	k.Size = Vector3.new(D.portal.promien * 2, D.portal.promien * 2, 0.2)
	return k
end

-- emiter wiru: dysk w płaszczyźnie portalu (EmissionDirection = Front, normalna wzdłuż kierunku wiru), cząsteczki
-- z pierścienia przy brzegu lecą do środka i obracają się razem z płytką (LockedToPart)
local function emiterWiru(nazwa: string, rodzic: Instance, rozmiar: number, udzial: number): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Name = nazwa
	e.Shape = Enum.ParticleEmitterShape.Disc
	e.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
	e.ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward
	e.ShapePartial = 0.55
	e.EmissionDirection = Enum.NormalId.Front
	e.LockedToPart = true
	e.Rotation = NumberRange.new(-90, 90)
	e.RotSpeed = NumberRange.new(-90, 90)
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, rozmiar * 0.6), NumberSequenceKeypoint.new(0.25, rozmiar),
		NumberSequenceKeypoint.new(1, rozmiar * 0.08) })
	e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.15, 0.1),
		NumberSequenceKeypoint.new(0.8, 0.25), NumberSequenceKeypoint.new(1, 1) })
	e.Parent = rodzic
	table.insert(stan.emitery, e)
	stan.udzialy[e] = udzial
	return e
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
	local ramiona = 0
	for _, czesc in grupa:GetDescendants() do
		if czesc:IsA("BasePart") then
			if czesc.Name == D.portal.ramie then
				czesc.LocalTransparencyModifier = 1 -- „żółte kreski” — zamiast nich cząsteczki
				ramiona += 1
			elseif czesc.Name == D.portal.odlamek or czesc.Name == D.portal.krysztal_odlamka then
				local kopia = kopiuj(czesc)
				table.insert(stan.odlamki, { kopia = kopia, cf = czesc.CFrame, faza = (czesc.Position.X + czesc.Position.Z) * 0.37 })
			end
		end
	end
	local rama = ramaWiru()
	-- iskry i mgiełka (nieruchoma płytka)
	local k = plytka("Iskry")
	k.CFrame = rama
	local iskry = Instance.new("ParticleEmitter")
	iskry.Name = "Iskry"
	iskry.Shape = Enum.ParticleEmitterShape.Disc
	iskry.ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface
	iskry.ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward
	iskry.EmissionDirection = Enum.NormalId.Front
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
	table.insert(stan.emitery, iskry)
	local mgla = Instance.new("ParticleEmitter")
	mgla.Name = "Mgla"
	mgla.Shape = Enum.ParticleEmitterShape.Disc
	mgla.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
	mgla.EmissionDirection = Enum.NormalId.Front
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
	-- wir: obracana płytka z cząsteczkami zasysanymi do środka (tuż przed dyskiem mapy)
	stan.wir = plytka("Wir")
	stan.wir.CFrame = rama + v3(D.portal.kier) * 0.6
	emiterWiru("Wir", stan.wir, 0.55, 1)
	emiterWiru("WirAkcent", stan.wir, 0.9, 0.3)
	stan.wir.Parent = folder
	stan.ramion = ramiona
	return true
end

-- stan portalu → emitery (płynnie: jasnosc 0 = zablokowany, 1 = odblokowany)
local function ustawJasnosc(j: number)
	local P = D.portal
	local cel1 = Color3.fromHex(P.kolor_zablokowany):Lerp(Color3.fromHex(P.kolor_wiru), j)
	local cel2 = Color3.fromHex(P.kolor_zablokowany):Lerp(Color3.fromHex(P.kolor_wiru_2), j)
	local cel3 = Color3.fromHex(P.kolor_zablokowany_2):Lerp(Color3.fromHex(P.kolor_wiru_3), j)
	local predkosc = P.wir_predkosc_zablokowany + (P.wir_predkosc - P.wir_predkosc_zablokowany) * j
	local na_s = P.wir_na_s_zablokowany + (P.wir_na_s - P.wir_na_s_zablokowany) * j
	for _, e in stan.emitery do
		local udzial = stan.udzialy[e] or 1
		if e.Name == "Iskry" then
			e.Rate = P.iskry_na_s * (0.35 + 0.65 * j)
			e.LightEmission = 0.25 + 0.55 * j
		else
			e.Rate = na_s * udzial
			e.Speed = NumberRange.new(predkosc * 0.85, predkosc * 1.15)
			-- giną przy środku: najdalszy start (brzeg) dolatuje w czasie promień / prędkość
			e.Lifetime = NumberRange.new(P.promien * 0.5 / predkosc, P.promien * 0.95 / predkosc)
			e.LightEmission = 0.2 + 0.8 * j
			if e.Name == "WirAkcent" then
				e.Color = ColorSequence.new(cel3, cel2)
			else
				e.Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, cel2), ColorSequenceKeypoint.new(0.6, cel1),
					ColorSequenceKeypoint.new(1, cel3) })
			end
		end
	end
	stan.jasnosc = j
end

local function krok(t: number, dt: number)
	local P = D.portal
	local cel = if ciemny() then 0 else 1
	if stan.jasnosc < 0 then
		ustawJasnosc(cel)
	elseif stan.jasnosc ~= cel then
		local krokJ = dt / math.max(P.przejscie_s, 0.05)
		local j = if cel > stan.jasnosc then math.min(cel, stan.jasnosc + krokJ) else math.max(cel, stan.jasnosc - krokJ)
		ustawJasnosc(j)
	end
	local obroty = if stan.wciaga then P.obroty_wciagania
		else P.obroty_zablokowany + (P.obroty - P.obroty_zablokowany) * stan.jasnosc
	stan.kat += dt * obroty
	stan.wir.CFrame = ramaWiru() * CFrame.Angles(0, 0, stan.kat) + v3(P.kier) * 0.6
	for _, o in stan.odlamki do
		o.kopia.CFrame = o.cf + Vector3.new(0, math.sin(t * 0.9 + o.faza) * P.kolysanie, 0)
	end
end

function E.uruchom(dane, k, g)
	D, kontener, gracz = dane, k, g
	if not D.portal then
		return
	end
	task.spawn(function()
		local t0 = os.clock()
		local poprzedni = os.clock()
		while kontener.Parent do
			local postac = gracz.Character
			local korzen = postac and postac:FindFirstChild("HumanoidRootPart")
			local blisko = korzen and korzen:IsA("BasePart") and (korzen.Position - v3(D.portal.srodek)).Magnitude < D.portal.zasieg
			if blisko and not stan.gotowy and not wylaczone() then
				stan.gotowy = przygotuj()
			end
			local teraz = os.clock()
			if blisko and stan.gotowy then
				krok(teraz - t0, math.min(teraz - poprzedni, 0.5))
				poprzedni = teraz
				RunService.RenderStepped:Wait()
			else
				poprzedni = teraz
				task.wait(0.5)
			end
		end
	end)
end

function E.trwa(): boolean
	return stan.wciaga
end

-- do prób: stan efektów u tego gracza
function E.stan()
	local e = stan.emitery[2]
	return { gotowy = stan.gotowy, jasnosc = stan.jasnosc, ciemny = D ~= nil and D.portal ~= nil and ciemny(),
		emiterow = #stan.emitery, rate = e and e.Rate or nil, ramion = stan.ramion }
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
