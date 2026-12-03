--[[
	CieciwaLuku — cięciwa łuku i gumka procy w walce: naciąga się za wolną łapą kota (łuk: prawa, proca: lewa), na
	cięciwie leży strzała, w kieszonce procy kamyk; po puszczeniu cięciwa (gumka) wraca z drgnięciem, a ramiona łuku
	lekko się uginają (3.12.2026, propozycja — Karol po filmie postawy łucznika:
	„broń nie ma fizyki… cięciwa się nie napręża… kot trzyma łuk w jednej ręce, a nie w dwóch”).

	Łuk nie ma cięciwy w siatce. Uchwyt łuku (Handle z ReplicatedStorage/BronieKlas, kładzie go bronie_klas_roblox.py)
	niesie zaczepy Cieciwa_Gora, Cieciwa_Dol (końce łęczyska), Cieciwa_Srodek (cięciwa w spoczynku na wysokości chwytu),
	ruchomy Cieciwa_Naciag (w spoczynku = Srodek) i dwa Beam: Cieciwa_Gorna (Gora → Naciag), Cieciwa_Dolna
	(Naciag → Dol). Klon uchwytu w przymierzalni i świecie ma więc prostą cięciwę bez żadnego kodu; ten moduł tylko
	w walce przesuwa Naciag (i końce łęczyska) co klatkę obrazu (RunService.PreRender — po przeliczeniu stawów, więc
	łapa jest już w pozie tej klatki).

	Według klipu łuku aktora (tory odtwarzacza Klipy: nazwa, czas, waga) i klatek KLATKI (te same liczby co
	swiat/test_walki2/cieciwa.py; klipy: swiat/postacie/kot_zwiadowca.py):
	  • RAMPA klatek przed sięgnięciem cięciwa przychodzi do łapy (łapki kota sięgają 0,62 studa — łapa nie dochodzi
	    do cięciwy, więc to cięciwa idzie do łapy),
	  • od sięgnięcia do puszczenia Naciag = punkt chwytu prawej łapy (RightGripAttachment): cięciwa jest V-ką do łapy,
	    na niej strzała (od łapy przez punkt PociskLuk łuku — ta sama, która za chwilę poleci z Efekty3D),
	  • od puszczenia: Naciag = Srodek + przesunięcie · e^(−TLUMIENIE·t) · cos(OMEGA·t) (t = czas klipu od puszczenia —
	    zwalnia razem ze sceną; przeskok przed spoczynek najwyżej PRZESKOK_MAX), strzała znika (w tej chwili odtwarzacz
	    wypuszcza pocisk z punktu PociskLuk),
	  • ramiona łuku uginają się: siatka uchwytu (MeshPart.Size) ściska się wzdłuż ramion o SCISK i pogłębia ku
	    cięciwie o GLEBIA przy pełnym naciągu, a zaczepy cięciwy skalują się z nią (końce cięciwy zostają na końcach
	    łęczyska).
	Waga toru miesza stan z innymi klipami (przejście do trafienia albo uniku w czasie naciągu oddaje cięciwę).
	Gdy aktor jest schowany (LocalTransparencyModifier uchwytu), cięciwa i strzała też.

	API:
		CieciwaLuku.podepnij(aktor) → obiekt | nil   aktor z Aktorzy.nowy (model, klipy, punkt); nil = w łapach nie ma
		                                             łuku z zaczepami cięciwy (inna broń albo stary model łuku)
		obiekt:odepnij()                             zaczepy wracają do spoczynku, strzała znika
		CieciwaLuku.stan(klip, klatka) → waga, tPo   0 = spoczynek, 1 = w łapie; tPo = s od puszczenia albo nil
		CieciwaLuku.liczba() → ile cięciw jest podpiętych (testy)
	Atrybuty modelu aktora (próby w Play): CieciwaNaciagMax (największe odejście naciągu od środka, studa),
	CieciwaOdLapy (odległość naciągu od łapy przy pełnym naciągu), CieciwaStrzaly (ile razy założono strzałę).
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local RunService = game:GetService("RunService")

local C = {}
C.FPS = 30
-- klatki klipów Kota-Zwiadowcy: sięgnięcie, naciąg, puszczenie (= CHWILE aktora); łuk i proca (strzal = Zatruta
-- strzała z procy, kot_zwiadowca.strzal)
C.KLATKI = {
	atak_luk = { siega = 8, naciag = 12, puszcza = 18 },
	strzal_luk = { siega = 11, naciag = 17, puszcza = 27 },
	atak_proca = { siega = 7, naciag = 11, puszcza = 16 },
	strzal = { siega = 10, naciag = 16, puszcza = 27 },
}
-- rodzaje: przedrostek zaczepów i Beam w uchwycie, łapa, która naciąga (kość, zaczep chwytu kota), klipy
-- (proca w prawej łapie — naciąga lewa; zaczepy procy: Guma_Gora = koniec lewego ramienia widełek, Guma_Dol =
-- prawego, Guma_Srodek = kieszonka w spoczynku; kieszonka Guma_Kieszonka i kamyk Guma_Kamyk to części uchwytu
-- ze spawem RuchEfektu)
C.RODZAJE = {
	{ nazwa = "luk", prefiks = "Cieciwa", kosc = "RightHand", zaczep = "RightGripAttachment",
		klipy = { atak_luk = true, strzal_luk = true }, strzala = true, ugiecie = true },
	{ nazwa = "proca", prefiks = "Guma", kosc = "LeftHand", zaczep = "LeftGripAttachment",
		klipy = { atak_proca = true, strzal = true }, kieszonka = true },
}
C.RAMPA = 3 -- klatek
C.TLUMIENIE = 25 -- 1/s (przeskok ok. −19% po 2 klatkach)
C.OMEGA = 47 -- rad/s (półokres ok. 2 klatki)
C.PRZESKOK = 0.4 -- przeskok przed spoczynek (ku majdanowi) słabszy: cięciwa nie wchodzi w pięść na łuku
C.PRZESKOK_MAX = 0.03 -- studa: i najwyżej tyle przed spoczynek (runda 2: przy długim naciągu było do 0,15 — w pięść)
C.SCISK = 0.05 -- ugięcie przy pełnym naciągu: ułamek wysokości łuku (końce bliżej siebie)
C.GLEBIA = 0.15 -- i ułamek głębokości (końce ku cięciwie)
-- strzała na cięciwie: jak Efekty3D Pocisk.strzala_zwykla (zwykły atak) i Pocisk.strzala (Zatruta strzała)
C.STRZALY = {
	atak_luk = { drzewce = "#C99A62", grot = "#B8C2CC", lotki = "#F4F1E8", grotMetal = true },
	strzal_luk = { drzewce = "#E0B07A", grot = "#8BEA4E", lotki = "#E8364F", grotMetal = false },
}
C.DLUGOSC_STRZALY = 1.6 -- drzewce (ta sama strzała co w locie: Efekty3D Pocisk.strzala_zwykla / strzala)

local function gladko(x: number): number
	x = math.clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end

function C.stan(klip: string, f: number): (number, number?)
	local k = C.KLATKI[klip]
	if not k then
		return 0, nil
	end
	if f >= k.puszcza then
		return 0, (f - k.puszcza) / C.FPS
	end
	if f >= k.siega then
		return 1, nil
	end
	return gladko((f - (k.siega - C.RAMPA)) / C.RAMPA), nil
end

local function drganie(t: number): number
	local v = math.exp(-C.TLUMIENIE * t) * math.cos(C.OMEGA * t)
	return if v < 0 then v * C.PRZESKOK else v
end

local aktywne: { [any]: boolean } = {}
local polaczenie: RBXScriptConnection? = nil
local Obiekt = {}
Obiekt.__index = Obiekt

local function czesc(nazwa: string, klasa: string?, rozmiar: Vector3, kolor: string, metal: boolean?): BasePart
	local p = Instance.new(klasa or "Part") :: BasePart
	p.Name = nazwa
	p.Size = rozmiar
	p.Color = Color3.fromHex(kolor)
	p.Material = if metal then Enum.Material.Metal else Enum.Material.SmoothPlastic
	p.Anchored = true
	p.CanCollide, p.CanTouch, p.CanQuery, p.Massless, p.CastShadow = false, false, false, true, false
	p.Transparency = 1
	return p
end

-- strzała na cięciwie: części i ich położenie względem środka drzewca (przód = −Z, jak w Efekty3D)
local function nowaStrzala(rodzic: Instance, w: any)
	local f = Instance.new("Folder")
	f.Name = "StrzalaNaCieciwie"
	local czesci = {
		{ czesc("StrzalaNaCieciwie", nil, Vector3.new(0.1, 0.1, C.DLUGOSC_STRZALY), w.drzewce), CFrame.identity },
		{ czesc("StrzalaNaCieciwieGrot", "WedgePart", Vector3.new(0.06, 0.24, 0.32), w.grot, w.grotMetal), CFrame.new(0, 0.12, -0.93) },
		{ czesc("StrzalaNaCieciwieGrot", "WedgePart", Vector3.new(0.06, 0.24, 0.32), w.grot, w.grotMetal),
			CFrame.new(0, -0.12, -0.93) * CFrame.Angles(0, 0, math.pi) },
		{ czesc("StrzalaNaCieciwieLotka", nil, Vector3.new(0.3, 0.03, 0.32), w.lotki), CFrame.new(0, 0, 0.62) },
		{ czesc("StrzalaNaCieciwieLotka", nil, Vector3.new(0.03, 0.3, 0.32), w.lotki), CFrame.new(0, 0, 0.62) },
	}
	for _, c in czesci do
		c[1].Parent = f
	end
	f.Parent = rodzic
	return { folder = f, czesci = czesci, widac = false }
end

local function pokazStrzale(s, cf: CFrame?)
	if cf then
		for _, c in s.czesci do
			c[1].CFrame = cf * c[2]
		end
	end
	local widac = cf ~= nil
	if widac ~= s.widac then
		s.widac = widac
		for _, c in s.czesci do
			c[1].Transparency = if widac then 0 else 1
		end
	end
end

-- uchwyt broni z zaczepami cięciwy (łuk) albo gumki (proca) w modelu aktora → uchwyt, zaczepy, rodzaj
local function znajdzLuk(model: Model)
	for _, R in C.RODZAJE do
		for _, d in model:GetDescendants() do
			if d:IsA("Attachment") and d.Name == R.prefiks .. "_Naciag" and d.Parent and d.Parent:IsA("BasePart") then
				local h = d.Parent :: BasePart
				local g, dl = h:FindFirstChild(R.prefiks .. "_Gora"), h:FindFirstChild(R.prefiks .. "_Dol")
				if g and g:IsA("Attachment") and dl and dl:IsA("Attachment") then
					local sr = h:FindFirstChild(R.prefiks .. "_Srodek")
					return h, d, g, dl, if sr and sr:IsA("Attachment") then sr else nil, R
				end
			end
		end
	end
	return nil
end

-- część uchwytu poruszana spawem RuchEfektu (kieszonka, kamyk) → część, spaw
local function ruchoma(h: BasePart, nazwa: string)
	local c = h:FindFirstChild(nazwa)
	local w = c and c:FindFirstChild("RuchEfektu")
	if c and c:IsA("BasePart") and w and w:IsA("Weld") then
		return c, w
	end
	return nil, nil
end

function C.podepnij(aktor): any?
	local model = aktor and aktor.model
	if not model then
		return nil
	end
	local h, naciag, gora, dol, srodek, R = znajdzLuk(model)
	if not h then
		return nil
	end
	local reka = model:FindFirstChild(R.kosc)
	if not (reka and reka:IsA("BasePart")) then
		return nil
	end
	local chwyt = h:FindFirstChild("LeftGripAttachment") or h:FindFirstChild("RightGripAttachment")
	local self = setmetatable({}, Obiekt)
	self.rodzaj = R
	self.aktor = aktor
	self.model = model
	self.uchwyt = h
	self.naciag, self.gora, self.dol = naciag, gora, dol
	self.reka = reka
	self.zaczepReki = reka:FindFirstChild(R.zaczep)
	if R.kieszonka then
		self.kieszonka, self.spawKieszonki = ruchoma(h, R.prefiks .. "_Kieszonka")
		self.kamyk, self.spawKamyka = ruchoma(h, R.prefiks .. "_Kamyk")
	end
	-- położenia spoczynku w układzie uchwytu
	self.S = if srodek then (srodek :: Attachment).Position else naciag.Position
	self.G0, self.D0 = gora.Position, dol.Position
	self.chwyt = if chwyt and chwyt:IsA("Attachment") then chwyt.Position else self.S
	-- ugięcie: skala siatki wzdłuż osi uchwytu — ściśnięcie wzdłuż ramion (Gora − Dol), pogłębienie ku cięciwie
	-- (Srodek − chwyt); skala jest wokół środka uchwytu, tak jak położenia zaczepów
	self.rozmiar0 = h.Size
	local ramiona = self.G0 - self.D0
	local glab = self.S - self.chwyt
	if R.ugiecie and h:IsA("MeshPart") and ramiona.Magnitude > 0.1 and glab.Magnitude > 0.02 then
		local r, g = ramiona.Unit, glab.Unit
		self.ugiecie = Vector3.new(-math.abs(r.X) * C.SCISK + math.abs(g.X) * C.GLEBIA,
			-math.abs(r.Y) * C.SCISK + math.abs(g.Y) * C.GLEBIA, -math.abs(r.Z) * C.SCISK + math.abs(g.Z) * C.GLEBIA)
	end
	self.beamy = {}
	for _, b in h:GetChildren() do
		if b:IsA("Beam") and b.Name:sub(1, #R.prefiks + 1) == R.prefiks .. "_" then
			table.insert(self.beamy, b)
		end
	end
	self.d0 = nil
	self.strzaly = {}
	self.ileStrzal = 0
	self.naciagMax = 0
	aktywne[self] = true
	if not polaczenie then
		polaczenie = RunService.PreRender:Connect(function()
			for o in aktywne do
				local ok, blad = pcall(o.krok, o)
				if not ok then
					aktywne[o] = nil
					warn("[TestWalki2] CieciwaLuku: " .. tostring(blad))
				end
			end
			if next(aktywne) == nil and polaczenie then
				polaczenie:Disconnect()
				polaczenie = nil
			end
		end)
	end
	return self
end

-- tor klipu naciągu tej broni o największej wadze (nazwa w RODZAJE[..].klipy) → tor | nil
local function torLuku(klipy, R)
	local naj = nil
	for _, t in (klipy and klipy.tory) or {} do
		if R.klipy[t.nazwa] and C.KLATKI[t.nazwa] and t.waga > 0 and (naj == nil or t.waga > naj.waga) then
			naj = t
		end
	end
	return naj
end

-- łączna waga innych torów (przejście do trafienia / uniku w czasie naciągu): próba Play 3.12 (runda 2) widziała
-- strzałę na cięciwie 34–42° od celu w części próbek, gdy poza była mieszana — wtedy strzały nie pokazujemy
local function wagaInnych(klipy, tor): number
	local w = 0
	for _, t in (klipy and klipy.tory) or {} do
		if t ~= tor then
			w += t.waga
		end
	end
	return w
end

function Obiekt:punktLapy(): Vector3
	local z = self.zaczepReki
	if z and z.Parent then
		return z.WorldPosition
	end
	return (self.reka.CFrame * CFrame.new(0, -0.11, 0)).Position
end

function Obiekt:krok()
	local h = self.uchwyt
	if not (self.model.Parent and h.Parent and self.naciag.Parent) then
		self:odepnij()
		return
	end
	local schowany = h.LocalTransparencyModifier > 0.5 or h.Transparency > 0.5
	for _, b in self.beamy do
		b.Enabled = not schowany
	end
	local R = self.rodzaj
	local tor = torLuku(self.aktor.klipy, R)
	local naciag, cfStrzaly, klip = self.S, nil, nil
	local waga = 0
	local wypuszczony = false
	if tor then
		klip = tor.nazwa
		local w, tPo = C.stan(tor.nazwa, tor.czas * C.FPS)
		local cf = h.CFrame
		if w > 0 then
			local lapa = cf:PointToObjectSpace(self:punktLapy())
			waga = w * tor.waga
			naciag = self.S + (lapa - self.S) * waga
			if w >= 1 then
				self.d0 = lapa - self.S
				local od = (lapa - self.S).Magnitude
				if od > self.naciagMax then
					self.naciagMax = od
					self.model:SetAttribute("CieciwaNaciagMax", math.floor(od * 100 + 0.5) / 100)
				end
				if R.strzala and tor.waga >= 0.99 and wagaInnych(self.aktor.klipy, tor) < 0.05 and not schowany then
					-- strzała od łapy przez punkt PociskLuk łuku (0,5 studa przed chwytem, tam startuje pocisk)
					local nock = cf:PointToWorldSpace(naciag)
					local cel = self.aktor.punkt and self.aktor:punkt("Pocisk")
					local doPrzodu = if cel then cel.Position - nock else cf:VectorToWorldSpace(self.chwyt - self.S)
					if doPrzodu.Magnitude > 0.05 then
						local kier = doPrzodu.Unit
						local srodekStrzaly = nock + kier * (C.DLUGOSC_STRZALY / 2)
						cfStrzaly = CFrame.lookAt(srodekStrzaly, srodekStrzaly + kier)
						self.model:SetAttribute("CieciwaOdLapy", math.floor((nock - self:punktLapy()).Magnitude * 100 + 0.5) / 100)
					end
				end
			end
		elseif tPo and self.d0 then
			wypuszczony = true
			local v = drganie(tPo)
			local d = self.d0 * (v * tor.waga)
			if v < 0 and d.Magnitude > C.PRZESKOK_MAX then
				d = d.Unit * C.PRZESKOK_MAX -- przeskok przed spoczynek najwyżej PRZESKOK_MAX (pięść na łuku)
			end
			naciag = self.S + d
			if tPo > 0.6 then
				self.d0 = nil
			end
		end
	end
	-- ugięcie ramion przy naciągu: siatka i zaczepy cięciwy w tej samej skali (wokół środka uchwytu)
	local sk = Vector3.one
	if self.ugiecie then
		sk = Vector3.one + self.ugiecie * gladko(waga)
		if (h.Size - self.rozmiar0 * sk).Magnitude > 1e-4 then
			h.Size = self.rozmiar0 * sk
		end
	end
	self.naciag.Position = if waga > 0 then naciag else naciag * sk
	self.gora.Position, self.dol.Position = self.G0 * sk, self.D0 * sk
	-- proca: kieszonka jedzie z naciągiem (zwrócona od widełek), kamyk w niej aż do puszczenia
	if self.spawKieszonki then
		local n = self.naciag.Position
		local widly = (self.gora.Position + self.dol.Position) / 2
		local cf = if (n - widly).Magnitude > 0.02 then CFrame.lookAt(n, n + (n - widly)) else CFrame.new(n)
		self.spawKieszonki.C0 = cf
		if self.spawKamyka then
			self.spawKamyka.C0 = cf
		end
	end
	if self.kamyk then
		local t = if wypuszczony or schowany then 1 else 0
		if self.kamyk.Transparency ~= t then
			self.kamyk.Transparency = t
		end
	end
	-- strzała na cięciwie (rodzaj według klipu: zwykły atak albo Zatruta strzała)
	for k, s in self.strzaly do
		if k ~= klip or not cfStrzaly then
			pokazStrzale(s, nil)
		end
	end
	if cfStrzaly and klip then
		local s = self.strzaly[klip]
		if not s then
			s = nowaStrzala(self.model, C.STRZALY[klip] or C.STRZALY.atak_luk)
			self.strzaly[klip] = s
		end
		if not s.widac then
			self.ileStrzal += 1
			self.model:SetAttribute("CieciwaStrzaly", self.ileStrzal)
		end
		pokazStrzale(s, cfStrzaly)
	end
end

function Obiekt:odepnij()
	aktywne[self] = nil
	if self.naciag.Parent then
		self.naciag.Position = self.S
		self.gora.Position, self.dol.Position = self.G0, self.D0
	end
	if self.spawKieszonki then
		self.spawKieszonki.C0 = CFrame.new(self.S)
		if self.spawKamyka then
			self.spawKamyka.C0 = CFrame.new(self.S)
		end
	end
	if self.ugiecie and self.uchwyt.Parent then
		self.uchwyt.Size = self.rozmiar0
	end
	for _, s in self.strzaly do
		s.folder:Destroy()
	end
	table.clear(self.strzaly)
end

function C.liczba(): number
	local n = 0
	for _ in aktywne do
		n += 1
	end
	return n
end

return C
