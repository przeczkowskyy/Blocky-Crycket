-- Wzory gry: czyste funkcje, te same na serwerze i u klienta. Liczby są w Katalog.luau. Klient używa ich do pokazywania, serwer do liczenia.
-- Wszędzie, gdzie jest „strefa”, „skill”, „notatnik”, można podać id albo wpis z katalogu.
--
-- SZCZĘŚCIE (S = szczęście nabite na boisku × szczęście skilla)
--   Zwierzak: losujemy od najrzadszego. Zwierzak „1 in N” wypada z szansą S/N (najwyżej 1); gdy nie wypadnie żaden rzadszy, zostaje najzwyklejszy.
--             Szczęście ×10 daje więc legendę dziesięć razy częściej.
--   Wariant i wielkość: tak samo, ale działa tylko S^WYKLADNIK (K.LOSOWANIE), czyli dużo słabiej: przy ×100 kilka razy częściej, nie sto.
-- POKAZYWANA SZANSA „1 in N” jest zawsze BAZOWA: dokładna szansa na taki rodzaj, wariant i wielkość razem przy szczęściu ×1.
--   Ten sam zwierzak ma więc zawsze ten sam napis, można go porównać z cudzym, a większe szczęście widać po tym, że wypadają większe liczby.
--   Szansę przy konkretnym szczęściu daje ten sam wzór z czwartym argumentem.
local K = require(script.Parent.Katalog)
local Liczby = require(script.Parent.Liczby)
local W = {}
local floor, min, max = math.floor, math.min, math.max

local function wpis(grupa, x)
	if type(x) == "table" then return x end
	return if x then K.wg[grupa][x] else nil
end

---------------------------------------------------------------- gracz
-- mnożnik siły z poziomu: 1 na poziomie 1
function W.silaPoziomu(poziom)
	return 1 + K.POZIOM.sila * (poziom - 1)
end
-- siła strzału = siła z treningu × buty × poziom + siła skilla
function W.silaRazem(stan)
	local but, skill = wpis("BUTY", stan.but), wpis("SKILLE", stan.skill)
	return floor(stan.sila * (if but then but.sila else 1) * W.silaPoziomu(stan.poziom) + 1e-6) + (if skill then skill.sila else 0)
end
-- studów na sekundę
function W.szybkosc(stan)
	local but = wpis("BUTY", stan.but)
	return K.GRACZ.szybkosc * (1 + (if but then but.szybkosc else 0) / 100)
end
-- ile siły daje jedno kopnięcie w bramkę treningową
function W.zaKopniecie(stan)
	return wpis("BRAMKI", stan.bramka).kop
end
-- ile kopnięć trzeba do następnego poziomu
function W.xpMax(poziom)
	return K.POZIOM.xp + K.POZIOM.przyrost * (poziom - 1)
end

-- cena następnego miejsca w zagrodzie; nil, gdy jest już ich najwięcej
function W.cenaMiejsca(miejsca)
	return if miejsca < K.MIEJSCA_MAKS then K.CENY_MIEJSC[miejsca - K.MIEJSCA + 1] else nil
end

---------------------------------------------------------------- szczęście i strzał
-- ile „drogi” na sekundę daje bieg z tą szybkością: szybszy kotek ładuje szczęście więcej niż proporcjonalnie, wolniejszy niż bez butów zwyczajnie
function W.ladowanie(predkosc)
	local v = max(0, predkosc)
	return v * max(1, v / K.GRACZ.szybkosc) ^ (K.PED - 1)
end
-- szczęście nabite po przebiegnięciu `droga` studów: od ×1 równo w górę do maksimum strefy
function W.nabite(strefa, droga)
	local s = wpis("STREFY", strefa)
	return 1 + (s.maks - 1) * min(1, max(0, droga / s.droga))
end
-- największe szczęście strzału w tej strefie z tym skillem
function W.szczescie(strefa, skill)
	local s, k = wpis("STREFY", strefa), wpis("SKILLE", skill)
	return s.maks * (if k then k.szczescie else 1)
end
function W.czyGol(stan, strefa)
	return W.silaRazem(stan) >= wpis("STREFY", strefa).sila
end

---------------------------------------------------------------- losowanie; los: Random albo cokolwiek z metodą :NextNumber()
-- szanse kolejnych wpisów listy uporządkowanej od najzwyklejszego (szansa = 1); razem zawsze 1
local function rozklad(lista, szczescie)
	local p, zostalo = table.create(#lista, 0), 1
	for i = #lista, 2, -1 do
		p[i] = zostalo * min(1, szczescie / lista[i].szansa)
		zostalo -= p[i]
	end
	p[1] = zostalo
	return p
end
local function wybierz(lista, p, los)
	local x = los:NextNumber()
	for i = #lista, 2, -1 do
		x -= p[i]
		if x < 0 then return lista[i] end
	end
	return lista[1]
end

local petyStrefy = {} -- [strefa] = zwierzaki od najzwyklejszego
for _, s in K.STREFY do petyStrefy[s.id] = {} end
for _, p in K.PETY do table.insert(petyStrefy[p.strefa], p) end
for _, l in petyStrefy do table.sort(l, function(a, b) return a.szansa < b.szansa end) end

local function szWariantu(szczescie) return max(1, szczescie) ^ K.LOSOWANIE.wariant end
local function szRozmiaru(szczescie) return max(1, szczescie) ^ K.LOSOWANIE.rozmiar end

-- { { id, p } } od najzwyklejszego: prawdziwe szanse zwierzaków strefy przy danym szczęściu (do okna z szansami)
function W.szanseStrefy(strefa, szczescie)
	local lista = petyStrefy[wpis("STREFY", strefa).id]
	local w = {}
	for i, p in rozklad(lista, max(1, szczescie or 1)) do w[i] = { id = lista[i].id, p = p } end
	return w
end

local function szansaZ(lista, id, szczescie)
	for i, p in rozklad(lista, szczescie) do
		if lista[i].id == id then return p end
	end
	return 0
end
-- prawdopodobieństwo (0–1) zwierzaka o tym wariancie i wielkości; bez szczęścia: przy ×1
function W.prawdopodobienstwo(id, wariant, rozmiar, szczescie)
	local s = max(1, szczescie or 1)
	return szansaZ(petyStrefy[K.wg.PETY[id].strefa], id, s) * szansaZ(K.WARIANTY, wariant, szWariantu(s)) * szansaZ(K.ROZMIARY, rozmiar, szRozmiaru(s))
end
local function jedenNa(p) -- poniżej 10 z jedną cyfrą po przecinku, żeby „1 in 1.4” nie udawało pewniaka
	if p <= 0 then return math.huge end
	local n = 1 / p
	return if n < 9.95 then floor(n * 10 + 0.5) / 10 else floor(n + 0.5)
end
-- N z napisu „1 in N”
function W.szansa(id, wariant, rozmiar, szczescie)
	return jedenNa(W.prawdopodobienstwo(id, wariant or "zwykly", rozmiar or "normal", szczescie))
end
function W.napisSzansy(n)
	return "1 in " .. (if n < 10 and n % 1 ~= 0 then string.format("%.1f", n) else Liczby.skrot(n))
end

-- klasa całego zwierzaka 1–5 (nr z K.RZADKOSCI). Od niej zależy barwa orbu z kapsuły. Liczy się z tego samego N, które gracz widzi w napisie „1 in N”:
-- 5 = rzadki co najmniej jak zwykła legenda jego strefy, 4 = jak zwykły epic, 3 = K.RARE razy rzadszy od zwykłego uncommon,
-- 2 = rzadszy od zwykłego commona, 1 = zwykły common (small albo normal). W jednej strefie większe N nigdy nie ma więc niższej klasy.
local progi = {} -- [strefa] = { [klasa] = najmniejsze N }
for _, s in K.STREFY do progi[s.id] = {} end
for _, p in K.PETY do progi[p.strefa][K.RZADKOSCI[p.rzadkosc].nr] = W.szansa(p.id) end
for _, g in progi do g[3] = g[3] or g[2] * K.RARE end
function W.klasaSzansy(strefa, n) -- klasa samego N w tej strefie, np. dla liczb migających w czasie losowania
	local g = progi[wpis("STREFY", strefa).id]
	for nr = 5, 3, -1 do
		if g[nr] and n >= g[nr] then return nr end
	end
	return if n > g[1] then 2 else 1
end
function W.klasa(id, wariant, rozmiar)
	return W.klasaSzansy(K.wg.PETY[id].strefa, W.szansa(id, wariant, rozmiar))
end
-- monety na sekundę
function W.dochod(id, wariant, rozmiar)
	local w, r = K.wg.WARIANTY[wariant or "zwykly"], K.wg.ROZMIARY[rozmiar or "normal"]
	return max(1, floor(K.wg.PETY[id].dochod * w.mnoznik * r.mnoznik + 0.5))
end
-- ile monet daje sprzedaż
function W.cenaSprzedazy(pet)
	return floor(W.dochod(pet.id, pet.wariant, pet.rozmiar) * K.SPRZEDAZ)
end

-- cały zwierzak po golu: { id, wariant, rozmiar, szansa, dochod }
function W.losujZwierzaka(strefa, szczescie, los)
	local s = max(1, szczescie)
	local lista = petyStrefy[wpis("STREFY", strefa).id]
	local id = wybierz(lista, rozklad(lista, s), los).id
	local wariant = wybierz(K.WARIANTY, rozklad(K.WARIANTY, szWariantu(s)), los).id
	local rozmiar = wybierz(K.ROZMIARY, rozklad(K.ROZMIARY, szRozmiaru(s)), los).id
	return { id = id, wariant = wariant, rozmiar = rozmiar, szansa = W.szansa(id, wariant, rozmiar), dochod = W.dochod(id, wariant, rozmiar) }
end

---------------------------------------------------------------- notatniki
local function sumaSzans(n)
	local s = 0
	for _, x in n.szanse do s += x end
	return s
end
-- N z napisu „1 in N” dla skilla z tego notatnika (dokładna szansa; szczęście tu nie działa)
function W.szansaSkilla(notatnik, skill)
	local n = wpis("NOTATNIKI", notatnik)
	return jedenNa((n.szanse[wpis("SKILLE", skill).id] or 0) / sumaSzans(n))
end
-- id skilla
function W.losujSkill(notatnik, los)
	local n = wpis("NOTATNIKI", notatnik)
	local x = los:NextNumber() * sumaSzans(n)
	local ostatni
	for _, s in K.SKILLE do -- stała kolejność, bo tabela szans jej nie ma
		local w = n.szanse[s.id]
		if w and w > 0 then
			x -= w
			ostatni = s.id
			if x < 0 then break end
		end
	end
	return ostatni
end
return W
