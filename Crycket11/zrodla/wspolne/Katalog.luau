-- Wszystko, co można kupić, wylosować i pokonać. `id` są stałe (używają ich modele, grafiki i zapis gracza); liczby stroi balans.
-- Kolejność butów, bramek i zwierzaków jest taka jak na arkuszach wzorów (Sejf/Technika/Umowa agentów.md).
local RGB = Color3.fromRGB
local K = {}

-- karty w sklepach: co trzy przedmioty inny kolor
K.KOLORY = { "Green", "Blue", "Pink", "Gold" }

-- szybkosc: dodatek w procentach; sila: mnożnik siły kopnięcia (1 = bez zmian)
K.BUTY = {
	{ id = "but01", nazwa = "Canvas Kicks", cena = 100, szybkosc = 5, sila = 1 },
	{ id = "but02", nazwa = "Leaf Cleats", cena = 500, szybkosc = 10, sila = 1 },
	{ id = "but03", nazwa = "Puddle Boots", cena = 4000, szybkosc = 15, sila = 1 },
	{ id = "but04", nazwa = "Sky Runners", cena = 16000, szybkosc = 21, sila = 1.05 },
	{ id = "but05", nazwa = "Frost Spikes", cena = 70000, szybkosc = 27, sila = 1.10 },
	{ id = "but06", nazwa = "Wave Riders", cena = 1.8e6, szybkosc = 33, sila = 1.15 },
	{ id = "but07", nazwa = "Icing Kicks", cena = 7e6, szybkosc = 40, sila = 1.22 },
	{ id = "but08", nazwa = "Bubble Boosters", cena = 2.5e7, szybkosc = 47, sila = 1.30 },
	{ id = "but09", nazwa = "Royal Paws", cena = 1.2e8, szybkosc = 54, sila = 1.40 },
	{ id = "but10", nazwa = "Bolt Strikers", cena = 1.2e9, szybkosc = 62, sila = 1.55 },
	{ id = "but11", nazwa = "Lava Stompers", cena = 3e10, szybkosc = 71, sila = 1.75 },
	{ id = "but12", nazwa = "Angel Wings", cena = 1.5e11, szybkosc = 80, sila = 2 },
}
-- kop: ile siły daje jedno kopnięcie treningowe
K.BRAMKI = {
	{ id = "bramka01", nazwa = "Stick Goal", cena = 0, kop = 1 },
	{ id = "bramka02", nazwa = "Cardboard Goal", cena = 250, kop = 2 },
	{ id = "bramka03", nazwa = "Training Goal", cena = 750, kop = 4 },
	{ id = "bramka04", nazwa = "Neon Street Goal", cena = 7500, kop = 10 },
	{ id = "bramka05", nazwa = "Ice Goal", cena = 28000, kop = 25 },
	{ id = "bramka06", nazwa = "Pirate Goal", cena = 450000, kop = 60 },
	{ id = "bramka07", nazwa = "Candy Goal", cena = 1.2e7, kop = 160 },
	{ id = "bramka08", nazwa = "Royal Goal", cena = 5e7, kop = 450 },
	{ id = "bramka09", nazwa = "Dragon Goal", cena = 1e10, kop = 1200 },
}

K.RZADKOSCI = {
	common = { nazwa = "COMMON", kolor = RGB(186, 190, 202), nr = 1 },
	uncommon = { nazwa = "UNCOMMON", kolor = RGB(110, 226, 120), nr = 2 },
	rare = { nazwa = "RARE", kolor = RGB(84, 176, 255), nr = 3 },
	epic = { nazwa = "EPIC", kolor = RGB(178, 96, 255), nr = 4 },
	legendary = { nazwa = "LEGENDARY", kolor = RGB(255, 200, 60), nr = 5 },
}
-- Żaden zwierzak nie jest „rare” z rodzaju: tę klasę (Wzory.klasa) ma ten, kto jest co najmniej tyle razy rzadszy od zwykłego „uncommon” swojej strefy
K.RARE = 3
-- szczescie: mnożnik szczęścia; sila: dodaje się do siły kopnięcia. id = folder w Pojedynek/Ataki
K.SKILLE = {
	{ id = "zwykly", nazwa = "Plain Kick", rzadkosc = "common", szczescie = 1, sila = 0, zawsze = true },
	{ id = "dzwiek", nazwa = "Sonic Fracture", rzadkosc = "common", szczescie = 1.5, sila = 30 },
	{ id = "klebek", nazwa = "Galaxy Yarn", rzadkosc = "uncommon", szczescie = 2, sila = 150 },
	{ id = "czas", nazwa = "Zero Hour", rzadkosc = "rare", szczescie = 3, sila = 800 },
	{ id = "zycia", nazwa = "Nine Lives", rzadkosc = "epic", szczescie = 5, sila = 3000 },
	{ id = "smok", nazwa = "Inkborn Dragon", rzadkosc = "legendary", szczescie = 10, sila = 20000 },
}
-- szanse: waga każdego skilla w danym notatniku
K.NOTATNIKI = {
	{ id = "notes1", nazwa = "School Notebook", tier = 1, cena = 1000, szanse = { dzwiek = 72, klebek = 25, czas = 2.7, zycia = 0.28, smok = 0.02 } },
	{ id = "notes2", nazwa = "Leather Notebook", tier = 2, cena = 500000, szanse = { dzwiek = 20, klebek = 45, czas = 31.4, zycia = 3.5, smok = 0.1 } },
	{ id = "notes3", nazwa = "Ancient Notebook", tier = 3, cena = 2.5e8, szanse = { klebek = 25, czas = 45, zycia = 26, smok = 4 } },
}

-- obrona: folder w Pojedynek/Obrony; maks: największy mnożnik szczęścia; droga: ile studów biegu bez butów ładuje go do pełna (w butach mniej, patrz K.PED)
K.STREFY = {
	{ id = "trawa", nazwa = "MEADOW PITCH", sila = 25, obrona = "zwykla", bramkarz = "Rookie Keeper", maks = 3, droga = 220, obroncy = 1 },
	{ id = "pustynia", nazwa = "DESERT ARENA", sila = 6000, obrona = "twierdza", bramkarz = "Lucky Fortress", maks = 6, droga = 380, obroncy = 2 },
	{ id = "candy", nazwa = "CANDY STADIUM", sila = 900000, obrona = "tytan", bramkarz = "Cardboard Titan", maks = 12, droga = 620, obroncy = 3 },
}

-- szansa: „1 in N” bez szczęścia; dochod: monety na sekundę zwykłego zwierzaka
K.PETY = {
	{ id = "krolik", nazwa = "Clover Bunny", strefa = "trawa", rzadkosc = "common", szansa = 1, dochod = 2 },
	{ id = "kaczka", nazwa = "Striker Duck", strefa = "trawa", rzadkosc = "uncommon", szansa = 6, dochod = 8 },
	{ id = "lis", nazwa = "Winger Fox", strefa = "trawa", rzadkosc = "epic", szansa = 60, dochod = 45 },
	{ id = "jelen", nazwa = "Golden Stag", strefa = "trawa", rzadkosc = "legendary", szansa = 800, dochod = 350 },
	{ id = "jez", nazwa = "Cactus Hedgehog", strefa = "pustynia", rzadkosc = "common", szansa = 1, dochod = 25 },
	{ id = "fenek", nazwa = "Dune Fennec", strefa = "pustynia", rzadkosc = "uncommon", szansa = 8, dochod = 100 },
	{ id = "skarabeusz", nazwa = "Golden Scarab", strefa = "pustynia", rzadkosc = "epic", szansa = 120, dochod = 700 },
	{ id = "sfinks", nazwa = "Little Sphinx", strefa = "pustynia", rzadkosc = "legendary", szansa = 2500, dochod = 6000 },
	{ id = "mis", nazwa = "Gummy Bear", strefa = "candy", rzadkosc = "common", szansa = 1, dochod = 350 },
	{ id = "chomik", nazwa = "Cupcake Hamster", strefa = "candy", rzadkosc = "uncommon", szansa = 10, dochod = 1500 },
	{ id = "owca", nazwa = "Cotton Sheep", strefa = "candy", rzadkosc = "epic", szansa = 250, dochod = 15000 },
	{ id = "smoczek", nazwa = "Rainbow Dragon", strefa = "candy", rzadkosc = "legendary", szansa = 8000, dochod = 180000 },
}
-- kolejność od najzwyklejszego; szansa „1 in N”, mnoznik dochodu
K.WARIANTY = {
	{ id = "zwykly", nazwa = "", szansa = 1, mnoznik = 1 },
	{ id = "gold", nazwa = "GOLD", szansa = 15, mnoznik = 3 },
	{ id = "rainbow", nazwa = "RAINBOW", szansa = 100, mnoznik = 8 },
	{ id = "diamond", nazwa = "DIAMOND", szansa = 600, mnoznik = 25 },
}
K.ROZMIARY = {
	{ id = "small", nazwa = "SMALL", szansa = 1, mnoznik = 0.5, skala = 0.75 },
	{ id = "normal", nazwa = "", szansa = 2, mnoznik = 1, skala = 1 },
	{ id = "big", nazwa = "BIG", szansa = 12, mnoznik = 2, skala = 1.5 },
	{ id = "huge", nazwa = "HUGE", szansa = 80, mnoznik = 5, skala = 2.2 },
	{ id = "colossal", nazwa = "COLOSSAL", szansa = 700, mnoznik = 15, skala = 3.2 },
}

K.GRACZ = { szybkosc = 17 } -- studów na sekundę bez butów
K.TRENING = { odstep = 0.9 } -- sekundy między kopnięciami
K.POZIOM = { xp = 10, przyrost = 5, sila = 0.01 } -- kopnięcia do 2. poziomu, o ile więcej na każdy następny, dodatek do siły za poziom
-- odstep: najmniej sekund między strzałami (od tylu sekund po strzale liczy się też nowy bieg); zapas: o ile serwer wybacza różnice w pomiarze drogi
K.STRZAL = { odstep = 3, zapas = 1.1, sekundy = 0.75 }
K.LOSOWANIE = { wariant = 0.5, rozmiar = 0.5 } -- wykładnik: jak mocno szczęście działa na wariant i wielkość (1 = tak jak na zwierzaka)
K.SPRZEDAZ = 60 -- zwierzaka sprzedaje się za tyle sekund jego dochodu
K.MIEJSCA, K.MIEJSCA_MAKS = 5, 20 -- zwierzaki w zagrodzie: na początku i po wszystkich ulepszeniach
K.CENY_MIEJSC = { 250, 750, 2500, 8000, 25000, 100000, 500000, 2.5e6, 1e7, 4e7, 2.5e8, 4e9, 4e10, 2.5e11, 1e12 } -- za 6., 7., … 20. miejsce
K.PED = 2.5 -- jak mocno szybkość ładuje szczęście: 1 = tylko od drogi; 2.5 = buty +10% ładują ×1.27, +33% ×2.04, +80% ×4.35 szybciej niż bez butów
K.PLECAK = 100 -- zwierzaki w plecaku; gdy brakuje miejsca, najsłabszy sprzedaje się sam
K.NOTESY = 40 -- nieotwarte notatniki
K.GRACZE = 6 -- tyle jest zagród
K.PASEK = 9 -- miejsca na dole ekranu: 1 bramka, dalej notatniki

-- wyszukiwanie po id
K.wg = {}
for _, n in { "BUTY", "BRAMKI", "SKILLE", "NOTATNIKI", "STREFY", "PETY", "WARIANTY", "ROZMIARY" } do
	local w = {}
	for i, x in K[n] do
		x.nr = i
		w[x.id] = x
	end
	K.wg[n] = w
end
return K
