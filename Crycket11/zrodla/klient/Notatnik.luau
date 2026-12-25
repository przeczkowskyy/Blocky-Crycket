--!optimize 2
-- Otwieranie notatnika: kotek wyciąga łapki, zeszyt wskakuje w nie spod pachy, otwiera się, prawa łapka przewraca kartki coraz szybciej,
-- a gdy serwer odpowie, ze stron bije światło w barwie rzadkości. Literki i baner skilla rysuje Interfejs/Ksiega.luau.
-- Wszystko jest funkcją czasu od pierwszego `ustaw`; miejsca liczą się w układzie kotka, więc może stać gdziekolwiek i patrzeć w dowolną stronę.
--   n = Notatnik.graj({ m = model z Rzeczy.notatnik })        -- kamera rusza z miejsca, w którym jest teraz
--   pozy = n:ustaw(t, dt, cf)   → pola dla Postac:ustaw (czyta, lapy, glowa, skok); cf: kotek w świecie, bez skoku
--   n:rysuj(R)                  → po Postac:ustaw; ustawia książkę i światło
--   za = n:wynik(w)             → odpowiedź serwera; zwraca, za ile sekund ze stron zaczną lecieć literki
--   cf, fov = n:kamera(); n:skad() → środek stron w świecie; n:zamknij(), potem n.koniec = true i n:usun()
--   kat = Notatnik.kierunek(p, kat, wolne) → najbliższy obrót kotka, przy którym jest miejsce na książkę i kamerę
local Crycket = game:GetService("ReplicatedStorage"):WaitForChild("Crycket")
local L = require(game:GetService("ReplicatedStorage"):WaitForChild("Pojedynek"):WaitForChild("Wspolne"):WaitForChild("Klocki"))
local Katalog = require(Crycket:WaitForChild("Katalog"))
local gladko, mix, los = L.gladko, L.mix, L.los
local V3, CF, KAT, RGB = Vector3.new, CFrame.new, CFrame.Angles, Color3.fromRGB
local sin, cos, rad, pi, max, min, exp, abs = math.sin, math.cos, math.rad, math.pi, math.max, math.min, math.exp, math.abs
local N = {}
N.__index = N

---------------------------------------------------------------- oś czasu (sekundy)
local LAPY = { 0.02, 0.46 } -- łapki idą przed siebie
local SKOK = { 0.08, 0.62 } -- zeszyt przeskakuje spod pachy w łapki
local OTW = { 0.58, 0.96 } -- otwiera się
local KIEDY, TRWA = { 1.00, 1.42, 1.75, 2.02 }, { 0.60, 0.48, 0.40, 0.34 } -- cztery kartki, coraz szybciej
local DALEJ, DTRWA = 0.26, 0.34 -- serwer jeszcze nie odpowiedział: kotek kartkuje dalej
local PUSC = 0.68 -- w tej części ruchu łapka puszcza kartkę
local ZNAK4 = 1.50 -- od pierwszej literki do chwili, gdy ostatni znak siada na banerze (Ksiega.luau)
local function od(i) return KIEDY[i] or KIEDY[4] + (i - 4) * DALEJ end
local function dl(i) return TRWA[i] or DTRWA end

---------------------------------------------------------------- miejsca w układzie kotka (−Z przed nim, stopy w zerze)
local PION = rad(54) -- jak bardzo strony patrzą w górę
local NORM, WGORE = V3(0, sin(PION), cos(PION)), V3(0, cos(PION), -sin(PION)) -- normalna stron i kierunek „w górę strony”
local KSIAZKA = V3(0, 4.20, -3.66)
local DLON_X, DLON_V, DLON_GR = 1.72, -0.42, 0.345 -- gdzie pod okładką leży dłoń; połowa jej grubości
local CZYTA = { V3(0.95, 10.15, 0.48), V3(0.04, 4.0, -3.32), 46 } -- kamera nad ramieniem: miejsce, na co patrzy, kąt
local BANER = { V3(1.05, 11.75, 1.26), V3(0.04, 5.12, -4.89), 50 } -- dalej i wyżej: nad książką robi się miejsce na baner
local DLON_SR = 0.304 -- kość dłoni jest w nadgarstku, środek dłoni tyle dalej
local PRZELOT = V3(-3.6, 4.4, -3.0) -- tędy zeszyt leci spod pachy w łapki
local BLYSK = RGB(255, 244, 214)

function N.graj(o)
	local s = setmetatable({ m = o.m, e = 0, koniec = false }, N)
	local dom = Instance.new("Part")
	dom.Name, dom.Anchored, dom.CanCollide, dom.CanQuery, dom.CanTouch, dom.Transparency, dom.Size = "Notatnik", true, false, false, false, 1, V3(1, 1, 1)
	dom.CFrame, dom.Parent = CFrame.identity, workspace
	s.dom = dom
	s.blysk = L.Smuga.nowa(dom, BLYSK, BLYSK, 0.6, true, 1.2)
	s.luna = L.Smuga.nowa(dom, BLYSK, BLYSK, 0.2, true, 1)
	s.snop, s.iskry = {}, {}
	for i = 1, 4 do s.snop[i] = L.Smuga.nowa(dom, BLYSK, BLYSK, 0.3, false, 1) end
	for i = 1, 14 do s.iskry[i] = L.Smuga.nowa(dom, BLYSK, BLYSK, 0.4, false, 1.4) end
	return s
end

---------------------------------------------------------------- kartki
function N:_ostatnia() -- numer kartki, na której kotek przestaje; nil, dopóki nie ma odpowiedzi
	if not self.tr then return nil end
	if not self.ost then
		local i = 4
		while self.tr > od(i) + PUSC * dl(i) do i += 1 end
		self.ost = i
	end
	return self.ost
end
function N:_kartki(e) -- → jak daleko jest każda z trzech luźnych kartek i która leży wyżej; numer ostatnio ruszonej
	local ost = self:_ostatnia() or math.huge
	local ile = 0
	while ile < ost and e >= od(ile + 1) do ile += 1 end
	local u, w = {}, {}
	for j = 1, 3 do
		local i = ile - (ile - j) % 3 -- ostatni ruch tej kartki
		if i < 1 then
			u[j], w[j] = 0, 4 - j
		elseif i == ile - 2 and e >= od(ile) + dl(ile) and ile < ost then -- przykryta po lewej: wraca niezauważona na prawą
			u[j], w[j] = 0, 1
		else
			u[j], w[j] = math.clamp((e - od(i)) / dl(i), 0, 1), 3 - (ile - i)
		end
	end
	return u, w, ile
end

---------------------------------------------------------------- jedna chwila
local function bezier(a, b, c, x) return a:Lerp(b, x):Lerp(b:Lerp(c, x), x) end
function N:ustaw(t, dt, cf)
	local m = self.m
	if not self.od then -- pierwsza klatka: skąd rusza książka i kamera
		self.od = t
		self.skala0 = m.sk
		self.start = if m.zawias then cf:Inverse() * m.zawias * CF(-m.SZER / 2 * m.sk, 0, 0) else CF(-1.6, 1.4, -0.4) -- środek zamkniętej
		local k = workspace.CurrentCamera -- punkty w świecie, bo kotek może się jeszcze obracać
		self.kam0 = { k.CFrame.Position, k.CFrame.Position + k.CFrame.LookVector * max(4, (k.CFrame.Position - cf * V3(0, 3, 0)).Magnitude), k.FieldOfView }
	end
	local e = t - self.od
	self.e, self.cf = e, cf
	local zam = if self.zo then e - self.zo else -1 -- od zamknięcia
	local ozywa = self:_moc()

	-- książka: skok po łuku w łapki, lekkie ugięcie, potem oddech
	local x = gladko(SKOK[1], SKOK[2], e)
	local q = max(0, e - SKOK[2])
	local cel = KSIAZKA + V3(0, 0.035 * sin(t * 2.1) - 0.30 * exp(-9 * q) * sin(15 * q) * (if q > 0 then 1 else 0), 0.02 * sin(t * 1.6))
	local ku, kw, ile = self:_kartki(e)
	local cykl = if ile > 0 then (e - od(ile)) / dl(ile) else 9
	local kolysz = if cykl < 1.3 then rad(1.6) * sin(pi * math.clamp(cykl / 1.3, 0, 1)) else 0
	local skok = 0
	if self.tk and ozywa >= 4 then -- rzadki skill: dwa podskoki z radości, gdy baner jest cały
		local w = e - self.tk - ZNAK4
		if w > 0 and w < 0.72 then skok = (if ozywa == 5 then 0.42 else 0.26) * abs(sin(pi * w / 0.36)) * (if w > 0.36 then 0.55 else 1) end
	end
	cel += V3(0, skok, 0)
	local strona = CFrame.fromMatrix(cel, WGORE:Cross(-NORM), WGORE, -NORM) * KAT(0, kolysz, 0.4 * kolysz) -- X w lewo od kotka, Y w górę strony, strony patrzą w −Z
	local otw = gladko(OTW[1], OTW[2], e)
	local sk = mix(self.skala0 or 1, 1, x)
	local srodek = strona
	if x < 1 then
		local z = self.start:Lerp(strona, x) -- bokiem obok głowy, w łapki wpada z góry
		srodek = z.Rotation + bezier(self.start.Position, PRZELOT, cel, x)
	end
	if zam > 0 then
		otw *= 1 - gladko(0, 0.24, zam)
		sk = max(0.04, sk * (1 - gladko(0.16, 0.42, zam)))
		srodek *= KAT(0, 0, 1.4 * gladko(0.10, 0.42, zam)) + V3(0, 0.5 * gladko(0.12, 0.42, zam), 0)
	end
	self.zawias = cf * srodek * CF(m.SZER / 2 * sk * (1 - otw), 0, 0)
	self.otw, self.sk, self.strony, self.wyzej = otw, sk, ku, kw
	m:katy(otw)

	-- dłonie: pod okładkami, palcami w górę strony, lekko do środka
	local baza = strona * CF(m.SZER / 2 * (1 - otw), 0, 0)
	local function dlon(zaw, k, znak, xl, v, bok) -- zaw: grzbiet; k: kąt okładki; znak: 1 tylna (prawa), −1 przednia (lewa)
		local o = zaw * KAT(0, -k, 0)
		local n = o.ZVector * -znak
		local p = o * V3(-xl, v, znak * ((if znak > 0 then m.grubP else m.grub) + DLON_GR))
		local y = -o.YVector
		return CFrame.fromMatrix(p + y * DLON_SR, y:Cross(-n), y, -n) * KAT(0, 0, bok)
	end
	local prawa = dlon(baza, m.kp, 1, DLON_X, DLON_V, rad(9))
	local lewaZ = dlon(baza, m.kp, 1, 0.16, DLON_V, rad(-9)) -- pod zamkniętą książką
	local lewaO = dlon(strona, m.klO, -1, DLON_X, DLON_V, rad(-9)) -- pod otwartą lewą okładką
	local lewa = lewaZ:Lerp(lewaO, otw) - NORM * 0.22 * sin(pi * otw) + V3(0, -1.3, 0) * sin(pi * gladko(0, 0.6, e) ^ 0.6) -- najpierw w dół, żeby zeszyt miał którędy wylecieć
	-- prawa łapka przy kartkach: chwyta brzeg od góry, przetacza się pod niego, puszcza za połową i wraca po następną
	local wzrok = 0.5
	local function przy(px, h, kat) -- miejsce dłoni nad stronami: px w prawo od grzbietu, h nad stroną; palce w stronę grzbietu, więc ręka sięga z boku
		local y = V3(-0.80, -0.60, 0)
		return strona * CF(-px, DLON_V - 0.25, -h) * KAT(0, kat, 0) * CFrame.fromMatrix(y * DLON_SR, V3(0, 0, 1), y)
	end
	local ostk = self:_ostatnia()
	local function okres(i) return if i == ostk then dl(i) * 0.72 else od(i + 1) - od(i) end -- jeden ruch łapki tam i z powrotem
	local function chwyt(i, c) -- c 0–1: część cyklu tej kartki; za PUSC łapka zostaje, a kartka leci dalej sama
		if c > PUSC - 0.15 then c = PUSC - 0.15 * exp((PUSC - 0.15 - c) / 0.15) end
		local b, k = m:brzeg(math.clamp(c * okres(i) / dl(i), 0, 1))
		local a = mix(rad(90), rad(-55), gladko(0, 0.42, c))
		local kx, kh = cos(k), sin(k)
		return V3(-b.X, -b.Z, 0) + (V3(kx, kh, 0) * cos(a) + V3(-kh, kx, 0) * sin(a)) * 0.38, k
	end
	local CHW = chwyt(1, 0)
	local POD = V3(DLON_X, -(m.grubP + DLON_GR), 0)
	local lokiec = 0
	if e > KIEDY[1] - 0.36 and zam <= 0 then
		local p, kat = CHW, 0
		if ile == 0 then
			p = bezier(POD, V3(3.05, -0.05, 0), CHW, gladko(KIEDY[1] - 0.36, KIEDY[1], e))
		else
			local ostatnia = ile == ostk
			local c = (e - od(ile)) / okres(ile)
			local z, k = chwyt(ile, c)
			local w = 1 - gladko(0.55, 1, c)
			local wraca = CHW + V3(0, 0.45 * sin(pi * math.clamp((c - 0.5) / 0.5, 0, 1)) ^ 2, 0)
			if ostatnia then wraca = bezier(CHW + V3(0, 0.6, 0), V3(3.2, 0.1, 0), POD, gladko(PUSC, 3.4, c)) end
			p = wraca:Lerp(z, w)
			kat = 0.3 * k * w
		end
		wzrok = p.X
		-- na początku i na końcu łapka jest dokładnie tam, gdzie podpiera okładkę
		lokiec = if ile == 0 then gladko(KIEDY[1] - 0.36, KIEDY[1] - 0.06, e) elseif ile == ostk then 1 - gladko(2.0, 3.4, (e - od(ile)) / okres(ile)) else 1
		prawa = prawa:Lerp(przy(p.X, p.Y, kat), lokiec)
	end

	-- głowa: patrzy za łapką, a gdy lecą literki, podnosi wzrok
	local czy = gladko(LAPY[1], LAPY[2], e) * (if zam > 0 then 1 - gladko(0.12, 0.44, zam) else 1)
	local wgore = if self.tk then gladko(self.tk + 0.35, self.tk + 1.05, e) else 0
	self.hx = (self.hx or 0.5) + (wzrok - (self.hx or 0.5)) * (1 - exp(-(dt or 1 / 60) * 9))
	local glowa = { mix(-15, 3, wgore) + 1.2 * sin(t * 1.9), -(self.hx - 0.4) * 8 * (1 - wgore) + 1.5 * sin(t * 0.9) * wgore }
	self.koniec = zam > 0.46
	return { czyta = czy, niesie = 1 - gladko(0.05, 0.30, e), lapy = { Right = cf * prawa, Left = cf * lewa, lokiec = lokiec }, glowa = glowa, skok = skok, trzyma = 0 }
end
function N:_moc() return if self.w then Katalog.RZADKOSCI[self.w.rzadkosc].nr else 0 end

---------------------------------------------------------------- odpowiedź serwera
function N:wynik(w)
	if self.w then return 0 end
	self.w, self.tr = w, self.e
	local i = self:_ostatnia()
	self.tk = od(i) + 0.80 * dl(i)
	local k = Katalog.RZADKOSCI[w.rzadkosc].kolor
	for _, x in { self.luna, self.snop[1], self.snop[2], self.snop[3], self.snop[4] } do x.b.Color = ColorSequence.new(k:Lerp(BLYSK, 0.25), k) end
	for j, x in self.iskry do x.b.Color = ColorSequence.new(if j % 3 == 0 then BLYSK else k) end
	return max(0, self.tk - self.e)
end
function N:zamknij() if not self.zo then self.zo = self.e end end
function N:skad() return if self.zawias then (self.cf * CFrame.identity) * (KSIAZKA + NORM * 0.15) else self.m.srodek end

---------------------------------------------------------------- książka i światło
function N:rysuj()
	local m, e = self.m, self.e
	m:skaluj(self.sk)
	m:poloz(self.zawias, self.otw, self.strony, self.wyzej)
	local cf = self.cf
	local sr = cf * KSIAZKA
	local n, wg = cf:VectorToWorldSpace(NORM), cf:VectorToWorldSpace(WGORE)
	local prawo = cf.XVector
	local kam = workspace.CurrentCamera.CFrame.XVector
	-- miękki błysk, gdy zeszyt wpada w łapki, i drugi, gdy znika
	local b = e - SKOK[2] + 0.06
	if self.zo then b = e - self.zo - 0.24 end
	local x = b / 0.42
	if x > 0 and x < 1 then self.blysk:dysk(sr + n * 0.3, kam, 0.9 + 2.0 * L.wyjscie(x), 0.55 * (1 - x) ^ 2) else self.blysk:schowaj() end
	-- światło ze stron: im rzadszy skill, tym mocniejsze
	local moc = self:_moc()
	local g = if self.tk then e - self.tk + 0.25 else -1
	local ga = if self.zo then 1 - gladko(0, 0.3, e - self.zo) else 1
	if g > 0 and ga > 0 then
		local w = gladko(0, 0.5, g) * ga
		local tetno = 1 + 0.10 * sin(g * 4.4)
		self.luna:dysk(sr + n * 0.25, kam, (1.5 + 0.28 * moc) * tetno, w * (0.08 + 0.055 * moc))
		for i, s in self.snop do -- snopy z grzbietu, od rzadkich w górę
			local a = if moc >= 3 then w * (0.10 + 0.09 * (moc - 2)) * (0.75 + 0.25 * sin(g * (2 + 0.5 * i) + i * 1.7)) else 0
			local bok = (i - 2.5) * 0.42
			local p = sr + prawo * bok + wg * (0.35 * sin(i * 2.4))
			s:pokaz(p, p + n * (1.6 + 0.45 * moc) + prawo * bok * 1.1, 0.5, 1.5 + 0.2 * moc, a, 0)
		end
		for i, s in self.iskry do
			local ZYCIE = 0.8 + 0.5 * los(i, 1)
			local start = los(i, 2) * (if moc >= 4 then 2.2 else 1.1)
			local y = (g - 0.1 - start) / ZYCIE
			if y > 0 and y < 1 and i <= 4 + 2 * moc then
				local function tor(z)
					local bok = (los(i, 3) - 0.5) * 2.8 * (0.55 + 0.6 * z) + 0.22 * sin(z * 5 + i)
					return sr + prawo * bok + wg * ((los(i, 4) - 0.5) * 1.8 + 0.8 * z) + n * (0.1 + (1.7 + 1.1 * los(i, 5)) * (1 - (1 - z) ^ 2))
				end
				local k = ga * min(1, y * 8) * (1 - y) ^ 1.3
				s:pokaz(tor(max(0, y - 0.09)), tor(y), 0.03, 0.17, 0, k)
			else
				s:schowaj()
			end
		end
	elseif self.swieci then
		self.luna:schowaj()
		for _, s in self.snop do s:schowaj() end
		for _, s in self.iskry do s:schowaj() end
	end
	self.swieci = g > 0 and ga > 0
end

---------------------------------------------------------------- kamera: okrąża kotka i staje nad jego ramieniem, potem robi miejsce na baner
function N:kamera()
	local e, cf = self.e, self.cf
	local a = self.kam0
	local a1, a2 = cf:PointToObjectSpace(a[1]), cf:PointToObjectSpace(a[2])
	local x, xr = gladko(0.04, 1.02, e), 1 - (1 - gladko(0, 1.02, e)) ^ 1.8 -- najpierw się zbliża, potem okrąża
	local b = if self.tk then gladko(self.tk - 0.05, self.tk + 0.95, e) else 0
	local cp, cl = CZYTA[1]:Lerp(BANER[1], b), CZYTA[2]:Lerp(BANER[2], b)
	local fov = mix(CZYTA[3], BANER[3], b)
	-- droga po łuku: kąt, promień i wysokość osobno, więc kamera nigdy nie przelatuje przez kotka
	local ka, kb = math.atan2(a1.X, a1.Z), math.atan2(cp.X, cp.Z)
	local dk0 = self.dk or 0
	local dk = dk0 + (kb - ka - dk0 + pi) % (2 * pi) - pi -- raz wybrana strona zostaje, choć kotek się obraca
	self.dk = dk
	local ra, rb = (a1 * V3(1, 0, 1)).Magnitude, (cp * V3(1, 0, 1)).Magnitude
	local k, r = ka + dk * x, mix(ra, rb, xr)
	local p = V3(sin(k) * r, mix(a1.Y, cp.Y, xr), cos(k) * r)
	local q = a2:Lerp(cl, x)
	-- powolny oddech i krótkie pchnięcie, gdy ostatni znak siada na banerze
	p += V3(0.07 * sin(e * 0.9), 0.05 * sin(e * 1.3), 0) * x
	local moc = self:_moc()
	if self.tk then
		local w = e - self.tk - ZNAK4
		if w > 0 then
			fov -= (0.5 + 0.55 * moc) * exp(-5 * w) * cos(9 * w) * min(1, w * 30)
			if moc >= 4 then q += V3(sin(w * 47), cos(w * 41), 0) * 0.05 * (moc - 3) * exp(-9 * w) end
		end
	end
	return cf * CFrame.lookAt(p, q), mix(a[3], fov, x)
end

-- wolne(p) → true, gdy w tym miejscu (układ lobby, jak p) nic nie stoi. Książka potrzebuje miejsca przed kotkiem, kamera tuż za nim.
function N.kierunek(p, kat, wolne)
	for i = 0, 11 do
		local k = kat + rad(30) * ((i + 1) // 2) * (if i % 2 == 0 then 1 else -1)
		local przod, bok = V3(-sin(k), 0, -cos(k)), V3(cos(k), 0, -sin(k))
		if wolne(p + przod * 2.4) and wolne(p + przod * 4.4) and wolne(p + przod * 3.4 + bok * 1.6) and wolne(p + przod * 3.4 - bok * 1.6) and wolne(p - przod * 2.6) then return k end
	end
	return kat
end

function N:usun()
	self.dom:Destroy()
	self.m:usun()
end
return N
