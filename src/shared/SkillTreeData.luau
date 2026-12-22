--!strict
-- Dane drzewka umiejętności (ReplicatedStorage.Shared.SkillTreeData) — wspólne dla serwera i klienta.
-- Projekt: B&C/UI/Okno drzewka umiejętności.md, zasady: B&C/Gra/Drzewko umiejętności postaci.md
-- (D-055, D-056, D-057: węzły za Diamenty). LICZBY SĄ ROBOCZE.
--
-- Karol 22.12.2026 („trzeba wybrać daną ścieżkę na danej klasie”): trzy zakładki — CLASS
-- (umiejętności klasy i rozwidlenie na dwie ścieżki), HERO (walka, łup, tempo walk), PETS (jajka, pety, zagroda).
-- Węzły leżą na siatce kolumn i rzędów zakładki (kol, rzad — ułamki dozwolone), a drogę pokazują linie ze strzałkami od
-- rodzica do węzła; do 22.12 był to ciasny plaster (q, r). Wszystkie heksy widać od razu, zakrytych „?” już nie ma.
-- x, y = środek heksa w jednostkach promienia siatki (klient mnoży przez R = 0,535 szerokości kafla).
--
-- Ścieżki (PATHS): każda klasa ma dwie. Karol 22.12 wieczorem („dajmy jednak możliwość zmiany ścieżki, po co ograniczać,
-- ale za to w oba musi gracz inwestować”): gracz może otworzyć obie, każdą za osobne Diamenty. Umiejętności (gałąź
-- Skills) z obu ścieżek miesza w slotach dowolnie; heksy stałe (gałąź Path: start `fork`, mistrzostwo, moc końcowa `full`)
-- działają tylko z jednej, aktywnej ścieżki (activePath) — zmiana za darmo w każdej chwili, liczy się od następnej walki.
-- Kolejne umiejętności ścieżki otwierają kolejni Strażnicy (REQUIRES), żeby każda kraina dawała coś nowego.
-- Góry i dalej (D-325, Karol 22.12): czwarta umiejętność ścieżki po Strażniku Pustyni, super-umiejętność ścieżki (raz na
-- walkę, bez many, gdy przeciwnik ma mniej niż połowę życia) za mocą końcową i heks TWO PATHS (`both`) po Strażniku Gór:
-- heksy stałe obu ścieżek działają naraz.
-- Siła ścieżek: tools/walka/sciezki_sila.py; na ile starcza drzewko: tools/walka/drzewko_dlugosc.py.
--
-- Stan gracza: atrybut "SkillTree" (JSON {id = poziom}); premie: atrybuty "ST_<stat>" (suma), liczy je serwer.
-- Id węzła (klucz zapisu) = przedrostek „Player_” / „Pets_” + nazwa — nie zależy od zakładki, w której węzeł leży.
-- `soon = true`: węzeł widać, ale nie da się go kupić. `hidden = true`: w danych, ale poza oknem i sprzedażą.

local SkillTreeData = {}

export type Node = {
	id: string,
	tab: string,
	branch: string?,
	parent: string?,
	x: number,
	y: number,
	depth: number, -- długość drogi od węzła startowego (cena węzła bez wpisu w PRICE)
	icon: string,
	name: string,
	cap: string?, -- podpis pod heksem: co daje, w 2–4 słowach
	stat: string?,
	per: number,
	max: number,
	extra: { any }?, -- dalsze premie węzła: lista par stat, ile za poziom
	label: string?,
	desc: string?,
	soon: boolean?,
	hidden: boolean?,
	engine: string?, -- id umiejętności albo pasywki w silniku walki (gałąź Skills)
	klasa: string?, -- "Warrior" | "Scout" | "Mage" (atrybut Class); nil = węzeł każdej klasy
	path: string?, -- id ścieżki klasy (PATHS)
	fork: boolean?, -- heks startowy ścieżki: otwiera ją (druga zostaje do kupienia osobno)
	full: boolean?, -- rodzic musi mieć poziom maksymalny
	super: boolean?, -- super-umiejętność ścieżki (raz na walkę)
	both: boolean?, -- heks, który łączy obie ścieżki klasy: do zakupu trzeba mieć obie otwarte
	need: any, -- pola ile, branch: tyle innych węzłów gałęzi na maksie
	tile: string, -- kolor kafla po zakupie
}

-- ścieżki klas: kolejność = góra, dół okna; tile = kolor kafli, sub = jedno zdanie na tabliczce
SkillTreeData.PATHS = {
	Warrior = {
		{ id = "Berserker", name = "BERSERKER", sub = "HIT HARDER, RAGE FASTER", tile = "Czerwony" },
		{ id = "Paladin", name = "PALADIN", sub = "TAKE HITS, OUTLAST THEM", tile = "Niebieski" },
	},
	Scout = {
		{ id = "Assassin", name = "ASSASSIN", sub = "BIG CRITS, NO ARMOR", tile = "Fioletowy" },
		{ id = "Ranger", name = "RANGER", sub = "POISON, DODGE, REPEAT", tile = "Zielony" },
	},
	Mage = {
		{ id = "Warlock", name = "WARLOCK", sub = "CURSED HITS, BURNING CRITS", tile = "Fioletowy" },
		{ id = "Archmage", name = "ARCHMAGE", sub = "ENDLESS MANA, BIG SPELLS", tile = "Niebieski" },
	},
} :: { [string]: { any } }

-- Węzeł: kol, rzad (siatka zakładki), od = rodzic (bez przedrostka; "" = korzeń HERO albo PETS), stat = atrybut ST_<stat>,
-- per = ile za poziom, max = poziomy, cap = podpis pod heksem, desc = opis na karcie.
-- Gałąź „Skills” czyta SkillSloty.server (umiejętności do slotów: tylko węzły z `engine`), dlatego heksy ścieżek, które
-- działają zawsze (start, mistrzostwo, moc końcowa), leżą w gałęzi „Path”.
-- Umiejętność z max 5 (D-276 A): poziom 1 = siła z silnika, każdy wyżej +`per`% (10); max 1 = pasywka do slotu.
local TABS = {
	{
		id = "Class", title = "CLASS", prefix = "Player_", dx = 3.2, dy = 2.55,
		branches = {
			{
				id = "Skills",
				nodes = {
					-- wspólne: sloty umiejętności (drugi po Strażniku Bagna, trzeci po Strażniku Pustyni)
					{ id = "Slot1", kol = 0, rzad = 0, od = "", icon = "HexSkillSlot", name = "SKILL SLOT I", stat = "SkillSlots", per = 1, max = 1,
						cap = "CARRY 1 SKILL", desc = "Unlocks a combat skill slot" },
					{ id = "Slot2", kol = 0, rzad = 1.12, od = "Slot1", icon = "HexSkillSlot", name = "SKILL SLOT II", stat = "SkillSlots", per = 1, max = 1,
						cap = "CARRY 2 SKILLS", desc = "Unlocks a second combat skill slot" },
					{ id = "Slot3", kol = 1, rzad = 1.12, od = "Slot2", icon = "HexSkillSlot", name = "SKILL SLOT III", stat = "SkillSlots", per = 1, max = 1,
						cap = "CARRY 3 SKILLS", desc = "Unlocks a third combat skill slot" },
				},
			},
			{
				id = "Path",
				nodes = {
					-- D-325: nagroda za inwestowanie w obie ścieżki — wspólny dla każdej klasy
					{ id = "Both", kol = 7.3, rzad = 0, od = "Slot1", icon = "HexTwoPaths", name = "TWO PATHS", stat = "BothPaths", per = 1, max = 1,
						cap = "BOTH ALWAYS ON", desc = "Always on: the bonuses of both your paths work at the same time", both = true },
				},
			},
			-- Wojownik
			{
				id = "Skills",
				nodes = {
					{ id = "Slash", kol = 1, rzad = 0, od = "Slot1", icon = "HexPowerSlash", name = "POWER SLASH", stat = "PowerSlash", per = 10, max = 5,
						cap = "ONE BIG HIT", desc = "Power Slash damage", engine = "ciecie", klasa = "Warrior" },
					{ id = "Rhythm", kol = 1, rzad = -1.12, od = "Slash", icon = "HexBattleRhythm", name = "BATTLE RHYTHM", stat = "P_bitewny_rytm", per = 1, max = 1,
						cap = "FASTER MANA", desc = "Passive: faster mana", engine = "bitewny_rytm", klasa = "Warrior" },
					{ id = "Crush", kol = 3.2, rzad = -1.62, od = "PathBerserker", icon = "HexCrushingBlow", name = "CRUSHING BLOW", stat = "CrushingBlow", per = 10, max = 5,
						cap = "STUN, ARMOR BREAK", desc = "Crushing Blow damage", engine = "miazdzacy_cios", klasa = "Warrior", path = "Berserker" },
					{ id = "Cry", kol = 4.2, rzad = -1.62, od = "Crush", icon = "HexWarCry", name = "WAR CRY", stat = "WarCry", per = 10, max = 5,
						cap = "STRONGER BASIC HITS", desc = "War Cry", engine = "furia", klasa = "Warrior", path = "Berserker" },
					{ id = "Render", kol = 5.2, rzad = -1.62, od = "Cry", icon = "HexRender", name = "ARMOR RENDER", stat = "P_rozdzieracz", per = 1, max = 1,
						cap = "-12% ENEMY ARMOR", desc = "Passive: strips 12% enemy Armor at start", engine = "rozdzieracz", klasa = "Warrior", path = "Berserker" },
					{ id = "Claws", kol = 6.2, rzad = -1.62, od = "Render", icon = "HexWildClaws", name = "WILD CLAWS", stat = "WildClaws", per = 10, max = 5,
						cap = "HIT AND BLEED", desc = "Wild Claws damage", engine = "dzikie_pazury", klasa = "Warrior", path = "Berserker" },
					{ id = "SkyBlade", kol = 6.2, rzad = -0.62, od = "Berserk", icon = "HexSkyBlade", name = "SKY BLADE", stat = "SkyBlade", per = 10, max = 3,
						cap = "ONCE PER FIGHT", desc = "Sky Blade damage", engine = "ostrze_niebios", klasa = "Warrior", path = "Berserker", super = true },
					{ id = "Stone", kol = 3.2, rzad = 0.62, od = "PathPaladin", icon = "HexStoneSkin", name = "STONE SKIN", stat = "StoneSkin", per = 10, max = 5,
						cap = "SHIELD FOR 3 TURNS", desc = "Stone Skin shield strength", engine = "kamienna_skora", klasa = "Warrior", path = "Paladin" },
					{ id = "Block", kol = 4.2, rzad = 0.62, od = "Stone", icon = "HexShieldBlock", name = "SHIELD BLOCK", stat = "ShieldBlock", per = 10, max = 5,
						cap = "BLOCK AND ARMOR", desc = "Shield Block", engine = "mur_tarczy", klasa = "Warrior", path = "Paladin" },
					{ id = "Colossus", kol = 5.2, rzad = 0.62, od = "Block", icon = "HexColossus", name = "COLOSSUS", stat = "P_kolos", per = 1, max = 1,
						cap = "MORE HP AND DAMAGE", desc = "Passive: more life and damage all fight", engine = "kolos", klasa = "Warrior", path = "Paladin" },
					{ id = "Bash", kol = 6.2, rzad = 0.62, od = "Colossus", icon = "HexShieldBash", name = "SHIELD BASH", stat = "ShieldBash", per = 10, max = 5,
						cap = "HIT, MAY STUN", desc = "Shield Bash damage", engine = "cios_tarcza", klasa = "Warrior", path = "Paladin" },
					{ id = "SunHammer", kol = 6.2, rzad = 1.62, od = "Wind", icon = "HexSunHammer", name = "SUN HAMMER", stat = "SunHammer", per = 10, max = 3,
						cap = "ONCE PER FIGHT", desc = "Sun Hammer damage", engine = "mlot_swiatla", klasa = "Warrior", path = "Paladin", super = true },
				},
			},
			{
				id = "Path",
				nodes = {
					{ id = "PathBerserker", kol = 2.2, rzad = -1.12, od = "Slash", icon = "HexPathBerserker", name = "BERSERKER", stat = "Damage", per = 4, max = 1,
						cap = "+4% DAMAGE", desc = "Always on: +4% damage from every hit and skill", klasa = "Warrior", path = "Berserker", fork = true },
					{ id = "Fury", kol = 3.2, rzad = -0.62, od = "PathBerserker", icon = "HexFury", name = "RISING FURY", stat = "ManaGain", per = 2.5, max = 5,
						cap = "+2.5% MANA GAIN", desc = "Mana from every hit", klasa = "Warrior", path = "Berserker" },
					{ id = "Berserk", kol = 5.2, rzad = -0.62, od = "Fury", icon = "HexBerserk", name = "BERSERK MODE", stat = "Damage", per = 8, max = 1,
						cap = "+8% DAMAGE", desc = "Always on: +8% damage from every hit and skill", klasa = "Warrior", path = "Berserker", full = true },
					{ id = "PathPaladin", kol = 2.2, rzad = 1.12, od = "Slash", icon = "HexPathPaladin", name = "PALADIN", stat = "MaxHp", per = 4, max = 1,
						cap = "+4% MAX HP", desc = "Always on: +4% max HP", klasa = "Warrior", path = "Paladin", fork = true },
					{ id = "Calm", kol = 3.2, rzad = 1.62, od = "PathPaladin", icon = "HexCalm", name = "CALM MIND", stat = "ManaCost", per = 1.5, max = 5,
						cap = "-1.5% MANA COST", desc = "Skill mana cost", klasa = "Warrior", path = "Paladin" },
					{ id = "Wind", kol = 5.2, rzad = 1.62, od = "Calm", icon = "HexSecondWind", name = "SECOND WIND", stat = "NineLives", per = 10, max = 1,
						cap = "HEALS AT LOW HP", desc = "Once per fight, below 35% HP: heals 10% of max HP (adds to NINE LIVES)", klasa = "Warrior", path = "Paladin", full = true },
				},
			},
			-- Zwiadowca
			{
				id = "Skills",
				nodes = {
					{ id = "Dive", kol = 1, rzad = 0, od = "Slot1", icon = "HexDiveStrike", name = "DIVE STRIKE", stat = "DiveStrike", per = 10, max = 5,
						cap = "BIG CRIT HIT", desc = "Dive Strike damage", engine = "uderzenie_z_gory", klasa = "Scout" },
					{ id = "Focus", kol = 3.2, rzad = -1.62, od = "PathAssassin", icon = "HexFocus", name = "FOCUS", stat = "Focus", per = 10, max = 5,
						cap = "HIT HARDER, 3 TURNS", desc = "Focus strength", engine = "skupienie", klasa = "Scout", path = "Assassin" },
					{ id = "Eye", kol = 4.2, rzad = -1.62, od = "Focus", icon = "HexHuntersEye", name = "HUNTER'S EYE", stat = "P_oko_lowcy", per = 1, max = 1,
						cap = "BETTER CRITS", desc = "Passive: more and stronger crits", engine = "oko_lowcy", klasa = "Scout", path = "Assassin" },
					{ id = "Flurry", kol = 5.2, rzad = -1.62, od = "Eye", icon = "HexFlurry", name = "FLURRY", stat = "P_seria", per = 1, max = 1,
						cap = "STRONGER BASIC HITS", desc = "Passive: stronger basic hits", engine = "seria", klasa = "Scout", path = "Assassin" },
					{ id = "Shadow", kol = 6.2, rzad = -1.62, od = "Flurry", icon = "HexShadowStep", name = "SHADOW STEP", stat = "ShadowStep", per = 10, max = 5,
						cap = "CRIT, ARMOR BREAK", desc = "Shadow Step damage", engine = "krok_cienia", klasa = "Scout", path = "Assassin" },
					{ id = "Dance", kol = 6.2, rzad = -0.62, od = "Final", icon = "HexShadowDance", name = "SHADOW DANCE", stat = "ShadowDance", per = 10, max = 3,
						cap = "ONCE PER FIGHT", desc = "Shadow Dance damage", engine = "taniec_cieni", klasa = "Scout", path = "Assassin", super = true },
					{ id = "Poison", kol = 3.2, rzad = 0.62, od = "PathRanger", icon = "HexPoisonArrow", name = "POISON ARROW", stat = "PoisonArrow", per = 10, max = 5,
						cap = "POISON FOR 5 TURNS", desc = "Poison Arrow damage", engine = "zatruta_strzala", klasa = "Scout", path = "Ranger" },
					{ id = "Agility", kol = 4.2, rzad = 0.62, od = "Poison", icon = "HexAgility", name = "AGILITY", stat = "P_zwinnosc", per = 1, max = 1,
						cap = "+7% DODGE", desc = "Passive: more dodge", engine = "zwinnosc", klasa = "Scout", path = "Ranger" },
					{ id = "Rush", kol = 5.2, rzad = 0.62, od = "Agility", icon = "HexAdrenaline", name = "ADRENALINE", stat = "P_przyplyw_adrenaliny", per = 1, max = 1,
						cap = "FASTER MANA", desc = "Passive: faster mana", engine = "przyplyw_adrenaliny", klasa = "Scout", path = "Ranger" },
					{ id = "Snare", kol = 6.2, rzad = 0.62, od = "Rush", icon = "HexSnareTrap", name = "SNARE TRAP", stat = "SnareTrap", per = 10, max = 5,
						cap = "SLOW, MAY STUN", desc = "Snare Trap damage", engine = "sidla", klasa = "Scout", path = "Ranger" },
					{ id = "ArrowStorm", kol = 6.2, rzad = 1.62, od = "Venomous", icon = "HexArrowStorm", name = "ARROW STORM", stat = "ArrowStorm", per = 10, max = 3,
						cap = "ONCE PER FIGHT", desc = "Arrow Storm damage", engine = "ulewa_strzal", klasa = "Scout", path = "Ranger", super = true },
				},
			},
			{
				id = "Path",
				nodes = {
					{ id = "PathAssassin", kol = 2.2, rzad = -1.12, od = "Dive", icon = "HexPathAssassin", name = "ASSASSIN", stat = "Damage", per = 4, max = 1,
						cap = "+4% DAMAGE", desc = "Always on: +4% damage from every hit and skill", klasa = "Scout", path = "Assassin", fork = true },
					{ id = "Weak", kol = 3.2, rzad = -0.62, od = "PathAssassin", icon = "HexWeakSpots", name = "WEAK SPOTS", stat = "EnemyArmor", per = 5, max = 5,
						cap = "-5% ENEMY ARMOR", desc = "Enemy Armor", klasa = "Scout", path = "Assassin" },
					{ id = "Final", kol = 5.2, rzad = -0.62, od = "Weak", icon = "HexFinalStrike", name = "FINAL STRIKE", stat = "Damage", per = 10, max = 1,
						cap = "+10% DAMAGE", desc = "Always on: +10% damage and +3% crit chance", klasa = "Scout", path = "Assassin", full = true, extra = { { "CritChance", 3 } } },
					{ id = "PathRanger", kol = 2.2, rzad = 1.12, od = "Dive", icon = "HexPathRanger", name = "RANGER", stat = "MaxHp", per = 4, max = 1,
						cap = "+4% MAX HP", desc = "Always on: +4% max HP", klasa = "Scout", path = "Ranger", fork = true },
					{ id = "Swift", kol = 3.2, rzad = 1.62, od = "PathRanger", icon = "HexSwiftHands", name = "SWIFT HANDS", stat = "ManaGain", per = 2, max = 5,
						cap = "+2% MANA GAIN", desc = "Mana from every hit", klasa = "Scout", path = "Ranger" },
					{ id = "Venomous", kol = 5.2, rzad = 1.62, od = "Swift", icon = "HexVenomMaster", name = "VENOM MASTER", stat = "PoisonPower", per = 50, max = 1,
						cap = "DEADLY POISON", desc = "Always on: poison is 50% stronger and stacks 2 more times, +20% skill damage", klasa = "Scout", path = "Ranger", full = true, extra = { { "PoisonStacks", 2 }, { "SpellPower", 20 } } },
				},
			},
			-- Mag
			{
				id = "Skills",
				nodes = {
					{ id = "Fireball", kol = 1, rzad = 0, od = "Slot1", icon = "HexFireball", name = "FIREBALL", stat = "Fireball", per = 10, max = 5,
						cap = "BIG HIT AND BURN", desc = "Fireball damage", engine = "kula_ognia", klasa = "Mage" },
					{ id = "Venom", kol = 3.2, rzad = -1.62, od = "PathWarlock", icon = "HexPoisonStacks", name = "TOXIC STACKS", stat = "P_kumulowanie_trucizny", per = 1, max = 1,
						cap = "BASIC HITS POISON", desc = "Passive: basic hits can poison, poison is stronger", engine = "kumulowanie_trucizny", klasa = "Mage", path = "Warlock" },
					{ id = "Missile", kol = 4.2, rzad = -1.62, od = "Venom", icon = "HexMagicMissile", name = "MAGIC MISSILE", stat = "P_magiczny_pocisk", per = 1, max = 1,
						cap = "STRONGER BASIC HITS", desc = "Passive: stronger basic attacks", engine = "magiczny_pocisk", klasa = "Mage", path = "Warlock" },
					{ id = "Focused", kol = 5.2, rzad = -1.62, od = "Missile", icon = "HexFocusedMagic", name = "FOCUSED MAGIC", stat = "P_skupiona_magia", per = 1, max = 1,
						cap = "+15% SKILL POWER", desc = "Passive: stronger and cheaper skills", engine = "skupiona_magia", klasa = "Mage", path = "Warlock" },
					{ id = "Curse", kol = 6.2, rzad = -1.62, od = "Focused", icon = "HexDarkCurse", name = "DARK CURSE", stat = "DarkCurse", per = 10, max = 5,
						cap = "POISON, MAY BURN", desc = "Dark Curse damage", engine = "klatwa", klasa = "Mage", path = "Warlock" },
					{ id = "BlackHole", kol = 6.2, rzad = -0.62, od = "Cursed", icon = "HexBlackHole", name = "BLACK HOLE", stat = "BlackHole", per = 10, max = 3,
						cap = "ONCE PER FIGHT", desc = "Black Hole damage", engine = "czarna_dziura", klasa = "Mage", path = "Warlock", super = true },
					{ id = "Ice", kol = 3.2, rzad = 0.62, od = "PathArchmage", icon = "HexIceBolt", name = "ICE BOLT", stat = "IceBolt", per = 10, max = 5,
						cap = "HIT AND SLOW", desc = "Ice Bolt damage", engine = "lodowy_pocisk", klasa = "Mage", path = "Archmage" },
					{ id = "Barrier", kol = 4.2, rzad = 0.62, od = "Ice", icon = "HexBarrier", name = "BARRIER", stat = "Barrier", per = 10, max = 5,
						cap = "SHIELD FOR 3 TURNS", desc = "Barrier strength", engine = "bariera", klasa = "Mage", path = "Archmage" },
					{ id = "Flow", kol = 5.2, rzad = 0.62, od = "Barrier", icon = "HexManaFlow", name = "MANA FLOW", stat = "P_przeplyw_many", per = 1, max = 1,
						cap = "FASTER MANA", desc = "Passive: faster mana", engine = "przeplyw_many", klasa = "Mage", path = "Archmage" },
					{ id = "Chain", kol = 6.2, rzad = 0.62, od = "Flow", icon = "HexChainLightning", name = "CHAIN LIGHTNING", stat = "ChainLightning", per = 10, max = 5,
						cap = "HIT, MAY STUN", desc = "Chain Lightning damage", engine = "lancuch_blyskawic", klasa = "Mage", path = "Archmage" },
					{ id = "FallingStar", kol = 6.2, rzad = 1.62, od = "Storm", icon = "HexFallingStar", name = "FALLING STAR", stat = "FallingStar", per = 10, max = 3,
						cap = "ONCE PER FIGHT", desc = "Falling Star damage", engine = "spadajaca_gwiazda", klasa = "Mage", path = "Archmage", super = true },
				},
			},
			{
				id = "Path",
				nodes = {
					{ id = "PathWarlock", kol = 2.2, rzad = -1.12, od = "Fireball", icon = "HexPathWarlock", name = "WARLOCK", stat = "Damage", per = 4, max = 1,
						cap = "+4% DAMAGE", desc = "Always on: +4% damage from every hit and skill", klasa = "Mage", path = "Warlock", fork = true },
					{ id = "Dark", kol = 3.2, rzad = -0.62, od = "PathWarlock", icon = "HexDarkPower", name = "DARK POWER", stat = "Damage", per = 2.5, max = 5,
						cap = "+2.5% DAMAGE", desc = "Damage from every hit and skill", klasa = "Mage", path = "Warlock" },
					{ id = "Cursed", kol = 5.2, rzad = -0.62, od = "Dark", icon = "HexCursedFlame", name = "CURSED FLAME", stat = "BurnCrit", per = 100, max = 1,
						cap = "EVERY CRIT BURNS", desc = "Always on: every crit sets the enemy on fire, +8% damage, +5% crit chance", klasa = "Mage", path = "Warlock", full = true, extra = { { "Damage", 8 }, { "CritChance", 5 } } },
					{ id = "PathArchmage", kol = 2.2, rzad = 1.12, od = "Fireball", icon = "HexPathArchmage", name = "ARCHMAGE", stat = "MaxHp", per = 4, max = 1,
						cap = "+4% MAX HP", desc = "Always on: +4% max HP", klasa = "Mage", path = "Archmage", fork = true },
					{ id = "Well", kol = 3.2, rzad = 1.62, od = "PathArchmage", icon = "HexManaWell", name = "MANA WELL", stat = "ManaGain", per = 3, max = 5,
						cap = "+3% MANA GAIN", desc = "Mana from every hit", klasa = "Mage", path = "Archmage" },
					{ id = "Storm", kol = 5.2, rzad = 1.62, od = "Well", icon = "HexArcaneStorm", name = "ARCANE STORM", stat = "SpellPower", per = 20, max = 1,
						cap = "+20% SKILL DAMAGE", desc = "Always on: +20% skill damage, skills cost 5% less mana", klasa = "Mage", path = "Archmage", full = true, extra = { { "ManaCost", 5 } } },
				},
			},
		},
	},
	{
		id = "Player", title = "HERO", prefix = "Player_", dx = 2.6, dy = 2.5,
		root = { icon = "HexHero", name = "HERO" },
		branches = {
			{
				id = "Stats",
				nodes = {
					-- D-320 (Karol 22.12.2026): każdy heks robi w walce co innego; trzy są inne u każdej klasy (CLASS_NODES niżej).
					-- Id (klucze zapisu) i ceny po staremu. ALL STATS wymaga dwóch heksów walki na maksie.
					{ id = "Str1", kol = -1.2, rzad = -1, od = "", icon = "HexBigPaws", name = "BIG PAWS", stat = "BasicHits", per = 3, max = 5,
						cap = "+3% BASIC HITS", desc = "Basic hit damage" },
					{ id = "Con1", kol = -1.2, rzad = 1, od = "", icon = "HexCon", name = "BIG HEART", stat = "MaxHp", per = 2, max = 5,
						cap = "+2% MAX HP", desc = "Max HP" },
					{ id = "Int1", kol = -2.2, rzad = -1.5, od = "Str1", icon = "HexIronGuard", name = "IRON GUARD", stat = "BlockChance", per = 1.2, max = 5,
						cap = "+1.2% BLOCK", desc = "Block chance" },
					{ id = "Dex1", kol = -2.2, rzad = -0.5, od = "Str1", icon = "HexDex", name = "QUICK FEET", stat = "Dodge", per = 1, max = 5,
						cap = "+1% DODGE", desc = "Dodge chance" },
					{ id = "Arm1", kol = -2.2, rzad = 0.5, od = "Con1", icon = "HexThickFur", name = "THICK FUR", stat = "ArmorBonus", per = 5, max = 5,
						cap = "+5% ARMOR", desc = "Armor" },
					{ id = "Luck1", kol = -2.2, rzad = 1.66, od = "Con1", icon = "HexLuck", name = "LUCKY CLAW", stat = "CritChance", per = 1.5, max = 5,
						cap = "+1.5% CRIT", desc = "Crit chance" },
					{ id = "Str2", kol = -3.2, rzad = -0.5, od = "Dex1", icon = "HexArmorBreak", name = "ARMOR BREAK", stat = "EnemyArmor", per = 3, max = 5,
						cap = "-3% ENEMY ARMOR", desc = "Enemy Armor" },
					{ id = "Con2", kol = -3.2, rzad = 0.5, od = "Arm1", icon = "HexNineLives", name = "NINE LIVES", stat = "NineLives", per = 2, max = 5,
						cap = "+2% HEAL AT LOW HP", desc = "Once per fight, below 35% HP: heals" },
					{ id = "All", kol = -4.2, rzad = 0, od = "Str2", icon = "HexAllStats", name = "ALL STATS", stat = "AllStats", per = 1, max = 5,
						cap = "+1% ALL STATS", need = { ile = 2, branch = "Stats" } },
				},
			},
			{
				id = "Income",
				nodes = {
					-- D-276 B, D (Paweł 14.12): Rybki, XP, szansa na dodatkowy łup (atrybut DrzewkoZnalezisko, losuje kuźnia)
					{ id = "Gold1", kol = 1.2, rzad = -1, od = "", icon = "HexFish", name = "FISH LOOT I", stat = "Gold", per = 3, max = 5,
						cap = "+3% FISH" },
					{ id = "Gold2", kol = 2.2, rzad = -1.5, od = "Gold1", icon = "HexFish", name = "FISH LOOT II", stat = "Gold", per = 4, max = 5,
						cap = "+4% FISH" },
					-- D-323 (Paweł 22.12.2026: „zeby bylo cos nowego w drzewku do szczescia”): szansa na Legendary przy wykuciu,
					-- w punktach procentowych (2% → 4% na 5/5); serwer drzewka pisze atrybut gracza DrzewkoKuzni_legendary,
					-- kuźnia dolicza go do szans, a okno kuźni pokazuje wynik
					{ id = "Forge", kol = 3.2, rzad = -1.5, od = "Gold2", icon = "NodeFortTrainAnvil", name = "LUCKY FORGE", stat = "ForgeLuck", per = 0.4, max = 5,
						cap = "+0.4% LEGENDARY", desc = "Legendary chance when you forge" },
					{ id = "Loot", kol = 2.2, rzad = -0.5, od = "Gold1", icon = "KitRybka", name = "BIG CATCH", stat = "Loot", per = 2, max = 5,
						cap = "+2% FISH AND XP", desc = "Fish and XP from fights" },
					{ id = "Find", kol = 3.2, rzad = -0.5, od = "Loot", icon = "HexTreasure", name = "LUCKY FIND", stat = "Find", per = 2, max = 5,
						cap = "+2% BONUS LOOT", desc = "Chance for a bonus ingredient after a won fight" },
					{ id = "Exp1", kol = 1.2, rzad = 0.42, od = "", icon = "HexExp", name = "XP I", stat = "Exp", per = 3, max = 5,
						cap = "+3% XP" },
					{ id = "Exp2", kol = 2.2, rzad = 0.42, od = "Exp1", icon = "HexExp", name = "XP II", stat = "Exp", per = 4, max = 5,
						cap = "+4% XP" },
				},
			},
			{
				id = "Speed",
				nodes = {
					-- D-291, D-292: tempo pokazu walki (ST_BattleSpeed 0–3); przełącznik w walce i serwer potworów czytają ten atrybut
					{ id = "Speed2", kol = 1.2, rzad = 1.66, od = "", icon = "HexSpeed2", name = "BATTLE SPEED x2", stat = "BattleSpeed", per = 1, max = 1,
						cap = "WATCH FIGHTS x2", desc = "Watch fights at 2x speed" },
					{ id = "Speed3", kol = 2.2, rzad = 1.66, od = "Speed2", icon = "HexSpeed3", name = "BATTLE SPEED x3", stat = "BattleSpeed", per = 1, max = 1,
						cap = "WATCH FIGHTS x3", desc = "Watch fights at 3x speed" },
					{ id = "Speed4", kol = 3.2, rzad = 1.66, od = "Speed3", icon = "HexSpeed4", name = "BATTLE SPEED x4", stat = "BattleSpeed", per = 1, max = 1,
						cap = "WATCH FIGHTS x4", desc = "Watch fights at 4x speed" },
				},
			},
		},
	},
	{
		id = "Pets", title = "PETS", prefix = "Pets_", dx = 3.36, dy = 3.2,
		root = { icon = "HexPets", name = "PETS" },
		branches = {
			{
				id = "Eggs",
				nodes = {
					-- Karol 22.12 („-1 przycisk” i DOUBLE HATCH kosztowały tyle samo): gracz otwiera ok. 4 jajek na krainę, więc liczy się
					-- lepsze i tańsze jajko, nie szybsze otwieranie. FAST HATCH usunięty (jajko pęka po 3 kliknięciach u każdego).
					-- DOUBLE HATCH oszczędza tylko czas — za oba jajka gracz płaci.
					{ id = "Lucky", kol = 1.25, rzad = -1, od = "", icon = "HexEggLucky", name = "LUCKY EGGS", stat = "EggLuck", per = 10, max = 5,
						cap = "+10% RARE CHANCE", desc = "Chance of a Rare or better pet from every egg" },
					{ id = "Cheap", kol = 2.25, rzad = -1, od = "Lucky", icon = "HexEggDeal", name = "EGG DEAL", stat = "EggDiscount", per = 4, max = 5,
						cap = "-4% EGG PRICE", desc = "Egg price" },
					{ id = "Nest", kol = 3.25, rzad = -1, od = "Cheap", icon = "HexLuckyNest", name = "LUCKY NEST", stat = "EggNest", per = 1, max = 3,
						cap = "SURE RARE EGG", desc = "Rare or better pet for sure" },
					{ id = "Twin", kol = 4.25, rzad = -1, od = "Nest", icon = "HexTwinYolk", name = "TWIN YOLK", stat = "EggTwin", per = 4, max = 5,
						cap = "+4% SECOND PET FREE", desc = "Chance that an egg hides a second pet for free" },
					{ id = "Double", kol = 5.25, rzad = -1, od = "Twin", icon = "HexEggDouble", name = "DOUBLE HATCH", stat = "EggMulti", per = 1, max = 1,
						cap = "OPEN 2 AT ONCE", desc = "Open 2 eggs with one buy (you pay for both)" },
				},
			},
			{
				id = "Power",
				nodes = {
					{ id = "Bond", kol = 1.25, rzad = 0, od = "", icon = "HexPetBond", name = "PET BOND", stat = "PetBond", per = 8, max = 5,
						cap = "+8% PET BONUSES", desc = "Bonuses from your pets" },
					{ id = "Merge", kol = 2.25, rzad = 0, od = "Bond", icon = "HexMergeDeal", name = "MERGE DEAL", stat = "MergeDeal", per = 8, max = 5,
						cap = "-8% MERGE PRICE", desc = "Pet merge price" },
					{ id = "Slot", kol = 3.25, rzad = 0, od = "Merge", icon = "HexPetSlot", name = "THIRD PET", stat = "PetSlots", per = 1, max = 1,
						cap = "3 PETS IN YOUR TEAM", desc = "One more pet in your team" },
				},
			},
			{
				id = "Pen",
				nodes = {
					-- D-276 C, D-286: FISH FEAST = % więcej Rybek z zagrody, SLEEPY PEN = dłuższy dochód poza grą
					{ id = "Fish1", kol = 1.25, rzad = 1, od = "", icon = "HexFish", name = "FISH FEAST", stat = "FishIncome", per = 8, max = 5,
						cap = "+8% PEN FISH", desc = "Fish per second from the Pet Pen" },
					{ id = "Nap", kol = 2.25, rzad = 1, od = "Fish1", icon = "HexPetPen", name = "SLEEPY PEN", stat = "PenNap", per = 2, max = 3,
						cap = "+2 h WHILE AWAY", desc = "+2 h of Pet Pen fish while you are away (base 4 h, max 10 h)" },
					{ id = "Bag1", kol = 3.25, rzad = 1, od = "Nap", icon = "HexPetBag", name = "PET BAG", stat = "PetStorage", per = 10, max = 5,
						cap = "+10 PET STORAGE", desc = "+10 pet storage" },
				},
			},
		},
	},
}

-- pola (tabliczki) pod heksami: zakres kolumn i rzędów, napis (w lewym górnym rogu), kolor kafli, gora = dodatkowy
-- margines na napis, gdy pod nim od razu leży heks; pola ścieżek dokłada zones() z PATHS
local ZONES: { [string]: { any } } = {
	Class = {
		{ id = "Basics", title = "", tile = "Zloty", k0 = 0, r0 = -1.62, k1 = 1, r1 = 1.62 },
	},
	Player = {
		{ id = "Stats", title = "FIGHT", tile = "Niebieski", k0 = -4.2, r0 = -1.5, k1 = -1.2, r1 = 1.66 },
		{ id = "Income", title = "LOOT", tile = "Zielony", k0 = 1.2, r0 = -1.5, k1 = 3.2, r1 = 0.42 },
		{ id = "Speed", title = "BATTLE SPEED", gora = 30, tile = "Fioletowy", k0 = 1.2, r0 = 1.66, k1 = 3.2, r1 = 1.66 },
	},
	Pets = {
		{ id = "Eggs", title = "EGGS", gora = 40, tile = "Fioletowy", k0 = 1.25, r0 = -1, k1 = 5.25, r1 = -1 },
		{ id = "Power", title = "PET TEAM", gora = 40, tile = "Niebieski", k0 = 1.25, r0 = 0, k1 = 3.25, r1 = 0 },
		{ id = "Pen", title = "PET PEN", gora = 40, tile = "Zielony", k0 = 1.25, r0 = 1, k1 = 3.25, r1 = 1 },
	},
}
local PATH_ROWS = { { -1.62, -0.62 }, { 0.62, 1.62 } } -- rzędy pasa pierwszej i drugiej ścieżki
local TILES = { Stats = "Niebieski", Income = "Zielony", Speed = "Fioletowy", Eggs = "Fioletowy", Power = "Niebieski",
	Pen = "Zielony", Skills = "Zloty", Path = "Zloty" }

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
type ClassNode = { icon: string, name: string, stat: string, per: number, cap: string, desc: string }
SkillTreeData.CLASS_NODES = {
	Scout = {
		Player_Int1 = { icon = "HexDeadlyAim", name = "DEADLY AIM", stat = "CritDamage", per = 5, cap = "+5% CRIT DAMAGE", desc = "Crit damage" },
		Player_Str2 = { icon = "HexQuickDraw", name = "QUICK DRAW", stat = "StartMana", per = 8, cap = "+8 START MANA",
			desc = "Mana at the start of a fight" },
	},
	Mage = {
		Player_Str1 = { icon = "HexSpellPower", name = "SPELL POWER", stat = "SpellPower", per = 3, cap = "+3% SKILL DAMAGE",
			desc = "Skill damage" },
		Player_Int1 = { icon = "HexManaSpark", name = "MANA SPARK", stat = "StartMana", per = 5, cap = "+5 START MANA",
			desc = "Mana at the start of a fight" },
		Player_Str2 = { icon = "HexCheapSpells", name = "CHEAP SPELLS", stat = "ManaCost", per = 2, cap = "-2% MANA COST",
			desc = "Skill mana cost" },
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
	-- ścieżki klas (Karol 22.12)
	Damage = { mod = "cios", mnoznik = 0.01 }, -- wszystkie obrażenia: zwykły cios i umiejętności
	ManaGain = { mod = "zysk_many", mnoznik = 0.01 },
	PoisonPower = { mod = "sila_trucizny", mnoznik = 0.01 },
	PoisonStacks = { mod = "stosy_trucizny", mnoznik = 1 },
	BurnCrit = { mod = "podpalenie_kryt", mnoznik = 0.01 },
} :: { [string]: { mod: string, mnoznik: number } }
SkillTreeData.LIFE_THRESHOLD = 0.35 -- NINE LIVES: poniżej tego ułamka życia (opis węzła mówi „below 35% HP”)

-- SHIELD BLOCK i WAR CRY: modyfikatory pasywki silnika na poziomie 1 (swiat/stan_gracza/zrodla/DaneStanu.luau →
-- pasywki_silnika mur_tarczy / furia, src/server/Walka/Dane.luau); w opisie × (1 + per% × (poziom − 1)) — D-276 A.
-- Zmiana liczb w silniku = zmiana tutaj (opis ma mówić prawdę).
local BAZA_SKILLI = {
	ShieldBlock = { { v = 4.2, co = "block chance" }, { v = 15.7, co = "Armor" } },
	WarCry = { { v = 13, co = "basic attack damage" } },
}

-- umiejętności, których liczby są już w opisie drzewka (karta nie powtarza linii z Shared.SkilleDane)
SkillTreeData.NUMBERS_IN_TEXT = { ShieldBlock = true, WarCry = true }

-- statystyki, których węzeł obniża wartość (opis z minusem): EGG DEAL = taniej jajko
local MINUS = { EggDiscount = true, EnemyArmor = true, ManaCost = true, MergeDeal = true }

-- statystyki liczone w sztukach, nie w procentach: opis węzła mówi wszystko
local COUNTS = { SkillSlots = true, PetSlots = true, PenSlots = true, EggMulti = true,
	PetStorage = true, PenNap = true, BothPaths = true, -- PenNap: D-286 (godziny, nie %)
	BattleSpeed = true } -- D-291: tempo walki (×2 / ×3 / ×4), sam opis węzła

-- D-287, agent Karola 16.12: węzły z dodatkowym warunkiem — atrybut gracza musi być true (ustawia go serwer gry).
-- Bez warunku węzeł jest zablokowany jak przy niekupionym rodzicu; `hint` = podpowiedź w oknie drzewka.
-- Karol 16.12 (D-292): drzewko rozciągnięte na docelowe 12 krain — warunek postępu: pokonany Strażnik krainy
-- (atrybut zapisu postępu = true) albo poziom gracza (`min`: atrybut liczbowy >= min). `short` = napis na heksie zamiast
-- ceny, dopóki warunek nie jest spełniony. Kupione wcześniej węzły zostają (warunek dotyczy tylko nowych zakupów).
-- Plan na krainy 5–12: B&C/Gra/Drzewko umiejętności postaci.md, sekcja „Drzewko na 12 krain (D-292)”.
export type Req = { attr: string, hint: string, short: string, min: number? }
local BOSS_LASU = { attr = "PokonalStraznikaLasu", hint = "BEAT THE FOREST GUARDIAN", short = "FOREST BOSS" }
local BOSS_BAGNA = { attr = "PokonalStraznikaBagna", hint = "BEAT THE SWAMP GUARDIAN", short = "SWAMP BOSS" }
local BOSS_PUSTYNI = { attr = "PokonalStraznikaPustyni", hint = "BEAT THE DESERT GUARDIAN", short = "DESERT BOSS" }
local BOSS_DZUNGLI = { attr = "PokonalStraznikaDzungli", hint = "BEAT THE JUNGLE GUARDIAN", short = "JUNGLE BOSS" }
local BOSS_GOR = { attr = "PokonalStraznikaGor", hint = "BEAT THE MOUNTAINS GUARDIAN", short = "PEAK BOSS" }
local function poziom(n: number): Req
	return { attr = "Level", min = n, hint = "REACH LEVEL " .. n, short = "LV " .. n }
end
local REQUIRES: { [string]: Req } = {
	-- przyspieszenie walk (D-291) później: ×2 po Bagnie, ×3 po Dżungli, ×4 pod koniec czwartej krainy
	Player_Speed2 = BOSS_BAGNA,
	Player_Speed3 = BOSS_DZUNGLI,
	Player_Speed4 = poziom(40),
	-- drugi slot umiejętności po Bagnie (D-320, Karol 22.12; dawniej po Dżungli — przez trzy krainy kupiona pasywka leżała
	-- nieużywana), trzeci po Strażniku Pustyni (Karol 22.12: gra ma na start 6 krain; dawniej poziom 60, czyli to samo
	-- miejsce gry, ale szybki gracz czekał na poziom)
	Player_Slot2 = BOSS_BAGNA,
	Player_Slot3 = BOSS_PUSTYNI,
	-- dalsze pierścienie statystyk i łupu z poziomem
	Player_Str2 = poziom(15),
	Player_Con2 = poziom(15),
	Player_Find = poziom(20),
	Player_Forge = poziom(10), -- D-323: po Lesie, gdy zaczyna się kucie z Bagna
	Player_All = poziom(30),
	-- ścieżki klasy po Strażniku Lasu (Karol 22.12): najpierw gracz poznaje klasę, potem wybiera
	Player_PathBerserker = BOSS_LASU,
	Player_PathPaladin = BOSS_LASU,
	Player_PathAssassin = BOSS_LASU,
	Player_PathRanger = BOSS_LASU,
	Player_PathWarlock = BOSS_LASU,
	Player_PathArchmage = BOSS_LASU,
	-- druga umiejętność ścieżki po Bagnie (razem ze SLOTEM II), trzecia po Dżungli — do 22.12 gracz miał wszystkie po
	-- ok. 4 godzinach z 15 (tools/walka/drzewko_dlugosc.py)
	Player_Cry = BOSS_BAGNA,
	Player_Block = BOSS_BAGNA,
	Player_Eye = BOSS_BAGNA,
	Player_Agility = BOSS_BAGNA,
	Player_Missile = BOSS_BAGNA,
	Player_Barrier = BOSS_BAGNA,
	Player_Render = BOSS_DZUNGLI,
	Player_Colossus = BOSS_DZUNGLI,
	Player_Flurry = BOSS_DZUNGLI,
	Player_Rush = BOSS_DZUNGLI,
	Player_Focused = BOSS_DZUNGLI,
	Player_Flow = BOSS_DZUNGLI,
	-- D-325: czwarta umiejętność ścieżki na Góry, super-umiejętność w połowie Gór (poziomy 65–85), obie ścieżki po Górach
	Player_Claws = BOSS_PUSTYNI,
	Player_Bash = BOSS_PUSTYNI,
	Player_Shadow = BOSS_PUSTYNI,
	Player_Snare = BOSS_PUSTYNI,
	Player_Curse = BOSS_PUSTYNI,
	Player_Chain = BOSS_PUSTYNI,
	Player_SkyBlade = poziom(70),
	Player_SunHammer = poziom(70),
	Player_Dance = poziom(70),
	Player_ArrowStorm = poziom(70),
	Player_BlackHole = poziom(70),
	Player_FallingStar = poziom(70),
	Player_Both = BOSS_GOR,
	-- trzeci pet w drużynie po Dżungli; magazyn: nikt nie zbiera 50 petów w pierwszych krainach (ok. 4 jajek na krainę)
	Pets_Slot = BOSS_DZUNGLI,
	Pets_Bag1 = poziom(40),
}

-- Karol 16.12 (D-292): ceny węzłów specjalnych w Diamentach za poziom (cena poziomu n = PRICE × n); reszta węzłów
-- po staremu (10 + 5 × odległość od środka) × n. Dochód Diamentów: ok. 250–300 na krainę (notatka drzewka).
local PRICE: { [string]: number } = {
	Player_Speed2 = 60,
	Player_Speed3 = 120,
	Player_Speed4 = 200,
	Player_Slot2 = 150,
	Player_Slot3 = 300,
	Player_Both = 300,
	-- pety (Karol 22.12, „lepiej zbalansuj wszystko”): moc jajka tania na start, DOUBLE HATCH droższy, bo tylko wygodny
	Pets_Lucky = 15,
	Pets_Cheap = 20,
	Pets_Nest = 40,
	Pets_Twin = 20,
	Pets_Double = 60,
	Pets_Bond = 20,
	Pets_Merge = 15,
	Pets_Slot = 150,
	Pets_Fish1 = 15,
	Pets_Nap = 20,
	Pets_Bag1 = 40,
}
-- ścieżki: heks startowy, umiejętność z poziomami, pasywka (jeden poziom — działa od razu w pełni), mistrzostwo, moc
-- końcowa; D-325: późna = czwarta umiejętność (po Pustyni), super = super-umiejętność
local PRICE_PATH = { fork = 40, skill = 25, passive = 75, mastery = 30, final = 150, late = 50, super = 100 }

-- Pety: magazyn (D-203) — wartość bazowa, do której dolicza się drzewko; LUCKY NEST: co które jajko jest pewne
SkillTreeData.PET_STORAGE_BASE = 50
SkillTreeData.EGG_NEST = { 8, 6, 5 } -- poziom węzła → co które jajko daje na pewno Rzadkiego albo lepszego peta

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

local SIATKA: { [string]: { dx: number, dy: number } } = {}
for _, tab in ipairs(TABS) do
	table.insert(SkillTreeData.Tabs, { id = tab.id, title = tab.title })
	SIATKA[tab.id] = { dx = tab.dx, dy = tab.dy }
	local order = {}
	if tab.root then
		local rootId = tab.prefix .. "Root"
		SkillTreeData.Nodes[rootId] = {
			id = rootId, tab = tab.id, branch = nil, parent = nil, x = 0, y = 0, depth = 0,
			icon = tab.root.icon, name = tab.root.name, stat = nil, per = 0, max = 1, tile = "Zloty",
			desc = "Unlocks the " .. tab.title .. " tree",
		}
		table.insert(order, rootId)
	end
	for _, br in ipairs(tab.branches) do
		for _, n in ipairs(br.nodes) do
			local d: any = n
			local id = tab.prefix .. d.id
			assert(SkillTreeData.Nodes[id] == nil, "powtórzone id węzła: " .. id)
			local kolor = TILES[br.id]
			if d.path then
				for _, sc in ipairs(SkillTreeData.PATHS[d.klasa]) do
					if sc.id == d.path then
						kolor = sc.tile
					end
				end
			end
			SkillTreeData.Nodes[id] = {
				id = id, tab = tab.id, branch = br.id,
				parent = tab.prefix .. (if d.od == "" then "Root" else d.od),
				x = d.kol * tab.dx, y = d.rzad * tab.dy, depth = 0,
				icon = d.icon, name = d.name, cap = d.cap, stat = d.stat, per = d.per, max = d.max, extra = d.extra,
				label = LABELS[d.stat], desc = d.desc, soon = d.soon == true, hidden = d.hidden == true, engine = d.engine,
				klasa = d.klasa, path = d.path, fork = d.fork == true, full = d.full == true, super = d.super == true, both = d.both == true,
				need = d.need, tile = kolor,
			}
			table.insert(order, id)
		end
	end
	SkillTreeData.Order[tab.id] = order
end
-- głębokość = długość drogi do korzenia; rodzic musi istnieć, a węzeł ścieżki nie może wisieć na drugiej ścieżce
for id, node in pairs(SkillTreeData.Nodes) do
	local d, p = 0, node.parent
	while p do
		local r = SkillTreeData.Nodes[p]
		assert(r, "brak rodzica węzła " .. id)
		assert(not (node.path and r.path and node.path ~= r.path), "węzeł na cudzej ścieżce: " .. id)
		d = d + 1
		p = r.parent
	end
	node.depth = d
end

-- cena kolejnego poziomu (poziom = obecny + 1) w Diamentach
function SkillTreeData.cost(node: Node, nextLevel: number): number
	if node.depth == 0 then
		return SkillTreeData.ROOT_COST
	end
	local cena = PRICE[node.id]
	if node.path and not cena then
		cena = if node.fork then PRICE_PATH.fork
			elseif node.full then PRICE_PATH.final
			elseif node.branch == "Path" then PRICE_PATH.mastery
			elseif node.super then PRICE_PATH.super
			elseif REQUIRES[node.id] == BOSS_PUSTYNI then PRICE_PATH.late
			elseif node.max > 1 then PRICE_PATH.skill
			else PRICE_PATH.passive
	end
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
	if node.depth == 0 or not stat or COUNTS[stat] or string.sub(stat, 1, 2) == "P_"
		or (node.branch == "Path" and node.max == 1) then -- start i moc końcowa ścieżki: cały opis w `desc`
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
	elseif stat == "EggNest" then
		return level > 0 and string.format("every %dth egg", SkillTreeData.EGG_NEST[level]) or nil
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
	local wartosc = SkillTreeData.valueText(node, math.max(level, 1))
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
	elseif stat == "EggNest" then
		s = string.format("%s in every %dth, %dth or %dth egg", node.desc or "", SkillTreeData.EGG_NEST[1],
			SkillTreeData.EGG_NEST[2], SkillTreeData.EGG_NEST[3])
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

-- ścieżki klasy otwarte przez gracza (id z PATHS, kolejność PATHS); `klasa` = atrybut Class
function SkillTreeData.ownedPaths(levels: { [string]: number }, klasa: any): { string }
	local w = {}
	for _, sc in ipairs(SkillTreeData.PATHS[klasa] or {}) do
		if (levels["Player_Path" .. sc.id] or 0) >= 1 then
			table.insert(w, sc.id)
		end
	end
	return w
end

-- ścieżka, której heksy stałe teraz działają: wybór gracza (`wybor` = atrybut SkillPath), a gdy go nie ma albo ścieżka
-- nie jest otwarta — pierwsza otwarta; nil = żadna nie jest otwarta; BOTH = heks TWO PATHS kupiony i obie otwarte
SkillTreeData.BOTH = "Both"
function SkillTreeData.activePath(levels: { [string]: number }, klasa: any, wybor: any): string?
	local moje = SkillTreeData.ownedPaths(levels, klasa)
	if #moje > 1 and (levels.Player_Both or 0) >= 1 then
		return SkillTreeData.BOTH
	end
	for _, id in ipairs(moje) do
		if id == wybor then
			return id
		end
	end
	return moje[1]
end

-- heks stały nieaktywnej ścieżki: kupiony, ale czeka na przełączenie (umiejętności ścieżek działają zawsze)
function SkillTreeData.isIdle(node: Node, aktywna: string?): boolean
	return node.path ~= nil and node.branch == "Path" and aktywna ~= SkillTreeData.BOTH and node.path ~= aktywna
end

-- ile innych węzłów gałęzi jest na maksie (warunek `need`)
local function pelnych(node: Node, levels: { [string]: number }): number
	local ile = 0
	for id, n in pairs(SkillTreeData.Nodes) do
		if n.branch == node.need.branch and id ~= node.id and (levels[id] or 0) >= n.max then
			ile = ile + 1
		end
	end
	return ile
end

-- czy gracz otworzył obie ścieżki którejś klasy (warunek heksa TWO PATHS)
local function obieSciezki(levels: { [string]: number }): boolean
	for klasa in pairs(SkillTreeData.PATHS) do
		if #SkillTreeData.ownedPaths(levels, klasa) > 1 then
			return true
		end
	end
	return false
end

-- dostępny = już kupiony (dalsze poziomy) albo: rodzic kupiony (`full`: na maksie) i `need` spełnione.
-- Warunki postępu (Strażnik, poziom gracza) sprawdza osobno reqMet.
function SkillTreeData.isAvailable(node: Node, levels: { [string]: number }): boolean
	if (levels[node.id] or 0) >= 1 then
		return true
	end
	if node.parent then
		local p = SkillTreeData.Nodes[node.parent]
		if (levels[node.parent] or 0) < (if node.full then p.max else 1) then
			return false
		end
	end
	if node.both and not obieSciezki(levels) then
		return false
	end
	return node.need == nil or pelnych(node, levels) >= node.need.ile
end

-- czego brakuje, żeby węzeł był dostępny: podpowiedź na kartę i krótki napis na heks; nil = niczego
function SkillTreeData.missing(node: Node, levels: { [string]: number }, klasa: any): (string?, string?)
	if SkillTreeData.isAvailable(node, levels) then
		return nil, nil
	end
	if node.parent then
		local p = SkillTreeData.forPlayer(SkillTreeData.Nodes[node.parent], klasa)
		local jest = levels[node.parent] or 0
		if node.full and jest < p.max then
			return string.format("MAX OUT %s (%d/%d)", p.name, jest, p.max), "LOCKED"
		elseif jest < 1 then
			return "FIRST UNLOCK " .. p.name, "LOCKED"
		end
	end
	if node.both then
		return "UNLOCK BOTH PATHS FIRST", "LOCKED"
	end
	return string.format("MAX OUT %d FIGHT HEXES (%d/%d)", node.need.ile, pelnych(node, levels), node.need.ile), "LOCKED"
end

-- tabliczki zakładki dla klasy: { id, title, sub, tile, path, x0, y0, x1, y1 } — środki skrajnych heksów (jednostki jak
-- node.x, node.y); klient dodaje margines na kafel i napis
function SkillTreeData.zones(tabId: string, klasa: any): { any }
	local s = SIATKA[tabId]
	local w = {}
	local function dodaj(z: any)
		table.insert(w, { id = z.id, title = z.title, sub = z.sub, tile = z.tile, path = z.path, gora = z.gora or 0,
			x0 = z.k0 * s.dx, y0 = z.r0 * s.dy, x1 = z.k1 * s.dx, y1 = z.r1 * s.dy })
	end
	for _, z in ipairs(ZONES[tabId] or {}) do
		dodaj(z)
	end
	if tabId == "Class" then
		for i, sc in ipairs(SkillTreeData.PATHS[klasa] or {}) do
			dodaj({ id = sc.id, title = sc.name, sub = sc.sub, tile = sc.tile, path = sc.id, k0 = 2.2, r0 = PATH_ROWS[i][1],
				k1 = 6.2, r1 = PATH_ROWS[i][2] })
		end
		dodaj({ id = "Both", title = "", tile = "Zloty", k0 = 7.3, r0 = 0, k1 = 7.3, r1 = 0 }) -- D-325: TWO PATHS
	end
	return w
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
-- Karol 22.12: `wybor` (atrybut SkillPath) — heksy stałe ścieżek liczą się tylko z aktywnej (activePath)
function SkillTreeData.sums(levels: { [string]: number }, klasa: any?, wybor: any?): { [string]: number }
	local sums: { [string]: number } = {}
	local aktywna = SkillTreeData.activePath(levels, klasa, wybor)
	for id, lvl in pairs(levels) do
		local surowy = SkillTreeData.Nodes[id]
		local node = surowy and SkillTreeData.forPlayer(surowy, klasa)
		if node and node.stat and not node.soon and not node.hidden and type(lvl) == "number" and lvl > 0
			and (klasa == nil or node.klasa == nil or node.klasa == klasa) -- ścieżka innej klasy nie działa
			and (klasa == nil or not SkillTreeData.isIdle(node, aktywna)) then
			local ranga = math.min(math.floor(lvl), node.max)
			local stat = node.stat :: string
			sums[stat] = (sums[stat] or 0) + node.per * ranga
			for _, e in ipairs(node.extra or {}) do
				sums[e[1]] = (sums[e[1]] or 0) + e[2] * ranga
			end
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

-- Przebudowa 22.12.2026: węzły, które zniknęły albo leżą teraz za wyborem ścieżki — stary zapis oddaje za nie Diamenty
-- (cena poziomu n = wartość × n, jak przy zakupie). Serwer robi to raz (wersja zapisu drzewka).
SkillTreeData.SAVE_VERSION = 2
SkillTreeData.REFUND = {
	Player_Block = 20, Player_Crush = 20, Player_Stone = 25, Player_Cry = 25, Player_Colossus = 25, Player_Render = 25,
	Player_Agility = 20, Player_Poison = 20, Player_Focus = 25, Player_Eye = 25, Player_Rush = 25, Player_Flurry = 25,
	Player_Flow = 20, Player_Ice = 20, Player_Barrier = 25, Player_Venom = 25, Player_Focused = 25, Player_Missile = 25,
	Pets_Fast = 15, Pets_Triple = 20, Pets_Auto = 20, Pets_House = 20, Pets_Bag2 = 60,
} :: { [string]: number }

-- stare poziomy → ile Diamentów wraca i które węzły znikają z zapisu
function SkillTreeData.refund(stare: { [string]: any }): (number, { string })
	local suma, ids = 0, {}
	for id, cena in pairs(SkillTreeData.REFUND) do
		local lvl = stare[id]
		if type(lvl) == "number" and lvl >= 1 and lvl <= 10 then
			for n = 1, math.floor(lvl) do
				suma = suma + cena * n
			end
			table.insert(ids, id)
		end
	end
	return suma, ids
end

return SkillTreeData
