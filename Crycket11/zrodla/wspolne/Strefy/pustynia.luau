--!optimize 2
-- STREFA PUSTYNIA: gorące piaski kociego faraona. Murek z piaskowca, dwa kamienne koty przy bramce, piramidy ze złotym czubkiem,
-- wielkie słońce, wydmy, ostańce, oaza, palmy, kaktusy i parasole nad trybunami.
local Wspolne = game:GetService("ReplicatedStorage"):WaitForChild("Pojedynek"):WaitForChild("Wspolne")
local S = require(Wspolne:WaitForChild("Siatki"))
local B = require(script.Parent.Bryly)
local O = require(script.Parent.Ozdoby)
local V3, CF, RGB, KAT = Vector3.new, CFrame.new, Color3.fromRGB, CFrame.Angles
local sin, cos, pi, abs = math.sin, math.cos, math.pi, math.abs
local TAU, NEON = 2 * pi, Enum.Material.Neon
local los = O.los
local BIEL, KAMIEN, JASNY, TURKUS, ZLOTO, KORAL = RGB(255, 250, 238), RGB(240, 178, 112), RGB(255, 220, 160), RGB(44, 184, 190), RGB(255, 200, 70), RGB(244, 98, 78)
local ROWNINA = -14

local st = {
	jasne = true, niebo = { { 0, RGB(238, 176, 104) }, { 0.45, RGB(250, 200, 136) }, { 0.5, RGB(255, 222, 160) }, { 0.535, RGB(255, 206, 140) }, { 0.59, RGB(166, 212, 204) }, { 0.70, RGB(74, 180, 220) }, { 1, RGB(34, 116, 204) } },
	obrzeze = RGB(252, 200, 134), brzeg = RGB(255, 222, 156), krople = 2.4,
	warstwy = { RGB(232, 146, 90), RGB(250, 190, 122), RGB(214, 112, 76), RGB(180, 88, 70) },
	linie = RGB(255, 254, 246), pasy = { RGB(255, 206, 142), RGB(248, 180, 112) }, punkt = { TURKUS, BIEL, TURKUS },
	trybuny = { RGB(236, 166, 104), RGB(208, 128, 84) },
	futra = { RGB(244, 150, 66), RGB(250, 240, 230), RGB(120, 100, 116), RGB(196, 140, 92), RGB(250, 214, 150), RGB(92, 74, 92) },
	koszulki = { TURKUS, KORAL, BIEL, ZLOTO, RGB(96, 120, 230) }, flaga = TURKUS, cien = RGB(120, 62, 52),
	SWIATLO = { Brightness = 1.4, Ambient = RGB(166, 150, 150), OutdoorAmbient = RGB(166, 150, 150) },
	ozdoby = { "kaktus", "palma", "skala", "mesa", "wzgorze", "trawka" },
}

function st.wzory(k)
	k.wzor("slupekP", function(w)
		w("kamien", KAMIEN):cien(0.74, 1):pudlo(CF(0, 0.85, 0), V3(1.1, 2.0, 1.1), 0.2)
		w("czapka", JASNY):cien(0.86, 1):pudlo(CF(0, 1.95, 0), V3(1.4, 0.4, 1.4), 0.16)
		w("kula", ZLOTO):cien(0.8, 1):kula(CF(0, 2.45, 0), V3(0.8, 0.8, 0.8), 12, 8)
	end)
	k.wzor("murekP", function(w) -- odcinek długości 1
		w("mur", RGB(248, 192, 126)):cien(0.76, 1):pudlo(CF(0, 0.5, 0), V3(0.7, 1.2, 1), 0.12)
		w("pas", TURKUS):cien(0.9, 1):pudlo(CF(0, 1.17, 0), V3(0.86, 0.26, 1), 0.1)
	end)
	k.wzor("posag", function(w) -- siedzący kot, wys. 11.4 z cokołem, przód w −Z
		w("cokol", RGB(226, 150, 96)):cien(0.76, 1):pudlo(CF(0, 0.75, 0), V3(6, 1.7, 7), 0.3)
		w("pas", TURKUS):cien(0.9, 1):pudlo(CF(0, 1.72, 0), V3(5.6, 0.4, 6.6), 0.18)
		local s = w("kamien", RGB(252, 200, 134)):cien(0.70, 1)
		s:kula(CF(0, 4.7, 0.6) * KAT(-0.22, 0, 0), V3(3.7, 6.4, 3.9), 18, 12)
		s:kula(CF(0, 5.3, -0.55), V3(2.9, 4.6, 2.5), 14, 9)
		for _, x in { -1, 1 } do
			s:rura({ V3(x * 0.8, 5.6, -1.2), V3(x * 0.85, 3.8, -1.75), V3(x * 0.85, 2.3, -1.95) }, 0.52, 9)
			s:kula(CF(x * 0.85, 2.25, -2.3), V3(1.2, 0.85, 1.6), 10, 6)
			s:kula(CF(x * 1.6, 3.2, 1.0), V3(1.7, 3.0, 3.4), 12, 8)
			s:kula(CF(x * 1.9, 2.2, -0.5), V3(1.0, 0.7, 1.7), 10, 6)
		end
		local g = w("kamien")
		g:pudlo(CF(0, 9.0, -0.9), V3(3.7, 2.9, 3.0), 1.0, 3)
		for _, x in { -1, 1 } do
			g:toczone(CF(x * 1.2, 10.1, -0.8) * KAT(0, 0, -x * 0.16) * CF(0, 0, 0), { { 0.82, 0 }, { 0.62, 0.8 }, { 0.16, 1.85 }, { 0, 1.92 } }, 12)
			w("pas"):kula(CF(x * 1.24, 10.75, -1.32) * KAT(-0.3, 0, -x * 0.16), V3(0.62, 1.3, 0.22), 10, 6)
			w("oczy", RGB(52, 36, 60)):kula(CF(x * 0.86, 9.15, -2.38), V3(0.72, 0.8, 0.22), 12, 6)
			w("zloto", ZLOTO):kula(CF(x * 0.86, 9.12, -2.33), V3(1.02, 1.04, 0.2), 12, 6)
		end
		w("oczy"):kula(CF(0, 8.5, -2.42), V3(0.5, 0.32, 0.24), 9, 5)
		w("zloto"):cien(0.8, 1):obrecz(CF(0, 7.55, -0.7) * KAT(-0.12, 0, 0), 1.42, 0.34, 24, 8):kula(CF(0, 6.75, -2.05), V3(1.1, 1.1, 0.5), 14, 7)
		w("pas"):kula(CF(0, 6.75, -2.28), V3(0.55, 0.55, 0.3), 10, 6)
		s:rura({ V3(0.4, 2.3, 2.5), V3(2.0, 2.35, 2.5), V3(2.8, 2.35, 1.2), V3(2.75, 2.35, -0.4), V3(2.4, 2.45, -1.4) }, function(x) return 0.46 - 0.12 * x end, 8)
	end)
	k.wzor("piramida", function(w) -- schodkowa: pół boku 1, wys. 1, bez czubka
		local n = 9
		for i = 0, n - 1 do
			local a, y0, y1 = 1 - i * 0.104, i / n * 0.86, (i + 1) / n * 0.86
			w(if i % 2 == 0 then "a" else "b", if i % 2 == 0 then RGB(250, 190, 118) else RGB(240, 170, 100)):cien(0.86, 1):placek(CF(), B.prost(a, a, 0.03, 2), { { -0.01, y0 - 0.02 }, { 0, y0 }, { 0, y1 - 0.012 }, { -0.012, y1 } })
		end
		w("a"):pudlo(CF(0, 0.38, -0.86) * KAT(0.86, 0, 0), V3(0.24, 1.18, 0.10), 0.02) -- schody w górę
		w("czubek", ZLOTO):cien(0.82, 1):toczone(CF(0, 0.85, 0) * KAT(0, pi / 4, 0), { { 0.20, 0 }, { 0.02, 0.19 }, { 0, 0.2 } }, 4)
		w("wejscie", RGB(110, 52, 70)):pudlo(CF(0, 0.09, -1.16), V3(0.17, 0.2, 0.1), 0.02)
	end)
	k.wzor("parasol", function(w) -- wys. 7.6, promień 3
		w("kij", BIEL):cien(0.8, 1):walec(CF(0, 3.7, 0), 0.15, 7.6, 0.05, 8)
		w("kij"):kula(CF(0, 7.7, 0), V3(0.6, 0.6, 0.6), 9, 6)
		for i = 0, 7 do
			local rz = {}
			for j = 0, 4 do
				local v, r = j / 4, {}
				for q = 0, 4 do
					local f = (i + q / 4) / 8 * TAU
					local d = 0.1 + 3.0 * v
					r[q + 1] = V3(cos(f) * d, 7.5 - 1.7 * v ^ 1.7 - (if j == 4 then 0.32 * sin(q / 4 * pi) else 0), sin(f) * d)
				end
				rz[j + 1] = r
			end
			w(if i % 2 == 0 then "a" else "b", if i % 2 == 0 then TURKUS else BIEL):cien(0.8, 1):plachta(CF(), rz)
		end
	end)
	k.wzor("pochodnia", function(w) -- wys. 4.4 z płomieniem
		w("slup", RGB(226, 150, 96)):cien(0.76, 1):toczone(CF(), { { 0, -0.1 }, { 0.8, -0.1 }, { 0.8, 0.3 }, { 0.45, 0.6 }, { 0.38, 2.6 }, { 0.9, 3.1 }, { 0.95, 3.45 }, { 0, 3.45 } }, 14)
		w("zloto", ZLOTO):obrecz(CF(0, 3.4, 0), 0.92, 0.14, 18, 6)
	end)
	k.wzor("ogien", function(w)
		w("z", RGB(255, 150, 40), NEON):toczone(CF(), { { 0, 0 }, { 0.5, 0.15 }, { 0.68, 0.6 }, { 0.46, 1.2 }, { 0.14, 1.9 }, { 0, 2.1 } }, 10)
		w("s", RGB(255, 236, 140), NEON):kula(CF(0, 0.5, -0.36), V3(0.7, 1.0, 0.5), 9, 6):kula(CF(0, 0.5, 0.36), V3(0.7, 1.0, 0.5), 9, 6)
	end)
	k.wzor("oaza", function(w) -- oczko wodne, promień 5 na 3.6
		local ob = B.obrys(34, function(u) return cos(u * TAU) * 5 * (1 + 0.08 * sin(u * TAU * 3)), sin(u * TAU) * 3.6 * (1 + 0.08 * cos(u * TAU * 2)) end)
		w("brzeg", RGB(255, 230, 172)):cien(0.86, 1):placek(CF(), ob, { { 0.7, -0.1 }, { 0.55, 0.2 }, { 0.2, 0.3 }, { -0.1, 0.05 } }, false)
		w("woda", RGB(70, 208, 220)):plama(CF(0, 0.08, 0), ob)
		w("fala", RGB(170, 240, 240)):pas(CF(0, 0.1, 0), ob, -0.9, -0.65):luk(CF(0.8, 0.1, 0.2), 1.3, 0.2, 0.4, 2.4, 8)
	end)
	k.wzor("slonce", function(w)
		w("s", S.E(RGB(255, 246, 206)), NEON):plama(KAT(pi / 2, 0, 0), B.kolo(1, 48))
		local p = w("p", S.E(RGB(255, 226, 140)), NEON, 0.02):krycie(1)
		p:plama(CF(0, 0, -0.01) * KAT(pi / 2, 0, 0), B.kolo(1.9, 48))
		p.a[1] = 0.75 -- środek poświaty, brzeg niżej
		for i = 2, #p.p do p.a[i] = 0 end
	end)
end

function st.buduj(c)
	local k, W = c.k, c.W
	local function daj(n, x, z, sk, obr, kol, cien)
		if cien then k.cien(CF(x, 0, z), cien * sk, cien * sk) end
		return k.daj(n, CF(x, 0, z) * KAT(0, obr or 0, 0), sk, kol)
	end
	c.plot(6.5, function(p, nr) k.daj("slupekP", CF(p), nil, { kula = if nr % 2 == 0 then TURKUS else ZLOTO }) k.cien(CF(p), 1.1, 1.1, 0.3) end,
		function(a, b) k.daj("murekP", CFrame.lookAt((a + b) / 2, b), V3(1, 1, (b - a).Magnitude)) end)

	for _, x in { -1, 1 } do
		daj("posag", x * 20, W.z0 + 4.6, 1.12, pi + x * 0.22)
		k.cien(CF(x * 20, 0, W.z0 + 4.6), 4.8, 5.2, 0.42)
		daj("pochodnia", x * 14.4, -39.2, 1.1, 0, nil, 1.1)
		local pl = CF(x * 14.4, 3.7, -39.2)
		c.rusza(k.daj("ogien", pl, 1.1), function(t) return pl * KAT(0.10 * sin(t * 7 + x), t * 2.2, 0.12 * sin(t * 9.3 + x * 2)) end)
		for i = 0, 3 do daj("parasol", x * 36.6, -14 + i * 17.4, 1.0, i, { a = ({ TURKUS, KORAL })[(i + (if x > 0 then 1 else 0)) % 2 + 1] }) end
		-- z tyłu tylko niskie: stoi tam kamera
		for i, q in { { 17, 65.5, 1.0 }, { 35.6, 60, 0.95 }, { 34.8, 49.6, 0.8 }, { 29, 66, 0.7 } } do daj("skala", x * q[1], q[2], q[3], x * 1.1 * i, nil, 2) end
		for i, q in { { 33.4, 54, 0.44 }, { 24, 66, 0.4 } } do daj("kaktus", x * q[1], q[2], q[3], x * i, nil, 1.5) end
		for i = 0, 4 do daj("trawka", x * 29.1, -17 + i * 14.5 + 2 * los(i, 41), 1.0, i, { lisc = RGB(176, 190, 84) }) end
	end
	-- lewy róg: oaza z palmami; prawy róg: skały i kaktusy
	k.daj("oaza", CF(-32.4, 0, -33.6) * KAT(0, 0.5, 0), 1.0)
	daj("palma", -36.4, -37.6, 1.5, 2.6, nil, 1.4)
	daj("palma", -28.6, -41.6, 1.25, 0.6, nil, 1.4)
	daj("palma", -36.2, -26.6, 1.15, -0.8, nil, 1.4)
	for i, q in { { -28.8, -38 }, { -34, -29.2 }, { -36.8, -32 } } do daj("trawka", q[1], q[2], 1.6, i * 2, { lisc = RGB(110, 190, 90) }) end
	daj("skala", 34.4, -40.4, 1.7, 0.5, nil, 2)
	daj("skala", 30.4, -42.8, 1.1, 1.8, nil, 2)
	daj("kaktus", 35.6, -32.8, 1.5, 0.3, nil, 1.5)
	daj("kaktus", 30.6, -36.4, 1.05, 1.2, nil, 1.5)
	daj("palma", 36.4, -25.8, 1.2, 2.6, nil, 1.4)
	daj("skala", -25.8, -44.2, 0.9, 1, nil, 2)

	-- dookoła: piaski, wydmy, piramidy, ostańce, słońce
	k.b(V3(2, 1084, 1084), RGB(255, 200, 132), CF(0, ROWNINA - 1, -260) * KAT(0, 0, pi / 2), B.WALEC)
	local J1, J2, S1, S2, D1, D2 = RGB(252, 208, 134), RGB(244, 188, 112), RGB(238, 172, 102), RGB(250, 198, 124), RGB(244, 180, 130), RGB(250, 200, 150)
	for _, q in { -- x, z, promień, wysokość, barwa
		{ -84, -96, 66, 13, J2 }, { 86, -100, 70, 15, J1 }, { -6, -118, 60, 7, J1 }, { -132, -40, 74, 18, J1 }, { 134, -36, 76, 17, J2 },
		{ -132, 64, 84, 20, J2 }, { 132, 70, 86, 21, J1 }, { -62, 150, 92, 21, J1 }, { 62, 154, 90, 24, J2 }, { 2, 196, 110, 32, S1 },
		{ -180, -180, 120, 30, S1 }, { 30, -230, 130, 18, S2 }, { 190, -190, 120, 32, S1 }, { -230, -30, 120, 36, S2 }, { 232, -20, 120, 36, S1 },
		{ -260, -350, 190, 42, D1 }, { -40, -400, 200, 34, D2 }, { 220, -370, 190, 46, D1 },
	} do k.daj("wzgorze", CF(q[1], ROWNINA - 0.6, q[2]) * KAT(0, q[2] * 0.7, 0), V3(q[3], q[4], q[3] * 0.62), { z = q[5] }) end
	k.daj("piramida", CF(-46, ROWNINA - 2, -196) * KAT(0, pi - 0.24, 0), V3(50, 56, 50))
	k.daj("piramida", CF(54, ROWNINA - 2, -250) * KAT(0, pi + 0.22, 0), V3(42, 47, 42), { a = RGB(252, 200, 140), b = RGB(244, 182, 122) })
	k.daj("piramida", CF(-124, ROWNINA - 2, -300) * KAT(0, pi - 0.1, 0), V3(44, 48, 44), { a = RGB(252, 204, 150), b = RGB(246, 188, 134) })
	for i, q in { { 82, -5, -118, 2.7 }, { 112, -4, -140, 3.6 }, { -96, -4, -112, 2.6 }, { -132, 0, -150, 3.4 }, { 146, -6, -230, 5.2 }, { -210, -4, -240, 5.4 }, { 160, 0, -60, 3.2 }, { -160, 0, -50, 3.6 }, { -120, 0, 96, 3.4 }, { 118, 2, 110, 3.6 }, { 30, 2, 170, 3.2 } } do
		k.daj("mesa", CF(q[1], q[2] - 3, q[3]) * KAT(0, i * 1.3, 0), V3(q[4], q[4] * (0.8 + 0.5 * los(i, 51)), q[4]))
	end
	for i, q in { { 62, -5, -98, 2.2 }, { 50, -8.5, -92, 1.8 }, { -58, -6.5, -92, 2.2 }, { -108, -1, -80, 2.4 }, { 24, -9.4, -112, 1.7 }, { -30, -9.6, -108, 1.8 } } do
		k.daj(if i % 3 == 0 then "palma" else "kaktus", CF(q[1], q[2], q[3]) * KAT(0, i * 1.7, 0), q[4])
	end
	local sl = CF(14, 44, -640)
	c.rusza(k.daj("slonce", sl, 34), function(t) return sl * CF(0, 0.8 * sin(t * 0.4), 0) end)
	O.chmury(k, { { -190, 60, -380, 9 }, { 170, 66, -400, 10 }, { -70, 120, -250, 9 }, { 110, 130, -240, 10 }, { -170, 110, -40, 10 }, { 180, 112, 30, 10 }, { 0, 110, 190, 11 } }, RGB(255, 248, 232), RGB(255, 226, 196))
end
return st
