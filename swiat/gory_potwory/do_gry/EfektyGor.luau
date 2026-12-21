--[[
	EfektyGor — własny wygląd umiejętności potworów Gór (Whipcream Peaks) w walce v2. Tylko w Studio (próbne walki,
	swiat/gory_potwory/do_gry/walka.py); dopisuje nazwy do rejestrów Efekty3D U TEGO KLIENTA, wspólne pliki walk bez
	zmian. Klocki i materiały wbudowane, bez uploadów, bez świateł i bez kolczastych gwiazdek. Wszystko powstaje
	w folderze sceny i znika z fx:wyczysc().

	Język Gór: lód w kanciastych soplach, śnieg w kopułach i kłębach, granit w odłupkach, dzwon jako kręgi z brązu
	i lodowego błękitu rozchodzące się po ziemi.

	Pociski: sopel (Ice Shard kopczyka), oddech (Frost Breath yeti: stożek kłębów szronu), wiatr (Summit Wind Pasterza:
	         podmuch z latarni ze smugami wiatru).
	Wybuchy: lod_gor (odpryski lodu i krąg szronu), szron (kryształy lodu wyrastają wokół celu), granit (szarża barana),
	         dzwon i dzwon_wielki (kręgi dzwonu), krysztal (pazury świstaka), zaspa (kopuły śniegu zamykają nogi celu),
	         sniezny_glaz (głaz yeti rozbija się na bryły śniegu), owca (kamienna owca wtacza się w cel i pęka);
	         aura gwizd (kręgi gwizdu świstaka idą w górę).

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

-- Frost Breath (Rimebeard Yeti): stożek kłębów szronu z paszczy, bez pocisku
local function oddech(fx, od: Vector3, do_: Vector3, czas: number, opcje)
	return strumien(fx, od, do_, czas, opcje or {}, { hex("#CFEAFB"), hex("#9EDCF8"), hex("#F2F7FF"), hex("#6CCBF2") }, 1.5, 0)
end

-- Summit Wind (Stone Shepherd): błękitny płomień latarni wydłuża się w podmuch ze smugami wiatru i śniegiem
local function wiatr(fx, od: Vector3, do_: Vector3, czas: number, opcje)
	fx:kula(od, hex(LOD[1]), 0.8, 3.0, 0.3, nil, 0.3)
	fx:iskry(od, SNIEG, 10, 12, 1.0, 6)
	return strumien(fx, od, do_, czas, opcje or {}, { hex("#5CC8F0"), hex("#B4E6FA"), hex("#F2F7FF") }, 1.9, 6, 1.45)
end

------------------------------------------------------------------ wybuchy
local function wLod(fx, poz: Vector3, s: number)
	fx:kula(poz, hex(LOD[2]), 0.7 * s, 3.2 * s, 0.22, nil, 0.3)
	odpryski(fx, poz, LOD, 9, 13 * s, 0.6 * s, Enum.Material.Glass, 0.75, true)
	krag(fx, ziemia(fx, poz, s) + Vector3.new(0, 0.12, 0), LOD_KRAG, 0.4 * s, 3.6 * s, 0.5, 0, 0.3)
	fx:iskry(poz, SNIEG, 10, 10, 0.9 * s, 22)
end

-- kryształy lodu wyrastają wokół celu (po mroźnym oddechu): każdy z dwóch skrzyżowanych beleczek, pochylony na zewnątrz
local function wSzron(fx, poz: Vector3, s: number)
	local g = ziemia(fx, poz, s)
	fx:kula(poz, hex("#DDEFFC"), 1.0 * s, 4.6 * s, 0.4, Enum.Material.SmoothPlastic, 0.4)
	local lista = {}
	for i = 1, 7 do
		local kat = i / 7 * 2 * math.pi + los:NextNumber(-0.25, 0.25)
		local r = los:NextNumber(1.3, 2.3) * s
		local h = los:NextNumber(1.1, 2.3) * s
		local w = los:NextNumber(0.45, 0.7) * s
		local baza = CFrame.new(g + Vector3.new(math.cos(kat) * r, 0, math.sin(kat) * r)) * CFrame.Angles(0, -kat + math.pi / 2, 0)
			* CFrame.Angles(math.rad(los:NextNumber(10, 24)), 0, 0)
		local a = fx:czesc({ Name = "KrysztalSzronu", Size = Vector3.new(w, 0.1, w), Color = hex(LOD[(i - 1) % 4 + 1]), Material = Enum.Material.Glass,
			Transparency = 0.15 })
		local b = fx:czesc({ Name = "KrysztalSzronu", Size = Vector3.new(w * 0.6, 0.1, w * 0.6), Color = hex(LOD[4]), Material = Enum.Material.Glass,
			Transparency = 0.1 })
		table.insert(lista, { czesci = { a, b }, opoz = (r / s - 1.3) * 0.08 + i * 0.012, ustaw = function(k: number, zanik: number)
			local wys = math.max(h * k, 0.05)
			a.Size = Vector3.new(w, wys, w)
			a.CFrame = baza * CFrame.new(0, wys / 2, 0)
			b.Size = Vector3.new(w * 0.6, wys * 1.3, w * 0.6)
			b.CFrame = baza * CFrame.new(0, wys * 0.65, 0) * CFrame.Angles(0, math.pi / 4, 0)
			a.Transparency = 0.15 + 0.85 * zanik
			b.Transparency = 0.1 + 0.9 * zanik
		end })
	end
	wyrastanie(fx, lista, 0.22, 0.7, 0.35)
	krag(fx, g + Vector3.new(0, 0.12, 0), "#DDEFFC", 0.5 * s, 4.2 * s, 0.55, 0, 0.35)
	fx:iskry(poz, SNIEG, 12, 9, 0.9 * s, 16)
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

-- Bell Toll (Stone Shepherd): cztery kręgi przez całą arenę i druga, cichsza seria (echo)
local function wDzwonWielki(fx, poz: Vector3, s: number)
	kregiDzwonu(fx, poz, s, 10.5, 4)
	local g = ziemia(fx, poz, s) + Vector3.new(0, 0.14, 0)
	krag(fx, g, BRAZ_JASNY, 0.5 * s, 13 * s, 0.9, 0.55, 0.42)
	krag(fx, g, LOD_KRAG, 0.5 * s, 14.5 * s, 0.95, 0.68, 0.36)
end

-- Pickaxe Flurry (Cragtooth Marmot): drobne odpryski kryształu spod pazurów
local function wKrysztal(fx, poz: Vector3, s: number)
	fx:kula(poz, hex(LOD[2]), 0.4 * s, 1.8 * s, 0.16, nil, 0.35)
	odpryski(fx, poz, LOD, 7, 15 * s, 0.4 * s, Enum.Material.Glass, 0.55, true)
end

-- Piercing Whistle (aura na siebie): trzy błękitne kręgi rozchodzą się wokół świstaka, jak dźwięk
local function aGwizd(fx, poz: Vector3, s: number)
	for i = 1, 3 do
		krag(fx, poz + Vector3.new(0, (-0.2 + 0.5 * i) * s, 0), if i == 2 then "#B4E6FA" else LOD_KRAG, 0.3 * s, (1.5 + 0.6 * i) * s, 0.5, (i - 1) * 0.1, 0.28)
	end
	fx:iskry(poz + Vector3.new(0, 0.8 * s, 0), { hex("#B4E6FA"), hex(LOD_KRAG) }, 6, 6, 0.6 * s, 4)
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

-- Stone Sheep (Stone Shepherd): kamienna owca wbiega zza pleców celu, bodzie go i rozsypuje się na odłupki i śnieg.
-- Owca z brył: runo z trzech jasnych głazów, ciemny łeb z rogami z brązu, cztery krótkie nogi, dzwonek pod szyją.
local OWCA = { -- { przesunięcie (× r), rozmiar (× r), kolor, kula? }; przód owcy = −Z
	{ Vector3.new(0, 0, 0.1), Vector3.new(2.0, 2.0, 2.0), "#C9CCE0", true },
	{ Vector3.new(0, 0.12, 0.85), Vector3.new(1.7, 1.7, 1.7), "#B4B8D2", true },
	{ Vector3.new(0, 0.1, -0.7), Vector3.new(1.75, 1.75, 1.75), "#D6D9EA", true },
	{ Vector3.new(0, 0.95, 0.15), Vector3.new(1.3, 0.3, 1.7), "#F2F7FF", false }, -- czapa śniegu na grzbiecie
	{ Vector3.new(0, 0.15, -1.55), Vector3.new(0.85, 0.85, 0.9), "#4A4766", false }, -- łeb
	{ Vector3.new(0.55, 0.55, -1.4), Vector3.new(0.35, 0.5, 0.6), "#B5651D", false }, -- rogi
	{ Vector3.new(-0.55, 0.55, -1.4), Vector3.new(0.35, 0.5, 0.6), "#B5651D", false },
	{ Vector3.new(0, -0.5, -1.35), Vector3.new(0.4, 0.4, 0.4), "#E09A2B", true }, -- dzwonek
	{ Vector3.new(0.5, -1.05, -0.6), Vector3.new(0.38, 0.8, 0.38), "#4A4766", false },
	{ Vector3.new(-0.5, -1.05, -0.6), Vector3.new(0.38, 0.8, 0.38), "#4A4766", false },
	{ Vector3.new(0.5, -1.05, 0.75), Vector3.new(0.38, 0.8, 0.38), "#4A4766", false },
	{ Vector3.new(-0.5, -1.05, 0.75), Vector3.new(0.38, 0.8, 0.38), "#4A4766", false },
}

local function wOwca(fx, poz: Vector3, s: number)
	local g = ziemia(fx, poz, s)
	local bok = -odNapastnika(fx, poz) -- owca wbiega zza pleców celu, z otwartej strony kadru (Pasterz stoi z drugiej)
	local r = 1.5 * s
	local wys = 1.45 * r -- środek runa nad ziemią (nogi pod spodem)
	local start, meta = g + bok * 11 * s + Vector3.new(0, wys, 0), g + bok * 1.6 * s + Vector3.new(0, wys, 0)
	local czesci = {}
	for _, w in OWCA do
		table.insert(czesci, { fx:czesc({ Name = "KamiennaOwca", Shape = if w[4] then Enum.PartType.Ball else Enum.PartType.Block, Size = w[2] * r,
			Color = hex(w[3]), Material = if w[4] then Enum.Material.Slate else Enum.Material.SmoothPlastic }), CFrame.new(w[1] * r) })
	end
	local wiek, czas = 0, 0.3
	local function ustaw(u: number)
		local p = start:Lerp(meta, u * u) + Vector3.new(0, math.sin(u * math.pi) * 0.9 * s, 0) -- sus
		local cf = CFrame.lookAt(p, p - bok) * CFrame.Angles(math.rad(-10 - 14 * u), 0, 0) -- łeb w dół: bodzie
		for _, x in czesci do
			x[1].CFrame = cf * x[2]
		end
	end
	ustaw(0)
	fx:dodaj({
		krok = function(_, d)
			wiek += d
			local u = math.min(wiek / czas, 1)
			ustaw(u)
			if u >= 1 then
				fx:kula(meta, hex("#F2F7FF"), 1.0 * s, 4.8 * s, 0.38, Enum.Material.SmoothPlastic, 0.4)
				odpryski(fx, meta, { "#C9CCE0", "#B4B8D2", "#8E8AA8", "#4A4766" }, 11, 15 * s, 0.95 * s, Enum.Material.Slate, 0.9, false)
				odpryski(fx, meta, SNIEG_HEX, 5, 10 * s, 0.6 * s, Enum.Material.SmoothPlastic, 0.7, false)
				odpryski(fx, meta, { "#E09A2B" }, 1, 13 * s, 0.45 * s, Enum.Material.SmoothPlastic, 0.9, false) -- dzwonek odlatuje
				krag(fx, g + Vector3.new(0, 0.12, 0), "#C9CCE0", 0.6 * s, 5.0 * s, 0.5, 0, 0.5)
				return false
			end
			return true
		end,
		zniszcz = function()
			for _, x in czesci do
				x[1]:Destroy()
			end
		end,
	})
end

------------------------------------------------------------------ rejestracja
M.POCISKI = { sopel = sopel, oddech = oddech, wiatr = wiatr }
M.WYBUCHY = { lod_gor = wLod, szron = wSzron, granit = wGranit, dzwon = wDzwon, dzwon_wielki = wDzwonWielki, krysztal = wKrysztal,
	gwizd = aGwizd, zaspa = wZaspa, sniezny_glaz = wSnieznyGlaz, owca = wOwca }
M.WYGLADY = {}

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
	return true
end

return M
