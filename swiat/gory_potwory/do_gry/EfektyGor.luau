--[[
	EfektyGor — własny wygląd umiejętności potworów Gór (Whipcream Peaks) w walce v2. Tylko w Studio (próbne walki,
	swiat/gory_potwory/do_gry/walka.py); dopisuje nazwy do rejestrów Efekty3D U TEGO KLIENTA, wspólne pliki walk bez
	zmian. Klocki i materiały wbudowane, bez uploadów, bez świateł i bez kolczastych gwiazdek. Wszystko powstaje
	w folderze sceny i znika z fx:wyczysc().

	Język Gór: lód w kanciastych soplach, śnieg w kopułach i kłębach, granit w odłupkach, dzwon jako kręgi z brązu
	i lodowego błękitu rozchodzące się po ziemi.

	Pociski: sopel (Ice Shard), oddech (Frost Breath yeti: oddech nisko nad ziemią, za nim rząd sopli z ziemi), wiatr (Summit Wind Pasterza: wiatr idzie
	         za latarnią, wstęgi i śnieg), fala_dzwonu (Bell Toll: fala po ziemi od kostura), owca_bieg (Stone Sheep:
	         owca wyskakuje z Pasterza i bodzie cel).
	Wybuchy: lod_gor (odpryski lodu i krąg szronu), szron (szczęki z sopli zamykają się wokół celu), granit (szarża barana),
	         dzwon i dzwon_wielki (kręgi dzwonu), krysztal (pazury świstaka), zaspa (kopuły śniegu zamykają nogi celu),
	         sniezny_glaz (głaz yeti rozbija się na bryły śniegu), owca (uderzenie rogami, cel pada na plecy);
	         aura gwizd (gwizd świstaka leci pierścieniami, wraca echem i wzmacnia go).
	Unik świstaka: nora w ziemi (strażnik nory, M.nowaWalka).

	Użycie: require(this).zarejestruj(require(TestWalki2.Moduly.Efekty3D))
]]
local M = {}

local los = Random.new()

local function hex(h: string): Color3
	return Color3.fromHex(h)
end

local function gladko(x: number): number
	x = math.clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end

-- wyrastanie z przestrzeleniem
local function sprezyscie(x: number): number
	x = math.clamp(x, 0, 1)
	return 1 + 2.2 * (x - 1) ^ 3 + 1.2 * (x - 1) ^ 2
end

local LOD = { "#5CC8F0", "#8AD8F8", "#3FA6DC", "#B4E6FA" } -- nasycone: w jasnym dniu blady lód wychodzi biały
local SNIEG = { hex("#F2F7FF"), hex("#D9E6F5"), hex("#C2D6EC") }
local SNIEG_HEX = { "#F2F7FF", "#D9E6F5", "#C2D6EC" }
local GRANIT = { "#6E6A8C", "#8E8AA8", "#4A4766", "#A9A6C4" }
local BRAZ, BRAZ_JASNY, LOD_KRAG = "#B5651D", "#E09A2B", "#2FB4EE"

-- punkt ziemi pod pozycją: spód modelu aktora stojącego najbliżej (stopy celu stoją na płycie sceny), a bez aktora —
-- pierwsza stała, widoczna część pod spodem poza sceną walki
local function ziemia(fx, poz: Vector3, s: number): Vector3
	local naj, odl = nil, 9
	for _, m in fx.folder:GetChildren() do
		if m:IsA("Model") then
			local ok, cf, rozm = pcall(m.GetBoundingBox, m)
			if ok then
				local d = Vector2.new(cf.Position.X - poz.X, cf.Position.Z - poz.Z).Magnitude
				local spod = cf.Position.Y - rozm.Y / 2
				if d < odl and spod < poz.Y then
					naj, odl = spod, d
				end
			end
		end
	end
	if naj then
		return Vector3.new(poz.X, naj, poz.Z)
	end
	local par = RaycastParams.new()
	par.FilterType = Enum.RaycastFilterType.Exclude
	local wyklucz = { fx.folder }
	for _ = 1, 6 do
		par.FilterDescendantsInstances = wyklucz
		local w = workspace:Raycast(poz + Vector3.new(0, 1, 0), Vector3.new(0, -40, 0), par)
		if not w then
			break
		end
		local i = w.Instance
		if i:IsA("Terrain") or (i:IsA("BasePart") and i.Anchored and i.CanCollide and i.Transparency < 0.9) then
			return w.Position
		end
		table.insert(wyklucz, i)
	end
	return poz - Vector3.new(0, 2.5 * s, 0)
end

-- skąd przyszedł cios: poziomy kierunek od celu w stronę atakującego (najdalszy model aktora w scenie; cel stoi
-- w punkcie trafienia). Bez drugiego aktora — w bok kadru.
local function odNapastnika(fx, poz: Vector3): Vector3
	local naj, odl = nil, 2.5
	for _, m in fx.folder:GetChildren() do
		if m:IsA("Model") then
			local ok, cf = pcall(m.GetBoundingBox, m)
			if ok then
				local w = Vector3.new(cf.Position.X - poz.X, 0, cf.Position.Z - poz.Z)
				if w.Magnitude > odl and w.Magnitude < 60 then
					naj, odl = w.Unit, w.Magnitude
				end
			end
		end
	end
	if naj then
		return naj
	end
	local kam = workspace.CurrentCamera
	local patrz = if kam then (poz - kam.CFrame.Position) * Vector3.new(1, 0, 1) else Vector3.zAxis
	return if patrz.Magnitude > 1e-3 then patrz.Unit:Cross(Vector3.yAxis) else Vector3.xAxis
end

------------------------------------------------------------------ cegiełki
-- odpryski: podłużne (lód) albo krępe (granit, śnieg) kawałki lecą łukiem, koziołkują i gasną
local function odpryski(fx, poz: Vector3, kolory: { string }, ile: number, predkosc: number, rozmiar: number, mat: Enum.Material, czas: number, podluzne: boolean)
	local lista = {}
	for i = 1, ile do
		local kier = Vector3.new(los:NextNumber(-1, 1), los:NextNumber(0.25, 1.2), los:NextNumber(-1, 1)).Unit
		local r = rozmiar * los:NextNumber(0.6, 1.15)
		local p = fx:czesc({ Name = "OdpryskGor", Size = if podluzne then Vector3.new(r * 0.45, r * 0.45, r * 1.7) else Vector3.new(r * 1.2, r * 0.75, r),
			Color = hex(kolory[(i - 1) % #kolory + 1]), Material = mat, Transparency = if mat == Enum.Material.Glass then 0.2 else 0 })
		lista[i] = { p = p, poz = poz, v = kier * predkosc * los:NextNumber(0.6, 1.1), t0 = p.Transparency,
			w = Vector3.new(los:NextNumber(-9, 9), los:NextNumber(-9, 9), los:NextNumber(-9, 9)),
			obr = CFrame.Angles(los:NextNumber(0, 6), los:NextNumber(0, 6), 0) }
	end
	local wiek = 0
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			local u = wiek / czas
			if u >= 1 then
				return false
			end
			for _, o in lista do
				o.v += Vector3.new(0, -36, 0) * d
				o.poz += o.v * d
				o.obr *= CFrame.Angles(o.w.X * d, o.w.Y * d, o.w.Z * d)
				o.p.CFrame = CFrame.new(o.poz) * o.obr
				if u > 0.55 then
					o.p.Transparency = o.t0 + (1 - o.t0) * (u - 0.55) / 0.45
				end
			end
			return true
		end,
		zniszcz = function()
			for _, o in lista do
				o.p:Destroy()
			end
		end,
	})
end

-- krąg: prawdziwy pierścień z odcinków (nie dysk), rośnie od r0 do r1 i gaśnie; opoz = start po tylu sekundach
local function krag(fx, srodek: Vector3, kolor: string, r0: number, r1: number, czas: number, opoz: number, grubosc: number)
	local N = 16
	local seg = {}
	for i = 1, N do
		seg[i] = fx:czesc({ Name = "KragGor", Size = Vector3.new(0.2, 0.22, grubosc), Color = hex(kolor), Material = Enum.Material.SmoothPlastic,
			Transparency = 1 })
	end
	local wiek = -opoz
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			if wiek < 0 then
				return true
			end
			local u = wiek / czas
			if u >= 1 then
				return false
			end
			local r = r0 + (r1 - r0) * (1 - (1 - u) ^ 4)
			local dl = 2 * math.pi * r / N * 1.04
			local tr = if u < 0.5 then 0.05 else 0.05 + 0.95 * ((u - 0.5) / 0.5) ^ 2
			for i, p in seg do
				local kat = (i - 1) / N * 2 * math.pi
				p.Size = Vector3.new(dl, 0.22, grubosc * (1 - 0.5 * u))
				p.CFrame = CFrame.new(srodek) * CFrame.Angles(0, kat, 0) * CFrame.new(0, 0, r)
				p.Transparency = tr
			end
			return true
		end,
		zniszcz = function()
			for _, p in seg do
				p:Destroy()
			end
		end,
	})
end

-- kanciasty sopel z klocków: trzon z dwóch skrzyżowanych beleczek i dwa coraz cieńsze człony (oś −Z = czubek)
local function sopelCzesci(fx, s: number, kolorTrzon: string, kolorCzubek: string)
	local czesci = {}
	for i, w in { { 0.52, 1.7, 0.0, kolorTrzon }, { 0.34, 0.95, -1.25, kolorTrzon }, { 0.17, 0.7, -2.0, kolorCzubek } } do
		for obr = 0, 1 do
			local p = fx:czesc({ Name = "Sopel", Size = Vector3.new(w[1] * s, w[1] * s, w[2] * s), Color = hex(w[4]), Material = Enum.Material.Glass,
				Transparency = if i == 3 then 0 else 0.08 })
			table.insert(czesci, { p, CFrame.new(0, 0, w[3] * s) * CFrame.Angles(0, 0, obr * math.pi / 4) })
		end
	end
	return czesci
end

-- lot jak w Efekty3D (łuk, obrót wzdłuż lotu, unik mija cel, grot kończy lot przed powierzchnią)
local function lot(fx, czesci, od: Vector3, do_: Vector3, czas: number, opcje)
	local wiek = 0
	local luk = opcje.luk or 0
	local cel = do_
	if opcje.chybiony then
		cel = do_ + (do_ - od).Unit * 6 + Vector3.new(0, 1.2, 0)
	elseif opcje.grot and opcje.grot > 0 then
		for _ = 1, 4 do
			local styczna = (cel - od) - Vector3.new(0, 4 * luk, 0)
			if styczna.Magnitude < 1e-3 then
				break
			end
			cel = do_ - styczna.Unit * opcje.grot
		end
	end
	local poprz = od
	local obr = 0
	local function ustaw(u: number)
		local p = od:Lerp(cel, u) + Vector3.new(0, luk * 4 * u * (1 - u), 0)
		local kier = p - poprz
		local cf = if kier.Magnitude > 1e-3 then CFrame.lookAt(p, p + kier) else CFrame.lookAt(p, cel)
		obr += opcje.wirowanie or 0
		cf *= CFrame.Angles(0, 0, obr)
		for _, c in czesci do
			c[1].CFrame = cf * c[2]
		end
		poprz = p
	end
	ustaw(0)
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			local u = math.min(wiek / math.max(czas, 0.01), 1)
			ustaw(if opcje.chybiony then u * 1.25 else u)
			if u >= 1 then
				if opcje.naKoniec then
					task.spawn(opcje.naKoniec)
				end
				return false
			end
			return true
		end,
		zniszcz = function()
			for _, c in czesci do
				c[1]:Destroy()
			end
		end,
	})
end

-- strumień kłębów od źródła do celu, coraz szerszy (stożek): czoło idzie z czasem, za nim kłęby gasną
local function strumien(fx, od: Vector3, do_: Vector3, czas: number, opcje, kolory: { Color3 }, rozrzut: number, smugi: number, wielkosc: number?)
	local cel = do_
	if opcje.chybiony then
		cel = do_ + (do_ - od).Unit * 6 + Vector3.new(0, 1.2, 0)
	end
	local kier = cel - od
	local jedn = if kier.Magnitude > 1e-3 then kier.Unit else Vector3.zAxis
	local bok = jedn:Cross(Vector3.yAxis)
	bok = if bok.Magnitude > 1e-3 then bok.Unit else Vector3.xAxis
	local gora = bok:Cross(jedn)
	local wk = wielkosc or 1
	local pasma = {}
	for i = 1, smugi do
		pasma[i] = { p = fx:czesc({ Name = "SmugaWiatru", Size = Vector3.new(0.16, 0.16, 3.6), Color = hex("#F2F7FF"), Material = Enum.Material.SmoothPlastic,
			Transparency = 0.25 }), faza = i / smugi * 2 * math.pi, opoz = (i - 1) * 0.07 }
	end
	local wiek, nast = 0, 0
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			local u = math.min(wiek / math.max(czas, 0.01), 1)
			nast -= d
			while nast <= 0 do
				nast += 0.024
				for _, w in { u, u * los:NextNumber(0.5, 0.95), u * los:NextNumber(0.05, 0.6) } do
					local r = 0.15 + rozrzut * w
					local p = od:Lerp(cel, w) + bok * los:NextNumber(-r, r) + gora * los:NextNumber(-r, r) * 0.7
					fx:kula(p, kolory[los:NextInteger(1, #kolory)], (0.7 + 1.0 * w) * wk, (1.5 + 2.4 * w) * wk, 0.42, Enum.Material.SmoothPlastic, 0.2)
				end
			end
			for _, s in pasma do -- smugi wiatru kręcą się wokół osi strumienia
				local w = math.clamp(u * 1.15 - s.opoz, 0, 1)
				local r = 0.25 + rozrzut * 0.8 * w
				local kat = s.faza + w * 7
				local p = od:Lerp(cel, w) + (bok * math.cos(kat) + gora * math.sin(kat)) * r
				s.p.CFrame = CFrame.lookAt(p, p + jedn + (bok * -math.sin(kat) + gora * math.cos(kat)) * 0.5)
				s.p.Transparency = if w >= 1 or w <= 0 then 1 else 0.25
			end
			if u >= 1 then
				if opcje.naKoniec then
					task.spawn(opcje.naKoniec)
				end
				return false
			end
			return true
		end,
		zniszcz = function()
			for _, s in pasma do
				s.p:Destroy()
			end
		end,
	})
end

-- rzeczy wyrastające z ziemi: każda ma funkcję ustaw(k, zanik) (k = 0…1 z przestrzeleniem); rosną falą, stoją, chowają się
local function wyrastanie(fx, lista, wzrost: number, trwa: number, zanik: number)
	local wiek = 0
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			if wiek >= wzrost + trwa + zanik + 0.3 then
				return false
			end
			for _, o in lista do
				local t = wiek - o.opoz
				if t <= 0 then
					o.ustaw(0, 1)
				elseif t < wzrost + trwa then
					o.ustaw(sprezyscie(t / wzrost), 0)
				else
					local z = math.clamp((t - wzrost - trwa) / zanik, 0, 1)
					o.ustaw(1 - z * z * z, z)
				end
			end
			return true
		end,
		zniszcz = function()
			for _, o in lista do
				for _, p in o.czesci do
					p:Destroy()
				end
			end
		end,
	})
end

------------------------------------------------------------------ pociski
-- Ice Shard (Windcairn): kanciasty sopel leci prosto, lekko wiruje, zostawia lodową smugę i płatki
local function sopel(fx, od: Vector3, do_: Vector3, czas: number, opcje)
	opcje = opcje or {}
	local czesci = sopelCzesci(fx, 1.35, "#2FB4EE", "#DDF4FF")
	fx:trail(czesci[1][1], Vector3.new(0, 0.3, 0.8), Vector3.new(0, -0.3, 0.8), hex(LOD[2]), 0.28, 1.0)
	fx:emiter(czesci[1][1], { Color = ColorSequence.new(hex("#F2F7FF"), hex(LOD[2])), Rate = 30, Lifetime = NumberRange.new(0.25, 0.5),
		Speed = NumberRange.new(0.4, 1.6), SpreadAngle = Vector2.new(50, 50), Acceleration = Vector3.new(0, -9, 0),
		Size = NumberSequence.new(0.24, 0.04), LightEmission = 0.1 })
	if opcje.luk == nil then
		opcje.luk = 0.25
	end
	opcje.wirowanie = 0.22
	return lot(fx, czesci, od, do_, czas, opcje)
end

------------------------------------------------------------------ wybuchy
local function wLod(fx, poz: Vector3, s: number)
	fx:kula(poz, hex(LOD[2]), 0.7 * s, 3.2 * s, 0.22, nil, 0.3)
	odpryski(fx, poz, LOD, 9, 13 * s, 0.6 * s, Enum.Material.Glass, 0.75, true)
	krag(fx, ziemia(fx, poz, s) + Vector3.new(0, 0.12, 0), LOD_KRAG, 0.4 * s, 3.6 * s, 0.5, 0, 0.3)
	fx:iskry(poz, SNIEG, 10, 10, 0.9 * s, 22)
end

-- Bell Charge (Bellhorn Ram): odłupki granitu i kłąb śniegu spod kopyt
local function wGranit(fx, poz: Vector3, s: number)
	fx:kula(poz, hex("#F2F7FF"), 0.9 * s, 4.2 * s, 0.38, Enum.Material.SmoothPlastic, 0.4)
	odpryski(fx, poz, GRANIT, 8, 14 * s, 0.75 * s, Enum.Material.Slate, 0.85, false)
	krag(fx, ziemia(fx, poz, s) + Vector3.new(0, 0.12, 0), "#C9CCE0", 0.5 * s, 4.4 * s, 0.5, 0, 0.35)
	fx:iskry(poz, SNIEG, 10, 11, 1.0 * s, 26)
end

-- kręgi dzwonu: brąz, lodowy błękit, brąz — każdy następny startuje chwilę później i idzie dalej
local function kregiDzwonu(fx, poz: Vector3, s: number, zasieg: number, ile: number)
	local g = ziemia(fx, poz, s) + Vector3.new(0, 0.14, 0)
	fx:kula(poz, hex(LOD[1]), 0.6 * s, 2.6 * s, 0.2, nil, 0.3)
	for i = 1, ile do
		krag(fx, g, if i % 2 == 1 then BRAZ else LOD_KRAG, 0.5 * s, zasieg * s * (0.7 + 0.15 * i), 0.6 + 0.08 * i, (i - 1) * 0.12, 0.6)
	end
	fx:iskry(poz, { hex(BRAZ), hex(BRAZ_JASNY), hex(LOD[2]) }, 10, 9, 0.9 * s, 20)
end

local function wDzwon(fx, poz: Vector3, s: number)
	kregiDzwonu(fx, poz, s, 5.0, 3)
end

-- Pickaxe Flurry (Cragtooth Marmot): drobne odpryski kryształu spod pazurów
local function wKrysztal(fx, poz: Vector3, s: number)
	fx:kula(poz, hex(LOD[2]), 0.4 * s, 1.8 * s, 0.16, nil, 0.35)
	odpryski(fx, poz, LOD, 7, 15 * s, 0.4 * s, Enum.Material.Glass, 0.55, true)
end

-- Snowdrift (Windcairn): kopuły śniegu wyrastają falą wokół nóg celu, trzymają go i zapadają się
local function wZaspa(fx, poz: Vector3, s: number)
	local g = ziemia(fx, poz, s)
	local lista = {}
	for i = 1, 8 do
		local kat = i / 8 * 2 * math.pi + los:NextNumber(-0.2, 0.2)
		local odl = (if i % 2 == 0 then 1.0 else 2.0) * s
		local r = los:NextNumber(1.1, 1.5) * s * (if i % 2 == 0 then 1.3 else 0.9)
		local srodek = g + Vector3.new(math.cos(kat) * odl, 0, math.sin(kat) * odl)
		local p = fx:czesc({ Name = "KopulaSniegu", Shape = Enum.PartType.Ball, Size = Vector3.one * 0.1, Color = SNIEG[(i - 1) % 3 + 1],
			Material = Enum.Material.SmoothPlastic })
		table.insert(lista, { czesci = { p }, opoz = (if i % 2 == 0 then 0 else 0.07) + i * 0.012, ustaw = function(k: number, zanik: number)
			local rr = math.max(r * k, 0.05)
			p.Size = Vector3.one * rr * 2
			p.CFrame = CFrame.new(srodek + Vector3.new(0, rr * 0.15 - rr * 1.5 * zanik, 0))
			p.Transparency = zanik * zanik
		end })
	end
	wyrastanie(fx, lista, 0.3, 0.85, 0.45)
	krag(fx, g + Vector3.new(0, 0.12, 0), LOD_KRAG, 0.5 * s, 4.6 * s, 0.55, 0, 0.5)
	fx:iskry(g + Vector3.new(0, 1.6 * s, 0), SNIEG, 16, 10, 1.1 * s, 14)
end

-- bryły śniegu rozlatujące się z punktu (głaz yeti po uderzeniu)
local function wSnieznyGlaz(fx, poz: Vector3, s: number)
	fx:kula(poz, hex("#F2F7FF"), 1.3 * s, 5.6 * s, 0.42, Enum.Material.SmoothPlastic, 0.3)
	local bryly = {}
	for i = 1, 9 do
		local kier = Vector3.new(los:NextNumber(-1, 1), los:NextNumber(0.3, 1.1), los:NextNumber(-1, 1)).Unit
		local r = los:NextNumber(0.9, 1.6) * s
		bryly[i] = { p = fx:czesc({ Name = "BrylaSniegu", Shape = Enum.PartType.Ball, Size = Vector3.one * r, Color = SNIEG[(i - 1) % 3 + 1],
			Material = Enum.Material.SmoothPlastic }), poz = poz, v = kier * los:NextNumber(9, 15) * s, r = r }
	end
	local wiek = 0
	fx:dodaj({
		krok = function(_, d)
			wiek += d
			local u = wiek / 0.8
			if u >= 1 then
				return false
			end
			for _, b in bryly do
				b.v += Vector3.new(0, -34, 0) * d
				b.poz += b.v * d
				b.p.CFrame = CFrame.new(b.poz)
				b.p.Size = Vector3.one * b.r * (1 - 0.6 * u * u)
				b.p.Transparency = if u > 0.6 then (u - 0.6) / 0.4 else 0
			end
			return true
		end,
		zniszcz = function()
			for _, b in bryly do
				b.p:Destroy()
			end
		end,
	})
	krag(fx, ziemia(fx, poz, s) + Vector3.new(0, 0.12, 0), LOD_KRAG, 0.6 * s, 5.2 * s, 0.55, 0, 0.4)
	fx:iskry(poz, SNIEG, 14, 12, 1.1 * s, 24)
end

-- Stone Sheep (Stone Shepherd): kamienna owca wyskakuje z Pasterza, bodzie cel rogami i rozsypuje się na odłupki i śnieg.
-- Model z brył, wersja 3 (Paweł 21.12: „lepszy model”): runo z dziesięciu głazów w trzech tonach liliowego granitu,
-- śnieg na grzbiecie, ciemny łeb z pyskiem, lodowe ślepia, zakręcone rogi z brązu (znak krainy: spirala), uszy,
-- nogi z kopytami, ogon i dzwonek na czerwonym sznurze. Grupy (łeb, nogi, dzwonek, ogon) obracają się wokół własnych osi.
local V = Vector3.new
local WELNA = { "#7E7BA8", "#9693BE", "#AFACD2" } -- ciemniej niż na oko: łupek w świetle gry jaśnieje
local OWCA_LEB = 1.2 -- łeb z rogami powiększony względem tabeli, żeby pysk było widać spod runa
local OWCA_OSIE = { noga_p = V(0, -0.6, -0.6), noga_t = V(0, -0.6, 0.75), glowa = V(0, 0.1, -1.1), dzwonek = V(0, -0.3, -1.38), ogon = V(0, 0.2, 1.35) }
local OWCA = { -- { przesunięcie (× r), rozmiar (× r), kolor, kształt, grupa, obrót }; przód owcy = −Z
	-- runo
	{ V(0, 0, 0.1), V(2.0, 2.0, 2.0), WELNA[2], "kula" },
	{ V(0, 0.1, 0.85), V(1.65, 1.65, 1.65), WELNA[1], "kula" },
	{ V(0, 0.02, -0.7), V(1.7, 1.7, 1.7), WELNA[3], "kula" },
	{ V(0.35, 0.68, -0.3), V(0.95, 0.95, 0.95), WELNA[3], "kula" },
	{ V(-0.4, 0.7, 0.35), V(1.0, 1.0, 1.0), WELNA[2], "kula" },
	{ V(0.3, 0.66, 0.8), V(0.85, 0.85, 0.85), WELNA[1], "kula" },
	{ V(0.8, 0.05, 0.25), V(1.0, 1.0, 1.0), WELNA[1], "kula" },
	{ V(-0.8, 0.0, -0.15), V(1.05, 1.05, 1.05), WELNA[3], "kula" },
	{ V(0.7, -0.1, -0.6), V(0.8, 0.8, 0.8), WELNA[2], "kula" },
	{ V(-0.72, -0.05, 0.75), V(0.85, 0.85, 0.85), WELNA[2], "kula" },
	-- śnieg na grzbiecie
	{ V(0, 0.98, 0.1), V(0.8, 0.8, 0.8), "#F4F8FF", "kula" },
	{ V(-0.28, 0.95, 0.62), V(0.6, 0.6, 0.6), "#F4F8FF", "kula" },
	{ V(0.32, 0.96, -0.38), V(0.52, 0.52, 0.52), "#E4EEFB", "kula" },
	-- łeb
	{ V(0, 0.2, -1.6), V(0.8, 0.8, 0.85), "#4A4766", "blok", "glowa" },
	{ V(0, 0.0, -2.05), V(0.56, 0.44, 0.42), "#6E6A8C", "blok", "glowa" },
	{ V(0, 0.1, -2.27), V(0.3, 0.14, 0.06), "#2E2B45", "blok", "glowa" },
	{ V(0.22, 0.38, -2.035), V(0.22, 0.12, 0.05), "#2FB4EE", "blok", "glowa", CFrame.Angles(0, 0, 0.4) },
	{ V(-0.22, 0.38, -2.035), V(0.22, 0.12, 0.05), "#2FB4EE", "blok", "glowa", CFrame.Angles(0, 0, -0.4) },
	{ V(0, 0.68, -1.5), V(0.62, 0.62, 0.62), WELNA[3], "kula", "glowa" },
	{ V(0.56, 0.02, -1.36), V(0.36, 0.14, 0.24), "#4A4766", "blok", "glowa", CFrame.Angles(0, 0, -0.45) },
	{ V(-0.56, 0.02, -1.36), V(0.36, 0.14, 0.24), "#4A4766", "blok", "glowa", CFrame.Angles(0, 0, 0.45) },
	-- rogi: ślimak z trzech coraz mniejszych krążków (spirala) i czubek wysunięty do przodu
	{ V(0.5, 0.48, -1.45), V(0.26, 0.74, 0.74), "#9A5418", "walec", "glowa" },
	{ V(0.66, 0.47, -1.47), V(0.14, 0.52, 0.52), "#B5651D", "walec", "glowa" },
	{ V(0.75, 0.46, -1.49), V(0.12, 0.28, 0.28), "#E09A2B", "walec", "glowa" },
	{ V(0.5, 0.2, -1.82), V(0.2, 0.2, 0.36), "#E09A2B", "blok", "glowa", CFrame.Angles(0.5, 0, 0) },
	{ V(-0.5, 0.48, -1.45), V(0.26, 0.74, 0.74), "#9A5418", "walec", "glowa" },
	{ V(-0.66, 0.47, -1.47), V(0.14, 0.52, 0.52), "#B5651D", "walec", "glowa" },
	{ V(-0.75, 0.46, -1.49), V(0.12, 0.28, 0.28), "#E09A2B", "walec", "glowa" },
	{ V(-0.5, 0.2, -1.82), V(0.2, 0.2, 0.36), "#E09A2B", "blok", "glowa", CFrame.Angles(0.5, 0, 0) },
	-- czerwony sznur i dzwonek
	{ V(0, -0.3, -1.36), V(0.74, 0.12, 0.34), "#C8322E", "blok" },
	{ V(0, -0.54, -1.42), V(0.34, 0.42, 0.42), "#E09A2B", "walec", "dzwonek", CFrame.Angles(0, 0, math.pi / 2) },
	{ V(0, -0.76, -1.42), V(0.17, 0.17, 0.17), "#7A4A12", "kula", "dzwonek" },
	-- nogi z kopytami
	{ V(0.48, -0.98, -0.6), V(0.34, 0.76, 0.34), "#4A4766", "blok", "noga_p" },
	{ V(0.48, -1.35, -0.62), V(0.42, 0.2, 0.46), "#2E2B45", "blok", "noga_p" },
	{ V(-0.48, -0.98, -0.6), V(0.34, 0.76, 0.34), "#4A4766", "blok", "noga_p" },
	{ V(-0.48, -1.35, -0.62), V(0.42, 0.2, 0.46), "#2E2B45", "blok", "noga_p" },
	{ V(0.48, -0.98, 0.75), V(0.34, 0.76, 0.34), "#4A4766", "blok", "noga_t" },
	{ V(0.48, -1.35, 0.73), V(0.42, 0.2, 0.46), "#2E2B45", "blok", "noga_t" },
	{ V(-0.48, -0.98, 0.75), V(0.34, 0.76, 0.34), "#4A4766", "blok", "noga_t" },
	{ V(-0.48, -1.35, 0.73), V(0.42, 0.2, 0.46), "#2E2B45", "blok", "noga_t" },
	-- ogon
	{ V(0, 0.28, 1.68), V(0.5, 0.5, 0.5), WELNA[3], "kula", "ogon" },
}
local OWCA_KSZTALT = { kula = Enum.PartType.Ball, blok = Enum.PartType.Block, walec = Enum.PartType.Cylinder }


------------------------------------------------------------------ Pasterz, wersja 2 (Paweł 21.12): efekty wychodzą z Pasterza
-- model aktora sceny: najbliższy punktu (cel stoi w punkcie trafienia) albo najdalszy (napastnik naprzeciw)
local function aktorPrzy(fx, poz: Vector3, najdalszy: boolean)
	local naj, odl = nil, if najdalszy then 2.5 else 60
	for _, m in fx.folder:GetChildren() do
		if m:IsA("Model") then
			local ok, cf = pcall(m.GetBoundingBox, m)
			if ok then
				local d = Vector2.new(cf.Position.X - poz.X, cf.Position.Z - poz.Z).Magnitude
				if (najdalszy and d > odl and d < 60) or (not najdalszy and d < odl) then
					naj, odl = m, d
				end
			end
		end
	end
	return naj
end

local function zaczep(model, nazwa: string): Attachment?
	local a = model and model:FindFirstChild(nazwa, true)
	return if a and a:IsA("Attachment") then a else nil
end

-- grzebień fali dźwięku: łuk ze słupków na ziemi o środku `srodek`, zwrócony w `kier`. Słupek to niska pełna stopa
-- i wysoka półprzezroczysta tafla; tafle drgają jak wykres dźwięku (fala biegnie wzdłuż łuku). Czoło idzie równo
-- od r0 do r1, grzebień wyrasta sprężyście i gaśnie pod koniec drogi.
local function grzebienFali(fx, srodek: Vector3, kier: Vector3, kolorStopy: string, kolorTafli: string, r0: number, r1: number, czas: number, opoz: number, rozwarcie: number, wys: number, grubosc: number)
	local N = 13
	local seg = {}
	for i = 1, N do
		seg[i] = {
			fx:czesc({ Name = "FalaGor", Size = Vector3.new(0.2, 0.3, grubosc), Color = hex(kolorStopy), Material = Enum.Material.SmoothPlastic, Transparency = 1 }),
			fx:czesc({ Name = "FalaGorTafla", Size = Vector3.new(0.2, 0.3, grubosc), Color = hex(kolorTafli), Material = Enum.Material.SmoothPlastic, Transparency = 1 }),
		}
	end
	local baza = CFrame.lookAt(srodek, srodek + kier)
	local wiek = -opoz
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			if wiek < 0 then
				return true
			end
			local u = wiek / czas
			if u >= 1 then
				return false
			end
			local r = r0 + (r1 - r0) * u
			local dl = math.max(rozwarcie * r / N * 1.06, 0.05)
			local wzrost = sprezyscie(math.min(u * 5, 1))
			local gasn = if u < 0.72 then 0 else ((u - 0.72) / 0.28) ^ 2
			for i, s in seg do
				local w = (i - 0.5) / N
				local srodkowo = math.sin(math.pi * w)
				local h = math.max(wys * (0.3 + 0.7 * srodkowo) * wzrost * (0.76 + 0.24 * math.sin(wiek * 20 - i * 0.7)) * (1 - 0.5 * gasn), 0.05)
				local g = grubosc * (0.6 + 0.4 * srodkowo)
				local cf = baza * CFrame.Angles(0, (w - 0.5) * rozwarcie, 0) * CFrame.new(0, 0, -r)
				s[1].Size = Vector3.new(dl, 0.5, g)
				s[1].CFrame = cf * CFrame.new(0, 0.25, 0)
				s[1].Transparency = gasn
				s[2].Size = Vector3.new(dl, h, g * 0.5)
				s[2].CFrame = cf * CFrame.new(0, 0.5 + h / 2, 0)
				s[2].Transparency = 0.22 + 0.78 * gasn
			end
			return true
		end,
		zniszcz = function()
			for _, s in seg do
				s[1]:Destroy()
				s[2]:Destroy()
			end
		end,
	})
end

-- pierścień dźwięku w powietrzu: stoi w poprzek lotu, leci od `od` do `do_` i rośnie
local function pierscienLot(fx, od: Vector3, do_: Vector3, kolor: string, r0: number, r1: number, czas: number, opoz: number, grubosc: number)
	local N = 12
	local seg = {}
	for i = 1, N do
		seg[i] = fx:czesc({ Name = "DzwiekGor", Size = Vector3.new(0.2, grubosc, grubosc * 0.8), Color = hex(kolor), Material = Enum.Material.SmoothPlastic, Transparency = 1 })
	end
	local lotKier = do_ - od
	local gora = if math.abs(lotKier.Unit.Y) > 0.98 then Vector3.xAxis else Vector3.yAxis
	local wiek = -opoz
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			if wiek < 0 then
				return true
			end
			local u = wiek / czas
			if u >= 1 then
				return false
			end
			local p0 = od:Lerp(do_, u)
			local r = r0 + (r1 - r0) * (1 - (1 - u) ^ 2)
			local dl = 2 * math.pi * r / N * 1.05
			local baza = CFrame.lookAt(p0, p0 + lotKier, gora)
			local tr = if u < 0.6 then 0.1 else 0.1 + 0.9 * ((u - 0.6) / 0.4) ^ 2
			for i, p in seg do
				p.Size = Vector3.new(dl, grubosc * (1 - 0.4 * u), grubosc * 0.8)
				p.CFrame = baza * CFrame.Angles(0, 0, (i - 1) / N * 2 * math.pi) * CFrame.new(0, r, 0)
				p.Transparency = tr
			end
			return true
		end,
		zniszcz = function()
			for _, p in seg do
				p:Destroy()
			end
		end,
	})
end

-- Bell Toll, wersja 3 (Paweł 21.12: „lepszy efekt fali”): dzwon bije (łuna i pierścienie wokół niego), kostur uderza
-- w ziemię, a od jego końca idą po ziemi trzy grzebienie dźwięku — coraz niższe, drgające jak wykres dźwięku. Pod nimi
-- pęka skała, nad nimi lecą z dzwonu grube pierścienie. Czoło pierwszego grzebienia dochodzi do celu w chwili trafienia.
local function falaDzwonu(fx, od: Vector3, do_: Vector3, czas: number, opcje)
	opcje = opcje or {}
	local nap = aktorPrzy(fx, do_, true)
	local kostur, dzw = zaczep(nap, "KosturAttachment"), zaczep(nap, "DzwonAttachment")
	local start = if kostur then kostur.WorldPosition else od
	local g0 = ziemia(fx, start, 1) + Vector3.new(0, 0.14, 0)
	local gc = Vector3.new(do_.X, g0.Y, do_.Z)
	local dyst = math.max((gc - g0).Magnitude, 1)
	local kier = (gc - g0).Unit
	local bok = kier:Cross(Vector3.yAxis)
	-- fala nie kończy się na celu: czoło dochodzi do niego w chwili trafienia i idzie jeszcze 6 studów dalej
	local zasieg, trwa = dyst + 6, czas * (dyst + 6) / dyst
	local ROZW = math.rad(56)
	-- dzwon bije
	if dzw then
		local pd = dzw.WorldPosition
		fx:kula(pd, hex(BRAZ_JASNY), 0.7, 3.0, 0.3, Enum.Material.SmoothPlastic, 0.3)
		pierscienLot(fx, pd, pd + kier * 0.8, BRAZ_JASNY, 0.5, 3.0, 0.45, 0, 0.32)
		pierscienLot(fx, pd, pd + kier * 1.2, LOD_KRAG, 0.4, 2.1, 0.4, 0.08, 0.24)
	end
	-- uderzenie kostura
	fx:kula(g0 + Vector3.new(0, 0.3, 0), hex(BRAZ_JASNY), 0.6, 3.4, 0.28, Enum.Material.SmoothPlastic, 0.35)
	odpryski(fx, g0 + Vector3.new(0, 0.3, 0), GRANIT, 9, 13, 0.6, Enum.Material.Slate, 0.8, false)
	krag(fx, g0, BRAZ, 0.4, 5.2, 0.5, 0, 0.7)
	krag(fx, g0, LOD_KRAG, 0.3, 3.6, 0.42, 0.06, 0.45)
	fx:iskry(g0 + Vector3.new(0, 0.4, 0), SNIEG, 10, 11, 0.9, 26)
	-- trzy grzebienie dźwięku, jeden za drugim
	grzebienFali(fx, g0, kier, BRAZ, LOD_KRAG, 0.8, zasieg, trwa, 0, ROZW, 3.8, 1.3)
	grzebienFali(fx, g0, kier, "#1F8FC8", BRAZ_JASNY, 0.5, zasieg - 1.0, trwa, 0.1, ROZW * 0.88, 2.7, 1.0)
	grzebienFali(fx, g0, kier, BRAZ, LOD_KRAG, 0.3, zasieg - 2.0, trwa, 0.2, ROZW * 0.76, 1.7, 0.75)
	-- skała pęka pod falą: płyty wyskakują kolejno wzdłuż drogi (coraz szerzej, jak fala) i chowają się
	local lista = {}
	local ile = 14
	for i = 1, ile do
		local t = (i - 0.3) / ile
		local h = los:NextNumber(0.8, 1.5) * (0.7 + 0.7 * t)
		local w = los:NextNumber(0.7, 1.2)
		local szer = math.tan(ROZW / 2) * zasieg * t * 0.85 + 0.4
		local baza = CFrame.new(g0 + kier * (zasieg * t) + bok * los:NextNumber(-szer, szer) - Vector3.new(0, 0.14, 0)) * CFrame.Angles(0, los:NextNumber(0, 6.28), 0)
			* CFrame.Angles(math.rad(los:NextNumber(-24, 24)), 0, math.rad(los:NextNumber(-24, 24)))
		local p = fx:czesc({ Name = "PlytaFali", Size = Vector3.new(w, 0.1, w * 0.7), Color = hex(GRANIT[(i - 1) % 4 + 1]), Material = Enum.Material.Slate })
		table.insert(lista, { czesci = { p }, opoz = trwa * t, ustaw = function(k: number, zanik: number)
			local wys = math.max(h * k, 0.05)
			p.Size = Vector3.new(w, wys, w * 0.7)
			p.CFrame = baza * CFrame.new(0, wys / 2 - h * zanik, 0)
			p.Transparency = if k <= 0 then 1 else zanik
		end })
	end
	wyrastanie(fx, lista, 0.12, 0.34, 0.3)
	-- grube pierścienie dźwięku z dzwonu, nad grzebieniami
	if dzw then
		local cel = do_ + kier * 3
		for i = 1, 4 do
			pierscienLot(fx, dzw.WorldPosition, cel, if i % 2 == 0 then LOD_KRAG else BRAZ_JASNY, 0.6, 1.7 + 0.4 * i, trwa * 1.05, 0.05 + (i - 1) * 0.09, 0.34)
		end
	end
	-- śnieg i kurz spod czoła fali
	local wiek, nast = 0, 0
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			local u = wiek / trwa
			if u >= 1 then
				return false
			end
			nast -= d
			while nast <= 0 do
				nast += 0.04
				local rr = 0.8 + (zasieg - 0.8) * u
				local szer = math.tan(ROZW / 2) * rr
				local p = g0 + kier * rr + bok * los:NextNumber(-szer, szer) + Vector3.new(0, 0.3, 0)
				fx:kula(p, SNIEG[los:NextInteger(1, 3)], 0.5, 1.7, 0.34, Enum.Material.SmoothPlastic, 0.45)
			end
			return true
		end,
	})
end

-- Bell Toll: fala dochodzi do celu — kręgi na ziemi wokół niego, a dźwięk bije w górę trzema pierścieniami
local function wDzwonFala(fx, poz: Vector3, s: number)
	kregiDzwonu(fx, poz, s, 5.2, 3)
	local g = ziemia(fx, poz, s) + Vector3.new(0, 0.14, 0)
	krag(fx, g, BRAZ_JASNY, 0.5 * s, 7.5 * s, 0.8, 0.4, 0.5)
	for i = 1, 3 do
		pierscienLot(fx, g + Vector3.new(0, 0.2, 0), g + Vector3.new(0, (3.6 + 0.9 * i) * s, 0), if i == 2 then LOD_KRAG else BRAZ_JASNY, 1.5 * s, (2.1 + 0.3 * i) * s, 0.6,
			(i - 1) * 0.1, 0.3)
	end
	odpryski(fx, g + Vector3.new(0, 0.3, 0), GRANIT, 6, 11 * s, 0.5 * s, Enum.Material.Slate, 0.7, false)
end

-- powalenie celu: model aktora kładzie się na plecy w kierunku `kier`, leży chwilę i wstaje. Silnik co klatkę ustawia
-- aktora od nowa PRZED krokiem efektów, więc obrót dokładamy co klatkę i nic po nim nie zostaje.
local function powalenie(fx, model: Model, kier: Vector3, lezy: number)
	local PADA, WSTAJE = 0.2, 0.3
	local os_ = Vector3.yAxis:Cross(kier)
	if os_.Magnitude < 1e-3 then
		return
	end
	os_ = os_.Unit
	local wiek, G, gl = 0, nil, 1
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			if wiek >= PADA + lezy + WSTAJE or not model.Parent then
				return false
			end
			if not G then
				local ok, cf, rozm = pcall(model.GetBoundingBox, model)
				if not ok then
					return false
				end
				G = Vector3.new(cf.Position.X, cf.Position.Y - rozm.Y / 2, cf.Position.Z)
				gl = math.min(rozm.X, rozm.Z)
			end
			local k
			if wiek < PADA then
				k = (wiek / PADA) ^ 2
			elseif wiek < PADA + lezy then
				local t = wiek - PADA
				k = 1 - 0.07 * math.exp(-t * 12) * math.abs(math.sin(t * 22))
			else
				k = 1 - gladko((wiek - PADA - lezy) / WSTAJE)
			end
			local sus = 0.7 * math.sin(math.pi * math.min(wiek / PADA, 1))
			local T = CFrame.new(G + kier * (1.5 * math.min(wiek / PADA, 1) ^ 0.7 * math.min(k * 3, 1)) + Vector3.new(0, sus + gl * 0.42 * k, 0))
				* CFrame.fromAxisAngle(os_, math.rad(84) * k) * CFrame.new(-G)
			model:PivotTo(T * model:GetPivot())
			return true
		end,
	})
end

-- Stone Sheep, wersja 2: owca wyskakuje z Pasterza (z jego piersi lecą odłupki), jednym susem dopada ziemi, drugim
-- bodzie cel rogami. Po trafieniu odbija się w tył, staje, otrząsa się i rozsypuje.
local function owcaBieg(fx, od: Vector3, do_: Vector3, czas: number, opcje)
	opcje = opcje or {}
	local nap = aktorPrzy(fx, do_, true)
	local g = ziemia(fx, do_, 1)
	local r = 1.4
	local wys = 1.45 * r
	local start = od
	if nap then
		local ok, cf, rozm = pcall(nap.GetBoundingBox, nap)
		if ok then
			local doCelu = (Vector3.new(do_.X, 0, do_.Z) - Vector3.new(cf.Position.X, 0, cf.Position.Z)).Unit
			start = Vector3.new(cf.Position.X, g.Y + rozm.Y * 0.42, cf.Position.Z) + doCelu * math.min(rozm.X, rozm.Z) * 0.3
		end
	end
	local plasko = Vector3.new(do_.X - start.X, 0, do_.Z - start.Z)
	local kier = plasko.Unit
	local meta = Vector3.new(do_.X, g.Y + wys, do_.Z) - kier * 3.5 -- rogi sięgają 3,2 studa przed środek owcy
	local koniec = if opcje.chybiony then meta + kier * 8 else meta
	local czesci = {}
	for _, w in OWCA do
		local kula = w[4] == "kula"
		local poz, rozm = w[1] * r, w[2] * r
		if w[5] == "glowa" then
			local o = OWCA_OSIE.glowa * r
			poz, rozm = o + (poz - o) * OWCA_LEB, rozm * OWCA_LEB
		end
		table.insert(czesci, { p = fx:czesc({ Name = "KamiennaOwca", Shape = OWCA_KSZTALT[w[4]], Size = rozm, Color = hex(w[3]),
			Material = if kula and w[2].X > 0.45 then Enum.Material.Slate else Enum.Material.SmoothPlastic }), cf = CFrame.new(poz) * (w[6] or CFrame.identity),
			rozm = rozm, grupa = w[5] })
	end
	fx:trail(czesci[1].p, Vector3.new(0, 0.7 * r, 0.6 * r), Vector3.new(0, -0.7 * r, 0.6 * r), hex("#F2F7FF"), 0.22, 1.0)
	-- owca odrywa się od Pasterza
	fx:kula(start, hex("#C9CCE0"), 0.8, 3.0, 0.26, Enum.Material.SmoothPlastic, 0.4)
	odpryski(fx, start, GRANIT, 8, 12, 0.55, Enum.Material.Slate, 0.7, false)
	-- pochyl > 0: pysk w górę; noga > 0: przednie nogi do przodu, tylne do tyłu; glowa < 0: łeb w dół (rogi naprzód);
	-- k: wielkość (owca wyrasta z Pasterza)
	local katy = {}
	local function ustaw(p: Vector3, pochyl: number, noga: number, obrot: number?, glowa: number?, k: number?)
		local cf = CFrame.lookAt(p, p + kier) * CFrame.Angles(0, obrot or 0, 0) * CFrame.Angles(math.rad(pochyl), 0, 0)
		local n = math.rad(noga)
		katy.noga_p, katy.noga_t, katy.glowa, katy.dzwonek, katy.ogon = n, -n, math.rad(glowa or 0), -n * 0.6, n * 0.9
		local kk = k or 1
		for _, x in czesci do
			local c = x.cf
			if x.grupa then
				local o = OWCA_OSIE[x.grupa] * r
				c = CFrame.new(o) * CFrame.Angles(katy[x.grupa], 0, 0) * CFrame.new(-o) * c
			end
			if k then
				x.p.Size = x.rozm * kk
				c = CFrame.new(c.Position * kk) * c.Rotation
			end
			x.p.CFrame = cf * c
		end
	end
	local PODZIAL = 0.46 -- pierwszy sus: z Pasterza na ziemię; drugi: w cel
	local polowa = start:Lerp(koniec, PODZIAL)
	polowa = Vector3.new(polowa.X, g.Y + wys, polowa.Z)
	local function lot(u: number)
		if u < PODZIAL then
			local v = u / PODZIAL
			local p = start:Lerp(polowa, v)
			return Vector3.new(p.X, start.Y + (polowa.Y - start.Y) * v * v + 1.1 * math.sin(math.pi * v) * (1 - v), p.Z), -8 + 26 * v, 40 * math.sin(v * math.pi), 8 * v
		end
		-- drugi sus: wybicie z pyskiem w górze, w locie owca opuszcza łeb i nurkuje rogami w cel
		local v = (u - PODZIAL) / (1 - PODZIAL)
		local p = polowa:Lerp(koniec, v)
		return Vector3.new(p.X, polowa.Y + 1.5 * math.sin(math.pi * v) * (1 - 0.35 * v), p.Z), 16 - 34 * v * v, -40 * math.sin(v * math.pi), 8 - 46 * gladko((v - 0.3) / 0.55)
	end
	local SYPIE = { WELNA[1], WELNA[2], WELNA[3], "#4A4766" }
	local WYRASTA = 0.16
	local wiek, faza, pylNa = 0, 1, false
	local zycie = 0
	ustaw(start, -8, 0, 0, 0, 0.05)
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			zycie += d
			if faza == 1 then
				local u = math.min(wiek / math.max(czas, 0.05), 1)
				local p, pochyl, noga, glowa = lot(u)
				ustaw(p, pochyl, noga, 0, glowa, if zycie < WYRASTA + 0.05 then math.max(sprezyscie(zycie / WYRASTA), 0.05) else nil)
				if u >= PODZIAL and not pylNa then
					pylNa = true
					fx:kula(polowa - Vector3.new(0, wys - 0.3, 0), hex("#F2F7FF"), 0.6, 2.4, 0.3, Enum.Material.SmoothPlastic, 0.45)
					fx:iskry(polowa - Vector3.new(0, wys - 0.3, 0), SNIEG, 8, 9, 0.8, 24)
				end
				if u >= 1 then
					faza, wiek = 2, 0
				end
				return true
			end
			if opcje.chybiony then -- chybiła: hamuje w śniegu i rozsypuje się
				local u = wiek / 0.3
				ustaw(koniec + kier * (1.6 * math.min(u, 1)), -18 + 24 * math.min(u, 1), 0, 0.5 * math.min(u, 1), -38 + 38 * math.min(u, 1))
				if u >= 1 then
					odpryski(fx, koniec + kier * 1.6, SYPIE, 12, 11, 0.8, Enum.Material.Slate, 0.8, false)
					fx:kula(koniec + kier * 1.6, hex("#F2F7FF"), 0.8, 3.2, 0.3, Enum.Material.SmoothPlastic, 0.45)
					return false
				end
				return true
			end
			-- trafiła: odbicie w tył (0,28 s), otrząśnięcie (0,3 s), rozsypka
			if wiek < 0.28 then
				local v = wiek / 0.28
				ustaw(koniec - kier * (2.2 * (1 - (1 - v) ^ 2)) + Vector3.new(0, 1.0 * math.sin(math.pi * v), 0), -18 + 40 * math.sin(math.pi * v) + 10 * v, 30 * math.sin(v * math.pi), 0,
					-38 + 50 * v)
			elseif wiek < 0.58 then
				local v = (wiek - 0.28) / 0.3
				local trz = math.sin(v * math.pi * 4) * (1 - v)
				ustaw(koniec - kier * 2.2, -8 + 8 * v, 14 * trz, 0.35 * trz, 12 - 12 * v)
			else
				local p = koniec - kier * 2.2
				fx:kula(p, hex("#F2F7FF"), 0.8, 3.6, 0.32, Enum.Material.SmoothPlastic, 0.45)
				odpryski(fx, p, SYPIE, 12, 12, 0.85, Enum.Material.Slate, 0.85, false)
				odpryski(fx, p, SNIEG_HEX, 5, 9, 0.55, Enum.Material.SmoothPlastic, 0.7, false)
				odpryski(fx, p, { "#B5651D", "#E09A2B" }, 3, 12, 0.42, Enum.Material.SmoothPlastic, 0.9, false) -- rogi i dzwonek odlatują
				return false
			end
			return true
		end,
		zniszcz = function()
			for _, x in czesci do
				x.p:Destroy()
			end
		end,
	})
end

-- Stone Sheep: uderzenie rogami — błysk, krąg, śnieg spod kota; kot pada na plecy (chyba że zablokował)
local function wOwcaTrafienie(fx, poz: Vector3, s: number)
	local g = ziemia(fx, poz, s)
	local odNap = odNapastnika(fx, poz)
	fx:kula(poz + odNap * 0.6, hex("#F2F7FF"), 0.8 * s, 3.4 * s, 0.24, Enum.Material.SmoothPlastic, 0.35)
	krag(fx, g + Vector3.new(0, 0.12, 0), "#C9CCE0", 0.6 * s, 4.6 * s, 0.5, 0, 0.45)
	odpryski(fx, poz + odNap * 0.6, GRANIT, 6, 12 * s, 0.5 * s, Enum.Material.Slate, 0.7, false)
	fx:iskry(g + Vector3.new(0, 0.5, 0), SNIEG, 12, 11, 1.0 * s, 26)
	local cel = aktorPrzy(fx, poz, false)
	local czekaj = 0
	fx:dodaj({
		krok = function(_, d)
			czekaj += 1
			if czekaj < 2 then
				return true -- klatka zwłoki: blok rysuje swój rozbłysk w tej samej chwili
			end
			if cel and not (fx.gorBlok and os.clock() - fx.gorBlok < 0.3) then
				powalenie(fx, cel, -odNap, 0.32)
			end
			return false
		end,
	})
end

-- Summit Wind, wersja 2: Pasterz macha latarnią, a wiatr wychodzi z NIEJ i idzie za nią. Wstęgi wiatru (smugi po
-- spirali), śnieg niesiony strumieniem, miękkie kłęby; po dojściu do celu wieje jeszcze chwilę.
local function wiatrLatarni(fx, od: Vector3, do_: Vector3, czas: number, opcje)
	opcje = opcje or {}
	local nap = aktorPrzy(fx, do_, true)
	local lat = zaczep(nap, "Punkt_Pocisk")
	local function zrodlo(): Vector3
		return if lat and lat.Parent then lat.WorldPosition else od
	end
	local cel = if opcje.chybiony then do_ + (do_ - od).Unit * 6 + Vector3.new(0, 1.2, 0) else do_
	local DMIE = 0.35 -- ile wieje po dojściu czoła
	local calosc = czas + DMIE
	fx:kula(od, hex("#2FB4EE"), 0.7, 2.8, 0.3, Enum.Material.SmoothPlastic, 0.3)
	fx:iskry(od, SNIEG, 8, 10, 0.9, 6)
	-- płomień latarni: błękitna kula przy latarni, pulsuje, póki wieje
	local plomien = fx:czesc({ Name = "PlomienLatarni", Shape = Enum.PartType.Ball, Size = Vector3.one, Color = hex("#2FB4EE"), Material = Enum.Material.SmoothPlastic,
		Transparency = 0.2 })
	-- śnieg niesiony wiatrem: emiter przy latarni, zwrócony w cel
	local nosnik = fx:czesc({ Name = "WiatrNosnik", Size = Vector3.new(1.2, 0.2, 1.2), Transparency = 1 })
	local dl = (cel - od).Magnitude
	local snieg = fx:emiter(nosnik, { Color = ColorSequence.new(hex("#FFFFFF"), hex("#9EDCF8")), Rate = 110, Lifetime = NumberRange.new(0.38, 0.5),
		Speed = NumberRange.new(dl / 0.5, dl / 0.4), SpreadAngle = Vector2.new(11, 11), Acceleration = Vector3.new(0, -2, 0),
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.18), NumberSequenceKeypoint.new(0.5, 0.42), NumberSequenceKeypoint.new(1, 0.1) }),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.1), NumberSequenceKeypoint.new(0.8, 0.2), NumberSequenceKeypoint.new(1, 1) }),
		Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-200, 200), LightEmission = 0.1, Texture = "rbxasset://textures/particles/smoke_main.dds" })
	-- wstęgi: niewidzialne nośniki lecą po spirali wokół osi strumienia i ciągną smugi
	local wstegi = {}
	local KOL = { hex("#2FB4EE"), hex("#F2F7FF"), hex("#5CC8F0") }
	for i = 1, 10 do
		local p = fx:czesc({ Name = "WstegaWiatru", Size = Vector3.new(0.1, 0.1, 0.1), Transparency = 1 })
		local t = fx:trail(p, Vector3.new(0, 0.5, 0), Vector3.new(0, -0.5, 0), KOL[(i - 1) % 3 + 1], 0.34, 1.0)
		t.LightEmission = 0.15
		t.Enabled = false
		wstegi[i] = { p = p, t = t, start = (i - 1) * calosc * 0.085, faza = i * 2.4, r = 0.5 + 0.22 * (i % 3), lot = 0.42, obroty = if i % 2 == 0 then 1.6 else -1.3 }
	end
	local wiek, nast = 0, 0
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			local zr = zrodlo()
			local os_ = cel - zr
			local jedn = if os_.Magnitude > 1e-3 then os_.Unit else Vector3.zAxis
			local bok = jedn:Cross(Vector3.yAxis)
			bok = if bok.Magnitude > 1e-3 then bok.Unit else Vector3.xAxis
			local gora = bok:Cross(jedn)
			local czolo = math.min(wiek / math.max(czas, 0.05), 1)
			local wieje = wiek < calosc
			plomien.CFrame = CFrame.new(zr)
			plomien.Size = Vector3.one * (if wieje then 2.1 + 0.45 * math.sin(wiek * 38) else math.max(1.5 * (1 - (wiek - calosc) / 0.2), 0.05))
			nosnik.CFrame = CFrame.lookAt(zr, cel) * CFrame.Angles(-math.pi / 2, 0, 0)
			snieg.Enabled = wieje
			for _, w in wstegi do
				local t = (wiek - w.start) / w.lot
				if t >= 0 and t <= 1 then
					local kat = w.faza + t * w.obroty * 2 * math.pi
					local r = w.r * (0.3 + 1.9 * t)
					w.p.CFrame = CFrame.new(zr:Lerp(cel, t) + (bok * math.cos(kat) + gora * math.sin(kat) * 0.8) * r)
					w.t.Enabled = true
				elseif t > 1 then
					w.t.Enabled = false
				end
			end
			nast -= d
			while wieje and nast <= 0 do
				nast += 0.05
				for _, w in { czolo * los:NextNumber(0.75, 1), czolo * los:NextNumber(0.15, 0.7) } do
					local r = 0.2 + 1.5 * w
					local p = zr:Lerp(cel, w) + bok * los:NextNumber(-r, r) + gora * los:NextNumber(-r, r) * 0.7
					fx:kula(p, KOL[los:NextInteger(1, 3)], 0.7 + 0.9 * w, 1.6 + 2.2 * w, 0.4, Enum.Material.SmoothPlastic, 0.3)
				end
			end
			return wiek < calosc + 0.45
		end,
		zniszcz = function()
			plomien:Destroy()
			nosnik:Destroy()
			for _, w in wstegi do
				w.p:Destroy()
			end
		end,
	})
end

------------------------------------------------------------------ Yeti i świstak, wersja 2 (Paweł 21.12)
-- ostrosłup z czterech klinów narożnych (wierzchołek klina: +X, −Z) — prawdziwy, ostry sopel; ściany na zmianę w dwóch
-- odcieniach, żeby w dziennym świetle było widać krawędzie
local SOPLE = { { "#2FB4EE", "#9EDCF8" }, { "#5CC8F0", "#DDF4FF" } }
local function ostroslup(fx, jasny: boolean)
	local kol = SOPLE[if jasny then 2 else 1]
	local cz = {}
	for k = 1, 4 do
		cz[k] = fx:czesc({ Klasa = "CornerWedgePart", Name = "SopelZiemi", Size = Vector3.new(0.1, 0.1, 0.1), Color = hex(kol[k % 2 + 1]),
			Material = Enum.Material.SmoothPlastic, Transparency = 1 })
	end
	return cz, function(baza: CFrame, w: number, h: number, tr: number)
		for k, p in cz do
			p.Size = Vector3.new(w, h, w)
			p.CFrame = baza * CFrame.Angles(0, (k - 1) * math.pi / 2, 0) * CFrame.new(-w / 2, h / 2, w / 2)
			p.Transparency = tr
		end
	end
end

-- sopel wysuwający się z ziemi (wpis dla `wyrastanie`): pochylony w stronę `kier`, u podstawy kopczyk śniegu;
-- gdy wyskakuje, sypie śniegiem
local function sopelZiemi(fx, lista, g: Vector3, kier: Vector3, W: number, H: number, pochyl: number, opoz: number, jasny: boolean)
	local cz, ustaw = ostroslup(fx, jasny)
	local os_ = Vector3.yAxis:Cross(kier)
	os_ = if os_.Magnitude > 1e-3 then os_.Unit else Vector3.xAxis
	local baza = CFrame.new(g - Vector3.new(0, 0.25, 0)) * CFrame.fromAxisAngle(os_, math.rad(pochyl)) * CFrame.Angles(0, los:NextNumber(0, 1.5), 0)
	local snieg = fx:czesc({ Name = "SniegSopla", Shape = Enum.PartType.Ball, Size = Vector3.one * 0.05, Color = hex("#F2F7FF"), Material = Enum.Material.SmoothPlastic,
		Transparency = 1 })
	local czesci = table.clone(cz)
	table.insert(czesci, snieg)
	local wyskoczyl = false
	table.insert(lista, { czesci = czesci, opoz = opoz, ustaw = function(k: number, zanik: number)
		local kk = math.max(k, 0)
		local tr = if k <= 0 then 1 else zanik
		ustaw(baza, W * (0.5 + 0.5 * math.min(kk, 1)), math.max(H * kk, 0.05), tr)
		snieg.Size = Vector3.one * math.max(W * 2.0 * math.min(kk, 1), 0.05)
		snieg.CFrame = CFrame.new(g - Vector3.new(0, W * 0.5, 0))
		snieg.Transparency = tr
		if k > 0 and not wyskoczyl then
			wyskoczyl = true
			fx:iskry(g + Vector3.new(0, 0.3, 0), SNIEG, 3, 7, 0.7, 22)
		end
	end })
end

-- Frost Breath, wersja 2: mroźny oddech idzie z paszczy yeti nisko nad ziemią, a za jego czołem z ziemi wysuwają się
-- sople — coraz większe, rzędem aż pod cel. Strumień: mgła szronu, płatki śniegu, miękkie kłęby; na ziemi zostaje szron.
local function oddechSople(fx, od: Vector3, do_: Vector3, czas: number, opcje)
	opcje = opcje or {}
	local nap = aktorPrzy(fx, do_, true)
	local paszcza = zaczep(nap, "Punkt_Pocisk")
	local function zrodlo(): Vector3
		return if paszcza and paszcza.Parent then paszcza.WorldPosition else od
	end
	local plaski = (do_ - od) * Vector3.new(1, 0, 1)
	local kier = if plaski.Magnitude > 1e-3 then plaski.Unit else Vector3.zAxis
	local bok = kier:Cross(Vector3.yAxis)
	local gc = ziemia(fx, do_, 1)
	local dyst = math.max(plaski.Magnitude, 2.5)
	local g0 = Vector3.new(od.X, gc.Y, od.Z) + kier * 1.2
	-- przy trafieniu rząd kończy się tuż przed celem (grono pod celem robi wybuch „szron”); przy uniku idzie dalej
	local dlugosc = math.max(dyst - 1.2 + (if opcje.chybiony then 4 else -1.1), 1.5)
	local cel = (if opcje.chybiony then g0 + kier * dlugosc else gc) + Vector3.new(0, 0.9, 0)
	local DMIE = 0.4 -- ile dmucha po dojściu czoła
	local calosc = czas + DMIE
	fx:kula(od, hex("#DDEFFC"), 0.8, 3.0, 0.28, Enum.Material.SmoothPlastic, 0.35)
	local nosnik = fx:czesc({ Name = "OddechNosnik", Size = Vector3.new(1.3, 0.2, 1.3), Transparency = 1 })
	local dl = (cel - od).Magnitude
	local mgla = fx:emiter(nosnik, { Color = ColorSequence.new(hex("#FFFFFF"), hex("#8FD6F7")), Rate = 80, Lifetime = NumberRange.new(0.5, 0.62),
		Speed = NumberRange.new(dl / 0.62, dl / 0.5), SpreadAngle = Vector2.new(12, 12), Acceleration = Vector3.new(0, -1, 0),
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.5), NumberSequenceKeypoint.new(0.6, 1.5), NumberSequenceKeypoint.new(1, 0.9) }),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(0.7, 0.55), NumberSequenceKeypoint.new(1, 1) }),
		Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-120, 120), LightEmission = 0.1, Texture = "rbxasset://textures/particles/smoke_main.dds" })
	local platki = fx:emiter(nosnik, { Color = ColorSequence.new(hex("#FFFFFF")), Rate = 70, Lifetime = NumberRange.new(0.45, 0.6),
		Speed = NumberRange.new(dl / 0.6, dl / 0.45), SpreadAngle = Vector2.new(17, 17), Acceleration = Vector3.new(0, -6, 0),
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.16), NumberSequenceKeypoint.new(1, 0.08) }),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.8, 0.1), NumberSequenceKeypoint.new(1, 1) }),
		Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-300, 300), LightEmission = 0.1, Texture = "rbxasset://textures/particles/smoke_main.dds" })
	-- rząd sopli i szron na ziemi: każdy wyskakuje, gdy dojdzie do niego czoło oddechu
	local lista = {}
	local N = math.clamp(math.floor(dlugosc / 1.2), 3, 8)
	for i = 1, N do
		local t = i / N
		local p = g0 + kier * dlugosc * t + bok * los:NextNumber(-0.4, 0.4)
		local op = czas * (1.2 + dlugosc * t) / dyst - 0.06
		sopelZiemi(fx, lista, p, kier, 0.65 + 0.5 * t, 1.7 + 2.2 * t, los:NextNumber(10, 22), op, i % 2 == 0)
		if i % 2 == 1 then
			local zn = if i % 4 == 1 then 1 else -1
			sopelZiemi(fx, lista, p + bok * zn * (0.8 + 0.3 * t) - kier * 0.3, (kier + bok * zn * 1.2).Unit, 0.42 + 0.3 * t, 0.9 + 1.1 * t,
				los:NextNumber(18, 30), op + 0.05, i % 4 == 1)
		end
		local sz = fx:czesc({ Name = "SzronZiemi", Shape = Enum.PartType.Cylinder, Size = Vector3.new(0.08, 0.1, 0.1), Color = hex("#DDEFFC"),
			Material = Enum.Material.SmoothPlastic, Transparency = 1 })
		local sr = 2.4 + 1.5 * t
		table.insert(lista, { czesci = { sz }, opoz = op - 0.06, ustaw = function(k: number, zanik: number)
			local d = math.max(sr * math.clamp(k, 0, 1), 0.05)
			sz.Size = Vector3.new(0.08, d, d)
			sz.CFrame = CFrame.new(p + Vector3.new(0, 0.06, 0)) * CFrame.Angles(0, 0, math.pi / 2)
			sz.Transparency = if k <= 0 then 1 else 0.3 + 0.7 * zanik
		end })
	end
	wyrastanie(fx, lista, 0.2, 0.8, 0.35)
	local KOL = { hex("#CFEAFB"), hex("#9EDCF8"), hex("#F2F7FF"), hex("#6CCBF2") }
	local wiek, nast = 0, 0
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			local zr = zrodlo()
			local os_ = cel - zr
			local jedn = if os_.Magnitude > 1e-3 then os_.Unit else Vector3.zAxis
			local b2 = jedn:Cross(Vector3.yAxis)
			b2 = if b2.Magnitude > 1e-3 then b2.Unit else Vector3.xAxis
			local gora = b2:Cross(jedn)
			local czolo = math.min(wiek / math.max(czas, 0.05), 1)
			local dmie = wiek < calosc
			nosnik.CFrame = CFrame.lookAt(zr, cel) * CFrame.Angles(-math.pi / 2, 0, 0)
			mgla.Enabled = dmie
			platki.Enabled = dmie
			nast -= d
			while dmie and nast <= 0 do
				nast += 0.045
				for _, w in { czolo * los:NextNumber(0.8, 1), czolo * los:NextNumber(0.1, 0.75) } do
					local r = 0.15 + 1.2 * w
					local p = zr:Lerp(cel, w) + b2 * los:NextNumber(-r, r) + gora * los:NextNumber(-r, r) * 0.6
					fx:kula(p, KOL[los:NextInteger(1, 4)], 0.6 + 0.8 * w, 1.4 + 2.0 * w, 0.42, Enum.Material.SmoothPlastic, 0.3)
				end
			end
			return wiek < calosc + 0.7
		end,
		zniszcz = function()
			nosnik:Destroy()
		end,
	})
end

-- trafienie Frost Breath: szczęki z sopli zamykają się wokół celu (sześć sopli pochylonych do środka), szron na ziemi,
-- odłamki lodu i śnieg
local function wSzronSople(fx, poz: Vector3, s: number)
	local g = ziemia(fx, poz, s)
	fx:kula(poz, hex("#DDEFFC"), 1.0 * s, 4.4 * s, 0.34, Enum.Material.SmoothPlastic, 0.45)
	local lista = {}
	for i = 1, 6 do
		local kat = (i + 0.5) / 6 * 2 * math.pi + los:NextNumber(-0.2, 0.2)
		local na = Vector3.new(math.cos(kat), 0, math.sin(kat))
		local r = los:NextNumber(1.5, 1.9) * s
		sopelZiemi(fx, lista, g + na * r, -na, los:NextNumber(0.6, 0.85) * s, los:NextNumber(1.9, 3.0) * s, los:NextNumber(4, 9), i * 0.02, i % 2 == 0)
	end
	local sz = fx:czesc({ Name = "SzronZiemi", Shape = Enum.PartType.Cylinder, Size = Vector3.new(0.08, 0.1, 0.1), Color = hex("#DDEFFC"),
		Material = Enum.Material.SmoothPlastic, Transparency = 1 })
	table.insert(lista, { czesci = { sz }, opoz = 0, ustaw = function(k: number, zanik: number)
		local d = math.max(5.4 * s * math.clamp(k, 0, 1), 0.05)
		sz.Size = Vector3.new(0.08, d, d)
		sz.CFrame = CFrame.new(g + Vector3.new(0, 0.05, 0)) * CFrame.Angles(0, 0, math.pi / 2)
		sz.Transparency = if k <= 0 then 1 else 0.3 + 0.7 * zanik
	end })
	wyrastanie(fx, lista, 0.16, 0.85, 0.35)
	odpryski(fx, poz, LOD, 8, 12 * s, 0.5 * s, Enum.Material.Glass, 0.7, true)
	krag(fx, g + Vector3.new(0, 0.12, 0), "#DDEFFC", 0.5 * s, 4.4 * s, 0.55, 0, 0.35)
	fx:iskry(poz, SNIEG, 12, 9, 0.9 * s, 16)
end

-- Piercing Whistle, wersja 2: gwizd leci z pyszczka pierścieniami dźwięku w stronę przeciwnika, odbija się echem od gór
-- i wraca do świstaka — dopiero wtedy siada na nim wzmocnienie (krąg u stóp i pierścienie zaciskające się w górę).
local function aGwizdEcho(fx, poz: Vector3, s: number)
	local ja = aktorPrzy(fx, poz, false)
	local pysk = zaczep(ja, "Punkt_Pocisk")
	local od = if pysk then pysk.WorldPosition else poz + Vector3.new(0, 0.8 * s, 0)
	local kier = odNapastnika(fx, poz) -- najdalszy aktor sceny = przeciwnik
	local daleko = od + kier * 6.5 * s + Vector3.new(0, 2.4 * s, 0)
	local KOL = { "#F2F7FF", LOD_KRAG, "#B4E6FA", LOD_KRAG }
	fx:kula(od, hex("#F2F7FF"), 0.3 * s, 1.4 * s, 0.16, Enum.Material.SmoothPlastic, 0.3)
	for i = 1, 4 do
		pierscienLot(fx, od + kier * 0.3, daleko, KOL[i], 0.25 * s, (0.9 + 0.4 * i) * s, 0.44, (i - 1) * 0.07, 0.34 * s)
	end
	-- echo: mniejsze pierścienie wracają i zbiegają się na świstaku
	for i = 1, 3 do
		pierscienLot(fx, daleko, poz, if i == 2 then "#F2F7FF" else LOD_KRAG, (2.1 - 0.3 * i) * s, 0.45 * s, 0.4, 0.52 + (i - 1) * 0.09, 0.26 * s)
	end
	local g = ziemia(fx, poz, s) + Vector3.new(0, 0.12, 0)
	local wiek = 0
	fx:dodaj({
		krok = function(_, d)
			wiek += d
			if wiek < 0.95 then
				return true
			end
			krag(fx, g, LOD_KRAG, 0.3 * s, 3.2 * s, 0.5, 0, 0.4)
			for i = 1, 3 do
				krag(fx, g + Vector3.new(0, 0.7 * i * s, 0), if i == 2 then "#F2F7FF" else "#B4E6FA", 1.7 * s, (1.15 - 0.22 * i) * s, 0.42, (i - 1) * 0.08, 0.3)
			end
			fx:kula(poz, hex("#B4E6FA"), 0.6 * s, 2.6 * s, 0.24, Enum.Material.SmoothPlastic, 0.45)
			fx:iskry(poz + Vector3.new(0, 0.6 * s, 0), { hex("#F2F7FF"), hex("#B4E6FA"), hex(LOD_KRAG) }, 9, 6, 0.7 * s, 5)
			return false
		end,
		zniszcz = function() end,
	})
end

------------------------------------------------------------------ świstak: nora przy uniku
local GRUDY = { "#7C819C", "#5B6079", "#F2F7FF", "#454A63" }
-- nora: ciemny otwór w ziemi i wał z grud granitu i śniegu, wyrasta sprężyście; zamknij() zasypuje ją z powrotem
local function nora(fx, g: Vector3, s: number)
	local dol = fx:czesc({ Name = "NoraGor", Shape = Enum.PartType.Cylinder, Size = Vector3.new(0.14, 0.1, 0.1), Color = hex("#23263A"),
		Material = Enum.Material.SmoothPlastic })
	local grudy = {}
	for i = 1, 9 do
		local kat = i / 9 * 2 * math.pi + los:NextNumber(-0.2, 0.2)
		local snieg = i % 3 == 0
		local p = fx:czesc({ Name = "GrudaNory", Shape = Enum.PartType.Ball, Size = Vector3.one * 0.05, Color = hex(if snieg then "#F2F7FF" else GRUDY[i % 2 + 1]),
			Material = if snieg then Enum.Material.SmoothPlastic else Enum.Material.Slate })
		grudy[i] = { p = p, poz = g + Vector3.new(math.cos(kat), 0, math.sin(kat)) * 1.45 * s + Vector3.new(0, 0.1, 0), w = los:NextNumber(0.75, 1.15) * s, opoz = i * 0.01 }
	end
	local wiek, zamyka = 0, nil
	fx:dodaj({
		krok = function(_, d)
			wiek += d
			local z = if zamyka then math.clamp((wiek - zamyka) / 0.4, 0, 1) else 0
			local sr = math.max(2.7 * s * sprezyscie(wiek / 0.16) * (1 - z * z), 0.05)
			dol.Size = Vector3.new(0.14, sr, sr)
			dol.CFrame = CFrame.new(g + Vector3.new(0, 0.2, 0)) * CFrame.Angles(0, 0, math.pi / 2)
			for _, gr in grudy do
				local w = math.max(gr.w * sprezyscie((wiek - gr.opoz) / 0.2) * (1 - z * z), 0.05)
				gr.p.Size = Vector3.one * w
				gr.p.CFrame = CFrame.new(gr.poz)
			end
			return z < 1 and wiek < 6
		end,
		zniszcz = function()
			dol:Destroy()
			for _, gr in grudy do
				gr.p:Destroy()
			end
		end,
	})
	return { zamknij = function()
		zamyka = zamyka or wiek
	end }
end

local function ziemiaWGore(fx, g: Vector3, s: number)
	odpryski(fx, g + Vector3.new(0, 0.3, 0), GRUDY, math.floor(8 * s), 11 * s, 0.5 * s, Enum.Material.Slate, 0.65, false)
	fx:kula(g + Vector3.new(0, 0.4, 0), hex("#F2F7FF"), 0.8 * s, 2.8 * s, 0.3, Enum.Material.SmoothPlastic, 0.4)
	fx:iskry(g + Vector3.new(0, 0.3, 0), SNIEG, 6, 8, 0.8 * s, 24)
end

-- strażnik nory: patrzy na świstaka w scenie; gdy klip uniku wciąga go pod ziemię, w tym miejscu otwiera się nora
-- i leci ziemia, druga nora tam, gdzie wygląda obok; po powrocie obie się zasypują. Bez zmian we wspólnym silniku.
local function straznikNory(fx)
	local stan = {}
	fx:dodaj({
		krok = function()
			for _, m in fx.folder:GetChildren() do
				if m:IsA("Model") and string.find(m.Name, "swistak_skalnik", 1, true) then
					local cialo, korzen = m:FindFirstChild("Cialo"), m:FindFirstChild("HumanoidRootPart")
					if cialo and korzen then
						local st = stan[m]
						if not st then
							local ok, cf, rozm = pcall(m.GetBoundingBox, m)
							st = { y0 = cialo.Position.Y - korzen.Position.Y, dno = if ok then cf.Position.Y - rozm.Y / 2 else korzen.Position.Y - 1, pod = false }
							stan[m] = st
						end
						local dy = cialo.Position.Y - korzen.Position.Y - st.y0
						local xz = Vector3.new(cialo.Position.X, st.dno, cialo.Position.Z)
						if not st.pod and dy < -1.7 then
							st.pod, st.dol, st.posA, st.B = true, dy, xz, nil
							st.A = nora(fx, xz, 1)
							ziemiaWGore(fx, xz, 1)
						elseif st.pod then
							if dy > -0.6 then
								st.pod = false
								ziemiaWGore(fx, xz, 0.7)
								st.A.zamknij()
								if st.B then
									st.B.zamknij()
								end
							elseif not st.B and (xz - st.posA).Magnitude > 0.9 and dy > st.dol + 0.5 then
								st.B = nora(fx, xz, 0.9)
								ziemiaWGore(fx, xz, 0.7)
							end
							st.dol = math.min(st.dol, dy)
						end
					end
				end
			end
			return true
		end,
		zniszcz = function() end,
	})
end

-- wołane raz na walkę (owinięte Efekty.nowe tego klienta)
function M.nowaWalka(fx)
	straznikNory(fx)
end

------------------------------------------------------------------ Galewing Eagle (Mag Gór zamiast kopczyka; efekty w wersji 2)
-- Zdanie o postaci: „orzeł bije skrzydłami, a wiatr niesie jego pióra z lodowymi grotami”. Pióro ma trzy barwy jak
-- skrzydło modelu: śnieżna nasada, łupek, lodowy grot. Po każdym trafieniu w powietrzu zostają opadające piórka.
local PIORO_LUPEK, PIORO_PAS, PIORO_NASADA, PIORO_STOSINA = "#34385C", "#565A8A", "#E6EEFA", "#B9B6D2"

-- pióro orła: oś −Z = grot. Chorągiewka z trzech pól (nasada, pas, łupek), stosina i lodowy grot (ostrosłup, dwa odcienie)
local function pioro(fx, s: number)
	local pola = {}
	for i, w in { { 0.5, 0.62, 0.64, PIORO_NASADA }, { 0.66, 0.6, 0.02, PIORO_PAS }, { 0.56, 0.74, -0.58, PIORO_LUPEK } } do
		pola[i] = { p = fx:czesc({ Name = "PioroOrla", Size = Vector3.new(w[1] * s, 0.13 * s, w[2] * s), Color = hex(w[4]), Material = Enum.Material.SmoothPlastic,
			Transparency = 1 }), z = w[3] * s }
	end
	local stosina = fx:czesc({ Name = "PioroOrla", Size = Vector3.new(0.12 * s, 0.2 * s, 2.0 * s), Color = hex(PIORO_STOSINA), Material = Enum.Material.SmoothPlastic,
		Transparency = 1 })
	local cz, grot = ostroslup(fx, true)
	return { lopatka = pola[3].p, ustaw = function(cf: CFrame, tr: number)
		for _, o in pola do
			o.p.CFrame = cf * CFrame.new(0, 0, o.z)
			o.p.Transparency = tr
		end
		stosina.CFrame = cf
		stosina.Transparency = tr
		grot(cf * CFrame.new(0, 0, -0.9 * s) * CFrame.Angles(-math.pi / 2, 0, 0), 0.26 * s, 1.0 * s, tr)
	end, zniszcz = function()
		for _, o in pola do
			o.p:Destroy()
		end
		stosina:Destroy()
		for _, p in cz do
			p:Destroy()
		end
	end }
end

-- piórka po trafieniu: wybite w górę i na boki, potem opadają powoli, kołysząc się jak prawdziwe pióra
local function piorkaOpadaja(fx, poz: Vector3, ile: number, rozrzut: number, czas: number, podloga: number)
	local lista = {}
	for i = 1, ile do
		local kat = los:NextNumber(0, 2 * math.pi)
		local p = fx:czesc({ Name = "PiorkoOrla", Size = Vector3.new(0.34, 0.07, 0.95), Color = hex(if i % 3 == 0 then PIORO_NASADA else if i % 3 == 1 then PIORO_LUPEK else PIORO_PAS),
			Material = Enum.Material.SmoothPlastic })
		lista[i] = { p = p, poz = poz, v = Vector3.new(math.cos(kat) * rozrzut, los:NextNumber(5, 9), math.sin(kat) * rozrzut) * los:NextNumber(0.6, 1.1),
			bok = Vector3.new(-math.sin(kat), 0, math.cos(kat)), faza = los:NextNumber(0, 6), obr = los:NextNumber(0, 6), tempo = los:NextNumber(4, 6) }
	end
	local wiek = 0
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			local u = wiek / czas
			if u >= 1 then
				return false
			end
			for _, o in lista do
				o.v = o.v * math.max(1 - 4.5 * d, 0) + Vector3.new(0, -10, 0) * d -- opór powietrza: wybicie gaśnie, zostaje wolne opadanie
				o.poz += o.v * d
				if o.poz.Y < podloga + 0.12 then
					o.poz = Vector3.new(o.poz.X, podloga + 0.12, o.poz.Z)
				end
				local kol = math.sin(wiek * o.tempo + o.faza)
				o.p.CFrame = CFrame.new(o.poz + o.bok * kol * 0.55) * CFrame.Angles(0, o.obr + wiek * 1.4, 0)
					* CFrame.Angles(kol * 0.55, 0, math.cos(wiek * o.tempo + o.faza) * 0.45)
				o.p.Transparency = if u > 0.6 then ((u - 0.6) / 0.4) ^ 2 else 0
			end
			return true
		end,
		zniszcz = function()
			for _, o in lista do
				o.p:Destroy()
			end
		end,
	})
end

-- smugi wiatru spod skrzydeł: cienkie białe kreski lecą z piórami, lekko falują, gasną przed celem
local function smugiWiatru(fx, od: Vector3, do_: Vector3, bok: Vector3, gora: Vector3, czas: number, ile: number, opoz: number)
	local lista = {}
	for i = 1, ile do
		local dl = los:NextNumber(1.6, 2.8)
		lista[i] = { p = fx:czesc({ Name = "WiatrOrla", Size = Vector3.new(0.09, 0.09, dl), Color = hex(if i % 2 == 0 then "#F2F7FF" else "#BFE6FA"),
			Material = Enum.Material.SmoothPlastic, Transparency = 1 }), b = los:NextNumber(-2.1, 2.1), g = los:NextNumber(-0.7, 1.5),
			opoz = opoz + los:NextNumber(0, 0.16), faza = los:NextNumber(0, 6), tempo = los:NextNumber(0.75, 1.0) }
	end
	local wiek = 0
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			for _, o in lista do
				local t = (wiek - o.opoz) / (czas * o.tempo)
				if t < 0 or t >= 1 then
					o.p.Transparency = 1
				else
					local e = 1 - (1 - t) ^ 2
					local fal = math.sin(t * 7 + o.faza) * 0.25
					local poz = od:Lerp(do_, e) + bok * (o.b * (1 - 0.55 * e)) + gora * (o.g + fal)
					local nast = od:Lerp(do_, math.min(e + 0.05, 1.05)) + bok * (o.b * (1 - 0.55 * (e + 0.05))) + gora * (o.g + math.sin((t + 0.04) * 7 + o.faza) * 0.25)
					o.p.CFrame = CFrame.lookAt(poz, nast)
					o.p.Transparency = 0.25 + 0.75 * math.abs(2 * t - 1) ^ 2.5
				end
			end
			return wiek < czas + opoz + 0.2
		end,
		zniszcz = function()
			for _, o in lista do
				o.p:Destroy()
			end
		end,
	})
end

-- Icicle Feathers, wersja 2: uderzenie skrzydeł wyrzuca pierścień wiatru; pięć piór rozkłada się w wachlarz przed orłem
-- (krótki zawis), po czym strzela łukami. Trzy środkowe biją w cel, dwa skrajne wbijają się w ziemię po bokach celu
-- i drgają jeszcze chwilę. Z piórami lecą smugi wiatru i lodowe ślady.
local function pioraSople(fx, od: Vector3, do_: Vector3, czas: number, opcje)
	opcje = opcje or {}
	local kier = do_ - od
	local jedn = if kier.Magnitude > 1e-3 then kier.Unit else Vector3.zAxis
	local bok = jedn:Cross(Vector3.yAxis)
	bok = if bok.Magnitude > 1e-3 then bok.Unit else Vector3.xAxis
	local gora = bok:Cross(jedn)
	local cel = if opcje.chybiony then do_ + jedn * 6 - Vector3.new(0, 1.2, 0) else do_
	local g = ziemia(fx, do_, 1)
	local ZAWIS = math.min(0.16, czas * 0.3)
	local STOI, ZNIKA = 0.6, 0.3
	local lista = {}
	for i = 1, 5 do
		local a = i - 3
		local skrajne = math.abs(a) == 2
		local p = pioro(fx, 1.15)
		local wachlarz = od + jedn * 0.6 + bok * a * 1.05 + gora * (1.5 - 0.4 * math.abs(a))
		local koniec = if skrajne then Vector3.new(do_.X, g.Y, do_.Z) + bok * a * 0.95 + jedn * 0.5 else cel + bok * a * 0.3 + gora * (0.35 - 0.3 * math.abs(a))
		local t = fx:trail(p.lopatka, Vector3.new(0.3, 0, 0.5), Vector3.new(-0.3, 0, 0.5), hex(LOD_KRAG), 0.22, 0.75)
		t.LightEmission = 0.15
		t.Color = ColorSequence.new(hex("#DDF4FF"), hex(LOD_KRAG))
		lista[i] = { p = p, start = od + bok * a * 0.3, a = wachlarz, b = wachlarz:Lerp(koniec, 0.5) + bok * a * 1.3 + gora * (1.5 + 0.3 * math.abs(a)),
			c = koniec, opoz = math.abs(a) * 0.035, faza = i * 1.3, skrajne = skrajne, wbite = false }
	end
	pierscienLot(fx, od - jedn * 0.4, od + jedn * 2.8, "#F2F7FF", 0.5, 2.7, 0.32, 0, 0.2)
	pierscienLot(fx, od - jedn * 0.4, od + jedn * 2.0, LOD_KRAG, 0.3, 1.8, 0.3, 0.07, 0.16)
	fx:iskry(od, SNIEG, 7, 9, 0.8, 10)
	smugiWiatru(fx, od, cel, bok, gora, czas, 7, ZAWIS * 0.6)
	local wiek = 0
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			local zyje = false
			for _, o in lista do
				local t0 = wiek - o.opoz
				local tl = (t0 - ZAWIS) / math.max(czas - o.opoz - ZAWIS, 0.05)
				if t0 < 0 then
					o.p.ustaw(CFrame.new(o.start), 1)
					zyje = true
				elseif tl < 0 then
					-- rozkładanie wachlarza: pióro wyskakuje spod skrzydła i celuje (sprężyście), lekko się cofa przed strzałem
					local k = sprezyscie(t0 / ZAWIS)
					local poz = o.start:Lerp(o.a, k) - jedn * 0.35 * (t0 / ZAWIS) ^ 2
					o.p.ustaw(CFrame.lookAt(poz, poz + (o.b - o.a).Unit), 1 - math.min(t0 / ZAWIS * 3, 1))
					zyje = true
				elseif tl < 1 then
					local e = tl ^ 1.7
					local e2 = e + 0.03
					local p0 = o.a:Lerp(o.b, e):Lerp(o.b:Lerp(o.c, e), e)
					local p1 = o.a:Lerp(o.b, e2):Lerp(o.b:Lerp(o.c, e2), e2)
					o.p.ustaw(CFrame.lookAt(p0, p1) * CFrame.Angles(0, 0, tl * math.pi * 2 + o.faza), 0)
					zyje = true
				elseif o.skrajne then
					-- skrajne pióro siedzi w ziemi: drga, po chwili gaśnie
					local po = t0 - (czas - o.opoz)
					local kierL = (o.c - o.b).Unit
					if not o.wbite then
						o.wbite = true
						fx:iskry(o.c + Vector3.new(0, 0.2, 0), SNIEG, 4, 7, 0.7, 22)
					end
					local drga = math.exp(-po / 0.13) * math.sin(po * 40) * 0.2
					local poz = o.c - kierL * 1.25
					local z = math.clamp((po - STOI) / ZNIKA, 0, 1)
					o.p.ustaw(CFrame.lookAt(poz, poz + kierL) * CFrame.new(0, 0, -1.25) * CFrame.Angles(drga, 0, 0) * CFrame.new(0, 0, 1.25), z * z)
					zyje = zyje or po < STOI + ZNIKA
				else
					o.p.ustaw(CFrame.new(o.c), 1)
				end
			end
			return zyje
		end,
		zniszcz = function()
			for _, o in lista do
				o.p.zniszcz()
			end
		end,
	})
end

-- trafienie piórami: lodowe groty pękają w odłamki, szron na ziemi, a w powietrzu zostają opadające piórka
local function wPioraTrafienie(fx, poz: Vector3, s: number)
	local g = ziemia(fx, poz, s)
	fx:kula(poz, hex("#DDEFFC"), 0.7 * s, 2.8 * s, 0.22, Enum.Material.SmoothPlastic, 0.4)
	krag(fx, g + Vector3.new(0, 0.12, 0), LOD_KRAG, 0.4 * s, 3.3 * s, 0.5, 0, 0.32)
	krag(fx, g + Vector3.new(0, 0.12, 0), "#F2F7FF", 0.3 * s, 2.2 * s, 0.45, 0.1, 0.22)
	odpryski(fx, poz, LOD, 8, 12 * s, 0.42 * s, Enum.Material.Glass, 0.6, true)
	fx:iskry(poz, SNIEG, 8, 9, 0.8 * s, 20)
	piorkaOpadaja(fx, poz + Vector3.new(0, 0.4, 0), 6, 5, 1.7, g.Y)
end

-- Feather Cage, wersja 2. Jedna klatka = jeden obiekt, który prowadzi ją od początku do końca:
--   spadanie — osiem wielkich piór wbija się po kolei wokół celu (krąg śniegu ściąga się wcześniej w to miejsce);
--   zamknięcie — gdy cel jest ogłuszony, ozdoba efektu (M.WYGLADY.klatka_pior) ustawia K.trzyma: między piórami
--                wyrastają dwa rzędy lodowych prętów i szron na ziemi; klatka stoi tak długo, jak trwa ogłuszenie;
--   szarpnięcie — K.pulsT (stracona tura): pióra się trzęsą, pręty błyskają;
--   wypuszczenie — K.puszczaj albo brak ogłuszenia: pręty pękają w odłamki, pióra wyskakują z ziemi, opadają piórka.
-- Klatka jest ażurowa (pióra zajmują mniej niż połowę obwodu), żeby było widać, kto w niej siedzi.
-- czeka = ile sekund sceny stoi bez ozdoby ogłuszenia (odtwarzacz zakłada ją dopiero po reakcji celu na trafienie)
local KLATKA_N, KLATKA_S, KLATKA_R = 7, 1.45, 2.3
local function klatka(fx, g: Vector3, czas: number, czeka: number)
	local N, S, R = KLATKA_N, KLATKA_S, KLATKA_R
	local DL = 1.45 * S -- od środka pióra do poziomu ziemi (grot wbity na ok. pół długości)
	local K = { trzyma = false, puszczaj = false, pulsT = 0, koniec = false, wypuszczana = false }
	local lista = {}
	for i = 1, N do
		local kat = (i + 0.3) / N * 2 * math.pi
		local na = Vector3.new(math.cos(kat), 0, math.sin(kat))
		local stop = g + na * R
		local laduje = math.max(czas - 0.04 - 0.3 * (N - i) / (N - 1), 0.04)
		local a = stop + Vector3.new(0, 11, 0) - na * 1.4
		lista[i] = { p = pioro(fx, S), a = a, c = stop, na = na, kierL = (stop - a).Unit, dl = (stop - a).Magnitude, laduje = laduje,
			lot = math.min(0.24, laduje), wbite = false, faza = i * 1.7 }
	end
	krag(fx, g + Vector3.new(0, 0.12, 0), "#F2F7FF", R + 2.6, R + 0.2, math.max(czas, 0.2), 0, 0.3)
	-- pióro stojące w ziemi: wnik < 0 = wysunięte w górę, kat = wychylenie wokół miejsca wbicia
	local function ustaw(o, wnik: number, kat: number, tr: number)
		local poz = o.c - o.kierL * (DL - wnik)
		o.p.ustaw(CFrame.lookAt(poz, poz + o.kierL, o.na) * CFrame.new(0, 0, -DL) * CFrame.Angles(kat, 0, 0) * CFrame.new(0, 0, DL), tr)
	end
	local prety, szron = {}, nil
	local function zamknij()
		for rzad, w in { { 0.8, 0.26, "#5CC8F0" }, { 2.15, 0.2, "#8AD8F8" } } do
			for i = 1, N do
				local o, n = lista[i], lista[i % N + 1]
				local a, b = o.c - o.kierL * (w[1] * S), n.c - n.kierL * (w[1] * S)
				table.insert(prety, { p = fx:czesc({ Name = "PretKlatki", Size = Vector3.new(w[2], w[2], 0.05), Color = hex(w[3]),
					Material = Enum.Material.SmoothPlastic, Transparency = 1 }), a = a, b = b, gr = w[2], kolor = hex(w[3]), opoz = (i - 1) * 0.022 + (rzad - 1) * 0.09 })
			end
		end
		szron = fx:czesc({ Name = "SzronKlatki", Shape = Enum.PartType.Cylinder, Size = Vector3.new(0.1, 0.2, 0.2), Color = hex("#DDEFFC"),
			Material = Enum.Material.SmoothPlastic, Transparency = 0.35, CFrame = CFrame.new(g + Vector3.new(0, 0.07, 0)) * CFrame.Angles(0, 0, math.pi / 2) })
		fx:kula(g + Vector3.new(0, 1.6, 0), hex("#DDEFFC"), 1.2, 4.6, 0.24, Enum.Material.SmoothPlastic, 0.55)
	end
	local function sprzataj()
		for _, o in lista do
			o.p.zniszcz()
		end
		for _, pr in prety do
			pr.p:Destroy()
		end
		table.clear(prety)
		if szron then
			szron:Destroy()
			szron = nil
		end
		K.koniec = true
	end
	local wiek, tZamk, tPusc = 0, nil, nil
	fx:dodaj({
		krok = function(_, d)
			wiek += d
			if K.pulsT > 0 then
				K.pulsT -= d
			end
			-- stany
			if not tPusc then
				if K.trzyma and not tZamk and wiek >= czas then
					tZamk = wiek
					zamknij()
				end
				if K.puszczaj or (not K.trzyma and wiek > czas + czeka) or (tZamk and wiek - tZamk > 30) then
					tPusc = wiek
					K.wypuszczana = true
					-- pęknięcie klatki
					if tZamk then
						for i = 1, #prety, 4 do
							odpryski(fx, prety[i].a:Lerp(prety[i].b, 0.5), LOD, 3, 9, 0.4, Enum.Material.Glass, 0.6, true)
						end
						krag(fx, g + Vector3.new(0, 0.12, 0), LOD_KRAG, R * 0.6, R + 2.8, 0.5, 0, 0.32)
					end
					for _, pr in prety do
						pr.p:Destroy()
					end
					table.clear(prety)
					if szron then
						szron:Destroy()
						szron = nil
					end
					fx:iskry(g + Vector3.new(0, 0.5, 0), SNIEG, 10, 9, 0.9, 18)
					piorkaOpadaja(fx, g + Vector3.new(0, 2.2, 0), if tZamk then 8 else 4, 6, 1.8, g.Y)
				end
			end
			-- pióra
			local szarp = if K.pulsT > 0 then K.pulsT / 0.45 else 0
			for _, o in lista do
				if tPusc then
					local u = math.clamp((wiek - tPusc) / 0.42, 0, 1)
					ustaw(o, -(1 - (1 - u) ^ 3) * 1.9 * S, -u * 0.55, u * u)
				else
					local t = (wiek - (o.laduje - o.lot)) / o.lot
					if t < 0 then
						o.p.ustaw(CFrame.new(o.a), 1)
					elseif t < 1 then
						ustaw(o, -(1 - t * t) * o.dl, 0, 1 - math.min(t * 4, 1))
					else
						if not o.wbite then
							o.wbite = true
							fx:iskry(o.c + Vector3.new(0, 0.2, 0), SNIEG, 4, 7, 0.7, 22)
							fx:kula(o.c + Vector3.new(0, 0.2, 0), hex("#F2F7FF"), 0.4, 1.6, 0.2, Enum.Material.SmoothPlastic, 0.4)
						end
						local po = wiek - o.laduje
						local kat = math.exp(-po / 0.14) * math.sin(po * 40) * 0.16 + math.sin(wiek * 2.1 + o.faza) * 0.015
							+ szarp * math.sin(wiek * 46 + o.faza) * 0.1
						ustaw(o, 0, kat, 0)
					end
				end
			end
			-- pręty i szron
			if tZamk and not tPusc then
				local po = wiek - tZamk
				for _, pr in prety do
					local k = math.clamp((po - pr.opoz) / 0.14, 0, 1)
					k = 1 - (1 - k) ^ 3
					if k <= 0 then
						pr.p.Transparency = 1
					else
						local koniec = pr.a:Lerp(pr.b, k)
						pr.p.Size = Vector3.new(pr.gr, pr.gr, math.max((koniec - pr.a).Magnitude, 0.05))
						pr.p.CFrame = CFrame.lookAt(pr.a:Lerp(koniec, 0.5), pr.b)
						pr.p.Transparency = 0.08
						pr.p.Color = pr.kolor:Lerp(Color3.new(1, 1, 1), math.max(szarp * 0.8, math.clamp(1 - (po - pr.opoz) / 0.3, 0, 1) * 0.7))
					end
				end
				if szron then
					local r = (R + 0.5) * (1 - (1 - math.clamp(po / 0.25, 0, 1)) ^ 3)
					szron.Size = Vector3.new(0.1, math.max(2 * r, 0.2), math.max(2 * r, 0.2))
				end
			end
			return not (tPusc and wiek - tPusc > 0.45)
		end,
		zniszcz = sprzataj,
	})
	return K
end

-- pocisk Feather Cage: krąg podmuchu pod orłem, pióra spadają na cel (przy uniku — w miejsce, gdzie stał)
local function klatkaPior(fx, od: Vector3, do_: Vector3, czas: number, opcje)
	local g = ziemia(fx, do_, 1)
	local podOrlem = Vector3.new(od.X, g.Y + 0.12, od.Z)
	krag(fx, podOrlem, "#F2F7FF", 0.5, 4.8, 0.5, 0, 0.42)
	krag(fx, podOrlem, LOD_KRAG, 0.5, 3.6, 0.5, 0.12, 0.3)
	fx:iskry(podOrlem + Vector3.new(0, 0.3, 0), SNIEG, 10, 10, 0.9, 16)
	piorkaOpadaja(fx, od + Vector3.new(0, 0.5, 0), 4, 4, 1.6, g.Y)
	fx.gorKlatka = klatka(fx, g, czas, if opcje and opcje.chybiony then 0.3 else 2.0)
	-- klatka żyje własnym obiektem; ten tylko odlicza lot (odtwarzacz czeka na koniec pocisku)
	local wiek = 0
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			return wiek < czas + 0.05
		end,
	})
end

local function wKlatka(fx, poz: Vector3, s: number)
	local g = ziemia(fx, poz, s) + Vector3.new(0, 0.12, 0)
	krag(fx, g, LOD_KRAG, 0.4 * s, 3.6 * s, 0.5, 0, 0.36)
	fx:iskry(poz, SNIEG, 8, 8, 0.8 * s, 18)
end

-- ozdoba ogłuszenia po Feather Cage: zamiast pnączy silnika cel siedzi w klatce z piór (ta sama, która właśnie spadła;
-- gdy jej nie ma — np. efekt odświeżony — spada nowa). Koniec ogłuszenia = klatka pęka.
local function wygladKlatka(fx, aktor)
	local K = fx.gorKlatka
	if not K or K.koniec or K.wypuszczana or K.trzyma then
		K = klatka(fx, aktor:cfZiemi().Position, 0.34, 2.0)
		fx.gorKlatka = K
	end
	K.trzyma = true
	local o = { aktor = aktor, czesci = {}, zniszczona = false, wiek = 0, pulsy = 0 }
	function o:zniszcz()
		if not self.zniszczona then
			self.zniszczona = true
			K.puszczaj = true
		end
	end
	function o:puls()
		K.pulsT = 0.45
	end
	function o:krok(_d) end
	table.insert(fx.ozdoby, o)
	return o
end

------------------------------------------------------------------ rejestracja
M.POCISKI = { sopel = sopel, oddech = oddechSople, wiatr = wiatrLatarni, fala_dzwonu = falaDzwonu, owca_bieg = owcaBieg,
	piora = pioraSople, klatka_pior = klatkaPior }
M.WYBUCHY = { lod_gor = wLod, szron = wSzronSople, granit = wGranit, dzwon = wDzwon, dzwon_wielki = wDzwonFala, krysztal = wKrysztal,
	gwizd = aGwizdEcho, zaspa = wZaspa, sniezny_glaz = wSnieznyGlaz, owca = wOwcaTrafienie, klatka_trafienie = wKlatka,
	piora_trafienie = wPioraTrafienie }
M.WYGLADY = { klatka_pior = wygladKlatka }

-- dziennik do prób: atrybut OstatnieEfektyGor kontenera walki = „nazwa@czas gry;…” (workspace.DistributedGameTime)
local function zDziennikiem(nazwa: string, f)
	return function(fx, ...)
		local k = workspace:FindFirstChild("GoryWalka") or (fx.folder and fx.folder.Parent)
		if k then
			local stary = k:GetAttribute("OstatnieEfektyGor") or ""
			if #stary < 3000 then
				k:SetAttribute("OstatnieEfektyGor", stary .. string.format("%s@%.2f;", nazwa, workspace.DistributedGameTime))
			end
		end
		return f(fx, ...)
	end
end

function M.zarejestruj(Efekty)
	for k, f in M.POCISKI do
		Efekty.POCISKI[k] = zDziennikiem(k, f)
	end
	for k, f in M.WYBUCHY do
		Efekty.WYBUCHY[k] = zDziennikiem(k, f)
	end
	for k, f in M.WYGLADY do
		Efekty.WYGLADY[k] = zDziennikiem(k, f)
	end
	-- blok celu zostawia znak czasu: zablokowana owca nie powala
	local blok = Efekty.WYBUCHY.blok
	if blok and not Efekty.gorBlokOwiniety then
		Efekty.gorBlokOwiniety = true
		Efekty.WYBUCHY.blok = function(fx, ...)
			fx.gorBlok = os.clock()
			return blok(fx, ...)
		end
	end
	-- raz na walkę: strażnik nory świstaka (Efekty.nowe owinięte tylko u tego klienta)
	if not Efekty.gorNoweOwiniete then
		Efekty.gorNoweOwiniete = true
		local nowe = Efekty.nowe
		Efekty.nowe = function(folder, U)
			local fx = nowe(folder, U)
			local ok, blad = pcall(M.nowaWalka, fx)
			if not ok then
				warn("[GoryWalka] nowaWalka: " .. tostring(blad))
			end
			return fx
		end
	end
	return true
end

return M
