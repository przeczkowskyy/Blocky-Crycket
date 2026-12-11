--!strict
--[[
	ScenkaSakwy — sakwa biżuterii 3D na ladzie maga (D-271; Paweł 11.12.2026: „ulepszyłbym jeszcze lekko animacje
	wypadania przedmiotu oraz dodając jakieś specjalne efekty gdy legendarny unique i lekki efekt dla epika żeby się
	różniły od innych dropow / Dodaj też jakieś dźwięki do tej animacji sakwy”).

	Woła ją KinoLosowania przy rodzaju "bizuteria" (start / krok co klatkę / sprzataj), tak jak ScenkaMaga.
	Model: ReplicatedStorage/SakwyBizuterii/<kraina> (swiat/bizuteria_scenka/sakwa_roblox.py), ruch: SakwaRuch
	(klatki z Blendera). Ciało gra jako bryła (CFrame + Size) — kości importu w Roblox nie wyginają siatki.

	Przebieg: sakwa spada i się zgniata → węzeł puszcza (korek) → sakwa drży, poświata przechodzi przez barwy
	rzadkości aż do wylosowanej → wybuch → przedmiot wylatuje z otworu, kręci się i zawisa przed kamerą → karta.
	  • common / rare: zwykły błysk i iskry;
	  • epic (lekki efekt): fioletowy słup światła, iskierki, dzwoneczki;
	  • legendary: dłuższe napięcie, złoty słup, fala uderzeniowa, deszcz złotych iskier, mocny wstrząs, fanfara;
	  • unique: tęcza na wszystkim, podwójna fala, wybuch gwiazd, chwila zwolnienia, chór i fanfara.
	Dane (z StronaBizuterii): { kraina, stopien (1–5), kolor, kolory (barwy rzadkości 1..stopien), ikona, promienie,
	naWybuch(), gotowe() }. Ustawia dane.dziala = true, gdy scenka ruszyła (inaczej okno gra wersję 2D).
]]
local RS = game:GetService("ReplicatedStorage")
local SoundService = game:GetService("SoundService")
local TS = game:GetService("TweenService")
local Debris = game:GetService("Debris")

local okRuch, Ruch = pcall(function()
	return require(script.Parent:WaitForChild("SakwaRuch", 5)) :: any
end)
local okIkon, Icons = pcall(function()
	return require(RS:WaitForChild("Shared"):WaitForChild("SkillTreeIcons"))
end)
local function grafika(n: string): string?
	local v = okIkon and type(Icons) == "table" and (Icons :: any)[n] or nil
	return if type(v) == "string" and v ~= "" then v else nil
end

local S = {}
local SKALA = 1.75 -- sakwa z Blendera ma ok. 1,4 studa; na ladzie maga ma być wyraźna z kamery kinowej
local FPS = 30

-- dźwięki (sprawdzone w Studio 11.12: wszystkie się ładują)
local SND = {
	upadek = 9113246413, plecak = 9113242193, szelest = 9113837941, korek = 134633278315554,
	napiecie = 9116420641, wybuch = 9125647212, boom = 94978851787238, opad = 9116418035,
	dzwonki = 9113422418, chor = 108348404006308, fanfara = 9045751375, whoosh = 9120718279,
	swish = 9126283592, tick = 106984966606682, shine = 130378474223829,
}
local function dzwiek(n: string, glosnosc: number, tempo: number?): Sound
	local s = Instance.new("Sound")
	s.SoundId = "rbxassetid://" .. SND[n]
	s.Volume = glosnosc
	s.PlaybackSpeed = tempo or 1
	s.Parent = SoundService
	s:Play()
	Debris:AddItem(s, 8)
	return s
end

------------------------------------------------------------ ruch z klatek
local function cfKlatki(k: any): (CFrame, Vector3)
	local p, q, sk = k[1], k[2], k[3]
	return CFrame.new(p[1], p[2], p[3], q[2], q[3], q[4], q[1]), Vector3.new(sk[1], sk[2], sk[3])
end

-- położenie części w klatce (ułamkowej): CFrame w osiach sakwy (początek = dno) i rozmiar
local function pozaCzesci(c: any, f: number): (CFrame, Vector3)
	local sc = Ruch.sciezki[c.sciezka]
	local n = #sc
	local i = math.clamp(math.floor(f), 1, n)
	local j = math.min(i + 1, n)
	local a = math.clamp(f - i, 0, 1)
	local m1, s1 = cfKlatki(sc[i])
	local m2, s2 = cfKlatki(sc[j])
	local m = m1:Lerp(m2, a)
	local sk = s1:Lerp(s2, a)
	local poz = m * (c.lokPoz * sk)
	return CFrame.new(poz * SKALA) * m.Rotation * c.lokObr, c.rozmiar * (sk / c.skalaSpocz) * SKALA
end

------------------------------------------------------------ efekty
local function emiter(rodzic: Instance, tekstura: string?, kolor: ColorSequence, rozmiar: NumberSequence, predkosc: NumberRange,
	zycie: NumberRange, przysp: Vector3): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	if tekstura then
		e.Texture = tekstura
	end
	e.Color = kolor
	e.Size = rozmiar
	e.Speed = predkosc
	e.Lifetime = zycie
	e.Acceleration = przysp
	e.Rate = 0
	e.LightEmission = 0.7
	e.LightInfluence = 0
	e.SpreadAngle = Vector2.new(180, 180)
	e.Rotation = NumberRange.new(0, 360)
	e.RotSpeed = NumberRange.new(-180, 180)
	e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.7, 0.2), NumberSequenceKeypoint.new(1, 1) })
	e.Parent = rodzic
	return e
end

local function teczaSekwencja(): ColorSequence
	local k = {}
	for i = 0, 6 do
		table.insert(k, ColorSequenceKeypoint.new(i / 6, Color3.fromHSV(i / 6, 0.65, 1)))
	end
	return ColorSequence.new(k)
end

local function punkt(folder: Instance, cf: CFrame): Part
	local p = Instance.new("Part")
	p.Name = "Punkt"
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Transparency = 1
	p.Size = Vector3.new(0.2, 0.2, 0.2)
	p.CFrame = cf
	p.Parent = folder
	return p
end

-- płaski krąg neonu (fala uderzeniowa) albo słup światła
local function neon(folder: Instance, kolor: Color3, cf: CFrame, rozmiar: Vector3, przezr: number): Part
	local p = Instance.new("Part")
	p.Shape = Enum.PartType.Cylinder
	p.Material = Enum.Material.Neon
	p.Color = kolor
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Transparency = przezr
	p.Size = rozmiar
	p.CFrame = cf * CFrame.Angles(0, 0, math.rad(90)) -- oś walca (X) w pionie
	p.Parent = folder
	return p
end

local function billboard(rodzic: Instance, nazwa: string, rozmiar: number, naWierzchu: boolean): BillboardGui
	local b = Instance.new("BillboardGui")
	b.Name = nazwa
	b.Size = UDim2.new(rozmiar, 0, rozmiar, 0)
	b.LightInfluence = 0
	b.AlwaysOnTop = naWierzchu
	b.MaxDistance = 200
	b.Adornee = rodzic :: any
	b.Parent = rodzic
	return b
end

local function obraz(rodzic: Instance, img: string, kolor: Color3, z: number): ImageLabel
	local il = Instance.new("ImageLabel")
	il.BackgroundTransparency = 1
	il.Image = img
	il.ImageColor3 = kolor
	il.ScaleType = Enum.ScaleType.Fit
	il.AnchorPoint = Vector2.new(0.5, 0.5)
	il.Position = UDim2.fromScale(0.5, 0.5)
	il.Size = UDim2.fromScale(0, 0)
	il.ZIndex = z
	il.Parent = rodzic
	return il
end

------------------------------------------------------------ START
function S.start(s: any, d: any): boolean
	if not okRuch or type(Ruch) ~= "table" then
		return false
	end
	local kont = RS:FindFirstChild("SakwyBizuterii")
	local wzor = kont and kont:FindFirstChild(tostring(d.kraina or "las"))
	if not (wzor and wzor:IsA("Model")) then
		return false
	end
	local m = wzor:Clone()
	-- przód sakwy (+Z) do kamery, dno na blacie lady
	local doKam = (s.poz - s.cel) * Vector3.new(1, 0, 1)
	doKam = if doKam.Magnitude > 0.1 then doKam.Unit else Vector3.new(0, 0, 1)
	local podstawa = s.cel - Vector3.new(0, 0.3, 0)
	local kotw = CFrame.lookAt(podstawa, podstawa - doKam)
	local czesci = {}
	for _, c in m:GetChildren() do
		if c:IsA("BasePart") and c.Name ~= "Korzen" then
			local sciezka = if c.Name == "SakwaCialo" then "Sakwa" else c.Name
			local sp = Ruch.spoczynek[sciezka]
			local spCf = c:GetAttribute("Spoczynek")
			local spRoz = c:GetAttribute("RozmiarSpoczynku")
			if sp and Ruch.sciezki[sciezka] and typeof(spCf) == "CFrame" and typeof(spRoz) == "Vector3" then
				local mSp, sSp = cfKlatki(sp)
				local lok = mSp:Inverse() * spCf
				table.insert(czesci, { czesc = c, sciezka = sciezka, lokPoz = lok.Position / sSp, lokObr = lok.Rotation,
					rozmiar = spRoz, skalaSpocz = sSp })
			end
		end
	end
	if #czesci == 0 then
		m:Destroy()
		return false
	end
	local korzen = m:FindFirstChild("Korzen") :: BasePart?
	local cialo = m:FindFirstChild("SakwaCialo") :: BasePart?
	local ruchKorzenia = nil
	if korzen and cialo then
		-- kości zostają w tym samym położeniu względem ciała
		ruchKorzenia = (cialo:GetAttribute("Spoczynek") :: CFrame):Inverse() * (korzen:GetAttribute("Spoczynek") :: CFrame)
	end
	m.Parent = s.folder

	local stopien = math.clamp(tonumber(d.stopien) or 1, 1, 5)
	local kolor: Color3 = if typeof(d.kolor) == "Color3" then d.kolor else Color3.new(1, 1, 1)
	local kolory = if type(d.kolory) == "table" and #d.kolory > 0 then d.kolory else { kolor }

	-- poświata konturu (rośnie przy drżeniu), światło i iskierki z otworu
	local h = Instance.new("Highlight")
	h.FillTransparency = 1
	h.OutlineTransparency = 1
	h.OutlineColor = kolory[1]
	h.DepthMode = Enum.HighlightDepthMode.Occluded
	h.Adornee = m
	h.Parent = m
	local otwor = punkt(s.folder, kotw * CFrame.new(0, 1.05 * SKALA, 0))
	local swiatlo = Instance.new("PointLight")
	swiatlo.Range = 0
	swiatlo.Brightness = 1.1
	swiatlo.Color = kolory[1]
	swiatlo.Shadows = false
	swiatlo.Parent = otwor
	local iskierki = emiter(otwor, grafika("KuzniaIskra"), ColorSequence.new(kolory[1]),
		NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.22), NumberSequenceKeypoint.new(1, 0) }),
		NumberRange.new(1.5, 3.5), NumberRange.new(0.5, 0.9), Vector3.new(0, 2, 0))
	iskierki.SpreadAngle = Vector2.new(35, 35)
	iskierki.EmissionDirection = Enum.NormalId.Top
	local podloga = punkt(s.folder, kotw * CFrame.new(0, 0.15, 0))
	local kurz = emiter(podloga, grafika("KuzniaDym"), ColorSequence.new(Color3.fromRGB(240, 236, 228)),
		NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(1, 1.1) }),
		NumberRange.new(1.5, 2.6), NumberRange.new(0.45, 0.8), Vector3.new(0, 0.6, 0))
	kurz.SpreadAngle = Vector2.new(10, 180)
	kurz.EmissionDirection = Enum.NormalId.Front
	kurz.LightEmission = 0
	kurz.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.3), NumberSequenceKeypoint.new(1, 1) })

	-- napięcie: legenda i unique dłużej (pętla drżenia 66–74 powtórzona), unique z chwilą zwolnienia przy wybuchu
	local petle = ({ 0, 0, 0, 2, 3 })[stopien]
	s.sak = {
		model = m, czesci = czesci, korzen = korzen, cialo = cialo, ruchKorzenia = ruchKorzenia, kotw = kotw,
		stopien = stopien, kolor = kolor, kolory = kolory, dane = d, h = h, otwor = otwor, swiatlo = swiatlo,
		iskierki = iskierki, kurz = kurz, podloga = podloga, zegar = 0, petle = petle, petla = 0, klatka = 1,
		bylo = {}, tecza = stopien >= 5,
	}
	s.fokus = s.cel + Vector3.new(0, 0.3, 0)
	S.ustaw(s, 1)
	d.dziala = true
	return true
end

function S.ustaw(s: any, f: number)
	local k = s.sak
	for _, c in k.czesci do
		local cf, roz = pozaCzesci(c, f)
		c.czesc.Size = roz
		c.czesc.CFrame = k.kotw * cf
		if c.sciezka == "Sakwa" and k.korzen and k.ruchKorzenia then
			k.korzen.CFrame = c.czesc.CFrame * k.ruchKorzenia
		end
	end
end

-- szczyt ciała (otwór) w świecie
local function gora(k: any): Vector3
	local c = k.cialo :: BasePart?
	if c then
		return (c.CFrame * CFrame.new(0, c.Size.Y * 0.36, 0)).Position
	end
	return k.otwor.Position
end

------------------------------------------------------------ wybuch i wylot przedmiotu
local function wybuch(s: any)
	local k = s.sak
	local d = k.dane
	local st = k.stopien
	local kol = k.kolor
	local srodek = gora(k)
	local f = s.folder
	dzwiek("wybuch", 0.55, 1)
	dzwiek("boom", if st >= 4 then 0.6 else 0.4, if st >= 4 then 0.9 else 1.05)
	if k.napiecie then
		TS:Create(k.napiecie, TweenInfo.new(0.25), { Volume = 0 }):Play()
	end
	s.wstrzas = ({ 0.1, 0.12, 0.16, 0.3, 0.36 })[st]
	if type(d.naWybuch) == "function" then
		task.spawn(d.naWybuch)
	end

	-- błysk w kolorze rzadkości
	local p = punkt(f, CFrame.new(srodek))
	local b = billboard(p, "Blysk", if st >= 4 then 9 else if st >= 3 then 7 else 5.5, false)
	local roz = grafika("KuzniaRozblysk")
	local fl = obraz(b, roz or "", Color3.new(1, 1, 1):Lerp(kol, 0.5), 1)
	if not roz then
		fl.BackgroundTransparency = 0.2
		fl.BackgroundColor3 = kol
		local c = Instance.new("UICorner")
		c.CornerRadius = UDim.new(0.5, 0)
		c.Parent = fl
	end
	TS:Create(fl, TweenInfo.new(0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = UDim2.fromScale(1, 1), Rotation = 30 }):Play()
	task.delay(0.35, function()
		TS:Create(fl, TweenInfo.new(0.45), { ImageTransparency = 1, BackgroundTransparency = 1 }):Play()
	end)

	-- iskry wybuchu (unique: gwiazdy w tęczy)
	local iskry = emiter(p, grafika("KuzniaIskra"), if k.tecza then teczaSekwencja() else ColorSequence.new(Color3.new(1, 1, 1):Lerp(kol, 0.7)),
		NumberSequence.new({ NumberSequenceKeypoint.new(0, if st >= 4 then 0.45 else 0.32), NumberSequenceKeypoint.new(1, 0) }),
		NumberRange.new(if st >= 4 then 9 else 6, if st >= 4 then 16 else 11), NumberRange.new(0.45, 0.9), Vector3.new(0, -14, 0))
	iskry:Emit(({ 18, 24, 32, 46, 60 })[st])
	-- dym z otworu
	local dym = emiter(p, grafika("KuzniaDym"), ColorSequence.new(Color3.fromRGB(245, 240, 255)),
		NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.6), NumberSequenceKeypoint.new(1, 1.8) }),
		NumberRange.new(1.2, 2.4), NumberRange.new(0.6, 1), Vector3.new(0, 1.2, 0))
	dym.LightEmission = 0
	dym.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.25), NumberSequenceKeypoint.new(1, 1) })
	dym:Emit(10)

	-- epic i wyżej: słup światła z otworu
	if st >= 3 then
		local szer = if st >= 4 then 1.5 else 1.0
		local slup = neon(f, kol, CFrame.new(srodek + Vector3.new(0, 0.1, 0)), Vector3.new(0.2, szer, szer), 0.35)
		k.slup = slup
		local wys = if st >= 4 then 14 else 9
		TS:Create(slup, TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
			Size = Vector3.new(wys, szer * 0.8, szer * 0.8),
			CFrame = CFrame.new(srodek + Vector3.new(0, wys / 2, 0)) * CFrame.Angles(0, 0, math.rad(90)),
		}):Play()
		task.delay(if st >= 4 then 1.6 else 1.0, function()
			if slup.Parent then
				TS:Create(slup, TweenInfo.new(0.6), { Transparency = 1, Size = Vector3.new(wys, 0.05, 0.05),
					CFrame = CFrame.new(srodek + Vector3.new(0, wys / 2, 0)) * CFrame.Angles(0, 0, math.rad(90)) }):Play()
			end
		end)
	end
	-- legendary i unique: fala uderzeniowa po ladzie (unique podwójna), deszcz złotych iskier
	if st >= 4 then
		local podst = k.podloga.Position
		for i = 1, if st >= 5 then 2 else 1 do
			task.delay((i - 1) * 0.22, function()
				if not f.Parent then
					return
				end
				local fala = neon(f, if k.tecza then Color3.fromHSV((i * 0.37) % 1, 0.6, 1) else kol, CFrame.new(podst),
					Vector3.new(0.06, 1, 1), 0.25)
				TS:Create(fala, TweenInfo.new(0.7, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
					{ Size = Vector3.new(0.06, 12, 12), Transparency = 1 }):Play()
				Debris:AddItem(fala, 0.8)
			end)
		end
		local deszcz = emiter(p, grafika("KuzniaIskra"), if k.tecza then teczaSekwencja() else ColorSequence.new(Color3.fromRGB(255, 214, 90)),
			NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.28), NumberSequenceKeypoint.new(1, 0.1) }),
			NumberRange.new(7, 12), NumberRange.new(1.2, 1.8), Vector3.new(0, -9, 0))
		deszcz.SpreadAngle = Vector2.new(30, 30)
		deszcz.EmissionDirection = Enum.NormalId.Top
		deszcz:Emit(if st >= 5 then 40 else 30)
	end

	-- poświata konturu gaśnie, w otworze zostaje światełko
	TS:Create(k.h, TweenInfo.new(0.8), { OutlineTransparency = if st >= 3 then 0.5 else 1 }):Play()
	k.iskierki.Rate = if st >= 3 then 6 else 0
	k.swiatlo.Range = if st >= 3 then 6 else 4

	-- przedmiot wylatuje z otworu
	k.lot = { t0 = k.zegar, start = srodek }
	local nosnik = punkt(f, CFrame.new(srodek))
	k.nosnik = nosnik
	local bb = billboard(nosnik, "Przedmiot", 2.5, false)
	k.bb = bb
	if st >= 3 and type(d.promienie) == "string" and d.promienie ~= "" then
		k.promienie = obraz(bb, d.promienie, kol, 1)
		k.promienie.ImageTransparency = 0.15
	end
	k.ikona = obraz(bb, if type(d.ikona) == "string" then d.ikona else "", Color3.new(1, 1, 1), 2)
	dzwiek("swish", 0.45, 1.1)
end

-- tor przedmiotu: z otworu w górę i ku kamerze, obroty, zawis z oddechem
local function lotPrzedmiotu(s: any, t: number)
	local k = s.sak
	local l = k.lot
	local st = k.stopien
	local doKam = (s.poz - l.start) * Vector3.new(1, 0, 1)
	doKam = if doKam.Magnitude > 0.1 then doKam.Unit else Vector3.new(0, 0, 1)
	local szczyt = l.start + Vector3.new(0, 1.7, 0) + doKam * 1.6
	local CZAS = 0.5
	local x = math.clamp(t / CZAS, 0, 1)
	local e = 1 - (1 - x) ^ 3
	local luk = math.sin(x * math.pi) * 0.5 -- wyskok ponad szczyt i lekki opad
	local poz = l.start:Lerp(szczyt, e) + Vector3.new(0, luk, 0)
	if x >= 1 then
		poz = szczyt + Vector3.new(0, math.sin((t - CZAS) * 2.4) * 0.08, 0)
	end
	k.nosnik.CFrame = CFrame.new(poz)
	-- rośnie z wnętrza worka; obroty wygasają do zera; po dojściu lekki „pop”
	local sk = 0.15 + 0.85 * e
	if x >= 1 then
		local po = t - CZAS
		sk = 1 + math.max(0, 0.12 * (1 - po / 0.25)) * math.sin(math.min(po / 0.25, 1) * math.pi)
	end
	k.ikona.Size = UDim2.fromScale(sk, sk)
	k.ikona.Rotation = -540 * (1 - e) ^ 2
	if k.promienie then
		local pr = math.clamp((t - CZAS * 0.7) / 0.35, 0, 1)
		k.promienie.Size = UDim2.fromScale(1.9 * pr, 1.9 * pr)
		k.promienie.Rotation = t * 40
		if k.tecza then
			k.promienie.ImageColor3 = Color3.fromHSV((t * 0.5) % 1, 0.55, 1)
		end
	end
	-- dojście na szczyt: dźwięk rzadkości i gotowe → karta wyniku
	if x >= 1 and not k.naSzczycie then
		k.naSzczycie = true
		if st >= 5 then
			dzwiek("chor", 0.55, 1)
			dzwiek("fanfara", 0.4, 1)
		elseif st >= 4 then
			dzwiek("fanfara", 0.5, 1)
			dzwiek("opad", 0.4, 1)
		elseif st >= 3 then
			dzwiek("dzwonki", 0.5, 1)
		else
			dzwiek("shine", 0.35, 1.1)
		end
	end
	local zawis = ({ 0.45, 0.5, 0.85, 1.25, 1.6 })[st]
	if x >= 1 and not k.gotowe and t - CZAS >= zawis then
		k.gotowe = true
		local d = k.dane
		if type(d.gotowe) == "function" then
			task.spawn(d.gotowe)
		end
	end
end

------------------------------------------------------------ KROK (co klatkę)
local function zaszlo(k: any, nazwa: string, f: number, prog: number): boolean
	if f >= prog and not k.bylo[nazwa] then
		k.bylo[nazwa] = true
		return true
	end
	return false
end

function S.krok(s: any, _t: number, dt: number)
	local k = s.sak
	if not k then
		return
	end
	-- unique: chwila zwolnienia tuż po wybuchu
	local tempo = 1
	if k.tecza and k.lot and k.zegar - k.lot.t0 < 0.35 then
		tempo = 0.35
	end
	k.zegar += dt * tempo
	local WYB = Ruch.wybuch :: number
	-- klatka z zegara; w pętli napięcia (66→74) zegar się cofa
	local f = 1 + k.zegar * FPS
	if k.petla < k.petle and f >= 74 then
		k.petla += 1
		k.zegar -= 8 / FPS
		f -= 8
		dzwiek("tick", 0.22, 1 + k.petla * 0.12)
	end
	f = math.min(f, #Ruch.sciezki.Sakwa)
	S.ustaw(s, f)

	-- zdarzenia z klatek
	if zaszlo(k, "upadek", f, 9) then
		dzwiek("upadek", 0.55, 1.05)
		k.kurz:Emit(12)
		s.wstrzas = 0.07
	end
	if zaszlo(k, "plecak", f, 10.5) then
		dzwiek("plecak", 0.3, 1.15)
	end
	if zaszlo(k, "korek", f, Ruch.rozwiazanie) then
		dzwiek("korek", 0.5, 1)
	end
	if zaszlo(k, "szelest", f, 52) then
		dzwiek("szelest", 0.3, 1.2)
		k.napiecie = dzwiek("napiecie", 0.2, 1 + 0.05 * k.stopien)
		TS:Create(k.napiecie, TweenInfo.new(0.9 + 0.27 * k.petle), { Volume = 0.45 }):Play()
	end
	if zaszlo(k, "lina", f, 64) then
		dzwiek("tick", 0.18, 0.7)
	end

	-- drżenie: poświata przechodzi przez barwy rzadkości do wylosowanej (unique potem tęcza)
	if f >= 53 and not k.lot then
		local calosc = (WYB - 53) + 8 * k.petle
		local przeszlo = (f - 53) + 8 * k.petla
		local p = math.clamp(przeszlo / calosc, 0, 1)
		local n = #k.kolory
		local idx = math.clamp(math.floor(p * n) + 1, 1, n)
		local kol = k.kolory[idx]
		if k.tecza and idx >= n then
			kol = Color3.fromHSV((k.zegar * 1.2) % 1, 0.6, 1)
		end
		if idx ~= k.idx then
			k.idx = idx
			if idx > 1 then
				dzwiek("tick", 0.28, 0.9 + idx * 0.12)
			end
		end
		k.h.OutlineColor = kol
		k.h.OutlineTransparency = 0.7 - 0.6 * p
		k.swiatlo.Color = kol
		k.swiatlo.Range = 2 + 4 * p -- mocniej barwi cały pokój maga
		k.iskierki.Color = ColorSequence.new(kol)
		k.iskierki.Rate = 4 + 26 * p
		k.otwor.CFrame = CFrame.new(gora(k))
		if k.stopien >= 4 then
			s.wstrzas = math.max(s.wstrzas or 0, 0.015 + 0.03 * p)
		end
	end

	if zaszlo(k, "wybuch", f, WYB) then
		wybuch(s)
	end
	if k.lot then
		local t = k.zegar - k.lot.t0
		lotPrzedmiotu(s, t)
		-- kamera najeżdża na wylatujący przedmiot
		s.fokus = k.nosnik.Position - Vector3.new(0, 1.5, 0)
		s.najazd = (1 - (1 - math.clamp(t / 0.7, 0, 1)) ^ 2) * 0.9
		if k.tecza then
			k.h.OutlineColor = Color3.fromHSV((k.zegar * 0.8) % 1, 0.6, 1)
			k.swiatlo.Color = k.h.OutlineColor
			if k.slup and k.slup.Parent then
				k.slup.Color = Color3.fromHSV((k.zegar * 0.8 + 0.5) % 1, 0.55, 1)
			end
		end
	end
end

function S.sprzataj(s: any)
	local k = s.sak
	if k and k.napiecie then
		k.napiecie:Stop()
	end
	s.sak = nil
end

return S
