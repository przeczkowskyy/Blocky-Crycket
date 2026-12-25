--!optimize 2
-- PAS 1, TRAWA: łąka na wsi w słoneczny dzień. Drewniany płot, żywopłot na murku, wiatrak z kręcącymi się śmigłami, stodoła, jabłonie, pagórki i owce.
-- Wejście z placu: dwa wielkie drzewa, a między nimi wisi drewniany szyld.
local O = require(script.Parent.Ozdoby)
local V3, CF, RGB, KAT = Vector3.new, CFrame.new, Color3.fromRGB, CFrame.Angles
local sin, cos, pi = math.sin, math.cos, math.pi
local los = O.los
local BIEL, DREWNO, CZERW, ZOLTY, BLEKIT = RGB(255, 252, 244), RGB(222, 156, 96), RGB(240, 84, 72), RGB(255, 206, 76), RGB(84, 164, 250)
local KWIATY = { RGB(255, 252, 244), RGB(255, 128, 150), RGB(255, 210, 84), RGB(150, 160, 255) }
local DNO = -18 -- morze chmur, z którego wystają wzgórza za ścianami

local st = {
	ziemia = RGB(112, 200, 84), brzeg = RGB(150, 226, 104), mur = "murT", wieza = { trzon = RGB(240, 226, 210), pas = DREWNO, kula = CZERW },
	linie = RGB(255, 255, 250), pasy = { RGB(136, 218, 98), RGB(114, 202, 86) }, punkt = { BIEL, CZERW, BIEL },
	trybuny = { RGB(214, 148, 92), RGB(186, 120, 74) },
	futra = { RGB(244, 150, 66), RGB(250, 240, 230), RGB(120, 112, 128), RGB(196, 140, 92), RGB(236, 200, 130), RGB(92, 84, 104) },
	koszulki = { CZERW, BLEKIT, ZOLTY, BIEL, RGB(92, 196, 96) }, flaga = CZERW, cien = RGB(30, 84, 52),
	ozdoby = { "drzewo", "jablka", "krzak", "kwiaty", "trawka", "siano" },
}
function st.slupek(w, cf)
	w("drewno", DREWNO):cien(0.72, 1):pudlo(cf * CF(0, 1.05, 0), V3(0.62, 2.5, 0.62), 0.16)
	w("czubek", RGB(255, 226, 176)):cien(0.86, 1):pudlo(cf * CF(0, 2.36, 0), V3(0.84, 0.34, 0.84), 0.15)
end
function st.przeslo(w, a, b)
	local s = w("z", RGB(240, 180, 118)):cien(0.8, 1)
	for _, y in { 0.92, 1.72 } do s:pudlo(CF((a + b) / 2 + V3(0, y, 0)), V3(0.26, 0.42, (b - a).Magnitude), 0.12) end
end

function st.wzory(k)
	k.wzor("olbrzym", function(w) -- wielkie drzewo przy wejściu, wys. 25, konar w +X
		local s = w("pien", RGB(166, 104, 62)):cien(0.72, 1)
		s:rura({ V3(0, -0.4, 0), V3(0.2, 4, 0), V3(-0.3, 9, 0.2), V3(0, 14, 0), V3(0.4, 18.5, 0) }, function(x) return 2.3 - 1.2 * x end, 11)
		s:rura({ V3(0, 13.4, 0), V3(2.6, 17.0, 0), V3(5.4, 19.4, 0), V3(9.4, 20.4, 0) }, function(x) return 1.0 - 0.45 * x end, 8)
		s:rura({ V3(-0.2, 10, 0), V3(-2.8, 13.0, 0.6), V3(-4.6, 16.0, 0.8) }, 0.6, 7)
		for j = 0, 4 do s:rura({ V3(0, 1.2, 0), V3(2.3 * cos(j * 1.26), 0.4, 2.3 * sin(j * 1.26)), V3(3.6 * cos(j * 1.26), -0.3, 3.6 * sin(j * 1.26)) }, 0.75, 7) end
		local l = w("lisc", RGB(92, 194, 72)):cien(0.64, 1)
		for i, q in { { 0, 21.6, 0, 10 }, { -5.2, 18.6, 0.6, 7.6 }, { 5.0, 21.2, 0.4, 7.2 }, { 1, 24.4, -0.6, 7 }, { -3.4, 22.6, -1.4, 7 }, { 0.6, 19.2, -3.8, 6.4 }, { 0.4, 19.4, 3.6, 6.4 }, { 9.0, 21.2, 0, 4.6 } } do l:kula(CF(q[1], q[2], q[3]), V3(1, 0.82, 0.96) * q[4], 13, 9) end
		for i = 1, 12 do
			local f = i * 2.4
			w("owoc", RGB(255, 128, 150)):kula(CF(5.4 * cos(f), 20.4 + 3.6 * los(i, 41), 4.4 * sin(f)), V3(1, 1, 1) * 1.1, 8, 5)
		end
	end)
	k.wzor("sznury", function(w) -- lina między konarami i dwa powrozy do szyldu; środek szyldu w zerze
		local p = {}
		for i = 0, 12 do
			local x = -1 + i / 6
			p[i + 1] = V3(x * 22, 2.0 + 1.6 * x * x, 0)
		end
		w("lina", RGB(250, 226, 178)):cien(1):rura(p, 0.16, 6)
		for _, x in { -1, 1 } do w("lina"):rura({ V3(x * 11.5, 2.5, 0), V3(x * 11.5, 0.8, 0) }, 0.16, 6) end
	end)
	k.wzor("chorag", function(w) w("ch"):cien(0.8, 1):plachta(CF(), { { V3(-0.62, 0, 0), V3(0, 0, 0), V3(0.62, 0, 0) }, { V3(-0.34, -0.75, 0.05), V3(0, -0.78, 0.08), V3(0.34, -0.75, 0.05) }, { V3(-0.07, -1.35, 0), V3(0, -1.42, 0), V3(0.07, -1.35, 0) } }) end)
	k.wzor("wiatrak", function(w) -- wys. 13, przód w −Z
		w("mur", RGB(255, 242, 220)):cien(0.78, 1):toczone(CF(), { { 2.9, 0.9 }, { 2.55, 4.0 }, { 2.2, 8.6 } }, 20)
		w("kamien", RGB(186, 172, 170)):cien(0.8, 1):toczone(CF(), { { 0, -0.1 }, { 3.3, -0.1 }, { 3.35, 0.7 }, { 3.0, 1.2 }, { 2.7, 1.25 } }, 20)
		w("dach", CZERW):cien(0.80, 1):toczone(CF(), { { 0, 8.3 }, { 2.75, 8.3 }, { 2.95, 8.6 }, { 2.7, 9.0 }, { 1.5, 11.0 }, { 0.45, 12.6 }, { 0, 12.8 } }, 20)
		w("belki", RGB(170, 106, 62)):cien(0.8, 1):obrecz(CF(0, 5.0, 0), 2.50, 0.2, 24, 6):pudlo(CF(0, 2.2, -2.75) * KAT(0.1, 0, 0), V3(1.9, 3.1, 0.5), 0.2):walec(CF(0, 9.6, -2.3) * KAT(pi / 2, 0, 0), 0.34, 2.4, 0.1, 10)
		w("okno", RGB(255, 214, 110)):kula(CF(0, 6.7, -2.32), V3(1.25, 1.25, 0.4), 14, 6)
		w("belki"):obrecz(CF(0, 6.7, -2.38) * KAT(pi / 2 + 0.08, 0, 0), 0.68, 0.14, 18, 6)
	end)
	k.wzor("smigla", function(w) -- cztery śmigła, promień 6.4, oś Z
		w("piasta", CZERW):kula(CF(0, 0, -0.1), V3(1.2, 1.2, 1.0), 12, 8)
		for i = 0, 3 do
			local cf = KAT(0, 0, i * pi / 2)
			w("belka", RGB(170, 106, 62)):cien(1):pudlo(cf * CF(0, 3.2, 0), V3(0.3, 6.4, 0.3), 0.1)
			for j = 0, 3 do w("belka"):pudlo(cf * CF(0.72, 2.0 + 1.35 * j, 0.04), V3(1.6, 0.16, 0.16), 0.06) end
			w("plotno", BIEL):cien(1):pudlo(cf * CF(0.82, 4.0, 0.12), V3(1.36, 4.6, 0.1), 0.04)
		end
	end)
	k.wzor("stodola", function(w) -- szer. 10, wys. 10, przód w −Z
		w("sciany", CZERW):cien(0.76, 1):pudlo(CF(0, 3.2, 0), V3(10, 6.6, 12), 0.2):pudlo(CF(0, 6.9, 0) * KAT(0, 0, pi / 4), V3(5.6, 5.6, 11.8), 0.2)
		for _, x in { -1, 1 } do
			w("dach", RGB(112, 92, 128)):cien(0.82, 1):pudlo(CF(x * 3.05, 8.6, 0) * KAT(0, 0, -x * 0.72), V3(8.0, 0.6, 13.2), 0.25)
			w("biel", BIEL):pudlo(CF(x * 4.9, 3.2, -6), V3(0.5, 6.4, 0.4), 0.1):pudlo(CF(x * 2.1, 2.4, -6.05), V3(0.4, 4.6, 0.4), 0.1):pudlo(CF(0, 2.4, -6.05) * KAT(0, 0, x * 0.75), V3(0.36, 5.8, 0.36), 0.1)
		end
		w("biel"):pudlo(CF(0, 4.7, -6.05), V3(4.6, 0.4, 0.4), 0.1):pudlo(CF(0, 7.4, -6.0), V3(1.8, 1.8, 0.4), 0.15)
	end)
	k.wzor("owca", function(w) -- wys. 2.3, głowa w −Z
		local s = w("welna", RGB(255, 250, 240)):cien(0.78, 1)
		for _, q in { { 0, 1.35, 0.1, 1.9 }, { 0.45, 1.5, 0.75, 1.4 }, { -0.45, 1.45, 0.8, 1.4 }, { 0, 1.7, 0.3, 1.5 }, { 0, 1.35, -0.55, 1.4 }, { 0, 2.0, -0.95, 0.8 } } do s:kula(CF(q[1], q[2], q[3]), V3(1, 0.9, 1) * q[4], 9, 6) end
		local g = w("glowa", RGB(74, 60, 78)):cien(0.9, 1):kula(CF(0, 1.6, -1.3), V3(0.85, 0.95, 0.9), 10, 7)
		for _, x in { -1, 1 } do
			g:kula(CF(x * 0.55, 1.72, -1.15) * KAT(0, 0, -x * 0.5), V3(0.6, 0.26, 0.3), 7, 5)
			for _, z in { -0.5, 0.8 } do g:walec(CF(x * 0.42, 0.35, z), 0.16, 0.9, 0.05, 7) end
			w("welna"):kula(CF(x * 0.2, 1.72, -1.7), V3(0.2, 0.26, 0.12), 6, 4)
		end
	end)
	k.wzor("gora", function(w) -- odległa góra ze śniegiem: promień 1, wys. 1
		local function f(u, y) return (1 - y) ^ 1.15 * (1 + 0.12 * sin(u * 2 * pi * 5) + 0.05 * sin(u * 2 * pi * 9 + 2)) end
		w("skala", RGB(134, 170, 226)):cien(0.92, 1):powloka(30, 5, function(u, v) return V3(cos(u * 2 * pi) * f(u, v), v, sin(u * 2 * pi) * f(u, v)) end, function() return V3(0, -1, 0) end, true)
		w("snieg", RGB(250, 252, 255)):powloka(30, 3, function(u, v)
			local y = 0.64 + 0.07 * sin(u * 2 * pi * 5 + 1.4) + (0.37 - 0.07 * sin(u * 2 * pi * 5 + 1.4)) * v
			local r = f(u, math.min(y, 1)) + 0.012
			return V3(cos(u * 2 * pi) * r, y, sin(u * 2 * pi) * r)
		end, function() return V3(0, -1, 0) end, true)
	end)
end

function st.buduj(c)
	local k, LD, daj = c.k, c.LD, c.daj
	-- wejście z placu: szyld wisi wysoko, żeby ze startu było pod nim widać murawę i bramkę
	local zw = LD.OD - 3.4
	local gui
	for _, x in { -1, 1 } do
		k.cien(CF(x * 32.4, 0, zw), 5.5, 5, 0.4)
		c.K.zaslona(k.zbierz(function() k.daj("olbrzym", CF(x * 32.4, -0.1, zw) * KAT(0, if x > 0 then pi else 0, 0)) end), V3(x * 32.4, 0, zw + c.zl), 5, 26, 4)
	end
	local szyld = CF(0, 18.4, zw) * KAT(0, pi, 0)
	local cz = k.zbierz(function()
		gui = c.K.szyld(k, szyld, 25, 3.4, RGB(150, 90, 52), c.wpis.nazwa, BIEL, "LOBBY")
		table.move(c.K.szyld(k, szyld * CF(0, -2.6, -0.1), 9, 1.7, RGB(62, 40, 120), "POWER " .. c.sila, RGB(255, 226, 150), "SHOPS & PENS"), 1, 2, 3, gui)
		k.daj("sznury", szyld)
		for i = 0, 11 do
			local x = -20.4 + 3.4 * i + (if i > 5 then 3.4 else 0) - 1.7
			if math.abs(x) > 13 then k.daj("chorag", CF(x, 20.2 + 1.6 * (x / 22) ^ 2, zw), 1.2, { ch = KWIATY[i % 4 + 1] }) end
		end
	end)
	c.K.zaslona(cz, V3(0, 15.4, zw + c.zl), 13, 6, 0.8, gui)

	-- po lewej za trybuną wiatrak, po prawej stodoła
	local wi = CF(-47, 0, -33) * KAT(0, pi - 0.75, 0)
	c.K.zaslona(k.daj("wiatrak", wi, 1.35).cz, wi.Position + V3(0, 0, c.zl), 4.2, 17, 4.2)
	k.cien(wi, 6.2, 6.2, 0.42)
	local os = wi * CF(0, 9.6 * 1.35, -4.9)
	c.rusza(k.daj("smigla", os, 1.3), function(t) return os * KAT(0, 0, t * 0.55) end)
	local sto = CF(52, 0, -34) * KAT(0, pi + 0.8, 0)
	c.K.zaslona(k.daj("stodola", sto, 1.25).cz, sto.Position + V3(0, 0, c.zl), 8.5, 12, 8.5)
	k.cien(sto, 9, 9.6, 0.42)

	-- pagórki między trybunami a ścianą; drzewa stoją na nich
	local J1, J2, S1 = RGB(126, 208, 88), RGB(150, 220, 98), RGB(100, 190, 84)
	for _, q in { { -60, 34, 21, 5.6, J1 }, { -57, 2, 19, 4.4, J2 }, { 59, 28, 22, 6, J2 }, { 60, -4, 18, 4.6, J1 }, { -64, 62, 15, 3.4, J2 }, { 64, 60, 16, 3.6, J1 } } do
		k.daj("wzgorze", CF(q[1], -0.2, q[2]) * KAT(0, q[1], 0), V3(q[3], q[4], q[3] * 0.9), { z = q[5] })
	end
	for i, q in { -- x, z, skala, wysokość ziemi
		{ -60, 33, 2.1, 5.2 }, { -51, 22, 1.5, 3.0 }, { -66, 44, 1.7, 3.2 }, { -58, -1, 1.8, 4.0 }, { -66, 10, 1.5, 2.4 }, { -40, -46, 1.7, 0 }, { -64, -24, 2.0, 0 }, { -31, -40, 1.5, 0 }, { -66, 66, 1.5, 3 },
		{ 59, 27, 2.2, 5.6 }, { 50, 40, 1.5, 2.6 }, { 67, 14, 1.8, 2.2 }, { 61, -5, 1.6, 4.2 }, { 34.5, -40, 2.1, 0 }, { 42, -48.6, 1.4, 0 }, { 67, -20, 1.8, 0 }, { 66, 63, 1.5, 3.2 },
	} do
		daj("drzewo", q[1], q[2], q[3], i * 1.3, if i % 3 == 0 then { korona = RGB(130, 206, 78) } else nil, if q[4] == 0 then 2.0 else nil, q[4])
		if i % 4 == 2 then daj("jablka", q[1], q[2], q[3], i * 1.3, nil, nil, q[4]) end
	end
	for _, x in { -1, 1 } do
		daj("siano", x * 40, 52.5, 1.5, x * 0.5, nil, 1.3)
		daj("siano", x * 43.4, 56, 1.5, x * 1.4, nil, 1.3)
		daj("siano", x * 36, -27.6, 1.35, x * 1.1, nil, 1.3)
		for i, q in { { 33.6, 52, 1.5 }, { 37, 63.4, 1.6 }, { 31.6, -30.4, 1.3 }, { 46, 47, 1.5 }, { 30.8, -49, 1.4 } } do daj("krzak", x * q[1], q[2], q[3], x * 3 + i, if i % 2 == 0 then { lisc = RGB(126, 204, 84) } else nil, 1.6) end
	end
	for i, q in { { -44, 60, 1.2 }, { -51, 53, 1.1 }, { 46, 62, 1.2 }, { 37, -20, 1.1 }, { -38, -20.4, 1.1 }, { 42.6, 2, 1.1 } } do daj("owca", q[1], q[2], q[3], i * 2.1, nil, 1.3) end
	for _, z in { 40, -20 } do
		c.drobne(z, function() -- kwiaty i trawa przy płocie
			for _, x in { -1, 1 } do
				for i = 0, 6 do
					local zz = z - 26 + i * 8.6 + 2 * los(i, 41)
					if i % 2 == 0 then daj("kwiaty", x * (28.9 + 0.8 * los(i, 42)), zz, 1.05, i, { platki = KWIATY[(i // 2 + (if z > 0 then 1 else 0)) % 4 + 1] }) else daj("trawka", x * 28.9, zz, 1.2, i) end
				end
			end
		end)
	end

	-- za ścianami: wzgórza z drzewami, dalej góry, wszystko wystaje z chmur
	local S2, D1, D2 = RGB(168, 218, 104), RGB(120, 200, 146), RGB(142, 208, 170)
	for _, q in { -- x, z, promień, wysokość nad ziemią, barwa
		{ -112, 44, 42, 15, J1 }, { -118, -18, 46, 19, J2 }, { 112, 34, 44, 17, J2 }, { 116, -26, 42, 14, J1 }, { -190, 20, 74, 34, S1 }, { 196, 6, 78, 36, S2 }, { -290, -60, 110, 48, D1 }, { 300, 40, 110, 46, D2 },
	} do k.daj("wzgorze", CF(q[1], DNO - 2, q[2]) * KAT(0, q[1], 0), V3(q[3] * 1.3, q[4] - DNO + 2, q[3] * 1.2), { z = q[5] }) end
	for i, q in { { -420, -20, 150, 92 }, { -400, 130, 130, 74 }, { 420, -50, 150, 98 }, { 410, 100, 140, 80 } } do k.daj("gora", CF(q[1], DNO - 2, q[2]) * KAT(0, i * 1.1, 0), V3(q[3], q[4], q[3] * 0.8)) end
	for i, q in { { -104, 13.0, 40, 3.2 }, { -114, 17.2, -14, 3.4 }, { -92, 8, 0, 2.8 }, { 104, 14.6, 30, 3.3 }, { 112, 12.2, -22, 3.2 }, { 94, 8, 6, 2.6 } } do
		k.daj("drzewo", CF(q[1], q[2], q[3]) * KAT(0, i * 1.9, 0), q[4], if i % 3 == 1 then { korona = RGB(130, 206, 78) } else nil)
	end
	O.chmury(k, { { -150, -12, 60, 13 }, { -160, -13, -46, 14 }, { 152, -12, 66, 14 }, { 162, -13, -40, 13 }, { -240, 60, 10, 13 }, { 236, 66, -20, 14 }, { -300, 88, 100, 13 } }, RGB(255, 255, 255), RGB(232, 244, 255))
end
return st
