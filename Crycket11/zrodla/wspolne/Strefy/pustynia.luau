--!optimize 2
-- PAS 2, PUSTYNIA: gorące piaski kociego faraona. Murek z piaskowca, dwa kamienne koty przy bramce, schodkowe piramidy ze złotym czubkiem za ścianą,
-- wydmy, ostańce, oaza, palmy, kaktusy i parasole nad trybunami.
local Wspolne = game:GetService("ReplicatedStorage"):WaitForChild("Pojedynek"):WaitForChild("Wspolne")
local S = require(Wspolne:WaitForChild("Siatki"))
local Swiat = require(script.Parent.Parent.Swiat)
local B = require(script.Parent.Bryly)
local O = require(script.Parent.Ozdoby)
local V3, CF, RGB, KAT = Vector3.new, CFrame.new, Color3.fromRGB, CFrame.Angles
local sin, cos, pi = math.sin, math.cos, math.pi
local TAU, NEON = 2 * pi, Enum.Material.Neon
local NA_PRZOD = B.NA_PRZOD
local los = O.los
local BIEL, KAMIEN, JASNY, TURKUS, ZLOTO, KORAL = RGB(255, 250, 238), RGB(240, 178, 112), RGB(255, 220, 160), RGB(44, 184, 190), RGB(255, 200, 70), RGB(244, 98, 78)
local DNO = -18 -- morze chmur, z którego wystają wydmy za ścianami

local st = {
	ziemia = RGB(252, 200, 134), brzeg = RGB(255, 226, 164), mur = "murP", wieza = { trzon = JASNY, pas = TURKUS, kula = ZLOTO },
	szyld = { y = 11.05, z = -2.5, tlo = RGB(48, 150, 164) }, sciezka = { TURKUS, RGB(255, 226, 176), RGB(240, 178, 112) },
	linie = RGB(255, 254, 246), pasy = { RGB(255, 206, 142), RGB(248, 180, 112) }, punkt = { TURKUS, BIEL, TURKUS },
	trybuny = { RGB(236, 166, 104), RGB(208, 128, 84) },
	futra = { RGB(244, 150, 66), RGB(250, 240, 230), RGB(120, 100, 116), RGB(196, 140, 92), RGB(250, 214, 150), RGB(92, 74, 92) },
	koszulki = { TURKUS, KORAL, BIEL, ZLOTO, RGB(96, 120, 230) }, flaga = TURKUS, cien = RGB(120, 62, 52),
	ozdoby = { "kaktus", "palma", "skala", "mesa", "trawka" },
}
function st.slupek(w, cf, nr)
	w("kamien", KAMIEN):cien(0.74, 1):pudlo(cf * CF(0, 0.85, 0), V3(1.1, 2.0, 1.1), 0.2)
	w("czapka", JASNY):cien(0.86, 1):pudlo(cf * CF(0, 1.95, 0), V3(1.4, 0.4, 1.4), 0.16)
	w(if nr % 2 == 0 then "pas" else "kula", if nr % 2 == 0 then TURKUS else ZLOTO):cien(0.8, 1):kula(cf * CF(0, 2.45, 0), V3(0.8, 0.8, 0.8), 10, 7)
end
function st.przeslo(w, a, b)
	local m, d = (a + b) / 2, (b - a).Magnitude
	w("czapka", JASNY):cien(0.80, 1):pudlo(CF(m + V3(0, 0.5, 0)), V3(0.7, 1.2, d), 0.12)
	w("pas", TURKUS):cien(0.9, 1):pudlo(CF(m + V3(0, 1.17, 0)), V3(0.86, 0.26, d), 0.1)
end

function st.wzory(k)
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
		for i = 0, 2 * n - 1 do -- schody: dwa stopnie na każdy poziom, wsunięte w ścianę
			local a, y = 1 - (i // 2) * 0.104, (i + 1) / (2 * n) * 0.86
			local d = if i % 2 == 0 then 0.10 else 0.05
			w("schody", RGB(255, 214, 146)):cien(0.9, 1):pudlo(CF(0, y - 0.03, -a - d / 2 + 0.02), V3(0.26, 0.06, d + 0.04), 0.008)
		end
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
	k.wzor("bramapustynia", function(w)
		for _, x in { -1, 1 } do
			for i, q in { { 4.4, 1.4 }, { 3.7, 2.5 }, { 3.5, 2.5 }, { 3.3, 2.5 }, { 3.9, 1.1 } } do
				local y = ({ 0.6, 2.5, 5.0, 7.5, 9.3 })[i]
				w(if i % 2 == 1 then "a" else "b", if i % 2 == 1 then RGB(226, 140, 84) else RGB(250, 190, 116)):cien(0.84, 1):pudlo(CF(x * 6.7, y, 0) * KAT(0, 0.03 * sin(i * 4 + x), 0), V3(q[1], q[2] + 0.1, q[1]), 0.32)
			end
			w("znak", RGB(70, 190, 200)):lapa(CF(x * 6.7, 5.0, -1.78) * NA_PRZOD, 1.0, 0.24, 10)
			-- uszy
			w("b"):placek(CF(x * 4.0, 13.4, 0) * KAT(-pi / 2, 0, 0) * KAT(0, -x * 0.2, 0), B.gwiazda(3, 2.7, 1.55, 21), { { -0.4, -0.9 }, { 0, -0.6 }, { 0, 0.6 }, { -0.4, 0.9 } })
			w("ucho", RGB(255, 128, 110)):placek(CF(x * 4.0, 13.3, -0.86) * KAT(-pi / 2, 0, 0) * KAT(0, -x * 0.2, 0), B.gwiazda(3, 1.5, 0.85, 15), { { -0.1, -0.2 }, { 0, 0 }, { -0.1, 0.2 } })
		end
		w("b"):pudlo(CF(0, 11.0, 0), V3(18.4, 2.5, 4.2), 0.5, 2)
		w("a"):pudlo(CF(0, 12.4, 0), V3(13.6, 0.7, 3.6), 0.25)
		w("b"):pudlo(CF(0, 13.2, 0), V3(8.8, 1.6, 2.6), 0.5, 2)
		for i = 0, 6 do w("znak"):pudlo(CF(-7.8 + 2.6 * i, 10.2, -2.1), V3(1.5, 0.5, 0.3), 0.12) end
		w("oko", RGB(255, 186, 70), NEON):kula(CF(0, 13.3, -1.3), V3(1.5, 1.5, 0.5), 14, 7)
	end)
end

function st.buduj(c)
	local k, daj = c.k, c.daj
	for _, x in { -1, 1 } do
		c.K.zaslona(daj("posag", x * 35.5, -41, 1.2, pi + x * 0.42).cz, V3(x * 35.5, 0, -41 + c.zl), 4, 11, 4)
		k.cien(CF(x * 35.5, 0, -41), 5, 5.4, 0.42)
		daj("pochodnia", x * 29.6, -33.4, 1.15, 0, nil, 1.1)
		local pl = CF(x * 29.6, 3.8, -33.4)
		c.rusza(k.daj("ogien", pl, 1.15), function(t) return pl * KAT(0.10 * sin(t * 7 + x), t * 2.2, 0.12 * sin(t * 9.3 + x * 2)) end)
		for i = 0, 3 do daj("parasol", x * 38.4, -14 + i * 17.4, 1.05, i, { a = ({ TURKUS, KORAL })[(i + (if x > 0 then 1 else 0)) % 2 + 1] }) end
		-- przy wejściu tylko niskie: stoi tam kamera
		for i, q in { { 33, 65, 1.0 }, { 38, 55, 0.95 }, { 31.6, 51, 0.7 }, { 44, 62, 1.3 } } do daj("skala", x * q[1], q[2], q[3], x * 1.1 * i, nil, 2) end
		for i, q in { { 35.4, 57.6, 0.46 }, { 40.4, 66, 0.5 } } do daj("kaktus", x * q[1], q[2], q[3], x * i, nil, 1.5) end
	end
	for _, z in { 40, -20 } do
		c.drobne(z, function()
			for _, x in { -1, 1 } do for i = 0, 3 do daj("trawka", x * 28.9, z - 22 + i * 14.5 + 2 * los(i, 41), 1.15, i, { lisc = RGB(176, 190, 84) }) end end
		end)
	end
	-- wydmy między trybunami a ścianą; po lewej oaza z palmami, po prawej ostańce
	local J1, J2, S1 = RGB(255, 214, 142), RGB(244, 188, 112), RGB(238, 172, 102)
	for _, q in { { -61, 36, 21, 5.4, J1 }, { 60, 26, 22, 6.2, J2 }, { 60, -8, 19, 4.2, J1 }, { -63, 64, 15, 3.2, J2 }, { 64, 62, 16, 3.6, J1 }, { -62, -44, 16, 3.4, J2 } } do
		k.daj("wzgorze", CF(q[1], -0.2, q[2]) * KAT(0, q[2] * 0.7, 0), V3(q[3], q[4], q[3] * 0.8), { z = q[5] })
	end
	k.daj("oaza", CF(-54, -0.1, -3) * KAT(0, 1.35, 0), 1.9)
	for i, q in { { -46, -14, 1.7 }, { -63, -11, 2.0 }, { -47, 9, 1.5 }, { -64, 8, 1.8 }, { -60, 15, 1.4 }, { 44, -22, 1.6 } } do daj("palma", q[1], q[2], q[3], i * 2.3, nil, 1.4) end
	for i, q in { { -47.4, -6 }, { -60, -14.4 }, { -61.6, 2 }, { -50, 11 } } do daj("trawka", q[1], q[2], 2.2, i * 2, { lisc = RGB(110, 190, 90) }) end
	for i, q in { { 62, -30, 1.25, 0 }, { 52, -44, 0.9, 0 }, { 64, 46, 1.0, 2.0 }, { -65, -28, 1.15, 0 } } do
		k.daj("mesa", CF(q[1], q[4] - 0.3, q[2]) * KAT(0, i * 1.3, 0), V3(q[3], q[3] * (0.9 + 0.35 * los(i, 51)), q[3]))
		k.cien(CF(q[1], 0, q[2]), 5 * q[3], 4.4 * q[3], 0.36)
	end
	for i, q in { { 48, -30, 1.7 }, { 42.4, -50, 1.3 }, { -47, -30, 1.5 }, { -44, -49, 1.7 }, { -52, 26, 1.2 } } do daj("skala", q[1], q[2], q[3], i * 1.3, nil, 2) end
	for i, q in { { 47, 6, 1.7, 0 }, { 57, 24, 1.8, 5.4 }, { 66, 10, 1.5, 1 }, { 50, 42, 1.3, 1.4 }, { -58, 38, 1.8, 5 }, { -50, 50, 1.3, 0.6 }, { 56, -16, 1.4, 2.4 }, { -55, -47, 1.4, 2 } } do
		daj("kaktus", q[1], q[2], q[3], i * 1.9, nil, if q[4] == 0 then 1.5 else nil, q[4])
	end

	-- za ścianami: piramidy, wydmy i ostańce wystają z chmur; słońce wisi tylko nad pustynią
	k.daj("piramida", CF(-172, DNO - 2, -34) * KAT(0, -pi / 2 + 0.3, 0), V3(66, 84, 66))
	k.daj("piramida", CF(-150, DNO - 2, 62) * KAT(0, -pi / 2 - 0.2, 0), V3(40, 52, 40), { a = RGB(252, 200, 140), b = RGB(244, 182, 122) })
	k.daj("piramida", CF(188, DNO - 2, 20) * KAT(0, pi / 2 - 0.2, 0), V3(56, 72, 56), { a = RGB(252, 204, 150), b = RGB(246, 188, 134) })
	for _, q in { { -112, 10, 42, 12, J1 }, { 112, 48, 44, 13, J2 }, { 116, -20, 46, 14, J1 }, { -118, -56, 40, 10, J2 }, { -270, 10, 110, 34, S1 }, { 290, -30, 120, 38, S1 } } do
		k.daj("wzgorze", CF(q[1], DNO - 2, q[2]) * KAT(0, q[2] * 0.7, 0), V3(q[3] * 1.3, q[4] - DNO + 2, q[3] * 1.1), { z = q[5] })
	end
	for i, q in { { 120, -56, 3.2 }, { 142, 60, 3.6 }, { -122, 30, 3.0 }, { -230, 70, 5 }, { 240, -70, 5.4 } } do
		k.daj("mesa", CF(q[1], DNO + 8, q[2]) * KAT(0, i * 1.3, 0), V3(q[3], q[3] * (0.9 + 0.4 * los(i, 52)), q[3]))
	end
	local cz = k.daj("slonce", CF(), 40).cz
	for _, p in cz do -- słońce prowadzi Swiat razem z niebem
		p.Transparency = 1
		local i = table.find(k.cz, p)
		table.remove(k.cz, i)
		table.remove(k.cf, i)
	end
	Swiat.slonce(cz)
	O.chmury(k, { { -158, -12, -90, 13 }, { 160, -12, -84, 13 }, { 156, -13, 86, 14 }, { -210, 74, 30, 11 }, { 220, 82, -10, 12 } }, RGB(255, 248, 232), RGB(255, 226, 196))
end
return st
