-- Stan jednego gracza w pamięci serwera i jedyne miejsce, które go zmienia. Nic tu nie zależy od Robloxa poza Katalogiem i Wzorami,
-- więc ten sam kod testuje narzedzia/balans/testy.luau.
-- g.stan: to, co widzi klient (pola z umowy); g: reszta (losowanie, tempo, zmiany do wysłania).
local Crycket = game:GetService("ReplicatedStorage"):WaitForChild("Crycket")
local K = require(Crycket:WaitForChild("Katalog"))
local W = require(Crycket:WaitForChild("Wzory"))
local Stan = {}
local floor, min, max = math.floor, math.min, math.max
local NAJWIECEJ = 1e15 -- dalej liczby tracą dokładność

-- zmienione pole idzie do klienta w całości przy najbliższym wysłaniu
function Stan.ustaw(g, pole, wartosc)
	g.stan[pole] = wartosc
	g.zmiany[pole] = true
end
function Stan.zmienione(g) -- kawałek stanu do scalenia u klienta; nil, gdy nic się nie zmieniło
	if next(g.zmiany) == nil then return nil end
	local w = {}
	for pole in g.zmiany do w[pole] = g.stan[pole] end
	table.clear(g.zmiany)
	return w
end

function Stan.monety(g, ile)
	Stan.ustaw(g, "monety", min(NAJWIECEJ, max(0, g.stan.monety + ile)))
end
local function policzDochod(g)
	local d = 0
	for _, p in g.stan.zagroda do d += p.dochod end
	if d ~= g.stan.dochod then Stan.ustaw(g, "dochod", d) end
end
-- monety z zagrody za dt sekund; ułamki czekają na następny raz
function Stan.plyn(g, dt)
	g.reszta += g.stan.dochod * dt
	local cale = floor(g.reszta)
	if cale > 0 then
		g.reszta -= cale
		Stan.monety(g, cale)
	end
end

function Stan.trening(g)
	local s = g.stan
	Stan.ustaw(g, "sila", min(NAJWIECEJ, s.sila + W.zaKopniecie(s)))
	local xp, poziom = s.xp + 1, s.poziom
	while xp >= W.xpMax(poziom) do
		xp -= W.xpMax(poziom)
		poziom += 1
	end
	Stan.ustaw(g, "xp", xp)
	if poziom ~= s.poziom then
		Stan.ustaw(g, "poziom", poziom)
		Stan.ustaw(g, "xpMax", W.xpMax(poziom))
	end
end

---------------------------------------------------------------- zwierzaki
local function pet(g, id, wariant, rozmiar)
	g.uid += 1
	return { uid = g.uid, id = id, wariant = wariant, rozmiar = rozmiar, dochod = W.dochod(id, wariant, rozmiar) }
end
local function mocniejszy(a, b) -- przy tym samym dochodzie starszy
	return if a.dochod ~= b.dochod then a.dochod > b.dochod else a.uid < b.uid
end
function Stan.gdzie(g, uid) -- "zagroda" | "plecak" | nil, miejsce na liście
	for _, pole in { "zagroda", "plecak" } do
		for i, p in g.stan[pole] do
			if p.uid == uid then return pole, i end
		end
	end
	return nil
end
function Stan.przenies(g, z, i, dokad) -- dokad = nil: usuwa
	local p = table.remove(g.stan[z], i)
	g.zmiany[z] = true
	if dokad then
		table.insert(g.stan[dokad], p)
		g.zmiany[dokad] = true
	end
	policzDochod(g)
	return p
end
function Stan.sprzedaj(g, z, i)
	local ile = W.cenaSprzedazy(Stan.przenies(g, z, i))
	Stan.monety(g, ile)
	return ile
end
-- nowy zwierzak: zagroda, a gdy pełna, plecak; gdy i on pełny, sam sprzedaje się najsłabszy z plecaka
-- → zwierzak, "zagroda" | "plecak" | "sprzedany", { pet, monety } | nil (co się sprzedało)
function Stan.dodajZwierzaka(g, id, wariant, rozmiar)
	local s = g.stan
	local p = pet(g, id, wariant, rozmiar)
	if not s.odkryte[id] then
		s.odkryte[id] = true
		g.zmiany.odkryte = true
	end
	local gdzie = if #s.zagroda < s.miejsca then "zagroda" else "plecak"
	table.insert(s[gdzie], p)
	g.zmiany[gdzie] = true
	policzDochod(g)
	if #s.plecak <= K.PLECAK then return p, gdzie, nil end
	local slaby = 1
	for i, x in s.plecak do
		if mocniejszy(s.plecak[slaby], x) then slaby = i end
	end
	local x = s.plecak[slaby]
	local ile = Stan.sprzedaj(g, "plecak", slaby)
	return p, if x == p then "sprzedany" else gdzie, { pet = x, monety = ile }
end
-- najwięcej zarabiające do zagrody, reszta do plecaka
function Stan.najlepsze(g)
	local s = g.stan
	local w = table.clone(s.zagroda)
	table.move(s.plecak, 1, #s.plecak, #w + 1, w)
	table.sort(w, mocniejszy)
	local n = min(#w, s.miejsca)
	Stan.ustaw(g, "zagroda", table.move(w, 1, n, 1, {}))
	Stan.ustaw(g, "plecak", table.move(w, n + 1, #w, 1, {}))
	policzDochod(g)
end

-- jedno miejsce więcej; od razu zajmuje je najlepszy zwierzak z plecaka
function Stan.powieksz(g)
	local s = g.stan
	Stan.ustaw(g, "miejsca", s.miejsca + 1)
	local naj
	for i, p in s.plecak do
		if not naj or mocniejszy(p, s.plecak[naj]) then naj = i end
	end
	if naj and #s.zagroda < s.miejsca then Stan.przenies(g, "plecak", naj, "zagroda") end
end

---------------------------------------------------------------- nowy gracz, zapis i odczyt
function Stan.nowy(los)
	local g = {
		stan = {
			monety = 0, sila = 0, poziom = 1, xp = 0, xpMax = W.xpMax(1),
			buty = {}, but = false, bramki = {}, bramka = K.BRAMKI[1].id,
			notesy = {}, skille = {}, skill = "zwykly",
			zagroda = {}, plecak = {}, miejsca = K.MIEJSCA, nrZagrody = 0, strefa = false, dochod = 0,
			odkryte = {}, gole = 0,
		},
		zmiany = {}, uid = 0, reszta = 0, los = los,
		tempo = {}, bieg = { od = 0, droga = 0 }, strzalOd = 0,
	}
	for _, b in K.BRAMKI do
		if b.cena == 0 then g.stan.bramki[b.id] = true end
	end
	return g
end

local function klucze(t) -- { [id] = true } → { id, … }, zawsze w tej samej kolejności
	local w = {}
	for id in t do table.insert(w, id) end
	table.sort(w)
	return w
end
local function petyDoZapisu(lista)
	local w = {}
	for i, p in lista do w[i] = { p.id, p.wariant, p.rozmiar } end
	return w
end
-- tylko to, czego nie da się policzyć z katalogu; same liczby, teksty i listy
function Stan.doZapisu(g)
	local s = g.stan
	return {
		monety = s.monety, sila = s.sila, poziom = s.poziom, xp = s.xp, gole = s.gole,
		buty = klucze(s.buty), but = s.but, bramki = klucze(s.bramki), bramka = s.bramka,
		notesy = table.clone(s.notesy), skille = table.clone(s.skille), skill = s.skill,
		zagroda = petyDoZapisu(s.zagroda), plecak = petyDoZapisu(s.plecak), miejsca = s.miejsca, odkryte = klucze(s.odkryte),
	}
end

local function liczba(x, najmniej) -- zepsuty zapis nie może zepsuć gry
	if type(x) ~= "number" or x ~= x or x < najmniej then return najmniej end
	return floor(min(x, NAJWIECEJ))
end
local function lista(x)
	return if type(x) == "table" then x else {}
end
-- dane = nil: nowy gracz. Czego nie ma już w katalogu, to przepada bez błędu.
function Stan.wczytaj(dane, los)
	local g = Stan.nowy(los)
	if type(dane) ~= "table" then return g end
	local s = g.stan
	s.monety, s.sila, s.gole = liczba(dane.monety, 0), liczba(dane.sila, 0), liczba(dane.gole, 0)
	s.poziom = liczba(dane.poziom, 1)
	s.xpMax = W.xpMax(s.poziom)
	s.xp = min(liczba(dane.xp, 0), s.xpMax - 1)
	for _, id in lista(dane.buty) do if K.wg.BUTY[id] then s.buty[id] = true end end
	for _, id in lista(dane.bramki) do if K.wg.BRAMKI[id] then s.bramki[id] = true end end
	for _, id in lista(dane.odkryte) do if K.wg.PETY[id] then s.odkryte[id] = true end end
	for _, id in lista(dane.notesy) do if K.wg.NOTATNIKI[id] then table.insert(s.notesy, id) end end
	for id, ile in lista(dane.skille) do if K.wg.SKILLE[id] and liczba(ile, 0) > 0 then s.skille[id] = liczba(ile, 0) end end
	if s.buty[dane.but] then s.but = dane.but end
	if s.bramki[dane.bramka] then s.bramka = dane.bramka end
	if s.skille[dane.skill] then s.skill = dane.skill end
	s.miejsca = min(liczba(dane.miejsca, K.MIEJSCA), K.MIEJSCA_MAKS) -- stary zapis bez tego pola: tyle co na start
	for _, pole in { "zagroda", "plecak" } do
		for _, p in lista(dane[pole]) do
			if type(p) == "table" and K.wg.PETY[p[1]] and K.wg.WARIANTY[p[2]] and K.wg.ROZMIARY[p[3]] then
				table.insert(s[pole], pet(g, p[1], p[2], p[3]))
			end
		end
	end
	if #s.zagroda > s.miejsca then Stan.najlepsze(g) end -- stary zapis miał większą zagrodę: zostają najlepsze, reszta do plecaka
	policzDochod(g)
	table.clear(g.zmiany)
	return g
end
return Stan
