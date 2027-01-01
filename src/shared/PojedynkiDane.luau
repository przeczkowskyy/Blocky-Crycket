--!strict
--[[
	PojedynkiDane — pojedynki graczy i tygodniowy ranking (Paweł 1.01.2027, D-373: „klikanie E na graczy, wyzywanie na
	pojedynki”; „tablica honoru… gracze, bijąc się między sobą, dostają rybki oraz punkty… co tydzień za miejsca rankingowe
	nagrody: rybki, diamenty, itemy”). Zasady od Pawła, liczby = propozycja.

	Tydzień: od poniedziałku 00:00 UTC. Punkty startują co tydzień od zera. Serwer: src/server/Pojedynki, okno i
	zaproszenia: src/client/PojedynkiClient, wypłaty: src/server/NagrodyWspolne.
]]
local Dane = {}

Dane.PAKIET = "pojedynki" -- dane w profilu gracza (Sygnaly/DanePakietu)
Dane.ZRODLO = "Pojedynki" -- D.nagrody.zrodla w swiat/stan_gracza
Dane.KONTENER = "Pojedynki" -- folder w Workspace (Zdalne/RozpocznijWalke2 dla odtwarzacza walk); tworzy go serwer
Dane.MAGAZYN = "RankingPojedynkow" -- OrderedDataStore, zakres „t<numer tygodnia>”, klucz = UserId

Dane.ZASIEG = 9 -- studów: od kiedy widać „E” przy graczu
Dane.ZASIEG_SERWERA = 45 -- studów: tyle może dzielić graczy przy przyjęciu wyzwania
Dane.WAZNE_S = 15 -- tyle czeka zaproszenie
Dane.PRZERWA_PARY_S = 20 -- następne zaproszenie do tej samej osoby
Dane.PRZERWA_PO_ODMOWACH_S = 300 -- po dwóch odmowach z rzędu
Dane.ARENY = { "las", "bagno", "dzungla", "pustynia", "gory" } -- losowana dla obu graczy ta sama

-- Rybki: ile zwykłych walk na poziomie gracza jest wart pojedynek (wzór jak w nagrodach dziennych)
Dane.LUP = { baza = 22, naPoziom = 9 }
Dane.RYBKI_MAKS = 1000000
Dane.WALKI_WYGRANA, Dane.WALKI_PRZEGRANA = 3, 1
Dane.PLATNE_DZIENNIE = 20 -- tyle pojedynków dziennie daje Rybki
Dane.CZAS_MAKS_S = 60 -- dłuższy pojedynek serwer liczy jeszcze raz, obaj biją wtedy tyle samo razy mocniej…
Dane.CZAS_CEL_S = 40 -- …tak, żeby trwał mniej więcej tyle
Dane.PARA_DZIENNIE = 3 -- tyle pojedynków dziennie z tą samą osobą daje punkty i Rybki

-- Punkty: wygrana 5–35 (więcej za silniejszego), przegrana zabiera ćwierć tego, co zyskał zwycięzca; nigdy poniżej zera
Dane.PUNKTY = { baza = 20, zakres = 15, minimum = 5, zaPrzegrana = 0.25 }

Dane.NA_LISCIE = 50 -- tylu graczy pokazuje okno
Dane.LICZONYCH = 500 -- dalej pokazujemy „500+”

--[[ Nagrody za tydzień, od najwyższego miejsca. doMiejsca: ostatnie miejsce progu; punkty: ile trzeba mieć co najmniej
	(przy małej liczbie graczy pierwsze miejsce nie jest za jedną wygraną — kto ma mniej, dostaje następny próg).
	walki → Rybki jak wyżej, pety = losowe legendarne pety, przedmiot = najniższa rzadkość losowego przedmiotu klasy gracza. ]]
export type Prog = { doMiejsca: number, nazwa: string, punkty: number, walki: number, diamenty: number, pety: number?, przedmiot: string? }
Dane.PROGI = {
	{ doMiejsca = 1, nazwa = "1", punkty = 100, walki = 150, diamenty = 500, pety = 3, przedmiot = "legendary" },
	{ doMiejsca = 2, nazwa = "2", punkty = 100, walki = 100, diamenty = 300, pety = 2, przedmiot = "epic" },
	{ doMiejsca = 3, nazwa = "3", punkty = 100, walki = 75, diamenty = 200, pety = 1, przedmiot = "epic" },
	{ doMiejsca = 10, nazwa = "4-10", punkty = 50, walki = 50, diamenty = 120, przedmiot = "epic" },
	{ doMiejsca = 50, nazwa = "11-50", punkty = 20, walki = 30, diamenty = 80, przedmiot = "rare" },
	{ doMiejsca = 100, nazwa = "51-100", punkty = 1, walki = 20, diamenty = 50 },
	{ doMiejsca = 500, nazwa = "101-500", punkty = 1, walki = 12, diamenty = 30 },
	{ doMiejsca = math.huge, nazwa = "500+", punkty = 1, walki = 6, diamenty = 15 },
} :: { Prog }

-- numer tygodnia (1.01.1970 był czwartkiem, pierwszy poniedziałek = doba 4) i sekundy do jego końca
function Dane.tydzien(czas: number): number
	return (czas // 86400 - 4) // 7
end
function Dane.doKonca(czas: number): number
	return ((Dane.tydzien(czas) + 1) * 7 + 4) * 86400 - czas
end

-- Rybki zaokrąglone do dwóch cyfr znaczących
function Dane.rybki(walki: number, poziom: any): number
	local p = if type(poziom) == "number" and poziom == poziom then math.max(1, math.min(math.floor(poziom), 1000)) else 1
	local n = walki * (Dane.LUP.baza + Dane.LUP.naPoziom * (p - 1))
	local krok = 10
	while n / krok >= 100 do
		krok *= 10
	end
	return math.min(Dane.RYBKI_MAKS, math.floor(n / krok + 0.5) * krok)
end

-- punkty zwycięzcy: poziomy obu stron; różnica liczona względem wyższego poziomu
function Dane.zaWygrana(moj: number, jego: number): number
	local P = Dane.PUNKTY
	local r = (jego - moj) / math.max(10, moj, jego) * 2 * P.zakres
	return math.max(P.minimum, math.floor(P.baza + math.max(-P.zakres, math.min(P.zakres, r)) + 0.5))
end
function Dane.zaPrzegrana(zyskZwyciezcy: number): number
	return math.max(1, math.floor(zyskZwyciezcy * Dane.PUNKTY.zaPrzegrana + 0.5))
end

-- próg nagrody: miejsce i zdobyte punkty; nil = bez nagrody (zero punktów)
function Dane.prog(miejsce: number, punkty: number): number?
	for i, p in ipairs(Dane.PROGI) do
		if miejsce <= p.doMiejsca and punkty >= p.punkty then
			return i
		end
	end
	return nil
end

-- dziennik walki oczami drugiego gracza: strony zamienione miejscami, wynik odwrotny
function Dane.lustro(walka: any): any
	local function druga(s: any): any
		return if s == "gracz" then "wrog" elseif s == "wrog" then "gracz" else s
	end
	local w = table.clone(walka)
	w.strony = { gracz = walka.strony.wrog, wrog = walka.strony.gracz }
	w.wynik = if walka.wynik == "wygrana" then "przegrana" else "wygrana"
	w.dziennik = {}
	for i, z in ipairs(walka.dziennik) do
		local n = table.clone(z)
		n.kto, n.cel = druga(z.kto), druga(z.cel)
		n.hp_gracz, n.hp_wrog = z.hp_wrog, z.hp_gracz
		n.mana_gracz, n.mana_wrog = z.mana_wrog, z.mana_gracz
		w.dziennik[i] = n
	end
	return w
end

return Dane
