-- Dźwięk strzałów, boiska i okien. Każdy skill i każda obrona ma własny tor nagrany od razu w czasie gry (swiat/strzaly_dzwiek/gra.py),
-- więc pojedynek to dwa tory puszczone raz, od początku do końca. W trakcie toru NIE zmieniamy TimePosition: samo przewinięcie
-- to 0,07–0,12 s ciszy (zmierzone 25.12.2026) i właśnie ono rwało słowa. Gdy scena rozjedzie się z dźwiękiem (długa klatka,
-- czekanie na serwer), drugi odtwarzacz rusza po cichu we właściwym miejscu i dopiero wtedy przejmuje tor.
-- Dopóki nagranie z torami nie jest wgrane (NAGRANIE puste) albo się nie wczyta, gra poprzednie nagranie KOTKI pocięte na kawałki, a gdy i jego
-- brak, dźwięki wbudowane w Roblox. Wgranie i wpisanie numeru: python swiat/strzaly_dzwiek/wgraj_gre.py. Zwykły strzał gra zawsze z wbudowanych.
--   D.przygotuj(atak, obrona, gol, tempo, za)   układa plan (za: za ile sekund ruszy scena, można pominąć);  D.graj(g) — g to czas GRY, co klatkę;  D.cisza()
--   D.poziom(i), D.dotyk(siła), D.kop(siła), D.kup(), D.litera(i), D.koniczynka(i), D.kapsula("drga" | "otwarcie" | "orb" | "tasma" | "wynik", klasa 1–5 | nil)
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")
local D = {}
local NAGRANIE = "" -- "rbxassetid://…" pliku crycket11_pojedynki.ogg; numer wpisuje wgraj_gre.py
local KOTKI = "rbxassetid://98242704767304" -- poprzednie nagranie: bez okrzyków włóczki i kartonu
local SILA = 1.15

---------------------------------------------------------------- nagranie: tor → początek i długość (drukuje gra.py, spis w swiat/strzaly_dzwiek/gra.json)
-- Tory są złożone pod obecne Tempo.luau i Czas.luau. Po ich zmianie trzeba złożyć i wgrać nowy plik; pilnuje tego swiat/strzaly_dzwiek/test_gry.py.
local TORY = {
	dzwiek_Obrona = { 0.4, 6.1 },
	zycia_Obrona = { 6.9, 6.1 },
	smok_Obrona = { 13.4, 6.1 },
	czas_Obrona = { 19.9, 6.1 },
	klebek_Obrona = { 26.4, 6.1 },
	twierdza_Obrona = { 32.9, 8.75 },
	fala_Obrona = { 42.05, 8.75 },
	tytan_Obrona = { 51.2, 8.75 },
	zwykla_Obrona = { 60.35, 8.75 },
	dzwiek_Gol = { 69.5, 8.45 },
	zycia_Gol = { 78.35, 8.45 },
	smok_Gol = { 87.2, 8.45 },
	czas_Gol = { 96.05, 8.45 },
	klebek_Gol = { 104.9, 8.45 },
	twierdza_Gol = { 113.75, 8.45 },
	fala_Gol = { 122.6, 8.45 },
	tytan_Gol = { 131.45, 8.45 },
	zwykla_Gol = { 140.3, 8.45 },
	miau = { 149.15, 1.6 },
	miau_br = { 151.15, 1.6 },
}
D.TORY = TORY

---------------------------------------------------------------- nagranie KOTKI (swiat/strzaly_dzwiek/arkusz.json): gdzie co jest
-- strzelec: początek ścieżki; okrzyk (od, do), kopnięcie, skąd brać dźwięk lotu, piłka w siatce; swist: o ile głośniej gra lot
local STRZELEC = {
	dzwiek = { p = 0, nazwa = { 1.51, 2.66 }, kop = 3.00, lot = 3.14, gol = 4.15, swist = 1.5 },
	zycia = { p = 9.4, nazwa = { 2.29, 3.42 }, kop = 3.60, lot = 4.05, gol = 5.10 },
	smok = { p = 20.2, nazwa = { 1.98, 3.20 }, kop = 3.70, lot = 4.65, gol = 5.70 },
	czas = { p = 31.6, nazwa = { 2.16, 3.14 }, kop = 4.12, lot = 4.30, gol = 5.17 },
	klebek = { p = 0, wstep = { 0.76, 1.44 }, kop = 3.00, lot = 3.14, gol = 4.15, swist = 1.5 }, -- pożyczone wejście planszy, kopnięcie i lot, bez okrzyku
}
-- bramkarz: pojedynek w czasie sceny { obronił, gol }; glos: do kiedy woła nazwę (zaczyna przy klaśnięciu)
local BRAMKARZ = {
	twierdza = { Obrona = 43.6, Gol = 60.6, glos = 3.88 }, fala = { Obrona = 77.6, Gol = 94.6, glos = 3.92 },
	tytan = { Obrona = 43.6, Gol = 60.6 }, zwykla = { Obrona = 43.6, Gol = 43.6 }, -- pożyczone uderzenia i plansze, bez okrzyku
}
local PELNE = { smok = { "twierdza", 1.34, 2.36 }, zycia = { "fala", 1.18, 2.38 } } -- pary nagrane razem i okrzyk strzelca w tym nagraniu
local KL, U1, KON, ZDERZENIE, PEK, KR, U2, LAP = 2.45, 3.10, 5.00, 6.12, 10.35, 10.92, 11.32, 11.70 -- chwile sceny (Czas.luau), takie same w nagraniu

---------------------------------------------------------------- plan
-- kawałek: gra od chwili `od` do `do_` (czas gry), w pliku zaczyna się w `z`; kawałki z KOTKI mają też głośność `sila` oraz `wej` i `wyj`: narastanie i ściszenie po `do_`
-- stuk: w chwili `g` wbudowany dźwięk `co` (patrz PULE)
-- zrodlo: "tory" (domyślnie), "kotki" albo "wbudowane"
local kotki
function D.plan(atak, obrona, gol, tempo, zrodlo)
	zrodlo = zrodlo or "tory"
	local kawalki, stuki = {}, {}
	local gra = tempo.gra
	local wynik = if gol then "_Gol" else "_Obrona"
	local function stuk(g, co, sila, szybkosc, od, dl)
		table.insert(stuki, { g = g, co = co, sila = sila, szybkosc = szybkosc or 1, od = od or 0, dl = dl })
	end
	local function tor(nazwa, od)
		local t = TORY[nazwa]
		if t and zrodlo == "tory" then table.insert(kawalki, { od = od, do_ = math.min(od + t[2], tempo.KONIEC), z = t[1], nazwa = nazwa }) end
	end
	local function kopniecie(g)
		stuk(g, "kop", 7, 1.15)
		stuk(g, "huk", 0.34, 2.3, 0.04, 0.16)
	end
	local function siatka(g)
		stuk(g, "woda", 0.55, 2.4, 0.08, 0.30) -- krótki szum sznurka, nie plusk
		stuk(g + 0.02, "kop", 5, 0.75)
	end
	local function rekawice(g) -- piłka w rękawicach
		stuk(g, "kop", 9, 1.5)
		stuk(g, "huk", 0.45, 2.8, 0.04, 0.12)
	end
	local function dzwonki(g, wesolo)
		for i, w in if wesolo then { 1, 1.26, 1.5, 2 } else { 1, 0.84, 0.67 } do stuk(g + 0.085 * (i - 1), "ton", 0.42, w) end
	end
	local function kroki(g) for i, x in { 0.96, 0.72, 0.48, 0.24 } do if g > x then stuk(g - x, "krok", 1.8 + 0.5 * i, 1.1, 0.6 * (i - 1), 0.12) end end end

	-- kawałek nagrania KOTKI od `r1` do `r2`, w którym chwila `r` wypada dokładnie w chwili gry `g`
	local function gram(p, g, r, r1, r2, o)
		o = o or {}
		local od, do_, wyj = g + r1 - r, g + r2 - r, o.wyj or 0.10
		if do_ + wyj > tempo.KONIEC - 0.05 then
			wyj = 0.40
			do_ = tempo.KONIEC - 0.05 - wyj
		end
		if od < 0 then od, r1 = 0, r1 - od end
		if do_ - od > 0.05 then table.insert(kawalki, { od = od, do_ = do_, z = p + r1, sila = o.sila or 1, wej = o.wej or 0.05, wyj = wyj }) end
	end
	local function miau(nazwa, g)
		if zrodlo ~= "kotki" then tor(nazwa, g) elseif nazwa == "miau" then gram(9.4, g + 0.2, 6.10, 6.10, 7.00, { sila = 1.5 }) else gram(43.6, g + 0.15, 12.99, 12.99, 13.60) end
	end

	if tempo.SZYBKO then -- zwykły strzał kontra zwykły bramkarz: krótka scena, same dźwięki wbudowane i miauknięcie
		local kop, reka = tempo.LOT[1], tempo.LOT[2]
		kroki(kop)
		kopniecie(kop)
		stuk(kop + 0.03, "swist", 7, 1.9, 0.5, reka - kop - 0.1)
		stuk(reka - 0.42, "skok", 3.5, 0.9) -- bramkarz się wybija
		if gol then siatka(tempo.BRAMKA) else rekawice(reka) end
		dzwonki(tempo.NAPIS, gol)
		miau(if gol then "miau" else "miau_br", tempo.NAPIS + 0.30)
		stuk(reka + 0.62, "kop", 5, 0.7) -- spada na trawę
		return kawalki, stuki
	end

	if zrodlo == "kotki" then
		kotki(atak, obrona, gol, tempo, gram, stuk, kroki, kopniecie, siatka, rekawice, dzwonki, miau)
		return kawalki, stuki
	end
	tor(obrona .. wynik, 0)
	tor(atak .. wynik, 0)
	local kop, reka = tempo.LOT[1], tempo.LOT[2]
	if not TORY[atak .. wynik] or zrodlo ~= "tory" then -- strzelec bez własnego toru
		kroki(kop)
		kopniecie(kop)
		stuk(kop + 0.03, "swist", 7, 1.7, 0.5, reka - kop - 0.1)
		if gol then
			siatka(tempo.BRAMKA)
			dzwonki(tempo.NAPIS, true)
			miau("miau", tempo.NAPIS + 0.25)
		end
	end
	if not TORY[obrona .. wynik] or zrodlo ~= "tory" then -- obrona bez własnego toru: uderzenie, pęknięcie planszy, wynik
		stuk(gra(KL), "kop", 7, 1.35)
		rekawice(reka)
		stuk(gra(PEK), "huk", 0.6, 1.3, 0.04, 0.5)
		if not gol then
			rekawice(tempo.BRAMKA)
			dzwonki(tempo.NAPIS, false)
		end
	end
	return kawalki, stuki
end

-- skille z nagrania KOTKI: scena w grze biegnie nierówno (Tempo), więc każdy kawałek jest przypięty jedną chwilą sceny
function kotki(atak, obrona, gol, tempo, gram, stuk, kroki, kopniecie, siatka, rekawice, dzwonki, miau)
	local gra = tempo.gra
	local s, b = STRZELEC[atak], BRAMKARZ[obrona]
	local p, pelne = b[if gol then "Gol" else "Obrona"], PELNE[atak]
	local razem = pelne ~= nil and pelne[1] == obrona
	local kop, reka, gZD, gPEK = gra(U1), gra(KON), gra(ZDERZENIE), gra(PEK)
	if razem then
		gram(p, 0.02, pelne[2], pelne[2], pelne[3])
		gram(p, kop, U1, KL - 0.03, U1 + gZD - 0.05 - kop) -- klaśnięcie, okrzyk bramkarza, kopnięcie, lot i uderzenie jednym ciągiem
	else
		if s and s.nazwa then gram(s.p, 0.02, s.nazwa[1], s.nazwa[1], s.nazwa[2]) else kroki(kop) end
		if s and s.wstep then gram(s.p, 0.02, s.wstep[1], s.wstep[1], s.wstep[2]) end
		if b.glos then -- samo kopnięcie wycięte, bo w nagraniu należy do innego strzelca
			gram(p, kop, U1, KL - 0.03, U1 - 0.05, { wyj = 0.05 })
			gram(p, kop, U1, U1 + 0.15, b.glos, { wej = 0.04, wyj = 0.15 })
		else
			stuk(gra(KL), "kop", 7, 1.35)
			stuk(gra(KL), "huk", 0.22, 3, 0.04, 0.10)
		end
		if s then
			gram(s.p, kop, s.kop, s.kop - 0.35, s.kop + 1.02, { sila = if b.glos then 0.8 else 1, wej = 0.15, wyj = 0.15 })
			gram(s.p, reka, s.gol - 0.02, s.lot, s.gol - 0.06, { sila = s.swist or 0.9, wej = 0.15, wyj = 0.06 })
		else
			kopniecie(kop)
			stuk(kop + 0.03, "swist", 7, 1.7, 0.5, reka - kop - 0.1)
		end
		gram(p, reka, KON, KON - 0.04, KON + gZD - 0.05 - reka, { wej = 0.03 })
		if atak == "zycia" then rekawice(reka) end -- lot ducha zagłusza uderzenie
	end
	local zryw = gPEK - 0.56 -- zderzenie, potem od razu ostatni zryw i pęknięcie (środek nagrania to samo tykanie)
	gram(p, gZD, ZDERZENIE, ZDERZENIE - 0.05, ZDERZENIE + zryw - gZD, { wyj = 0.15 })
	gram(p, gPEK, PEK, PEK - 0.56, PEK + gra(if gol then KR else LAP - 0.75) - 0.05 - gPEK)
	if gol then
		if obrona ~= "zwykla" then gram(p, gra(U2), U2, KR - 0.05, if razem then 99 else U2 - 0.04) else stuk(gra(KR), "kop", 8, 0.8) end
		if s and not razem then
			gram(s.p, gra(U2), s.gol, s.gol - 0.04, s.gol + 2.6, { wej = 0.03 })
		elseif not s then
			miau("miau", tempo.NAPIS + 0.25)
		end
		siatka(gra(U2))
		dzwonki(tempo.NAPIS, true)
	elseif obrona == "zwykla" then
		stuk(gra(LAP) - 0.62, "skok", 4, 0.9) -- piłka odbita w górę, bramkarz skacze po nią
		stuk(gra(LAP) - 0.58, "swist", 9, 2.2, 0.5, 0.5)
		gram(p, gra(LAP), LAP, LAP - 0.04, LAP + 0.65, { wej = 0.03, wyj = 0.25 }) -- piłka w rękawicach i napis, bez deszczu monet
		gram(p, gra(LAP), LAP, LAP + 1.29, LAP + 1.90) -- zadowolony bramkarz
	else
		gram(p, gra(LAP), LAP, LAP - 0.75, 99)
		if obrona == "fala" then rekawice(gra(LAP)) end -- chlust zagłusza złapanie piłki
	end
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
	return { a = g, bilet = 0 }
end
local zrodlo = if NAGRANIE ~= "" then "tory" else "kotki"
local glosy = {} -- tory: dwa tory pary i dwa wolne do przejęcia; kotki: kawałki na zmianę
for i = 1, 5 do glosy[i] = odtwarzacz("Pojedynek" .. i, if zrodlo == "tory" then NAGRANIE else KOTKI) end
if zrodlo == "tory" then
	task.delay(20, function() -- nagranie się nie wczytało (np. czeka na moderację): poprzednie
		if glosy[1].a.IsReady then return end
		zrodlo = "kotki"
		for _, o in glosy do o.a.Asset = KOTKI end
	end)
end
local PULE = { -- wbudowane: nazwa → plik i ile naraz
	kop = { "action_jump_land.mp3", 3 }, krok = { "action_footsteps_plastic.mp3", 3 }, skok = { "action_jump.mp3", 2 }, ton = { "volume_slider.ogg", 6 },
	swist = { "action_falling.ogg", 1 }, huk = { "impact_explosion_03.mp3", 2 }, woda = { "impact_water.mp3", 1 },
}
for nazwa, d in PULE do
	local p = { nr = 0 }
	for i = 1, d[2] do p[i] = odtwarzacz(nazwa .. i, "rbxasset://sounds/" .. d[1]) end
	PULE[nazwa] = p
end
local function glosnosc(o, cel, czas, za) -- płynnie, żeby nic nie trzasnęło
	if o.zmiana then o.zmiana:Cancel() end
	o.zmiana = TweenService:Create(o.a, TweenInfo.new(czas, Enum.EasingStyle.Linear, Enum.EasingDirection.Out, 0, false, za or 0), { Volume = cel })
	o.zmiana:Play()
end
local function wycisz(o, czas) -- krótkie ściszenie zamiast ucięcia
	o.bilet += 1
	local moj = o.bilet
	o.ma = nil
	glosnosc(o, 0, czas)
	task.delay(czas + 0.03, function() if o.bilet == moj then o.a:Stop() end end)
end
local function zagraj(co, sila, szybkosc, od, dl, za) -- za: za ile sekund ma zabrzmieć (planowane w zegarze miksera, niezależnie od klatek)
	local p = PULE[co]
	p.nr = p.nr % #p + 1
	local o = p[p.nr]
	if not o.a.IsReady then return end
	o.bilet += 1
	local moj = o.bilet
	if o.zmiana then o.zmiana:Cancel() end
	o.a.Volume, o.a.PlaybackSpeed, o.a.TimePosition = sila, szybkosc or 1, od or 0
	if za then o.a:Play(SoundService:GetMixerTime() + za) else o.a:Play() end
	if dl then task.delay(dl + (za or 0), function() if o.bilet == moj then wycisz(o, 0.08) end end) end
end

---------------------------------------------------------------- granie
local kawalki, stuki, teraz, ruch, stoi, przejecie = nil, nil, 0, 0, false, 0
local rozruch = 0.16 -- tyle przed czasem trzeba zaplanować start, żeby odtwarzacz ruszył punktualnie; na wolnym telefonie rośnie samo
local LUZ = 0.12 -- o tyle dźwięk może się rozejść ze sceną, zanim przejmie go drugi odtwarzacz
local function ruszaj(k, g, za) -- wolny odtwarzacz staje tam, gdzie tor będzie za `za` sekund, i startuje po cichu
	local o
	for _, x in glosy do if not x.ma and x.a.IsReady and (not o or (o.a.IsPlaying and not x.a.IsPlaying)) then o = x end end
	if not o then return nil end
	o.bilet += 1
	if o.zmiana then o.zmiana:Cancel() end
	o.ma, o.start, o.odch, o.zmierzone, o.skad = k, os.clock(), 0, false, k.z + g - k.od + za
	o.a:Stop()
	o.a.Volume, o.a.TimePosition = 0, o.skad
	o.a:Play(SoundService:GetMixerTime() + za)
	return o
end
function D.przygotuj(atak, obrona, gol, tempo, za) -- za: za ile sekund ruszy scena; podane z góry daje wolnemu telefonowi czas na start odtwarzaczy
	D.cisza()
	kawalki, stuki = D.plan(atak, obrona, gol, tempo, if glosy[1].a.IsReady then zrodlo else "wbudowane")
	teraz, ruch, stoi, przejecie = -0.001, os.clock(), false, 0
	if not za or za < 0.05 then return end
	for _, k in kawalki do
		if k.od > 0.05 then continue end
		k.o = ruszaj(k, k.od - za, za)
		if k.o then k.o.luz, k.o.a.Volume = LUZ, k.sila or SILA end
	end
end
function D.graj(g)
	if not kawalki then return end
	local zegar = os.clock()
	if g == teraz then -- scena czeka na serwer: nagranie też
		if zegar - ruch > 0.12 and not stoi then
			stoi = true
			for _, o in glosy do if o.ma then wycisz(o, 0.08) end end
			for _, k in kawalki do k.o, k.nowy = nil, nil end
		end
		return
	end
	local wraca = stoi
	stoi = false
	for _, z in stuki do
		if not z.bylo and g >= z.g - rozruch then
			z.bylo = true
			if g - z.g < 0.3 then zagraj(z.co, z.sila, z.szybkosc, z.od, z.dl, math.max(0, z.g - g)) end
		end
	end
	teraz, ruch = g, zegar
	local rozjazd = false
	for _, k in kawalki do
		if g < k.od - rozruch then continue end
		if k.wyj and g >= k.do_ then -- koniec kawałka z KOTKI; tor kończy się sam
			for _, x in { k.o or false, k.nowy or false } do if x then wycisz(x, k.wyj) end end
			k.o, k.nowy = nil, nil
			continue
		end
		if g > k.do_ - 0.1 then continue end
		if not k.o then
			-- po czekaniu na serwer lepiej zagrać o 0,1 s za późno niż zgubić początek uderzenia, więc bez wyprzedzenia
			k.o = ruszaj(k, g, if wraca then 0 else rozruch)
			if k.o then
				k.o.luz = if wraca then 0.25 else LUZ
				if g < k.od + 0.1 and not k.wej then k.o.a.Volume = SILA -- tor zaczyna się ciszą
				else glosnosc(k.o, k.sila or SILA, k.wej or 0.05, if wraca then 0.04 else rozruch) end
			end
			continue
		end
		local o, od = k.nowy or k.o, k.z + g - k.od
		if k.nowy and (k.nowy.a.TimePosition > k.nowy.skad + 0.01 or not k.o.a.IsPlaying) then -- nowy już gra: przejmuje w 0,06 s
			glosnosc(k.nowy, k.sila or SILA, 0.06)
			wycisz(k.o, 0.06)
			k.o, k.nowy = k.nowy, nil
		elseif zegar - o.start > rozruch + 0.1 then
			local d = o.a.TimePosition - od
			o.odch = if o.zmierzone then o.odch + (d - o.odch) * 0.12 else d
			o.zmierzone = true
			if not k.nowy and (math.abs(o.odch) > o.luz or not o.a.IsPlaying) and zegar - o.start > 0.6 then rozjazd = true end
		end
	end
	if rozjazd and zegar - przejecie > 1.2 then
		przejecie = zegar
		for _, k in kawalki do
			if k.o and not k.nowy then
				if k.o.odch < -0.05 and k.o.odch > -0.4 then rozruch = math.clamp(rozruch - k.o.odch, 0.16, 0.45) end -- ten telefon startuje wolniej
				k.nowy = ruszaj(k, g, rozruch)
				if k.nowy then k.nowy.luz = LUZ end
			end
		end
	end
end
function D.cisza()
	if kawalki then for _, k in kawalki do k.o, k.nowy = nil, nil end end
	kawalki, stuki = nil, nil
	for _, o in glosy do if o.ma then wycisz(o, 0.45) end end -- koniec toru wybrzmiewa, nie urywa się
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
local function nuty(sila, odstep, za, lista, ile)
	for i = 1, math.min(ile or #lista, #lista) do zagraj("ton", sila, lista[i], 0, nil, za + odstep * (i - 1)) end
end
function D.kup() -- zakup: brzdęk i dwie nuty w górę
	zagraj("krok", 1.6, 1.8, 0, 0.1)
	nuty(0.55, 0.08, 0, { 1.5, 2, 2.52 })
end
function D.litera(i) -- kolejna litera w notatniku: cicho, każda na innej nucie
	zagraj("ton", 0.16, 1.5 * GAMA[(math.max(1, i or 1) * 2 - 1) % #GAMA + 1], 0, 0.09)
end
local listekOd = 0
function D.koniczynka(i) -- mała koniczynka wpada w licznik: krótka nuta, z każdą kolejną wyżej (i od 1)
	local teraz2 = os.clock()
	if teraz2 - listekOd < 0.045 then return end -- dwie w tej samej chwili brzmią jak jedna
	listekOd = teraz2
	local n = math.clamp(i or 1, 1, 14) - 1
	zagraj("ton", 0.22, 1.1 * GAMA[n % 5 + 1] * 2 ^ (n // 5), 0, 0.07)
end

---------------------------------------------------------------- kapsuła; klasa 1–5 (Wzory.klasa) mówi, jak bogato brzmi orb i wynik: zwykły zwierzak nie dostaje fanfary
local SZARPNIECIE = { { 1.8, 0.75 }, { 2.4, 0.92 }, { 3.2, 1.12 } } -- głośność, wysokość
local AKORD = { 1, 1.26, 1.5, 2, 2.52 }
local drga, drgaOd, orbOd = 0, 0, 0
local function orb(klasa, za)
	orbOd = os.clock()
	if klasa >= 4 then zagraj("huk", 0.10 * klasa, 1.1, 0.04, 0.6, za) end
	nuty(0.26 + 0.06 * klasa, 0.10 - 0.008 * klasa, za, AKORD, klasa) -- tyle nut, ile wynosi klasa
	if klasa == 5 then zagraj("ton", 0.5, 3.02, 0, nil, za + 0.34) end
end
function D.kapsula(co, klasa)
	klasa = math.clamp(math.floor(tonumber(klasa) or 2), 1, 5)
	if co == "drga" then -- trzy szarpnięcia, każde mocniejsze i wyższe
		local t = os.clock()
		drga = if t - drgaOd > 3 then 1 else drga % 3 + 1
		drgaOd = t
		local s = SZARPNIECIE[drga]
		zagraj("krok", s[1], s[2], 0, 0.12)
		zagraj("krok", 0.7 * s[1], 1.15 * s[2], 0.6, 0.10, 0.09) -- kapsuła odbija się z powrotem
		if drga == 3 then zagraj("huk", 0.2, 2.6, 0.04, 0.14) end
	elseif co == "otwarcie" then
		drga = 0
		zagraj("huk", 0.30, 2.0, 0.04, 0.35)
		zagraj("kop", 4, 1.7)
		orb(klasa, 0.10)
	elseif co == "orb" then -- sam orb; tuż po otwarciu już zagrał
		if os.clock() - orbOd > 0.8 then orb(klasa, 0) end
	elseif co == "tasma" then -- jedno tyknięcie przesuwającej się taśmy
		zagraj("ton", 0.22, 2.4, 0, 0.05)
	elseif co == "wynik" then
		nuty(0.40 + 0.05 * klasa, 0.10, 0, { 1.26, 1.5, 2, 2.52, 3.02 }, klasa + 1)
	end
end
return D
