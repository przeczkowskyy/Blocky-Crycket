--[[
	EfektyPustyni — własny wygląd umiejętności potworów Pustyni (Sunpan Dunes) w walce v2. Tylko w Studio (próbne walki,
	swiat/pustynia_potwory/do_gry/walka.py); dopisuje nazwy do rejestrów Efekty3D U TEGO KLIENTA, wspólne pliki walk
	bez zmian. Klocki, materiały wbudowane i domyślne cząsteczki, bez uploadów i bez świateł (PointLight). Wszystko
	powstaje w folderze sceny i znika z fx:wyczysc().

	Pociski: promien_slonca (Sun Beam Strażnika), szklo (Molten Glass Sandwhirla), kolec (Cactus Sting Skorpiona).
	Wybuchy: slonce, trzesienie (Sand Quake: pęknięcia ziemi i wypiętrzone płyty), piasek, glaz (Rolling Boulder),
	         szklo, kolce; aury (błysk umiejętności na siebie): piaskowiec (Stone Skin), wir_piasku (Sand Wall),
	         oko_krysztalu (Crystal Gaze).
	Ozdoby statusów: piaskowe_plyty (kamienna skóra), wir_piasku (bariera), oczy_krysztalu (skupienie).

	Użycie: require(this).zarejestruj(require(TestWalki2.Moduly.Efekty3D))
]]
local M = {}

local los = Random.new()
local rad = math.rad

local function hex(h: string): Color3
	return Color3.fromHex(h)
end

local function gladko(x: number): number
	x = math.clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end

local PIASEK = { hex("#F2D49B"), hex("#E8B878"), hex("#D49A5A"), hex("#FFF1CF") }
local PIASKOWIEC = { "#E8B878", "#D9A35E", "#F2CF94", "#C98A4E" }
local PLYTY_SKORY = { "#FFE2A8", "#F2CF94", "#FFD27A", "#FFF1CF" } -- jaśniejsze niż ciało Strażnika i Scaraba

-- punkt ziemi pod pozycją (pęknięcia, płyty): spód modelu aktora stojącego najbliżej (stopy celu stoją na płycie sceny),
-- a bez aktora — pierwsza stała, widoczna część pod spodem poza sceną walki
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

-- „gwiazda”: cienkie świecące promienie rozchodzące się z punktu i gasnące
local function gwiazda(fx, poz: Vector3, kolory: { Color3 }, ile: number, dl: number, czas: number, gr: number?)
	local promienie = {}
	for i = 1, ile do
		local kier = Vector3.new(los:NextNumber(-1, 1), los:NextNumber(-0.5, 1), los:NextNumber(-1, 1))
		if kier.Magnitude < 0.1 then
			kier = Vector3.yAxis
		end
		local p = fx:czesc({ Name = "Promien", Size = Vector3.new(gr or 0.18, gr or 0.18, 0.2), Color = kolory[(i - 1) % #kolory + 1] })
		promienie[i] = { p = p, kier = kier.Unit, dl = dl * los:NextNumber(0.7, 1.2) }
	end
	local wiek = 0
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			local u = wiek / czas
			if u >= 1 then
				return false
			end
			for _, r in promienie do
				local l = r.dl * (1 - (1 - u) ^ 2)
				local start = poz + r.kier * l * 0.35
				local koniec = poz + r.kier * l
				r.p.Size = Vector3.new(r.p.Size.X, r.p.Size.Y, math.max(0.05, (koniec - start).Magnitude))
				r.p.CFrame = CFrame.lookAt((start + koniec) / 2, koniec)
				r.p.Transparency = u * u
			end
			return true
		end,
		zniszcz = function()
			for _, r in promienie do
				r.p:Destroy()
			end
		end,
	})
end

-- odłamki z grawitacją, które kręcą się i gasną (płyty piaskowca, szkło); materiał i kolory z wywołania
local function odlamki(fx, poz: Vector3, kolory: { string }, ile: number, predkosc: number, rozmiar: number, mat: Enum.Material, czas: number)
	local lista = {}
	for i = 1, ile do
		local kier = Vector3.new(los:NextNumber(-1, 1), los:NextNumber(0.2, 1.2), los:NextNumber(-1, 1)).Unit
		local r = rozmiar * los:NextNumber(0.6, 1.1)
		local p = fx:czesc({ Name = "Odlamek", Size = Vector3.new(r * 1.3, r * 0.5, r), Color = hex(kolory[(i - 1) % #kolory + 1]),
			Material = mat, Transparency = if mat == Enum.Material.Glass then 0.25 else 0 })
		lista[i] = { p = p, poz = poz, v = kier * predkosc * los:NextNumber(0.6, 1.1),
			w = Vector3.new(los:NextNumber(-9, 9), los:NextNumber(-9, 9), los:NextNumber(-9, 9)), obr = CFrame.identity }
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
				o.v += Vector3.new(0, -38, 0) * d
				o.poz += o.v * d
				o.obr *= CFrame.Angles(o.w.X * d, o.w.Y * d, o.w.Z * d)
				o.p.CFrame = CFrame.new(o.poz) * o.obr
				if u > 0.6 then
					o.p.Transparency = math.max(o.p.Transparency, (u - 0.6) / 0.4)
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

------------------------------------------------------------------ pociski
-- Sun Beam (Strażnik Klepsydry): złota tarcza słońca rozpala się nad koroną, a z niej promień dosięga celu w czasie
-- lotu i trzyma się chwilę, pulsując; 5 części + 1 emiter.
local function promienSlonca(fx, od: Vector3, do_: Vector3, czas: number, opcje)
	local cel = if opcje.chybiony then do_ + (do_ - od).Unit * 8 else do_
	local tarcza = fx:czesc({ Name = "Slonce", Shape = Enum.PartType.Ball, Size = Vector3.one * 0.4, Color = hex("#FFF3B0") })
	local korona = fx:czesc({ Name = "SlonceKorona", Shape = Enum.PartType.Ball, Size = Vector3.one * 0.6, Color = hex("#FFB52E"), Transparency = 0.45 })
	local rdzen = fx:czesc({ Name = "PromienRdzen", Shape = Enum.PartType.Cylinder, Size = Vector3.new(0.1, 0.35, 0.35), Color = hex("#FFFFFF") })
	local blask = fx:czesc({ Name = "PromienBlask", Shape = Enum.PartType.Cylinder, Size = Vector3.new(0.1, 1.1, 1.1), Color = hex("#FFD23F"), Transparency = 0.35 })
	local otoczka = fx:czesc({ Name = "PromienOtoczka", Shape = Enum.PartType.Cylinder, Size = Vector3.new(0.1, 1.9, 1.9), Color = hex("#FF9A2E"),
		Material = Enum.Material.ForceField, Transparency = 0.2 })
	local grot = fx:czesc({ Name = "PromienGrot", Size = Vector3.one * 0.2, Transparency = 1 })
	fx:emiter(grot, { Color = ColorSequence.new(hex("#FFE14A"), hex("#FFFFFF")), Rate = 70, Lifetime = NumberRange.new(0.25, 0.5),
		Speed = NumberRange.new(4, 9), SpreadAngle = Vector2.new(70, 70), Size = NumberSequence.new(0.35, 0), LightEmission = 1 })
	local wiek = 0
	local trzyma = 0.55
	local wyslany = false
	local czesci = { tarcza, korona, rdzen, blask, otoczka, grot }
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			local u = math.min(wiek / math.max(czas, 0.01), 1)
			local ugas = math.clamp((wiek - czas) / trzyma, 0, 1)
			-- tarcza słońca: szybko rośnie, potem pulsuje
			local rs = 0.5 + 2.3 * gladko(u * 2.5) + 0.15 * math.sin(wiek * 30)
			tarcza.Size = Vector3.one * rs
			korona.Size = Vector3.one * rs * 1.8
			tarcza.CFrame = CFrame.new(od)
			korona.CFrame = CFrame.new(od)
			-- promień wysuwa się od 15% lotu do końca
			local w = gladko((u - 0.15) / 0.85)
			local tip = od:Lerp(cel, w)
			local dl = (tip - od).Magnitude
			local puls = 1 + 0.18 * math.sin(wiek * 40)
			if dl > 0.05 then
				local cf = CFrame.lookAt((od + tip) / 2, tip) * CFrame.Angles(0, rad(90), 0)
				rdzen.Size = Vector3.new(dl, 0.55 * puls, 0.55 * puls)
				blask.Size = Vector3.new(dl, 1.7 * puls, 1.7 * puls)
				otoczka.Size = Vector3.new(dl, 2.9 * puls, 2.9 * puls)
				rdzen.CFrame, blask.CFrame, otoczka.CFrame = cf, cf, cf
			else
				rdzen.Transparency, blask.Transparency, otoczka.Transparency = 1, 1, 1
			end
			if dl > 0.05 and ugas == 0 then
				rdzen.Transparency, blask.Transparency, otoczka.Transparency = 0, 0.35, 0.2
			end
			grot.CFrame = CFrame.new(tip)
			if u >= 1 and not wyslany then
				wyslany = true
				if opcje.naKoniec then
					task.spawn(opcje.naKoniec)
				end
			end
			if ugas > 0 then
				for _, p in czesci do
					p.LocalTransparencyModifier = ugas
				end
				local e = grot:FindFirstChildOfClass("ParticleEmitter")
				if e then
					e.Enabled = false
				end
			end
			return ugas < 1
		end,
		zniszcz = function()
			for _, p in czesci do
				p:Destroy()
			end
		end,
	})
end

-- Molten Glass (Sandwhirl): kula rozżarzonego szkła — pomarańczowy rdzeń w szklanej skorupie, dwa jasne odpryski
-- krążą wokół, z kuli kapie żar; 4 części + smuga + 1 emiter.
local function szklo(fx, od: Vector3, do_: Vector3, czas: number, opcje)
	local r = fx:czesc({ Name = "SzkloRdzen", Shape = Enum.PartType.Ball, Size = Vector3.one * 0.85, Color = hex("#FF7A1F") })
	local g = fx:czesc({ Name = "Szklo", Shape = Enum.PartType.Ball, Size = Vector3.one * 1.45, Color = hex("#FFC48A"),
		Material = Enum.Material.Glass, Transparency = 0.35 })
	local o1 = fx:czesc({ Name = "SzkloOdprysk", Size = Vector3.new(0.3, 0.3, 0.55), Color = hex("#FFF3B8") })
	local o2 = fx:czesc({ Name = "SzkloOdprysk", Size = Vector3.new(0.25, 0.25, 0.45), Color = hex("#7FE8E0") })
	fx:trail(g, Vector3.new(0, 0.55, 0), Vector3.new(0, -0.55, 0), hex("#FF9A2E"), 0.3, 1.1)
	fx:emiter(r, { Color = ColorSequence.new(hex("#FFB040"), hex("#FF5A14")), Rate = 35, Lifetime = NumberRange.new(0.3, 0.55),
		Speed = NumberRange.new(0.5, 2), SpreadAngle = Vector2.new(60, 60), Acceleration = Vector3.new(0, -25, 0),
		Size = NumberSequence.new(0.28, 0.05), LightEmission = 0.9 })
	if opcje.luk == nil then
		opcje.luk = 0.6
	end
	opcje.wirowanie = 0.45
	-- kula w prawej dłoni Sandwhirla (świecące siatki P_/N_DlonP przy wylocie) znika na czas lotu i wraca po trafieniu
	local schowane = {}
	for _, p in fx.folder:GetDescendants() do
		if p:IsA("BasePart") and string.match(p.Name, "^[NP]_DlonP") and (p.Position - od).Magnitude < 2.5 then
			p.LocalTransparencyModifier = 1
			table.insert(schowane, p)
		end
	end
	if #schowane > 0 then
		task.delay(czas + 1.2, function()
			for _, p in schowane do
				if p.Parent then
					p.LocalTransparencyModifier = 0
				end
			end
		end)
	end
	return lot(fx, { { r, CFrame.identity }, { g, CFrame.identity }, { o1, CFrame.new(0.95, 0.1, 0) * CFrame.Angles(0.4, 0.6, 0) },
		{ o2, CFrame.new(-0.9, -0.2, 0.2) * CFrame.Angles(-0.5, 0.3, 0.8) } }, od, do_, czas, opcje)
end

-- Cactus Sting (Skorpion): trzy kolce kaktusa (zielone z jasnym grotem) lecą wachlarzem; 6 części + smuga + emiter.
local function kolec(fx, od: Vector3, do_: Vector3, czas: number, opcje)
	local czesci = {}
	local glowny
	for i, przes in { CFrame.identity, CFrame.new(0.55, 0.25, 0.7), CFrame.new(-0.5, -0.2, 0.9) } do
		local s = if i == 1 then 1 else 0.75
		local k = fx:czesc({ Name = "Kolec", Size = Vector3.new(0.2, 0.2, 1.5) * s, Color = hex("#5FAF3A"), Material = Enum.Material.SmoothPlastic })
		local grot = fx:czesc({ Name = "KolecGrot", Size = Vector3.new(0.12, 0.12, 0.45) * s, Color = hex("#F4FFD0") })
		table.insert(czesci, { k, przes })
		table.insert(czesci, { grot, przes * CFrame.new(0, 0, -0.9 * s) })
		glowny = glowny or k
	end
	fx:trail(glowny, Vector3.new(0.2, 0, 0.6), Vector3.new(-0.2, 0, 0.6), hex("#8BEA4E"), 0.25, 0.8)
	fx:emiter(glowny, { Color = ColorSequence.new(hex("#8BEA4E"), hex("#3E8C2A")), Rate = 25, Lifetime = NumberRange.new(0.25, 0.45),
		Speed = NumberRange.new(0.3, 1.2), SpreadAngle = Vector2.new(30, 30), Acceleration = Vector3.new(0, -20, 0),
		Size = NumberSequence.new(0.22, 0.05), LightEmission = 0.6 })
	if opcje.luk == nil then
		opcje.luk = 0.5
	end
	return lot(fx, czesci, od, do_, czas, opcje)
end

------------------------------------------------------------------ wybuchy
local function wPiasek(fx, poz: Vector3, s: number)
	fx:kula(poz, hex("#F2D49B"), 1.0 * s, 4.6 * s, 0.45, Enum.Material.SmoothPlastic, 0.35)
	fx:iskry(poz, PIASEK, 14, 13, 1.1 * s, 40)
end

local function wSlonce(fx, poz: Vector3, s: number)
	fx:kula(poz, hex("#FFFFFF"), 0.8 * s, 3.6 * s, 0.22)
	fx:kula(poz, hex("#FFB52E"), 1.4 * s, 6.2 * s, 0.45, nil, 0.3)
	gwiazda(fx, poz, { hex("#FFE14A"), hex("#FFFFFF"), hex("#FFB52E") }, 8, 4.2 * s, 0.4, 0.22 * s)
	fx:iskry(poz, { hex("#FFD23F"), hex("#FFF3B0"), hex("#FF9A2E") }, 12, 14, 1.0 * s, 12)
end

-- Sand Quake: pod celem pęka ziemia (sześć pęknięć ze złotą szczeliną rośnie od celu), z ziemi wyskakują płyty
-- piaskowca i opadają, cztery gejzery piasku tryskają wokół; ok. 0,9 s, 25 części + iskry z puli
local function wTrzesienie(fx, poz: Vector3, s: number)
	s = math.max(s, 1.25) -- cel bywa mały (kot), a trzęsienie ma objąć plac pod nim
	wPiasek(fx, poz, s)
	local g = ziemia(fx, poz, s) + Vector3.new(0, 0.14, 0)
	local k = fx.folder and fx.folder.Parent
	if k then
		k:SetAttribute("OstatniaZiemiaPustyni", string.format("%.2f/%.2f", g.Y, poz.Y))
	end
	fx:kula(g + Vector3.new(0, 0.5, 0), hex("#E8C48A"), 2 * s, 9 * s, 0.6, Enum.Material.SmoothPlastic, 0.45)
	local peknania = {}
	local kat0 = los:NextNumber(0, 6.28)
	for i = 1, 6 do
		local kat = kat0 + (i - 1) / 6 * 6.283 + los:NextNumber(-0.25, 0.25)
		local kier = Vector3.new(math.cos(kat), 0, math.sin(kat))
		local ciemne = fx:czesc({ Name = "Pekniecie", Size = Vector3.new(0.85 * s, 0.22, 0.2), Color = hex("#6B4A2B"), Material = Enum.Material.SmoothPlastic })
		local zar = fx:czesc({ Name = "PekniecieZar", Size = Vector3.new(0.34 * s, 0.26, 0.2), Color = hex("#FFC94A") })
		peknania[i] = { a = ciemne, b = zar, kier = kier, dl = los:NextNumber(4.5, 7.5) * s }
	end
	local plyty = {}
	for i = 1, 5 do
		local kat = kat0 + (i - 0.5) / 5 * 6.283
		local r = los:NextNumber(2.4, 4.4) * s
		local w = los:NextNumber(1.4, 2.1) * s
		local p = fx:czesc({ Name = "Plyta", Size = Vector3.new(w, w * 1.4, w * 0.6), Color = hex(PIASKOWIEC[(i - 1) % 4 + 1]),
			Material = Enum.Material.Sandstone })
		plyty[i] = { p = p, poz = g + Vector3.new(math.cos(kat) * r, 0, math.sin(kat) * r), h = w * 1.4,
			obr = CFrame.Angles(los:NextNumber(-0.5, 0.5), kat, los:NextNumber(-0.4, 0.4)), opoz = los:NextNumber(0, 0.12) }
	end
	-- cztery gejzery piasku tryskają spod ziemi wokół celu (widać je zza Strażnika i z każdej kamery)
	local gejzery = {}
	for i = 1, 4 do
		local kat = kat0 + (i - 1) / 4 * 6.283 + 0.4
		local r = los:NextNumber(1.6, 3.2) * s
		local p = fx:czesc({ Name = "Gejzer", Shape = Enum.PartType.Cylinder, Size = Vector3.new(0.2, 1.2 * s, 1.2 * s),
			Color = PIASEK[(i - 1) % 4 + 1], Material = Enum.Material.SmoothPlastic, Transparency = 0.15 })
		local c = fx:czesc({ Name = "GejzerCzapa", Shape = Enum.PartType.Ball, Size = Vector3.one * 1.8 * s, Color = hex("#FFF1CF"),
			Material = Enum.Material.SmoothPlastic, Transparency = 0.2 })
		gejzery[i] = { p = p, c = c, poz = g + Vector3.new(math.cos(kat) * r, 0, math.sin(kat) * r), h = los:NextNumber(4.5, 6.5) * s, szer = 1.2 * s,
			opoz = 0.05 + i * 0.05 }
	end
	local wiek = 0
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			local u = wiek / 0.95
			if u >= 1 then
				return false
			end
			for _, p in peknania do
				local l = p.dl * (1 - (1 - math.min(u / 0.35, 1)) ^ 3)
				local cf = CFrame.lookAt(g + p.kier * l / 2, g + p.kier * l)
				p.a.Size = Vector3.new(p.a.Size.X, 0.22, math.max(0.1, l))
				p.a.CFrame = cf
				p.b.Size = Vector3.new(p.b.Size.X, 0.26, math.max(0.1, l * 0.92))
				p.b.CFrame = cf
				local zg = math.clamp((u - 0.55) / 0.45, 0, 1)
				p.a.Transparency = zg
				p.b.Transparency = math.max(0.1, zg)
			end
			for _, gz in gejzery do
				local uu = math.clamp((wiek - gz.opoz) / 0.7, 0, 1)
				local h = gz.h * (if uu < 0.35 then gladko(uu / 0.35) else 1 - 0.4 * gladko((uu - 0.35) / 0.65))
				local szer = gz.szer * (1 + 0.6 * uu)
				gz.p.Size = Vector3.new(math.max(0.2, h), szer, szer)
				gz.p.CFrame = CFrame.new(gz.poz + Vector3.new(0, h / 2, 0)) * CFrame.Angles(0, 0, rad(90))
				gz.c.CFrame = CFrame.new(gz.poz + Vector3.new(0, h, 0))
				gz.c.Size = Vector3.one * szer * 1.5
				local zn = if uu <= 0 then 1 else math.clamp((uu - 0.55) / 0.45, 0, 1)
				gz.p.Transparency = math.max(0.15, zn)
				gz.c.Transparency = math.max(0.2, zn)
			end
			for _, p in plyty do
				local uu = math.clamp((wiek - p.opoz) / 0.8, 0, 1)
				-- wyskok z ziemi (0–30%), chwila w górze, opadanie i znikanie w piasku
				local y = if uu < 0.3 then gladko(uu / 0.3) else 1 - gladko((uu - 0.45) / 0.55)
				p.p.CFrame = CFrame.new(p.poz + Vector3.new(0, -p.h * 0.6 + y * p.h * 0.95, 0)) * p.obr
				p.p.Transparency = if uu <= 0 then 1 else math.clamp((uu - 0.75) / 0.25, 0, 1)
			end
			return true
		end,
		zniszcz = function()
			for _, p in peknania do
				p.a:Destroy()
				p.b:Destroy()
			end
			for _, p in plyty do
				p.p:Destroy()
			end
			for _, gz in gejzery do
				gz.p:Destroy()
				gz.c:Destroy()
			end
		end,
	})
end

local function wGlaz(fx, poz: Vector3, s: number)
	fx:kula(poz, hex("#FFE3A8"), 0.8 * s, 3.4 * s, 0.25, nil, 0.25)
	wPiasek(fx, poz, s)
	odlamki(fx, poz, PIASKOWIEC, 7, 14 * s, 0.8 * s, Enum.Material.Sandstone, 0.85)
end

local function wSzklo(fx, poz: Vector3, s: number)
	fx:kula(poz, hex("#FFE14A"), 0.8 * s, 3.8 * s, 0.25)
	fx:kula(poz, hex("#FF7A1F"), 1.2 * s, 5.4 * s, 0.45, Enum.Material.Glass, 0.3)
	odlamki(fx, poz, { "#FFC48A", "#7FE8E0", "#FFF3B8", "#FF9A2E" }, 8, 13 * s, 0.55 * s, Enum.Material.Glass, 0.7)
	fx:iskry(poz, { hex("#FFB040"), hex("#FF5A14"), hex("#FFF3B0") }, 10, 12, 1.0 * s, 30)
end

local function wKolce(fx, poz: Vector3, s: number)
	local jad = fx.WYBUCHY_BAZA and fx.WYBUCHY_BAZA.jad
	if jad then
		jad(fx, poz, s)
	else
		fx:kula(poz, hex("#8BEA4E"), 0.6 * s, 3.2 * s, 0.35, nil, 0.3)
	end
	gwiazda(fx, poz, { hex("#5FAF3A"), hex("#F4FFD0"), hex("#8BEA4E") }, 7, 3.0 * s, 0.35, 0.16 * s)
end

-- aura Stone Skin: płyty piaskowca zlatują się na postać, złoty błysk
local function aPiaskowiec(fx, poz: Vector3, s: number)
	fx:kula(poz, hex("#FFD48A"), 1.0 * s, 4.6 * s, 0.4, nil, 0.35)
	local plyty = {}
	for i = 1, 6 do
		local kier = Vector3.new(math.cos(i * 1.047), los:NextNumber(-0.4, 0.6), math.sin(i * 1.047)).Unit
		local w = 0.8 * s
		local p = fx:czesc({ Name = "PlytaSkory", Size = Vector3.new(w, w * 1.2, w * 0.4), Color = hex(PLYTY_SKORY[(i - 1) % 4 + 1]),
			Material = Enum.Material.SmoothPlastic })
		plyty[i] = { p = p, kier = kier, obr = CFrame.Angles(los:NextNumber(0, 6), los:NextNumber(0, 6), 0) }
	end
	local wiek = 0
	fx:dodaj({
		krok = function(_, d)
			wiek += d
			local u = wiek / 0.55
			if u >= 1 then
				return false
			end
			local r = (4.5 - 3.3 * gladko(u / 0.7)) * s
			for _, p in plyty do
				p.p.CFrame = CFrame.lookAt(poz + p.kier * r, poz) * p.obr
				p.p.Transparency = math.clamp((u - 0.7) / 0.3, 0, 1)
			end
			return true
		end,
		zniszcz = function()
			for _, p in plyty do
				p.p:Destroy()
			end
		end,
	})
	fx:iskry(poz, { hex("#FFD23F"), hex("#F2D49B"), hex("#FFF3B0") }, 10, 8, 0.9 * s, 10)
end

-- aura Sand Wall: wir piasku wokół postaci (trzy warstwy drobin unoszą się spiralą) i jasny błysk
local function aWirPiasku(fx, poz: Vector3, s: number)
	fx:kula(poz, hex("#FFF1CF"), 1.0 * s, 5.2 * s, 0.4, Enum.Material.ForceField, 0.1)
	local ziarna = {}
	for i = 1, 12 do
		local p = fx:czesc({ Name = "Ziarno", Size = Vector3.one * los:NextNumber(0.3, 0.55) * s, Color = PIASEK[(i - 1) % 4 + 1],
			Material = Enum.Material.SmoothPlastic })
		ziarna[i] = { p = p, kat = i / 12 * 6.283, y = (i % 3) * 0.6 - 1.4 }
	end
	local wiek = 0
	fx:dodaj({
		krok = function(_, d)
			wiek += d
			local u = wiek / 0.7
			if u >= 1 then
				return false
			end
			for _, z in ziarna do
				local kat = z.kat + wiek * 9
				local r = (1.4 + 1.8 * u) * s
				z.p.CFrame = CFrame.new(poz + Vector3.new(math.cos(kat) * r, (z.y + u * 2.6) * s, math.sin(kat) * r))
				z.p.Transparency = math.clamp((u - 0.6) / 0.4, 0, 1)
			end
			return true
		end,
		zniszcz = function()
			for _, z in ziarna do
				z.p:Destroy()
			end
		end,
	})
end

-- aura Crystal Gaze: turkusowy błysk kryształu i promienie
local function aOkoKrysztalu(fx, poz: Vector3, s: number)
	fx:kula(poz, hex("#7FE8E0"), 0.8 * s, 4.0 * s, 0.35, nil, 0.3)
	gwiazda(fx, poz, { hex("#7FE8E0"), hex("#FFFFFF"), hex("#2FC7C0") }, 8, 4.0 * s, 0.45, 0.2 * s)
	fx:iskry(poz, { hex("#7FE8E0"), hex("#E0FFFC"), hex("#FFD23F") }, 10, 9, 0.9 * s, 6)
end

------------------------------------------------------------------ ozdoby statusów
local function ozdoba(fx, aktor)
	local o = { aktor = aktor, czesci = {}, zniszczona = false, wiek = 0, pulsy = 0 }
	o.nosnik = fx:czesc({ Name = "OzdobaNosnik", Size = Vector3.one * 0.3, Transparency = 1 })
	function o:pozycja(): CFrame
		local a = self.aktor
		return a:punkt("Piers") or (a:cfZiemi() * CFrame.new(0, a.wpis.wysokosc * 0.55, 0))
	end
	function o:zniszcz()
		if self.zniszczona then
			return
		end
		self.zniszczona = true
		for _, c in self.czesci do
			c:Destroy()
		end
		self.nosnik:Destroy()
	end
	function o:puls()
		self.pulsy = 0.35
	end
	return o
end

local function zarejestruj(fx, o)
	o.nosnik.CFrame = o:pozycja()
	table.insert(fx.ozdoby, o)
	return o
end

-- kamienna skóra: płyty piaskowca krążą wokół, złotawa powłoka
local function oPiaskowePlyty(fx, aktor)
	local o = ozdoba(fx, aktor)
	local h = aktor.wpis.wysokosc
	local r = math.max(aktor.wpis.szerokosc, aktor.wpis.glebokosc, h * 0.6) * 0.55 + 0.6
	local plyty = {}
	for i = 1, 6 do
		local s = los:NextNumber(0.55, 0.85) * math.clamp(h / 6, 0.8, 1.8)
		local p = fx:czesc({ Name = "PlytaPiaskowca", Size = Vector3.new(s * 1.3, s, s * 0.45), Color = hex(PLYTY_SKORY[(i - 1) % 4 + 1]),
			Material = Enum.Material.SmoothPlastic })
		table.insert(o.czesci, p)
		local zl = fx:czesc({ Name = "PlytaZloto", Size = Vector3.new(s * 1.34, s * 0.14, s * 0.5), Color = hex("#FFD23F") })
		table.insert(o.czesci, zl)
		plyty[i] = { p = p, zl = zl, kat = (i - 1) / 6 * 6.283, y = (i % 3 - 1) * h * 0.22 }
	end
	local powloka = fx:czesc({ Name = "PowlokaPiaskowca", Shape = Enum.PartType.Ball, Size = Vector3.one * r * 2, Color = hex("#FFD48A"),
		Material = Enum.Material.ForceField, Transparency = 0.25 })
	table.insert(o.czesci, powloka)
	function o:krok(d)
		self.wiek += d
		self.nosnik.CFrame = self:pozycja()
		local srodek = self.aktor:cfZiemi() * CFrame.new(0, h * 0.5, 0)
		powloka.CFrame = srodek
		local p = 0
		if self.pulsy > 0 then
			self.pulsy -= d
			p = self.pulsy
		end
		powloka.Size = Vector3.one * (r * 2 * (1 + p * 0.3))
		for _, k in plyty do
			local kat = k.kat + self.wiek * 1.3
			k.p.CFrame = srodek * CFrame.new(math.cos(kat) * r * 0.95, k.y + math.sin(self.wiek * 2 + k.kat) * 0.2, math.sin(kat) * r * 0.95)
				* CFrame.Angles(0, -kat, 0)
			k.zl.CFrame = k.p.CFrame * CFrame.new(0, k.p.Size.Y * 0.32, 0)
		end
	end
	return zarejestruj(fx, o)
end

-- bariera Sand Wall: piaskowa powłoka i wir ziaren wokół
local function oWirPiasku(fx, aktor)
	local o = ozdoba(fx, aktor)
	local h = aktor.wpis.wysokosc
	local r = math.max(aktor.wpis.szerokosc, aktor.wpis.glebokosc, h) * 0.58 + 0.5
	local b = fx:czesc({ Name = "PiaskowaPowloka", Shape = Enum.PartType.Ball, Size = Vector3.one * r * 2, Color = hex("#F2C98A"),
		Material = Enum.Material.ForceField, Transparency = 0 })
	table.insert(o.czesci, b)
	local ziarna = {}
	for i = 1, 6 do
		local p = fx:czesc({ Name = "ZiarnoWiru", Size = Vector3.one * 0.4 * math.clamp(h / 6, 0.8, 1.6), Color = PIASEK[(i - 1) % 4 + 1],
			Material = Enum.Material.SmoothPlastic })
		table.insert(o.czesci, p)
		ziarna[i] = { p = p, kat = i / 6 * 6.283, y = (i / 6) * h * 0.8 - h * 0.35 }
	end
	function o:krok(d)
		self.wiek += d
		self.nosnik.CFrame = self:pozycja()
		local p = 0
		if self.pulsy > 0 then
			self.pulsy -= d
			p = self.pulsy
		end
		local srodek = self.aktor:cfZiemi() * CFrame.new(0, h * 0.5, 0)
		b.Size = Vector3.one * r * 2 * (1 + 0.03 * math.sin(self.wiek * 4) + p * 0.35)
		b.CFrame = srodek
		for _, z in ziarna do
			local kat = z.kat + self.wiek * 3.2
			local y = ((z.y + self.wiek * h * 0.3 + h * 0.35) % (h * 0.8)) - h * 0.35
			z.p.CFrame = srodek * CFrame.new(math.cos(kat) * r * 1.02, y, math.sin(kat) * r * 1.02)
		end
	end
	return zarejestruj(fx, o)
end

-- skupienie Crystal Gaze: turkusowy krąg u stóp i iskry kryształu przy głowie
local function oOczyKrysztalu(fx, aktor)
	local o = ozdoba(fx, aktor)
	local r = math.max(aktor.wpis.szerokosc, aktor.wpis.glebokosc) * 0.5 + 0.6
	local krag = fx:czesc({ Name = "KragKrysztalu", Shape = Enum.PartType.Cylinder, Size = Vector3.new(0.12, r * 2, r * 2), Color = hex("#7FE8E0"),
		Transparency = 0.25 })
	local wew = fx:czesc({ Name = "KragKrysztaluW", Shape = Enum.PartType.Cylinder, Size = Vector3.new(0.14, r * 1.6, r * 1.6), Color = hex("#C98A4E"),
		Material = Enum.Material.SmoothPlastic, Transparency = 0.3 })
	table.insert(o.czesci, krag)
	table.insert(o.czesci, wew)
	local e = fx:emiter(o.nosnik, { Color = ColorSequence.new(hex("#7FE8E0"), hex("#FFFFFF")), Rate = 12, Lifetime = NumberRange.new(0.6, 1.0),
		Speed = NumberRange.new(1, 2.5), SpreadAngle = Vector2.new(180, 180), Size = NumberSequence.new(0.32, 0), LightEmission = 1 })
	function o:krok(d)
		self.wiek += d
		local a = self.aktor
		local oczy = a:punkt("Pocisk")
		self.nosnik.CFrame = if oczy then oczy else self:pozycja()
		local stopy = a:cfZiemi() * CFrame.new(0, 0.12, 0) * CFrame.Angles(0, self.wiek, rad(90))
		krag.CFrame = stopy
		wew.CFrame = stopy * CFrame.new(0.01, 0, 0)
		krag.Transparency = 0.2 + 0.25 * (0.5 + 0.5 * math.sin(self.wiek * 5))
		if self.pulsy > 0 then
			self.pulsy -= d
			e.Rate = 40
		else
			e.Rate = 12
		end
	end
	return zarejestruj(fx, o)
end

------------------------------------------------------------------ rejestracja
M.POCISKI = { promien_slonca = promienSlonca, szklo = szklo, kolec = kolec }
M.WYBUCHY = { slonce = wSlonce, trzesienie = wTrzesienie, piasek = wPiasek, glaz = wGlaz, szklo = wSzklo, kolce = wKolce,
	piaskowiec = aPiaskowiec, wir_piasku = aWirPiasku, oko_krysztalu = aOkoKrysztalu }
M.WYGLADY = { piaskowe_plyty = oPiaskowePlyty, wir_piasku = oWirPiasku, oczy_krysztalu = oOczyKrysztalu }

-- dziennik do prób: atrybut OstatnieEfektyPustyni kontenera walki = „nazwa@czas gry;…” (workspace.DistributedGameTime),
-- żeby narzędzie nagrania wyjęło klatki w chwili efektu
local function zDziennikiem(nazwa: string, f)
	return function(fx, ...)
		local k = fx.folder and fx.folder.Parent
		if k then
			local stary = k:GetAttribute("OstatnieEfektyPustyni") or ""
			if #stary < 3000 then
				k:SetAttribute("OstatnieEfektyPustyni", stary .. string.format("%s@%.2f;", nazwa, workspace.DistributedGameTime))
			end
		end
		return f(fx, ...)
	end
end

function M.zarejestruj(Efekty)
	local baza = {}
	for k, f in Efekty.WYBUCHY do
		baza[k] = f
	end
	Efekty.WYBUCHY_BAZA = baza -- dostęp do wybuchów bazy (jad) z naszych funkcji przez fx.WYBUCHY_BAZA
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
