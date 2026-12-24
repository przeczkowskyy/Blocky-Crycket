-- Nine Lives: wygląd planszy strzelca (karmin i ogień) i dane skilla.
local RGB = Color3.fromRGB
return {
	NAZWA = "Nine Lives", moc = 97600, godlo = 1, -- na pasie z nazwą stoi pierwszy znak: 九 „dziewięć”
	pasy = { { 0, RGB(255, 150, 60) }, { 0.08, RGB(214, 38, 52) }, { 0.9, RGB(150, 16, 58) }, { 2.0, RGB(92, 10, 62) }, { 4.3, RGB(150, 24, 84) } },
	linie = { RGB(255, 110, 50), RGB(255, 190, 80), RGB(230, 50, 80), RGB(70, 6, 44) },
	slonce = { RGB(255, 176, 56), RGB(250, 104, 34) }, krag = { RGB(255, 224, 130), RGB(255, 130, 50) },
	pismo = { RGB(255, 252, 224), RGB(255, 206, 84), RGB(244, 84, 24), RGB(170, 20, 40), RGB(52, 6, 34) },
	sw = RGB(255, 120, 40),
	krawedz = { RGB(255, 96, 40), RGB(255, 150, 60) }, luk = RGB(255, 110, 50), -- światło i łuki na styku plansz
	krople = { RGB(255, 176, 60), RGB(255, 250, 210), RGB(244, 80, 40), RGB(255, 226, 160) }, -- dwie iskry: barwa i połysk
	blysk = { RGB(255, 246, 214), RGB(255, 190, 90) }, -- zalewa planszę, gdy ta strona przegrywa
}
