-- Strzały i obrony do wyboru. Barwy przycisku są z planszy danego skilla. `id` to nazwa folderu w Pojedynek/Ataki i Pojedynek/Obrony.
local RGB = Color3.fromRGB
return {
	ATAKI = {
		{ id = "dzwiek", nazwa = "SONIC FRACTURE", znak = "音", a = RGB(96, 226, 255), b = RGB(214, 70, 236), ciemny = RGB(58, 22, 120), swiatlo = RGB(150, 226, 255) },
		{ id = "zycia", nazwa = "NINE LIVES", znak = "九", a = RGB(255, 196, 70), b = RGB(232, 48, 44), ciemny = RGB(104, 10, 44), swiatlo = RGB(255, 190, 96) },
		{ id = "smok", nazwa = "INKBORN DRAGON", znak = "龍", a = RGB(240, 96, 62), b = RGB(44, 38, 50), nastroj = "papier", ciemny = RGB(18, 15, 22), swiatlo = RGB(255, 150, 110) },
		{ id = "czas", wBudowie = true, nazwa = "ZERO HOUR", znak = "零", a = RGB(255, 222, 128), b = RGB(24, 126, 124), ciemny = RGB(14, 56, 62), swiatlo = RGB(255, 232, 160) },
		{ id = "klebek", nazwa = "GALAXY YARN", znak = "銀", a = RGB(255, 140, 224), b = RGB(116, 52, 214), ciemny = RGB(58, 12, 96), swiatlo = RGB(255, 170, 236), szalik = true },
	},
	OBRONY = {
		{ id = "twierdza", nazwa = "LUCKY FORTRESS" },
		{ id = "fala", nazwa = "TIDAL CLAW" },
		{ id = "tytan", nazwa = "CARDBOARD TITAN" },
	},
	SZANSA_GOLA = 0.6,
}
