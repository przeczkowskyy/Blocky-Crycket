--!nonstrict
--[[
	DobiciaUniqueClient — PILOT, PROPOZYCJA D-234 (Paweł 5.12.2026: „zróbmy jakieś epickie animacje pokonywania
	przeciwników unique broniami”). Na razie jedna sztuka: Miecz Gromu (unique_smok).

	Co widać: w chwili ciosu kończącego w przeciwnika biją z nieba trzy pioruny (każdy miga trzema torami), błysk,
	fala po ziemi, iskry, łuki pełzające po pokonanym i osmalony ślad — razem ok. 1,6 s.
	Efekt nakłada się na istniejący finał walki (ujęcie pokonanego): nie zmienia czasu walki, kamery ani wyniku.
	Wszystko lokalnie u gracza, bez sieci i bez wgranych zasobów (bryły Neon, wbudowana tekstura iskier).

	Skąd wie, kiedy: odtwarzacz walki (swiat/test_walki2, pliki Karola) nie ma sygnału dobicia, więc pilot pyta jego
	haczyk stanu Sygnaly/Sterowanie:Invoke("stan") — tau, tPokonany, zwyciezca — tylko gdy trwa walka. Plików Karola
	nie zmienia. Docelowo: licznik na uchwycie broni, tak jak EfektKrytyk (pytanie 173 w sejfie).
	Budżet: do ok. 100 brył naraz przez ułamek sekundy (próba: 74–95), 45 iskier jednym wyrzutem; niska jakość grafiki (1–3) — sam
	główny piorun i fala.

	Podgląd bez walki (Studio): Workspace.DobiciaUnique.Pokaz:Fire("unique_smok", <Vector3 punktu na ziemi>).
	Liczniki do prób (atrybuty Workspace.DobiciaUnique): Odegrane, OstatniaBron, OstatnieTau, SzczytBryl.
]]

local CollectionService = game:GetService("CollectionService")
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local lp = Players.LocalPlayer
local los = Random.new()

local folder = Instance.new("Folder")
folder.Name = "DobiciaUnique"
folder:SetAttribute("Odegrane", 0)
folder:SetAttribute("SzczytBryl", 0)
folder.Parent = workspace
local pokaz = Instance.new("BindableEvent")
pokaz.Name = "Pokaz"
pokaz.Parent = folder

local BIALY = Color3.fromRGB(236, 248, 255)
local T_CIOSU = 0.38 -- odtwarzacz: tPokonany = chwila trafienia + 0,38 s

local function niskaJakosc(): boolean
	local ok, q = pcall(function()
		return UserSettings():GetService("UserGameSettings").SavedQualityLevel.Value
	end)
	return ok and q >= 1 and q <= 3
end

local function policz()
	local n = #folder:GetChildren() - 1
	if n > (folder:GetAttribute("SzczytBryl") or 0) then
		folder:SetAttribute("SzczytBryl", n)
	end
end

local function bryla(rozmiar: Vector3, cf: CFrame, kolor: Color3, przezr: number?, zycie: number): Part
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Material = Enum.Material.Neon
	p.Color = kolor
	p.Transparency = przezr or 0
	p.Size = rozmiar
	p.CFrame = cf
	p.Parent = folder
	Debris:AddItem(p, zycie)
	return p
end

local function zgas(p: Instance, czas: number, cel: { [string]: any })
	TweenService:Create(p, TweenInfo.new(czas, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), cel):Play()
end

-- łamany tor z a do b: punkty odchylone w bok, coraz mniej ku celowi
local function tor(a: Vector3, b: Vector3, rozrzut: number): { Vector3 }
	local n = math.max(3, math.floor((b - a).Magnitude / 4.5))
	local punkty = { a }
	for i = 1, n - 1 do
		local t = i / n
		table.insert(punkty, a:Lerp(b, t) + Vector3.new(los:NextNumber(-1, 1), los:NextNumber(-0.3, 0.3),
			los:NextNumber(-1, 1)) * rozrzut * (1 - t * 0.65))
	end
	table.insert(punkty, b)
	return punkty
end

local function rura(punkty: { Vector3 }, grub: number, kolor: Color3, przezr: number, zycie: number)
	for i = 1, #punkty - 1 do
		local p0, p1 = punkty[i], punkty[i + 1]
		local d = (p1 - p0).Magnitude
		if d > 0.01 then
			local p = bryla(Vector3.new(grub, grub, d + grub * 0.5), CFrame.lookAt((p0 + p1) / 2, p1, Vector3.xAxis), kolor,
				przezr, zycie + 0.05)
			task.delay(zycie * 0.45, zgas, p, zycie * 0.55, { Transparency = 1 })
		end
	end
end

-- jeden piorun: biały rdzeń i barwna poświata na tym samym torze, plus krótka odnoga
local function piorun(a: Vector3, b: Vector3, grub: number, kolor: Color3, zycie: number, odnoga: boolean)
	local punkty = tor(a, b, 2.4)
	rura(punkty, grub, BIALY, 0, zycie)
	rura(punkty, grub * 2.6, kolor, 0.55, zycie)
	if odnoga and #punkty > 4 then
		local start = punkty[los:NextInteger(3, #punkty - 1)]
		local koniec = start + Vector3.new(los:NextNumber(-7, 7), los:NextNumber(-9, -4), los:NextNumber(-7, 7))
		rura(tor(start, koniec, 1.1), grub * 0.5, BIALY, 0.1, zycie)
	end
	policz()
end

-- Miecz Gromu: punkt = miejsce na ziemi pod pokonanym, srodek = środek jego bryły, rozmiar = jego wymiary
local function grom(punkt: Vector3, srodek: Vector3, rozmiar: Vector3, kolor: Color3)
	local niska = niskaJakosc()
	local promien = math.clamp(math.max(rozmiar.X, rozmiar.Z) * 0.5, 1.5, 6)
	-- trzy uderzenia: główne w środek, dwa cieńsze obok; każde miga trzema torami
	local uderzenia = { { Vector3.zero, 0.55, 0 }, { Vector3.new(promien * 0.7, 0, -promien * 0.5), 0.3, 0.2 },
		{ Vector3.new(-promien * 0.6, 0, promien * 0.6), 0.3, 0.38 } }
	for nr, u in ipairs(uderzenia) do
		if niska and nr > 1 then
			break
		end
		task.delay(u[3], function()
			local gora = punkt + u[1] + Vector3.new(los:NextNumber(-6, 6), 46, los:NextNumber(-6, 6))
			for _ = 1, if niska then 1 else 3 do
				piorun(gora, srodek + u[1], u[2], kolor, 0.13, not niska)
				task.wait(0.055)
			end
		end)
	end
	-- fala po ziemi (dwa krążki) i osmalony ślad
	local plasko = CFrame.new(punkt + Vector3.new(0, 0.12, 0)) * CFrame.Angles(0, 0, math.rad(90))
	local fala = bryla(Vector3.new(0.18, 2, 2), plasko, kolor, 0.25, 0.7)
	fala.Shape = Enum.PartType.Cylinder
	zgas(fala, 0.6, { Size = Vector3.new(0.18, promien * 7, promien * 7), Transparency = 1 })
	local fala2 = bryla(Vector3.new(0.22, 1, 1), plasko, BIALY, 0.1, 0.5)
	fala2.Shape = Enum.PartType.Cylinder
	zgas(fala2, 0.4, { Size = Vector3.new(0.22, promien * 4, promien * 4), Transparency = 1 })
	local slad = bryla(Vector3.new(0.1, promien * 2.4, promien * 2.4), plasko, Color3.fromRGB(22, 26, 34), 0.3, 2.3)
	slad.Shape = Enum.PartType.Cylinder
	slad.Material = Enum.Material.SmoothPlastic
	task.delay(1.1, zgas, slad, 1.1, { Transparency = 1 })
	-- błysk w miejscu trafienia
	local blysk = bryla(Vector3.one * 2.5, CFrame.new(srodek), BIALY, 0.05, 0.45)
	blysk.Shape = Enum.PartType.Ball
	zgas(blysk, 0.32, { Size = Vector3.one * (promien * 4 + 4), Transparency = 1 })
	policz()
	if niska then
		return
	end
	-- światło i iskry
	local nosnik = bryla(Vector3.one * 0.2, CFrame.new(srodek), BIALY, 1, 1.4)
	local swiatlo = Instance.new("PointLight")
	swiatlo.Color, swiatlo.Range, swiatlo.Brightness, swiatlo.Shadows = kolor, 30, 14, false
	swiatlo.Parent = nosnik
	zgas(swiatlo, 0.7, { Brightness = 0 })
	local iskry = Instance.new("ParticleEmitter")
	iskry.Rate = 0
	iskry.Color = ColorSequence.new(BIALY, kolor)
	iskry.LightEmission = 1
	iskry.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.7), NumberSequenceKeypoint.new(1, 0) })
	iskry.Lifetime = NumberRange.new(0.35, 0.8)
	iskry.Speed = NumberRange.new(16, 34)
	iskry.SpreadAngle = Vector2.new(180, 180)
	iskry.Acceleration = Vector3.new(0, -40, 0)
	iskry.Drag = 2
	iskry.Parent = nosnik
	iskry:Emit(45)
	-- łuki pełzające po pokonanym przez ok. 0,9 s
	task.spawn(function()
		local pol = Vector3.new(math.max(rozmiar.X, 2), math.max(rozmiar.Y, 2), math.max(rozmiar.Z, 2)) * 0.5
		local t0 = os.clock()
		while os.clock() - t0 < 0.9 do
			local function gdzies(): Vector3
				return srodek + Vector3.new(los:NextNumber(-pol.X, pol.X), los:NextNumber(-pol.Y, pol.Y * 0.6),
					los:NextNumber(-pol.Z, pol.Z))
			end
			rura(tor(gdzies(), gdzies(), 0.5), 0.13, if los:NextNumber() < 0.5 then BIALY else kolor, 0, 0.09)
			policz()
			task.wait(0.07)
		end
	end)
end

local DOBICIA: { [string]: (Vector3, Vector3, Vector3, Color3) -> () } = {
	unique_smok = grom,
}
local KOLORY = { unique_smok = Color3.fromRGB(79, 195, 255) }

local function odegraj(id: string, punkt: Vector3, srodek: Vector3, rozmiar: Vector3, tau: number?)
	local f = DOBICIA[id]
	if not f then
		return
	end
	folder:SetAttribute("Odegrane", (folder:GetAttribute("Odegrane") or 0) + 1)
	folder:SetAttribute("OstatniaBron", id)
	folder:SetAttribute("OstatnieTau", tau)
	task.spawn(f, punkt, srodek, rozmiar, KOLORY[id] or BIALY)
end

pokaz.Event:Connect(function(id: any, punkt: any)
	if type(id) == "string" and typeof(punkt) == "Vector3" then
		odegraj(id, punkt, punkt + Vector3.new(0, 2, 0), Vector3.new(4, 4, 4), nil)
	end
end)

-- ── walka: czekamy na cios kończący gracza bronią Unique ─────────────────────────────────────────────────────────────
local kontener = workspace:WaitForChild("TestWalki2", 120)
local sygnaly = kontener and kontener:WaitForChild("Sygnaly", 30)
local sterowanie = sygnaly and sygnaly:WaitForChild("Sterowanie", 30)
if not (sterowanie and sterowanie:IsA("BindableFunction")) then
	return
end

-- aktor gracza (WlascicielId) i jego przeciwnik w scenie walki. Scena nie leży w kontenerze TestWalki2, a przeszukanie
-- całego świata byłoby drogie, więc idziemy od uchwytu broni: każda broń Unique ma tag klienta efektów broni.
local function aktorzy(): (Model?, Model?)
	local moj: Model? = nil
	for _, uchwyt in CollectionService:GetTagged("EfektyBroni") do
		local m = uchwyt:FindFirstAncestorWhichIsA("Model")
		while m and not m:GetAttribute("Lokalny") do
			m = m:FindFirstAncestorWhichIsA("Model")
		end
		if m and m:GetAttribute("WlascicielId") == lp.UserId and m:IsDescendantOf(workspace) then
			moj = m
			break
		end
	end
	if not (moj and moj.Parent) then
		return nil, nil
	end
	for _, d in moj.Parent:GetChildren() do
		if d ~= moj and d:IsA("Model") and d:GetAttribute("Lokalny") then
			return moj, d
		end
	end
	return moj, nil
end

local odegrane = false
local odliczanie = 0
RunService.Heartbeat:Connect(function(dt)
	odliczanie -= dt
	if odliczanie > 0 then
		return
	end
	local ok, st = pcall(function()
		return sterowanie:Invoke("stan")
	end)
	if not ok or type(st) ~= "table" or st.faza ~= "odtwarzanie" or type(st.tau) ~= "number" then
		odegrane = false
		odliczanie = 0.25 -- bez walki pytamy rzadko
		return
	end
	odliczanie = 0.05
	local tHit = type(st.tPokonany) == "number" and st.tPokonany - T_CIOSU or nil
	if not tHit or st.zwyciezca ~= "gracz" then
		return
	end
	if st.tau < tHit - 0.5 then
		odegrane = false -- nowa walka albo przewinięcie wstecz
	elseif not odegrane and st.tau >= tHit and st.tau < tHit + 0.6 then
		odegrane = true -- także gdy broń nie jest Unique: jedna próba na walkę
		local moj, wrog = aktorzy()
		local id = moj and moj:GetAttribute("BronKowala")
		if wrog and type(id) == "string" and DOBICIA[id] then
			local cf, rozmiar = wrog:GetBoundingBox()
			local dol = Vector3.new(cf.Position.X, cf.Position.Y - rozmiar.Y / 2, cf.Position.Z)
			odegraj(id, dol, cf.Position, rozmiar, st.tau)
		end
	end
end)
