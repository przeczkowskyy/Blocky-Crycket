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
					{ "Str1", -1, 0, "", "HexStr", "STRENGTH I", "Strength", 2, 5 },
					{ "Con1", -1, 1, "", "HexCon", "CONSTITUTION I", "Constitution", 2, 5 },
					{ "Int1", -1, -1, "Str1", "HexInt", "INTELLIGENCE I", "Intelligence", 2, 5 },
					{ "Dex1", -2, 0, "Str1", "HexDex", "DEXTERITY I", "Dexterity", 2, 5 },
					{ "Arm1", -2, 1, "Con1", "HexArmor", "ARMOR I", "Armor", 2, 5 },
					{ "Luck1", -2, 2, "Con1", "HexLuck", "LUCK I", "Luck", 2, 5 },
					{ "Str2", -3, 1, "Dex1", "HexStr", "STRENGTH II", "Strength", 3, 5 },
					{ "Con2", -3, 2, "Arm1", "HexCon", "CONSTITUTION II", "Constitution", 3, 5 },
					{ "All", -4, 2, "Str2", "HexAllStats", "ALL STATS", "AllStats", 1, 5 },
				},
			},
			{
				id = "Income",
				nodes = {
					{ "Gold1", 1, -1, "", "HexGold", "GOLD I", "Gold", 3, 5 },
					{ "Exp1", 1, 0, "", "HexExp", "EXP I", "Exp", 3, 5 },
					{ "Loot", 2, -1, "Gold1", "HexTreasure", "TREASURE", "Loot", 2, 5, "Gold and EXP from fights" },
					{ "Gold2", 2, -2, "Gold1", "HexGold", "GOLD II", "Gold", 4, 5 },
					{ "Exp2", 2, 0, "Exp1", "HexExp", "EXP II", "Exp", 4, 5 },
				},
			},
			{
				id = "Skills", -- nazwa gałęzi czytana przez SkillSloty.server (umiejętności gracza)
				nodes = {
					{ "Slot1", 0, 1, "", "HexSkillSlot", "SKILL SLOT I", "SkillSlots", 1, 1, "Unlocks a combat skill slot" },
					{ "Slash", 0, 2, "Slot1", "HexPowerSlash", "POWER SLASH", "PowerSlash", 10, 5, "Power Slash damage" },
					{ "Block", 1, 1, "Slot1", "HexShieldBlock", "SHIELD BLOCK", "ShieldBlock", 2, 5, "Shield block chance" },
					{ "Crush", -1, 2, "Slot1", "HexCrushingBlow", "CRUSHING BLOW", "CrushingBlow", 10, 5, "Crushing Blow damage" },
					{ "Slot2", 0, 3, "Slash", "HexSkillSlot", "SKILL SLOT II", "SkillSlots", 1, 1, "Unlocks a combat skill slot" },
					{ "Stone", 1, 2, "Block", "HexStoneSkin", "STONE SKIN", "StoneSkin", 10, 5, "Stone Skin shield strength" },
					{ "Cry", -1, 3, "Crush", "HexWarCry", "WAR CRY", "WarCry", 5, 5, "War Cry damage boost" },
					{ "Slot3", 0, 4, "Slot2", "HexSkillSlot", "SKILL SLOT III", "SkillSlots", 1, 1, "Unlocks a combat skill slot" },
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
					{ "Triple", 2, 0, "Double", "HexEggTriple", "TRIPLE HATCH", "EggMulti", 1, 1, "Open 3 eggs with one buy" },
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
					{ "Fish1", 0, 1, "", "HexFish", "FISH FEAST", "FishIncome", 5, 5, "Fish per second from the Pet Pen", true },
					{ "Cheap", 0, 2, "Fish1", "HexEggDeal", "EGG DEAL", "EggDiscount", 2, 5, "Cheaper eggs", true },
				},
			},
		},
	},
}

-- czytelne nazwy statystyk do opisu „+2% Strength”
local LABELS = {
	Strength = "Strength", Constitution = "Constitution", Armor = "Armor", Dexterity = "Dexterity",
	Luck = "Luck", Intelligence = "Intelligence", AllStats = "all stats", Gold = "Gold from fights",
	Exp = "EXP from fights",
}

-- statystyki liczone w sztukach, nie w procentach: opis węzła mówi wszystko
local COUNTS = { SkillSlots = true, PetSlots = true, PenSlots = true, EggMulti = true, EggSpeed = true,
	PetStorage = true, EggAuto = true }

-- Pety: magazyn (D-203) i kliknięcia otwierające jajo — wartości bazowe, do których dolicza się drzewko.
SkillTreeData.PET_STORAGE_BASE = 50
SkillTreeData.EGG_CLICKS_BASE = 5
SkillTreeData.EGG_CLICKS_MIN = 2

SkillTreeData.HiddenTabs = {} :: { [string]: boolean } -- zakładka w danych, ale wyłączona (dziś żadna)
SkillTreeData.ROOT_COST = 10 -- Diamenty za węzeł startowy zakładki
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
	local order, cells = {}, {}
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
			assert(cells[key] == nil, "dwa węzły w jednym heksie: " .. id)
			assert(SkillTreeData.Nodes[id] == nil, "powtórzone id węzła: " .. id)
			local stat = n[7]
			SkillTreeData.Nodes[id] = {
				id = id, tab = tab.id, branch = br.id,
				parent = if n[4] == "" then rootId else tab.id .. "_" .. n[4],
				q = q, r = r, x = 1.5 * q, y = SQRT3 * (r + q / 2), depth = hexDistance(q, r),
				icon = n[5], name = n[6], stat = stat, per = n[8], max = n[9],
				label = LABELS[stat], desc = n[10], soon = n[11] == true,
			}
			cells[key] = id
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
	return (10 + 5 * node.depth) * nextLevel
end

-- opis efektu: „+2% Strength per level” / opis specjalny
function SkillTreeData.describe(node: Node, level: number): string
	if node.depth == 0 or (node.stat and COUNTS[node.stat]) then
		return node.desc or ""
	end
	local s = if node.desc
		then string.format("%s: +%d%% per level", node.desc, node.per)
		else string.format("+%d%% %s per level", node.per, node.label or node.stat or "")
	if level > 0 then
		s ..= string.format("  ·  now +%d%%", node.per * level)
	end
	return s
end

-- dostępny = rodzic kupiony (węzeł startowy zawsze dostępny)
function SkillTreeData.isAvailable(node: Node, levels: { [string]: number }): boolean
	return node.parent == nil or (levels[node.parent] or 0) >= 1
end

-- suma premii z poziomów: { [stat] = wartość } (procenty albo sztuki — jak w danych węzła)
function SkillTreeData.sums(levels: { [string]: number }): { [string]: number }
	local sums: { [string]: number } = {}
	for id, lvl in pairs(levels) do
		local node = SkillTreeData.Nodes[id]
		if node and node.stat and not node.soon and type(lvl) == "number" and lvl > 0 then
			sums[node.stat] = (sums[node.stat] or 0) + node.per * math.min(lvl, node.max)
		end
	end
	return sums
end

return SkillTreeData
