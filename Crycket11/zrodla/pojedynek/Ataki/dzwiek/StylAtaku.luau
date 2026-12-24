-- Sonic Fracture: wygląd planszy strzelca i dane skilla.
local RGB = Color3.fromRGB
return {
	NAZWA = "Sonic Fracture", moc = 64200, godlo = 1, -- który z czterech znaków stoi na pasie z nazwą
	pasy = { { 0, RGB(255, 150, 230) }, { 0.10, RGB(140, 70, 220) }, { 0.55, RGB(62, 34, 140) }, { 1.3, RGB(44, 24, 104) }, { 2.6, RGB(84, 44, 170) }, { 4.3, RGB(110, 170, 250) } },
	linie = { RGB(120, 226, 255), RGB(255, 160, 232), RGB(150, 120, 255), RGB(26, 12, 70) },
	slonce = { RGB(120, 220, 255), RGB(150, 110, 255) }, krag = { RGB(255, 214, 248), RGB(120, 226, 255) },
	pismo = { RGB(255, 250, 255), RGB(255, 190, 242), RGB(96, 206, 255), RGB(140, 76, 236), RGB(30, 12, 62) },
	sw = RGB(120, 226, 255),
	krawedz = { RGB(90, 206, 255), RGB(255, 140, 226) }, luk = RGB(150, 214, 255), -- światło i łuki na styku plansz
	krople = { RGB(90, 206, 255), RGB(232, 250, 255), RGB(255, 120, 214), RGB(255, 230, 250) }, -- dwie iskry: barwa i połysk
	blysk = { RGB(250, 246, 255), RGB(190, 150, 255) }, -- zalewa planszę, gdy ta strona przegrywa
	obrecz = function(nr) -- fala dźwięku wokół portretu
		local S = require(script.Parent.SiatkiDzwieku)
		return if nr == 1 then S.falaDzwieku() else S.cienka(RGB(120, 226, 255))
	end,
}
