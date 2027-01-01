--!strict
--[[
	NagrodyDzienneDane — nagrody za wejście do gry każdego dnia (Paweł 26.12.2026, D-354: „system daily reward, gdzie
	gracz dostaje za dzienne logowania nagrody, do maks 7 dni, diamenty, rybki itp.”). Liczby = propozycja.

	Siedem nagród po kolei, po siódmej od nowa. Dzień = doba UTC, jak dzienne questy i VIP. Opuszczony dzień niczego
	nie kasuje: czeka ta sama nagroda. Trzeciego dnia (i siódmego) nagroda jest losowa (Paweł 1.01.2027: „atrakcyjniejsze,
	jakieś np. jajko petów, przedmiot losowy, np. 3 i 7 dzień”): przedmiot co najmniej Rare dla klasy gracza i STARCANDY EGG.
	Rybki rosną z poziomem: `walki` = ile zwykłych walk na poziomie gracza jest warta nagroda (łup zwykłego potwora
	22 + 9 za poziom, jak limit kary w swiat/stan_gracza). Serwer: src/server/NagrodyDzienne, okno: NagrodyDzienneClient.
]]
local Dane = {}

export type Nagroda = { walki: number?, diamenty: number?, boost: string?, boostS: number?, przedmiot: string?, jajka: number? }

Dane.NAGRODY = {
	{ walki = 5 },
	{ diamenty = 15 },
	{ przedmiot = "rare" }, -- losowy przedmiot klasy gracza na jego poziom (serwer kuźni)
	{ diamenty = 25 },
	{ walki = 15 },
	{ boost = "xp", boostS = 900 }, -- ta sama mikstura 2X EXP co w sklepie
	{ diamenty = 75, walki = 30, jajka = 1 }, -- jajko ze sklepu (STARCANDY EGG), pet losowany od razu
} :: { Nagroda }

Dane.LUP = { baza = 22, naPoziom = 9 }
Dane.PAKIET = "nagrody_dzienne"
Dane.ZRODLO = "NagrodyDzienne" -- D.nagrody.zrodla w swiat/stan_gracza

-- Rybki zaokrąglone do dwóch cyfr znaczących (okno i serwer liczą tak samo)
function Dane.rybki(walki: number, poziom: any): number
	local p = if type(poziom) == "number" and poziom == poziom then math.max(1, math.min(math.floor(poziom), 1000)) else 1
	local n = walki * (Dane.LUP.baza + Dane.LUP.naPoziom * (p - 1))
	local krok = 10
	while n / krok >= 100 do
		krok *= 10
	end
	return math.floor(n / krok + 0.5) * krok
end

return Dane
