--[[
	KlientEfektowBroni — efekty broni legendarnych i Unique (Script, RunContext = Client, w kontenerze
	Workspace/EfektyBroni, budowa: swiat/efekty_broni/zbuduj.py). Wzór: swiat/efekty_broni/README.md.
	Zlecenie Pawła 2.12.2026 (assets/refs/paczka_karol_sety_2026-12-02/ZLECENIE.md, „Świecenie i animacje”), pierwsza
	sztuka: Kostur Czarnej Dziury (Kosmiczny Arcykot, Unique) — agent Karola 3.12.2026. Status: propozycja.

	Broń z efektami = uchwyt (Handle, MeshPart) z tagiem „EfektyBroni” i atrybutami:
	  Rzadkosc ("legendary" | "unique"), KolorEfektu (Color3), KolorEfektu2 (Color3, opcjonalnie),
	  Efekty ("aura,wciaganie,orbita,wir,puls,smuga,pyl,krytyk,pryzmat,swiatlo" — dowolny podzbiór),
	  OrbitaPredkosc (stopnie na sekundę), PromienEfektu (studa).
	Dzieci uchwytu (kopiowane razem z nim — Ubieranie, Aktorzy walki i świat klonują sam Handle):
	  Swiec_<nazwa>   MeshPart Neon jednego koloru — puls (atrybut Puls, Migotanie)
	  części z atrybutem Orbita (mnożnik prędkości) albo Wir (stopnie na sekundę) i Weld „RuchEfektu” W SOBIE
	                  (Part0 = Handle) — klient obraca C0 wokół osi Y zaczepu Efekt_Orbita
	  Attachment: Efekt_Iskry, Efekt_Orbita, Efekt_Smuga0, Efekt_Smuga1
	Klient tworzy efekty lokalnie (nic nie idzie przez sieć): aura i wciąganie (ParticleEmitter), smuga (Trail) przy
	zamachu, gwiezdny pył przy ruchu i zamachu, wybuch przy krytyku, PointLight (tylko własna broń), tęczowa obwódka
	Unique (Highlight, D-195). Budżet na telefon: własna broń ok. 24 cząsteczek/s w spoczynku, najwyżej ok. 40 w ruchu;
	broń innych graczy — połowa cząsteczek, bez PointLight; obwódka tylko na własnej i kilku najbliższych; niska jakość
	grafiki (1–3) — zostają same Swiec_ (bez cząsteczek, smugi, światła, obwódki i ruchu planet).
	Sygnały z gry (atrybuty uchwytu, liczniki — każda zmiana = zdarzenie): EfektAtak (smuga na 0,35 s), EfektKrytyk
	(wybuch). Bez nich smugę włącza szybki ruch czubka broni względem postaci (zamach wykryty sam).
	Haczyk testowy: Sygnaly/SterowanieKlienta ("stan" | "atak" | "krytyk", nazwa uchwytu).
]]
if not game:GetService("RunService"):IsStudio() then
	return
end

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local kontener = script.Parent
-- @proby: haczyk testowy, w wydaniu wycięty (tools/publikacja_bc.py)
local sterowanie = kontener:WaitForChild("Sygnaly"):WaitForChild("SterowanieKlienta")
-- @/proby

local TAG = kontener:GetAttribute("Tag") or "EfektyBroni"
local ZASIEG = kontener:GetAttribute("Zasieg") or 120 -- dalej od kamery: cząsteczki i ruch wyłączone
local PROG_ZAMACHU = kontener:GetAttribute("ProgZamachu") or 6 -- studa/s czubka względem postaci
local MAKS_OBWODEK = kontener:GetAttribute("MaksObwodekInnych") or 4 -- Highlight u innych (limit Robloxa 31)
local ISKRA = "rbxasset://textures/particles/sparkles_main.dds"
local gracz = Players.LocalPlayer

-- jakość grafiki: SavedQualityLevel 0 = automatyczna (traktowana jak średnia), 1–10 = poziom
local function jakosc(): number
	local ok, poziom = pcall(function()
		return UserSettings():GetService("UserGameSettings").SavedQualityLevel.Value
	end)
	if not ok or poziom == 0 then
		return 5
	end
	return poziom
end
local niska = jakosc() <= 3

local bronie = {} -- [Handle] = stan
-- liczniki do prób (haczyk „stan”): bronie naraz, zamachy (włączenia smugi), krytyki, bronie zdjęte
local licz = { broniMax = 0, zamachy = 0, krytyki = 0, zdjete = {} }

local function maEfekt(st, nazwa: string): boolean
	return st.efekty[nazwa] == true
end

local function wlasna(uchwyt: Instance): boolean
	local postac = gracz and gracz.Character
	if postac and uchwyt:IsDescendantOf(postac) then
		return true
	end
	if uchwyt:FindFirstAncestorWhichIsA("ViewportFrame") then
		return true -- podgląd w UI (przymierzalnia, EQ) jest zawsze lokalny
	end
	local x = uchwyt.Parent
	while x and x ~= workspace and x ~= game do
		local w = x:GetAttribute("WlascicielId")
		if w ~= nil then
			return gracz ~= nil and w == gracz.UserId
		end
		x = x.Parent
	end
	return false
end

local function jestWidok(uchwyt: Instance): boolean
	return uchwyt:FindFirstAncestorWhichIsA("ViewportFrame") ~= nil -- Highlight nie rysuje się w ViewportFrame
end

local function wSwiecie(uchwyt: Instance): boolean
	return uchwyt:IsDescendantOf(workspace) or uchwyt:FindFirstAncestorWhichIsA("WorldModel") ~= nil
end

local function sekwencja(a: Color3, b: Color3): ColorSequence
	return ColorSequence.new({ ColorSequenceKeypoint.new(0, a), ColorSequenceKeypoint.new(1, b) })
end

local function nowyEmiter(rodzic: Instance, nazwa: string, kolor: ColorSequence, rozmiar: number, zycie: NumberRange,
	predkosc: NumberRange): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Name = nazwa
	e.Texture = ISKRA
	e.Color = kolor
	e.LightEmission = 1
	e.LightInfluence = 0
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, rozmiar), NumberSequenceKeypoint.new(1, 0) })
	e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.1), NumberSequenceKeypoint.new(1, 1) })
	e.Lifetime = zycie
	e.Speed = predkosc
	e.Rate = 0
	e.Parent = rodzic
	return e
end

local function sprzataj(st)
	for _, o in st.utworzone do
		o:Destroy()
	end
	st.utworzone = {}
	for _, r in st.ruch do
		if r.weld.Parent then
			r.weld.C0 = r.c0
		end
	end
	for _, s in st.swiec do
		if s.czesc.Parent then
			s.czesc.Color = s.kolor
		end
	end
end

-- efekty jednej broni (wywoływane przy dodaniu i przy zmianie jakości)
local function zbuduj(st)
	sprzataj(st)
	st.ukryta = nil -- pętla klatki od nowa ustawi efekty schowanej broni
	local u = st.uchwyt
	st.wlasna = wlasna(u)
	niska = jakosc() <= 3
	if niska then
		return -- same Swiec_ (części modelu)
	end
	local k1, k2 = st.kolor, st.kolor2
	local pol = if st.wlasna then 1 else 0.5
	local iskry = u:FindFirstChild("Efekt_Iskry")
	local orbita = u:FindFirstChild("Efekt_Orbita")
	local s0, s1 = u:FindFirstChild("Efekt_Smuga0"), u:FindFirstChild("Efekt_Smuga1")
	if iskry and maEfekt(st, "aura") then
		local e = nowyEmiter(iskry, "EfektAura", sekwencja(k2, k1), 0.12, NumberRange.new(0.8, 1.4), NumberRange.new(0.2, 0.5))
		e.SpreadAngle = Vector2.new(180, 180)
		e.Rate = 10 * pol
		if maEfekt(st, "opad") then
			-- pył opada wokół postaci (Ninja: srebrny pył księżyca)
			e.Acceleration = Vector3.new(0, -1.2, 0)
			e.Lifetime = NumberRange.new(1.2, 1.8)
		end
		table.insert(st.utworzone, e)
	end
	if maEfekt(st, "luki") then
		-- łuki elektryczne: Beam między parami zaczepów Efekt_Luk0–1, Efekt_Luk2–3, …; kształt i widoczność
		-- losowane w pętli klatki (migotanie)
		st.luki = {}
		local n = 0
		while u:FindFirstChild("Efekt_Luk" .. n) and u:FindFirstChild("Efekt_Luk" .. (n + 1)) do
			local b = Instance.new("Beam")
			b.Name = "EfektLuk" .. n
			b.Attachment0, b.Attachment1 = u:FindFirstChild("Efekt_Luk" .. n), u:FindFirstChild("Efekt_Luk" .. (n + 1))
			b.Color = sekwencja(Color3.new(1, 1, 1), k1)
			b.LightEmission = 1
			b.LightInfluence = 0
			b.Width0, b.Width1 = 0.06, 0.03
			b.Segments = 8
			b.FaceCamera = true
			b.Parent = u
			table.insert(st.luki, b)
			table.insert(st.utworzone, b)
			n += 2
		end
	end
	if iskry and maEfekt(st, "wciaganie") then
		-- niewidoczny dysk w płaszczyźnie XZ zaczepu: drobinki światła płyną z brzegu do środka („wciąga światło”)
		local r = u:GetAttribute("PromienEfektu") or 0.7
		local dysk = Instance.new("Part")
		dysk.Name = "EfektDysk"
		dysk.Size = Vector3.new(2 * r, 0.05, 2 * r)
		dysk.Transparency = 1
		dysk.CanCollide, dysk.CanTouch, dysk.CanQuery, dysk.Massless = false, false, false, true
		dysk.CastShadow = false
		dysk.CFrame = iskry.WorldCFrame
		local spaw = Instance.new("WeldConstraint")
		spaw.Part0, spaw.Part1 = u, dysk
		spaw.Parent = dysk
		dysk.Parent = u
		local e = nowyEmiter(dysk, "EfektWciaganie", sekwencja(k2, k1), 0.08, NumberRange.new(0.9, 1.1),
			NumberRange.new(0.5, 0.7))
		e.Shape = Enum.ParticleEmitterShape.Disc
		e.ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward
		e.ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface
		e.EmissionDirection = Enum.NormalId.Top
		e.LockedToPart = true
		e.Rate = 14 * pol
		table.insert(st.utworzone, dysk)
	end
	if s1 and maEfekt(st, "pyl") then
		local e = nowyEmiter(s1, "EfektPyl", sekwencja(k2, k1), 0.1, NumberRange.new(0.5, 0.9), NumberRange.new(0.1, 0.4))
		e.SpreadAngle = Vector2.new(180, 180)
		e.Drag = 2
		e.Acceleration = Vector3.new(0, -0.6, 0)
		st.pyl = e
		table.insert(st.utworzone, e)
	end
	if s0 and s1 and maEfekt(st, "smuga") then
		local t = Instance.new("Trail")
		t.Name = "EfektSmuga"
		t.Attachment0, t.Attachment1 = s0, s1
		t.Color = sekwencja(k2, k1)
		t.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.15), NumberSequenceKeypoint.new(1, 1) })
		t.WidthScale = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(1, 0.3) })
		t.Lifetime = 0.25
		t.MinLength = 0.05
		t.LightEmission = 1
		t.LightInfluence = 0
		t.Enabled = false
		t.Parent = u
		st.smuga = t
		table.insert(st.utworzone, t)
	end
	if orbita and maEfekt(st, "krytyk") then
		local e = nowyEmiter(orbita, "EfektKrytyk", sekwencja(Color3.new(1, 1, 1), k1), 0.25, NumberRange.new(0.35, 0.6),
			NumberRange.new(4, 7))
		e.SpreadAngle = Vector2.new(180, 180)
		e.Drag = 4
		st.wybuch = e
		table.insert(st.utworzone, e)
	end
	if st.wlasna and iskry and maEfekt(st, "swiatlo") then
		local l = Instance.new("PointLight")
		l.Name = "EfektSwiatlo"
		l.Color = k1
		l.Brightness = 1
		l.Range = 6
		l.Shadows = false
		l.Parent = iskry
		st.swiatlo = l
		table.insert(st.utworzone, l)
	end
	if maEfekt(st, "pryzmat") and not jestWidok(u) then
		local h = Instance.new("Highlight")
		h.Name = "EfektPryzmat"
		h.Adornee = u
		h.FillTransparency = 0.92
		h.OutlineTransparency = 0.15
		h.DepthMode = Enum.HighlightDepthMode.Occluded
		h.Enabled = st.wlasna
		h.Parent = u
		st.pryzmat = h
		table.insert(st.utworzone, h)
	end
end

local function dodaj(uchwyt: Instance)
	if bronie[uchwyt] or not uchwyt:IsA("BasePart") or not wSwiecie(uchwyt) then
		return
	end
	local efekty = {}
	for nazwa in string.gmatch(tostring(uchwyt:GetAttribute("Efekty") or ""), "[^,%s]+") do
		efekty[nazwa] = true
	end
	local kolor = uchwyt:GetAttribute("KolorEfektu")
	if typeof(kolor) ~= "Color3" then
		kolor = Color3.fromRGB(170, 120, 255)
	end
	local kolor2 = uchwyt:GetAttribute("KolorEfektu2")
	if typeof(kolor2) ~= "Color3" then
		kolor2 = kolor
	end
	local st = {
		uchwyt = uchwyt, efekty = efekty, kolor = kolor, kolor2 = kolor2, utworzone = {}, swiec = {}, ruch = {},
		faza = math.random() * 10, kat = 0, wir = 0, zamachDo = 0, poprzedni = nil, licznikAtak = 0, licznikKrytyk = 0,
	}
	local orbita = uchwyt:FindFirstChild("Efekt_Orbita")
	for _, c in uchwyt:GetChildren() do
		if c:IsA("BasePart") then
			-- puls: części Swiec_ i każda inna część Neon z atrybutem Puls (np. ogniki legend krążące po orbicie)
			if string.sub(c.Name, 1, 6) == "Swiec_" or (c:GetAttribute("Puls") ~= nil and c.Material == Enum.Material.Neon) then
				table.insert(st.swiec, { czesc = c, kolor = c.Color, puls = c:GetAttribute("Puls") or 0.3,
					migotanie = c:GetAttribute("Migotanie") == true })
			end
			local w = c:FindFirstChild("RuchEfektu")
			local mnoznik, wir = c:GetAttribute("Orbita"), c:GetAttribute("Wir")
			if orbita and w and w:IsA("Weld") and (mnoznik or wir) then
				table.insert(st.ruch, { weld = w, c0 = w.C0, mnoznik = mnoznik, wir = wir })
			end
		end
	end
	st.os = if orbita then orbita.CFrame else nil -- układ osi w układzie uchwytu
	bronie[uchwyt] = st
	local m, x = nil, uchwyt.Parent
	while x and x ~= workspace and x ~= game do
		if x:IsA("Model") then
			m = x -- najwyższy model pod Workspace (kot w świecie, aktor walki)
		end
		x = x.Parent
	end
	st.model = m and m.Name or ""
	local ile = 0
	for _ in bronie do
		ile += 1
	end
	licz.broniMax = math.max(licz.broniMax, ile)
	zbuduj(st)
	st.polaczenia = {
		uchwyt:GetAttributeChangedSignal("EfektAtak"):Connect(function()
			st.zamachDo = os.clock() + 0.35
		end),
		uchwyt:GetAttributeChangedSignal("EfektKrytyk"):Connect(function()
			licz.krytyki += 1
			st.krytyki = (st.krytyki or 0) + 1
			if st.wybuch then
				st.wybuch:Emit(if st.wlasna then 24 else 12)
			end
		end),
		uchwyt.AncestryChanged:Connect(function()
			if not wSwiecie(uchwyt) then
				table.insert(licz.zdjete, { wlasna = st.wlasna, zamachy = st.zamachy or 0, krytyki = st.krytyki or 0,
					model = st.model or "" })
				sprzataj(st)
				for _, p in st.polaczenia do
					p:Disconnect()
				end
				bronie[uchwyt] = nil
			end
		end),
	}
end

for _, u in CollectionService:GetTagged(TAG) do
	dodaj(u)
end
CollectionService:GetInstanceAddedSignal(TAG):Connect(dodaj)

pcall(function()
	UserSettings():GetService("UserGameSettings"):GetPropertyChangedSignal("SavedQualityLevel"):Connect(function()
		for _, st in bronie do
			zbuduj(st)
		end
	end)
end)

-- obwódki Unique: własna broń zawsze, u innych najbliższe kamerze (co 0,5 s)
local function obwodki()
	local kamera = workspace.CurrentCamera
	if not kamera then
		return
	end
	local inne = {}
	for u, st in bronie do
		if st.pryzmat then
			if st.ukryta or niska then
				st.pryzmat.Enabled = false
			elseif st.wlasna then
				st.pryzmat.Enabled = true
			else
				table.insert(inne, { st = st, d = (u.Position - kamera.CFrame.Position).Magnitude })
				st.pryzmat.Enabled = false
			end
		end
	end
	table.sort(inne, function(a, b)
		return a.d < b.d
	end)
	for i = 1, math.min(MAKS_OBWODEK, #inne) do
		if inne[i].d < ZASIEG * 0.5 then
			inne[i].st.pryzmat.Enabled = true
		end
	end
end

local czasObwodek = 0
RunService.RenderStepped:Connect(function(dt)
	local teraz = os.clock()
	local kamera = workspace.CurrentCamera
	local oko = kamera and kamera.CFrame.Position or Vector3.zero
	czasObwodek += dt
	if czasObwodek > 0.5 then
		czasObwodek = 0
		-- czyja broń: WlascicielId bywa ustawiany po wstawieniu modelu (walka) — sprawdzane co 0,5 s
		for u, st in bronie do
			if wlasna(u) ~= st.wlasna then
				zbuduj(st)
			end
		end
		obwodki()
	end
	for u, st in bronie do
		local daleko = (u.Position - oko).Magnitude > ZASIEG
		-- broń schowana (świat: BronWyjeta = false → Transparency 1) albo ukryta z postacią: efekty gasną
		local ukryta = u.Transparency >= 0.99 or u.LocalTransparencyModifier >= 0.99
		if ukryta ~= st.ukryta then
			st.ukryta = ukryta
			for _, o in st.utworzone do
				if o:IsA("ParticleEmitter") or o:IsA("Light") or o:IsA("Highlight") or o:IsA("Beam") then
					o.Enabled = not ukryta
				elseif o:IsA("BasePart") then
					for _, e in o:GetChildren() do
						if e:IsA("ParticleEmitter") then e.Enabled = not ukryta end
					end
				end
			end
		end
		if ukryta then
			continue
		end
		-- puls Swiec_ (także na niskiej jakości: to tylko kolor)
		local t = teraz + st.faza
		for _, s in st.swiec do
			local f = if s.migotanie then math.sin(t * 9) * 0.6 + math.sin(t * 2.3) * 0.4 else math.sin(t * 3.9)
			local p = s.puls * f * 0.35
			s.czesc.Color = if p >= 0 then s.kolor:Lerp(Color3.new(1, 1, 1), p) else s.kolor:Lerp(Color3.new(0, 0, 0), -p)
		end
		if niska or daleko then
			continue
		end
		-- orbita planet i wir galaktyki: obrót C0 wokół osi Y zaczepu Efekt_Orbita (w układzie uchwytu)
		if st.os and #st.ruch > 0 then
			local predkosc = u:GetAttribute("OrbitaPredkosc") or 55
			st.kat += math.rad(predkosc) * dt
			st.wir += dt
			for _, r in st.ruch do
				local kat = if r.mnoznik then st.kat * r.mnoznik else math.rad(r.wir) * st.wir
				r.weld.C0 = st.os * CFrame.Angles(0, kat, 0) * st.os:Inverse() * r.c0
			end
		end
		if st.swiatlo then
			st.swiatlo.Brightness = 0.9 + 0.3 * math.sin(t * 3.9)
		end
		if st.luki and teraz >= (st.lukiDo or 0) then
			st.lukiDo = teraz + 0.06 + math.random() * 0.08
			for _, b in st.luki do
				b.Enabled = math.random() < 0.6
				b.CurveSize0 = (math.random() - 0.5) * 1.2
				b.CurveSize1 = (math.random() - 0.5) * 1.2
			end
		end
		if st.pryzmat then
			local h = (teraz * 0.33) % 1
			st.pryzmat.OutlineColor = Color3.fromHSV(h, 0.55, 1)
			st.pryzmat.FillColor = Color3.fromHSV((h + 0.5) % 1, 0.4, 1)
		end
		-- zamach: czubek szybko porusza się względem postaci → smuga i gwiezdny pył
		local czubek = u:FindFirstChild("Efekt_Smuga1")
		local korzen = u.AssemblyRootPart
		if czubek and korzen then
			local wzgl = korzen.CFrame:PointToObjectSpace(czubek.WorldPosition)
			if st.poprzedni and dt > 0 and (wzgl - st.poprzedni).Magnitude / dt > PROG_ZAMACHU then
				st.zamachDo = teraz + 0.25
			end
			st.poprzedni = wzgl
		end
		local zamach = teraz < st.zamachDo
		if zamach and not st.wZamachu then
			licz.zamachy += 1
			st.zamachy = (st.zamachy or 0) + 1
		end
		st.wZamachu = zamach
		if st.smuga then
			st.smuga.Enabled = zamach
		end
		-- ruch postaci z przesunięcia korzenia (kot w świecie jest kotwiczony i przestawiany co klatkę — bez prędkości)
		local idzie = false
		if korzen then
			local p = korzen.Position
			if st.korzenPoprz and dt > 0 then
				idzie = ((p - st.korzenPoprz) * Vector3.new(1, 0, 1)).Magnitude / dt > 4
			end
			st.korzenPoprz = p
		end
		if st.pyl then
			local pol = if st.wlasna then 1 else 0.5
			st.pyl.Rate = (if zamach then 16 elseif idzie then 6 else 0) * pol
		end
	end
end)

-- @proby
sterowanie.OnInvoke = function(co, nazwa)
	if co == "stan" then
		local lista = {}
		for u, st in bronie do
			table.insert(lista, { nazwa = u.Name, model = st.model, wlasna = st.wlasna, ruch = #st.ruch,
				swiec = #st.swiec, utworzone = #st.utworzone, niska = niska, ukryta = st.ukryta == true,
				zamachy = st.zamachy or 0, krytyki = st.krytyki or 0,
				pryzmat = st.pryzmat ~= nil and st.pryzmat.Enabled, kat = st.kat })
		end
		return { bronie = lista, licz = licz }
	end
	for u, st in bronie do
		if nazwa == nil or u.Name == nazwa then
			if co == "atak" then
				st.zamachDo = os.clock() + 0.35
			elseif co == "krytyk" and st.wybuch then
				st.wybuch:Emit(24)
			end
		end
	end
	return true
end
-- @/proby

kontener:SetAttribute("KlientEfektowGotowy", true)
