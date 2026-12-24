-- Strzały i obrony. `id` to nazwa folderu w Pojedynek/Ataki i Pojedynek/Obrony. Siłę na planszach (moc) trzyma StylAtaku.luau.
-- poziom: jak silny jest skill (1–3). Skill wchodzi do gniazda o tym samym albo wyższym poziomie.
local RGB = Color3.fromRGB
return {
	ATAKI = {
		{ id = "dzwiek", nazwa = "SONIC FRACTURE", poziom = 1, ikona = "SkillDzwiek", a = RGB(96, 226, 255), b = RGB(214, 70, 236), ciemny = RGB(58, 22, 120), swiatlo = RGB(150, 226, 255) },
		{ id = "klebek", nazwa = "GALAXY YARN", poziom = 1, ikona = "SkillKlebek", a = RGB(255, 140, 224), b = RGB(116, 52, 214), ciemny = RGB(58, 12, 96), swiatlo = RGB(255, 170, 236), szalik = true },
		{ id = "zycia", nazwa = "NINE LIVES", poziom = 2, ikona = "SkillZycia", a = RGB(255, 196, 70), b = RGB(232, 48, 44), ciemny = RGB(104, 10, 44), swiatlo = RGB(255, 190, 96) },
		{ id = "czas", nazwa = "ZERO HOUR", poziom = 2, ikona = "SkillCzas", a = RGB(255, 222, 128), b = RGB(24, 126, 124), ciemny = RGB(14, 56, 62), swiatlo = RGB(255, 232, 160) },
		{ id = "smok", nazwa = "INKBORN DRAGON", poziom = 3, ikona = "SkillSmok", a = RGB(240, 96, 62), b = RGB(44, 38, 50), nastroj = "papier", ciemny = RGB(18, 15, 22), swiatlo = RGB(255, 150, 110) },
	},
	OBRONY = {
		{ id = "twierdza", nazwa = "LUCKY FORTRESS" },
		{ id = "fala", nazwa = "TIDAL CLAW" },
		{ id = "tytan", nazwa = "CARDBOARD TITAN" },
	},
	ZALOZONE = { "dzwiek", "zycia", "smok" }, -- na start: gniazdo 1, 2, 3
	PROGI = { 1 / 3, 2 / 3, 1 }, -- ile mocy otwiera kolejne gniazdo
	SZANSA_GOLA = { 0.45, 0.60, 0.80 }, -- według poziomu skilla
	BARWY = { RGB(64, 220, 255), RGB(226, 76, 255), RGB(255, 200, 40) }, -- aura i pierścień: poziom 1, 2, 3
}
