--[[
	EfektyPustyni — własny wygląd umiejętności potworów Pustyni (Sunpan Dunes) w walce v2. Tylko w Studio (próbne walki,
	swiat/pustynia_potwory/do_gry/walka.py); dopisuje nazwy do rejestrów Efekty3D U TEGO KLIENTA, wspólne pliki walk
	bez zmian. Klocki, materiały wbudowane i domyślne cząsteczki, bez uploadów i bez świateł (PointLight). Wszystko
	powstaje w folderze sceny i znika z fx:wyczysc().

	Pociski: promien_slonca (Sun Beam Strażnika: zarys słońca jak u Little Sphinx i promień, bez kuli), szklo (Molten Glass Sandwhirla), kolec (Cactus Sting Skorpiona).
	Wybuchy: slonce (zarys słońca rozchodzi się z celu), trzesienie (Sand Quake: pęknięcia i ostre kolce piaskowca),
	         piasek, krater (Stone Pounce), glaz (Rolling Boulder), szklo (z kałużą), kolce (igły wbite w cel); aury (błysk umiejętności na siebie): piaskowiec (Stone Skin), wir_piasku (Sand Wall),
	         oko_krysztalu (Crystal Gaze: turkusowe kryształy wyrastają wokół łap). Bez kolczastych gwiazdek (Paweł 15.12).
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

-- wyrastanie z przestrzeleniem (sprężyście) i gaśnięcie
local function sprezyscie(x: number): number
	x = math.clamp(x, 0, 1)
	local c1 = 1.70158
	return 1 + (c1 + 1) * (x - 1) ^ 3 + c1 * (x - 1) ^ 2
end

local function kamera(): Vector3?
	local k = workspace.CurrentCamera
	return k and k.CFrame.Position
end

--[[ Kolec z klinów: dwa daszki na krzyż (cztery WedgePart, wysoki bok klina do środka), podstawa w (0,0,0), szpic
	w (0,h,0). Jasna para i ciemna para dają cieniowanie bez świateł. Zwraca { {część, przesunięcie} }. ]]
local function kolec3d(fx, w: number, h: number, jasny: Color3, ciemny: Color3, mat: Enum.Material)
	local t = w * 0.5
	local czesci = {}
	for para = 0, 1 do
		local obr = CFrame.Angles(0, para * math.pi / 2, 0)
		for strona = 0, 1 do
			local p = fx:czesc({ Klasa = "WedgePart", Name = "Kolec", Size = Vector3.new(t, h, w / 2), Color = if para == 0 then jasny else ciemny,
				Material = mat })
			local przes = obr * CFrame.new(0, h / 2, if strona == 0 then -w / 4 else w / 4) * CFrame.Angles(0, strona * math.pi, 0)
			table.insert(czesci, { p, przes })
		end
	end
	return czesci
end

--[[ Kolce wyrastające z ziemi wokół punktu g: wyskakują sprężyście falą od środka (opóźnienie rośnie z promieniem),
	chwilę stoją, potem chowają się w ziemię i gasną. lista = { { r, kat, h, w, przechyl, opoz } }. ]]
local function kolceZiemi(fx, g: Vector3, lista, kolory: { Color3 }, mat: Enum.Material, trwa: number)
	local kolce = {}
	for i, k in lista do
		local jasny, ciemny = kolory[(i - 1) % #kolory + 1], kolory[i % #kolory + 1]
		local d = Vector3.new(math.cos(k.kat), 0, math.sin(k.kat))
		local podstawa = CFrame.lookAt(g + d * k.r, g + d * (k.r + 1)) * CFrame.Angles(-k.przechyl, 0, 0)
		kolce[i] = { czesci = kolec3d(fx, k.w, k.h, ciemny:Lerp(jasny, 0.35), ciemny, mat), cf = podstawa, h = k.h, opoz = k.opoz }
	end
	local wiek = 0
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			if wiek >= trwa then
				return false
			end
			for _, k in kolce do
				local t = wiek - k.opoz
				local wys, przezr
				if t <= 0 then
					wys, przezr = 0, 1
				elseif t < 0.22 then
					wys, przezr = sprezyscie(t / 0.22), 0
				else
					local z = math.clamp((wiek - (trwa - 0.35)) / 0.35, 0, 1)
					wys, przezr = 1 - 0.55 * gladko(z), z ^ 3
				end
				local cf = k.cf * CFrame.new(0, -k.h * (1 - 0.92 * wys), 0)
				for _, c in k.czesci do
					c[1].CFrame = cf * c[2]
					c[1].Transparency = przezr
				end
			end
			return true
		end,
		zniszcz = function()
			for _, k in kolce do
				for _, c in k.czesci do
					c[1]:Destroy()
				end
			end
		end,
	})
end

--[[ Zarys słońca jak za głową Little Sphinx (pet Pustyni): pusty złoty pierścień z odcinków i prostokątne promyki na
	zewnątrz (długie na przemian z krótkimi). ustaw(cf, r, przezr): cf = środek, oś Z w stronę kamery. ]]
local function zarysSlonca(fx, kolor: Color3, kolorPromykow: Color3)
	local o = { odcinki = {}, promyki = {} }
	local N, P = 16, 12
	for i = 1, N do
		o.odcinki[i] = fx:czesc({ Name = "SlonceObrecz", Size = Vector3.new(0.3, 0.3, 0.3), Color = kolor })
	end
	for i = 1, P do
		o.promyki[i] = fx:czesc({ Name = "SloncePromyk", Size = Vector3.new(0.3, 0.3, 0.3), Color = kolorPromykow })
	end
	function o.ustaw(cf: CFrame, r: number, przezr: number, obrot: number)
		local gr = math.max(0.12, r * 0.16)
		local dlOdc = 2 * math.pi * r / N * 1.08
		for i, p in o.odcinki do
			local a = (i - 1) / N * 2 * math.pi + obrot
			p.Size = Vector3.new(dlOdc, gr, gr)
			p.CFrame = cf * CFrame.Angles(0, 0, a) * CFrame.new(0, r, 0)
			p.Transparency = przezr
		end
		for i, p in o.promyki do
			local a = (i - 1) / P * 2 * math.pi + obrot
			local dl = r * (if i % 2 == 0 then 0.42 else 0.68)
			p.Size = Vector3.new(gr * 0.95, dl, gr * 0.8)
			p.CFrame = cf * CFrame.Angles(0, 0, a) * CFrame.new(0, r + gr * 1.6 + dl / 2, 0)
			p.Transparency = przezr
		end
	end
	function o.zniszcz()
		for _, p in o.odcinki do
			p:Destroy()
		end
		for _, p in o.promyki do
			p:Destroy()
		end
	end
	return o
end

-- cf zwrócony do kamery (zarys słońca, obręcze błysku); bez kamery — w stronę „do”
local function doKamery(poz: Vector3, zapas: Vector3?): CFrame
	local k = kamera()
	local cel = k or zapas or (poz + Vector3.zAxis)
	if (cel - poz).Magnitude < 0.01 then
		cel = poz + Vector3.zAxis
	end
	return CFrame.lookAt(poz, cel)
end

-- pęknięcia ziemi ze świecącą szczeliną rosnące od punktu g
local function pekniecia(fx, g: Vector3, s: number, zar: Color3, ile: number, dlugosc: number, trwa: number)
	local lista = {}
	local kat0 = los:NextNumber(0, 6.28)
	for i = 1, ile do
		local kat = kat0 + (i - 1) / ile * 6.283 + los:NextNumber(-0.25, 0.25)
		local kier = Vector3.new(math.cos(kat), 0, math.sin(kat))
		local a = fx:czesc({ Name = "Pekniecie", Size = Vector3.new(0.85 * s, 0.22, 0.2), Color = hex("#6B4A2B"), Material = Enum.Material.SmoothPlastic })
		local b = fx:czesc({ Name = "PekniecieZar", Size = Vector3.new(0.34 * s, 0.26, 0.2), Color = zar })
		lista[i] = { a = a, b = b, kier = kier, dl = dlugosc * los:NextNumber(0.75, 1.25) * s }
	end
	local wiek = 0
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			local u = wiek / trwa
			if u >= 1 then
				return false
			end
			for _, p in lista do
				local l = p.dl * (1 - (1 - math.min(u / 0.3, 1)) ^ 4)
				local cf = CFrame.lookAt(g + p.kier * l / 2, g + p.kier * l)
				p.a.Size = Vector3.new(p.a.Size.X, 0.22, math.max(0.1, l))
				p.a.CFrame = cf
				p.b.Size = Vector3.new(p.b.Size.X, 0.26, math.max(0.1, l * 0.92))
				p.b.CFrame = cf
				local zg = math.clamp((u - 0.6) / 0.4, 0, 1) ^ 3
				p.a.Transparency = zg
				p.b.Transparency = math.max(0.1, zg)
			end
			return true
		end,
		zniszcz = function()
			for _, p in lista do
				p.a:Destroy()
				p.b:Destroy()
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
-- Sun Beam (Strażnik Klepsydry): nad koroną wyrasta zarys słońca jak u Little Sphinx — pusty złoty pierścień z promykami,
-- obrócony do kamery i powoli kręcący się — a z jego środka promień dosięga celu w czasie lotu i chwilę trzyma, pulsując.
-- Bez kuli. 28 części zarysu + 3 promienia + 1 emiter.
local function promienSlonca(fx, od: Vector3, do_: Vector3, czas: number, opcje)
	local cel = if opcje.chybiony then do_ + (do_ - od).Unit * 8 else do_
	local zarys = zarysSlonca(fx, hex("#FFD23D"), hex("#FFB21E"))
	local rdzen = fx:czesc({ Name = "PromienRdzen", Shape = Enum.PartType.Cylinder, Size = Vector3.new(0.1, 0.35, 0.35), Color = hex("#FFFBE0") })
	local blask = fx:czesc({ Name = "PromienBlask", Shape = Enum.PartType.Cylinder, Size = Vector3.new(0.1, 1.1, 1.1), Color = hex("#FFD23F"), Transparency = 0.35 })
	local otoczka = fx:czesc({ Name = "PromienOtoczka", Shape = Enum.PartType.Cylinder, Size = Vector3.new(0.1, 1.9, 1.9), Color = hex("#FF9A2E"),
		Material = Enum.Material.ForceField, Transparency = 0.2 })
	local grot = fx:czesc({ Name = "PromienGrot", Size = Vector3.one * 0.2, Transparency = 1 })
	local iskry = fx:emiter(grot, { Color = ColorSequence.new(hex("#FFE14A"), hex("#FFB21E")), Rate = 60, Lifetime = NumberRange.new(0.25, 0.5),
		Speed = NumberRange.new(4, 9), SpreadAngle = Vector2.new(70, 70), Size = NumberSequence.new(0.35, 0), LightEmission = 0.3 })
	local wiek = 0
	local trzyma = 0.55
	local wyslany = false
	local czesci = { rdzen, blask, otoczka }
	local R = 1.7
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			local u = math.min(wiek / math.max(czas, 0.01), 1)
			local ugas = math.clamp((wiek - czas) / trzyma, 0, 1)
			-- zarys słońca: wyrasta sprężyście w pierwszej ćwierci lotu, potem oddycha i kręci się
			local r = R * sprezyscie(u / 0.3) * (1 + 0.05 * math.sin(wiek * 6))
			zarys.ustaw(doKamery(od, cel), math.max(0.05, r), ugas ^ 2, wiek * 0.9)
			-- promień z środka zarysu od 25% lotu do końca
			local w = gladko((u - 0.25) / 0.75)
			local tip = od:Lerp(cel, w)
			local dl = (tip - od).Magnitude
			local puls = 1 + 0.18 * math.sin(wiek * 40)
			if dl > 0.05 then
				local cf = CFrame.lookAt((od + tip) / 2, tip) * CFrame.Angles(0, rad(90), 0)
				rdzen.Size = Vector3.new(dl, 0.5 * puls, 0.5 * puls)
				blask.Size = Vector3.new(dl, 1.5 * puls, 1.5 * puls)
				otoczka.Size = Vector3.new(dl, 2.6 * puls, 2.6 * puls)
				rdzen.CFrame, blask.CFrame, otoczka.CFrame = cf, cf, cf
				rdzen.Transparency, blask.Transparency, otoczka.Transparency = 0, 0.35, 0.2
			else
				rdzen.Transparency, blask.Transparency, otoczka.Transparency = 1, 1, 1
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
				iskry.Enabled = false
			end
			return ugas < 1
		end,
		zniszcz = function()
			zarys.zniszcz()
			for _, p in czesci do
				p:Destroy()
			end
			grot:Destroy()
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

-- trafienie Sun Beam: krótki błysk, zarys słońca rozchodzi się z celu i gaśnie, złote iskry (bez gwiazdki)
local function wSlonce(fx, poz: Vector3, s: number)
	fx:kula(poz, hex("#FFF6C8"), 0.8 * s, 3.0 * s, 0.2, nil, 0.3)
	fx:kula(poz, hex("#FFB52E"), 1.2 * s, 5.0 * s, 0.4, Enum.Material.ForceField, 0.2)
	local zarys = zarysSlonca(fx, hex("#FFD23D"), hex("#FFB21E"))
	local cf = doKamery(poz)
	local wiek = 0
	fx:dodaj({
		krok = function(_, d)
			wiek += d
			local u = wiek / 0.6
			if u >= 1 then
				return false
			end
			zarys.ustaw(cf, (0.8 + 2.6 * (1 - (1 - u) ^ 4)) * s, u ^ 3, wiek * 1.5)
			return true
		end,
		zniszcz = function()
			zarys.zniszcz()
		end,
	})
	fx:iskry(poz, { hex("#FFD23F"), hex("#FFF3B0"), hex("#FF9A2E") }, 12, 14, 1.0 * s, 12)
end

--[[ Sand Quake: pod celem pęka ziemia złotymi szczelinami, a z niej falą od środka wystrzeliwują ostre kolce piaskowca
	(wewnętrzny krąg niższy, zewnętrzny wyższy i odchylony na zewnątrz), piasek bije w górę; ok. 1,1 s. ]]
local function wTrzesienie(fx, poz: Vector3, s: number)
	s = math.max(s, 1.25) -- cel bywa mały (kot), a trzęsienie ma objąć plac pod nim
	wPiasek(fx, poz, s)
	local g = ziemia(fx, poz, s) + Vector3.new(0, 0.14, 0)
	local k = fx.folder and fx.folder.Parent
	if k then
		k:SetAttribute("OstatniaZiemiaPustyni", string.format("%.2f/%.2f", g.Y, poz.Y))
	end
	fx:kula(g + Vector3.new(0, 0.5, 0), hex("#E8C48A"), 2 * s, 9 * s, 0.6, Enum.Material.SmoothPlastic, 0.45)
	pekniecia(fx, g, s, hex("#FFC94A"), 6, 6, 1.0)
	local lista = {}
	local kat0 = los:NextNumber(0, 6.28)
	for i = 1, 6 do -- wewnętrzny krąg
		table.insert(lista, { r = los:NextNumber(1.3, 1.9) * s, kat = kat0 + i / 6 * 6.283, h = los:NextNumber(2.2, 3.0) * s,
			w = los:NextNumber(1.2, 1.5) * s, przechyl = rad(los:NextNumber(14, 24)), opoz = 0.0 })
	end
	for i = 1, 8 do -- zewnętrzny krąg, wyższe
		table.insert(lista, { r = los:NextNumber(2.7, 3.6) * s, kat = kat0 + (i + 0.5) / 8 * 6.283, h = los:NextNumber(3.6, 5.2) * s,
			w = los:NextNumber(1.6, 2.1) * s, przechyl = rad(los:NextNumber(24, 36)), opoz = 0.09 })
	end
	kolceZiemi(fx, g, lista, { hex("#F2CF94"), hex("#C98A4E"), hex("#E8B878"), hex("#A86A38") }, Enum.Material.SmoothPlastic, 1.1)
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
	fx:kaluza(ziemia(fx, poz, s) + Vector3.new(0, 0.08, 0), 1.6 * s, hex("#FF8A2E"), 1.4) -- kałuża stopionego szkła pod celem
	fx:iskry(poz, { hex("#FFB040"), hex("#FF5A14"), hex("#FFF3B0") }, 10, 12, 1.0 * s, 30)
end

-- Stone Pounce (Sfinks): lądowanie wybija krater — turkusowe pęknięcia od celu, piasek i pierścień kurzu
local function wKrater(fx, poz: Vector3, s: number)
	wPiasek(fx, poz, s)
	local g = ziemia(fx, poz, s) + Vector3.new(0, 0.14, 0)
	pekniecia(fx, g, math.max(s, 1.1), hex("#7FE8E0"), 5, 4.5, 0.9)
	fx:fala(g, hex("#E8C48A"), 5 * s)
end

-- Cactus Sting: kolce kaktusa wbijają się w cel (sterczą na zewnątrz i gasną), zielony jad
local function wKolce(fx, poz: Vector3, s: number)
	local jad = fx.WYBUCHY_BAZA and fx.WYBUCHY_BAZA.jad
	if jad then
		jad(fx, poz, s)
	else
		fx:kula(poz, hex("#8BEA4E"), 0.6 * s, 3.2 * s, 0.35, nil, 0.3)
	end
	local igly = {}
	for i = 1, 6 do
		local kier = Vector3.new(los:NextNumber(-1, 1), los:NextNumber(-0.3, 0.9), los:NextNumber(-1, 1))
		kier = if kier.Magnitude < 0.1 then Vector3.yAxis else kier.Unit
		local cf = CFrame.lookAt(poz + kier * 0.5 * s, poz + kier * 2 * s)
		local a = fx:czesc({ Name = "Igla", Size = Vector3.new(0.16, 0.16, 1.1) * s, Color = hex("#5FAF3A"), Material = Enum.Material.SmoothPlastic })
		local b = fx:czesc({ Name = "IglaGrot", Size = Vector3.new(0.1, 0.1, 0.35) * s, Color = hex("#F4FFD0") })
		igly[i] = { a = a, b = b, cf = cf, opoz = (i - 1) * 0.03 }
	end
	local wiek = 0
	fx:dodaj({
		krok = function(_, d)
			wiek += d
			local u = wiek / 0.8
			if u >= 1 then
				return false
			end
			for _, ig in igly do
				local w = sprezyscie((wiek - ig.opoz) / 0.15)
				local cf = ig.cf * CFrame.new(0, 0, -0.55 * s * w)
				ig.a.CFrame = cf
				ig.b.CFrame = cf * CFrame.new(0, 0, -0.65 * s)
				local z = math.clamp((u - 0.6) / 0.4, 0, 1) ^ 3
				ig.a.Transparency = if wiek < ig.opoz then 1 else z
				ig.b.Transparency = if wiek < ig.opoz then 1 else z
			end
			return true
		end,
		zniszcz = function()
			for _, ig in igly do
				ig.a:Destroy()
				ig.b:Destroy()
			end
		end,
	})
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

-- aura Crystal Gaze: turkusowy błysk, a wokół łap Sfinksa wyrastają turkusowe kryształy i gasną
local function aOkoKrysztalu(fx, poz: Vector3, s: number)
	fx:kula(poz, hex("#7FE8E0"), 0.8 * s, 4.0 * s, 0.35, nil, 0.3)
	fx:kula(poz, hex("#2FC7C0"), 1.2 * s, 5.4 * s, 0.5, Enum.Material.ForceField, 0.2)
	local g = ziemia(fx, poz, s) + Vector3.new(0, 0.1, 0)
	local lista = {}
	local kat0 = los:NextNumber(0, 6.28)
	for i = 1, 7 do
		table.insert(lista, { r = los:NextNumber(2.6, 3.4) * s, kat = kat0 + i / 7 * 6.283, h = los:NextNumber(1.6, 2.8) * s,
			w = los:NextNumber(0.7, 0.95) * s, przechyl = rad(los:NextNumber(10, 28)), opoz = (i % 3) * 0.05 })
	end
	kolceZiemi(fx, g, lista, { hex("#7FE8E0"), hex("#2FA8B8"), hex("#B8FFF6"), hex("#2FC7C0") }, Enum.Material.SmoothPlastic, 1.3)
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
M.WYBUCHY = { slonce = wSlonce, trzesienie = wTrzesienie, piasek = wPiasek, glaz = wGlaz, szklo = wSzklo, kolce = wKolce, krater = wKrater,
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
