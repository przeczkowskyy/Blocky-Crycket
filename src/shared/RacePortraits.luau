-- WYGENEROWANE przez tools/raceportraits_assets.py z assets/manifest.json — nie edytuj ręcznie.
-- Ramki z portretem rasy (RaceFrame<Id>) dla HUD, ekwipunku i sklepów; użycie: Shared.RacePortraitUI.
return {
	Human = "rbxassetid://81665568893064",
	Demon = "rbxassetid://83072441512315",
	DarkElf = "rbxassetid://116989202891410",
	Elf = "rbxassetid://123971968068135",
	Orc = "rbxassetid://139313927131355",
	Goblin = "rbxassetid://127982341471272",
	Demigod = "rbxassetid://93443151432177",
	-- pasek doświadczenia w torze ramki: {x, y, w, h} jako ułamki obrazka 512 × 556 — z Figmy (prostokąty ExpBar
	-- w ramkach RaceFrame<Id>, strona 9:74, Paweł 23.11: „dopasuj w Figmie co do piksela”), 4 px od złota
	Tor = {
		Human = { 0.14844, 0.83094, 0.70312, 0.14029 },
		Demon = { 0.14844, 0.83094, 0.70703, 0.14029 },
		DarkElf = { 0.14648, 0.83094, 0.70508, 0.13849 },
		Elf = { 0.14844, 0.83094, 0.70508, 0.13849 },
		Orc = { 0.14844, 0.82914, 0.69531, 0.14209 },
		Goblin = { 0.15625, 0.82914, 0.68945, 0.14209 },
		Demigod = { 0.15234, 0.82914, 0.69727, 0.14209 },
	},
	-- głowa rasy bez ramki (CandyPortrait<Id>) — HUD Candy Sky: PlayerPanel.Portrait
	Glowa = {
		Human = "rbxassetid://137800438614845",
		Demon = "rbxassetid://81543186948864",
		DarkElf = "rbxassetid://83241242626989",
		Elf = "rbxassetid://127545901918816",
		Orc = "rbxassetid://75363790085431",
		Goblin = "rbxassetid://113277047867848",
		Demigod = "rbxassetid://110738438736284",
	},
}
