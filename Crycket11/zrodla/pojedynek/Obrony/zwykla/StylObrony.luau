-- Bramkarz nowicjusz (bez skilla, pierwsza strefa): wygląd planszy bramkarza i miejsca styku z piłką. Bez emblematu i bez znaków.
local V3, RGB = Vector3.new, Color3.fromRGB
return {
	NAZWA = "Rookie Keeper", moc = 25, godlo = 2,
	PROSTY = true, -- razem ze strzałem „zwykly” gra się krótki pojedynek bez siłowania (Czas.luau)
	PK = V3(0.44, 3.2, 5.45), -- środek piłki w siłowaniu, w układzie bramki (U.BRAMA): przed wyciągniętymi rękawicami
	odjazd = 0,
	-- krótki pojedynek: tu piłka spotyka rękawice w pełnym wyskoku (PK) i tu wpada (HIT: w bok, w górę)
	SZYBKO = {
		GOL = { PK = V3(-3.9, 5.5, 1.75), HIT = V3(-4.3, 5.7) },
		OBRONA = { PK = V3(-3.82, 3.33, 1.83) },
	},
	pasy = { { 0, RGB(222, 246, 255) }, { 0.08, RGB(76, 176, 240) }, { 0.9, RGB(40, 120, 214) }, { 2.0, RGB(26, 72, 168) }, { 4.3, RGB(58, 146, 226) } },
	linie = { RGB(120, 206, 255), RGB(255, 244, 214), RGB(70, 150, 236), RGB(14, 40, 112) },
	slonce = { RGB(226, 246, 255), RGB(140, 212, 255) }, krag = { RGB(248, 252, 255), RGB(150, 216, 255) },
	pismo = { RGB(255, 255, 255), RGB(206, 238, 255), RGB(72, 166, 244), RGB(30, 84, 190), RGB(10, 28, 84) },
	sw = RGB(140, 212, 255),
	krawedz = { RGB(130, 206, 255), RGB(220, 242, 255) }, luk = RGB(150, 216, 255),
	krople = { RGB(255, 198, 76), RGB(255, 248, 224), RGB(130, 206, 255), RGB(244, 252, 255) },
	blysk = { RGB(246, 252, 255), RGB(150, 212, 255) },
}
