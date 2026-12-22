--!strict
-- Dane drzewka umiejętności (ReplicatedStorage.Shared.SkillTreeData) — wspólne dla serwera i klienta.
-- Projekt: B&C/UI/Okno drzewka umiejętności.md, zasady: B&C/Gra/Drzewko umiejętności postaci.md
-- (D-055, D-056, D-057: węzły za Diamenty; D-204: układ heksagonalny, Paweł 30.11.2026). LICZBY SĄ ROBOCZE.
--
-- Mapa: plaster miodu z heksów „płaskim bokiem do góry”. Węzeł ma współrzędne osiowe (q, r); sąsiedzi:
-- (0,-1) góra, (1,-1) prawo-góra, (1,0) prawo-dół, (0,1) dół, (-1,1) lewo-dół, (-1,0) lewo-góra.
-- Środek zakładki = węzeł startowy (0, 0). Węzeł odblokowuje się, gdy jego `parent` ma poziom >= 1.
-- x, y = środek heksa w jednostkach promienia heksa (klient mnoży przez piksele).
-- Stan gracza: atrybut "SkillTree" (JSON {id = poziom}); premie: atrybuty "ST_<stat>" (suma), liczy je serwer.
-- `soon = true`: węzeł widać, ale nie da się go kupić — jego działanie czeka na inny system (lista w notatce UI).
-- `hidden = true` (lista HIDDEN): węzeł zostaje w danych (id, zapis), ale okno go nie rysuje i nie da się go kupić
-- (D-276 C, Paweł 14.12: LUCKY EGGS, AUTO HATCH, PET SLOT, BIGGER PEN schowane z zakładki PETS).

local SkillTreeData = {}

export type Node = {
	id: string,
	tab: string,
	branch: string?,
	parent: string?,
	q: number,
	r: number,
	x: number,
	y: number,
	depth: number,
	icon: string,
	name: string,
	stat: string?,
	per: number,
	max: number,
	label: string?,
	desc: string?,
	soon: boolean?,
	hidden: boolean?, -- schowany z okna (HIDDEN), dane zostają
	engine: string?, -- id umiejętności albo pasywki w silniku walki (gałąź Skills)
	klasa: string?, -- "Warrior" | "Scout" | "Mage" (atrybut Class); nil = węzeł każdej klasy
}

-- węzeł: { id, q, r, rodzic ("" = węzeł startowy), ikona, NAZWA, statystyka (atrybut ST_<stat>), ile za poziom,
--          maks. poziom, [opis], [soon] }
local TABS = {
	{
		id = "Player",
		root = { icon = "HexHero", name = "HERO" },
		branches = {
			{
				id = "Stats",
				nodes = {
					-- D-320 (Karol 22.12.2026: „bloki statystyk w drzewku dają to samo”): każdy heks robi w walce co innego.
					-- Id (klucze zapisu graczy), miejsca i ceny po staremu — kto miał STRENGTH I 3/5, ma BIG PAWS 3/5.
					-- Trzy heksy są inne u każdej klasy (CLASS_NODES niżej; tu wersja Wojownika i gracza bez klasy).
					-- Przeliczenie na modyfikatory silnika walki: FIGHT niżej.
					{ "Str1", -1, 0, "", "HexBigPaws", "BIG PAWS", "BasicHits", 3, 5, "Basic hit damage" },
					{ "Con1", -1, 1, "", "HexCon", "BIG HEART", "MaxHp", 2, 5, "Max HP" },
					{ "Int1", -1, -1, "Str1", "HexIronGuard", "IRON GUARD", "BlockChance", 1.2, 5, "Block chance" },
					{ "Dex1", -2, 0, "Str1", "HexDex", "QUICK FEET", "Dodge", 1, 5, "Dodge chance" },
					{ "Arm1", -2, 1, "Con1", "HexThickFur", "THICK FUR", "ArmorBonus", 5, 5, "Armor" },
					{ "Luck1", -2, 2, "Con1", "HexLuck", "LUCKY CLAW", "CritChance", 1.5, 5, "Crit chance" },
					{ "Str2", -3, 1, "Dex1", "HexArmorBreak", "ARMOR BREAK", "EnemyArmor", 3, 5, "Enemy Armor" },
					{ "Con2", -3, 2, "Arm1", "HexNineLives", "NINE LIVES", "NineLives", 2, 5,
						"Once per fight, below 35% HP: heals" },
					{ "All", -4, 2, "Str2", "HexAllStats", "ALL STATS", "AllStats", 1, 5 },
				},
			},
			{
				id = "Income",
				nodes = {
					-- D-276 B (Paweł 14.12): Rybki zamiast Złota (D-146), XP zamiast EXP; id (klucze zapisu graczy) bez zmian
					{ "Gold1", 1, -1, "", "HexFish", "FISH LOOT I", "Gold", 3, 5 },
					{ "Exp1", 1, 0, "", "HexExp", "XP I", "Exp", 3, 5 },
					{ "Loot", 2, -1, "Gold1", "KitRybka", "BIG CATCH", "Loot", 2, 5, "Fish and XP from fights" },
					{ "Gold2", 2, -2, "Gold1", "HexFish", "FISH LOOT II", "Gold", 4, 5 },
					{ "Exp2", 2, 0, "Exp1", "HexExp", "XP II", "Exp", 4, 5 },
					-- D-276 D (Paweł 14.12): szansa na dodatkowy składnik albo przedmiot po wygranej walce; serwer drzewka
					-- publikuje sumę jako atrybut gracza DrzewkoZnalezisko (%), łup losuje kuźnia
					{ "Find", 3, -1, "Loot", "HexTreasure", "LUCKY FIND", "Find", 2, 5,
						"Chance for a bonus ingredient after a won fight" },
					-- D-323 (Paweł 22.12.2026: „zeby bylo cos nowego w drzewku do szczescia”): szansa na Legendary przy wykuciu,
					-- w punktach procentowych (2% → 4% na 5/5); serwer drzewka pisze atrybut gracza DrzewkoKuzni_legendary,
					-- kuźnia dolicza go do szans, a okno kuźni pokazuje wynik
					{ "Forge", 3, -2, "Gold2", "NodeFortTrainAnvil", "LUCKY FORGE", "ForgeLuck", 0.4, 5, "Legendary chance when you forge" },
					-- D-291, agent Karola 16.12: węzeł AUTO FIGHT (D-287) usunięty — auto-walka tylko z przepustką AUTO PASS
					-- za Robuxy (SklepRobuxDane, src/server/AutoWalka). Na jego miejscu tempo walki ×2 → ×3 → ×4: serwer
					-- drzewka publikuje ST_BattleSpeed (0–3), przełącznik tempa w walce pokazuje tempa do 1 + ST_BattleSpeed,
					-- a serwer potworów liczy pokaz walki dla najszybszego odblokowanego tempa.
					-- Karol 16.12 (D-292): „Przyspieszanie walk jest bardzo OP” — ×2 po Strażniku Bagna, ×3 po Strażniku
					-- Dżungli, ×4 od poziomu 40; ceny 60 / 120 / 200 (REQUIRES i PRICE niżej).
					{ "Speed2", 0, -1, "", "HexSpeed2", "BATTLE SPEED x2", "BattleSpeed", 1, 1,
						"Watch fights at 2x speed" },
					{ "Speed3", 0, -2, "Speed2", "HexSpeed3", "BATTLE SPEED x3", "BattleSpeed", 1, 1,
						"Watch fights at 3x speed" },
					{ "Speed4", 0, -3, "Speed3", "HexSpeed4", "BATTLE SPEED x4", "BattleSpeed", 1, 1,
						"Watch fights at 4x speed" },
				},
			},
			{
				-- Paweł 5.12: gałąź umiejętności zależy od klasy gracza (atrybut Class). Węzły bez klasy (sloty) są
				-- wspólne; węzeł z klasą widzi i kupuje tylko ta klasa — klasy dzielą heksy (każda ma swoją warstwę).
				-- Pole 11: id w silniku walki (src/server/Walka/Dane.luau: umiejetnosci / pasywne), pole 12: klasa.
				-- Pasywki (max 1) wkłada się do slotu jak umiejętność; silnik przyjmuje w slotach dowolną mieszankę.
				-- D-276 A (Paweł 14.12): umiejętność z max 5 — poziom 1 = siła z silnika, każdy poziom wyżej +`per`% (10)
				-- siły (poziom 5 = +40%); SHIELD BLOCK i WAR CRY tak samo mnożą wszystkie swoje modyfikatory (BAZA_SKILLI).
				id = "Skills", -- nazwa gałęzi czytana przez SkillSloty.server (umiejętności gracza)
				nodes = {
					{ "Slot1", 0, 1, "", "HexSkillSlot", "SKILL SLOT I", "SkillSlots", 1, 1, "Unlocks a combat skill slot" },
					{ "Slot2", 0, 3, "Slash", "HexSkillSlot", "SKILL SLOT II", "SkillSlots", 1, 1, "Unlocks a combat skill slot" },
					{ "Slot3", 0, 4, "Slot2", "HexSkillSlot", "SKILL SLOT III", "SkillSlots", 1, 1, "Unlocks a combat skill slot" },
					-- Wojownik
					{ "Slash", 0, 2, "Slot1", "HexPowerSlash", "POWER SLASH", "PowerSlash", 10, 5, "Power Slash damage", false, "ciecie", "Warrior" },
					{ "Block", 1, 1, "Slot1", "HexShieldBlock", "SHIELD BLOCK", "ShieldBlock", 10, 5, "Shield Block", false, "mur_tarczy", "Warrior" },
					{ "Crush", -1, 2, "Slot1", "HexCrushingBlow", "CRUSHING BLOW", "CrushingBlow", 10, 5, "Crushing Blow damage", false, "miazdzacy_cios", "Warrior" },
					{ "Stone", 1, 2, "Block", "HexStoneSkin", "STONE SKIN", "StoneSkin", 10, 5, "Stone Skin shield strength", false, "kamienna_skora", "Warrior" },
					{ "Cry", -1, 3, "Crush", "HexWarCry", "WAR CRY", "WarCry", 10, 5, "War Cry", false, "furia", "Warrior" },
					{ "Colossus", 2, 1, "Block", "HexColossus", "COLOSSUS", "P_kolos", 1, 1, "Passive: more life and damage all fight", false, "kolos", "Warrior" },
					{ "Render", -2, 3, "Cry", "HexRender", "ARMOR RENDER", "P_rozdzieracz", 1, 1, "Passive: strips 12% enemy Armor at start", false, "rozdzieracz", "Warrior" },
					{ "Rhythm", 1, 3, "Stone", "HexBattleRhythm", "BATTLE RHYTHM", "P_bitewny_rytm", 1, 1, "Passive: faster mana", false, "bitewny_rytm", "Warrior" },
					-- Zwiadowca
					{ "Dive", 0, 2, "Slot1", "HexDiveStrike", "DIVE STRIKE", "DiveStrike", 10, 5, "Dive Strike damage", false, "uderzenie_z_gory", "Scout" },
					{ "Agility", 1, 1, "Slot1", "HexAgility", "AGILITY", "P_zwinnosc", 1, 1, "Passive: more dodge", false, "zwinnosc", "Scout" },
					{ "Poison", -1, 2, "Slot1", "HexPoisonArrow", "POISON ARROW", "PoisonArrow", 10, 5, "Poison Arrow damage", false, "zatruta_strzala", "Scout" },
					{ "Focus", 1, 2, "Agility", "HexFocus", "FOCUS", "Focus", 10, 5, "Focus strength", false, "skupienie", "Scout" },
					{ "Eye", -1, 3, "Poison", "HexHuntersEye", "HUNTER'S EYE", "P_oko_lowcy", 1, 1, "Passive: more and stronger crits", false, "oko_lowcy", "Scout" },
					{ "Rush", 2, 1, "Agility", "HexAdrenaline", "ADRENALINE", "P_przyplyw_adrenaliny", 1, 1, "Passive: faster mana", false, "przyplyw_adrenaliny", "Scout" },
					{ "Flurry", -2, 3, "Eye", "HexFlurry", "FLURRY", "P_seria", 1, 1, "Passive: stronger basic hits", false, "seria", "Scout" },
					-- Mag
					{ "Fireball", 0, 2, "Slot1", "HexFireball", "FIREBALL", "Fireball", 10, 5, "Fireball damage", false, "kula_ognia", "Mage" },
					{ "Flow", 1, 1, "Slot1", "HexManaFlow", "MANA FLOW", "P_przeplyw_many", 1, 1, "Passive: faster mana", false, "przeplyw_many", "Mage" },
					{ "Ice", -1, 2, "Slot1", "HexIceBolt", "ICE BOLT", "IceBolt", 10, 5, "Ice Bolt damage", false, "lodowy_pocisk", "Mage" },
					{ "Barrier", 1, 2, "Flow", "HexBarrier", "BARRIER", "Barrier", 10, 5, "Barrier strength", false, "bariera", "Mage" },
					{ "Venom", -1, 3, "Ice", "HexPoisonStacks", "TOXIC STACKS", "P_kumulowanie_trucizny", 1, 1, "Passive: basic hits can poison, poison is stronger", false, "kumulowanie_trucizny", "Mage" },
					{ "Focused", 2, 1, "Flow", "HexFocusedMagic", "FOCUSED MAGIC", "P_skupiona_magia", 1, 1, "Passive: stronger and cheaper skills", false, "skupiona_magia", "Mage" },
					{ "Missile", -2, 3, "Venom", "HexMagicMissile", "MAGIC MISSILE", "P_magiczny_pocisk", 1, 1, "Passive: stronger basic attacks", false, "magiczny_pocisk", "Mage" },
				},
			},
		},
	},
	{
		-- Pety bez walk (D-203, D-204): jajka, magazyn, zagroda. Stare węzły ataku / życia / obrony petów usunięte.
		id = "Pets",
		root = { icon = "HexPets", name = "PETS" },
		branches = {
			{
				id = "Eggs",
				nodes = {
					{ "Fast", 1, -1, "", "HexEggFast", "FAST HATCH", "EggSpeed", 1, 3, "-1 click to crack an egg" },
					{ "Double", 1, 0, "", "HexEggDouble", "DOUBLE HATCH", "EggMulti", 1, 1, "Open 2 eggs with one buy" },
					-- Karol 18.12 (zgłoszenie z testu: „Triple Hatch broken, dodałbym to w optymalizacji do późniejszych etapów”):
					-- węzeł „soon” — widać, nie da się kupić, a kupiony wcześniej nie dodaje trzeciego jajka (ST_EggMulti bez soon)
					{ "Triple", 2, 0, "Double", "HexEggTriple", "TRIPLE HATCH", "EggMulti", 1, 1, "Open 3 eggs with one buy", true },
					-- LUCKY EGGS i AUTO HATCH, PET SLOT i BIGGER PEN: schowane z okna (D-276 C) — dane zostają (HIDDEN niżej)
					{ "Lucky", 2, -1, "Fast", "HexEggLucky", "LUCKY EGGS", "EggLuck", 2, 5, "Better egg odds", true },
					{ "Auto", 2, -2, "Fast", "HexEggAuto", "AUTO HATCH", "EggAuto", 1, 1, "Keeps opening eggs for you", true },
				},
			},
			{
				id = "Capacity",
				nodes = {
					{ "Bag1", -1, 0, "", "HexPetBag", "PET BAG I", "PetStorage", 10, 5, "+10 pet storage" },
					{ "Slot", -1, 1, "", "HexPetSlot", "PET SLOT", "PetSlots", 1, 2, "+1 pet equipped at once", true },
					{ "Bag2", -2, 0, "Bag1", "HexPetCrates", "PET BAG II", "PetStorage", 20, 5, "+20 pet storage" },
					{ "House", -2, 1, "Slot", "HexPetPen", "BIGGER PEN", "PenSlots", 1, 2, "+1 pet working in the Pet Pen", true },
				},
			},
			{
				id = "Income",
				nodes = {
					-- D-276 C (Paweł 14.12): działają w pakiecie petów (swiat/pety_proba, SerwerPetow): FISH FEAST = % więcej
					-- Rybek na sekundę z zagrody (atrybut ST_FishIncome), EGG DEAL = % taniej każde jajko (ST_EggDiscount)
					{ "Fish1", 0, 1, "", "HexFish", "FISH FEAST", "FishIncome", 5, 5, "Fish per second from the Pet Pen" },
					{ "Cheap", 0, 2, "Fish1", "HexEggDeal", "EGG DEAL", "EggDiscount", 2, 5, "Egg price" },
					-- D-286, agent Karola 16.12 (Karol, pytanie 207 a; plik Pawła w porozumieniu): SLEEPY PEN — dochód
					-- zagrody poza grą (połowa stawki) liczy się dłużej: baza 4 h, +2 h na poziom (ST_PenNap), najwyżej 10 h
					{ "Nap", 1, 1, "Fish1", "HexPetPen", "SLEEPY PEN", "PenNap", 2, 3,
						"+2 h of Pet Pen fish while you are away (base 4 h, max 10 h)" },
				},
			},
		},
	},
}

-- węzły schowane z okna (D-276 C): dane i id zostają (zapis graczy), klient ich nie rysuje, serwer nie sprzedaje
local HIDDEN = { Pets_Lucky = true, Pets_Auto = true, Pets_Slot = true, Pets_House = true }

-- czytelne nazwy statystyk do opisu „+3% Fish from fights” (D-146: Rybki zamiast Złota; XP zamiast EXP — D-276 B)
local LABELS = {
	AllStats = "all stats", Gold = "Fish from fights", Exp = "XP from fights",
}

-- ALL STATS: punkty max(liczba rang × STAT_SCALE, baza × %) — D-267, SkillTree.server
-- Karol 20.12 (zadanie: drzewko per klasa): skala statystyk silnika (src/server/Walka/Dane.luau, stale.skala_statystyk;
-- serwer drzewka ostrzega, gdy się różnią) — minimum „liczba rang” z D-267 to rangi × skala, więc opis mówi „at least +10”
SkillTreeData.STAT_SCALE = 10

-- D-320 (Karol 22.12.2026): heksy gałęzi Stats inne u klasy niż u Wojownika — nazwa, ikona, statystyka, ile za poziom
-- i opis; id, miejsce, cena i liczba poziomów wspólne. Po zmianie klasy kupione poziomy idą za klasą (serwer drzewka
-- przelicza premie przy zmianie atrybutu Class). Zastępuje zamianę STR → DEX / INT z 20.12.
type ClassNode = { icon: string, name: string, stat: string, per: number, desc: string }
SkillTreeData.CLASS_NODES = {
	Scout = {
		Player_Int1 = { icon = "HexDeadlyAim", name = "DEADLY AIM", stat = "CritDamage", per = 5, desc = "Crit damage" },
		Player_Str2 = { icon = "HexQuickDraw", name = "QUICK DRAW", stat = "StartMana", per = 8,
			desc = "Mana at the start of a fight" },
	},
	Mage = {
		Player_Str1 = { icon = "HexSpellPower", name = "SPELL POWER", stat = "SpellPower", per = 3, desc = "Skill damage" },
		Player_Int1 = { icon = "HexManaSpark", name = "MANA SPARK", stat = "StartMana", per = 5,
			desc = "Mana at the start of a fight" },
		Player_Str2 = { icon = "HexCheapSpells", name = "CHEAP SPELLS", stat = "ManaCost", per = 2, desc = "Skill mana cost" },
	},
} :: { [string]: { [string]: ClassNode } }

-- D-320: premia walki z drzewka → modyfikator silnika walki (src/server/Walka/Dane.luau, modyfikatory; kanał StanGracza
-- „premie”): wartość = suma węzłów × mnoznik. NINE LIVES dokłada stały próg życia (LIFE_THRESHOLD).
SkillTreeData.FIGHT = {
	BasicHits = { mod = "cios_zwykly", mnoznik = 0.01 },
	SpellPower = { mod = "moc", mnoznik = 0.01 },
	MaxHp = { mod = "zycie", mnoznik = 0.01 },
	BlockChance = { mod = "blok", mnoznik = 0.01 },
	CritDamage = { mod = "mnoznik_krytyka", mnoznik = 0.01 },
	StartMana = { mod = "mana_startowa", mnoznik = 1 },
	Dodge = { mod = "unik", mnoznik = 0.01 },
	ArmorBonus = { mod = "pancerz", mnoznik = 0.01 },
	CritChance = { mod = "krytyk", mnoznik = 0.01 },
	EnemyArmor = { mod = "pancerz_wroga", mnoznik = -0.01 },
	ManaCost = { mod = "koszt_many", mnoznik = 0.01 },
	NineLives = { mod = "leczenie", mnoznik = 0.01 },
} :: { [string]: { mod: string, mnoznik: number } }
SkillTreeData.LIFE_THRESHOLD = 0.35 -- NINE LIVES: poniżej tego ułamka życia (opis węzła mówi „below 35% HP”)

-- SHIELD BLOCK i WAR CRY: modyfikatory pasywki silnika na poziomie 1 (swiat/stan_gracza/zrodla/DaneStanu.luau →
-- pasywki_silnika mur_tarczy / furia, src/server/Walka/Dane.luau); w opisie × (1 + per% × (poziom − 1)) — D-276 A.
-- Zmiana liczb w silniku = zmiana tutaj (opis ma mówić prawdę).
local BAZA_SKILLI = {
	ShieldBlock = { { v = 4.2, co = "block chance" }, { v = 15.7, co = "Armor" } },
	WarCry = { { v = 10.8, co = "basic attack damage" } },
}

-- umiejętności, których liczby są już w opisie drzewka (karta nie powtarza linii z Shared.SkilleDane)
SkillTreeData.NUMBERS_IN_TEXT = { ShieldBlock = true, WarCry = true }

-- statystyki, których węzeł obniża wartość (opis z minusem): EGG DEAL = taniej jajko
local MINUS = { EggDiscount = true, EnemyArmor = true, ManaCost = true }

-- statystyki liczone w sztukach, nie w procentach: opis węzła mówi wszystko
local COUNTS = { SkillSlots = true, PetSlots = true, PenSlots = true, EggMulti = true, EggSpeed = true,
	PetStorage = true, EggAuto = true, PenNap = true, -- PenNap: D-286 (godziny, nie %)
	BattleSpeed = true } -- D-291: tempo walki (×2 / ×3 / ×4), sam opis węzła

-- D-287, agent Karola 16.12: węzły z dodatkowym warunkiem — atrybut gracza musi być true (ustawia go serwer gry).
-- Bez warunku węzeł jest zablokowany jak przy niekupionym rodzicu; `hint` = podpowiedź w oknie drzewka.
-- Karol 16.12 (D-292): drzewko rozciągnięte na docelowe 12 krain — warunek postępu: pokonany Strażnik krainy
-- (atrybut zapisu postępu = true) albo poziom gracza (`min`: atrybut liczbowy >= min). `short` = napis na heksie zamiast
-- ceny, dopóki warunek nie jest spełniony. Kupione wcześniej węzły zostają (warunek dotyczy tylko nowych zakupów).
-- Plan na krainy 5–12: B&C/Gra/Drzewko umiejętności postaci.md, sekcja „Drzewko na 12 krain (D-292)”.
export type Req = { attr: string, hint: string, short: string, min: number? }
local BOSS_BAGNA = { attr = "PokonalStraznikaBagna", hint = "BEAT THE SWAMP GUARDIAN", short = "SWAMP BOSS" }
local BOSS_DZUNGLI = { attr = "PokonalStraznikaDzungli", hint = "BEAT THE JUNGLE GUARDIAN", short = "JUNGLE BOSS" }
local function poziom(n: number): Req
	return { attr = "Level", min = n, hint = "REACH LEVEL " .. n, short = "LV " .. n }
end
local REQUIRES: { [string]: Req } = {
	-- przyspieszenie walk (D-291) później: ×2 po Bagnie, ×3 po Dżungli, ×4 pod koniec czwartej krainy
	Player_Speed2 = BOSS_BAGNA,
	Player_Speed3 = BOSS_DZUNGLI,
	Player_Speed4 = poziom(40),
	-- drugi slot umiejętności po Bagnie (D-320, Karol 22.12; dawniej po Dżungli — przez trzy krainy kupiona pasywka leżała
	-- nieużywana), trzeci w połowie gry (koniec 6. krainy, ok. poziom 60)
	Player_Slot2 = BOSS_BAGNA,
	Player_Slot3 = poziom(60),
	-- dalsze pierścienie statystyk i łupu z poziomem
	Player_Str2 = poziom(15),
	Player_Con2 = poziom(15),
	Player_Forge = poziom(10), -- D-323: po Lesie, gdy zaczyna się kucie z Bagna
	Player_Find = poziom(20),
	Player_All = poziom(30),
	-- miejsca na pety: na niskich poziomach nikt nie ma 50 petów
	Pets_Bag1 = poziom(25),
	Pets_Bag2 = poziom(50),
}

-- Karol 16.12 (D-292): ceny węzłów specjalnych w Diamentach za poziom (cena poziomu n = PRICE × n); reszta węzłów
-- po staremu (10 + 5 × odległość od środka) × n. Dochód Diamentów: ok. 250–300 na krainę (notatka drzewka).
local PRICE: { [string]: number } = {
	Player_Speed2 = 60,
	Player_Speed3 = 120,
	Player_Speed4 = 200,
	Player_Slot2 = 150,
	Player_Slot3 = 300,
	Pets_Bag1 = 40,
	Pets_Bag2 = 60,
}

-- Pety: magazyn (D-203) i kliknięcia otwierające jajo — wartości bazowe, do których dolicza się drzewko.
SkillTreeData.PET_STORAGE_BASE = 50
SkillTreeData.EGG_CLICKS_BASE = 5
SkillTreeData.EGG_CLICKS_MIN = 2

SkillTreeData.HiddenTabs = {} :: { [string]: boolean } -- zakładka w danych, ale wyłączona (dziś żadna)
-- Karol 16.12 (D-292): korzenie HERO i PETS otwarte od startu za darmo (serwer drzewka daje je każdemu graczowi)
SkillTreeData.ROOT_COST = 0 -- Diamenty za węzeł startowy zakładki
SkillTreeData.ROOTS = { "Player_Root", "Pets_Root" }
-- Karol 17.12 (D-297, odpowiedź „b” na pytanie 245): pierwsza umiejętność klasy — kupuje ją poradnik (krok „drzewko”,
-- razem ze SKILL SLOT I, za dar Diamentów równy cenie), a SkillSloty wkłada ją do slotu 1, gdy żaden slot nie jest
-- zajęty. Bez umiejętności postać wzorcowa nie wygrywa w Lesie (kalkulator: troll i Strażnik 0%; D-292 pkt 20).
SkillTreeData.FIRST_CLASS_SKILL = { Warrior = "Player_Slash", Scout = "Player_Dive", Mage = "Player_Fireball" }
-- poradnik (krok „drzewko”, D-297 — Karol 17.12): gracz kupuje SKILL SLOT I, a potem pierwszą umiejętność swojej
-- klasy (FIRST_CLASS_SKILL); dar Diamentów dokładnie na oba węzły (15 + 20). Do 17.12 był to STRENGTH I za 15.
SkillTreeData.TUTORIAL_NODE = "Player_Slot1"
SkillTreeData.TUTORIAL_COST = 35 -- = cost(Player_Slot1, 1) + cost(pierwsza umiejętność klasy, 1); assert niżej
SkillTreeData.Tabs = {} :: { { id: string, title: string } }
SkillTreeData.Nodes = {} :: { [string]: Node }
SkillTreeData.Order = {} :: { [string]: { string } } -- id węzłów w kolejności rysowania, per zakładka
SkillTreeData.Cells = {} :: { [string]: { [string]: string } } -- zakładka → "q,r" → id węzła

local SQRT3 = math.sqrt(3)

local function hexDistance(q: number, r: number): number
	return math.max(math.abs(q), math.abs(r), math.abs(q + r))
end

function SkillTreeData.cellKey(q: number, r: number): string
	return q .. "," .. r
end

for _, tab in ipairs(TABS) do
	table.insert(SkillTreeData.Tabs, { id = tab.id, title = string.upper(tab.id) })
	local order, cells, zajeteKlas = {}, {}, {}
	local rootId = tab.id .. "_Root"
	SkillTreeData.Nodes[rootId] = {
		id = rootId, tab = tab.id, branch = nil, parent = nil, q = 0, r = 0, x = 0, y = 0, depth = 0,
		icon = tab.root.icon, name = tab.root.name, stat = nil, per = 0, max = 1,
		desc = "Unlocks the " .. string.upper(tab.id) .. " tree",
	}
	table.insert(order, rootId)
	cells["0,0"] = rootId
	for _, br in ipairs(tab.branches) do
		for _, n in ipairs(br.nodes) do
			local id = tab.id .. "_" .. n[1]
			local q, r = n[2], n[3]
			local key = SkillTreeData.cellKey(q, r)
			-- węzeł klasy: własna warstwa heksów (klucz z klasą); wspólny heks nie może kolidować z żadną warstwą
			local klucz = if n[13] then n[13] .. ":" .. key else key
			assert(cells[klucz] == nil and (n[13] ~= nil or not zajeteKlas[key]), "dwa węzły w jednym heksie: " .. id)
			if n[13] then
				assert(cells[key] == nil, "węzeł klasy na heksie wspólnym: " .. id)
				zajeteKlas[key] = true
			end
			assert(SkillTreeData.Nodes[id] == nil, "powtórzone id węzła: " .. id)
			local stat = n[7]
			SkillTreeData.Nodes[id] = {
				id = id, tab = tab.id, branch = br.id,
				parent = if n[4] == "" then rootId else tab.id .. "_" .. n[4],
				q = q, r = r, x = 1.5 * q, y = SQRT3 * (r + q / 2), depth = hexDistance(q, r),
				icon = n[5], name = n[6], stat = stat, per = n[8], max = n[9],
				label = LABELS[stat], desc = n[10], soon = n[11] == true, engine = n[12], klasa = n[13],
				hidden = HIDDEN[id] == true,
			}
			cells[klucz] = id
			table.insert(order, id)
		end
	end
	for _, id in ipairs(order) do -- rodzic musi istnieć i sąsiadować (inaczej plaster kłamie o drodze)
		local node = SkillTreeData.Nodes[id]
		if node.parent then
			local p = SkillTreeData.Nodes[node.parent]
			assert(p, "brak rodzica węzła " .. id)
			assert(hexDistance(node.q - p.q, node.r - p.r) == 1, "rodzic nie sąsiaduje z węzłem " .. id)
		end
	end
	SkillTreeData.Order[tab.id] = order
	SkillTreeData.Cells[tab.id] = cells
end

-- cena kolejnego poziomu (poziom = obecny + 1) w Diamentach
function SkillTreeData.cost(node: Node, nextLevel: number): number
	if node.depth == 0 then
		return SkillTreeData.ROOT_COST
	end
	local cena = PRICE[node.id]
	if cena then
		return cena * nextLevel
	end
	return (10 + 5 * node.depth) * nextLevel
end

for id in pairs(REQUIRES) do
	assert(SkillTreeData.Nodes[id], "warunek dla nieznanego węzła: " .. id)
end
-- Karol 17.12 (D-297): pierwsza umiejętność każdej klasy istnieje, leży w gałęzi Skills tej klasy, a SKILL SLOT I
-- i ona kosztują razem dokładnie tyle, ile wynosi dar poradnika
for klasa, id in pairs(SkillTreeData.FIRST_CLASS_SKILL) do
	local n = SkillTreeData.Nodes[id]
	assert(n and n.klasa == klasa and n.branch == "Skills", "pierwsza umiejętność klasy nie pasuje: " .. id)
	assert(SkillTreeData.cost(SkillTreeData.Nodes[SkillTreeData.TUTORIAL_NODE], 1) + SkillTreeData.cost(n, 1)
		== SkillTreeData.TUTORIAL_COST, "TUTORIAL_COST różny od ceny węzłów poradnika: " .. klasa)
end
for id in pairs(PRICE) do
	assert(SkillTreeData.Nodes[id], "cena dla nieznanego węzła: " .. id)
end

-- liczba procentów do opisu: najwyżej jedno miejsce po kropce, bez „.0” (4.62 → „4.6”, 22.0 → „22”)
local function proc(v: number): string
	local s = string.format("%.1f", v)
	return if string.sub(s, -2) == ".0" then string.sub(s, 1, -3) else s
end

-- wartość węzła na danym poziomie, np. „+9%”, „-6%”, „+15”, „6% HP” (karta: linia NOW > NEXT); nil = węzeł bez liczby
-- (sztuki i pasywki: cały opis w `desc`)
function SkillTreeData.valueText(node: Node, level: number): string?
	local stat = node.stat
	if node.depth == 0 or not stat or COUNTS[stat] or string.sub(stat, 1, 2) == "P_" then
		return nil
	end
	if node.branch == "Skills" and node.engine then
		local premia = node.per * math.max(0, level - 1)
		local baza = BAZA_SKILLI[stat]
		if baza then
			local teraz = {}
			for _, m in baza do
				table.insert(teraz, "+" .. proc(m.v * (1 + premia / 100)) .. "% " .. m.co)
			end
			return table.concat(teraz, ", ")
		end
		return if level <= 1 then "base power" else string.format("+%d%%", premia)
	elseif stat == "AllStats" then
		return string.format("at least +%d to all stats", level * SkillTreeData.STAT_SCALE)
	elseif stat == "NineLives" then
		return proc(node.per * level) .. "% HP"
	elseif stat == "StartMana" then
		return "+" .. proc(node.per * level)
	end
	return (if MINUS[stat] then "-" else "+") .. proc(node.per * level) .. "%"
end

-- karta w oknie: co jest teraz i co da następny poziom („+6%”, „+9%”); nil = brak tej strony (poziom 0, poziom maksymalny
-- albo węzeł bez liczby)
function SkillTreeData.nowNext(node: Node, level: number): (string?, string?)
	return if level > 0 then SkillTreeData.valueText(node, level) else nil,
		if level < node.max then SkillTreeData.valueText(node, level + 1) else nil
end

-- opis efektu: „opis  ·  now …” (klient dzieli po „  ·  ”: pierwsza część to opis, druga linia NOW)
--   umiejętność z poziomami (D-276 A): poziom 1 = siła z silnika, każdy wyższy +per% siły (NOW = per × (poziom − 1));
--   heks walki (D-320): „Block chance: +1.2% per level”; ALL STATS: „+1% to all stats per level (at least +10)”;
--   reszta: „opis: +N% per level” / „+N% etykieta per level”; sztuki i pasywki — sam opis węzła.
function SkillTreeData.describe(node: Node, level: number): string
	local wartosc = SkillTreeData.valueText(node, level)
	if not wartosc then
		return node.desc or ""
	end
	local stat = node.stat or ""
	local s: string
	if node.branch == "Skills" and node.engine then
		local baza = BAZA_SKILLI[stat]
		if baza then
			local opis = {}
			for _, m in baza do
				table.insert(opis, "+" .. proc(m.v) .. "% " .. m.co)
			end
			s = string.format("%s, %d%% stronger per level above 1", table.concat(opis, " and "), node.per)
		else
			s = string.format("%s +%d%% per level above 1", node.desc or node.name, node.per)
		end
	elseif stat == "AllStats" then
		-- Karol 22.12 (zadanie: przegląd drzewka): po statystykach ×10 opis mówił „+1”, a silnik daje co najmniej +10 za rangę
		s = string.format("+%d%% to all stats per level (at least +%d)", node.per, SkillTreeData.STAT_SCALE)
	elseif stat == "NineLives" then
		s = string.format("%s %s%% of max HP per level", node.desc or "", proc(node.per))
	elseif stat == "StartMana" then
		s = string.format("%s: +%s per level", node.desc or "", proc(node.per))
	elseif MINUS[stat] then
		s = string.format("%s: -%s%% per level", node.desc or node.label or stat, proc(node.per))
	else
		s = if node.desc
			then string.format("%s: +%s%% per level", node.desc, proc(node.per))
			else string.format("+%s%% %s per level", proc(node.per), node.label or stat)
	end
	if level > 0 then
		s ..= "  ·  now " .. wartosc
	end
	return s
end

-- węzeł dla klasy gracza (atrybut Class: "Warrior" | "Scout" | "Mage"); bez klasy gracza widać tylko węzły wspólne
function SkillTreeData.forClass(node: Node, klasa: any): boolean
	return node.klasa == nil or node.klasa == klasa
end

-- D-320: widoki węzłów dla klas z CLASS_NODES — kopia węzła z inną nazwą, ikoną, statystyką, liczbą i opisem; reszta pól
-- (id, heks, cena, liczba poziomów) ta sama
local WIDOKI: { [string]: { [string]: Node } } = {}
for klasa, wezly in pairs(SkillTreeData.CLASS_NODES) do
	local widoki: { [string]: Node } = {}
	for id, inny in pairs(wezly) do
		local n = SkillTreeData.Nodes[id]
		assert(n and n.klasa == nil, "CLASS_NODES: nieznany węzeł albo węzeł klasy: " .. id)
		local kopia: any = table.clone(n :: any)
		for pole, v in pairs(inny :: any) do
			kopia[pole] = v
		end
		kopia.label = (LABELS :: any)[inny.stat]
		widoki[id] = kopia :: Node
	end
	WIDOKI[klasa] = widoki
end

-- węzeł tak, jak widzi go gracz klasy `klasa` (nazwa, ikona, statystyka, liczba, opis; ten sam id) — bez zmiany: ten sam
-- węzeł. Używają go okno drzewka i suma premii na serwerze (sums), więc opis i działanie idą z jednego miejsca.
function SkillTreeData.forPlayer(node: Node, klasa: any): Node
	local w = if type(klasa) == "string" then WIDOKI[klasa] else nil
	return (w and w[node.id]) or node
end

-- dostępny = rodzic kupiony (węzeł startowy zawsze dostępny)
-- Rodzic z warstwy klasy (np. POWER SLASH pod SKILL SLOT II) liczy się w każdej warstwie: wystarczy węzeł dowolnej
-- klasy na tym samym heksie (Zwiadowca kupuje DIVE STRIKE, Mag FIREBALL).
local KLASY = { "Warrior", "Scout", "Mage" }
function SkillTreeData.isAvailable(node: Node, levels: { [string]: number }): boolean
	if node.parent == nil or (levels[node.parent] or 0) >= 1 then
		return true
	end
	local p = SkillTreeData.Nodes[node.parent]
	if p and p.klasa then
		local key = SkillTreeData.cellKey(p.q, p.r)
		for _, k in KLASY do
			local id = SkillTreeData.Cells[p.tab] and SkillTreeData.Cells[p.tab][k .. ":" .. key]
			if id and (levels[id] or 0) >= 1 then
				return true
			end
		end
	end
	return false
end

-- D-287, agent Karola 16.12: dodatkowy warunek węzła (REQUIRES) — nil, gdy węzeł go nie ma
function SkillTreeData.requirement(node: Node): Req?
	return REQUIRES[node.id]
end

-- warunek spełniony (albo węzeł go nie ma); gracz nil = warunek niespełniony.
-- D-292: warunek z `min` = atrybut liczbowy (poziom) co najmniej min; bez `min` = atrybut true (pokonany Strażnik)
function SkillTreeData.reqMet(node: Node, player: Player?): boolean
	local req = REQUIRES[node.id]
	if not req then
		return true
	end
	if player == nil then
		return false
	end
	local v = player:GetAttribute(req.attr)
	if req.min then
		return typeof(v) == "number" and v >= req.min
	end
	return v == true
end

-- suma premii z poziomów: { [stat] = wartość } (procenty albo sztuki — jak w danych węzła)
-- D-320: `klasa` (atrybut Class) — węzeł liczy się tak, jak widzi go klasa gracza (forPlayer)
function SkillTreeData.sums(levels: { [string]: number }, klasa: any?): { [string]: number }
	local sums: { [string]: number } = {}
	for id, lvl in pairs(levels) do
		local surowy = SkillTreeData.Nodes[id]
		local node = surowy and SkillTreeData.forPlayer(surowy, klasa)
		if node and node.stat and not node.soon and not node.hidden and type(lvl) == "number" and lvl > 0 then
			local stat = node.stat :: string
			sums[stat] = (sums[stat] or 0) + node.per * math.min(math.floor(lvl), node.max)
		end
	end
	return sums
end

-- D-320: suma premii → modyfikatory silnika walki { [id modyfikatora] = wartość } (pole premie źródła „drzewko”)
function SkillTreeData.fightMods(sums: { [string]: number }): { [string]: number }
	local premie: { [string]: number } = {}
	for stat, f in pairs(SkillTreeData.FIGHT) do
		local v = sums[stat]
		if v and v > 0 then
			premie[f.mod] = (premie[f.mod] or 0) + v * f.mnoznik
		end
	end
	if premie.leczenie then
		premie.leczenie_prog = SkillTreeData.LIFE_THRESHOLD
	end
	return premie
end

return SkillTreeData
