-- Wszystko, o co może poprosić klient. Każda funkcja dostaje gracza (Stan.luau), chwilę t w sekundach i argumenty, którym nie wolno ufać;
-- zwraca true, wynik albo false, "powód po angielsku" (gotowy do pokazania). Ceny, nagrody i losowania zna tylko serwer. Nic tu nie czeka.
local Crycket = game:GetService("ReplicatedStorage"):WaitForChild("Crycket")
local K = require(Crycket:WaitForChild("Katalog"))
local W = require(Crycket:WaitForChild("Wzory"))
local Stan = require(script.Parent:WaitForChild("Stan"))
local Akcje = {}
local min, max = math.min, math.max
local ZLE = "Bad request"

local function liczba(x) -- NaN i nieskończoność przechodzą przez zwykłe porównania, więc osobno
	return type(x) == "number" and x == x and math.abs(x) ~= math.huge
end
local function wpis(grupa, id)
	return if type(id) == "string" then K.wg[grupa][id] else nil
end

-- wiadro żetonów: `naSekunde` akcji, na zapas najwyżej `zapas`
local function tempo(g, t, co, naSekunde, zapas)
	local w = g.tempo[co]
	if not w then
		w = { ile = zapas, t = t }
		g.tempo[co] = w
	end
	w.ile = min(zapas, w.ile + (t - w.t) * naSekunde)
	w.t = t
	if w.ile < 1 then return false end
	w.ile -= 1
	return true
end

---------------------------------------------------------------- bieg po strefie: ile drogi (Wzory.ladowanie) gracz mógł nabić od wejścia albo ostatniego strzału
local function dolicz(g, t) -- zamyka odcinek biegu z dotychczasową szybkością (przed zmianą butów)
	local b = g.bieg
	if t > b.od then
		b.droga += (t - b.od) * W.ladowanie(W.szybkosc(g.stan))
		b.od = t
	end
end
local function nowyBieg(g, od)
	g.bieg.od, g.bieg.droga = od, 0
end
local function najwiecej(g, t) -- największe szczęście, w jakie serwer uwierzy
	dolicz(g, t)
	return W.nabite(g.stan.strefa, g.bieg.droga * K.STRZAL.zapas + W.ladowanie(W.szybkosc(g.stan)) * K.STRZAL.sekundy)
end

-- jedno kopnięcie treningowe; za szybkie przepada bez słowa. Kto trenuje, ten nie biega: czas kopnięcia nie liczy się do biegu po strefie
function Akcje.kop(g, t)
	if t < g.strzalOd or not tempo(g, t, "kop", 1.05 / K.TRENING.odstep, 3) then return false end
	dolicz(g, t)
	g.bieg.droga = max(0, g.bieg.droga - K.TRENING.odstep * W.ladowanie(W.szybkosc(g.stan)))
	Stan.trening(g)
	return true
end

---------------------------------------------------------------- akcje
local A = {}

local SKLEPY = {
	buty = { grupa = "BUTY", ma = "buty", na = "but", ile = "szybkosc" },
	bramki = { grupa = "BRAMKI", ma = "bramki", na = "bramka", ile = "kop" },
	notatniki = { grupa = "NOTATNIKI" },
}
-- → { id, zalozone, monety }; lepsze buty i bramka zakładają się od razu
function A.kup(g, t, sklep, id)
	local sk = if type(sklep) == "string" then SKLEPY[sklep] else nil
	local x = sk and wpis(sk.grupa, id)
	if not x then return false, ZLE end
	local s = g.stan
	if sk.ma then
		if s[sk.ma][id] then return false, "Already owned" end
	elseif #s.notesy >= K.NOTESY then
		return false, "Too many notebooks"
	end
	if s.monety < x.cena then return false, "Not enough coins" end
	Stan.monety(g, -x.cena)
	local zalozone = false
	if sk.ma then
		s[sk.ma][id] = true
		g.zmiany[sk.ma] = true
		local teraz = K.wg[sk.grupa][s[sk.na]]
		if not teraz or x[sk.ile] > teraz[sk.ile] then
			dolicz(g, t)
			Stan.ustaw(g, sk.na, id)
			zalozone = true
		end
	else
		table.insert(s.notesy, id)
		g.zmiany.notesy = true
	end
	return true, { id = id, zalozone = zalozone, monety = s.monety }
end

local ZAKLADANE = { buty = { "BUTY", "buty", "but" }, bramki = { "BRAMKI", "bramki", "bramka" }, skille = { "SKILLE", "skille", "skill" } }
-- → { id }
function A.zaloz(g, t, co, id)
	local z = if type(co) == "string" then ZAKLADANE[co] else nil
	local x = z and wpis(z[1], id)
	if not x then return false, ZLE end
	if not (x.zawsze or g.stan[z[2]][id]) then return false, "Not owned" end
	dolicz(g, t)
	Stan.ustaw(g, z[3], id)
	return true, { id = id }
end

-- nr: miejsce na liście `notesy` → { skill, rzadkosc, szansa, nowy }
function A.otworzNotatnik(g, _, nr)
	local s = g.stan
	local id = if liczba(nr) then s.notesy[nr] else nil
	if not id then return false, "No notebook here" end
	table.remove(s.notesy, nr)
	g.zmiany.notesy = true
	local skill = g.wymusSkill or W.losujSkill(id, g.los)
	g.wymusSkill = nil
	local nowy = not s.skille[skill]
	s.skille[skill] = (s.skille[skill] or 0) + 1
	g.zmiany.skille = true
	return true, { skill = skill, rzadkosc = K.wg.SKILLE[skill].rzadkosc, szansa = W.szansaSkilla(id, skill), nowy = nowy, notatnik = id }
end

-- wejście na pas (id) albo zejście na plac (nil) → { strefa, wymagana, sila }. Pasy leżą jeden za drugim, więc przy granicy przychodzi to nieraz
-- kilka razy na sekundę. Każda zmiana pasa zaczyna szczęście od zera; powtórzenie tego samego pasa niczego nie zmienia
function A.strefa(g, t, id)
	local x = wpis("STREFY", id)
	if id ~= nil and id ~= false and not x then return false, ZLE end
	local nowa = if x then x.id else false
	if nowa ~= g.stan.strefa then
		nowyBieg(g, max(t, g.strzalOd))
		Stan.ustaw(g, "strefa", nowa)
	end
	return true, { strefa = g.stan.strefa, wymagana = if x then x.sila else nil, sila = W.silaRazem(g.stan) }
end

-- nabite: szczęście z biegu (bez skilla) → { gol, sila, wymagana, szczescie = nabite × skill, nabite, pet = { uid, id, wariant, rozmiar, dochod, szansa, nowy, gdzie } | nil, sprzedany | nil }
function A.strzal(g, t, nabite)
	local s = g.stan
	if not liczba(nabite) then return false, ZLE end
	if not s.strefa then return false, "Enter a zone first" end
	if t < g.strzalOd then return false, "Too fast" end
	nabite = max(1, min(nabite, najwiecej(g, t)))
	g.strzalOd = t + K.STRZAL.odstep
	nowyBieg(g, g.strzalOd)
	local w = {
		gol = W.czyGol(s, s.strefa), sila = W.silaRazem(s), wymagana = K.wg.STREFY[s.strefa].sila,
		szczescie = nabite * K.wg.SKILLE[s.skill].szczescie, nabite = nabite,
	}
	if w.gol then
		Stan.ustaw(g, "gole", s.gole + 1)
		local z = g.wymusPet or W.losujZwierzaka(s.strefa, w.szczescie, g.los)
		g.wymusPet = nil
		local nowy = not s.odkryte[z.id]
		local p, gdzie, sprzedany = Stan.dodajZwierzaka(g, z.id, z.wariant, z.rozmiar)
		w.pet = table.clone(p)
		w.pet.szansa, w.pet.nowy, w.pet.gdzie = W.szansa(z.id, z.wariant, z.rozmiar), nowy, gdzie
		w.sprzedany = sprzedany
	end
	return true, w
end

local Z = {}
function Z.wstaw(g, gdzie, i)
	if gdzie == "zagroda" then return false, "Already in the pen" end
	if #g.stan.zagroda >= g.stan.miejsca then return false, "The pen is full" end
	Stan.przenies(g, gdzie, i, "zagroda")
	return true, {}
end
function Z.zdejmij(g, gdzie, i)
	if gdzie == "plecak" then return false, "Already in the backpack" end
	if #g.stan.plecak >= K.PLECAK then return false, "The backpack is full" end
	Stan.przenies(g, gdzie, i, "plecak")
	return true, {}
end
function Z.sprzedaj(g, gdzie, i)
	return true, { monety = Stan.sprzedaj(g, gdzie, i) }
end
-- → { dochod }, przy sprzedaży też { monety = ile dostał }, po powiększeniu też { miejsca }
function A.zagroda(g, _, co, uid)
	local w = {}
	if co == "najlepsze" then
		Stan.najlepsze(g)
	elseif co == "powieksz" then
		local cena = W.cenaMiejsca(g.stan.miejsca)
		if not cena then return false, "Your pen is already max size" end
		if g.stan.monety < cena then return false, "Not enough coins" end
		Stan.monety(g, -cena)
		Stan.powieksz(g)
		w.miejsca = g.stan.miejsca
	else
		local f = if type(co) == "string" then Z[co] else nil
		if not f or not liczba(uid) then return false, ZLE end
		local gdzie, i = Stan.gdzie(g, uid)
		if not gdzie then return false, "Not owned" end
		local ok
		ok, w = f(g, gdzie, i)
		if not ok then return false, w end
	end
	w.dochod = g.stan.dochod
	return true, w
end

-- cały stan jeszcze raz, gdyby klient go zgubił
function A.stan(g)
	return true, g.stan
end

---------------------------------------------------------------- panel admina i próby: tylko w Studio i dla właściciela gry (g.proby, ustawia Siec.luau)
-- { reset = true, monety, sila, poziom, miejsca, wszystko = "skille" | "buty" | "bramki", skill = id, notatnik = id, pet = { id, wariant, rozmiar }, ile, wymusPet = { … }, wymusSkill = id, czas = s, tempo = true }
-- pet: dodaje zwierzaka (ile razy); wymusPet / wymusSkill: następny gol / notatnik da właśnie to; czas: przewija monety i bieg; tempo: zdejmuje przerwy
function A.proba(g, t, x)
	if type(x) ~= "table" then return false, ZLE end
	if x.reset then
		local czysty = Stan.nowy(g.los)
		czysty.stan.nrZagrody, czysty.stan.strefa = g.stan.nrZagrody, g.stan.strefa
		for pole, w in czysty.stan do Stan.ustaw(g, pole, w) end
	end
	for _, pole in { "monety", "sila", "poziom" } do
		if liczba(x[pole]) and x[pole] >= 0 then Stan.ustaw(g, pole, math.floor(min(x[pole], if pole == "poziom" then 10000 else 1e15))) end
	end
	if x.poziom then
		Stan.ustaw(g, "poziom", max(1, g.stan.poziom))
		Stan.ustaw(g, "xp", 0)
		Stan.ustaw(g, "xpMax", W.xpMax(g.stan.poziom))
	end
	if liczba(x.miejsca) then
		Stan.ustaw(g, "miejsca", math.clamp(math.floor(x.miejsca), K.MIEJSCA, K.MIEJSCA_MAKS))
		if #g.stan.zagroda > g.stan.miejsca then Stan.najlepsze(g) end -- nadmiar do plecaka
	end
	if x.wszystko == "skille" then
		for _, s in K.SKILLE do if not s.zawsze then g.stan.skille[s.id] = g.stan.skille[s.id] or 1 end end
		g.zmiany.skille = true
	elseif x.wszystko == "buty" or x.wszystko == "bramki" then -- wszystkie, a najlepsze od razu założone
		local z = ZAKLADANE[x.wszystko]
		local lista = K[z[1]]
		for _, r in lista do g.stan[z[2]][r.id] = true end
		g.zmiany[z[2]] = true
		dolicz(g, t)
		Stan.ustaw(g, z[3], lista[#lista].id)
	end
	if wpis("SKILLE", x.skill) then
		g.stan.skille[x.skill] = (g.stan.skille[x.skill] or 0) + 1
		g.zmiany.skille = true
		Stan.ustaw(g, "skill", x.skill)
	end
	if wpis("NOTATNIKI", x.notatnik) then
		table.insert(g.stan.notesy, x.notatnik)
		g.zmiany.notesy = true
	end
	local function zwierzak(p)
		if type(p) ~= "table" or not wpis("PETY", p.id or p[1]) then return nil end
		local w, r = wpis("WARIANTY", p.wariant or p[2]), wpis("ROZMIARY", p.rozmiar or p[3])
		return { id = p.id or p[1], wariant = if w then w.id else "zwykly", rozmiar = if r then r.id else "normal" }
	end
	local p = zwierzak(x.pet)
	for _ = 1, if p then min(200, if liczba(x.ile) then x.ile else 1) else 0 do Stan.dodajZwierzaka(g, p.id, p.wariant, p.rozmiar) end
	g.wymusPet = zwierzak(x.wymusPet) or g.wymusPet
	if wpis("SKILLE", x.wymusSkill) then g.wymusSkill = x.wymusSkill end
	if liczba(x.czas) and x.czas > 0 then
		Stan.plyn(g, x.czas)
		g.bieg.droga += x.czas * W.ladowanie(W.szybkosc(g.stan))
	end
	if x.tempo then
		g.strzalOd = t
		table.clear(g.tempo)
	end
	return true, g.stan
end

-- jedno wejście dla sieci
function Akcje.wykonaj(g, t, nazwa, ...)
	local f = if type(nazwa) == "string" then A[nazwa] else nil
	if not f or (nazwa == "proba" and not g.proby) then return false, "Unknown action" end
	-- przejścia między pasami mają własny, luźniejszy limit: bieganie przez granicę nie blokuje zakupów ani strzału
	if not (if nazwa == "strefa" then tempo(g, t, "strefa", 10, 20) else tempo(g, t, "akcja", 5, 10)) then return false, "Too fast" end
	return f(g, t, ...)
end
return Akcje
