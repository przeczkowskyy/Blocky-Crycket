-- Zwykły strzał (gracz bez skilla): wygląd planszy strzelca. Bez emblematu i bez znaków.
local RGB = Color3.fromRGB
return {
	NAZWA = "Plain Kick", moc = 25, godlo = 1,
	PROSTY = true, -- razem z bramkarzem „zwykla” gra się krótki pojedynek bez siłowania (Czas.luau)
	pasy = { { 0, RGB(255, 236, 206) }, { 0.08, RGB(246, 112, 98) }, { 0.9, RGB(214, 62, 82) }, { 2.0, RGB(158, 34, 72) }, { 4.3, RGB(226, 84, 86) } },
	linie = { RGB(255, 150, 124), RGB(255, 226, 190), RGB(240, 100, 96), RGB(112, 20, 56) },
	slonce = { RGB(255, 238, 206), RGB(255, 190, 150) }, krag = { RGB(255, 248, 232), RGB(255, 176, 140) },
	pismo = { RGB(255, 255, 250), RGB(255, 226, 190), RGB(250, 118, 92), RGB(178, 40, 72), RGB(64, 10, 36) },
	sw = RGB(255, 176, 140),
	krawedz = { RGB(255, 170, 132), RGB(255, 226, 196) }, luk = RGB(255, 190, 150),
	krople = { RGB(255, 150, 120), RGB(255, 244, 226), RGB(255, 214, 170), RGB(255, 255, 248) },
	blysk = { RGB(255, 246, 232), RGB(255, 170, 140) },
}
