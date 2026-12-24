-- Galaxy Yarn: wygląd planszy strzelca i dane skilla.
local RGB = Color3.fromRGB
return {
	NAZWA = "Galaxy Yarn", moc = 99400, godlo = 1, -- który z czterech znaków stoi na pasie z nazwą
	pasy = { { 0, RGB(255, 170, 236) }, { 0.08, RGB(222, 34, 158) }, { 0.9, RGB(142, 16, 132) }, { 2.0, RGB(78, 12, 112) }, { 4.3, RGB(132, 26, 150) } },
	linie = { RGB(255, 96, 206), RGB(120, 150, 255), RGB(190, 90, 255), RGB(50, 6, 80) },
	slonce = { RGB(255, 176, 240), RGB(196, 84, 255) }, krag = { RGB(255, 214, 246), RGB(112, 140, 255) },
	pismo = { RGB(255, 250, 255), RGB(255, 178, 238), RGB(238, 48, 184), RGB(120, 24, 170), RGB(38, 6, 60) },
	sw = RGB(255, 84, 204),
	krawedz = { RGB(255, 60, 190), RGB(255, 120, 210) }, luk = RGB(255, 84, 204), -- światło i łuki na styku plansz
	krople = { RGB(255, 96, 206), RGB(255, 236, 252), RGB(140, 110, 255), RGB(236, 222, 255) }, -- dwie iskry: barwa i połysk
	blysk = { RGB(255, 240, 252), RGB(255, 130, 220) }, -- zalewa planszę, gdy ta strona przegrywa
}
