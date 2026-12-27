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
-- napis = kolor liter, gdy kolor karty jest za ciemny na tekst
export type Rzadkosc = { nazwa: string, kolor: string, ciemny: string, stopien: number, napis: string? }
D.rzadkosci = {
	common = { nazwa = "COMMON", kolor = "#D9D3CE", ciemny = "#8D8480", stopien = 1 },
	uncommon = { nazwa = "UNCOMMON", kolor = "#7BE07A", ciemny = "#2E9E4B", stopien = 2 },
	rare = { nazwa = "RARE", kolor = "#4FB4FF", ciemny = "#1F6FD6", stopien = 3 },
	epic = { nazwa = "EPIC", kolor = "#C77BFF", ciemny = "#7A35D8", stopien = 4 },
	legendary = { nazwa = "LEGENDARY", kolor = "#FFC23D", ciemny = "#F07A1D", stopien = 5 },
	mythic = { nazwa = "MYTHIC", kolor = "#FF5FA8", ciemny = "#B01469", stopien = 6 },
	secret = { nazwa = "SECRET", kolor = "#1B1022", ciemny = "#FF9A2E", stopien = 7, napis = "#FF9A2E" },
} :: { [string]: Rzadkosc }

------------------------------------------------------------------ odmiany tego samego kota
D.odmiany = {
	{ id = "zwykly", nazwa = "", moc = 1, szansa = 1 },
	{ id = "zloty", nazwa = "GOLDEN", moc = 2, szansa = 20 },
	{ id = "teczowy", nazwa = "RAINBOW", moc = 5, szansa = 200 },
}
D.GWIAZDKA = 1.6 -- każda gwiazdka mnoży moc
D.ZLOTE_PUDLO = 7 -- siódme pudło w życiu gracza zawsze daje złotego kota; gra pokazuje odliczanie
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
	{ id = "bomba", nazwa = "BATH BOMB", cena = 15000, baza = 13, moc = 42, opis = "Just add water. Then run.",
		koty = { { kot = "towel", szansa = 2 }, { kot = "snorkel", szansa = 3 }, { kot = "mermaid", szansa = 12 }, { kot = "shark", szansa = 150 }, { kot = "triton", szansa = 5000 } } },
	{ id = "kosmos", nazwa = "COSMIC BOX", cena = 90000, baza = 17, moc = 95, opis = "Fell from the top shelf of space.",
		koty = { { kot = "ghost", szansa = 2 }, { kot = "dragon", szansa = 3 }, { kot = "angel", szansa = 20 }, { kot = "galaxy", szansa = 1000 }, { kot = "blackhole", szansa = 100000 } } },
	{ id = "lodowka", nazwa = "MIDNIGHT FRIDGE", cena = 1000000, baza = 22, moc = 280, opis = "It snores. Do not wake it.",
		koty = { { kot = "taco", szansa = 2 }, { kot = "donut", szansa = 3 }, { kot = "pizza", szansa = 25 }, { kot = "cake", szansa = 2000 }, { kot = "tuna", szansa = 1000000 } } },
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

	{ id = "towel", nazwa = "Towel Cat", rzadkosc = "uncommon", rola = "fighter", koszt = 2, waga = 1, siersc = "orange", opis = "Bath? He prefers the weapon.", umie = "Towel whip: enemies fly far back" },
	{ id = "snorkel", nazwa = "Snorkel Cat", rzadkosc = "rare", rola = "runner", koszt = 2, waga = 1.25, siersc = "grey", opis = "Ready for one drop of rain.", umie = "Water, bubbles and floods do nothing to him" },
	{ id = "mermaid", nazwa = "Purrmaid", rzadkosc = "epic", rola = "helper", koszt = 4, waga = 1.8, siersc = "calico", opis = "Half fish. She is conflicted.", umie = "Sings the closest tower to sleep" },
	{ id = "shark", nazwa = "Shark Cat", rzadkosc = "legendary", rola = "giant", koszt = 5, waga = 3.2, siersc = "white", skala = 1.4, ciezki = true, opis = "Only the fin is a costume.", umie = "Eats monsters whole. CHOMP!" },
	{ id = "triton", nazwa = "King Triton Cat", rzadkosc = "mythic", rola = "giant", koszt = 7, waga = 8, siersc = "cream", skala = 1.6, ciezki = true, opis = "Ruler of all seven bathtubs.", umie = "Giant wave hits every tower ahead" },

	{ id = "ghost", nazwa = "Ghost Cat", rzadkosc = "epic", rola = "fighter", koszt = 3, waga = 1, siersc = "ghost", opis = "On life number ten.", umie = "Half of all shots go right through" },
	{ id = "dragon", nazwa = "Dragon Cat", rzadkosc = "legendary", rola = "giant", koszt = 5, waga = 1.7, siersc = "dragon", skala = 1.45, ciezki = true, opis = "Hoards socks, not gold.", umie = "Breathes fire over the whole lane" },
	{ id = "angel", nazwa = "Angel Cat", rzadkosc = "mythic", rola = "helper", koszt = 5, waga = 3, siersc = "white", lata = true, opis = "Knocks things off clouds.", umie = "Saves fallen cats and heals everyone" },
	{ id = "galaxy", nazwa = "Galaxy Cat", rzadkosc = "mythic", rola = "shooter", koszt = 7, waga = 8, siersc = "galaxy", skala = 1.4, opis = "Older than the kitchen.", umie = "Stops time for every tower" },
	{ id = "blackhole", nazwa = "Black Hole Cat", rzadkosc = "secret", rola = "giant", koszt = 9, waga = 30, siersc = "void", skala = 1.7, ciezki = true, opis = "Ate the last button.", umie = "Eats a piece of every tower, whole" },

	{ id = "taco", nazwa = "Taco Cat", rzadkosc = "rare", rola = "fighter", koszt = 3, waga = 1, siersc = "orange", opis = "Backwards he is still Taco Cat.", umie = "Knock him out and he comes right back" },
	{ id = "donut", nazwa = "Donut Cat", rzadkosc = "epic", rola = "tank", koszt = 4, waga = 1.3, siersc = "white", ciezki = true, opis = "The hole is the best part.", umie = "4 in 10 shots fly through the hole" },
	{ id = "pizza", nazwa = "Pizza Cat", rzadkosc = "legendary", rola = "fighter", koszt = 4, waga = 2.4, siersc = "calico", opis = "Pineapple is a war crime.", umie = "Melted cheese: towers shoot half as fast" },
	{ id = "cake", nazwa = "Birthday Cat", rzadkosc = "mythic", rola = "helper", koszt = 6, waga = 5, siersc = "cream", opis = "It is his birthday. Every day.", umie = "Party! All cats nearby go wild" },
	{ id = "tuna", nazwa = "Golden Tuna Cat", rzadkosc = "secret", rola = "giant", koszt = 9, waga = 30, siersc = "grey", skala = 1.7, ciezki = true, opis = "What all the other cats dream of.", umie = "Every hit pays you fish" },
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
	k.towel.zasieg, k.mermaid.zasieg, k.triton.zasieg, k.cake.zasieg = 7, 22, 12, 9
end

------------------------------------------------------------------ przeciwnicy: sprzęty z kuchni i łazienki (życie i siła mnożone przez etap)
-- „jak” = typ, którego kości, ruch i zachowanie dziedziczy sprzęt; bez niego sprzęt jest sam dla siebie wzorem
export type Budynek = { nazwa: string, jak: string?, hp: number, sila: number, co: number, zasieg: number, r: number, trik: string? }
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
	-- łazienka
	kaczka = { nazwa = "Duck Squirter", jak = "butelka", hp = 1, sila = 1, co = 1.15, zasieg = 46, r = 4.2, trik = "WATER pushes cats back" },
	banki = { nazwa = "Bubble Machine", jak = "laser", hp = 0.95, sila = 0.8, co = 4.6, zasieg = 54, r = 4.2, trik = "Cats float away. POP the bubbles!" },
	rolka = { nazwa = "Paper Roller", jak = "toster", hp = 1.25, sila = 1.3, co = 3.4, zasieg = 60, r = 5, trik = "Giant rolls bowl your cats over" },
	pasta = { nazwa = "Toothpaste Cannon", jak = "ogorek", hp = 1.15, sila = 0.7, co = 4.4, zasieg = 55, r = 4.6, trik = "Sticky puddles! Cats can hardly walk" },
	suszarka = { nazwa = "Hair Dryer", jak = "wiatrak", hp = 1.35, sila = 0.3, co = 5.2, zasieg = 42, r = 4.8, trik = "Hot wind blows light cats back" },
	prysznic = { nazwa = "Angry Shower", jak = "czajnik", hp = 1.6, sila = 0.55, co = 4.2, zasieg = 22, r = 4.8, trik = "Cats HATE showers. Hit it fast" },
	pralka = { nazwa = "Laundry Twin", jak = "blizniak", hp = 3.6, sila = 1.5, co = 2.6, zasieg = 70, r = 7, trik = "So THAT is where the socks go" },
	tron = { nazwa = "King Flush", jak = "krol", hp = 11, sila = 1.6, co = 4.2, zasieg = 90, r = 12.5, trik = "Clogged? Hit him! Then run from the flood" },
} :: { [string]: Budynek }
function D.jak(typ: string): string
	local d = D.budynki[typ]
	return d and d.jak or typ
end

export type Potwor = { nazwa: string, hp: number, sila: number, tempo: number, pred: number, r: number, zasieg: number }
D.potwory = {
	kurz = { nazwa = "Dust Bunny", hp = 0.14, sila = 0.35, tempo = 0.9, pred = 15, r = 1.6, zasieg = 3.4 },
	gabka = { nazwa = "Angry Soap", hp = 0.42, sila = 0.6, tempo = 1.3, pred = 10, r = 2.4, zasieg = 4 },
	robot = { nazwa = "Robot Vacuum", hp = 1, sila = 1.1, tempo = 1.6, pred = 12, r = 3.2, zasieg = 4.6 },
	kaczuszka = { nazwa = "Angry Ducky", hp = 0.16, sila = 0.35, tempo = 0.85, pred = 16, r = 1.6, zasieg = 3.4 },
	krab = { nazwa = "Bath Crab", hp = 0.6, sila = 0.8, tempo = 1, pred = 13, r = 2.6, zasieg = 4.2 },
} :: { [string]: Potwor }

------------------------------------------------------------------ bazy: po dziesięć w świecie, piąta i dziesiąta to bossowie; numer na liście = numer bazy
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
	-- 11–20 łazienka
	{ nazwa = "Bath Day", rzedy = { { "kaczka", "kaczka" }, { "kaczka" } }, potwory = { { co = "kaczuszka", ile = 4, odstep = 9 } } },
	{ nazwa = "Bubble Trouble", rzedy = { { "kaczka" }, { "banki" }, { "kaczka", "kaczka" } }, potwory = { { co = "kaczuszka", ile = 4, odstep = 9 } }, trik = "banki" },
	{ nazwa = "Paper Jam", rzedy = { { "kaczka", "kaczka" }, { "rolka" }, { "banki" } }, potwory = { { co = "gabka", ile = 2, odstep = 13 } }, trik = "rolka" },
	{ nazwa = "The Duck Pond", rzedy = { { "kaczka", "kaczka", "kaczka" }, { "banki", "banki" }, { "rolka" } }, potwory = { { co = "kaczuszka", ile = 6, odstep = 8 } } },
	{ nazwa = "LAUNDRY TWINS", rzedy = { { "kaczka", "banki" }, { "pralka", "pralka" } }, potwory = { { co = "kaczuszka", ile = 4, odstep = 9 } }, boss = "pralka", trik = "pralka" },
	{ nazwa = "Toothpaste Alley", rzedy = { { "kaczka", "kaczka" }, { "pasta" }, { "rolka", "banki" } }, potwory = { { co = "krab", ile = 2, odstep = 13 } }, trik = "pasta" },
	{ nazwa = "Blow Dry Bay", rzedy = { { "pasta", "kaczka" }, { "suszarka" }, { "rolka", "kaczka" } }, potwory = { { co = "gabka", ile = 2, odstep = 12 }, { co = "krab", ile = 1, odstep = 18 } }, trik = "suszarka" },
	{ nazwa = "The Soap Shelf", rzedy = { { "banki", "rolka" }, { "pasta", "suszarka" }, { "kaczka", "kaczka", "kaczka" } }, potwory = { { co = "gabka", ile = 3, odstep = 11 }, { co = "kaczuszka", ile = 4, odstep = 10 } } },
	{ nazwa = "Shower Power", rzedy = { { "kaczka", "banki", "kaczka" }, { "prysznic" }, { "rolka", "pasta" } }, potwory = { { co = "krab", ile = 2, odstep = 11 }, { co = "kaczuszka", ile = 4, odstep = 10 } }, trik = "prysznic" },
	{ nazwa = "KING FLUSH", rzedy = { { "kaczka", "banki", "kaczka" }, { "tron" } }, potwory = { { co = "kaczuszka", ile = 4, odstep = 9 } }, boss = "tron", trik = "tron" },
	-- 21–30 kuchnia nocą: sprzęty z obu światów naraz
	{ nazwa = "Midnight Snack", rzedy = { { "butelka", "kaczka" }, { "toster" }, { "butelka", "butelka" } }, potwory = { { co = "kurz", ile = 5, odstep = 8 } } },
	{ nazwa = "Things That Drip", rzedy = { { "kaczka", "kaczka" }, { "czajnik" }, { "butelka", "banki", "butelka" } }, potwory = { { co = "kaczuszka", ile = 4, odstep = 9 }, { co = "gabka", ile = 1, odstep = 14 } } },
	{ nazwa = "Red Eyes In The Dark", rzedy = { { "laser", "laser" }, { "rolka" }, { "laser", "toster" } }, potwory = { { co = "kurz", ile = 5, odstep = 9 }, { co = "robot", ile = 1, odstep = 18 } } },
	{ nazwa = "Burnt Toast", rzedy = { { "toster", "toster" }, { "banki" }, { "toster", "ogorek" } }, potwory = { { co = "kurz", ile = 5, odstep = 8 }, { co = "krab", ile = 1, odstep = 15 } } },
	{ nazwa = "TOASTER TWINS RETURN", rzedy = { { "banki", "laser" }, { "blizniak", "blizniak" } }, potwory = { { co = "kurz", ile = 5, odstep = 8 } }, boss = "blizniak" },
	{ nazwa = "The Cold Cucumber", rzedy = { { "ogorek", "kaczka" }, { "pasta" }, { "ogorek", "rolka" } }, potwory = { { co = "gabka", ile = 3, odstep = 11 }, { co = "kurz", ile = 4, odstep = 10 } } },
	{ nazwa = "Night Breeze", rzedy = { { "wiatrak", "butelka" }, { "suszarka", "pasta" }, { "rolka", "butelka" } }, potwory = { { co = "krab", ile = 2, odstep = 12 }, { co = "kurz", ile = 4, odstep = 9 } } },
	{ nazwa = "Lights Out", rzedy = { { "laser", "banki", "laser" }, { "toster", "rolka" }, { "wiatrak", "ogorek" } }, potwory = { { co = "robot", ile = 2, odstep = 18 }, { co = "kaczuszka", ile = 5, odstep = 9 } } },
	{ nazwa = "Boiling Point", rzedy = { { "czajnik", "butelka" }, { "prysznic" }, { "toster", "pasta", "ogorek" } }, potwory = { { co = "krab", ile = 2, odstep = 11 }, { co = "robot", ile = 1, odstep = 17 } } },
	{ nazwa = "THE KING'S REVENGE", rzedy = { { "laser", "banki", "laser" }, { "krol" } }, potwory = { { co = "kurz", ile = 5, odstep = 8 }, { co = "robot", ile = 1, odstep = 20 } }, boss = "krol" },
} :: { Etap }
-- pokoj = folder z wystrojem (narzedzia/miejsce.luau i lazienka_miejsce.luau); swiatlo = oświetlenie (klient/Pokoje.luau)
export type Swiat = { nazwa: string, od: number, pokoj: string, swiatlo: string, muzyka: string }
D.SWIATY = {
	{ nazwa = "THE KITCHEN", od = 1, pokoj = "Kuchnia", swiatlo = "dzien", muzyka = "walka" },
	{ nazwa = "THE BATHROOM", od = 11, pokoj = "Lazienka", swiatlo = "lazienka", muzyka = "walka" },
	{ nazwa = "MIDNIGHT KITCHEN", od = 21, pokoj = "Kuchnia", swiatlo = "noc", muzyka = "noc" },
} :: { Swiat }
D.WKROTCE = "THE GARDEN"
D.ZNAJOMI = { naOsobe = 0.1, maks = 5 } -- za każdego znajomego na tym samym serwerze +10% rybek, najwyżej +50%
D.OSTATNI = 30
function D.swiat(etap: number): number
	local w = 1
	for i, s in D.SWIATY do if etap >= s.od then w = i end end
	return w
end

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
	{ "mydelniczka", "rolka_papieru", "szampon", "kula", "krem", "zel", "duck", "kubek_szczotek" },
	{ "kubek", "rolka_papieru", "jablko", "nakretki", "mleko", "duck", "platki", "szampon" },
} :: { { string } }
D.SERIA = { czas = 2.4, naPelna = 100, premia = 0.5 } -- seria 100 = +50% rybek z bazy
D.ZLOTY = { szansa = 0.14, odBazy = 2, ile = 1 } -- złota puszka z boku toru: rozbija ją tylko własny kot gracza

-- wydarzenia dla całego serwera, na zmianę: pierwsze po „pierwsze” sekundach życia serwera, potem co „co” (od początku do początku)
-- rybki = mnożnik zarobku z walk, odmiany = mnożnik szansy na złote i tęczowe koty
export type Wydarzenie = { id: string, nazwa: string, pod: string, krotko: string, ikona: string, kolor: string, rybki: number, odmiany: number }
D.WYDARZENIA = { pierwsze = 150, co = 360, trwa = 60, lista = {
	{ id = "deszcz", nazwa = "FISH RAIN", pod = "RUN AND CATCH THEM! FIGHTS PAY x2", krotko = "x2 FISH", ikona = "ryba", kolor = "#8CE8FF", rybki = 2, odmiany = 1 },
	{ id = "krol", nazwa = "KING INVASION", pod = "THROW YOUR CATS AT HIM!", krotko = "KING IS HERE", ikona = "krol", kolor = "#FF5B6E", rybki = 1, odmiany = 1 },
	{ id = "zloto", nazwa = "GOLDEN MINUTE", pod = "GOLDEN AND RAINBOW CATS: 3x MORE OFTEN", krotko = "x3 GOLDEN", ikona = "i_gwiazda", kolor = "#FFD23F", rybki = 1, odmiany = 3 },
} :: { Wydarzenie } }
-- najazd Króla: wspólny boss na środku pokoju. hp = punkty na pierwszego rzucającego, nastepny = ile dokłada każdy kolejny
-- co „okno” sekund Król wciąga powietrze, dławi się i wtedy trafienia liczą się podwójnie; pkt = punkty za rzut według rzadkości kota
D.NAJAZD = { hp = 200, nastepny = 160, start = 3, okno = 12, minimum = 8, rybki = 4, naSekunde = 7,
	pkt = { common = 1, uncommon = 1.2, rare = 1.5, epic = 1.8, legendary = 2.2, mythic = 2.6, secret = 3 } :: { [string]: number }, odmiany = { 1, 1.5, 2.5 } }
-- spadające rybki: co ile sekund, czas lotu, ile leżą, zasięg łapy, ile wygranych jest warta jedna, ile naraz
-- rodzaje: zwykła, złota i tęczowa; „szansa” = jedna na tyle, x = ile razy więcej warta
D.DESZCZ = { co = 0.8, spada = 0.9, lezy = 7, zasieg = 5.5, wart = 0.03, naraz = 10, rodzaje = { { szansa = 1, x = 1 }, { szansa = 9, x = 5 }, { szansa = 70, x = 30 } } }

D.ARMIA0 = 6 -- koty naraz na polu bez ulepszeń
D.TALIA = 5
-- pełna armia: karta nie czeka szara, tylko rzuca kotem w bazę. Cios wart „sekund” sekund jego bicia, kot nie zajmuje miejsca na torze
D.RZUT = { sekund = 4, bomba = 1.5, czas = 0.6, r = 11 }
D.ENERGIA = { start = 5, max = 10, regen = 0.9, zaWieze = 3 }
D.BOHATER = { hp = 140, dmg = 9, tempo = 0.42, zasieg = 9, pred = 24, ko = 3 }

------------------------------------------------------------------ dziewięć żyć (odrodzenia)
D.ZYCIA = { max = 9, baza = 10, coBaz = 2, moc = 1.6, rybki = 1.6 }

------------------------------------------------------------------ przedmioty z półki: zmieniają sposób bicia
export type Przedmiot = { id: string, nazwa: string, szansa: number, rzadkosc: string, moc: number, opis: string }
D.przedmioty = {
	{ id = "spoon", nazwa = "Wooden Spoon", szansa = 2, rzadkosc = "common", moc = 1.25, opis = "Every 4th hit: BONK! x3 damage" },
	{ id = "slipper", nazwa = "Slipper", szansa = 3, rzadkosc = "uncommon", moc = 1.6, opis = "Flies to a second target and comes back" },
	{ id = "duck", nazwa = "Rubber Duck", szansa = 8, rzadkosc = "rare", moc = 2, opis = "Every 5th hit: QUACK! Towers get dizzy" },
	{ id = "fish", nazwa = "Fish Sword", szansa = 25, rzadkosc = "epic", moc = 3, opis = "Every 3rd hit slaps the target silly" },
	{ id = "laser", nazwa = "Laser Pointer", szansa = 1000, rzadkosc = "legendary", moc = 5, opis = "Every 6th hit burns the whole lane" },
	{ id = "opener", nazwa = "Golden Can Opener", szansa = 25000, rzadkosc = "mythic", moc = 9, opis = "Every 12th hit: a free cat jumps in" },
	{ id = "dot", nazwa = "The Red Dot", szansa = 1000000, rzadkosc = "secret", moc = 20, opis = "Every 8th hit all towers chase it" },
} :: { Przedmiot }
-- półka: kot spycha kubki, w każdym jest przedmiot. cena = ile wart jest jeden kubek w wygranych; każda kolejna taka sama sztuka to poziom wyżej
D.POLKA = { baza = 4, ile = 5, cena = 2.5, maks = 10, poziom = 0.1, coWygranych = 5 }

------------------------------------------------------------------ powroty: dzień po dniu, prezenty za grę, kody
D.dni = {
	{ co = "rybki", ile = 300 }, { co = "skrzynka", ile = 1 }, { co = "rybki", ile = 1500 }, { co = "szczescie", ile = 15 },
	{ co = "skrzynka", ile = 2 }, { co = "rybki", ile = 8000 }, { co = "skrzynka", ile = 3 },
}
-- misje: trzy naraz, zawsze widać następny cel; „ile” to trzy progi zależne od postępu, każda następna runda dnia o próg wyżej
export type Misja = { id: string, tekst: string, ile: { number }, ikona: string }
D.MISJE = {
	{ id = "wygraj", tekst = "WIN %d FIGHTS", ile = { 3, 5, 8 }, ikona = "i_miecz" },
	{ id = "wieze", tekst = "SMASH %d TOWERS", ile = { 12, 30, 55 }, ikona = "butelka" },
	{ id = "otworz", tekst = "OPEN %d BOXES", ile = { 3, 8, 15 }, ikona = "karton" },
	{ id = "wyslij", tekst = "SEND %d CATS", ile = { 20, 60, 120 }, ikona = "i_armia" },
	{ id = "szal", tekst = "USE ZOOMIES %d TIMES", ile = { 2, 4, 7 }, ikona = "i_piorun" },
	{ id = "seria", tekst = "REACH A x%d COMBO", ile = { 40, 80, 140 }, ikona = "i_gwiazda" },
	{ id = "ulepsz", tekst = "BUY %d UPGRADES", ile = { 5, 10, 16 }, ikona = "i_wyzej" },
	{ id = "graty", tekst = "KNOCK OVER %d THINGS", ile = { 30, 70, 130 }, ikona = "i_lapa" },
} :: { Misja }
D.NAGRODY_MISJI = { { co = "skrzynka", ile = 1 }, { co = "rybki", ile = 4 }, { co = "skrzynka", ile = 2 } } -- rybki: tyle wygranych
D.RUNDY_MISJI = { ile = 4, premia = 3 } -- cztery rundy dziennie; za każdą pełną trójkę dodatkowe pudła
D.KOMPLET = { rybki = 0.1, sila = 0.05 } -- pięć kotów z jednego pudła w jednej odmianie: premia na zawsze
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
	-- kot dnia: produkt w Roblox ma stałą cenę, więc każda rzadkość to osobny numer
	{ id = "kot_rare", nazwa = "CAT OF THE DAY", cena = 99, nr = 0, opis = "A golden cat. No luck needed" },
	{ id = "kot_epic", nazwa = "CAT OF THE DAY", cena = 179, nr = 0, opis = "A golden cat. No luck needed" },
	{ id = "kot_legendary", nazwa = "CAT OF THE DAY", cena = 299, nr = 0, opis = "A golden cat. No luck needed" },
	{ id = "kot_mythic", nazwa = "CAT OF THE DAY", cena = 499, nr = 0, opis = "A golden cat. No luck needed" },
}
-- kot dnia: pewny kot bez losowania, zawsze w złotej odmianie, do północy (UTC); produkt według rzadkości
D.KOT_DNIA = { odmiana = 2, produkt = { rare = "kot_rare", epic = "kot_epic", legendary = "kot_legendary", mythic = "kot_mythic" } :: { [string]: string } }

return D
