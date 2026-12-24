-- Zero Hour: wygląd planszy strzelca (ciemna morska zieleń i mosiądz) i dane skilla.
local RGB = Color3.fromRGB
return {
	NAZWA = "Zero Hour", moc = 84000, godlo = 1, -- który z czterech znaków stoi na pasie z nazwą
	pasy = { { 0, RGB(255, 226, 150) }, { 0.08, RGB(24, 126, 124) }, { 0.9, RGB(14, 82, 88) }, { 2.0, RGB(8, 44, 54) }, { 4.3, RGB(20, 86, 90) } },
	linie = { RGB(64, 176, 168), RGB(255, 214, 124), RGB(30, 128, 128), RGB(4, 30, 38) },
	slonce = { RGB(255, 236, 178), RGB(238, 172, 70) }, krag = { RGB(255, 232, 160), RGB(110, 206, 196) },
	pismo = { RGB(255, 254, 240), RGB(255, 222, 140), RGB(222, 150, 48), RGB(128, 74, 22), RGB(6, 34, 42) },
	sw = RGB(255, 206, 110),
	krawedz = { RGB(255, 190, 80), RGB(255, 226, 150) }, luk = RGB(255, 206, 110), -- światło i łuki na styku plansz
	krople = { RGB(255, 206, 104), RGB(255, 246, 210), RGB(70, 190, 180), RGB(214, 255, 246) }, -- dwie iskry: barwa i połysk
	blysk = { RGB(255, 248, 224), RGB(255, 210, 120) }, -- zalewa planszę, gdy ta strona przegrywa
	obrecz = function(nr) -- wokół portretu tarcza zegara, a za nią cienki krąg
		if nr == 1 then return require(script.Parent.SiatkiCzasu).tarczaPodlogi() end
		return require(script.Parent.Siatki).obrecz(RGB(110, 206, 196), 0.035, 0.8)
	end,
	drobina = function(ziarno) return require(script.Parent.SiatkiCzasu).zebatka(8 + ziarno % 3) end, -- zębatki na krawędzi
}
