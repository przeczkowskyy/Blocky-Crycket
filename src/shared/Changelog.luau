--!strict
--[[
	Changelog — lista zmian pokazywana graczowi w oknie opcji (zakładka CHANGELOG; D-312, Paweł 20.12.2026: wpisy pisze
	agent przy każdej publikacji gry).

	NOWY WPIS ZAWSZE NA GÓRZE. `id` musi być nowy i niepowtarzalny (data + słowo) — po nim gra poznaje, że gracz jeszcze
	nie widział wpisu, i sama otwiera okno po wejściu. Teksty po angielsku, krótko: tytuł do ok. 28 znaków, najwyżej
	5 punktów po ok. 60 znaków (telefon). Poprawka literówki w starym wpisie nie wymaga nowego id.
]]
return {
	{
		id = "2027-01-01-duels",
		tytul = "DUELS & HALL OF HONOR",
		data = "Jan 1",
		punkty = {
			"Walk up to a player, press E and fight a duel",
			"Climb the weekly ranking for Diamonds, pets and items",
			"Daily rewards: LEGENDARY item day 3, LEGENDARY pet day 7",
			"Four new weapon spells: Frost, Bleed, Thunder, Piercing",
			"Quicker intro, scrolling pet list, shop prices down a bit",
		},
	},
	{
		id = "2026-12-26-daily",
		tytul = "DAILY REWARDS",
		data = "Dec 26",
		punkty = {
			"Come back every day for Fish, Diamonds and a potion",
			"Day 7 is a big chest, and missed days cost nothing",
			"New 15 min potions in the shop",
			"VIP got better: more EXP and more Diamonds every day",
			"Press TAB to open your equipment",
		},
	},
	{
		id = "2026-12-24-holidays",
		tytul = "HAPPY HOLIDAYS!",
		data = "Dec 24",
		punkty = {
			"Snow is falling all over the world",
			"A Christmas tree with gifts in the town square",
			"The town folk put on their Santa hats",
			"Fight effects no longer cover your cat",
		},
	},
	{
		id = "2026-12-23-peaks",
		tytul = "THE PEAKS",
		data = "Dec 23",
		punkty = {
			"New land behind the Desert gate: the Peaks",
			"New monsters and the Stone Shepherd",
			"Peak Egg with five new pets",
			"New items, jewelry and forge materials",
			"New level up show, clearer signs and messages",
		},
	},
	{
		id = "2026-12-20-options",
		tytul = "OPTIONS & AUTO-SELL",
		data = "Dec 20",
		punkty = {
			"New Options button in the top right corner",
			"Music and sound volume sliders",
			"Auto-sell: forged items below a chosen rarity sell by themselves",
			"Codes: redeem them in the Shop",
			"New egg hatching show",
		},
	},
	{
		id = "2026-12-18-sunpan",
		tytul = "SUNPAN DUNES",
		data = "Dec 18",
		punkty = {
			"New land: Sunpan Dunes",
			"New monsters and the Hourglass Guardian",
			"New items, jewelry and pets",
		},
	},
}
