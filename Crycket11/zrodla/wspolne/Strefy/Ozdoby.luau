--!optimize 2
-- Ozdoby wspólne dla lobby i stref: przepisy na wzory (Bryly.wzor). Każda stoi na y = 0, przód ma w −Z, rozmiar przy skali 1 w komentarzu.
-- Ozdoby.daj(k, { "lizak", "wata" }) przygotowuje wzory, potem k.daj("lizak", cf, skala, { kolor = … }).
local B = require(script.Parent.Bryly)
local V3, CF, RGB, KAT = Vector3.new, CFrame.new, Color3.fromRGB, CFrame.Angles
local sin, cos, pi, abs = math.sin, math.cos, math.pi, math.abs
local TAU = 2 * pi
local KREM, BIEL = RGB(255, 240, 250), RGB(255, 252, 255)
local STOJ = KAT(pi / 2, 0, 0) -- krążek z osi pionowej na stojący, przodem w −Z i +Z
local function los(i, z)
	local x = sin(i * 127.1 + z * 311.7) * 43758.5453
	return x - math.floor(x)
end
local O = {}
local P = {}

---------------------------------------------------------------- słodycze
function P.lizak(w) -- wys. 5, tarcza o promieniu 1.4
	w("kij", KREM):cien(0.8, 1):walec(CF(0, 1.7, 0), 0.13, 3.4, 0.05, 8)
	local t = CF(0, 3.6, 0) * STOJ
	w("tarcza", RGB(248, 134, 208)):cien(0.86, 1):walec(t, 1.4, 0.55, 0.22, 26)
	for _, z in { -1, 1 } do -- ślimak z dwóch ramion po obu stronach
		for a = 0, 1 do
			local pkt = {}
			for i = 0, 16 do
				local x = i / 16
				local f = a * pi + x * 2.6 * pi
				pkt[i + 1] = t * V3(cos(f) * (0.12 + 1.06 * x), z * 0.27, sin(f) * (0.12 + 1.06 * x))
			end
			w("slimak", KREM):rura(pkt, function(x) return 0.10 + 0.07 * x end, 5)
		end
	end
	w("wstazka", RGB(255, 216, 120)):kula(CF(0, 2.05, -0.1), V3(0.3, 0.3, 0.3), 8, 5):kula(CF(-0.36, 2.1, -0.1) * KAT(0, 0, 0.4), V3(0.7, 0.42, 0.22), 8, 5):kula(CF(0.36, 2.1, -0.1) * KAT(0, 0, -0.4), V3(0.7, 0.42, 0.22), 8, 5)
end
function P.wata(w) -- drzewko z waty cukrowej, wys. 4.6
	w("pien", RGB(226, 168, 214)):cien(0.75, 1):rura({ V3(0, -0.2, 0), V3(0.06, 0.7, 0), V3(-0.04, 1.5, 0.03), V3(0, 2.3, 0) }, function(x) return 0.30 - 0.10 * x end, 8)
	local s = w("korona", RGB(250, 150, 220)):cien(0.74, 1)
	for j = 1, 6 do
		local f = j / 6 * TAU
		s:kula(CF(cos(f) * 0.86, 2.7 + 0.34 * sin(f * 2), sin(f) * 0.86), V3(1.75, 1.6, 1.75), 9, 6)
	end
	s:kula(CF(0, 3.6, 0), V3(2.0, 1.9, 2.0), 10, 7):kula(CF(0.2, 2.5, 0), V3(2, 1.6, 2), 9, 6)
end
function P.pianka(w) -- kępa pianek i cukierków przy ziemi, wys. 1
	w("a", RGB(255, 170, 214)):cien(0.8, 1):walec(CF(-0.5, 0.45, 0) * KAT(0, 0.4, 0), 0.5, 0.9, 0.2, 12)
	w("b", KREM):cien(0.8, 1):walec(CF(0.55, 0.32, 0.3) * KAT(0, 0, 0.1), 0.42, 0.66, 0.18, 12)
	w("c", RGB(120, 196, 250)):cien(0.8, 1):kula(CF(0.2, 0.32, -0.6), V3(0.7, 0.7, 0.7), 10, 6)
end

---------------------------------------------------------------- łąka
function P.drzewo(w) -- liściaste, wys. 6
	w("pien", RGB(158, 98, 58)):cien(0.7, 1):rura({ V3(0, -0.3, 0), V3(0.05, 0.9, 0), V3(-0.05, 2.0, 0), V3(0, 3.0, 0) }, function(x) return 0.46 - 0.20 * x end, 8)
	w("pien"):rura({ V3(0, 1.7, 0), V3(0.5, 2.3, 0.1), V3(0.9, 2.9, 0.1) }, 0.15, 6)
	local s = w("korona", RGB(96, 190, 74)):cien(0.66, 1)
	for j, q in { { 0, 4.3, 0, 3.2 }, { -1.15, 3.6, 0.2, 2.2 }, { 1.2, 3.7, 0.1, 2.3 }, { 0.2, 3.5, -1.05, 2.2 }, { -0.1, 3.6, 1.1, 2.2 }, { 0.3, 5.3, -0.1, 1.9 } } do s:kula(CF(q[1], q[2], q[3]), V3(1, 0.92, 1) * q[4], 11, 7) end
end
function P.jablka(w) -- owoce do drzewa (ta sama skala i miejsce)
	for j = 1, 7 do
		local f = j * 2.4
		w("owoc", RGB(240, 70, 64)):kula(CF(cos(f) * 1.62, 3.5 + 1.7 * los(j, 3), sin(f) * 1.62), V3(0.42, 0.42, 0.42), 8, 5)
	end
end
function P.krzak(w) -- wys. 1.5
	local s = w("lisc", RGB(86, 182, 78)):cien(0.62, 1)
	for _, q in { { 0, 0.7, 0, 1.7 }, { -0.85, 0.5, 0.1, 1.25 }, { 0.9, 0.5, 0, 1.3 }, { 0.2, 0.45, -0.7, 1.1 } } do s:kula(CF(q[1], q[2], q[3]), V3(1, 0.92, 1) * q[4], 10, 6) end
end
function P.kwiaty(w) -- kępka: trzy kwiatki, wys. 1.1
	for j, q in { { 0, 1.0, 0, 0.34 }, { -0.55, 0.72, 0.3, 0.28 }, { 0.5, 0.62, 0.25, 0.26 } } do
		w("lodyga", RGB(74, 168, 80)):cien(0.7, 1):rura({ V3(q[1] * 0.4, -0.1, q[3] * 0.4), V3(q[1] * 0.8, q[2] * 0.6, q[3] * 0.8), V3(q[1], q[2], q[3]) }, 0.05, 5, true)
		local cf = CF(q[1], q[2], q[3]) * KAT(-0.7, j * 1.3, 0)
		for i = 1, 5 do
			local f = i / 5 * TAU
			w("platki", RGB(255, 255, 255)):cien(0.9, 1):kula(cf * CF(cos(f) * q[4] * 0.78, 0, sin(f) * q[4] * 0.78), V3(1, 0.42, 1) * q[4], 7, 4)
		end
		w("srodek", RGB(255, 196, 60)):cien(0.9, 1):kula(cf * CF(0, 0.06, 0), V3(0.8, 0.6, 0.8) * q[4], 8, 4)
	end
end
function P.trawka(w) -- kępka źdźbeł, wys. 0.9
	local s = w("lisc", RGB(96, 196, 84)):cien(0.6, 1)
	for j = 1, 7 do
		local f = j / 7 * TAU + los(j, 5)
		local d, h = 0.32 + 0.25 * los(j, 6), 0.6 + 0.35 * los(j, 7)
		s:rura({ V3(cos(f) * 0.12, -0.05, sin(f) * 0.12), V3(cos(f) * d * 0.5, h * 0.62, sin(f) * d * 0.5), V3(cos(f) * d, h, sin(f) * d) }, function(x) return 0.10 * (1 - 0.8 * x) end, 5, true)
	end
end
function P.siano(w) -- bela, wys. 1.7
	w("siano", RGB(240, 186, 88)):cien(0.78, 1):walec(CF(0, 0.85, 0) * KAT(0, 0, pi / 2), 0.88, 2.4, 0.16, 16)
	for _, x in { -0.6, 0.6 } do w("sznur", RGB(214, 120, 70)):obrecz(CF(x, 0.85, 0) * KAT(0, 0, pi / 2), 0.88, 0.06, 20, 5) end
end

---------------------------------------------------------------- pustynia
function P.kaktus(w) -- wys. 5
	local s = w("cialo", RGB(70, 170, 104)):cien(0.68, 1)
	s:rura({ V3(0, -0.2, 0), V3(0, 1.6, 0), V3(0, 3.2, 0), V3(0, 4.4, 0) }, function(x) return 0.62 - 0.08 * x end, 10)
	s:rura({ V3(0.3, 1.9, 0), V3(1.0, 1.9, 0), V3(1.4, 2.2, 0), V3(1.5, 2.8, 0), V3(1.5, 3.5, 0) }, 0.36, 9)
	s:rura({ V3(-0.3, 1.3, 0), V3(-0.9, 1.3, 0), V3(-1.25, 1.6, 0), V3(-1.32, 2.1, 0), V3(-1.32, 2.7, 0) }, 0.32, 9)
	local z = w("zebra", RGB(112, 206, 130)):cien(0.8, 1)
	for i = 0, 5 do
		local f = i / 6 * TAU
		z:rura({ V3(cos(f) * 0.61, 0.1, sin(f) * 0.61), V3(cos(f) * 0.59, 2.2, sin(f) * 0.59), V3(cos(f) * 0.54, 4.35, sin(f) * 0.54) }, 0.07, 4, true)
	end
	for i, q in { { 0, 5.0, 0 }, { 1.5, 3.95, 0 } } do
		for j = 1, 5 do
			local f = j / 5 * TAU
			w("kwiat", RGB(255, 104, 150)):kula(CF(q[1] + cos(f) * 0.24, q[2], q[3] + sin(f) * 0.24) * KAT(sin(f) * 0.5, 0, -cos(f) * 0.5), V3(0.34, 0.5, 0.34), 7, 5)
		end
	end
end
function P.palma(w) -- wys. 7
	local pkt = {}
	for i = 0, 6 do pkt[i + 1] = V3(0.9 * (i / 6) ^ 2, -0.2 + 6 * i / 6, 0) end
	w("pien", RGB(196, 134, 78)):cien(0.72, 1):rura(pkt, function(x) return 0.42 - 0.16 * x end, 9)
	for i = 1, 5 do w("pien"):obrecz(CF(0.9 * (i / 6) ^ 2, 6 * i / 6 - 0.2, 0) * KAT(0, 0, -0.1 * i), 0.42 - 0.026 * i, 0.09, 12, 5) end
	local s = w("lisc", RGB(72, 184, 96)):cien(0.62, 1)
	for j = 1, 8 do
		local cf = CF(0.9, 5.85, 0) * KAT(0, j / 8 * TAU, 0) * KAT(0.12 * (j % 2), 0, 0)
		local rz = {}
		for i = 0, 6 do
			local x = i / 6
			local sz, y, z = 0.62 * sin(pi * (0.12 + 0.86 * x)) ^ 0.8, 0.95 * sin(x * 2.2) - 1.5 * x * x, -3.4 * x
			rz[i + 1] = { V3(-sz, y - 0.28 * sz, z), V3(0, y, z), V3(sz, y - 0.28 * sz, z) }
		end
		s:plachta(cf, rz)
	end
	for j = 1, 3 do w("kokos", RGB(140, 84, 50)):kula(CF(0.9 + cos(j * 2.1) * 0.4, 5.6, sin(j * 2.1) * 0.4), V3(0.6, 0.6, 0.6), 9, 6) end
end
function P.skala(w) -- zaokrąglony głaz w dwóch warstwach, wys. 2.2, szer. 3.4
	w("dol", RGB(214, 132, 84)):cien(0.76, 1):pudlo(CF(0, 0.6, 0) * KAT(0, 0.2, 0), V3(3.4, 1.7, 2.6), 0.6, 2)
	w("gora", RGB(238, 168, 104)):cien(0.86, 1):pudlo(CF(0.2, 1.65, 0.05) * KAT(0, -0.25, 0), V3(2.4, 1.1, 1.9), 0.45, 2)
end
function P.mesa(w) -- ostaniec z pasów, wys. 10, szer. 8
	local pasy = { { 4.0, 0, 2.6 }, { 3.5, 2.6, 2.0 }, { 3.7, 4.6, 1.2 }, { 3.1, 5.8, 2.4 }, { 3.4, 8.2, 1.5 } }
	for i, q in pasy do
		local ob = B.obrys(20, function(u) return cos(u * TAU) * q[1] * (1 + 0.07 * sin(u * TAU * 3 + i)), sin(u * TAU) * q[1] * 0.8 * (1 + 0.06 * sin(u * TAU * 2 + i * 2)) end)
		w(if i % 2 == 1 then "a" else "b", if i % 2 == 1 then RGB(222, 118, 78) else RGB(246, 170, 104)):cien(0.8, 1):placek(CF(0, q[2], 0), ob, { { -0.3, -0.1 }, { 0, 0.25 }, { 0, q[3] - 0.25 }, { -0.35, q[3] + 0.05 } })
	end
end

---------------------------------------------------------------- niebo i wspólne
function P.chmura(w) -- szer. 4.4, wys. 1.8, środek w zerze
	local s = w("puch", RGB(255, 255, 255)):cien(0.80, 1)
	for _, q in { { 0, 0.1, 0, 2.1 }, { -1.2, -0.12, 0.1, 1.5 }, { 1.25, -0.1, 0, 1.6 }, { -0.55, 0.3, -0.25, 1.5 }, { 0.65, 0.35, 0.1, 1.5 }, { -2.0, -0.3, 0, 0.95 }, { 2.05, -0.3, 0.1, 0.95 } } do s:kula(CF(q[1], q[2], q[3]), V3(1, 0.82, 0.95) * q[4], 11, 7) end
end
function P.wzgorze(w) -- łagodne wzgórze albo wydma: promień 1, wys. 1 (skala to Vector3)
	w("z", RGB(255, 255, 255)):cien(0.80, 1):powloka(26, 9, function(u, v)
		local r = 1 - v
		return V3(cos(u * TAU) * r, 0.5 + 0.5 * cos(pi * r), sin(u * TAU) * r)
	end, function() return V3(0, -3, 0) end, true)
end
function P.wysepka(w) -- latająca wyspa: promień 2, wierzch na y = 0
	local ob = B.obrys(26, function(u) return cos(u * TAU) * 2 * (1 + 0.06 * sin(u * TAU * 3)), sin(u * TAU) * 1.7 * (1 + 0.05 * cos(u * TAU * 2)) end)
	w("wierzch", RGB(126, 220, 150)):cien(0.9, 1):placek(CF(), ob, { { -0.1, -0.3 }, { 0.02, -0.16 }, { -0.08, 0 }, { -0.5, 0.05 } })
	w("brzeg", KREM):cien(0.86, 1):placek(CF(), ob, { { -0.3, -0.35 }, { 0.02, function(o) return -0.42 - 0.24 * abs(sin(o[5] * TAU * 4.5)) end }, { 0.10, -0.22 }, { 0.02, -0.12 }, { -0.3, -0.1 } }, false)
	w("dol", RGB(236, 146, 206)):cien(0.62, 1):placek(CF(), ob, { { -1.45, -2.3 }, { -1.05, -1.7 }, { -0.55, -1.05 }, { -0.16, -0.45 }, { -0.12, -0.2 } })
end
function P.pilka(w) -- promień 1, środek w zerze: biała kula z ciemnymi łatami
	w("biel", RGB(255, 250, 244)):cien(0.86, 1):kula(CF(), V3(2, 2, 2), 20, 14)
	local FI = (1 + math.sqrt(5)) / 2
	local s = w("laty", RGB(66, 52, 110))
	for _, a in { -1, 1 } do
		for _, b in { -FI, FI } do
			for _, n in { V3(0, a, b), V3(a, b, 0), V3(b, 0, a) } do
				n = n.Unit
				local x = n:Cross(if abs(n.Y) < 0.9 then Vector3.yAxis else Vector3.xAxis).Unit
				local y = n:Cross(x)
				s:powloka(10, 2, function(u, v)
					local f = u * TAU
					local rr = 0.36 * v * (0.90 + 0.10 * abs(cos(f * 2.5)))
					return (n + (x * cos(f) + y * sin(f)) * rr).Unit * 1.012
				end, function() return Vector3.zero end, true)
			end
		end
	end
end
function P.kibic(w) -- kot na trybunie, wys. 3.4, twarzą w −Z
	local f = w("futro", RGB(244, 150, 66)):cien(0.84, 1)
	f:pudlo(CF(0, 2.0, 0), V3(2.3, 1.75, 1.7), 0.55, 2)
	for _, x in { -1, 1 } do
		f:placek(CF(0.72 * x, 2.88, 0) * KAT(-pi / 2, 0, 0) * KAT(0, -x * 0.25, 0), B.gwiazda(3, 0.62, 0.40, 15), { { -0.2, -0.16 }, { 0, -0.05 }, { 0, 0.05 }, { -0.2, 0.16 } })
		f:kula(CF(0.95 * x, 0.75, -0.55), V3(0.5, 0.5, 0.6), 7, 5)
		w("oczy", RGB(40, 28, 52)):kula(CF(0.52 * x, 2.1, -0.84), V3(0.30, 0.46, 0.14), 8, 5)
	end
	w("oczy"):kula(CF(0, 1.86, -0.88), V3(0.24, 0.16, 0.12), 7, 4)
	w("koszulka", RGB(248, 134, 208)):cien(0.78, 1):pudlo(CF(0, 0.55, 0), V3(1.75, 1.3, 1.35), 0.4)
end
function P.lampa(w) -- latarnia, wys. 7.2, klosz świeci
	w("slup", KREM):cien(0.74, 1):toczone(CF(), { { 0, -0.1 }, { 0.62, -0.1 }, { 0.66, 0.25 }, { 0.34, 0.55 }, { 0.17, 0.9 }, { 0.15, 5.6 }, { 0.36, 5.8 }, { 0.42, 6.0 }, { 0, 6.02 } }, 10)
	w("klosz", RGB(255, 214, 140), Enum.Material.Neon):kula(CF(0, 6.55, 0), V3(1.15, 1.2, 1.15), 12, 8)
	w("czapka", RGB(248, 134, 208)):toczone(CF(0, 6.95, 0), { { 0, 0 }, { 0.6, 0 }, { 0.56, 0.18 }, { 0.2, 0.42 }, { 0, 0.62 } }, 10)
end

function O.daj(k, nazwy) for _, n in nazwy do k.wzor(n, P[n]) end end
O.los = los
-- chmury dookoła i pod wyspą; barwy: { jasna, ciemna }; r: jak daleko
function O.chmury(k, lista, jasna, ciemna)
	for i, q in lista do -- { x, y, z, skala }
		k.daj("chmura", CF(q[1], q[2], q[3]) * KAT(0, math.atan2(q[1], q[3]) + 0.5 * (los(i, 21) - 0.5), 0), V3(1 + 0.4 * los(i, 22), 1, 1) * q[4], { puch = jasna:Lerp(ciemna, los(i, 23)) })
	end
end
return O
