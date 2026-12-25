-- Dźwięk strzałów, boiska i okien. Skille grają z wgranego nagrania „Kotki” (swiat/strzaly_dzwiek/arkusz.json) kawałkami w normalnej
-- wysokości: scena w grze biegnie nierówno (Tempo), więc każdy kawałek jest przypięty jedną chwilą sceny (kopnięcie, uderzenie, gol),
-- a między kawałkami jest krótkie przenikanie. Zwykły strzał i zwykły bramkarz grają z dźwięków wbudowanych w Roblox.
--   D.przygotuj(atak, obrona, gol, tempo)   układa plan;  D.graj(g) — g to czas GRY, co klatkę;  D.cisza()
--   D.poziom(i), D.dotyk(siła), D.kop(siła), D.kup(), D.litera(i), D.kapsula("drga" | "otwarcie" | "tasma" | "wynik")
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")
local D = {}
local KOTKI = "rbxassetid://98242704767304"

---------------------------------------------------------------- nagranie: gdzie co jest
-- ścieżki strzelców: początek w pliku; dalej chwile w ścieżce: okrzyk (od, do), kopnięcie, skąd brać dźwięk lotu, piłka w siatce;
-- swist: o ile głośniej gra lot
local STRZELEC = {
	dzwiek = { p = 0, nazwa = { 1.51, 2.66 }, kop = 3.00, lot = 3.14, gol = 4.15, swist = 1.5 },
	zycia = { p = 9.4, nazwa = { 2.29, 3.42 }, kop = 3.60, lot = 4.05, gol = 5.10 },
	smok = { p = 20.2, nazwa = { 1.98, 3.20 }, kop = 3.70, lot = 4.65, gol = 5.70 },
	czas = { p = 31.6, nazwa = { 2.16, 3.14 }, kop = 4.12, lot = 4.30, gol = 5.17 },
	klebek = { p = 0, kop = 3.00, lot = 3.14, gol = 4.15, swist = 1.5 }, -- włóczka czeka na wgranie: na razie bez okrzyku, z kryształowym kopnięciem
}
-- całe pojedynki w czasie sceny: { obronił, gol }; glos: do kiedy bramkarz wykrzykuje nazwę (jego okrzyk zaczyna się przy klaśnięciu)
local BRAMKARZ = {
	twierdza = { Obrona = 43.6, Gol = 60.6, glos = 3.88 }, fala = { Obrona = 77.6, Gol = 94.6, glos = 3.92 },
	tytan = { Obrona = 43.6, Gol = 60.6 }, -- karton czeka na wgranie: uderzenia i plansze z pierwszego pojedynku, bez okrzyku
	zwykla = { Obrona = 43.6, Gol = 43.6 }, -- tylko uderzenie i plansze
}
local PELNE = { smok = { "twierdza", 1.34, 2.36 }, zycia = { "fala", 1.18, 2.38 } } -- pary nagrane razem i okrzyk strzelca w tym nagraniu
local MIAU = { 9.4, 6.10, 7.00, sila = 1.5 } -- strzelec się cieszy: początek ścieżki, od, do
-- chwile sceny (Czas.luau), takie same w nagraniu i w każdej dłuższej parze
local KL, U1, KON, ZDERZENIE, PEK, KR, U2, LAP = 2.45, 3.10, 5.00, 6.12, 10.35, 10.92, 11.32, 11.70

---------------------------------------------------------------- plan
-- kawałek: gra od `od` do `do_` (czas gry), zaczyna w pliku od `z`, głośność `sila`, narasta `wej`, po `do_` cichnie przez `wyj`
-- stuk: w chwili `g` wbudowany dźwięk `co` (patrz PULE)
function D.plan(atak, obrona, gol, tempo)
	local kawalki, stuki = {}, {}
	local gra, KONIEC = tempo.gra, tempo.KONIEC
	local function stuk(g, co, sila, szybkosc, od, dl)
		table.insert(stuki, { g = g, co = co, sila = sila, szybkosc = szybkosc or 1, od = od or 0, dl = dl })
	end
	local function kopniecie(g, sila)
		stuk(g, "kop", 7 * sila, 1.15)
		stuk(g, "huk", 0.34 * sila, 2.3, 0.04, 0.16)
	end
	local function siatka(g)
		stuk(g, "woda", 0.55, 2.4, 0.08, 0.30) -- krótki szum sznurka, nie plusk
		stuk(g + 0.02, "kop", 5, 0.75)
	end
	local function dzwonki(g, wesolo)
		for i, w in if wesolo then { 1, 1.26, 1.5, 2 } else { 1, 0.84, 0.67 } do stuk(g + 0.085 * (i - 1), "ton", 0.42, w) end
	end
	local s, b = STRZELEC[atak], BRAMKARZ[obrona]

	-- kawałek pliku od `r1` do `r2`, w którym chwila `r` wypada dokładnie w chwili gry `g`
	local function gram(p, g, r, r1, r2, o)
		o = o or {}
		local od, do_, wyj = g + r1 - r, g + r2 - r, o.wyj or 0.10
		if do_ + wyj > KONIEC - 0.05 then
			wyj = 0.40
			do_ = KONIEC - 0.05 - wyj
		end
		if od < 0 then od, r1 = 0, r1 - od end
		if do_ - od < 0.05 then return end
		table.insert(kawalki, { od = od, do_ = do_, z = p + r1, sila = o.sila or 1, wej = o.wej or 0.05, wyj = wyj })
	end
	if not s and obrona == "zwykla" then -- zwykły strzał kontra zwykły bramkarz: krótka scena, same dźwięki wbudowane
		local kop, reka = tempo.LOT[1], tempo.LOT[2]
		for i, x in { 0.72, 0.48, 0.24 } do if kop > x then stuk(kop - x, "krok", 2 + 0.5 * i, 1.1, 0.6 * (i - 1), 0.12) end end
		kopniecie(kop, 1)
		stuk(kop + 0.03, "swist", 7, 1.9, 0.5, reka - kop - 0.1)
		stuk(reka - 0.42, "skok", 3.5, 0.9) -- bramkarz się wybija
		if gol then
			siatka(tempo.BRAMKA)
			dzwonki(tempo.NAPIS, true)
			gram(MIAU[1], tempo.NAPIS + 0.45, MIAU[2], MIAU[2], MIAU[3], MIAU)
		else
			stuk(reka, "kop", 9, 1.5) -- piłka w rękawicach
			stuk(reka, "huk", 0.45, 2.8, 0.04, 0.12)
			dzwonki(tempo.NAPIS, false)
			gram(b.Obrona, tempo.NAPIS + 0.45, LAP + 1.29, LAP + 1.29, LAP + 1.90)
		end
		stuk(reka + 0.62, "kop", 5, 0.7) -- spada na trawę
		return kawalki, stuki
	end

	local p = b[if gol then "Gol" else "Obrona"]
	local pelne = PELNE[atak]
	local razem = pelne ~= nil and pelne[1] == obrona
	local gZD, gPEK = gra(ZDERZENIE), gra(PEK)

	-- okrzyk strzelca
	if razem then
		gram(p, 0.02, pelne[2], pelne[2], pelne[3])
	elseif s and s.nazwa then
		gram(s.p, 0.02, s.nazwa[1], s.nazwa[1], s.nazwa[2])
	else
		for i, x in { 1.35, 1.0, 0.68, 0.36 } do stuk(gra(U1) - x, "krok", 1.6 + 0.5 * i, 1.1, 0.6 * (i - 1), 0.12) end
	end
	if razem then
		gram(p, gra(U1), U1, KL - 0.03, U1 + gZD - 0.05 - gra(U1)) -- klaśnięcie, okrzyk bramkarza, kopnięcie, lot i uderzenie jednym ciągiem
	else
		if b.glos then -- okrzyk bramkarza; samo kopnięcie wycięte, bo w nagraniu należy do innego strzelca
			gram(p, gra(U1), U1, KL - 0.03, U1 - 0.05, { wyj = 0.05 })
			gram(p, gra(U1), U1, U1 + 0.15, b.glos, { wej = 0.04, wyj = 0.15 })
		else
			stuk(gra(KL), "kop", 7, 1.35)
			stuk(gra(KL), "huk", 0.22, 3, 0.04, 0.10)
		end
		if s then
			gram(s.p, gra(U1), s.kop, s.kop - 0.35, s.kop + 1.02, { sila = if b.glos then 0.8 else 1, wej = 0.15, wyj = 0.15 })
			gram(s.p, gra(KON), s.gol - 0.02, s.lot, s.gol - 0.06, { sila = s.swist or 0.9, wej = 0.15, wyj = 0.06 })
		else
			kopniecie(gra(U1), 1)
			stuk(gra(U1) + 0.03, "swist", 7, 1.7, 0.5, gra(KON) - gra(U1) - 0.1)
		end
		gram(p, gra(KON), KON, KON - 0.04, KON + gZD - 0.05 - gra(KON), { wej = 0.03 })
	end
	-- plansze i siłowanie: zderzenie, potem od razu ostatni zryw i pęknięcie (środek nagrania to samo tykanie)
	local zryw = gPEK - 0.56
	gram(p, gZD, ZDERZENIE, ZDERZENIE - 0.05, ZDERZENIE + zryw - gZD, { wyj = 0.15 })
	gram(p, gPEK, PEK, PEK - 0.56, PEK + gra(if gol then KR else LAP - 0.75) - 0.05 - gPEK)
	-- wynik
	if gol then
		if obrona ~= "zwykla" then gram(p, gra(U2), U2, KR - 0.05, if razem then 99 else U2 - 0.04) else stuk(gra(KR), "kop", 8, 0.8) end
		if s and not razem then
			gram(s.p, gra(U2), s.gol, s.gol - 0.04, s.gol + 2.6, { wej = 0.03 })
		elseif not s then
			siatka(gra(U2))
			dzwonki(tempo.NAPIS, true)
			gram(MIAU[1], tempo.NAPIS + 0.45, MIAU[2], MIAU[2], MIAU[3], MIAU)
		end
	elseif obrona == "zwykla" then
		stuk(gra(LAP) - 0.62, "skok", 4, 0.9) -- piłka odbita w górę, bramkarz skacze po nią
		stuk(gra(LAP) - 0.58, "swist", 9, 2.2, 0.5, 0.5)
		gram(p, gra(LAP), LAP, LAP - 0.04, LAP + 0.65, { wej = 0.03, wyj = 0.25 }) -- piłka w rękawicach i napis, bez deszczu monet
		gram(p, gra(LAP), LAP, LAP + 1.29, LAP + 1.90) -- zadowolony bramkarz
	else
		gram(p, gra(LAP), LAP, LAP - 0.75, 99)
	end
	table.sort(kawalki, function(x, y) return x.od < y.od end)
	return kawalki, stuki
end
function D.obwiednia(k, g) -- głośność kawałka w chwili gry g
	if g < k.od or g >= k.do_ + k.wyj then return 0 end
	return k.sila * math.min(1, (g - k.od) / k.wej + 0.15) * (if g > k.do_ then math.cos((g - k.do_) / k.wyj * math.pi / 2) else 1)
end

---------------------------------------------------------------- odtwarzacze
local wyjscie = Instance.new("AudioDeviceOutput")
wyjscie.Name, wyjscie.Parent = "WyjscieGry", SoundService
local ogranicznik, przewod = Instance.new("AudioLimiter"), Instance.new("Wire") -- kilka dźwięków naraz nie może przesterować telefonu
ogranicznik.Name, ogranicznik.Parent = "OgranicznikGry", SoundService
przewod.SourceInstance, przewod.TargetInstance, przewod.Parent = ogranicznik, wyjscie, ogranicznik
local function odtwarzacz(nazwa, numer)
	local g, k = Instance.new("AudioPlayer"), Instance.new("Wire")
	g.Name, g.Asset, g.Volume = nazwa, numer, 0
	k.SourceInstance, k.TargetInstance = g, ogranicznik
	g.Parent, k.Parent = SoundService, g
	return g
end
local glosy = {} -- nagranie skilli: kawałki zachodzą na siebie, więc gra kilka odtwarzaczy na zmianę
for i = 1, 4 do glosy[i] = { a = odtwarzacz("Pojedynek" .. i, KOTKI), poprawka = 0 } end
local PULE = { -- wbudowane: nazwa → plik i ile naraz
	kop = { "action_jump_land.mp3", 3 }, krok = { "action_footsteps_plastic.mp3", 3 }, skok = { "action_jump.mp3", 2 }, ton = { "volume_slider.ogg", 5 },
	swist = { "action_falling.ogg", 1 }, huk = { "impact_explosion_03.mp3", 2 }, woda = { "impact_water.mp3", 1 },
}
for nazwa, d in PULE do
	local p = { nr = 0 }
	for i = 1, d[2] do p[i] = { a = odtwarzacz(nazwa .. i, "rbxasset://sounds/" .. d[1]), bilet = 0 } end
	PULE[nazwa] = p
end
local function wycisz(o, czas) -- krótkie ściszenie zamiast ucięcia, żeby nie trzasnęło
	o.bilet += 1
	local moj = o.bilet
	o.sciszanie = TweenService:Create(o.a, TweenInfo.new(czas), { Volume = 0 })
	o.sciszanie:Play()
	task.delay(czas + 0.02, function() if o.bilet == moj then o.a:Stop() end end)
end
local function zagraj(co, sila, szybkosc, od, dl)
	local p = PULE[co]
	p.nr = p.nr % #p + 1
	local o = p[p.nr]
	if not o.a.IsReady then return end
	o.bilet += 1
	local moj = o.bilet
	if o.sciszanie then o.sciszanie:Cancel() end
	o.a.Volume, o.a.PlaybackSpeed, o.a.TimePosition = sila, szybkosc or 1, od or 0
	o.a:Play()
	if dl then task.delay(dl, function() if o.bilet == moj then wycisz(o, 0.08) end end) end
end

---------------------------------------------------------------- granie
local kawalki, stuki, teraz, ruch = nil, nil, 0, 0
local WYPRZEDZENIE = 0.05 -- tyle trwa, zanim odtwarzacz ruszy
function D.przygotuj(atak, obrona, gol, tempo)
	D.cisza()
	local k, s = D.plan(atak, obrona, gol, tempo)
	local wolny = table.create(#glosy, -1)
	for _, x in k do -- każdy kawałek dostaje odtwarzacz, który już skończył poprzedni
		local n = 1
		for i, w in wolny do if w < wolny[n] then n = i end end
		x.glos, wolny[n] = n, x.do_ + x.wyj + 0.05
	end
	for _, o in glosy do
		o.a:Stop()
		o.ma = nil
	end
	kawalki, stuki, teraz, ruch = k, s, -0.001, os.clock()
end
function D.slychac(g) -- czy w tej chwili gra nagranie
	for _, k in kawalki or {} do
		local o = glosy[k.glos]
		if D.obwiednia(k, g) > 0 and o.ma == k and o.a.IsPlaying then return true end
	end
	return false
end
function D.graj(g)
	if not kawalki then return end
	local zegar = os.clock()
	if g == teraz then -- scena czeka na serwer: nagranie też
		if zegar - ruch > 0.12 then
			for _, o in glosy do if o.ma then o.a:Stop() end end
		end
		return
	end
	for _, z in stuki do
		if z.g > teraz and z.g <= g and g - z.g < 0.3 then zagraj(z.co, z.sila, z.szybkosc, z.od, z.dl) end
	end
	teraz, ruch = g, zegar
	for _, k in kawalki do
		local o = glosy[k.glos]
		if g >= k.od and g < k.do_ + k.wyj then
			if o.a.IsReady then
				o.a.Volume = D.obwiednia(k, g)
				local ma = k.z + g - k.od + WYPRZEDZENIE
				if o.ma ~= k or not o.a.IsPlaying then
					o.a.TimePosition = ma
					o.a:Play()
					o.ma, o.poprawka = k, zegar
				elseif math.abs(o.a.TimePosition - ma) > 0.09 and zegar - o.poprawka > 0.5 then
					o.a.TimePosition, o.poprawka = ma, zegar
				end
			end
		elseif o.ma == k then
			o.a:Stop()
			o.ma = nil
		end
	end
end
function D.cisza()
	kawalki, stuki = nil, nil
	for _, o in glosy do
		if o.a.IsPlaying then
			o.a.Volume = 0
			o.a:Stop()
		end
		o.ma = nil
	end
	if PULE.swist[1].a.IsPlaying then wycisz(PULE.swist[1], 0.05) end
end

---------------------------------------------------------------- boisko
function D.poziom(i) -- nowy poziom mocy: ten sam dźwięk coraz wyżej
	zagraj("ton", 0.8, 0.8 + 0.3 * i)
end
local noga = 0
function D.dotyk(sila) -- łapa trąca piłkę: jeden z czterech kroków w nagraniu, trochę inna wysokość
	noga = noga % 4 + 1
	zagraj("krok", 0.9 * sila, 0.85 + 0.2 * math.random(), 0.6 * (noga - 1), 0.12)
end
function D.kop(sila) -- mocne kopnięcie: trening, wykop obrońcy
	zagraj("kop", 6 * sila, 1.15 + 0.2 * math.random())
	zagraj("huk", 0.25 * sila, 2.4, 0.04, 0.14)
end

---------------------------------------------------------------- okna
local GAMA = { 1, 1.125, 1.26, 1.5, 1.68, 2 } -- pentatonika: dowolna kolejność brzmi zgodnie
local function nuty(sila, odstep, ...)
	for i, w in { ... } do task.delay(odstep * (i - 1), zagraj, "ton", sila, w) end
end
function D.kup() -- zakup: brzdęk i dwie nuty w górę
	zagraj("krok", 1.6, 1.8, 0, 0.1)
	nuty(0.55, 0.08, 1.5, 2, 2.52)
end
function D.litera(i) -- kolejna litera w notatniku: cicho, każda na innej nucie
	zagraj("ton", 0.16, 1.5 * GAMA[(math.max(1, i or 1) * 2 - 1) % #GAMA + 1], 0, 0.09)
end
function D.kapsula(co)
	if co == "drga" then
		zagraj("krok", 2.2, 0.8 + 0.25 * math.random(), 0, 0.12)
	elseif co == "otwarcie" then
		zagraj("huk", 0.4, 1.8, 0.04, 0.5)
		nuty(0.5, 0.06, 1, 1.26, 1.5, 2, 2.52)
	elseif co == "tasma" then -- jedno tyknięcie przesuwającej się taśmy
		zagraj("ton", 0.22, 2.4, 0, 0.05)
	elseif co == "wynik" then
		nuty(0.6, 0.10, 1.26, 1.5, 2)
		task.delay(0.30, zagraj, "ton", 0.6, 2.52)
	end
end
return D
