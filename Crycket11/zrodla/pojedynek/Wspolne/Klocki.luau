--!native
--!optimize 2
-- Klocki do szkiców efektów (kopia z atak_dziewieciu_zyc: każdy szkic jest samodzielny): krzywe, losowość z numeru,
-- wstęgi i smugi z Beam oraz języki (pioruny, płomienie, macki mroku) z jednej siatki; `profil` ustala ich przekrój.
-- Zasady i pułapki: .claude/skills/animacje-i-efekty/references/plynny-efekt.md
local AssetService = game:GetService("AssetService")
local V3, CF = Vector3.new, CFrame.new
local sin, cos, abs, max, min, pi = math.sin, math.cos, math.abs, math.max, math.min, math.pi
local TAU = 2 * pi
local MIEKKA = "rbxasset://textures/particles/explosion01_implosion_main.dds"

local Klocki = {}
---------------------------------------------------------------- krzywe
local function gladko(a, b, t)
	local x = math.clamp((t - a) / (b - a), 0, 1)
	return x * x * x * (x * (x * 6 - 15) + 10)
end
local function udzial(a, b, t) return math.clamp((t - a) / (b - a), 0, 1) end
local function wyjscie(x, p) return 1 - (1 - x) ^ (p or 4) end
local function sprezyscie(x)
	if x <= 0 then return 0 elseif x >= 1 then return 1 end
	return 1 + 2.4 * (x - 1) ^ 3 + 1.4 * (x - 1) ^ 2
end
local function mix(a, b, x) return a + (b - a) * x end
local function los(i, k)
	local x = sin(i * 127.1 + k * 311.7) * 43758.5453
	return x - math.floor(x)
end
-- Gładka krzywa przez klucze {czas, wartości…} (Hermite, ciągła prędkość).
local function klucze(tab, t, kol)
	local n = #tab
	if t <= tab[1][1] then return tab[1][kol] end
	if t >= tab[n][1] then return tab[n][kol] end
	local i = 1
	while tab[i + 1][1] < t do i += 1 end
	local function nach(j)
		if j <= 1 or j >= n then return 0 end
		local a = (tab[j][kol] - tab[j - 1][kol]) / (tab[j][1] - tab[j - 1][1])
		local b = (tab[j + 1][kol] - tab[j][kol]) / (tab[j + 1][1] - tab[j][1])
		if a * b <= 0 then return 0 end
		return 2 * a * b / (a + b) -- średnia harmoniczna: bez przestrzeleń
	end
	local h = tab[i + 1][1] - tab[i][1]
	local x = (t - tab[i][1]) / h
	local x2, x3 = x * x, x * x * x
	return (2 * x3 - 3 * x2 + 1) * tab[i][kol] + (x3 - 2 * x2 + x) * h * nach(i)
		+ (-2 * x3 + 3 * x2) * tab[i + 1][kol] + (x3 - x2) * h * nach(i + 1)
end

---------------------------------------------------------------- przełożenie sceny na boisko
-- Strzał i obrona liczą wszystko w układzie sceny: strzelec stoi w U.O, bramka w U.BRAMA. Bramka na boisku stoi w tym samym miejscu,
-- a gracz gdziekolwiek. Dlatego część przy strzelcu jest przesuwana sztywno do gracza (A), część przy bramce zostaje, a droga
-- między nimi rozciąga się płynnie. Włącza to init.luau tylko na czas rysowania strzelca i strzału.
local prz
local U0, U1 = 0.16, 0.86 -- od jakiej części drogi zaczyna się rozciąganie i gdzie się kończy
local function waga(p)
	local x = math.clamp(((p - prz.B):Dot(prz.F) / prz.D - U0) / (U1 - U0), 0, 1)
	return x * x * (3 - 2 * x)
end
local function PP(p) -- punkt sceny → punkt na boisku
	if not prz then return p end
	local w = waga(p)
	if w >= 1 then return p end
	local q = prz.A * p
	return if w <= 0 then q else q:Lerp(p, w)
end
local function obrot(p) -- obrót sceny w tym miejscu: przy strzelcu taki jak kotka, przy bramce żaden, w drodze zgodny z kierunkiem lotu
	local w = waga(p)
	if w <= 0 then return prz.A.Rotation elseif w >= 1 then return CFrame.identity end
	local f = prz.F
	local d = (PP(p + f * 0.05) - PP(p - f * 0.05)) * V3(1, 0, 1)
	if d.Magnitude < 1e-3 then return prz.A.Rotation:Lerp(CFrame.identity, w) end
	return CFrame.lookAlong(Vector3.zero, d) * CFrame.lookAlong(Vector3.zero, f):Inverse()
end
local function WW(cf) -- ustawienie bryły w scenie → ustawienie na boisku
	if not prz then return cf end
	local p = cf.Position
	return CF(PP(p)) * obrot(p) * cf.Rotation
end
local function wektor(p, d) -- prędkość w punkcie p
	if not prz then return d end
	return (PP(p + d * 0.02) - PP(p - d * 0.02)) / 0.04
end
-- x: { A, B, F, D } — przesunięcie do gracza, piłka przy kopnięciu, kierunek strzału, długość drogi; nil wyłącza
function Klocki.przeloz(x) prz = x end
function Klocki.kameraSceny(p, kcf) -- gdzie stoi kamera, gdy patrzeć na nią z układu sceny w okolicy punktu p
	if not prz then return kcf end
	return CF(p) * obrot(p):Inverse() * CF(-PP(p)) * kcf
end
Klocki.P, Klocki.W = PP, WW

---------------------------------------------------------------- wstęgi i smugi (Beam)
local function nowyBeam(o, a0, a1, c0, c1, z, dysk, tex)
	local b = Instance.new("Beam")
	b.Attachment0, b.Attachment1 = a0, a1
	b.FaceCamera = true
	b.LightEmission, b.LightInfluence = 1, 0
	b.Texture = tex or MIEKKA
	b.TextureSpeed = 0
	if dysk then
		b.TextureMode, b.TextureLength = Enum.TextureMode.Stretch, 1
	else
		b.TextureMode, b.TextureLength = Enum.TextureMode.Wrap, 1000
		b:SetTextureOffset(0.5)
	end
	b.Color = ColorSequence.new(c0, c1)
	b.ZOffset = z or 0
	b.Enabled = false
	b.Parent = o
	return b
end
-- W Play przesunięcie tekstury ginie przy wyłączeniu wstęgi, więc ustawiamy je przy każdym włączeniu.
local function wlacz(b)
	if b.Enabled then return end
	b.Enabled = true
	if b.TextureMode == Enum.TextureMode.Wrap then b:SetTextureOffset(0.5) end
end
local function zaczep(o)
	local a = Instance.new("Attachment")
	a.Parent = o
	return a
end

-- Łańcuch krzywych Béziera ze wspólnymi stycznymi: gładka wstęga przez dowolną krzywą f(s).
local kameraPoz = V3(0, 10, 30) -- prawdziwa kamera
local kameraSc = kameraPoz -- ta sama kamera w układzie sceny (różni się tylko po przełożeniu na boisko)
local Wstega = {}
Wstega.__index = Wstega
function Wstega.nowa(o, n, warstwy, plaska)
	local w = setmetatable({ n = n, at = {}, warstwy = {}, plaska = plaska, wl = false }, Wstega)
	for i = 0, n do w.at[i] = zaczep(o) end
	for _, d in warstwy do
		local seg = {}
		for i = 1, n do
			local c0 = d.k0:Lerp(d.k1 or d.k0, (i - 1) / n)
			local c1 = d.k0:Lerp(d.k1 or d.k0, i / n)
			local b = nowyBeam(o, w.at[i - 1], w.at[i], c0, c1, d.z)
			b.Segments = 12
			b.FaceCamera = false -- szerokość liczymy sami, żeby sąsiednie odcinki stykały się bez klinów
			b.Brightness = d.j or 1
			b.LightEmission = d.le or 1 -- poniżej 1 barwa bardziej kryje i nie miesza się z tłem
			seg[i] = b
		end
		table.insert(w.warstwy, { seg = seg, w = d.w, a = d.a or 1 })
	end
	return w
end
function Wstega:schowaj()
	if not self.wl then return end
	self.wl = false
	for _, d in self.warstwy do for _, b in d.seg do b.Enabled = false end end
end
-- f(s) → pozycja; g(s) → szerokość, krycie
function Wstega:pokaz(f0, g)
	local n, e = self.n, 0.004
	local f = if prz then function(s) return PP(f0(s)) end else f0
	local dl, sz, kr = {}, {}, {}
	local najw = 0
	for i = 0, n do
		local s = i / n
		local d = (f(s + e) - f(s - e)) / (2 * e)
		local m = d.Magnitude
		local x = if m > 1e-4 then d / m else Vector3.xAxis
		local y
		if self.plaska then
			y = Vector3.yAxis:Cross(x).Unit
		else
			y = (kameraPoz - f(s)):Cross(x)
			y = if y.Magnitude > 1e-3 then y.Unit else Vector3.yAxis
		end
		self.at[i].CFrame = CFrame.fromMatrix(f(s), x, y)
		dl[i] = m / (3 * n)
		sz[i], kr[i] = g(s)
		najw = max(najw, kr[i])
	end
	if najw < 0.004 then return self:schowaj() end
	self.wl = true
	for _, d in self.warstwy do
		for i, b in d.seg do
			local a0, a1 = min(1, kr[i - 1] * d.a), min(1, kr[i] * d.a)
			if a0 < 0.004 and a1 < 0.004 then
				b.Enabled = false
			else
				b.CurveSize0, b.CurveSize1 = dl[i - 1], dl[i]
				b.Width0, b.Width1 = sz[i - 1] * d.w, sz[i] * d.w
				b.Transparency = NumberSequence.new(1 - a0, 1 - a1)
				wlacz(b)
			end
		end
	end
end

local Smuga = {}
Smuga.__index = Smuga
function Smuga.nowa(o, c0, c1, z, dysk, jasnosc, tex)
	local a0, a1 = zaczep(o), zaczep(o)
	local b = nowyBeam(o, a0, a1, c0, c1, z, dysk, tex)
	b.Segments = 10
	b.Brightness = jasnosc or 1
	return setmetatable({ a0 = a0, a1 = a1, b = b }, Smuga)
end
function Smuga:schowaj() if self.b.Enabled then self.b.Enabled = false end end
-- d0, d1: prędkości na końcach (wygięcie toru)
function Smuga:pokaz(p0, p1, w0, w1, k0, k1, d0, d1)
	if prz then
		if d0 then d0, d1 = wektor(p0, d0), wektor(p1, d1) end
		p0, p1 = PP(p0), PP(p1)
	end
	self:_pokaz(p0, p1, w0, w1, k0, k1, d0, d1)
end
function Smuga:_pokaz(p0, p1, w0, w1, k0, k1, d0, d1)
	if (k0 < 0.004 and k1 < 0.004) or (p1 - p0).Magnitude < 0.01 then return self:schowaj() end
	local b = self.b
	if d0 then
		local m0, m1 = d0.Magnitude, d1.Magnitude
		self.a0.CFrame = if m0 > 1e-3 then CFrame.lookAlong(p0, d0) * CFrame.Angles(0, pi / 2, 0) else CF(p0)
		self.a1.CFrame = if m1 > 1e-3 then CFrame.lookAlong(p1, d1) * CFrame.Angles(0, pi / 2, 0) else CF(p1)
		b.CurveSize0, b.CurveSize1 = m0 / 3, m1 / 3
	else
		self.a0.CFrame, self.a1.CFrame = CF(p0), CF(p1)
	end
	b.Width0, b.Width1 = w0, w1
	b.Transparency = NumberSequence.new(1 - min(k0, 1), 1 - min(k1, 1))
	wlacz(b)
end
function Smuga:dysk(p, prawo, r, k)
	if prz then p, prawo = PP(p), obrot(p) * prawo end -- przekłada się środek, tarcza zostaje okrągła
	self:naBoisku(p, prawo, r, k)
end
function Smuga:naBoisku(p, prawo, r, k) self:_pokaz(p - prawo * r, p + prawo * r, 2 * r, 2 * r, k, k) end -- punkt już przełożony

-- Edytowalnych siatek może być u gracza naraz tylko kilka (pomiar w Play: 8), dlatego wszyscy biorą je z tej kolejki.
-- Miejsce zwalnia czesc() albo zywa(). Po 4 s czekania siatka i tak powstaje, żeby dwie budowy nie zablokowały się nawzajem.
shared.C11Siatki = shared.C11Siatki or {} -- wspólne także dla kopii modułów, które robi Skladanka
local otwarte, ILE_NARAZ = shared.C11Siatki, 5
local function wolne()
	local n = 0
	for em, od in otwarte do if os.clock() - od > 6 then otwarte[em] = nil else n += 1 end end
	return n < ILE_NARAZ
end
function Klocki.siatka()
	local od = os.clock()
	while not wolne() and os.clock() - od < 4 do task.wait() end
	local em = AssetService:CreateEditableMesh()
	while not em and os.clock() - od < 12 do -- pamięć zwalnia się przy sprzątaniu
		task.wait(0.1)
		em = AssetService:CreateEditableMesh()
	end
	assert(em, "za mało pamięci na siatkę")
	otwarte[em] = os.clock()
	return em
end
-- Niewidoczne naroża: środek siatki zostaje w zerze, a rozmiar jest stały.
function Klocki.naroza(em, r)
	local k = em:AddColor(Color3.new(), 0)
	for _, z in { -r, r } do -- po jednym trójkącie o zerowym polu w obu narożnikach: jeden długi było widać jako czarną kreskę
		local p = V3(z, z, z)
		em:SetFaceColors(em:AddTriangle(em:AddVertex(p), em:AddVertex(p), em:AddVertex(p)), { k, k, k })
	end
end
-- Siatka, której wierzchołki ruszamy w trakcie: kopia o stałym rozmiarze (te same numery, dużo mniej pamięci).
function Klocki.zywa(em)
	local kopia = AssetService:CreateEditableMeshAsync(Content.fromObject(em), { FixedSize = true })
	otwarte[em] = nil
	assert(kopia, "za mało pamięci na żywą siatkę")
	em:Destroy()
	return kopia
end
function Klocki.czesc(em, material, przezr, zywa)
	local zrodlo
	if zywa then
		zrodlo = Content.fromObject(em)
	else
		-- Limit pamięci EditableMesh u gracza jest mały (w Studio w Edit nie działa, więc błąd widać dopiero w Play).
		-- Siatka, która się nie zmienia, przechodzi na zwykłą zawartość, a edytowalna kopia jest zwalniana.
		local wynik, zawartosc = AssetService:CreateDataModelContentAsync(Content.fromObject(em))
		otwarte[em] = nil
		assert(wynik == Enum.CreateContentResult.Success, "siatka: " .. tostring(wynik))
		em:Destroy()
		zrodlo = zawartosc
	end
	local m = AssetService:CreateMeshPartAsync(zrodlo)
	m.Anchored, m.CanCollide, m.CanTouch, m.CanQuery, m.CastShadow = true, false, false, false, false
	m.Material, m.Transparency = material, przezr
	m.Color = Color3.new(1, 1, 1)
	return m
end


---------------------------------------------------------------- pioruny
-- Wszystkie pioruny efektu to jedna siatka Neon: każdy ma swój kawałek, a co klatkę ruszamy tylko te widoczne.
local Siec = {}
Siec.__index = Siec
local Piorun = {}
Piorun.__index = Piorun
local BOK = { -1, -0.30, 0, 0.30, 1 }
local KRYCIE = { 0, 0.62, 1, 0.62, 0 }
local PROFIL = { bok = BOK, kr = KRYCIE }
-- `prz`: gdzie leży środek części. Przezroczyste siatki rysują się od najdalszego środka, więc dalszy środek = ogień za łapą.
function Siec.nowa(polowa, prz)
	local em = AssetService:CreateEditableMesh()
	Klocki.naroza(em, polowa)
	return setmetatable({ em = em, lista = {}, prz = prz or Vector3.zero }, Siec)
end
function Siec:piorun(n, poswiata, rdzen, ziemia, profil, koniec) -- koniec: barwa, w którą język przechodzi ku czubkowi
	local pocz, sr = poswiata, rdzen
	local em = self.em
	local p = setmetatable({ em = em, n = n, v = {}, k = {}, wl = false, prz = self.prz, ziemia = ziemia, profil = profil or PROFIL }, Piorun)
	for i = 0, n do
		p.v[i], p.k[i] = {}, {}
		if koniec then poswiata, rdzen = pocz:Lerp(koniec, (i / n) ^ 0.8), sr:Lerp(koniec, 0.85 * (i / n) ^ 1.3) end
		for j = 1, 5 do
			p.v[i][j] = em:AddVertex(V3(i * 0.01, j * 0.01, 0))
			p.k[i][j] = em:AddColor(if j == 3 then rdzen elseif j == 2 or j == 4 then poswiata:Lerp(rdzen, if profil then profil.mieszaj else 0.35) else poswiata, 0)
		end
	end
	-- tylko przednia strona: wstęga i tak zawsze patrzy w kamerę (limit siatki to 20 tys. trójkątów)
	for i = 0, n - 1 do
		for j = 1, 4 do
			local a, b, c, d = p.v[i][j], p.v[i + 1][j], p.v[i][j + 1], p.v[i + 1][j + 1]
			local ka, kb, kc, kd = p.k[i][j], p.k[i + 1][j], p.k[i][j + 1], p.k[i + 1][j + 1]
			em:SetFaceColors(em:AddTriangle(a, b, c), { ka, kb, kc })
			em:SetFaceColors(em:AddTriangle(b, d, c), { kb, kd, kc })
		end
	end
	table.insert(self.lista, p)
	return p
end
function Siec:gotowe(nazwa, dom)
	self.em = Klocki.zywa(self.em)
	for _, p in self.lista do p.em = self.em end
	local m = Klocki.czesc(self.em, Enum.Material.Neon, 0.02, true)
	m.Name, m.CFrame, m.Parent = nazwa, CF(self.prz), dom
	return m
end
function Piorun:schowaj()
	if not self.wl then return end
	self.wl = false
	for i = 0, self.n do for j = 2, 4 do self.em:SetColorAlpha(self.k[i][j], 0) end end
end
-- pkt[0..n], szerokość, krycie(s)
function Piorun:pokaz(pkt, szer, krycie)
	self.wl = true
	local n, em = self.n, self.em
	local BK, KR = self.profil.bok, self.profil.kr
	if prz then
		local q = {}
		for i = 0, n do q[i] = PP(pkt[i]) end
		pkt = q
	end
	for i = 0, n do
		local p = pkt[i]
		local st = pkt[min(n, i + 1)] - pkt[max(0, i - 1)]
		local bok = if self.ziemia then Vector3.yAxis:Cross(st) else (kameraPoz - p):Cross(st)
		bok = if bok.Magnitude > 1e-4 then bok.Unit else Vector3.xAxis
		local s = i / n
		local k, zw = krycie(s)
		local w = szer * (zw or 1) * (if self.pelny then 1 else (0.35 + 0.65 * gladko(0, 0.12, s)) * (0.12 + 0.88 * (1 - gladko(0.72, 1, s)))) -- ostre końce
		for j = 1, 5 do
			em:SetPosition(self.v[i][j], p + bok * (BK[j] * w) - self.prz)
			if j > 1 and j < 5 then em:SetColorAlpha(self.k[i][j], min(1, KR[j] * k)) end
		end
	end
end
-- Szum o trzech wielkościach załamań: duże zakręty, średnie i drobne. Równy zygzak wygląda jak piła.
-- `okres` > 0 zamyka szum w okrąg (liczba punktów podzielna przez 4).
function Klocki.szumPioruna(i, id, okres)
	local function wezel(krok, ziarno)
		local a = i // krok
		local f = i / krok - a
		local b = a + 1
		if okres and okres > 0 then a, b = a % (okres // krok), b % (okres // krok) end
		return mix(los(a, id + ziarno), los(b, id + ziarno), f) * 2 - 1
	end
	return 0.95 * wezel(4, 0.11) + 0.62 * wezel(2, 0.37) + 0.42 * wezel(1, 0.73)
end
-- Łamana od A do B. Kształt jest stały dla numeru, a z czasem tylko płynnie faluje, więc piorun nie migocze.
function Klocki.zygzak(A, B, id, amp, t, n)
	local d = B - A
	local kier = d.Unit
	local u = kier:Cross(kameraSc - (A + B) / 2)
	u = if u.Magnitude > 1e-3 then u.Unit else Vector3.xAxis
	local w = kier:Cross(u)
	local luk = (los(id, 9.1) - 0.5) * 1.8
	local pkt = {}
	for i = 0, n do
		local s = if i == 0 or i == n then i / n else (i + (los(i, id + 0.7) - 0.5) * 0.8) / n
		local e = sin(pi * s) ^ 0.55
		local a = los(i, id + 0.3)
		local x = (Klocki.szumPioruna(i, id) + 0.22 * sin(t * 7 + a * TAU)) * e + luk * 0.7 * sin(pi * s)
		local z = ((los(i, id + 0.5) - 0.5) * 1.6 + 0.3 * sin(t * 6 + a * 9)) * e
		pkt[i] = A + d * s + u * (x * amp) + w * (z * amp)
	end
	return pkt
end

function Klocki.kamera(p, sc) kameraPoz, kameraSc = p, sc or p end
function Klocki.gdzieKamera() return kameraPoz end
-- Przejście między dwiema postaciami o tych samych częściach (kotek z boiska ↔ kotek ze skilla): zapis póz i płynne przeniknięcie.
function Klocki.pozy(kot)
	local w = {}
	w.n, w.kosci = #kot.cz, {}
	for i, c in kot.cz do w[i], w.kosci[c.k] = c.m.CFrame, c.m.CFrame end
	for q, k in kot.konce or {} do
		w["k" .. q] = {}
		for i, p in k.cz do w["k" .. q][i] = p.CFrame end
	end
	return w
end
function Klocki.przenikaj(kot, od, x) -- x: 0 poza zapisana, 1 obecna
	local tenSam = od.n == #kot.cz -- inny strój ma inne siatki, ale te same kości
	for i, c in kot.cz do
		local z = if tenSam then od[i] else od.kosci[c.k]
		if z then c.m.CFrame = z:Lerp(c.m.CFrame, x) end
	end
	for q, k in kot.konce or {} do
		local z = od["k" .. q]
		if z then for i, p in k.cz do if z[i] then p.CFrame = z[i]:Lerp(p.CFrame, x) end end end
	end
end
Klocki.gladko, Klocki.udzial, Klocki.wyjscie, Klocki.sprezyscie, Klocki.mix, Klocki.los, Klocki.klucze = gladko, udzial, wyjscie, sprezyscie, mix, los, klucze
Klocki.Wstega, Klocki.Smuga, Klocki.Siec, Klocki.zaczep = Wstega, Smuga, Siec, zaczep
return Klocki
