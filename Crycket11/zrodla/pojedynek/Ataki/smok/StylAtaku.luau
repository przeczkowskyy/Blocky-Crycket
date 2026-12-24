-- Inkborn Dragon: wygląd planszy strzelca i dane skilla.
local RGB = Color3.fromRGB
return {
	NAZWA = "Inkborn Dragon", moc = 98400, godlo = 2, -- który z czterech znaków stoi na pasie z nazwą
	pasy = { { 0, RGB(74, 68, 74) }, { 0.08, RGB(30, 27, 33) }, { 0.9, RGB(22, 20, 25) }, { 2.0, RGB(34, 30, 36) }, { 4.3, RGB(70, 64, 70) } },
	linie = { RGB(96, 90, 96), RGB(150, 144, 146), RGB(70, 65, 72), RGB(8, 7, 10) },
	slonce = { RGB(222, 58, 36), RGB(190, 32, 26) }, krag = { RGB(240, 230, 210), RGB(200, 192, 180) },
	pismo = { RGB(252, 244, 226), RGB(236, 214, 178), RGB(226, 58, 36), RGB(166, 26, 22), RGB(14, 12, 16) },
	sw = RGB(255, 90, 50),
	krawedz = { RGB(255, 80, 30), RGB(255, 150, 40) }, luk = RGB(255, 90, 40), -- światło i łuki na styku plansz
	krople = { RGB(14, 13, 16), RGB(190, 184, 190), RGB(236, 66, 34), RGB(255, 210, 160) }, -- dwie iskry: barwa i połysk
	blysk = { RGB(255, 246, 214), RGB(255, 170, 120) }, -- zalewa planszę, gdy ta strona przegrywa
	obrecz = function(nr) -- koło pociągnięte pędzlem wokół portretu
		local S = require(script.Parent.SiatkiStrzalu)
		return if nr == 1 then S.krag(1.4, 0.16, RGB(240, 230, 210), 0.42) else S.krag(4.1, 0.07, RGB(200, 192, 180), 0.5)
	end,
}
