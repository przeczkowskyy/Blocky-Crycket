--!strict
-- Kocia armia: wszystkie liczby i nazwy gry w jednym miejscu. Napisy dla gracza po angielsku.
-- Układ toru: p = postęp w stronę bazy (0 = start), b = bok (-16..16).
local D = {}

D.TOR = { dlugosc = 236, bok = 15, rzedy = { 66, 112, 158 }, baza = 206, start = 4 }
D.CZAS = 100 -- sekundy na bazę, potem Król się budzi
D.PROBA = true -- prywatna próba: sklep rozdaje wszystko za darmo; przed otwarciem gry zmienić na false
-- siła baz i zarobek: wartość na bazie 1 i mnożnik na każdą następną (ustawione próbą testy/tempo.luau)
D.SKALA = { hp = 150, hpX = 2.05, hpSwiat = 2.8, hpX2 = 2, sila = 9, silaX = 1.42, ryb = 45, rybX = 1.55 }

------------------------------------------------------------------ rzadkości
export type Rzadkosc = { nazwa: string, kolor: string, ciemny: string, stopien: number }
D.rzadkosci = {
	common = { nazwa = "COMMON", kolor = "#D9D3CE", ciemny = "#8D8480", stopien = 1 },
	uncommon = { nazwa = "UNCOMMON", kolor = "#7BE07A", ciemny = "#2E9E4B", stopien = 2 },
	rare = { nazwa = "RARE", kolor = "#4FB4FF", ciemny = "#1F6FD6", stopien = 3 },
	epic = { nazwa = "EPIC", kolor = "#C77BFF", ciemny = "#7A35D8", stopien = 4 },
	legendary = { nazwa = "LEGENDARY", kolor = "#FFC23D", ciemny = "#F07A1D", stopien = 5 },
	mythic = { nazwa = "MYTHIC", kolor = "#FF5FA8", ciemny = "#B01469", stopien = 6 },
	secret = { nazwa = "SECRET", kolor = "#1B1022", ciemny = "#FF9A2E", stopien = 7 },
} :: { [string]: Rzadkosc }

------------------------------------------------------------------ odmiany tego samego kota
D.odmiany = {
	{ id = "zwykly", nazwa = "", moc = 1, szansa = 1 },
	{ id = "zloty", nazwa = "GOLDEN", moc = 2, szansa = 20 },
	{ id = "teczowy", nazwa = "RAINBOW", moc = 5, szansa = 200 },
}
D.GWIAZDKA = 1.6 -- każda gwiazdka mnoży moc
D.GWIAZDKI = 5
D.DO_LACZENIA = 3 -- tyle takich samych kotów daje jedną gwiazdkę

------------------------------------------------------------------ role: wagi życia i obrażeń
D.role = {
	tank = { hp = 1.9, dps = 0.6, pred = 15, zasieg = 4.2, tempo = 1.1, nazwa = "TANK" },
	fighter = { hp = 1, dps = 1, pred = 18, zasieg = 4.2, tempo = 0.8, nazwa = "FIGHTER" },
	runner = { hp = 0.55, dps = 1.15, pred = 27, zasieg = 4, tempo = 0.45, nazwa = "RUNNER" },
	shooter = { hp = 0.45, dps = 1.1, pred = 16, zasieg = 27, tempo = 1.2, nazwa = "SHOOTER" },
	helper = { hp = 0.9, dps = 0.45, pred = 17, zasieg = 5, tempo = 1, nazwa = "HELPER" },
	bomber = { hp = 0.5, dps = 6, pred = 30, zasieg = 5, tempo = 1, nazwa = "BOMBER" },
	giant = { hp = 1.7, dps = 1.15, pred = 13, zasieg = 6, tempo = 1.5, nazwa = "GIANT" },
}

------------------------------------------------------------------ skrzynki: każda ma własne koty, własne szanse i większe otwarcie
export type Skrzynka = {
	id: string, nazwa: string, cena: number, baza: number, moc: number, opis: string,
	koty: { { kot: string, szansa: number } },
}
-- „szansa” = 1 na tyle; pierwszy kot bierze resztę do 100%
D.skrzynki = {
	{ id = "karton", nazwa = "CARDBOARD BOX", cena = 25, baza = 0, moc = 1, opis = "It moves by itself.",
		koty = { { kot = "box", szansa = 2 }, { kot = "loaf", szansa = 4 }, { kot = "sock", szansa = 6 }, { kot = "bucket", szansa = 16 }, { kot = "yarn", szansa = 60 } } },
	{ id = "puszka", nazwa = "FISH TIN", cena = 110, baza = 3, moc = 2.6, opis = "Smells like victory.",
		koty = { { kot = "cone", szansa = 2 }, { kot = "plane", szansa = 3 }, { kot = "chef", szansa = 7 }, { kot = "umbrella", szansa = 25 }, { kot = "sushi", szansa = 150 } } },
	{ id = "zabawki", nazwa = "TOY CRATE", cena = 600, baza = 6, moc = 7, opis = "Do not shake.",
		koty = { { kot = "cactus", szansa = 2 }, { kot = "banana", szansa = 3 }, { kot = "ninja", szansa = 8 }, { kot = "disco", szansa = 60 }, { kot = "rocket", szansa = 500 } } },
	{ id = "sejf", nazwa = "ROYAL SAFE", cena = 5000, baza = 10, moc = 20, opis = "The King's own snacks.",
		koty = { { kot = "knight", szansa = 2 }, { kot = "wizard", szansa = 3 }, { kot = "long", szansa = 10 }, { kot = "astro", szansa = 100 }, { kot = "volcano", szansa = 2500 } } },
	{ id = "kosmos", nazwa = "COSMIC BOX", cena = 60000, baza = 15, moc = 60, opis = "Fell from the top shelf of space.",
		koty = { { kot = "ghost", szansa = 2 }, { kot = "dragon", szansa = 3 }, { kot = "angel", szansa = 20 }, { kot = "galaxy", szansa = 1000 }, { kot = "blackhole", szansa = 100000 } } },
} :: { Skrzynka }

------------------------------------------------------------------ koty
export type Kot = {
	id: string, nazwa: string, rzadkosc: string, rola: string, koszt: number, waga: number, opis: string, umie: string,
	skala: number?, ciezki: boolean?, lata: boolean?, siersc: string?,
	hp: number, dmg: number, tempo: number, zasieg: number, pred: number, skrzynka: number, szansa: number,
}
-- waga = ile mocy ponad zwykłego kota z tej samej skrzynki (rzadszy = mocniejszy)
local spis = {
	{ id = "box", nazwa = "Box Cat", rzadkosc = "common", rola = "tank", koszt = 2, waga = 1, siersc = "grey", ciezki = true, opis = "Refuses to leave the box.", umie = "Cardboard armor: shots hurt 40% less" },
	{ id = "loaf", nazwa = "Loaf Cat", rzadkosc = "common", rola = "fighter", koszt = 2, waga = 1.1, siersc = "cream", opis = "Already asleep.", umie = "Too sleepy to be scared of cucumbers" },
	{ id = "sock", nazwa = "Sock Cat", rzadkosc = "common", rola = "runner", koszt = 1, waga = 0.8, siersc = "white", opis = "So that is where they go.", umie = "Super fast and super cheap" },
	{ id = "bucket", nazwa = "Bucket Cat", rzadkosc = "uncommon", rola = "fighter", koszt = 3, waga = 1.7, siersc = "tux", opis = "Sees nothing. Fears nothing.", umie = "First hit is a triple headbutt. Laser proof" },
	{ id = "yarn", nazwa = "Yarn Cat", rzadkosc = "rare", rola = "shooter", koszt = 3, waga = 2.6, siersc = "calico", opis = "One long problem.", umie = "Throws yarn from far away" },

	{ id = "cone", nazwa = "Cone Cat", rzadkosc = "common", rola = "tank", koszt = 2, waga = 1, siersc = "orange", ciezki = true, opis = "The vet sends her regards.", umie = "Bounces 30% of every shot back" },
	{ id = "plane", nazwa = "Paper Plane Cat", rzadkosc = "uncommon", rola = "shooter", koszt = 2, waga = 1.1, siersc = "white", lata = true, opis = "Homework, but airborne.", umie = "Flies over every enemy on the floor" },
	{ id = "chef", nazwa = "Chef Cat", rzadkosc = "rare", rola = "helper", koszt = 3, waga = 1.7, siersc = "tux", opis = "Tastes everything twice.", umie = "Feeds the most hurt cat every 2 seconds" },
	{ id = "umbrella", nazwa = "Umbrella Cat", rzadkosc = "rare", rola = "helper", koszt = 3, waga = 2.4, siersc = "cream", opis = "Never been wet. Not once.", umie = "Keeps all cats near him dry and in place" },
	{ id = "sushi", nazwa = "Sushi Cat", rzadkosc = "epic", rola = "giant", koszt = 5, waga = 4, siersc = "calico", skala = 1.35, ciezki = true, opis = "Do not eat. He bites back.", umie = "Heavy. Hits everything around him" },

	{ id = "cactus", nazwa = "Cactus Cat", rzadkosc = "uncommon", rola = "tank", koszt = 2, waga = 1, siersc = "grey", ciezki = true, opis = "Free hugs.", umie = "Whoever touches him gets hurt" },
	{ id = "banana", nazwa = "Banana Cat", rzadkosc = "uncommon", rola = "fighter", koszt = 2, waga = 1.15, siersc = "cream", opis = "Slippery business.", umie = "Drops peels. Enemies slip and fall" },
	{ id = "ninja", nazwa = "Ninja Cat", rzadkosc = "rare", rola = "runner", koszt = 3, waga = 1.8, siersc = "tux", opis = "You did not see him.", umie = "One hit in three deals triple damage" },
	{ id = "disco", nazwa = "Disco Cat", rzadkosc = "epic", rola = "helper", koszt = 4, waga = 3, siersc = "grey", opis = "The floor is his now.", umie = "Every cat nearby attacks 35% faster" },
	{ id = "rocket", nazwa = "Rocket Cat", rzadkosc = "legendary", rola = "bomber", koszt = 4, waga = 5, siersc = "orange", lata = true, opis = "No brakes. No plan.", umie = "Flies into a tower and explodes" },

	{ id = "knight", nazwa = "Knight Cat", rzadkosc = "rare", rola = "tank", koszt = 3, waga = 1, siersc = "white", ciezki = true, opis = "Sir Meowsalot.", umie = "Towers can only shoot at him" },
	{ id = "wizard", nazwa = "Wizard Cat", rzadkosc = "epic", rola = "shooter", koszt = 4, waga = 1.3, siersc = "grey", opis = "Pointy hat, real spells.", umie = "Magic hits everything close to the target" },
	{ id = "long", nazwa = "Long Cat", rzadkosc = "legendary", rola = "fighter", koszt = 4, waga = 2.2, siersc = "grey", opis = "Still coming out of the box.", umie = "Slaps from very far. Very, very far" },
	{ id = "astro", nazwa = "Astronaut Cat", rzadkosc = "legendary", rola = "giant", koszt = 5, waga = 3.4, siersc = "orange", skala = 1.3, ciezki = true, opis = "One small step for a cat.", umie = "Big moon jump that shakes the floor" },
	{ id = "volcano", nazwa = "Volcano Cat", rzadkosc = "mythic", rola = "giant", koszt = 7, waga = 9, siersc = "lava", skala = 1.55, ciezki = true, opis = "Your floor was in the way.", umie = "Erupts every 6 seconds" },

	{ id = "ghost", nazwa = "Ghost Cat", rzadkosc = "epic", rola = "fighter", koszt = 3, waga = 1, siersc = "ghost", opis = "On life number ten.", umie = "Half of all shots go right through" },
	{ id = "dragon", nazwa = "Dragon Cat", rzadkosc = "legendary", rola = "giant", koszt = 5, waga = 1.7, siersc = "dragon", skala = 1.45, ciezki = true, opis = "Hoards socks, not gold.", umie = "Breathes fire over the whole lane" },
	{ id = "angel", nazwa = "Angel Cat", rzadkosc = "mythic", rola = "helper", koszt = 5, waga = 3, siersc = "white", lata = true, opis = "Knocks things off clouds.", umie = "Saves fallen cats and heals everyone" },
	{ id = "galaxy", nazwa = "Galaxy Cat", rzadkosc = "mythic", rola = "shooter", koszt = 7, waga = 8, siersc = "galaxy", skala = 1.4, opis = "Older than the kitchen.", umie = "Stops time for every tower" },
	{ id = "blackhole", nazwa = "Black Hole Cat", rzadkosc = "secret", rola = "giant", koszt = 9, waga = 30, siersc = "void", skala = 1.7, ciezki = true, opis = "Ate the last button.", umie = "Eats a piece of every tower, whole" },
}

D.koty = {} :: { [string]: Kot }
D.kolejnosc = {} :: { string }
for _, k in spis do
	local r = (D.role :: any)[k.rola]
	local w: any = k
	w.zasieg, w.pred, w.tempo = r.zasieg, r.pred, r.tempo
	D.koty[k.id] = w
	table.insert(D.kolejnosc, k.id)
end
for nr, s in D.skrzynki do
	for _, w in s.koty do
		local k: any = D.koty[w.kot]
		local r = (D.role :: any)[k.rola]
		local moc = s.moc * k.waga * (k.koszt / 2)
		k.skrzynka, k.szansa = nr, w.szansa
		k.hp = 100 * moc * r.hp
		k.dmg = 10 * moc * r.dps * r.tempo
	end
end
do -- wyjątki od roli
	local k: any = D.koty
	k.long.zasieg, k.disco.zasieg, k.dragon.zasieg, k.galaxy.zasieg = 17, 5, 15, 34
	k.umbrella.pred, k.angel.zasieg = 18, 20
end

------------------------------------------------------------------ przeciwnicy: sprzęty z kuchni (życie i siła mnożone przez etap)
export type Budynek = { nazwa: string, hp: number, sila: number, co: number, zasieg: number, r: number, trik: string? }
D.budynki = {
	butelka = { nazwa = "Spray Bottle", hp = 1, sila = 1, co = 1.15, zasieg = 46, r = 4.2, trik = "WATER pushes cats back" },
	laser = { nazwa = "Laser", hp = 0.85, sila = 0.5, co = 5.5, zasieg = 52, r = 4, trik = "Cats must chase the red dot" },
	toster = { nazwa = "Toaster", hp = 1.25, sila = 1.5, co = 3.1, zasieg = 60, r = 5, trik = "Hot toast hits groups" },
	ogorek = { nazwa = "Cucumber Cannon", hp = 1.15, sila = 0.4, co = 4.6, zasieg = 55, r = 4.6, trik = "Cucumbers scare cats away" },
	wiatrak = { nazwa = "Fan", hp = 1.35, sila = 0.3, co = 5.5, zasieg = 40, r = 4.8, trik = "Wind blows light cats back" },
	czajnik = { nazwa = "Kettle", hp = 1.6, sila = 0.55, co = 4.2, zasieg = 21, r = 4.8, trik = "Steam burns everyone close" },
	baza = { nazwa = "Cat Cage", hp = 2.4, sila = 0, co = 99, zasieg = 0, r = 6 },
	blizniak = { nazwa = "Toaster Twin", hp = 3.6, sila = 1.5, co = 2.6, zasieg = 70, r = 7, trik = "Two toasters. One very bad mood" },
	krol = { nazwa = "Vacuum King", hp = 11, sila = 1.6, co = 4.2, zasieg = 90, r = 12.5, trik = "When he coughs, hit him!" },
} :: { [string]: Budynek }

export type Potwor = { nazwa: string, hp: number, sila: number, tempo: number, pred: number, r: number, zasieg: number }
D.potwory = {
	kurz = { nazwa = "Dust Bunny", hp = 0.14, sila = 0.35, tempo = 0.9, pred = 15, r = 1.6, zasieg = 3.4 },
	gabka = { nazwa = "Angry Soap", hp = 0.42, sila = 0.6, tempo = 1.3, pred = 10, r = 2.4, zasieg = 4 },
	robot = { nazwa = "Robot Vacuum", hp = 1, sila = 1.1, tempo = 1.6, pred = 12, r = 3.2, zasieg = 4.6 },
} :: { [string]: Potwor }

------------------------------------------------------------------ bazy: po dziesięć w świecie, piąta i dziesiąta to bossowie
export type Etap = { nazwa: string, rzedy: { { string } }, potwory: { { co: string, ile: number, odstep: number } }, boss: string?, trik: string? }
D.etapy = {
	{ nazwa = "The Soggy Corner", rzedy = { { "butelka" } }, potwory = {} },
	{ nazwa = "Double Trouble", rzedy = { { "butelka" }, { "butelka" } }, potwory = { { co = "kurz", ile = 3, odstep = 11 } } },
	{ nazwa = "Red Dot District", rzedy = { { "laser" }, { "butelka", "butelka" } }, potwory = { { co = "kurz", ile = 3, odstep = 10 } }, trik = "laser" },
	{ nazwa = "Breakfast Attack", rzedy = { { "butelka", "butelka" }, { "toster" } }, potwory = { { co = "kurz", ile = 4, odstep = 9 }, { co = "gabka", ile = 1, odstep = 16 } }, trik = "toster" },
	{ nazwa = "TOASTER TWINS", rzedy = { { "butelka", "butelka" }, { "blizniak", "blizniak" } }, potwory = { { co = "kurz", ile = 4, odstep = 9 } }, boss = "blizniak", trik = "toster" },
	{ nazwa = "Cucumber Alley", rzedy = { { "butelka", "butelka" }, { "ogorek" }, { "toster" } }, potwory = { { co = "kurz", ile = 4, odstep = 8 }, { co = "gabka", ile = 1, odstep = 14 } }, trik = "ogorek" },
	{ nazwa = "Windy Counter", rzedy = { { "laser", "butelka" }, { "wiatrak" }, { "toster", "butelka" } }, potwory = { { co = "gabka", ile = 2, odstep = 13 } }, trik = "wiatrak" },
	{ nazwa = "The Spice Rack", rzedy = { { "ogorek", "butelka" }, { "laser", "toster" }, { "wiatrak" } }, potwory = { { co = "kurz", ile = 5, odstep = 8 }, { co = "robot", ile = 1, odstep = 24 } } },
	{ nazwa = "Steam Works", rzedy = { { "butelka", "butelka" }, { "czajnik" }, { "toster", "ogorek" } }, potwory = { { co = "gabka", ile = 2, odstep = 12 }, { co = "robot", ile = 1, odstep = 20 } }, trik = "czajnik" },
	{ nazwa = "VACUUM KING", rzedy = { { "butelka", "laser", "butelka" }, { "krol" } }, potwory = { { co = "kurz", ile = 4, odstep = 9 } }, boss = "krol", trik = "krol" },
} :: { Etap }
D.SWIATY = {
	{ nazwa = "THE KITCHEN", od = 1 },
	{ nazwa = "MIDNIGHT KITCHEN", od = 11 },
	{ nazwa = "THE BATHROOM", od = 21, wkrotce = true },
}
D.OSTATNI = 20

------------------------------------------------------------------ ulepszenia za rybki
export type Ulepszenie = { id: string, nazwa: string, opis: string, cena: number, wzrost: number, max: number }
D.ulepszenia = {
	{ id = "sila", nazwa = "CAT POWER", opis = "All cats hit harder and last longer", cena = 30, wzrost = 1.27, max = 80 },
	{ id = "armia", nazwa = "ARMY SIZE", opis = "One more cat on the field", cena = 80, wzrost = 1.62, max = 24 },
	{ id = "pazury", nazwa = "YOUR CLAWS", opis = "Your own cat hits harder", cena = 25, wzrost = 1.27, max = 80 },
	{ id = "energia", nazwa = "ENERGY", opis = "Send cats more often", cena = 120, wzrost = 1.7, max = 20 },
	{ id = "rybki", nazwa = "FISH BONUS", opis = "More fish from every fight", cena = 100, wzrost = 1.5, max = 40 },
	{ id = "szczescie", nazwa = "LUCK", opis = "Better odds in every box", cena = 250, wzrost = 1.75, max = 25 },
	{ id = "drzemka", nazwa = "NAP TIME", opis = "Sleeping cats earn more fish", cena = 150, wzrost = 1.55, max = 40 },
	{ id = "szybkosc", nazwa = "FAST PAWS", opis = "Your own cat runs faster", cena = 200, wzrost = 1.9, max = 12 },
} :: { Ulepszenie }

-- graty na drodze: rozsypują się pod łapami, dają trochę rybek i podbijają serię (rodzaje dla kolejnych światów)
D.GRATY = {
	{ "kubek", "ciastka", "jablko", "nakretki", "mleko", "miska", "platki", "puszka_psia" },
	{ "kubek", "ciastka", "jablko", "nakretki", "mleko", "miska", "platki", "puszka_psia" },
} :: { { string } }
D.SERIA = { czas = 2.4, naPelna = 100, premia = 0.5 } -- seria 100 = +50% rybek z bazy
D.ZLOTY = { szansa = 0.14, odBazy = 2, ile = 1 } -- złota puszka z boku toru: rozbija ją tylko własny kot gracza

D.ARMIA0 = 6 -- koty naraz na polu bez ulepszeń
D.TALIA = 5
D.ENERGIA = { start = 5, max = 10, regen = 0.9, zaWieze = 3 }
D.BOHATER = { hp = 140, dmg = 9, tempo = 0.42, zasieg = 9, pred = 24, ko = 3 }

------------------------------------------------------------------ dziewięć żyć (odrodzenia)
D.ZYCIA = { max = 9, baza = 10, coBaz = 2, moc = 1.6, rybki = 1.6 }

------------------------------------------------------------------ przedmioty z półki: zmieniają sposób bicia
export type Przedmiot = { id: string, nazwa: string, szansa: number, rzadkosc: string, moc: number, opis: string }
D.przedmioty = {
	{ id = "spoon", nazwa = "Wooden Spoon", szansa = 2, rzadkosc = "common", moc = 1.25, opis = "Bonk." },
	{ id = "slipper", nazwa = "Slipper", szansa = 3, rzadkosc = "uncommon", moc = 1.6, opis = "Flies out and comes back" },
	{ id = "duck", nazwa = "Rubber Duck", szansa = 8, rzadkosc = "rare", moc = 2, opis = "Towers shoot the duck, not the cats" },
	{ id = "fish", nazwa = "Fish Sword", szansa = 25, rzadkosc = "epic", moc = 3, opis = "Every third hit stuns" },
	{ id = "laser", nazwa = "Laser Pointer", szansa = 1000, rzadkosc = "legendary", moc = 5, opis = "Your cats run where you point" },
	{ id = "opener", nazwa = "Golden Can Opener", szansa = 25000, rzadkosc = "mythic", moc = 9, opis = "Calls your whole collection for a moment" },
	{ id = "dot", nazwa = "The Red Dot", szansa = 1000000, rzadkosc = "secret", moc = 20, opis = "Towers chase it and stop shooting" },
} :: { Przedmiot }

------------------------------------------------------------------ powroty: dzień po dniu, prezenty za grę, kody
D.dni = {
	{ co = "rybki", ile = 300 }, { co = "skrzynka", ile = 1 }, { co = "rybki", ile = 1500 }, { co = "szczescie", ile = 15 },
	{ co = "skrzynka", ile = 2 }, { co = "rybki", ile = 8000 }, { co = "skrzynka", ile = 3 },
}
D.prezenty = { { min = 1, co = "rybki", x = 2 }, { min = 4, co = "skrzynka", x = 1 }, { min = 8, co = "rybki", x = 5 }, { min = 13, co = "szczescie", x = 10 }, { min = 20, co = "skrzynka", x = 2 }, { min = 30, co = "rybki", x = 12 } }
D.kody = { MEOW = { rybki = 500 }, ROOMBA = { szczescie = 10 }, KING = { skrzynka = 1 } } :: { [string]: { [string]: number } }

------------------------------------------------------------------ sklep za Robuxy: numery wpisujemy po założeniu produktów (0 = próba, nic nie kosztuje)
D.karnety = {
	{ id = "rybki2", nazwa = "2x FISH", cena = 199, nr = 0, opis = "Twice the fish, forever" },
	{ id = "vip", nazwa = "VIP CAT", cena = 399, nr = 0, opis = "Crown, +25% fish, +25% luck, VIP box every day" },
	{ id = "luck2", nazwa = "2x LUCK", cena = 299, nr = 0, opis = "Twice the odds for rare cats, forever" },
	{ id = "auto", nazwa = "AUTO OPEN", cena = 149, nr = 0, opis = "Boxes open by themselves" },
	{ id = "wiecej", nazwa = "BIGGER ARMY", cena = 249, nr = 0, opis = "+6 cats on the field" },
}
D.produkty = {
	{ id = "zestaw", nazwa = "STARTER PACK", cena = 99, nr = 0, opis = "One time only! A new cat, your best boxes and a pile of fish." },
	{ id = "pudla3", nazwa = "3 LUCKY BOXES", cena = 79, nr = 0, opis = "Your best box with 5x luck" },
	{ id = "pudla10", nazwa = "10 LUCKY BOXES", cena = 199, nr = 0, opis = "Your best box with 5x luck" },
	{ id = "rybkiM", nazwa = "BIG FISH BAG", cena = 49, nr = 0, opis = "Fish from 25 wins" },
	{ id = "rybkiD", nazwa = "FISH TRUCK", cena = 149, nr = 0, opis = "Fish from 120 wins" },
	{ id = "serwer", nazwa = "SERVER LUCK", cena = 129, nr = 0, opis = "2x luck for everyone here, 15 minutes" },
}

return D
