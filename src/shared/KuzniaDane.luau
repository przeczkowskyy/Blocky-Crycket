--!strict
-- Kuźnia i enchanter (D-214, zatwierdzona przez Karola 1.12.2026 na propozycję Pawła): dane wspólne okien.
-- LICZBY POCHODZĄ Z swiat/kuznia/ustawienia.json (wersjaDanych 1, agent Karola) — składniki przypisane do potworów,
-- stałe szanse rzadkości (D-283, Karol 15.12: bez szczęścia ze składników), zaklęcia. To ręczna kopia na czas atrapy
-- i pierwszego rysowania okna; prawdziwe szanse i podgląd przedmiotu podaje serwer kuźni (KuzniaSerwer).

local Dane = {}

export type Rzadkosc = { id: string, nazwa: string, kolor: Color3 }

-- D-194: rzadkość losuje się dla EGZEMPLARZA (ten sam przedmiot może wypaść jako Common albo Legendary).
Dane.Rzadkosci = {
	{ id = "Common", nazwa = "COMMON", kolor = Color3.fromRGB(196, 202, 212) },
	{ id = "Rare", nazwa = "RARE", kolor = Color3.fromRGB(84, 164, 255) },
	{ id = "Epic", nazwa = "EPIC", kolor = Color3.fromRGB(194, 104, 255) },
	{ id = "Legendary", nazwa = "LEGENDARY", kolor = Color3.fromRGB(255, 178, 44) },
} :: { Rzadkosc }
-- D-283, Karol 15.12: Unique ma stałą, małą szansę w kuźni (okno pokazuje procent, przedmiot jako „???”). Poza listą
-- Rzadkosci (enchanter i inne okna rysują z niej swoje pigułki), ale znane po id — egzemplarz Unique nie udaje Common.
Dane.Unique = { id = "Unique", nazwa = "UNIQUE", kolor = Color3.fromHex("E24896") } :: Rzadkosc
Dane.RzadkoscPoId = {} :: { [string]: Rzadkosc }
Dane.StopienRzadkosci = {} :: { [string]: number }
for i, r in ipairs(Dane.Rzadkosci) do
	Dane.RzadkoscPoId[r.id] = r
	Dane.StopienRzadkosci[r.id] = i
end
Dane.RzadkoscPoId.Unique = Dane.Unique
Dane.StopienRzadkosci.Unique = #Dane.Rzadkosci + 1
-- wszystkie rzadkości kuźni (bęben i szanse okna kuźni): cztery z listy + Unique
Dane.RzadkosciKuzni = table.clone(Dane.Rzadkosci)
table.insert(Dane.RzadkosciKuzni, Dane.Unique)

-- granice: najmniej 4, najwyżej 16 składników na jedno wykucie; cztery sloty, w każdym stos jednego składnika
-- do 16 sztuk (Paweł 1.12: „można dać 16 itemów jednego rodzaju, ale ogólnie na forge maks 16”) — było 4 na slot
Dane.MIN, Dane.MAX, Dane.SLOTY, Dane.NA_SLOT = 4, 16, 4, 16

-- krainy: przedmiot należy do krainy przez swój stopień w katalogu (IndeksPrzedmioty.stopien)
Dane.Krainy = {
	{ id = "las", nazwa = "FOREST", kolor = Color3.fromRGB(96, 200, 96) },
	{ id = "bagno", nazwa = "SWAMP", kolor = Color3.fromRGB(150, 120, 220) },
	{ id = "dzungla", nazwa = "JUNGLE", kolor = Color3.fromRGB(255, 160, 70) },
	-- Karol 17.12 (zadanie: kuźnia Pustyni — D-299): czwarta kraina, przedmioty Lv 31–40
	{ id = "pustynia", nazwa = "DESERT", kolor = Color3.fromRGB(240, 196, 92) },
	{ id = "gory", nazwa = "PEAKS", kolor = Color3.fromRGB(110, 190, 255) }, -- 23.12.2026: Góry otwarte (Paweł)
}
Dane.KrainaPoId = {} :: { [string]: any }
Dane.NrKrainy = {} :: { [string]: number }
for i, k in ipairs(Dane.Krainy) do
	Dane.KrainaPoId[k.id] = k
	Dane.NrKrainy[k.id] = i
end

-- składnik = łup jednego gatunku potwora. D-283, Karol 15.12: składniki NIE dają szczęścia — pozycja składnika w krainie
-- (kolejność na liście w swojej krainie: zwykłe potwory po strefach, rzadki, Strażnik = 1…5) wskazuje przedmiot w puli
-- krainy; liczy serwer (swiat/kuznia, L.podglad), okno tylko pokazuje.
-- Karol 16.12, noc: nazwy po angielsku (gra jest po angielsku; EQ, karta wyniku walki i okno kuźni pokazują je graczowi) —
-- te same co nazwa_en w swiat/kuznia/ustawienia.json; polskie zostają tylko tam.
Dane.KolorRangi = { zwykly = Color3.fromRGB(150, 156, 170), rzadki = Color3.fromRGB(84, 164, 255), straznik = Color3.fromRGB(255, 178, 44) }
Dane.Skladniki = {
	{ id = "kula_slime", nazwa = "Slime Goo", kraina = "las", ranga = "zwykly", ikona = "KuzniaSklKulaSlime" },
	{ id = "grzybek_muchomornika", nazwa = "Shroomling Cap", kraina = "las", ranga = "zwykly", ikona = "KuzniaSklGrzybek" },
	{ id = "kiel_wilka", nazwa = "Thorn Wolf Fang", kraina = "las", ranga = "zwykly", ikona = "KuzniaSklKielWilka" },
	{ id = "mech_trolla", nazwa = "Troll Moss", kraina = "las", ranga = "rzadki", ikona = "KuzniaSklMechTrolla" },
	{ id = "serce_gaju", nazwa = "Grove Heart", kraina = "las", ranga = "straznik", ikona = "KuzniaSklSerceGaju" },
	{ id = "pecherz_rechotka", nazwa = "Croaker Bladder", kraina = "bagno", ranga = "zwykly", ikona = "KuzniaSklPecherz" },
	{ id = "zarodnik_bulgotnika", nazwa = "Bubbler Spore", kraina = "bagno", ranga = "zwykly", ikona = "KuzniaSklZarodnik" },
	{ id = "kora_klodoklapa", nazwa = "Log Snapper Bark", kraina = "bagno", ranga = "zwykly", ikona = "KuzniaSklKora" },
	{ id = "komin_ropuchy", nazwa = "Hut Toad Chimney", kraina = "bagno", ranga = "rzadki", ikona = "KuzniaSklKomin" },
	{ id = "perla_topieli", nazwa = "Mire Pearl", kraina = "bagno", ranga = "straznik", ikona = "KuzniaSklPerla" },
	{ id = "lisc_zwijogona", nazwa = "Curltail Leaf", kraina = "dzungla", ranga = "zwykly", ikona = "KuzniaSklLisc" },
	{ id = "pylek_gebokwiatu", nazwa = "Chomp Flower Pollen", kraina = "dzungla", ranga = "zwykly", ikona = "KuzniaSklPylek" },
	{ id = "lupina_kokosa", nazwa = "Coconut Shell", kraina = "dzungla", ranga = "zwykly", ikona = "KuzniaSklLupina" },
	{ id = "plyta_pancernika", nazwa = "Armadillo Plate", kraina = "dzungla", ranga = "rzadki", ikona = "KuzniaSklPlyta" },
	{ id = "luska_weza", nazwa = "Serpent Scale", kraina = "dzungla", ranga = "straznik", ikona = "KuzniaSklLuskaWeza" },
	-- Karol 17.12 (zadanie: kuźnia Pustyni): składniki Pustyni (swiat/kuznia/ustawienia.json, nazwa_en); Karol 18.12
	-- (zadanie: ikony składników Pustyni): ilustracje jak wyżej zamiast wycinków potworów (assets/manifest.json)
	{ id = "skorupka_skarabeusza", nazwa = "Scarab Shell", kraina = "pustynia", ranga = "zwykly", ikona = "KuzniaSklSkorupka" },
	{ id = "sol_wiru", nazwa = "Whirl Salt", kraina = "pustynia", ranga = "zwykly", ikona = "KuzniaSklSol" },
	{ id = "kolec_kwiatogona", nazwa = "Cactus Stinger", kraina = "pustynia", ranga = "zwykly", ikona = "KuzniaSklKolec" },
	{ id = "was_sfinksa", nazwa = "Sphinx Whisker", kraina = "pustynia", ranga = "rzadki", ikona = "KuzniaSklWas" },
	{ id = "piasek_klepsydry", nazwa = "Hourglass Sand", kraina = "pustynia", ranga = "straznik", ikona = "KuzniaSklPiasekKlepsydry" },
	-- Góry (23.12.2026; ikony: swiat/kuznia/ikony_skladnikow_gor.json, wgrane 22.12)
	{ id = "pekniety_dzwonek", nazwa = "Cracked Bell", kraina = "gory", ranga = "zwykly", ikona = "KuzniaSklDzwonek" },
	{ id = "krysztalowy_zab", nazwa = "Crystal Tooth", kraina = "gory", ranga = "zwykly", ikona = "KuzniaSklZabKrysztal" },
	{ id = "oszronione_pioro", nazwa = "Frosted Feather", kraina = "gory", ranga = "zwykly", ikona = "KuzniaSklPioroSzron" },
	{ id = "kosmyk_yeti", nazwa = "Yeti Tuft", kraina = "gory", ranga = "rzadki", ikona = "KuzniaSklKosmykYeti" },
	{ id = "odlamek_dzwonu", nazwa = "Bell Shard", kraina = "gory", ranga = "straznik", ikona = "KuzniaSklOdlamekDzwonu" },
}
Dane.SkladnikPoId = {} :: { [string]: any }
local pozycjaWKrainie: { [string]: number } = {}
for _, s in ipairs(Dane.Skladniki) do
	pozycjaWKrainie[s.kraina] = (pozycjaWKrainie[s.kraina] or 0) + 1;
	(s :: any).pozycja = pozycjaWKrainie[s.kraina]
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

-- D-283, Karol 15.12: szanse rzadkości STAŁE (ułamki; ta sama tabela przy każdym wykuciu, podnosi je tylko drzewko
-- gracza). Prawdziwe liczby przychodzą z serwera (odpowiedź „stan” / „szanse”) — ta kopia z swiat/kuznia/ustawienia.json
-- (szanse.stale, liczby robocze) służy atrapie i pierwszemu rysowaniu okna, zanim serwer odpowie.
-- Karol 20.12 (zadanie: D-309 litość Legendary): Legendary 2,5% → 2% (różnica do Common). Ukrytej litości okno nie
-- pokazuje — liczy ją tylko serwer przy rzucie; tu zawsze szanse bazowe.
Dane.SZANSE_STALE = { Common = 0.64, Rare = 0.25, Epic = 0.085, Legendary = 0.02, Unique = 0.005 }
function Dane.szanseStale(): { [string]: number }
	return table.clone(Dane.SZANSE_STALE)
end

-- liczba sztuk wsadu { [idSkładnika] = ile }
function Dane.sztukWsadu(wsad: { [string]: number }): number
	local sztuk = 0
	for id, ile in pairs(wsad) do
		if Dane.SkladnikPoId[id] and ile > 0 then
			sztuk += ile
		end
	end
	return sztuk
end

-- najlepszy składnik wsadu (dalsza kraina, potem dalsza pozycja) — jak L.najlepszySkladnik na serwerze
function Dane.najlepszySkladnik(wsad: { [string]: number }): any
	local best = nil
	for _, s in ipairs(Dane.Skladniki) do
		local n = wsad[s.id]
		if n and n > 0 and (best == nil or Dane.NrKrainy[s.kraina] > Dane.NrKrainy[best.kraina]
			or (s.kraina == best.kraina and s.pozycja > best.pozycja)) then
			best = s
		end
	end
	return best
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
