--!optimize 2
-- STREFA CANDY: cukierkowa wyspa w niebie o zachodzie. Płot z cukrowych lasek, łuk z cukierków za bramką, lizaki, drzewka z waty, gwiazdki.
local Wspolne = game:GetService("ReplicatedStorage"):WaitForChild("Pojedynek"):WaitForChild("Wspolne")
local L = require(Wspolne:WaitForChild("Klocki"))
local S = require(Wspolne:WaitForChild("Siatki"))
local B = require(script.Parent.Bryly)
local O = require(script.Parent.Ozdoby)
local V3, CF, RGB, KAT = Vector3.new, CFrame.new, Color3.fromRGB, CFrame.Angles
local sin, cos, pi, abs = math.sin, math.cos, math.pi, math.abs
local NEON = Enum.Material.Neon
local los = O.los
local ROZ, KREM, BLEKIT, LILA, MIETA, CYTRYNA = RGB(248, 134, 208), RGB(255, 240, 250), RGB(120, 196, 250), RGB(172, 138, 244), RGB(116, 224, 196), RGB(255, 216, 120)
local CUKIERKI = { ROZ, BLEKIT, LILA, CYTRYNA, MIETA }
local PION = KAT(-pi / 2, 0, 0) -- obręcz leżąca → stojąca, kąty 0–pi nad ziemią

local st = {
	niebo = { { 0, RGB(120, 92, 214) }, { 0.36, RGB(186, 104, 214) }, { 0.5, RGB(236, 128, 206) }, { 0.60, RGB(150, 104, 222) }, { 0.74, RGB(84, 88, 212) }, { 1, RGB(58, 74, 190) } },
	obrzeze = RGB(110, 214, 132), brzeg = KREM, krople = 3.2,
	warstwy = { RGB(238, 146, 206), RGB(255, 214, 190), RGB(188, 128, 226), RGB(134, 106, 212) },
	linie = RGB(255, 250, 255), pasy = { RGB(122, 222, 140), RGB(98, 204, 126) }, punkt = { ROZ, KREM, ROZ },
	trybuny = { LILA, RGB(146, 116, 226) },
	futra = { RGB(244, 150, 66), RGB(250, 240, 236), RGB(116, 108, 140), RGB(250, 190, 210), RGB(160, 200, 246), RGB(236, 200, 130) },
	koszulki = CUKIERKI, cien = RGB(38, 62, 96),
	ozdoby = { "lizak", "wata", "pianka", "wysepka" },
}

local function gwiazda(kol, wn) -- zaokrąglona gwiazdka z poświatą (kształt z areny Sonic Fracture)
	local em = L.siatka()
	L.naroza(em, 0.72)
	local N = 40
	local a, c, p, z = em:AddColor(S.E(wn), 1), em:AddColor(S.E(kol), 1), em:AddColor(S.E(kol), 0.35), em:AddColor(S.E(kol), 0)
	local function k(j, d)
		local f = j / N * 2 * pi
		local x = abs((f * 5 / (2 * pi)) % 1 - 0.5) * 2
		return V3(sin(f), cos(f), 0) * (0.25 + 0.25 * x ^ 1.35 * (1 - 0.10 * x ^ 8) + d)
	end
	local function troj(q, w, e, kq, kw, ke) em:SetFaceColors(em:AddTriangle(em:AddVertex(q), em:AddVertex(w), em:AddVertex(e)), { kq, kw, ke }) end
	for j = 0, N - 1 do
		local a0, a1, b0, b1, c0, c1 = k(j, -0.05), k(j + 1, -0.05), k(j, 0), k(j + 1, 0), k(j, 0.12), k(j + 1, 0.12)
		troj(Vector3.zero, a0, a1, a, a, a)
		troj(a0, b0, b1, c, c, c)
		troj(a0, b1, a1, c, c, c)
		troj(b0, c0, c1, p, z, z)
		troj(b0, c1, b1, p, z, p)
	end
	local m = L.czesc(em, NEON, 0.02)
	m.DoubleSided = true
	return m
end

function st.wzory(k)
	k.wzor("slupekC", function(w) -- cukrowa laska z kulką, wys. 2.8
		for i, n in { "roz", "krem", "roz", "krem" } do w(n, if n == "roz" then ROZ else KREM):cien(0.86, 1):walec(CF(0, -0.02 + 0.5 * i - 0.25, 0), 0.32, 0.54, 0.05, 10) end
		w("kulka", ROZ):cien(0.8, 1):kula(CF(0, 2.32, 0), V3(1, 1, 1), 12, 8)
	end)
	k.wzor("wstegaC", function(w) -- odcinek długości 1 wzdłuż Z
		w("w", KREM):cien(0.82, 1):pudlo(CF(0, 1.45, 0), V3(0.26, 0.42, 1), 0.12):pudlo(CF(0, 0.7, 0), V3(0.22, 0.3, 1), 0.1)
	end)
	k.wzor("lukC", function(w) -- łuk z cukierków, promień 17
		for i = 0, 23 do
			local n = i % 4
			w(if n == 0 then "roz" elseif n == 2 then "blekit" else "krem", if n == 0 then ROZ elseif n == 2 then BLEKIT else KREM):cien(0.82, 1):obrecz(PION, 17, 1.15, 3, 10, (i + 0.08) / 24 * pi, 0.84 / 24 * pi)
		end
		w("neon", RGB(150, 232, 250), NEON):obrecz(PION, 15.3, 0.3, 40, 6, 0, pi)
		-- medalion z łapą na szczycie i dwie wielkie kule u podstawy
		w("medal", LILA):cien(0.8, 1):placek(CF(0, 17.2, 0) * B.NA_PRZOD, B.kolo(0.01, 30), { { 2.7, -1.4 }, { 3.1, -1.0 }, { 3.1, 1.0 }, { 2.7, 1.4 } })
		w("krem"):lapa(CF(0, 17.05, -1.4) * B.NA_PRZOD, 1.6, 0.7, 12):lapa(CF(0, 17.05, 1.4) * KAT(0, pi, 0) * B.NA_PRZOD, 1.6, 0.7, 12)
		for _, x in { -1, 1 } do w("medal"):kula(CF(x * 17, 0.4, 0), V3(4.6, 3.6, 4.6), 16, 9) end
	end)
end

function st.buduj(c)
	local k, W, D = c.k, c.W, c.D
	c.plot(6.5, function(p, nr)
		k.daj("slupekC", CF(p), nil, { kulka = CUKIERKI[nr % 5 + 1] })
		k.cien(CF(p), 0.7, 0.7, 0.28)
	end, function(a, b) k.daj("wstegaC", CFrame.lookAt((a + b) / 2, b), V3(1, 1, (b - a).Magnitude)) end)
	k.daj("lukC", CF(0, -0.5, W.z0 + 1))

	local function lizak(x, z, sk, kol, obr)
		k.daj("lizak", CF(x, 0, z) * KAT(0, obr or 0, 0), sk, { tarcza = kol })
		k.cien(CF(x, 0, z), 0.7 * sk, 0.7 * sk)
	end
	local function wata(x, z, sk, kol)
		k.daj("wata", CF(x, 0, z) * KAT(0, x + z, 0), sk, { korona = kol })
		k.cien(CF(x, 0, z), 1.6 * sk, 1.6 * sk)
	end
	for _, x in { -1, 1 } do
		lizak(x * 14.4, W.z0 + 5, 1.8, ROZ)
		lizak(x * 24, W.z0 + 3.4, 2.4, BLEKIT)
		wata(x * 19, W.z0 + 4, 1.7, RGB(250, 150, 220))
		wata(x * (W.x - 4.5), W.z0 + 6, 2.3, RGB(150, 200, 250))
		wata(x * (W.x - 9.5), W.z0 + 3.2, 1.5, RGB(200, 160, 250))
		-- boki przed trybunami i za nimi
		lizak(x * (W.x - 4.6), -26.5, 1.7, CYTRYNA, -x * 0.7)
		wata(x * (W.x - 4.2), 52, 2.1, RGB(250, 160, 226))
		lizak(x * (W.x - 6), 59, 2.0, LILA, x * 2.4)
		for i, q in { { 33, -22.5 }, { 36.5, 48 }, { 31.5, 63 }, { 21.5, -40.2 } } do
			k.daj("pianka", CF(x * q[1], 0, q[2]) * KAT(0, i * 2.1 + x, 0), 1.3, { a = CUKIERKI[i], c = CUKIERKI[i % 5 + 2] or ROZ })
			k.cien(CF(x * q[1], 0, q[2]), 1.4, 1.2, 0.26)
		end
		-- tył: widać go, gdy kamera skilla patrzy na kotka od bramki
		wata(x * 26, W.z1 - 4.5, 2.2, RGB(150, 200, 250))
		lizak(x * 18, W.z1 - 5, 2.0, ROZ, pi)
		wata(x * 9.5, W.z1 - 4, 1.8, RGB(250, 150, 220))
	end

	-- tło: chmury pod wyspą i dookoła, latające wyspy, gwiazdki
	local ch = {}
	for i = 1, 24 do
		local f = i / 24 * 2 * pi
		table.insert(ch, { cos(f) * 168, -27 + 8 * los(i, 115), 10 + sin(f) * 176, 12 + 6 * los(i, 114) })
	end
	for i, q in { { -92, 60, -165 }, { -30, 88, -190 }, { 46, 74, -178 }, { 112, 78, -150 }, { -70, 66, 150 }, { 60, 74, 160 } } do table.insert(ch, { q[1], q[2], q[3], 6 + 3.5 * los(i, 116) }) end
	O.chmury(k, ch, RGB(255, 196, 236), RGB(208, 156, 250))
	for i, q in { { -62, 24, -96, 5.6 }, { 66, 30, -104, 6 }, { -24, 47, -140, 4.2 }, { 30, 42, -128, 3.6 }, { -100, 46, -120, 6 }, { 104, 52, -128, 5.6 }, { -78, 22, 40, 5 }, { 82, 28, 26, 5.4 }, { -40, 30, 128, 5 }, { 46, 26, 122, 5.4 } } do
		local cf, r = CF(q[1], q[2], q[3]) * KAT(0, i * 1.3, 0), q[4]
		k.daj("wysepka", cf, r, { dol = if i % 2 == 0 then RGB(188, 130, 230) else RGB(240, 146, 206) })
		k.daj("wata", cf * CF(-0.8 * r, 0, 0.2), r * 0.6, { korona = if i % 2 == 0 then RGB(250, 160, 226) else RGB(150, 206, 250) })
		k.daj("lizak", cf * CF(0.9 * r, 0, 0) * KAT(0, -i * 1.3, 0), r * 0.5, { tarcza = CUKIERKI[i % 5 + 1] })
	end
	local wz = { gwiazda(RGB(255, 206, 120), RGB(255, 250, 220)), gwiazda(RGB(255, 120, 214), RGB(255, 214, 246)), gwiazda(RGB(110, 226, 255), RGB(214, 246, 255)) }
	for i, q in { { V3(-34, 20, -58), 5 }, { V3(33, 22, -60), 5.5 }, { V3(-13, 31, -90), 6 }, { V3(17, 35, -96), 5 }, { V3(56, 34, -84), 7 }, { V3(-58, 38, -84), 7 }, { V3(2, 46, -110), 6 } } do
		local m = wz[i % 3 + 1]:Clone()
		m.Name, m.Size, m.Parent = "Gwiazda", m.Size * q[2], c.s.dom
		c.rusza({ cz = { m } }, function(t) return CF(q[1] + V3(0, 0.8 * sin(t * 0.9 + i * 1.7), 0)) * KAT(0, 0, 0.22 * sin(t * 0.7 + i * 1.7)) end)
	end
	for _, m in wz do m:Destroy() end
end
return st
