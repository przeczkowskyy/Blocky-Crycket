--!strict
-- Klasy postaci i scena wyboru klasy (ReplicatedStorage.Shared.ClassData) — wspólne dla serwera i klienta.
-- Klasy: D-054 (Wojownik, Zwiadowca, Mag). Paski statystyk na ekranie wyboru = profil klasy wg Pawła (17.11.2026):
-- Wojownik STR/CON/ARMOR, Zwiadowca DEX + LUCK, Mag INT + LUCK (pasek pełny przy BAR_FULL). To opis klasy na
-- ekranie. UWAGA: pakiet Karola swiat/stan_gracza rozdaje z tych liczb startowe punkty (procent puli) — każda
-- klasa musi sumować się do 100 (inaczej StanGracza odrzuca rozkład: „suma_nie_100”).
-- Scena 3D: swiat/wybor_klasy_jasna/generuj.py (kontener Workspace/WyborKlasy; od 10.12.2026 jasna sala). Projekt: B&C/UI/Selektor bohatera.md.

local ClassData = {}

export type Class = {
	id: string,
	name: string,
	subtitle: string,
	emblem: string, -- nazwa grafiki w Shared.ClassSelectIcons
	model: string, -- nazwa modelu w ReplicatedStorage.WyborKlasyModele
	stats: { number }, -- STR, CON, INT, DEX, LUCK, ARMOR (pasek pełny przy BAR_FULL)
	color: { Color3 }, -- kolor klasy: góra i dół gradientu pasków, nazwa klasy (Paweł 17.11)
	weapon: string, -- broń startowa: id w Shared.Items (slot broni po wyborze klasy) i model
	--                 ReplicatedStorage.WyborKlasyModele.Weapon_<id klasy> w dłoni figury na ekranie rasy (Paweł 18.11)
}

ClassData.Classes = {
	{ id = "Warrior", name = "WARRIOR", subtitle = "SHIELD & SWORD", emblem = "CsEmblemWarrior", model = "Warrior",
		stats = { 25, 27, 6, 9, 9, 24 }, color = { Color3.fromRGB(120, 196, 255), Color3.fromRGB(38, 110, 230) }, weapon = "StarterClub" },
	{ id = "Scout", name = "SCOUT", subtitle = "BOW & DAGGER", emblem = "CsEmblemScout", model = "Scout",
		stats = { 15, 19, 9, 26, 21, 10 }, color = { Color3.fromRGB(150, 240, 110), Color3.fromRGB(44, 168, 64) }, weapon = "StarterSlingshot" },
	{ id = "Mage", name = "MAGE", subtitle = "STAFF & SPELLS", emblem = "CsEmblemMage", model = "Mage",
		stats = { 9, 14, 32, 13, 25, 7 }, color = { Color3.fromRGB(214, 150, 255), Color3.fromRGB(128, 58, 214) }, weapon = "StarterStaff" },
} :: { Class }

ClassData.BAR_FULL = 32 -- najwyższa wartość w profilach (INT Maga) = pełny pasek

function ClassData.byId(id: string): Class?
	for _, c in ipairs(ClassData.Classes) do
		if c.id == id then
			return c
		end
	end
	return nil
end

-- scena (układ świata Studio; musi zgadzać się z swiat/wybor_klasy_jasna/generuj.py: PRZESUNIECIE, podest i kamera ze starej sali)
ClassData.Scene = {
	center = Vector3.new(0, 400 + 2.15, 4000), -- środek blatu podestu
	ringRadius = 5.3, -- koło postaci
	sideTurn = 0.3, -- boczni bohaterowie obróceni ku środkowi (ułamek kąta na kole)
	camPos = Vector3.new(0, 407.5, 4021),
	camLook = Vector3.new(0, 405.5, 3997),
	fov = 50,
	parallax = 0.55, -- o ile studów kamera odsuwa się za myszką (głębia sali); 0 = wyłączone
	-- nastrój sali. Od 10.12.2026 jasna sala w dzień (Paweł: „zamieniamy starą salkę”, makieta 18): oświetlenie miejsca
	-- zostaje (ambient i światło otoczenia nil = bez zmian), wyłączone są tylko mgła i Bloom miejsca, delikatny kolor.
	-- Ustawiany tylko u gracza i tylko na czas ekranu (po PLAY wraca światło miejsca). Nocny nastrój starej sali (do
	-- 10.12): ambient 62,54,88, envDiffuse/envSpecular 0, kontrast 0.1, nasycenie 0.12, ekspozycja −0.3.
	mood = {
		ambient = nil :: Color3?,
		envDiffuse = nil :: number?,
		envSpecular = nil :: number?,
		tint = Color3.fromRGB(255, 251, 246),
		contrast = 0.04,
		saturation = 0.1,
		exposure = 0,
		-- poświata (Paweł 24.11: „żeby światła tak strasznie się nie glowowały”): własny Bloom słaby i tylko na
		-- najjaśniejszych punktach, a Bloom miejsca (Lighting.Bloom, Intensity 1) wyłączony na czas ekranu
		bloomIntensity = 0.1,
		bloomSize = 16,
		bloomThreshold = 2.2,
		hidePlaceBloom = true,
	},
}

return ClassData
