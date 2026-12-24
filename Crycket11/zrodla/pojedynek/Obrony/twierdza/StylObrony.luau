-- Lucky Fortress: wygląd planszy bramkarza, miejsce styku z piłką i dane obrony.
local V3, RGB = Vector3.new, Color3.fromRGB
return {
	NAZWA = "Lucky Fortress", moc = 96100, godlo = 2,
	PK = V3(-0.8, 3.5, 6.96), -- środek piłki w siłowaniu, w układzie bramki (U.BRAMA): tuż przed poduszką złotej łapy
	odjazd = 0, -- łapa mieści się w kadrze, kamera nie musi się cofać
	pasy = { { 0, RGB(150, 214, 150) }, { 0.08, RGB(26, 122, 88) }, { 0.9, RGB(14, 88, 66) }, { 2.0, RGB(10, 70, 56) }, { 4.3, RGB(20, 104, 78) } },
	linie = { RGB(64, 160, 116), RGB(240, 190, 80), RGB(36, 130, 94), RGB(6, 48, 40) },
	slonce = { RGB(255, 206, 84), RGB(232, 158, 44) }, krag = { RGB(255, 226, 140), RGB(240, 180, 70) },
	pismo = { RGB(255, 250, 232), RGB(255, 226, 150), RGB(246, 176, 40), RGB(196, 108, 16), RGB(8, 44, 36) },
	sw = RGB(255, 214, 110),
	krawedz = { RGB(255, 200, 80), RGB(255, 220, 120) }, luk = RGB(255, 196, 80),
	krople = { RGB(255, 196, 70), RGB(255, 250, 210), RGB(255, 240, 206), RGB(255, 255, 255) },
	blysk = { RGB(255, 246, 214), RGB(255, 206, 110) },
	obrecz = function(nr) -- koło pociągnięte pędzlem wokół portretu
		local N = require(script.Parent.SiatkiObrony)
		return if nr == 1 then N.krag(3.4, 0.16, RGB(255, 226, 140), 0.42) else N.krag(6.1, 0.07, RGB(240, 180, 70), 0.5)
	end,
}
