--!optimize 2
-- Wspólne części korytarza: ściany (cztery style), wieżyczki na granicach pasów, faliste brzegi, ścieżki i szyldy.
-- Odcinek ściany: długość 21 wzdłuż X, przód (strona korytarza) w −Z na z = 0, wysokość ok. 8. Stawia je Boisko i Lobby.
local Swiat = require(script.Parent.Parent.Swiat)
local D = require(script.Parent.Parent.LobbyDane)
local B = require(script.Parent.Bryly)
local V3, CF, RGB, KAT = Vector3.new, CFrame.new, Color3.fromRGB, CFrame.Angles
local sin, pi, max, min, abs = math.sin, math.pi, math.max, math.min, math.abs
local DL = 21
local KREM, BIEL = RGB(255, 238, 236), RGB(255, 250, 250)
local K = { DL = DL }
local P = {}

---------------------------------------------------------------- ściany
local function cegly(w, nazwy, r) -- dwa rzędy zaokrąglonych klocków z przesunięciem
	for i = 0, 3 do w(nazwy[i % #nazwy + 1]):pudlo(CF(-7.875 + 5.25 * i, 2.55, 1.3), V3(5.2, 2.75, 2.4), r) end
	for i = 0, 4 do
		local a, b = max(-DL / 2, -13.125 + 5.25 * i), min(DL / 2, -7.875 + 5.25 * i)
		w(nazwy[(i + 1) % #nazwy + 1]):pudlo(CF((a + b) / 2, 5.25, 1.3), V3(b - a - 0.05, 2.75, 2.4), r)
	end
end
function P.murL(w) -- plac: klocki z cukru pod lukrem
	w("cokol", RGB(255, 226, 222)):cien(0.8, 1):pudlo(CF(0, 0.5, 1.2), V3(DL + 0.1, 1.5, 3.2), 0.35)
	for n, kol in { roz = RGB(255, 158, 208), lila = RGB(190, 158, 248), blekit = RGB(150, 204, 252) } do w(n, kol):cien(0.82, 1) end
	cegly(w, { "roz", "lila", "blekit" }, 0.42)
	local l = w("lukier", KREM):cien(0.9, 1):pudlo(CF(0, 7.0, 1.3), V3(DL + 0.1, 1.1, 3.3), 0.5, 2)
	for i = 0, 6 do l:kula(CF(-9 + 3 * i, 6.55 - 0.35 * (i % 2), -0.12), V3(2.3, 1.5 + 0.9 * (i % 2), 0.7), 8, 4) end
	for i = 0, 3 do w(if i % 2 == 0 then "roz" else "blekit"):kula(CF(-7.875 + 5.25 * i, 7.55, 1.3), V3(1.7, 1.5, 1.7), 9, 5) end
end
function P.murT(w) -- łąka: żywopłot na kamiennym murku
	local s = w("kamien", RGB(202, 188, 190)):cien(0.76, 1)
	for i = 0, 5 do s:pudlo(CF(-8.75 + 3.5 * i, 0.75, 1.3), V3(3.42, 1.9 + 0.25 * (i % 2), 3.0), 0.5) end
	w("lisc", RGB(84, 172, 78)):cien(0.62, 1):pudlo(CF(0, 4.0, 1.5), V3(DL + 0.2, 5.0, 2.8), 1.1, 2)
	local j = w("jasny", RGB(116, 202, 86)):cien(0.70, 1)
	for i = 0, 5 do j:kula(CF(-8.75 + 3.5 * i, 6.3 + 0.3 * sin(i * 2.1), 1.5), V3(4.3, 2.9, 3.6), 10, 6) end
	for i = 0, 3 do j:kula(CF(-7.6 + 5.1 * i, 3.6 + 0.8 * (i % 2), 0.35), V3(3.6, 3.0, 1.6), 9, 6) end
	local k = w("kwiaty", RGB(255, 252, 244))
	for i = 0, 8 do k:kula(CF(-9.4 + 2.35 * i, 3.5 + 1.7 * abs(sin(i * 2.3)), -0.42 + 0.25 * abs(sin(i * 1.7))), V3(0.75, 0.75, 0.45), 7, 4) end
end
function P.murP(w) -- pustynia: mur z piaskowca z turkusowym pasem
	w("cokol", RGB(214, 132, 84)):cien(0.8, 1):pudlo(CF(0, 0.5, 1.2), V3(DL + 0.1, 1.5, 3.2), 0.25)
	w("a", RGB(250, 196, 128)):cien(0.84, 1)
	w("b", RGB(238, 172, 104)):cien(0.84, 1)
	cegly(w, { "a", "b" }, 0.22)
	w("pas", RGB(44, 184, 190)):cien(0.9, 1):pudlo(CF(0, 6.85, 1.3), V3(DL + 0.1, 0.6, 2.7), 0.15)
	for i = 0, 2 do w(if i == 1 then "b" else "a"):pudlo(CF(-7 + 7 * i, 7.75, 1.3), V3(3.6, 1.5, 2.3), 0.25) end
	w("pas"):lapa(CF(0, 3.9, -0.02) * B.NA_PRZOD, 1.5, 0.4, 9)
end
function P.murC(w) -- candy: rząd piankowych słupków pod lukrem
	for n, kol in { roz = RGB(248, 134, 208), krem = RGB(255, 236, 248), lila = RGB(172, 138, 244) } do w(n, kol):cien(0.78, 1) end
	for i = 0, 6 do w(({ "roz", "krem", "lila", "krem" })[i % 4 + 1]):toczone(CF(-9 + 3 * i, 0, 1.4), { { 1.48, -0.2 }, { 1.48, 6.6 } }, 11) end
	w("krem"):pudlo(CF(0, 6.85, 1.4), V3(DL + 0.1, 0.9, 3.3), 0.42, 2)
	for i = 0, 6 do w("krem"):kula(CF(-9 + 3 * i, 6.35 - 0.3 * (i % 2), -0.05), V3(2.2, 1.3 + 0.9 * (i % 2), 0.7), 8, 4) end
	for i = 0, 3 do w(if i % 2 == 0 then "lila" else "roz"):kula(CF(-7.875 + 5.25 * i, 7.45, 1.4), V3(1.8, 1.8, 1.8), 9, 5) end
end
function P.wieza(w) -- wieżyczka na granicy pasów, wys. 11
	w("trzon", BIEL):cien(0.78, 1):toczone(CF(), { { 0, -0.1 }, { 2.9, -0.1 }, { 3.0, 0.9 }, { 2.5, 1.5 }, { 2.2, 2.2 }, { 2.1, 7.6 }, { 2.7, 8.3 }, { 2.8, 9.0 }, { 0, 9.1 } }, 16)
	w("pas", BIEL):cien(0.86, 1):walec(CF(0, 4.9, 0), 2.35, 1.5, 0.3, 16)
	w("kula", BIEL):cien(0.8, 1):kula(CF(0, 10.1, 0), V3(3.4, 3.2, 3.4), 14, 9)
end

---------------------------------------------------------------- ziemia
local function fala(x) return 1.7 + 0.75 * sin(x * 0.33) + 0.35 * sin(x * 0.81 + 1) end
function P.krawedz(w) -- ziemia następnego pasa wchodzi falą na poprzedni; granica na z = 0, poprzedni w +Z
	local function wstega(s, y, a, b)
		local r1, r2 = {}, {}
		for i = 0, 72 do
			local x = -74 + 148 * i / 72
			r1[i + 1], r2[i + 1] = V3(x, y, a(x)), V3(x, y, b(x))
		end
		s:plachta(CF(), { r1, r2 })
	end
	wstega(w("ziemia", BIEL), -0.05, function() return -1 end, fala)
	wstega(w("brzeg", BIEL), -0.05, fala, function(x) return fala(x) + 0.7 end)
end
function P.sciezka(w) -- przejście obok bramki: 8.6 × 18, środek w zerze
	local ob = B.prost(4.3, 9, 2.6, 5)
	w("brzeg", BIEL):plama(CF(0, -0.032, 0), ob, 0.45)
	w("droga", BIEL):plama(CF(0, -0.012, 0), ob)
	for i = 0, 3 do w("lapy", BIEL):lapa(CF(if i % 2 == 0 then 0.8 else -0.8, 0, 5.4 - 3.6 * i), 0.8, 0.07, 7) end
end

---------------------------------------------------------------- szyld: zaokrąglona ramka i tablica z napisem
function P.ramka(w) w("rama", BIEL):cien(0.86, 1):pudlo(CF(0, 0, 0.12), V3(10, 2.5, 0.5), 0.24, 2) end
-- tyl: napis z drugiej strony (domyślnie pusta); zwraca listę SurfaceGui
function K.szyld(k, cf, szer, wys, tlo, tekst, kolor, tyl)
	k.daj("ramka", cf, V3((szer + 0.7) / 10, (wys + 0.6) / 2.5, 1))
	local p = k.b(V3(szer, wys, if tyl then 0.86 else 0.5), tlo, cf * CF(0, 0, if tyl then 0.12 else -0.08))
	local gui = { B.napis(p, Enum.NormalId.Front, tekst, kolor, 0.94).Parent }
	if tyl then table.insert(gui, B.napis(p, Enum.NormalId.Back, tyl, kolor, 0.86).Parent) end
	return gui
end

---------------------------------------------------------------- stawianie
-- część, która znika, gdy stanie między kamerą a kotkiem: p to środek podstawy (układ lobby), dx i dz to połowy boków, h wysokość
function K.zaslona(cz, p, dx, h, dz, gui) Swiat.zaslona(cz, { { p - V3(dx, 0, dz), p + V3(dx, h, dz) } }, gui) end
function K.wzory(k, nazwy) for _, n in nazwy do k.wzor(n, P[n]) end end
-- prosty odcinek ściany od a do b (układ mapy k), przodem w stronę `ku` (kąt); zl: o ile dodać do z, żeby dostać układ lobby
function K.sciana(k, wzor, a, b, kat, zl)
	local d = b - a
	local n = max(1, math.round(d.Magnitude / DL))
	for i = 1, n do
		local s = a + d * ((i - 0.5) / n)
		local cf = CF(s) * KAT(0, kat, 0)
		local cz = k.daj(wzor, cf, V3(d.Magnitude / n / DL, 1, 1)).cz
		-- gdy kamera wyjdzie za ścianę, odcinek na linii do kotka robi się przezroczysty
		local p, h = (cf * CF(0, 0, 1.4)).Position + V3(0, 0, zl), d.Magnitude / n / 2 + 3
		local r = V3(if abs(d.X) > abs(d.Z) then h else 1.8, 0, if abs(d.X) > abs(d.Z) then 1.8 else h)
		Swiat.zaslona(cz, { { p - r - V3(0, 1, 0), p + r + V3(0, 8.6, 0) } })
	end
end
function K.boki(k, wzor, z0, z1, zl) -- obie ściany boczne od z0 do z1
	for _, x in { -1, 1 } do K.sciana(k, wzor, V3(x * D.HX, 0, z0), V3(x * D.HX, 0, z1), x * pi / 2, zl) end
end
return K
