-- Tidal Claw: wygląd planszy bramkarza (morska głębia, piana), miejsce styku z piłką i dane obrony.
local RGB = Color3.fromRGB
return {
	NAZWA = "Tidal Claw", moc = 99100, godlo = 4, -- na pasie z nazwą stoi czwarty znak: 爪 „pazur”
	PK = Vector3.new(-1.2, 3.55, 7.2), -- środek piłki w siłowaniu, w układzie bramki: poduszka łapy z wody
	odjazd = 1, -- kamera cofa się i podnosi, żeby zmieścić falę
	pasy = { { 0, RGB(190, 252, 246) }, { 0.08, RGB(18, 146, 164) }, { 0.9, RGB(8, 98, 124) }, { 2.0, RGB(8, 66, 98) }, { 4.3, RGB(14, 112, 136) } },
	linie = { RGB(70, 206, 214), RGB(214, 255, 250), RGB(24, 150, 176), RGB(4, 44, 74) },
	slonce = { RGB(222, 255, 246), RGB(150, 236, 226) }, krag = { RGB(240, 255, 255), RGB(110, 226, 226) },
	pismo = { RGB(255, 255, 255), RGB(176, 246, 240), RGB(20, 178, 190), RGB(6, 100, 140), RGB(4, 36, 60) },
	sw = RGB(120, 240, 236),
	krawedz = { RGB(255, 214, 120), RGB(255, 236, 170) }, luk = RGB(110, 236, 240), -- złoty blask styku został z przyjętego pojedynku 2
	krople = { RGB(48, 206, 214), RGB(240, 255, 255), RGB(206, 246, 250), RGB(255, 255, 255) },
	blysk = { RGB(240, 255, 255), RGB(120, 236, 236) },
	drobina = function(ziarno) return require(script.Parent.Woda).klab(ziarno) end, -- kłęby pary na krawędzi
}
