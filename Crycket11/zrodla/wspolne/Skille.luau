-- Wygląd strzałów i obron: barwy pasów i aury, ikona, japońska nazwa. Liczby (siła, szczęście, rzadkość) są w Katalog.luau.
-- `id` to nazwa folderu w Pojedynek/Ataki i Pojedynek/Obrony. nastroj "papier": świat blaknie do papieru, "dzien": zostaje dzień; bez wpisu zapada noc.
local RGB = Color3.fromRGB
local S = {
	ATAKI = {
		{ id = "zwykly", jp = "", ikona = "IconBall", nastroj = "dzien", a = RGB(120, 214, 96), b = RGB(255, 206, 74), ciemny = RGB(28, 84, 58), swiatlo = RGB(255, 244, 200) },
		{ id = "dzwiek", jp = "音速破砕", ikona = "SkillDzwiek", a = RGB(96, 226, 255), b = RGB(214, 70, 236), ciemny = RGB(58, 22, 120), swiatlo = RGB(150, 226, 255) },
		{ id = "klebek", jp = "銀河毛糸", ikona = "SkillKlebek", a = RGB(255, 140, 224), b = RGB(116, 52, 214), ciemny = RGB(58, 12, 96), swiatlo = RGB(255, 170, 236), szalik = true },
		{ id = "czas", jp = "零時逆転", ikona = "SkillCzas", a = RGB(255, 222, 128), b = RGB(24, 126, 124), ciemny = RGB(14, 56, 62), swiatlo = RGB(255, 232, 160) },
		{ id = "zycia", jp = "九生烈火", ikona = "SkillZycia", a = RGB(255, 196, 70), b = RGB(232, 48, 44), ciemny = RGB(104, 10, 44), swiatlo = RGB(255, 190, 96) },
		{ id = "smok", jp = "墨龍一閃", ikona = "SkillSmok", a = RGB(240, 96, 62), b = RGB(44, 38, 50), nastroj = "papier", ciemny = RGB(18, 15, 22), swiatlo = RGB(255, 150, 110) },
	},
	OBRONY = { { id = "zwykla" }, { id = "twierdza" }, { id = "fala" }, { id = "tytan" } },
	STREFY = { -- barwy pasów przy wejściu
		trawa = { a = RGB(126, 218, 92), b = RGB(255, 214, 84), ciemny = RGB(26, 92, 66) },
		pustynia = { a = RGB(255, 190, 92), b = RGB(238, 104, 62), ciemny = RGB(112, 44, 34) },
		candy = { a = RGB(255, 150, 214), b = RGB(130, 214, 255), ciemny = RGB(104, 40, 132) },
		lobby = { a = RGB(150, 206, 255), b = RGB(255, 160, 220), ciemny = RGB(70, 44, 140) },
	},
}
S.A, S.O = {}, {}
for _, x in S.ATAKI do S.A[x.id] = x end
for _, x in S.OBRONY do S.O[x.id] = x end
return S
