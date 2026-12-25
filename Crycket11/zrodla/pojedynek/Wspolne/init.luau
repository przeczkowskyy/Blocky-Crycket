--!native
--!optimize 2
-- POJEDYNEK: dowolny strzał kontra dowolna obrona. Skladanka.luau klonuje ten moduł i wkłada do niego pliki obu stron.
-- Ten plik skleja całość: boisko, piłkę, koty, kamerę i starcie plansz. Strzał jest w Strzal.luau, obrona w Obrona.luau.
-- Wynik zależy od nazwy modułu (Czas.luau): „…Obrona” albo „…Gol”. Cały efekt jest funkcją czasu: `ustaw(t)` liczy każdy element od zera.
local Lighting = game:GetService("Lighting")
local L = require(script.Klocki)
local S = require(script.Siatki)
local Czas = require(script.Czas)
local U = require(script.Uklad)
local Kot = require(script.Kot)
local Bramkarz = require(script.Bramkarz)
local Bramka = require(script.Bramka)
local Starcie = require(script.Starcie)
local Strzal = require(script.Strzal)
local Obrona = require(script.Obrona)
local StylAtaku, StylObrony = require(script.StylAtaku), require(script.StylObrony)
local gladko = L.gladko

local Atak = {}
Atak.__index = Atak
local GOL = Czas.GOL
Atak.DLUGOSC = Czas.D
Atak.NAZWA, Atak.KOLEJNOSC = StylAtaku.NAZWA .. " / " .. StylObrony.NAZWA .. (if GOL then ": GOL" else ": OBRONA"), 1
Atak.KAMERA, Atak.PK, Atak.NAPIS = U.KAMERA, U.PK, Czas.NAPIS
Atak.sily = Starcie.sily -- prawdziwe liczby na planszach: sily(siła strzału, siła bramkarza); wolno zmieniać także po zbudowaniu

local V3, CF = Vector3.new, CFrame.new
local sin, max, min, exp = math.sin, math.max, math.min, math.exp
local D, ZERO = Czas.D, Vector3.zero
local U1, KON, PEK = Czas.U1, Czas.KON, Czas.PEK
local PCHA = if GOL then Czas.KR else Czas.SM -- do tej chwili piłka siłuje się z obroną

-- Czyja jest piłka: strzał niesie ją do łap, trzyma w siłowaniu, a po golu do końca; po obronie rządzi nią obrona, aż wróci do strzelca (WRACA).
local function pilka(t, s)
	if GOL or t <= PCHA or t >= Czas.WRACA then return Strzal.pilka(t) end
	return Obrona.pilka(t, s.bramkarz)
end

-- Jeden agent może mieć chwilowo zepsuty moduł, a drugi musi widzieć swój: błąd wypisz raz i graj bez tej części.
local zgloszone = {}
local function probuj(kto, f, ...)
	local w = table.pack(pcall(f, ...))
	if w[1] then return table.unpack(w, 2, w.n) end
	if not zgloszone[kto] then
		zgloszone[kto] = true
		warn("Pojedynek, " .. kto .. ": " .. tostring(w[2]))
	end
	return nil
end

-- Tworzenie siatek głównie czeka na silnik, więc części powstają równolegle: budowa trwa krócej i nie zatrzymuje gry na boisku.
local function razem(lista)
	if not task then
		for _, f in lista do f() end
		return
	end
	local zostalo, blad = #lista, nil
	for _, f in lista do
		task.spawn(function()
			local ok, e = pcall(f)
			if not ok then blad = blad or e end
			zostalo -= 1
		end)
	end
	while zostalo > 0 do task.wait() end
	if blad then error(blad, 0) end
end

function Atak.nowy(rodzic)
	local s = setmetatable({}, Atak)
	local dom = Instance.new("Folder")
	dom.Name = "Pojedynek"
	dom:SetAttribute("Wygenerowane", true)
	s.dom = dom
	local o = Instance.new("Part")
	o.Name, o.Anchored, o.CanCollide, o.CanQuery, o.Transparency, o.Size = "Kotwica", true, false, false, 1, V3(1, 1, 1)
	o.CFrame, o.Parent = CFrame.identity, dom
	local pm
	razem({
		function()
			s.kot = Kot.nowy(dom, Kot.SKALA)
			s.kot:ustaw_miejsce(U.O, U.F, U.R)
		end,
		function()
			s.bramkarz = Bramkarz.nowy(dom, Kot.SKALA)
			s.bramkarz:ustaw_miejsce(U.STOI)
		end,
		function()
			s.bramka = Bramka.nowa(dom, U.BRAMA)
		end,
		function() pm = S.pilka() end,
	})
	pm.Name, pm.Transparency, pm.Parent = "Pilka", 1, dom
	s.pilka = { m = pm, b = pm.Size }
	s.bloom = Lighting:FindFirstChild("BloomSzkicu") or Instance.new("BloomEffect")
	s.bloom.Name, s.bloom.Enabled, s.bloom.Parent = "BloomSzkicu", false, Lighting -- włącza go gra, gdy zaczyna się scena
	local sc = { kot = s.kot, bramkarz = s.bramkarz, bramka = s.bramka, pilka = s.pilka, kotwica = o }
	local czesci = { function() s.starcie = Starcie.nowe(dom, s.kot, s.bramkarz, U.KAM) end }
	for nazwa, modul in { strzal = Strzal, obrona = Obrona } do
		local f = Instance.new("Folder")
		f.Name, f.Parent = nazwa, dom
		table.insert(czesci, function() s[nazwa] = probuj(nazwa .. ".nowy", modul.nowy, f, sc) end)
	end
	razem(czesci)
	s.cienie = {} -- miękkie cienie na trawie: strzelec, bramkarz, piłka
	for i = 1, 3 do
		local c = Instance.new("Part")
		c.Name, c.Shape, c.Size, c.Color, c.Material, c.Transparency = "Cien" .. i, Enum.PartType.Cylinder, V3(0.04, 3.4, 3.4), Color3.fromRGB(20, 22, 60), Enum.Material.SmoothPlastic, 0.62
		c.Anchored, c.CanCollide, c.CanTouch, c.CanQuery, c.CastShadow, c.Parent = true, false, false, false, false, dom
		s.cienie[i] = c
	end
	dom.Parent = rodzic
	return s
end

function Atak:_czesc(nazwa, metoda, ...)
	local x = self[nazwa]
	if x and x[metoda] then return probuj(nazwa .. ":" .. metoda, x[metoda], x, ...) end
	return nil
end

-- SKILL NA BOISKU: strzelec stoi tam, gdzie gracz (G, środek między stopami), bramka i obrona zostają na swoim miejscu.
-- m: { G, pilka = środek piłki w tej chwili, kot, bramkarz = pozy z boiska (Klocki.pozy), z których postacie płynnie przechodzą }
function Atak:naBoisku(m)
	local G = m.G * V3(1, 0, 1)
	local bok = U.B0 - U.O
	local A
	local kier = ((U.PK - G) * V3(1, 0, 1)).Unit
	if Czas.SZYBKO then G += kier * 2.4 end -- krótki rozbieg: piłka czeka krok przed graczem, więc kotek nie musi się cofać
	for _ = 1, 3 do -- piłka leży trochę z boku kotka, więc kierunek strzału ustala się w kilku krokach
		local obr = CFrame.lookAlong(ZERO, kier) * CFrame.lookAlong(ZERO, U.F):Inverse()
		A = CF(G) * obr * CF(-U.O)
		kier = ((U.PK - A * U.B0) * V3(1, 0, 1)).Unit
	end
	self.gra = { A = A, B = U.B0, F = U.F, D = (U.PK - U.B0):Dot(U.F), G = G, kier = kier, bok = bok, kot = m.kot, bramkarz = m.bramkarz }
	self.gra.pilka = if m.pilka then A:Inverse() * m.pilka - U.B0 else ZERO
end
local PRZEJSCIE = 0.38 -- tyle trwa przejście z pozy na boisku do pozy skilla

function Atak:ustaw(t, kamera)
	t = t % D
	local kcf = kamera or U.KAM
	L.przeloz(nil)
	L.kamera(kcf.Position)
	local gra = self.gra
	local uk = self.starcie:ustaw(t, kcf, if gra then math.tan(math.rad(workspace.CurrentCamera.FieldOfView / 2)) else U.TG)
	local zakryte = Starcie.zakryte(t)
	if zakryte ~= self.bylo then -- pod planszami boisko stoi; krople i błyski mogłyby wyjść przed nie
		self.bylo = zakryte
		if zakryte then
			self:_czesc("strzal", "schowaj")
			self:_czesc("obrona", "schowaj")
		end
	end
	if zakryte then
		self:_czesc("strzal", "plansza", t, uk, kcf)
		self:_czesc("obrona", "plansza", t, uk, kcf)
		local sila = max(0.25 * uk.zryw, 0.30 * exp(-6 * (t - Czas.ZD)))
		self.bloom.Intensity, self.bloom.Size, self.bloom.Threshold = 0.10 + 0.16 * sila, 18 + 8 * sila, 1.8
		return
	end
	local r = { uk = uk }
	r.p = pilka(t, self) or U.B0
	r.p0 = pilka((t - 1 / 60) % D, self) or r.p -- klatkę wcześniej: kierunek lotu
	local prawdziwa = kcf
	if gra then
		if t < PRZEJSCIE then
			local x = gra.pilka * (1 - gladko(0, PRZEJSCIE, t))
			r.p, r.p0 = r.p + x, r.p0 + x
		end
		L.przeloz(gra)
		kcf = L.kameraSceny(r.p, kcf) -- moduły liczą w układzie sceny, więc kamera też musi w nim być
		L.kamera(prawdziwa.Position, kcf.Position)
	end
	local prawo = kcf.RightVector
	r.kcf, r.prawo = kcf, prawo
	r.naKamere = CFrame.lookAlong(ZERO, -(kcf.Position - V3(0, 5, 0)).Unit) -- +Z patrzy w kamerę
	function r.przod(b, q, wielkosc, k, bliz) -- miękka poświata (Smuga) w punkcie q, wysunięta ku kamerze o `bliz`
		local s, bok = L.P(q), prawdziwa.RightVector -- przesuwamy już na boisku: w rozciągniętej drodze poświata uciekałaby od piłki
		local ku = prawdziwa.Position - s
		local m = ku.Magnitude
		b:naBoisku(s + ku * (bliz / m), bok, wielkosc * (m - bliz) / m, k)
	end
	self.kot:ustaw(t)
	self.bramkarz:ustaw(t)
	if gra and t < PRZEJSCIE then
		local x = gladko(0, PRZEJSCIE, t)
		if gra.kot then L.przenikaj(self.kot, gra.kot, x) end
		if gra.bramkarz then L.przenikaj(self.bramkarz, gra.bramkarz, x) end
	end
	self.pilka.m.Transparency = 0
	self.pilka.m.Size, self.pilka.m.CFrame = self.pilka.b * (2 * U.RP), L.W(CF(r.p) * (Strzal.obrot(t) or CFrame.identity))
	self.poz = self.pilka.m.Position -- gdzie naprawdę jest piłka
	for i, k in { self.kot, self.bramkarz, self.pilka } do -- cienie: im wyżej, tym mniejszy
		local c, q = self.cienie[i], self.poz
		if i < 3 then
			for _, x in k.cz do if x.k == "LowerTorso" then q = x.m.Position end end
		end
		local g = (if i < 3 then 3.4 else 1.7) / (1 + 0.12 * max(0, q.Y - (if i < 3 then 1.4 else U.RP)))
		c.Size, c.CFrame = V3(0.04, g, g), CF(q.X, 0.05 + 0.004 * i, q.Z) * CFrame.Angles(0, 0, math.pi / 2)
	end
	self:_czesc("strzal", "ustaw", t, r)
	self:_czesc("obrona", "ustaw", t, r)
	L.przeloz(nil)
	local sila = max(self:_czesc("strzal", "sila", t) or 0, self:_czesc("obrona", "sila", t) or 0) -- 0–1: jak mocno świeci ta chwila
	self.bloom.Intensity, self.bloom.Size, self.bloom.Threshold = 0.12 + 0.18 * sila, 20 + 9 * sila, 1.7
end

local WSTRZASY = {}
for _, m in { Strzal, Obrona } do for _, w in m.WSTRZASY or {} do table.insert(WSTRZASY, w) end end
local function drgania(t)
	local x, y = 0, 0
	for _, d in WSTRZASY do
		local e = t - d[1]
		if e > 0 and e < 1.2 then
			x += d[2] * exp(-7 * e) * sin(38 * e)
			y += d[2] * exp(-6 * e) * sin(46 * e + 0.6) - d[2] * exp(-6 * e) * sin(0.6) * (1 - min(1, e * 20))
		end
	end
	return x, y
end
-- Kamera skilla na boisku: jeden ciągły ruch. Najpierw za kotkiem (plansza strzelca zasłania lewy bok, więc kotek stoi trochę w prawo),
-- potem za piłką do bramki (plansza bramkarza jest po prawej), siłowanie w przerwie między planszami, wynik z bliska.
local K1, K2, KW, K3, K4, K5 = table.unpack(Czas.KAMERA)
local function sciezka(g, t) -- bez drgań i bez patrzenia za piłką
	local G, K, d = g.G, U.PK * V3(1, 0, 1), g.kier
	local n = V3(-d.Z, 0, d.X)
	-- pod bramką kamera staje z boku toru piłki, bo smuga strzału ciągnie się aż do strzelca i zasłoniłaby widok
	local NB, XB = U.BRAMA.ZVector, U.BRAMA.XVector
	local fi = math.atan2(-d:Dot(XB), -d:Dot(NB))
	local psi = math.clamp(fi + (if fi <= 0 then 0.68 else -0.68), -0.6, 0.6) -- bok jak w dawnej scenie: widać i strzał, i obronę
	local do_ = -(NB * math.cos(psi) + XB * sin(psi))
	local m = V3(-do_.Z, 0, do_.X)
	local X = max(1, (Starcie.ASP or workspace.CurrentCamera.ViewportSize.X / max(1, workspace.CurrentCamera.ViewportSize.Y)) / 1.78)
	local w = StylObrony.odjazd or 0.6 -- wysoka obrona potrzebuje więcej nieba
	local ujecia = {
		{ -9, G - d * 17.0 - n * 7.5 * X + V3(0, 9.0, 0), G + d * 7 - n * 2.6 * X + V3(0, 1.8, 0) },
		{ K1, G - d * 14.5 - n * 8.5 * X + V3(0, 7.6, 0), G + d * 6 - n * 2.4 * X + V3(0, 2.2, 0) },
		{ K2, G - d * 14.0 - n * 6.0 * X + V3(0, 7.0, 0), G + d * 7 + n * 1.0 * X + V3(0, 2.6, 0) },
		{ K3, K - do_ * (19.5 + 5 * w) + m * 3.6 * X + V3(0, 7.4, 0), K + m * 2.4 * X + V3(0, 4.0 + 1.7 * w, 0) },
		{ K4, K - do_ * (19.0 + 5 * w) + V3(0, 6.4, 0), K + V3(0, 4.2 + 1.8 * w, 0) },
		{ max(PEK, K4 + 0.05), K - do_ * (17.0 + 5 * w) + V3(0, 6.0, 0), K + V3(0, 4.0 + 1.8 * w, 0) },
		{ max(PEK, PCHA) + (if Czas.SZYBKO then 0.7 else 1.1), K - do_ * 16.5 - m * 1.5 + V3(0, 5.8, 0), K + V3(0, 4.1, 0) },
		{ K5, K - do_ * 16.0 - m * 1.5 + V3(0, 5.6, 0), K + V3(0, 3.9, 0) },
	}
	local a, b = ujecia[1][2], ujecia[1][3]
	for i = 2, #ujecia do
		local x = gladko(ujecia[i - 1][1], ujecia[i][1], t)
		if ujecia[i - 1][1] < -1 then x = gladko(-0.3, ujecia[i][1], t) end
		a, b = a:Lerp(ujecia[i][2], x), b:Lerp(ujecia[i][3], x)
	end
	a += V3(0, 4.5 * gladko(K2, KW, t) * (1 - gladko(KW, K3, t)), 0) -- w drodze do bramki kamera przelatuje nad kotkiem
	return CFrame.lookAt(a, b), X
end
local function odPilki(self, cf, t) -- gdzie piłka jest względem kamery
	L.przeloz(self.gra)
	local q = cf:PointToObjectSpace(L.P(pilka(t, self) or U.B0))
	L.przeloz(nil)
	return q
end
function Atak:ujecie(t)
	local g = self.gra
	local cf, X = sciezka(g, t)
	-- w locie kamera pilnuje piłki: odsuwa się, gdy ją dogania, i obraca się, żeby nie schowała się pod planszą bramkarza
	-- (przy strzale z daleka piłka znikała na pół sekundy). Gdy strzał zatacza pętlę za kamerą (smok), kamera patrzy na bramkę.
	local sledzi = gladko(Czas.U1 + 0.05, Czas.U1 + 0.40, t) * (1 - gladko(K3 - 0.25, K3 + 0.45, t))
	if sledzi > 0 then
		if g.petla == nil then
			g.petla = false
			for i = 0, 20 do
				local s = Czas.U1 + (Czas.KON - Czas.U1) * i / 20
				if odPilki(self, sciezka(g, s), s).Z > -2 then g.petla = true end
			end
		end
		local q = odPilki(self, cf, t)
		if not g.petla then
			local c = 12.5 + q.Z -- ile brakuje do 12,5 kroku od piłki
			c = 0.5 * (c + math.sqrt(c * c + 1)) * sledzi
			cf *= CF(0, 0, c)
			q -= V3(0, 0, c)
		end
		local pol = U.TG * 1.78 * X -- połowa szerokości kadru na jednostkę głębi
		local za = q.X / max(1, -q.Z) / pol - 0.10 -- 0,10: tu ma być piłka, plansza zaczyna się przy ok. 0,30
		za = 0.5 * (za + math.sqrt(za * za + 0.01)) * gladko(3, 9, -q.Z) -- miękko od zera; piłki tuż przy kamerze i za nią nie goni
		cf *= CFrame.Angles(0, -math.atan(min(za, 1.2) * pol) * sledzi, 0)
	end
	local x, y = drgania(t)
	return cf * CF(x, y, 0) * CFrame.Angles(0, 0, 0.012 * x)
end

-- Setki części dołożone do świata albo usunięte naraz zatrzymują grę na ułamek sekundy. Dlatego skill wchodzi do świata po kawałku jeszcze
-- podczas prowadzenia piłki i czeka pod wyspą, a po strzale chowa się tam znowu, zanim zostanie zniszczony.
local POD = V3(0, -600, 0)
function Atak:wejdzPoKawalku(rodzic)
	local kolejka = {}
	local function odepnij(f)
		for _, x in f:GetChildren() do
			if x:IsA("Folder") then odepnij(x) end
			table.insert(kolejka, { x, f })
			x.Parent = nil
		end
	end
	self:schowajSie()
	odepnij(self.dom)
	self.dom.Parent = rodzic
	for i, k in kolejka do
		k[1].Parent = k[2]
		if i % 24 == 0 then task.wait() end
	end
end
function Atak:schowajSie()
	self.pod = self.pod or {}
	for _, x in self.dom:GetDescendants() do
		if x:IsA("BasePart") then
			if x.Transparency < 1 and x.Position.Y > -300 then
				self.pod[x] = x.CFrame
				x.CFrame += POD
			end
		elseif x:IsA("Beam") then
			x.Enabled = false
		elseif x:IsA("PointLight") then
			x.Brightness = 0
		end
	end
end
function Atak:wyjdzNaBoisko() -- części, których skill sam nie przestawia (bramka), wracają na miejsce
	for x, cf in self.pod or {} do x.CFrame = cf end
	self.pod = nil
end

function Atak:usun()
	self.dom:Destroy()
	self.bloom:Destroy()
end

return Atak
