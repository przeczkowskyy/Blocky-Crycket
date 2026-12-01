--!strict
-- Kuźnia i enchanter (propozycja Pawła 1.12.2026, pytanie 145): dane wspólne okien.
-- Notatka: B&C/Produkcja/Prompt dla agenta Karola — kuźnia i enchanter (2026-12-01).md.
-- WSZYSTKIE LICZBY SĄ ROBOCZE (atrapa do obejrzenia okien) — wagi rzadkości, wartości szczęścia składników i lista
-- zaklęć należą do balansu po stronie Karola. Ta sama funkcja `szanse` liczy losowanie i tabelę pod przyciskiem „?”,
-- więc gracz widzi dokładnie te szanse, z których losuje gra.

local Dane = {}

export type Rzadkosc = { id: string, nazwa: string, kolor: Color3, waga: number }

-- D-194: Common, Rare, Epic, Legendary, Unique
Dane.Rzadkosci = {
	{ id = "Common", nazwa = "COMMON", kolor = Color3.fromRGB(196, 202, 212), waga = 70 },
	{ id = "Rare", nazwa = "RARE", kolor = Color3.fromRGB(84, 164, 255), waga = 22 },
	{ id = "Epic", nazwa = "EPIC", kolor = Color3.fromRGB(194, 104, 255), waga = 6.5 },
	{ id = "Legendary", nazwa = "LEGENDARY", kolor = Color3.fromRGB(255, 178, 44), waga = 1.4 },
	{ id = "Unique", nazwa = "UNIQUE", kolor = Color3.fromRGB(255, 92, 150), waga = 0.1 },
} :: { Rzadkosc }
Dane.RzadkoscPoId = {} :: { [string]: Rzadkosc }
Dane.StopienRzadkosci = {} :: { [string]: number }
for i, r in ipairs(Dane.Rzadkosci) do
	Dane.RzadkoscPoId[r.id] = r
	Dane.StopienRzadkosci[r.id] = i
end

-- kuźnia: najmniej 4, najwyżej 16 składników — cztery sloty, w każdym stos do czterech sztuk jednego składnika
Dane.MIN, Dane.MAX, Dane.SLOTY, Dane.NA_SLOT = 4, 16, 4, 4
Dane.SZCZESCIE_MAKS = 640 -- pełna skala wskaźnika (16 sztuk najlepszego składnika)

-- składnik: łup z potworów; `szczescie` = o ile jedna sztuka podnosi wskaźnik (boss wielokrotnie więcej)
Dane.Skladniki = {
	{ id = "sluz", nazwa = "Slime Goo", ikona = "KuzniaSklSluz", szczescie = 1 },
	{ id = "kiel", nazwa = "Wolf Fang", ikona = "KuzniaSklKiel", szczescie = 2 },
	{ id = "kosc", nazwa = "Old Bone", ikona = "KuzniaSklKosc", szczescie = 2 },
	{ id = "grzyb", nazwa = "Red Mushroom", ikona = "KuzniaSklGrzyb", szczescie = 3 },
	{ id = "skrzydlo", nazwa = "Bat Wing", ikona = "KuzniaSklSkrzydlo", szczescie = 4 },
	{ id = "jedwab", nazwa = "Spider Silk", ikona = "KuzniaSklJedwab", szczescie = 5 },
	{ id = "serce", nazwa = "Crystal Heart", ikona = "KuzniaSklSerce", szczescie = 25 },
	{ id = "luska", nazwa = "Dragon Scale", ikona = "KuzniaSklLuska", szczescie = 40 },
}
Dane.SkladnikPoId = {} :: { [string]: any }
for _, s in ipairs(Dane.Skladniki) do
	Dane.SkladnikPoId[s.id] = s
end

-- rodzaje przedmiotów do wykucia: zakładka, sloty katalogu (IndeksPrzedmioty.slot) i sylwetka na kowadle
Dane.Rodzaje = {
	{ id = "Weapon", nazwa = "WEAPON", zakladka = "Weapons", sloty = { Weapon = true, OffHand = true }, sylwetka = "KuzniaSylMiecz" },
	{ id = "Helmet", nazwa = "HELMET", zakladka = "Armor", sloty = { Helmet = true }, sylwetka = "KuzniaSylHelm" },
	{ id = "Chest", nazwa = "CHEST", zakladka = "Armor", sloty = { Chest = true }, sylwetka = "KuzniaSylNapiersnik" },
	{ id = "Gloves", nazwa = "GLOVES", zakladka = "Armor", sloty = { Gloves = true }, sylwetka = "KuzniaSylRekawice" },
	{ id = "Boots", nazwa = "BOOTS", zakladka = "Armor", sloty = { Boots = true }, sylwetka = "KuzniaSylButy" },
	{ id = "Belt", nazwa = "BELT", zakladka = "Armor", sloty = { Belt = true }, sylwetka = "KuzniaSylPas" },
}
Dane.RodzajPoId = {} :: { [string]: any }
for _, r in ipairs(Dane.Rodzaje) do
	Dane.RodzajPoId[r.id] = r
end

-- zaklęcia enchantera (lista przykładowa; silnik walki zna dziś podpalenie i truciznę)
Dane.Zaklecia = {
	{ id = "podpalenie", nazwa = "FLAME", ikona = "EnchanterZakOgien", rzadkosc = "Common", opis = "Hits can set the enemy on fire" },
	{ id = "trucizna", nazwa = "VENOM", ikona = "EnchanterZakTrucizna", rzadkosc = "Common", opis = "Hits can poison the enemy" },
	{ id = "mroz", nazwa = "FROST", ikona = "EnchanterZakLod", rzadkosc = "Rare", opis = "Hits slow enemy mana gain" },
	{ id = "piorun", nazwa = "THUNDER", ikona = "EnchanterZakPiorun", rzadkosc = "Epic", opis = "Critical hits strike twice" },
	{ id = "cien", nazwa = "SHADOW", ikona = "EnchanterZakCien", rzadkosc = "Legendary", opis = "Steals life with every hit" },
	{ id = "swiatlo", nazwa = "RADIANCE", ikona = "EnchanterZakSwiatlo", rzadkosc = "Unique", opis = "Hits ignore part of enemy armor" },
}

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

-- szanse rzadkości przy danym szczęściu: każdy stopień wyżej mnoży wagę przez (1 + szczęście / 200); suma = 1
function Dane.szanse(szczescie: number): { [string]: number }
	local m = 1 + math.max(0, szczescie) / 200
	local wagi, suma = {}, 0
	for i, r in ipairs(Dane.Rzadkosci) do
		local w = r.waga * m ^ (i - 1)
		wagi[r.id] = w
		suma += w
	end
	for id, w in pairs(wagi) do
		wagi[id] = w / suma
	end
	return wagi
end

-- szansa każdego zaklęcia: szansa jego rzadkości dzielona między zaklęcia tej rzadkości (rzadkości bez zaklęć odpadają)
function Dane.szanseZaklec(szczescie: number): { [string]: number }
	local r = Dane.szanse(szczescie)
	local ile: { [string]: number } = {}
	for _, z in ipairs(Dane.Zaklecia) do
		ile[z.rzadkosc] = (ile[z.rzadkosc] or 0) + 1
	end
	local w, suma = {}, 0
	for _, z in ipairs(Dane.Zaklecia) do
		w[z.id] = r[z.rzadkosc] / ile[z.rzadkosc]
		suma += w[z.id]
	end
	for id, v in pairs(w) do
		w[id] = v / suma
	end
	return w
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
