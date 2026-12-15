--!strict
-- Kuźnia i enchanter (D-214, zatwierdzona przez Karola 1.12.2026 na propozycję Pawła): dane wspólne okien.
-- LICZBY POCHODZĄ Z swiat/kuznia/ustawienia.json (wersjaDanych 1, agent Karola) — składniki przypisane do potworów,
-- wartości szczęścia, tabela szans, zaklęcia. To ręczna kopia na czas atrapy: gdy powstanie pakiet swiat/kuznia,
-- okna wezmą dane z serwera, a ten plik zniknie albo będzie generowany z tamtego źródła.
-- Ta sama funkcja `szanse` liczy losowanie atrapy i tabelę pod przyciskiem „?”.

local Dane = {}

export type Rzadkosc = { id: string, nazwa: string, kolor: Color3 }

-- D-194: rzadkość losuje się dla EGZEMPLARZA (ten sam przedmiot może wypaść jako Common albo Legendary).
-- Unique jest w danych Karola wyłączone (szanse.unique.aktywne = false) — zostaje na liście dla kolorów.
Dane.Rzadkosci = {
	{ id = "Common", nazwa = "COMMON", kolor = Color3.fromRGB(196, 202, 212) },
	{ id = "Rare", nazwa = "RARE", kolor = Color3.fromRGB(84, 164, 255) },
	{ id = "Epic", nazwa = "EPIC", kolor = Color3.fromRGB(194, 104, 255) },
	{ id = "Legendary", nazwa = "LEGENDARY", kolor = Color3.fromRGB(255, 178, 44) },
} :: { Rzadkosc }
Dane.RzadkoscPoId = {} :: { [string]: Rzadkosc }
Dane.StopienRzadkosci = {} :: { [string]: number }
for i, r in ipairs(Dane.Rzadkosci) do
	Dane.RzadkoscPoId[r.id] = r
	Dane.StopienRzadkosci[r.id] = i
end

-- granice: najmniej 4, najwyżej 16 składników na jedno wykucie; cztery sloty, w każdym stos jednego składnika
-- do 16 sztuk (Paweł 1.12: „można dać 16 itemów jednego rodzaju, ale ogólnie na forge maks 16”) — było 4 na slot
Dane.MIN, Dane.MAX, Dane.SLOTY, Dane.NA_SLOT = 4, 16, 4, 16
Dane.SZCZESCIE_MAKS = 192 -- 16 sztuk łupu strażnika (12) — ostatni wiersz tabeli szans

-- krainy: przedmiot należy do krainy przez swój stopień w katalogu (IndeksPrzedmioty.stopien)
Dane.Krainy = {
	{ id = "las", nazwa = "FOREST", kolor = Color3.fromRGB(96, 200, 96) },
	{ id = "bagno", nazwa = "SWAMP", kolor = Color3.fromRGB(150, 120, 220) },
	{ id = "dzungla", nazwa = "JUNGLE", kolor = Color3.fromRGB(255, 160, 70) },
}
Dane.KrainaPoId = {} :: { [string]: any }
Dane.NrKrainy = {} :: { [string]: number }
for i, k in ipairs(Dane.Krainy) do
	Dane.KrainaPoId[k.id] = k
	Dane.NrKrainy[k.id] = i
end

-- składnik = łup jednego gatunku potwora; szczęście sztuki zależy od rangi potwora
Dane.SzczescieRangi = { zwykly = 1, rzadki = 4, straznik = 12 }
Dane.KolorRangi = { zwykly = Color3.fromRGB(150, 156, 170), rzadki = Color3.fromRGB(84, 164, 255), straznik = Color3.fromRGB(255, 178, 44) }
Dane.Skladniki = {
	{ id = "kula_slime", nazwa = "Kula slime'a", kraina = "las", ranga = "zwykly", ikona = "KuzniaSklKulaSlime" },
	{ id = "grzybek_muchomornika", nazwa = "Grzybek muchomornika", kraina = "las", ranga = "zwykly", ikona = "KuzniaSklGrzybek" },
	{ id = "kiel_wilka", nazwa = "Kieł wilka", kraina = "las", ranga = "zwykly", ikona = "KuzniaSklKielWilka" },
	{ id = "mech_trolla", nazwa = "Mech trolla", kraina = "las", ranga = "rzadki", ikona = "KuzniaSklMechTrolla" },
	{ id = "serce_gaju", nazwa = "Serce gaju", kraina = "las", ranga = "straznik", ikona = "KuzniaSklSerceGaju" },
	{ id = "pecherz_rechotka", nazwa = "Pęcherz rechotka", kraina = "bagno", ranga = "zwykly", ikona = "KuzniaSklPecherz" },
	{ id = "zarodnik_bulgotnika", nazwa = "Zarodnik bulgotnika", kraina = "bagno", ranga = "zwykly", ikona = "KuzniaSklZarodnik" },
	{ id = "kora_klodoklapa", nazwa = "Kora kłodokłapa", kraina = "bagno", ranga = "zwykly", ikona = "KuzniaSklKora" },
	{ id = "komin_ropuchy", nazwa = "Komin ropuchy", kraina = "bagno", ranga = "rzadki", ikona = "KuzniaSklKomin" },
	{ id = "perla_topieli", nazwa = "Perła topieli", kraina = "bagno", ranga = "straznik", ikona = "KuzniaSklPerla" },
	{ id = "lisc_zwijogona", nazwa = "Liść zwijogona", kraina = "dzungla", ranga = "zwykly", ikona = "KuzniaSklLisc" },
	{ id = "pylek_gebokwiatu", nazwa = "Pyłek gębokwiatu", kraina = "dzungla", ranga = "zwykly", ikona = "KuzniaSklPylek" },
	{ id = "lupina_kokosa", nazwa = "Łupina kokosa", kraina = "dzungla", ranga = "zwykly", ikona = "KuzniaSklLupina" },
	{ id = "plyta_pancernika", nazwa = "Płyta pancernika", kraina = "dzungla", ranga = "rzadki", ikona = "KuzniaSklPlyta" },
	{ id = "luska_weza", nazwa = "Łuska węża", kraina = "dzungla", ranga = "straznik", ikona = "KuzniaSklLuskaWeza" },
}
Dane.SkladnikPoId = {} :: { [string]: any }
for _, s in ipairs(Dane.Skladniki) do
	(s :: any).szczescie = Dane.SzczescieRangi[s.ranga]
	Dane.SkladnikPoId[s.id] = s
end

-- rodzaje przedmiotów do wykucia: zakładka, sloty katalogu (IndeksPrzedmioty.slot) i sylwetka na kowadle
Dane.Rodzaje = {
	{ id = "Weapon", nazwa = "WEAPON", skrot = "WEAPONS", zakladka = "Weapons", sloty = { Weapon = true, OffHand = true }, sylwetka = "KuzniaSylMiecz" },
	{ id = "Helmet", nazwa = "HELMET", skrot = "HELMETS", zakladka = "Armor", sloty = { Helmet = true }, sylwetka = "KuzniaSylHelm" },
	{ id = "Chest", nazwa = "CHEST", skrot = "CHESTS", zakladka = "Armor", sloty = { Chest = true }, sylwetka = "KuzniaSylNapiersnik" },
	{ id = "Gloves", nazwa = "GLOVES", skrot = "GLOVES", zakladka = "Armor", sloty = { Gloves = true }, sylwetka = "KuzniaSylRekawice" },
	{ id = "Boots", nazwa = "BOOTS", skrot = "BOOTS", zakladka = "Armor", sloty = { Boots = true }, sylwetka = "KuzniaSylButy" },
	{ id = "Belt", nazwa = "BELT", skrot = "BELTS", zakladka = "Armor", sloty = { Belt = true }, sylwetka = "KuzniaSylPas" },
}
Dane.RodzajPoId = {} :: { [string]: any }
for _, r in ipairs(Dane.Rodzaje) do
	Dane.RodzajPoId[r.id] = r
end

-- tabela szans: { szczęście, Common %, Rare %, Epic %, Legendary % }; między wierszami liniowo, poza tabelą skrajne
local TABELA = {
	{ 4, 85, 12, 3, 0.03 },
	{ 16, 66, 22, 11.5, 0.5 },
	{ 48, 39, 33, 26, 2 },
	{ 96, 22, 33, 40, 5 },
	{ 192, 10, 30, 52, 8 },
}
Dane.ProgiSzczescia = { 16, 48, 96, 192 }

function Dane.szanse(szczescie: number): { [string]: number }
	local a, b = TABELA[1], TABELA[#TABELA]
	local t = 0
	if szczescie >= b[1] then
		a, t = b, 0
	elseif szczescie > a[1] then
		for i = 1, #TABELA - 1 do
			if szczescie <= TABELA[i + 1][1] then
				a, b = TABELA[i], TABELA[i + 1]
				t = (szczescie - a[1]) / (b[1] - a[1])
				break
			end
		end
	else
		b = a
	end
	local w, suma = {}, 0
	for i, r in ipairs(Dane.Rzadkosci) do
		local v = a[i + 1] + (b[i + 1] - a[i + 1]) * t
		w[r.id] = v
		suma += v
	end
	for id, v in pairs(w) do
		w[id] = v / suma
	end
	return w
end

-- suma szczęścia wsadu { [idSkładnika] = ile } i liczba sztuk
function Dane.szczescieWsadu(wsad: { [string]: number }): (number, number)
	local suma, sztuk = 0, 0
	for id, ile in pairs(wsad) do
		local s = Dane.SkladnikPoId[id]
		if s and ile > 0 then
			suma += s.szczescie * ile
			sztuk += ile
		end
	end
	return suma, sztuk
end

-- ZAKLĘCIA — PROPOZYCJA PAWŁA z 1.12.2026 dla agenta Karola (pytanie 148), RÓŻNA od swiat/kuznia/ustawienia.json:
-- każde zaklęcie ma STAŁĄ rzadkość (rzadsze = mocniejszy rodzaj premii) i trzy TIERY I–III (siła wylosowanej sztuki).
-- Obok efektów przy trafieniu dochodzą premie procentowe do broni: obrażenia, obrażenia krytyczne, szansa krytyka,
-- przebicie pancerza, kradzież życia. Zaklina się tylko broń. Wszystkie liczby robocze.
-- wzor: %s = wartość tieru (albo „4 / 8 / 12” na liście zaklęć)
Dane.Zaklecia = {
	{ id = "trucizna", nazwa = "VENOM", ikona = "EnchanterZakTrucizna", rzadkosc = "Common", wzor = "Poison on %s%% of hits", wartosci = { 10, 15, 20 } },
	{ id = "podpalenie", nazwa = "FLAME", ikona = "EnchanterZakOgien", rzadkosc = "Common", wzor = "Burn on %s%% of hits", wartosci = { 10, 15, 20 } },
	{ id = "obrazenia", nazwa = "SHARPNESS", ikona = "EnchanterZakObrazenia", rzadkosc = "Common", wzor = "+%s%% weapon damage", wartosci = { 4, 8, 12 } },
	{ id = "mroz", nazwa = "FROST", ikona = "EnchanterZakLod", rzadkosc = "Rare", wzor = "Slow on %s%% of hits", wartosci = { 12, 18, 25 } },
	{ id = "krwawienie", nazwa = "BLEED", ikona = "EnchanterZakKrew", rzadkosc = "Rare", wzor = "Bleed on %s%% of hits", wartosci = { 12, 18, 25 } },
	{ id = "szansa_kryt", nazwa = "PRECISION", ikona = "EnchanterZakSzansaKryt", rzadkosc = "Rare", wzor = "+%s%% critical chance", wartosci = { 2, 4, 6 } },
	{ id = "kryt", nazwa = "BRUTALITY", ikona = "EnchanterZakKrytyk", rzadkosc = "Epic", wzor = "+%s%% critical damage", wartosci = { 15, 25, 40 } },
	{ id = "piorun", nazwa = "THUNDER", ikona = "EnchanterZakPiorun", rzadkosc = "Epic", wzor = "Magic strike on %s%% of hits", wartosci = { 15, 22, 30 } },
	{ id = "przebicie", nazwa = "PIERCING", ikona = "EnchanterZakPrzebicie", rzadkosc = "Epic", wzor = "Ignores %s%% of enemy armor", wartosci = { 8, 14, 20 } },
	{ id = "wampiryzm", nazwa = "LIFESTEAL", ikona = "EnchanterZakWampiryzm", rzadkosc = "Legendary", wzor = "Heals %s%% of damage dealt", wartosci = { 3, 5, 8 } },
	{ id = "swiatlo", nazwa = "RADIANCE", ikona = "EnchanterZakSwiatlo", rzadkosc = "Legendary", wzor = "Heal on %s%% of hits", wartosci = { 20, 30, 40 } },
}
Dane.SzanseRzadkosciZaklec = { Common = 0.60, Rare = 0.28, Epic = 0.10, Legendary = 0.02 } -- z danych Karola (enchanter.szanse)
Dane.Tiery = { { nazwa = "I", szansa = 0.6 }, { nazwa = "II", szansa = 0.3 }, { nazwa = "III", szansa = 0.1 } }

-- szansa każdego zaklęcia: udział jego rzadkości dzielony równo między zaklęcia tej rzadkości
function Dane.szanseZaklec(): { [string]: number }
	local ile: { [string]: number } = {}
	for _, z in ipairs(Dane.Zaklecia) do
		ile[z.rzadkosc] = (ile[z.rzadkosc] or 0) + 1
	end
	local w = {}
	for _, z in ipairs(Dane.Zaklecia) do
		w[z.id] = Dane.SzanseRzadkosciZaklec[z.rzadkosc] / ile[z.rzadkosc]
	end
	return w
end

function Dane.opisZaklecia(z: any, tier: number): string
	return string.format(z.wzor, tostring(z.wartosci[tier]))
end

function Dane.opisTierow(z: any): string
	return string.format(z.wzor, table.concat(z.wartosci, " / "))
end

-- losowanie z tabeli { [id] = ułamek }; kolejnosc = lista id (stała kolejność, żeby wynik nie zależał od pairs)
function Dane.losuj(szanse: { [string]: number }, kolejnosc: { string }, rng: Random): string
	local x, acc = rng:NextNumber(), 0
	for _, id in ipairs(kolejnosc) do
		acc += szanse[id] or 0
		if x <= acc then
			return id
		end
	end
	return kolejnosc[#kolejnosc]
end

return Dane
