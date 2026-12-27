--!strict
-- Kocia armia: wszystkie liczby i nazwy gry w jednym miejscu. Napisy dla gracza po angielsku.
-- Układ toru: p = postęp w stronę bazy (0 = start), b = bok (-16..16).
local D = {}
local floor, min, max = math.floor, math.min, math.max

D.TOR = { dlugosc = 236, bok = 15, rzedy = { 66, 112, 158 }, mini = 184, baza = 206, start = 4 }
D.CZAS = 100 -- sekundy na bazę, potem Król się budzi
-- siła baz i zarobek: wartość na bazie 1 i mnożnik na każdą następną (ustawione próbą testy/tempo.luau)
-- od bazy „dalej” życie i siła rosną wolniej, ale pierwszy krok jest większy, bo gracz dostaje wtedy nowe pudło
D.SKALA = { hp = 150, hpX = 2.05, hpSwiat = 2.8, hpX2 = 2, sila = 9, silaX = 1.42, silaX2 = 1.76, silaX3 = 1.55, ryb = 45, rybX = 1.55, dalej = 30, hpX4 = 1.65, hpSwiat4 = 2.6, silaX4 = 1.42, silaSwiat4 = 1.7 }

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
	kryt = { hp = 0.75, dps = 0.8, pred = 22, zasieg = 4.2, tempo = 0.6, nazwa = "CRIT" },
	bomber = { hp = 0.5, dps = 6, pred = 30, zasieg = 5, tempo = 1, nazwa = "BOMBER" },
	giant = { hp = 1.7, dps = 1.15, pred = 13, zasieg = 6, tempo = 1.5, nazwa = "GIANT" },
}

------------------------------------------------------------------ klasy: to widzi gracz. Jedna ikona, jedno słowo i jedna zasada wspólna dla wszystkich kotów tej klasy
-- (rola wyżej to tylko wagi życia, szybkości i zasięgu)
export type Klasa = { nazwa: string, ikona: string, kolor: string, zasada: string, rada: string }
D.KLASY = { "tank", "walka", "kryt", "strzal", "leczy", "wzmacnia", "bomba" }
D.klasy = {
	tank = { nazwa = "TANK", ikona = "r_tank", kolor = "#4FA8FF", zasada = "Towers shoot this cat first", rada = "Put a TANK in front. Towers shoot it first!" },
	walka = { nazwa = "FIGHTER", ikona = "r_walka", kolor = "#FF5B5B", zasada = "Double damage to monsters", rada = "Monsters everywhere? FIGHTERS hit them twice as hard!" },
	kryt = { nazwa = "CRIT", ikona = "r_kryt", kolor = "#FFC62B", zasada = "1 in 4 hits deals x4 damage", rada = "CRIT cats love a BOOSTER next to them!" },
	strzal = { nazwa = "SHOOTER", ikona = "r_strzal", kolor = "#22C3B0", zasada = "Hits from far away, stays safe", rada = "SHOOTERS hit towers from a safe distance!" },
	leczy = { nazwa = "HEALER", ikona = "r_leczy", kolor = "#FF77B0", zasada = "Heals the cats nearby", rada = "Your cats fall too fast. Bring a HEALER!" },
	wzmacnia = { nazwa = "BOOSTER", ikona = "r_wzmacnia", kolor = "#FF9A3C", zasada = "Cats nearby hit 30% harder", rada = "One BOOSTER makes every cat nearby 30% stronger!" },
	bomba = { nazwa = "SMASHER", ikona = "r_bomba", kolor = "#9B6BFF", zasada = "Breaks shields, hits a whole area", rada = "Shields and crowds? Send a SMASHER!" },
} :: { [string]: Klasa }
D.AURA = { moc = 0.3, r = 18 } -- wzmacniacz: koty w tym promieniu biją mocniej
D.KRYT = { szansa = 0.25, x = 4 }
-- słabość: nad wieżą wisi ikona klasy, której się boi. Zwykła wieża zawsze boi się tej samej, boss i klatka zmieniają ją co „zmiana” sekund
D.SLABOSC = { x = 2, zmiana = 7 }
-- karta w kolorze słabości: kot nie idzie od startu, tylko wskakuje prosto na wieżę i wali tyle, ile zwykle przez „sekund” sekund
D.PERFEKT = { sekund = 4, czas = 0.45 }
-- trzy takie same koty na torze łączą się w jednego: MEGA, a trzy MEGA w GIGA
D.MEGA = { ile = 3, x = 3.7, skala = { 1.55, 2.3 }, nazwy = { "MEGA", "GIGA" } }

------------------------------------------------------------------ skrzynki: każda ma własne koty, własne szanse i większe otwarcie
export type Skrzynka = {
	id: string, nazwa: string, cena: number, baza: number, moc: number, opis: string,
	koty: { { kot: string, szansa: number } },
}
-- „szansa” = 1 na tyle; pierwszy kot bierze resztę do 100%
D.skrzynki = {
	{ id = "karton", nazwa = "CARDBOARD BOX", cena = 25, baza = 0, moc = 1, opis = "It moves by itself.",
		koty = { { kot = "box", szansa = 2 }, { kot = "loaf", szansa = 5 }, { kot = "sock", szansa = 8 }, { kot = "nurse", szansa = 9 }, { kot = "bucket", szansa = 16 }, { kot = "yarn", szansa = 60 } } },
	{ id = "puszka", nazwa = "FISH TIN", cena = 110, baza = 3, moc = 2.6, opis = "Smells like victory.",
		koty = { { kot = "cone", szansa = 2 }, { kot = "plane", szansa = 4 }, { kot = "chef", szansa = 7 }, { kot = "boxer", szansa = 12 }, { kot = "umbrella", szansa = 25 }, { kot = "sushi", szansa = 150 } } },
	{ id = "zabawki", nazwa = "TOY CRATE", cena = 600, baza = 6, moc = 7, opis = "Do not shake.",
		koty = { { kot = "cactus", szansa = 2 }, { kot = "banana", szansa = 4 }, { kot = "ninja", szansa = 8 }, { kot = "splash", szansa = 14 }, { kot = "disco", szansa = 60 }, { kot = "rocket", szansa = 500 } } },
	{ id = "sejf", nazwa = "ROYAL SAFE", cena = 5000, baza = 10, moc = 20, opis = "The King's own snacks.",
		koty = { { kot = "knight", szansa = 2 }, { kot = "wizard", szansa = 3 }, { kot = "long", szansa = 10 }, { kot = "queen", szansa = 30 }, { kot = "astro", szansa = 100 }, { kot = "volcano", szansa = 2500 } } },
	{ id = "bomba", nazwa = "BATH BOMB", cena = 15000, baza = 13, moc = 42, opis = "Just add water. Then run.",
		koty = { { kot = "towel", szansa = 2 }, { kot = "snorkel", szansa = 3 }, { kot = "mermaid", szansa = 12 }, { kot = "spa", szansa = 25 }, { kot = "shark", szansa = 150 }, { kot = "triton", szansa = 5000 } } },
	{ id = "kosmos", nazwa = "COSMIC BOX", cena = 90000, baza = 17, moc = 95, opis = "Fell from the top shelf of space.",
		koty = { { kot = "ghost", szansa = 2 }, { kot = "dragon", szansa = 3 }, { kot = "angel", szansa = 20 }, { kot = "alien", szansa = 120 }, { kot = "galaxy", szansa = 1000 }, { kot = "blackhole", szansa = 100000 } } },
	{ id = "lodowka", nazwa = "MIDNIGHT FRIDGE", cena = 1000000, baza = 22, moc = 280, opis = "It snores. Do not wake it.",
		koty = { { kot = "taco", szansa = 2 }, { kot = "donut", szansa = 3 }, { kot = "pizza", szansa = 25 }, { kot = "chili", szansa = 150 }, { kot = "cake", szansa = 2000 }, { kot = "tuna", szansa = 1000000 } } },
	{ id = "donica", nazwa = "FLOWER POT", cena = 100000000, baza = 30, moc = 1000, opis = "Something in there is purring.",
		koty = { { kot = "frog", szansa = 2 }, { kot = "bee", szansa = 3 }, { kot = "mush", szansa = 25 }, { kot = "sunflower", szansa = 200 }, { kot = "scarecrow", szansa = 3000 }, { kot = "unicorn", szansa = 10000000 } } },
	{ id = "transporterek", nazwa = "PET CARRIER", cena = 20000000000, baza = 40, moc = 12000, opis = "Do not open. Really.",
		koty = { { kot = "skeleton", szansa = 2 }, { kot = "mummy", szansa = 3 }, { kot = "doctor", szansa = 30 }, { kot = "robot", szansa = 250 }, { kot = "vampire", szansa = 5000 }, { kot = "pharaoh", szansa = 100000000 } } },
} :: { Skrzynka }

------------------------------------------------------------------ koty
export type Kot = {
	id: string, nazwa: string, rzadkosc: string, rola: string, klasa: string, koszt: number, waga: number, opis: string, umie: string,
	skala: number?, ciezki: boolean?, lata: boolean?, siersc: string?,
	hp: number, dmg: number, tempo: number, zasieg: number, pred: number, skrzynka: number, szansa: number,
}
-- waga = ile mocy ponad zwykłego kota z tej samej skrzynki (rzadszy = mocniejszy)
local spis = {
	{ id = "box", nazwa = "Box Cat", rzadkosc = "common", rola = "tank", koszt = 2, waga = 1, siersc = "grey", ciezki = true, opis = "Refuses to leave the box.", umie = "Cardboard armor: shots hurt 40% less" },
	{ id = "loaf", nazwa = "Loaf Cat", rzadkosc = "common", rola = "fighter", koszt = 2, waga = 1.1, siersc = "cream", opis = "Already asleep.", umie = "Too sleepy to be scared of cucumbers" },
	{ id = "sock", nazwa = "Sock Cat", rzadkosc = "common", rola = "runner", koszt = 1, waga = 0.8, siersc = "white", opis = "So that is where they go.", umie = "Super fast and super cheap" },
	{ id = "bucket", nazwa = "Bucket Cat", rzadkosc = "uncommon", rola = "fighter", koszt = 3, waga = 1.7, siersc = "tux", opis = "Sees nothing. Fears nothing.", umie = "First hit is a triple headbutt. Laser proof" },
	{ id = "nurse", nazwa = "Nurse Cat", rzadkosc = "uncommon", rola = "helper", koszt = 2, waga = 1.2, siersc = "white", opis = "This will only hurt a lot.", umie = "Bandages the most hurt cat every 2 seconds" },
	{ id = "yarn", nazwa = "Yarn Cat", rzadkosc = "rare", rola = "shooter", koszt = 3, waga = 2.6, siersc = "calico", opis = "One long problem.", umie = "Throws yarn from far away" },

	{ id = "cone", nazwa = "Cone Cat", rzadkosc = "common", rola = "tank", koszt = 2, waga = 1, siersc = "orange", ciezki = true, opis = "The vet sends her regards.", umie = "Bounces 30% of every shot back" },
	{ id = "plane", nazwa = "Paper Plane Cat", rzadkosc = "uncommon", rola = "shooter", koszt = 2, waga = 1.1, siersc = "white", lata = true, opis = "Homework, but airborne.", umie = "Flies over every enemy on the floor" },
	{ id = "chef", nazwa = "Chef Cat", rzadkosc = "rare", rola = "helper", koszt = 3, waga = 1.7, siersc = "tux", opis = "Tastes everything twice.", umie = "Feeds the most hurt cat every 2 seconds" },
	{ id = "boxer", nazwa = "Boxer Cat", rzadkosc = "rare", rola = "kryt", koszt = 3, waga = 1.9, siersc = "orange", opis = "Floats like a cat. Stings like a cat.", umie = "Every 4th punch is a KNOCKOUT: x6 and a stun" },
	{ id = "umbrella", nazwa = "Umbrella Cat", rzadkosc = "rare", rola = "helper", koszt = 3, waga = 2.4, siersc = "cream", opis = "Never been wet. Not once.", umie = "Keeps all cats near him dry and in place" },
	{ id = "sushi", nazwa = "Sushi Cat", rzadkosc = "epic", rola = "giant", koszt = 5, waga = 4, siersc = "calico", skala = 1.35, ciezki = true, opis = "Do not eat. He bites back.", umie = "Heavy. Hits everything around him" },

	{ id = "cactus", nazwa = "Cactus Cat", rzadkosc = "uncommon", rola = "tank", koszt = 2, waga = 1, siersc = "grey", ciezki = true, opis = "Free hugs.", umie = "Whoever touches him gets hurt" },
	{ id = "banana", nazwa = "Banana Cat", rzadkosc = "uncommon", rola = "fighter", koszt = 2, waga = 1.15, siersc = "cream", opis = "Slippery business.", umie = "Drops peels. Enemies slip and fall" },
	{ id = "ninja", nazwa = "Ninja Cat", rzadkosc = "rare", rola = "runner", koszt = 3, waga = 1.8, siersc = "tux", opis = "You did not see him.", umie = "One hit in three deals triple damage" },
	{ id = "splash", nazwa = "Splash Cat", rzadkosc = "rare", rola = "shooter", koszt = 3, waga = 2, siersc = "calico", opis = "Revenge is best served wet.", umie = "Water jet hits every tower in a line" },
	{ id = "disco", nazwa = "Disco Cat", rzadkosc = "epic", rola = "helper", koszt = 4, waga = 3, siersc = "grey", opis = "The floor is his now.", umie = "Every cat nearby attacks 35% faster" },
	{ id = "rocket", nazwa = "Rocket Cat", rzadkosc = "legendary", rola = "bomber", koszt = 4, waga = 5, siersc = "orange", lata = true, opis = "No brakes. No plan.", umie = "Flies into a tower and explodes" },

	{ id = "knight", nazwa = "Knight Cat", rzadkosc = "rare", rola = "tank", koszt = 3, waga = 1, siersc = "white", ciezki = true, opis = "Sir Meowsalot.", umie = "Towers can only shoot at him" },
	{ id = "wizard", nazwa = "Wizard Cat", rzadkosc = "epic", rola = "shooter", koszt = 4, waga = 1.3, siersc = "grey", opis = "Pointy hat, real spells.", umie = "Magic hits everything close to the target" },
	{ id = "long", nazwa = "Long Cat", rzadkosc = "legendary", rola = "fighter", koszt = 4, waga = 2.2, siersc = "grey", opis = "Still coming out of the box.", umie = "Slaps from very far. Very, very far" },
	{ id = "queen", nazwa = "Queen Cat", rzadkosc = "epic", rola = "helper", koszt = 4, waga = 2, siersc = "white", opis = "You may clap now.", umie = "Every cat near her lands crits too" },
	{ id = "astro", nazwa = "Astronaut Cat", rzadkosc = "legendary", rola = "giant", koszt = 5, waga = 3.4, siersc = "orange", skala = 1.3, ciezki = true, opis = "One small step for a cat.", umie = "Big moon jump that shakes the floor" },
	{ id = "volcano", nazwa = "Volcano Cat", rzadkosc = "mythic", rola = "giant", koszt = 7, waga = 9, siersc = "lava", skala = 1.55, ciezki = true, opis = "Your floor was in the way.", umie = "Erupts every 6 seconds" },

	{ id = "towel", nazwa = "Towel Cat", rzadkosc = "uncommon", rola = "fighter", koszt = 2, waga = 1, siersc = "orange", opis = "Bath? He prefers the weapon.", umie = "Towel whip: enemies fly far back" },
	{ id = "snorkel", nazwa = "Snorkel Cat", rzadkosc = "rare", rola = "runner", koszt = 2, waga = 1.25, siersc = "grey", opis = "Ready for one drop of rain.", umie = "Water, bubbles and floods do nothing to him" },
	{ id = "mermaid", nazwa = "Purrmaid", rzadkosc = "epic", rola = "helper", koszt = 4, waga = 1.8, siersc = "calico", opis = "Half fish. She is conflicted.", umie = "Sings the closest tower to sleep" },
	{ id = "spa", nazwa = "Spa Cat", rzadkosc = "epic", rola = "helper", koszt = 4, waga = 2.2, siersc = "cream", opis = "Cucumbers? Only on the eyes.", umie = "Warm steam heals everyone around" },
	{ id = "shark", nazwa = "Shark Cat", rzadkosc = "legendary", rola = "giant", koszt = 5, waga = 3.2, siersc = "white", skala = 1.4, ciezki = true, opis = "Only the fin is a costume.", umie = "Eats monsters whole. CHOMP!" },
	{ id = "triton", nazwa = "King Triton Cat", rzadkosc = "mythic", rola = "giant", koszt = 7, waga = 8, siersc = "cream", skala = 1.6, ciezki = true, opis = "Ruler of all seven bathtubs.", umie = "Giant wave hits every tower ahead" },

	{ id = "ghost", nazwa = "Ghost Cat", rzadkosc = "epic", rola = "fighter", koszt = 3, waga = 1, siersc = "ghost", opis = "On life number ten.", umie = "Half of all shots go right through" },
	{ id = "dragon", nazwa = "Dragon Cat", rzadkosc = "legendary", rola = "giant", koszt = 5, waga = 1.7, siersc = "dragon", skala = 1.45, ciezki = true, opis = "Hoards socks, not gold.", umie = "Breathes fire over the whole lane" },
	{ id = "angel", nazwa = "Angel Cat", rzadkosc = "mythic", rola = "helper", koszt = 5, waga = 3, siersc = "white", lata = true, opis = "Knocks things off clouds.", umie = "Saves fallen cats and heals everyone" },
	{ id = "alien", nazwa = "Alien Cat", rzadkosc = "legendary", rola = "kryt", koszt = 5, waga = 2.6, siersc = "ghost", opis = "Comes in peace. Mostly.", umie = "Ray gun: every 3rd shot is a x4 crit" },
	{ id = "galaxy", nazwa = "Galaxy Cat", rzadkosc = "mythic", rola = "shooter", koszt = 7, waga = 8, siersc = "galaxy", skala = 1.4, opis = "Older than the kitchen.", umie = "Stops time for every tower" },
	{ id = "blackhole", nazwa = "Black Hole Cat", rzadkosc = "secret", rola = "giant", koszt = 9, waga = 30, siersc = "void", skala = 1.7, ciezki = true, opis = "Ate the last button.", umie = "Eats a piece of every tower, whole" },

	{ id = "taco", nazwa = "Taco Cat", rzadkosc = "rare", rola = "fighter", koszt = 3, waga = 1, siersc = "orange", opis = "Backwards he is still Taco Cat.", umie = "Knock him out and he comes right back" },
	{ id = "donut", nazwa = "Donut Cat", rzadkosc = "epic", rola = "tank", koszt = 4, waga = 1.3, siersc = "white", ciezki = true, opis = "The hole is the best part.", umie = "4 in 10 shots fly through the hole" },
	{ id = "pizza", nazwa = "Pizza Cat", rzadkosc = "legendary", rola = "fighter", koszt = 4, waga = 2.4, siersc = "calico", opis = "Pineapple is a war crime.", umie = "Melted cheese: towers shoot half as fast" },
	{ id = "chili", nazwa = "Chili Cat", rzadkosc = "legendary", rola = "kryt", koszt = 5, waga = 2.8, siersc = "orange", opis = "Regrets nothing. Drinks milk.", umie = "Crits set towers on fire" },
	{ id = "cake", nazwa = "Birthday Cat", rzadkosc = "mythic", rola = "helper", koszt = 6, waga = 5, siersc = "cream", opis = "It is his birthday. Every day.", umie = "Party! All cats nearby go wild" },
	{ id = "tuna", nazwa = "Golden Tuna Cat", rzadkosc = "secret", rola = "giant", koszt = 9, waga = 30, siersc = "grey", skala = 1.7, ciezki = true, opis = "What all the other cats dream of.", umie = "Every hit pays you fish" },

	{ id = "frog", nazwa = "Frog Cat", rzadkosc = "epic", rola = "fighter", koszt = 3, waga = 1, siersc = "grey", opis = "Ribbit. I mean, meow.", umie = "Hops right onto the enemy. SPLAT!" },
	{ id = "bee", nazwa = "Bee Cat", rzadkosc = "epic", rola = "runner", koszt = 3, waga = 1.25, siersc = "orange", lata = true, opis = "Makes honey. And threats.", umie = "Flies. Crits poison the tower" },
	{ id = "mush", nazwa = "Mushroom Cat", rzadkosc = "legendary", rola = "helper", koszt = 4, waga = 2.3, siersc = "cream", opis = "A fun guy.", umie = "Spores heal cats and put monsters to sleep" },
	{ id = "sunflower", nazwa = "Sunflower Cat", rzadkosc = "legendary", rola = "shooter", koszt = 4, waga = 2.9, siersc = "orange", opis = "Always looks at the bright side.", umie = "Sun beam grows stronger on the same target" },
	{ id = "scarecrow", nazwa = "Scarecrow Cat", rzadkosc = "mythic", rola = "tank", koszt = 6, waga = 5, siersc = "cream", skala = 1.35, ciezki = true, opis = "Scared of crows.", umie = "Monsters run away from him" },
	{ id = "unicorn", nazwa = "Unicorn Cat", rzadkosc = "secret", rola = "giant", koszt = 9, waga = 30, siersc = "white", skala = 1.7, ciezki = true, opis = "It is a horn. Do not ask.", umie = "Rainbow charge hits everything ahead" },

	{ id = "skeleton", nazwa = "Skeleton Cat", rzadkosc = "epic", rola = "kryt", koszt = 3, waga = 1, siersc = "tux", opis = "Big boned.", umie = "Throws bones that fly back and hit twice" },
	{ id = "mummy", nazwa = "Mummy Cat", rzadkosc = "epic", rola = "tank", koszt = 4, waga = 1.3, siersc = "cream", ciezki = true, opis = "Used the whole roll.", umie = "Wraps a tower so it cannot shoot" },
	{ id = "doctor", nazwa = "Doctor Cat", rzadkosc = "legendary", rola = "helper", koszt = 5, waga = 2.4, siersc = "tux", opis = "He did his own research.", umie = "Brings back your strongest fallen cat" },
	{ id = "robot", nazwa = "Robo Cat", rzadkosc = "legendary", rola = "shooter", koszt = 5, waga = 3, siersc = "grey", opis = "Beep. Boop. Purr.", umie = "Two lasers, two targets" },
	{ id = "vampire", nazwa = "Vampire Cat", rzadkosc = "mythic", rola = "fighter", koszt = 6, waga = 5.5, siersc = "tux", skala = 1.3, opis = "Allergic to garlic and Mondays.", umie = "Steals health for every cat nearby" },
	{ id = "pharaoh", nazwa = "Pharaoh Cat", rzadkosc = "secret", rola = "giant", koszt = 9, waga = 30, siersc = "orange", skala = 1.7, ciezki = true, opis = "Worshipped since 3000 BC. As it should be.", umie = "All cats nearby hit twice" },
}

-- klasa każdego kota
local KLASA: { [string]: { string } } = {
	tank = { "box", "cone", "cactus", "knight", "donut", "scarecrow", "mummy" },
	walka = { "loaf", "sock", "banana", "long", "towel", "snorkel", "ghost", "taco", "pizza", "frog", "vampire" },
	kryt = { "bucket", "boxer", "ninja", "alien", "chili", "bee", "skeleton" },
	strzal = { "yarn", "plane", "splash", "wizard", "galaxy", "sunflower", "robot" },
	leczy = { "nurse", "chef", "spa", "angel", "mush", "doctor" },
	wzmacnia = { "umbrella", "disco", "queen", "mermaid", "cake", "pharaoh" },
	bomba = { "sushi", "rocket", "astro", "volcano", "shark", "triton", "dragon", "blackhole", "tuna", "unicorn" },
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
for kl, l in KLASA do for _, id in l do (D.koty :: any)[id].klasa = kl end end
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
	k.bucket.pred, k.alien.zasieg, k.alien.pred, k.splash.zasieg, k.spa.zasieg = 18, 24, 17, 24, 6
	k.skeleton.zasieg, k.sunflower.zasieg, k.robot.zasieg, k.unicorn.zasieg, k.pharaoh.zasieg = 22, 30, 28, 8, 9
	-- pierwszy kot z pudła bierze resztę do 100%, więc jego „1 na ile” wynika z pozostałych
	for _, s in D.skrzynki do
		local reszta = 1
		for i = 2, #s.koty do reszta -= 1 / s.koty[i].szansa end
		s.koty[1].szansa = math.floor(10 / reszta + 0.5) / 10
		k[s.koty[1].kot].szansa = s.koty[1].szansa
	end
end

------------------------------------------------------------------ pary: dwa koty naraz na torze dają coś ekstra. Odkryta para zostaje w księdze
-- co: moc (oba biją x1.6), tempo, kryt, lecz, tarcza, bum (wspólny cios), usypia, rybki
export type Para = { a: string, b: string, nazwa: string, co: string }
D.pary = {
	{ a = "box", b = "loaf", nazwa = "LUNCH BOX", co = "moc" },
	{ a = "box", b = "nurse", nazwa = "FIRST AID KIT", co = "tarcza" },
	{ a = "bucket", b = "sock", nazwa = "LAUNDRY DAY", co = "tempo" },
	{ a = "chef", b = "loaf", nazwa = "FRESH BREAD", co = "lecz" },
	{ a = "cone", b = "nurse", nazwa = "VET VISIT", co = "lecz" },
	{ a = "boxer", b = "bucket", nazwa = "HARD HEADS", co = "bum" },
	{ a = "plane", b = "umbrella", nazwa = "BAD WEATHER", co = "usypia" },
	{ a = "sushi", b = "ninja", nazwa = "SUSHI NIGHT", co = "bum" },
	{ a = "banana", b = "chef", nazwa = "BANANA SPLIT", co = "tempo" },
	{ a = "cactus", b = "splash", nazwa = "WATER YOUR PLANTS", co = "tarcza" },
	{ a = "disco", b = "ninja", nazwa = "DANCE BATTLE", co = "kryt" },
	{ a = "rocket", b = "astro", nazwa = "LIFT OFF", co = "bum" },
	{ a = "knight", b = "queen", nazwa = "YES, YOUR MAJESTY", co = "moc" },
	{ a = "wizard", b = "bucket", nazwa = "MAGIC MOP", co = "bum" },
	{ a = "long", b = "loaf", nazwa = "BAGUETTE", co = "moc" },
	{ a = "towel", b = "spa", nazwa = "SPA DAY", co = "lecz" },
	{ a = "shark", b = "snorkel", nazwa = "BAD SWIM", co = "bum" },
	{ a = "mermaid", b = "triton", nazwa = "OCEAN DRAMA", co = "usypia" },
	{ a = "dragon", b = "knight", nazwa = "NOT THIS TIME", co = "bum" },
	{ a = "ghost", b = "angel", nazwa = "AFTERLIFE", co = "tarcza" },
	{ a = "alien", b = "galaxy", nazwa = "CLOSE ENCOUNTER", co = "usypia" },
	{ a = "taco", b = "chili", nazwa = "EXTRA SPICY", co = "kryt" },
	{ a = "donut", b = "pizza", nazwa = "CHEAT DAY", co = "moc" },
	{ a = "cake", b = "disco", nazwa = "BEST PARTY EVER", co = "tempo" },
	{ a = "tuna", b = "chef", nazwa = "FANCY DINNER", co = "rybki" },
	{ a = "bee", b = "sunflower", nazwa = "POLLINATION", co = "tempo" },
	{ a = "mush", b = "pizza", nazwa = "EXTRA TOPPINGS", co = "lecz" },
	{ a = "scarecrow", b = "ghost", nazwa = "BOO!", co = "usypia" },
	{ a = "unicorn", b = "galaxy", nazwa = "TOO MANY SPARKLES", co = "moc" },
	{ a = "mummy", b = "pharaoh", nazwa = "FAMILY TREE", co = "moc" },
	{ a = "skeleton", b = "doctor", nazwa = "CHECKUP", co = "lecz" },
	{ a = "robot", b = "alien", nazwa = "TAKE ME TO YOUR LEADER", co = "usypia" },
	{ a = "vampire", b = "ghost", nazwa = "HALLOWEEN PARTY", co = "kryt" },
	{ a = "frog", b = "queen", nazwa = "KISS THE FROG", co = "tarcza" },
} :: { Para }
D.PARA = {
	moc = { tekst = "Both hit 60% harder", x = 1.6 },
	tempo = { tekst = "All cats attack 25% faster", x = 1.25 },
	kryt = { tekst = "All cats land crits", x = 0.15 },
	lecz = { tekst = "Heals the whole army", co = 3, x = 0.07 },
	tarcza = { tekst = "Shields the whole army", co = 9, x = 0.22 },
	bum = { tekst = "Big attack together", co = 7, x = 6 },
	usypia = { tekst = "Stuns the towers", co = 8, x = 2 },
	rybki = { tekst = "+30% fish", x = 0.3 },
} :: { [string]: { tekst: string, x: number, co: number? } }

------------------------------------------------------------------ przeciwnicy: sprzęty z kuchni i łazienki (życie i siła mnożone przez etap)
-- „jak” = typ, którego kości, ruch i zachowanie dziedziczy sprzęt; bez niego sprzęt jest sam dla siebie wzorem
export type Budynek = { nazwa: string, jak: string?, slaby: string?, hp: number, sila: number, co: number, zasieg: number, r: number, trik: string? }
D.budynki = {
	butelka = { nazwa = "Spray Bottle", hp = 1, sila = 1, co = 1.15, zasieg = 46, r = 4.2, slaby = "walka", trik = "WATER pushes cats back" },
	laser = { nazwa = "Laser", hp = 0.85, sila = 0.5, co = 5.5, zasieg = 52, r = 4, slaby = "kryt", trik = "Cats must chase the red dot" },
	toster = { nazwa = "Toaster", hp = 1.25, sila = 1.5, co = 3.1, zasieg = 60, r = 5, slaby = "strzal", trik = "Hot toast hits groups" },
	ogorek = { nazwa = "Cucumber Cannon", hp = 1.15, sila = 0.4, co = 4.6, zasieg = 55, r = 4.6, slaby = "tank", trik = "Cucumbers scare cats away" },
	wiatrak = { nazwa = "Fan", hp = 1.35, sila = 0.3, co = 5.5, zasieg = 40, r = 4.8, slaby = "bomba", trik = "Wind blows light cats back" },
	czajnik = { nazwa = "Kettle", hp = 1.6, sila = 0.55, co = 4.2, zasieg = 21, r = 4.8, slaby = "strzal", trik = "Steam burns everyone close" },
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
	-- nocni bossowie z kuchni
	mikrofala = { nazwa = "Ding Dong", jak = "krol", hp = 10.5, sila = 1.5, co = 4, zasieg = 90, r = 12, trik = "DING! Popcorn everywhere. Then the door is open!" },
	mroz = { nazwa = "King Frost", jak = "krol", hp = 11, sila = 1.6, co = 4.2, zasieg = 90, r = 12, trik = "Frozen cats? BREAK the ice!" },
	-- ogród
	zraszacz = { nazwa = "Lawn Sprinkler", jak = "butelka", hp = 1, sila = 1, co = 1.15, zasieg = 46, r = 4.2, trik = "WATER pushes cats back" },
	karmnik = { nazwa = "Bird Feeder", jak = "laser", hp = 0.95, sila = 0.6, co = 5, zasieg = 54, r = 4.2, trik = "BIRD! Cats must chase it" },
	krasnal = { nazwa = "Garden Gnome", jak = "toster", hp = 1.25, sila = 1.5, co = 3.1, zasieg = 60, r = 5, trik = "Mushrooms hit groups" },
	dyniarka = { nazwa = "Pumpkin Cannon", jak = "ogorek", hp = 1.2, sila = 0.7, co = 4.4, zasieg = 55, r = 4.8, trik = "Pumpkins scare cats away" },
	dmuchawa = { nazwa = "Leaf Blower", jak = "wiatrak", hp = 1.35, sila = 0.4, co = 5.2, zasieg = 42, r = 4.8, trik = "Blows light cats back" },
	grill = { nazwa = "Grumpy Grill", jak = "czajnik", hp = 1.6, sila = 0.6, co = 4.2, zasieg = 22, r = 5, trik = "Smoke burns everyone close" },
	kosiarka = { nazwa = "Mowzilla", jak = "krol", hp = 11, sila = 1.6, co = 4.2, zasieg = 90, r = 12, trik = "He charges down the lane. Then he runs out of gas!" },
	pies = { nazwa = "Good Boy", jak = "krol", hp = 11, sila = 1.6, co = 4.2, zasieg = 90, r = 12.5, trik = "WOOF! Everyone runs. Then he wants belly rubs!" },
	-- gabinet weterynarza
	strzykawka = { nazwa = "Syringe Squirter", jak = "butelka", hp = 1, sila = 1, co = 1.15, zasieg = 46, r = 4.2, trik = "Squirts cats back" },
	lampa = { nazwa = "Exam Lamp", jak = "laser", hp = 0.95, sila = 0.7, co = 5, zasieg = 54, r = 4.2, trik = "Cats run after the light" },
	stozkarka = { nazwa = "Cone Machine", jak = "laser", hp = 1, sila = 0.8, co = 4.6, zasieg = 54, r = 4.4, trik = "Puts cones on cats. KNOCK them off!" },
	pigularka = { nazwa = "Pill Popper", jak = "toster", hp = 1.25, sila = 1.5, co = 3.1, zasieg = 60, r = 5, trik = "Bitter pills for the whole group" },
	termometr = { nazwa = "Thermometer Cannon", jak = "ogorek", hp = 1.2, sila = 0.7, co = 4.4, zasieg = 55, r = 4.8, trik = "Every cat runs from this one" },
	sprej = { nazwa = "Flea Spray", jak = "czajnik", hp = 1.6, sila = 0.6, co = 4.2, zasieg = 22, r = 4.8, trik = "It stinks! Hit it fast" },
	transporter = { nazwa = "The Carrier", jak = "krol", hp = 11.5, sila = 1.6, co = 4.2, zasieg = 90, r = 12.5, trik = "He locks cats inside. Hit him to free them!" },
	rekawica = { nazwa = "The Vet", jak = "krol", hp = 12, sila = 1.7, co = 4, zasieg = 90, r = 12.5, trik = "SLAP! Run from the shadow, then hit the hand!" },
} :: { [string]: Budynek }
function D.jak(typ: string): string
	local d = D.budynki[typ]
	return d and d.jak or typ
end
for _, d in D.budynki do if d.jak and not d.slaby then d.slaby = D.budynki[d.jak].slaby end end

-- cechy mini-bossów: każda uczy jednej klasy (klasa = ikona rady przy wejściu)
export type Cecha = { nazwa: string, tekst: string, klasa: string }
D.CECHY = {
	gruby = { nazwa = "CHONKY", tekst = "So much health! Bring a BOOSTER", klasa = "wzmacnia" },
	matka = { nazwa = "SPAWNER", tekst = "Calls monsters. FIGHTERS love that", klasa = "walka" },
	tarcza = { nazwa = "SHIELDED", tekst = "Break the shield with a SMASHER", klasa = "bomba" },
	kolce = { nazwa = "SPIKY", tekst = "Hurts all who touch it. Use SHOOTERS", klasa = "strzal" },
	medyk = { nazwa = "FIXER", tekst = "Repairs itself. Stop it with CRITS", klasa = "kryt" },
	zly = { nazwa = "HOT HEAD", tekst = "Goes mad at half health. Bring a HEALER", klasa = "leczy" },
	szybki = { nazwa = "HYPER", tekst = "Shoots twice as fast. TANK it", klasa = "tank" },
	wybuch = { nazwa = "EXPLOSIVE", tekst = "It goes BOOM and cracks the cage", klasa = "bomba" },
} :: { [string]: Cecha }
D.MINI = { hp = 2.5, sila = 1.25, skala = 1.5 }
-- wielcy bossowie: czym plują, kogo wołają i co robią, gdy nabiorą sił (Bitwa.luau, ATAK)
export type Boss = { pocisk: string, wola: string, atak: string }
D.BOSS = {
	krol = { pocisk = "kurz", wola = "kurz", atak = "ssie" },
	tron = { pocisk = "kaczka", wola = "kaczuszka", atak = "ssie" },
	mikrofala = { pocisk = "popcorn", wola = "kurz", atak = "ding" },
	mroz = { pocisk = "lod", wola = "gabka", atak = "mroz" },
	kosiarka = { pocisk = "trawa", wola = "mrowka", atak = "szarza" },
	pies = { pocisk = "pilka", wola = "pchla", atak = "szczek" },
	transporter = { pocisk = "kosc", wola = "pchla", atak = "lapie" },
	rekawica = { pocisk = "igla", wola = "kapsulka", atak = "klaps" },
} :: { [string]: Boss }

export type Potwor = { nazwa: string, hp: number, sila: number, tempo: number, pred: number, r: number, zasieg: number }
D.potwory = {
	kurz = { nazwa = "Dust Bunny", hp = 0.14, sila = 0.35, tempo = 0.9, pred = 15, r = 1.6, zasieg = 3.4 },
	gabka = { nazwa = "Angry Soap", hp = 0.42, sila = 0.6, tempo = 1.3, pred = 10, r = 2.4, zasieg = 4 },
	robot = { nazwa = "Robot Vacuum", hp = 1, sila = 1.1, tempo = 1.6, pred = 12, r = 3.2, zasieg = 4.6 },
	kaczuszka = { nazwa = "Angry Ducky", hp = 0.16, sila = 0.35, tempo = 0.85, pred = 16, r = 1.6, zasieg = 3.4 },
	krab = { nazwa = "Bath Crab", hp = 0.6, sila = 0.8, tempo = 1, pred = 13, r = 2.6, zasieg = 4.2 },
	mrowka = { nazwa = "Picnic Ant", hp = 0.13, sila = 0.35, tempo = 0.8, pred = 19, r = 1.5, zasieg = 3.4 },
	slimak = { nazwa = "Grumpy Snail", hp = 0.8, sila = 0.9, tempo = 1.5, pred = 7, r = 2.6, zasieg = 4.2 },
	kret = { nazwa = "Garden Mole", hp = 0.95, sila = 1.1, tempo = 1.5, pred = 12, r = 3, zasieg = 4.4 },
	pchla = { nazwa = "Giant Flea", hp = 0.14, sila = 0.4, tempo = 0.7, pred = 22, r = 1.5, zasieg = 3.4 },
	kapsulka = { nazwa = "Bad Pill", hp = 0.5, sila = 0.7, tempo = 1.1, pred = 13, r = 2.2, zasieg = 4 },
} :: { [string]: Potwor }

------------------------------------------------------------------ bazy: po dziesięć w świecie, piąta i dziesiąta to bossowie; numer na liście = numer bazy
-- p, pMini, czas i bezKlatki mają tylko piętra snu: gdzie stoją rzędy, ile sekund i że nie ma klatki na końcu
export type Etap = { nazwa: string, rzedy: { { string } }, potwory: { { co: string, ile: number, odstep: number } }, boss: string?, trik: string?, mini: { string }?, p: { number }?, pMini: number?, czas: number?, bezKlatki: boolean? }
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
	{ nazwa = "DING DONG", rzedy = { { "banki", "laser", "banki" }, { "mikrofala" } }, potwory = { { co = "kurz", ile = 5, odstep = 8 } }, boss = "mikrofala", trik = "mikrofala" },
	{ nazwa = "The Cold Cucumber", rzedy = { { "ogorek", "kaczka" }, { "pasta" }, { "ogorek", "rolka" } }, potwory = { { co = "gabka", ile = 3, odstep = 11 }, { co = "kurz", ile = 4, odstep = 10 } } },
	{ nazwa = "Night Breeze", rzedy = { { "wiatrak", "butelka" }, { "suszarka", "pasta" }, { "rolka", "butelka" } }, potwory = { { co = "krab", ile = 2, odstep = 12 }, { co = "kurz", ile = 4, odstep = 9 } } },
	{ nazwa = "Lights Out", rzedy = { { "laser", "banki" }, { "toster", "rolka" }, { "wiatrak", "ogorek" } }, potwory = { { co = "robot", ile = 2, odstep = 18 }, { co = "kaczuszka", ile = 5, odstep = 9 } } },
	{ nazwa = "Boiling Point", rzedy = { { "czajnik", "butelka" }, { "prysznic" }, { "toster", "pasta", "ogorek" } }, potwory = { { co = "krab", ile = 2, odstep = 11 }, { co = "robot", ile = 1, odstep = 17 } } },
	{ nazwa = "KING FROST", rzedy = { { "laser", "banki", "laser" }, { "mroz" } }, potwory = { { co = "gabka", ile = 2, odstep = 10 }, { co = "robot", ile = 1, odstep = 20 } }, boss = "mroz", trik = "mroz" },
	-- 31–40 ogród
	{ nazwa = "Fresh Air", rzedy = { { "zraszacz", "zraszacz" }, { "zraszacz" } }, potwory = { { co = "mrowka", ile = 5, odstep = 8 } } },
	{ nazwa = "Gnome Sweet Gnome", rzedy = { { "zraszacz" }, { "krasnal" }, { "zraszacz", "zraszacz" } }, potwory = { { co = "mrowka", ile = 5, odstep = 8 } }, trik = "krasnal" },
	{ nazwa = "For The Birds", rzedy = { { "zraszacz", "krasnal" }, { "karmnik" }, { "krasnal" } }, potwory = { { co = "slimak", ile = 1, odstep = 13 }, { co = "mrowka", ile = 4, odstep = 10 } }, trik = "karmnik" },
	{ nazwa = "Pumpkin Patch", rzedy = { { "karmnik", "zraszacz" }, { "dyniarka" }, { "krasnal", "zraszacz" } }, potwory = { { co = "mrowka", ile = 6, odstep = 8 } }, trik = "dyniarka" },
	{ nazwa = "MOWZILLA", rzedy = { { "zraszacz", "karmnik", "zraszacz" }, { "kosiarka" } }, potwory = { { co = "mrowka", ile = 5, odstep = 8 } }, boss = "kosiarka", trik = "kosiarka" },
	{ nazwa = "Fall Cleanup", rzedy = { { "dyniarka", "zraszacz" }, { "dmuchawa" }, { "krasnal", "karmnik" } }, potwory = { { co = "slimak", ile = 2, odstep = 12 }, { co = "mrowka", ile = 4, odstep = 10 } }, trik = "dmuchawa" },
	{ nazwa = "Barbecue Day", rzedy = { { "krasnal", "krasnal" }, { "grill" }, { "zraszacz", "dyniarka" } }, potwory = { { co = "kret", ile = 1, odstep = 13 }, { co = "mrowka", ile = 5, odstep = 9 } }, trik = "grill" },
	{ nazwa = "Gnome Army", rzedy = { { "krasnal", "krasnal", "krasnal" }, { "karmnik", "dmuchawa" }, { "krasnal", "dyniarka" } }, potwory = { { co = "mrowka", ile = 6, odstep = 8 }, { co = "slimak", ile = 1, odstep = 14 } } },
	{ nazwa = "The Compost", rzedy = { { "dmuchawa", "zraszacz" }, { "grill" }, { "dyniarka", "karmnik", "krasnal" } }, potwory = { { co = "kret", ile = 2, odstep = 13 }, { co = "slimak", ile = 1, odstep = 12 } } },
	{ nazwa = "GOOD BOY", rzedy = { { "karmnik", "krasnal", "karmnik" }, { "pies" } }, potwory = { { co = "pchla", ile = 5, odstep = 8 }, { co = "kret", ile = 1, odstep = 16 } }, boss = "pies", trik = "pies" },
	-- 41–50 gabinet weterynarza
	{ nazwa = "The Waiting Room", rzedy = { { "strzykawka", "strzykawka" }, { "strzykawka" } }, potwory = { { co = "pchla", ile = 6, odstep = 8 } } },
	{ nazwa = "Follow The Light", rzedy = { { "strzykawka" }, { "lampa" }, { "strzykawka", "strzykawka" } }, potwory = { { co = "pchla", ile = 5, odstep = 8 } }, trik = "lampa" },
	{ nazwa = "The Cone Room", rzedy = { { "lampa", "strzykawka" }, { "stozkarka" }, { "strzykawka", "lampa" } }, potwory = { { co = "kapsulka", ile = 2, odstep = 11 } }, trik = "stozkarka" },
	{ nazwa = "Take Your Pills", rzedy = { { "strzykawka", "stozkarka" }, { "pigularka" }, { "lampa", "strzykawka" } }, potwory = { { co = "kapsulka", ile = 3, odstep = 11 } }, trik = "pigularka" },
	{ nazwa = "THE CARRIER", rzedy = { { "stozkarka", "lampa", "stozkarka" }, { "transporter" } }, potwory = { { co = "pchla", ile = 5, odstep = 8 } }, boss = "transporter", trik = "transporter" },
	{ nazwa = "Say Aaah", rzedy = { { "pigularka", "strzykawka" }, { "termometr" }, { "stozkarka", "lampa" } }, potwory = { { co = "kapsulka", ile = 3, odstep = 10 }, { co = "pchla", ile = 4, odstep = 10 } }, trik = "termometr" },
	{ nazwa = "Flea Market", rzedy = { { "termometr", "strzykawka" }, { "sprej" }, { "pigularka", "stozkarka" } }, potwory = { { co = "pchla", ile = 8, odstep = 8 } }, trik = "sprej" },
	{ nazwa = "Night Shift", rzedy = { { "lampa", "strzykawka" }, { "termometr", "pigularka" }, { "strzykawka", "stozkarka" } }, potwory = { { co = "kapsulka", ile = 3, odstep = 10 }, { co = "robot", ile = 1, odstep = 18 } } },
	{ nazwa = "The Last Checkup", rzedy = { { "sprej", "strzykawka" }, { "termometr", "lampa" }, { "pigularka", "stozkarka", "pigularka" } }, potwory = { { co = "kapsulka", ile = 3, odstep = 9 }, { co = "pchla", ile = 5, odstep = 9 } } },
	{ nazwa = "THE VET", rzedy = { { "strzykawka", "lampa", "strzykawka" }, { "rekawica" } }, potwory = { { co = "kapsulka", ile = 3, odstep = 9 }, { co = "pchla", ile = 4, odstep = 10 } }, boss = "rekawica", trik = "rekawica" },
} :: { Etap }
-- mini-boss stoi przed klatką w każdej bazie od trzeciej, która nie ma wielkiego bossa: { sprzęt, imię, cecha }
for nr, m in {
	[3] = { "butelka", "BIG SQUIRT", "gruby" }, [4] = { "laser", "LASER LARRY", "matka" }, [6] = { "toster", "SIR TOASTALOT", "tarcza" }, [7] = { "ogorek", "BARON VON PICKLE", "kolce" }, [8] = { "wiatrak", "BIG FAN", "medyk" }, [9] = { "czajnik", "HOT HENRY", "zly" },
	[11] = { "kaczka", "CAPTAIN QUACK", "gruby" }, [12] = { "banki", "BUBBLE BOB", "matka" }, [13] = { "rolka", "ROLL MODEL", "szybki" }, [14] = { "kaczka", "SIR QUACKSALOT", "tarcza" }, [16] = { "pasta", "PROFESSOR PASTE", "kolce" }, [17] = { "suszarka", "HOT AIR HARRY", "zly" }, [18] = { "rolka", "THE LAST ROLL", "medyk" }, [19] = { "prysznic", "BIG DRIP", "wybuch" },
	[21] = { "toster", "CAPTAIN CRUMBS", "szybki" }, [22] = { "czajnik", "LADY BOIL", "zly" }, [23] = { "laser", "RED EYE RON", "medyk" }, [24] = { "toster", "BURNT BURT", "wybuch" }, [26] = { "ogorek", "COOL CUCUMBER", "tarcza" }, [27] = { "wiatrak", "BIGGER FAN", "gruby" }, [28] = { "banki", "THE BUBBLER", "matka" }, [29] = { "prysznic", "STORMY STEVE", "kolce" },
	[31] = { "zraszacz", "SPRINKLER SPIKE", "kolce" }, [32] = { "krasnal", "GNOME ALONE", "matka" }, [33] = { "karmnik", "EARLY BIRD", "szybki" }, [34] = { "dyniarka", "OLD JACK", "tarcza" }, [36] = { "dmuchawa", "LEAF ME ALONE", "gruby" }, [37] = { "grill", "GRILL SERGEANT", "zly" }, [38] = { "krasnal", "KING GNOME", "medyk" }, [39] = { "dyniarka", "PUMPKIN PAUL", "wybuch" },
	[41] = { "strzykawka", "LITTLE PINCH", "szybki" }, [42] = { "lampa", "BRIGHT IDEA", "medyk" }, [43] = { "stozkarka", "CONE OF SHAME", "tarcza" }, [44] = { "pigularka", "BITTER BETTY", "matka" }, [46] = { "termometr", "DOCTOR OUCH", "kolce" }, [47] = { "sprej", "SIR STINK", "zly" }, [48] = { "lampa", "THE SPOTLIGHT", "gruby" }, [49] = { "strzykawka", "BIG PINCH", "wybuch" },
} do D.etapy[nr].mini = m end
-- pokoj = folder z wystrojem (narzedzia/miejsce.luau i lazienka_miejsce.luau); swiatlo = oświetlenie (klient/Pokoje.luau)
export type Swiat = { nazwa: string, od: number, pokoj: string, swiatlo: string, muzyka: string }
D.SWIATY = {
	{ nazwa = "THE KITCHEN", od = 1, pokoj = "Kuchnia", swiatlo = "dzien", muzyka = "walka" },
	{ nazwa = "THE BATHROOM", od = 11, pokoj = "Lazienka", swiatlo = "lazienka", muzyka = "walka" },
	{ nazwa = "MIDNIGHT KITCHEN", od = 21, pokoj = "Kuchnia", swiatlo = "noc", muzyka = "noc" },
	{ nazwa = "THE GARDEN", od = 31, pokoj = "Ogrod", swiatlo = "ogrod", muzyka = "walka" },
	{ nazwa = "THE VET CLINIC", od = 41, pokoj = "Klinika", swiatlo = "klinika", muzyka = "noc" },
} :: { Swiat }
D.ZNAJOMI = { naOsobe = 0.1, maks = 5 } -- za każdego znajomego na tym samym serwerze +10% rybek, najwyżej +50%
D.OSTATNI = 50
function D.swiat(etap: number): number
	local w = 1
	if etap >= 1000 then
		-- sen: co pięć pięter inny pokój, spośród już otwartych
		return (etap // 1000 + (etap % 1000 - 1) // 5) % D.swiat(D.OSTATNI) + 1
	end
	for i, s in D.SWIATY do if etap >= s.od then w = i end end
	return w
end

------------------------------------------------------------------ SEN BEZ KOŃCA: tryb po dziesiątej bazie, krótkie piętra i moce do wyboru
-- Numer bazy snu = 1000 * odmiana + piętro. Układ piętra wynika z samego numeru, więc serwer i klient liczą go osobno.
D.SEN = {
	od = 10, warianty = 60, tlum = 54, -- najwięcej kotów naraz, żeby słabszy telefon dał radę
	a = 6, x = 0.75, zapas = 6, -- piętro jest tak trudne jak baza numer a + x * piętro; sen zaczyna się „zapas” pięter przed granicą gracza
	czas = 70, czasBossa = 110, bossCo = 5, leczy = 0.5,
	-- piętro płaci część zwykłej wygranej gracza, każde następne o 4% więcej; pierwszy sen dnia x3. Sprawdzone w testy/dlugo.py: sen ma 15–20 pięter, 6 minut i trochę więcej rybek na minutę niż zwykła baza
	rybki = 0.25, rosnie = 0.04, pierwszy = 3,
	rekordCo = 10, rekordPudla = 2, -- co tyle pięter nowego rekordu dodatkowe pudła
	szanse = { { 76, 21, 3 }, { 50, 38, 12 } }, -- zwykła, rzadka, legendarna moc: po zwykłym piętrze i po bossie
}
-- x: hp, dmg, tempo, lecz, regen, pazury, rybki, para mnożą; kryt, aura, slabosc, limit, wstaje, szalT dodają; klDmg i klHp tylko dla jednej klasy; mega = tyle kotów na MEGA
export type Moc = { id: string, nazwa: string, opis: string, ikona: string, rz: number, kl: string?, maks: number?, x: { [string]: any } }
D.MOCE = {
	{ id = "lapy", nazwa = "BIG PAWS", opis = "All cats hit 25% harder", ikona = "i_pazury", rz = 1, x = { dmg = 1.25 } },
	{ id = "futro", nazwa = "THICK FUR", opis = "All cats get 35% more health", ikona = "i_serce", rz = 1, x = { hp = 1.35 } },
	{ id = "gonitwa", nazwa = "SUGAR RUSH", opis = "All cats attack 15% faster", ikona = "i_stoper", rz = 1, x = { tempo = 1.15 } },
	{ id = "prad", nazwa = "ENERGY DRINK", opis = "Energy comes back 30% faster", ikona = "i_piorun", rz = 1, x = { regen = 1.3 } },
	{ id = "tlum", nazwa = "MORE CATS", opis = "3 more cats on the field", ikona = "i_armia", rz = 1, x = { limit = 3 } },
	{ id = "wlasne", nazwa = "SHARP CLAWS", opis = "Your own cat hits 60% harder", ikona = "i_miecz", rz = 1, x = { pazury = 1.6 } },
	{ id = "fart", nazwa = "LUCKY PAW", opis = "Crits happen 6% more often", ikona = "i_koniczyna", rz = 1, x = { kryt = 0.06 } },
	{ id = "tank", nazwa = "IRON BELLY", opis = "TANKS get double health", ikona = "r_tank", rz = 1, kl = "tank", x = { klHp = { "tank", 2 } } },
	{ id = "walka", nazwa = "ANGRY KITTY", opis = "FIGHTERS hit 50% harder", ikona = "r_walka", rz = 1, kl = "walka", x = { klDmg = { "walka", 1.5 } } },
	{ id = "strzal", nazwa = "GOOD AIM", opis = "SHOOTERS hit 50% harder", ikona = "r_strzal", rz = 1, kl = "strzal", x = { klDmg = { "strzal", 1.5 } } },
	{ id = "kryt", nazwa = "WEAK SPOT", opis = "CRIT cats hit 50% harder", ikona = "r_kryt", rz = 1, kl = "kryt", x = { klDmg = { "kryt", 1.5 } } },
	{ id = "bomba", nazwa = "BIGGER BOOM", opis = "SMASHERS hit 50% harder", ikona = "r_bomba", rz = 1, kl = "bomba", x = { klDmg = { "bomba", 1.5 } } },
	{ id = "leczy", nazwa = "WARM MILK", opis = "HEALERS heal 70% more", ikona = "r_leczy", rz = 1, kl = "leczy", x = { lecz = 1.7 } },
	{ id = "wzmacnia", nazwa = "LOUD PURR", opis = "BOOSTERS give 25% more damage", ikona = "r_wzmacnia", rz = 1, kl = "wzmacnia", x = { aura = 0.25 } },
	{ id = "slabosc", nazwa = "PICKY CATS", opis = "Same picture hits x3, not x2", ikona = "i_perk", rz = 2, maks = 2, x = { slabosc = 1 } },
	{ id = "para", nazwa = "BEST FRIENDS", opis = "Duo bonuses are twice as strong", ikona = "i_para", rz = 2, maks = 2, x = { para = 2 } },
	{ id = "wstaje", nazwa = "NINE LIVES", opis = "1 in 4 fallen cats gets back up", ikona = "i_zycie", rz = 2, maks = 2, x = { wstaje = 0.25 } },
	{ id = "szal", nazwa = "3 AM ZOOMIES", opis = "Zoomies fill up by themselves", ikona = "i_ksiezyc", rz = 2, maks = 2, x = { szalT = 4 } },
	{ id = "rybki", nazwa = "FISHY DREAM", opis = "Every floor pays 50% more fish", ikona = "ryba", rz = 2, maks = 3, x = { rybki = 1.5 } },
	{ id = "wsciek", nazwa = "MONSTER PAWS", opis = "All cats hit 60% harder", ikona = "i_pazury", rz = 2, x = { dmg = 1.6 } },
	{ id = "mega", nazwa = "COPYCAT", opis = "MEGA needs only 2 cats", ikona = "i_mega", rz = 3, maks = 1, x = { mega = 2 } },
	{ id = "krolowie", nazwa = "KING OF THE HOUSE", opis = "Double damage and double health", ikona = "i_puchar", rz = 3, x = { dmg = 2, hp = 2 } },
	{ id = "tlumy", nazwa = "CAT FLOOD", opis = "10 more cats and 50% more energy", ikona = "i_koty", rz = 3, maks = 2, x = { limit = 10, regen = 1.5 } },
} :: { Moc }
-- te same kolory i ramy kart co rzadkości kotów, żeby gracz nie uczył się drugiego systemu
D.MOC_RZ = { { nazwa = "UNCOMMON", kolor = "#7BE07A", ciemny = "#2E9E4B", ramka = "k_uncommon" }, { nazwa = "EPIC", kolor = "#C77BFF", ciemny = "#7A35D8", ramka = "k_epic" }, { nazwa = "LEGENDARY", kolor = "#FFC23D", ciemny = "#F07A1D", ramka = "k_legendary" } }
function D.pietro(etap: number): number? return if etap >= 1000 then etap % 1000 else nil end
-- pierwsze piętro snu dla gracza z takim rekordem: chwila rozgrzewki, a potem robi się ciasno
function D.pietroStart(rekord: number): number
	local p = floor((rekord - 0.5 - D.SEN.a) / D.SEN.x) - D.SEN.zapas
	return max(1, floor((p - 1) / 5) * 5 + 1)
end
-- imię bossa to nazwa bazy, na której stoi
function D.imieBossa(typ: string): string
	for _, o in D.etapy do if o.boss == typ then return string.upper(o.nazwa) end end
	return string.upper(D.budynki[typ].nazwa)
end
local sny: { [number]: Etap } = {}
-- układ każdej bazy, zwykłej i ze snu
function D.opis(etap: number): Etap
	if etap < 1000 then return D.etapy[(etap - 1) % #D.etapy + 1] end
	if sny[etap] then return sny[etap] end
	local z = etap * 48271 % 2147483647
	local function los() z = z * 16807 % 2147483647; return z / 2147483647 end
	for _ = 1, 5 do los() end
	local function jeden(l) return l[floor(los() * #l) + 1] end
	local pietro = etap % 1000
	local s = D.SWIATY[D.swiat(etap)]
	-- sprzęty, potwory, bossowie i mali bossowie świata, w którym śni się to piętro
	local wieze, potwory, bossy, mini, byl = {}, {}, {}, {}, {}
	for i = s.od, min(s.od + 9, #D.etapy) do
		local e: any = D.etapy[i]
		for _, rzad in e.rzedy do
			for _, typ in rzad do
				if typ ~= e.boss and not byl[typ] then byl[typ] = true; table.insert(wieze, typ) end
			end
		end
		for _, w in e.potwory do if not byl[w.co] then byl[w.co] = true; table.insert(potwory, w.co) end end
		if e.boss then table.insert(bossy, e.boss) end
		if e.mini then table.insert(mini, e.mini) end
	end
	local function rzad(ile) local r = {}; for i = 1, ile do r[i] = jeden(wieze) end; return r end
	local o: any = { nazwa = "Floor " .. pietro, bezKlatki = true, potwory = { { co = jeden(potwory), ile = 3 + min(3, pietro // 10), odstep = 9 } }, czas = D.SEN.czas }
	if pietro % D.SEN.bossCo == 0 then
		local boss = jeden(bossy)
		o.boss, o.nazwa, o.czas = boss, "Boss floor " .. pietro, D.SEN.czasBossa
		-- dwaj bracia stoją w rzędzie, a wielki boss tam, gdzie zawsze, więc sen zaczyna się bliżej niego
		if D.jak(boss) == "krol" then o.rzedy, o.p = { rzad(2), { boss } }, { 112 } else o.rzedy, o.p = { rzad(2), { boss, boss } }, { 66, 112 } end
	elseif pietro % D.SEN.bossCo == 3 and #mini > 0 then
		o.rzedy, o.p, o.mini, o.pMini = { rzad(2 + floor(los() * 2)) }, { 66 }, jeden(mini), 112
	else
		o.rzedy, o.p = { rzad(2 + floor(los() * 2)), rzad(1 + floor(los() * 3)) }, { 66, 112 }
	end
	sny[etap] = o
	return o
end

------------------------------------------------------------------ ulepszenia za rybki
export type Ulepszenie = { id: string, nazwa: string, opis: string, cena: number, wzrost: number, max: number }
D.ulepszenia = {
	{ id = "sila", nazwa = "CAT POWER", opis = "All your cats get stronger", cena = 30, wzrost = 1.27, max = 100 },
	{ id = "armia", nazwa = "ARMY SIZE", opis = "One more cat on the field", cena = 80, wzrost = 1.62, max = 24 },
	{ id = "pazury", nazwa = "YOUR CLAWS", opis = "Your own cat hits harder", cena = 25, wzrost = 1.27, max = 100 },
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
	{ "mala_doniczka_o", "zoladz_o", "plasterek_o", "nasiona_o", "szyszka_o", "lopatka_o", "marchewka_o", "biedronka_o" },
	{ "kapsulka_w", "rybka_w", "plaster_w", "rolka_w", "myszka_w", "lizak_w", "puszeczka_w", "syropek_w" },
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
	{ id = "mega", tekst = "MAKE %d MEGA CATS", ile = { 4, 12, 25 }, ikona = "i_mega" },
	{ id = "perfekt", tekst = "HIT %d WEAK SPOTS", ile = { 8, 25, 50 }, ikona = "r_kryt" },
	{ id = "ulepsz", tekst = "BUY %d UPGRADES", ile = { 5, 10, 16 }, ikona = "i_wyzej" },
	{ id = "graty", tekst = "KNOCK OVER %d THINGS", ile = { 30, 70, 130 }, ikona = "i_lapa" },
} :: { Misja }
D.NAGRODY_MISJI = { { co = "skrzynka", ile = 1 }, { co = "rybki", ile = 4 }, { co = "skrzynka", ile = 2 } } -- rybki: tyle wygranych
D.RUNDY_MISJI = { ile = 4, premia = 3 } -- cztery rundy dziennie; za każdą pełną trójkę dodatkowe pudła
D.NOWA_PARA = 1 -- odkryta para przyjaciół: tyle wygranych w rybkach
D.KOMPLET = { rybki = 0.1, sila = 0.05 } -- wszystkie koty z jednego pudła w jednej odmianie: premia na zawsze
D.prezenty = { { min = 1, co = "rybki", x = 2 }, { min = 4, co = "skrzynka", x = 1 }, { min = 8, co = "rybki", x = 5 }, { min = 13, co = "szczescie", x = 10 }, { min = 20, co = "skrzynka", x = 2 }, { min = 30, co = "rybki", x = 12 } }
D.kody = { MEOW = { rybki = 500 }, ROOMBA = { szczescie = 10 }, KING = { skrzynka = 1 } } :: { [string]: { [string]: number } }

------------------------------------------------------------------ sklep za Robuxy: numery wpisuje narzedzia/produkty.py; „dop” to dopisek obok ceny, policzony z cen
D.karnety = {
	{ id = "rybki2", nazwa = "2x FISH", cena = 199, nr = 2134216877, opis = "Twice the fish, forever" },
	{ id = "vip", nazwa = "VIP CAT", cena = 399, nr = 2134117051, opis = "Crown, +25% fish, +25% luck, VIP box every day" },
	{ id = "luck2", nazwa = "2x LUCK", cena = 299, nr = 2133989192, opis = "Twice the odds for rare cats, forever" },
	{ id = "auto", nazwa = "AUTO OPEN", cena = 149, nr = 2133657770, opis = "Boxes open by themselves" },
	{ id = "wiecej", nazwa = "BIGGER ARMY", cena = 249, nr = 2134177219, opis = "+6 cats on the field" },
}
D.produkty = {
	{ id = "zestaw", nazwa = "STARTER PACK", cena = 99, nr = 3753525211, opis = "One time only! A new cat, your best boxes and a pile of fish." },
	{ id = "pudla3", nazwa = "3 LUCKY BOXES", cena = 79, nr = 3753525220, opis = "Your best box with 5x luck" },
	{ id = "pudla10", nazwa = "10 LUCKY BOXES", cena = 199, nr = 3753525229, opis = "Your best box with 5x luck", dop = "SAVE 24%" },
	{ id = "rybkiM", nazwa = "BIG FISH BAG", cena = 49, nr = 3753525238, opis = "Fish from 25 wins" },
	{ id = "rybkiD", nazwa = "FISH TRUCK", cena = 149, nr = 3753525246, opis = "Fish from 120 wins", dop = "SAVE 36%" },
	{ id = "serwer", nazwa = "SERVER LUCK", cena = 129, nr = 3753525258, opis = "2x luck for everyone here, 15 minutes" },
	-- kot dnia: produkt w Roblox ma stałą cenę, więc każda rzadkość to osobny numer
	{ id = "kot_rare", nazwa = "CAT OF THE DAY", cena = 99, nr = 3753525268, opis = "A golden cat. No luck needed" },
	{ id = "kot_epic", nazwa = "CAT OF THE DAY", cena = 179, nr = 3753525277, opis = "A golden cat. No luck needed" },
	{ id = "kot_legendary", nazwa = "CAT OF THE DAY", cena = 299, nr = 3753525290, opis = "A golden cat. No luck needed" },
	{ id = "kot_mythic", nazwa = "CAT OF THE DAY", cena = 499, nr = 3753525300, opis = "A golden cat. No luck needed" },
}
-- kot dnia: pewny kot bez losowania, zawsze w złotej odmianie, do północy (UTC); produkt według rzadkości
D.KOT_DNIA = { odmiana = 2, produkt = { rare = "kot_rare", epic = "kot_epic", legendary = "kot_legendary", mythic = "kot_mythic" } :: { [string]: string } }

return D
