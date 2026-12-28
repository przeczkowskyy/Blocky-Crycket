--!strict
-- UjeciaKot: scenki serii „Day N of turning you into a cat” (klient, tryb Play w miejscu filmowym).
-- Ten sam układ co moduł `Ujecia` zapowiedzi (graj, stopklatka, czasy), więc nagrywa je ten sam skrypt:
--   python -B swiat/zapowiedz_film/nagraj.py 1-6 --modul UjeciaKot …
-- Film 1: 1 nos i obłok · 2 trzy koty wąchają „bacon” · 3 pogoń · 4 „noob” i ściana obok bramy · 5 śpiący kot i boss
-- na palcach · 6 „you're next” (łapa w obiektyw; biel obłoku wraca w pierwszą scenkę).
-- Kamera jest obrócona do pionu: FieldOfView to kąt POZIOMY kadru, a wysokość kadru = 16/9 szerokości.
local RS = game:GetService("ReplicatedStorage")
local F = RS:WaitForChild("FilmZapowiedz")
local Film = require(F:WaitForChild("Film")) :: any
local A = require(F:WaitForChild("Aktorzy")) :: any
local Plany = require(F:WaitForChild("Plany")) :: any
local UF = require(F:WaitForChild("Ujecia")) :: any
local Z = require(F:WaitForChild("Zmiana")) :: any
local H = UF.pomoc
local P = Plany.P

local U = {}
U.czasy = { 2.4, 2.6, 2.0, 5.0, 5.6, 3.0 }

local sin, cos, rad, clamp = math.sin, math.cos, math.rad, math.clamp
local V, CF = Vector3.new, CFrame.new
local g, przedz, wyj, wej, back, imp = H.g, H.przedz, H.wyj, H.wej, H.back, H.imp
local fk = H.fk

-- ===== światło serii: jasny dzień; w mieście słońce od strony widza (mur przy bramie oświetlony) =====
local rgb = Color3.fromRGB
UF.SWIATLA.seria_las = {
	L = { ClockTime = 16.4, GeographicLatitude = 30, Brightness = 2.7, EnvironmentDiffuseScale = 0.6,
		EnvironmentSpecularScale = 0.4, Ambient = rgb(84, 76, 92), OutdoorAmbient = rgb(164, 146, 166),
		ColorShift_Top = rgb(255, 214, 168), ColorShift_Bottom = rgb(74, 66, 112), ShadowSoftness = 0.25,
		ExposureCompensation = 0 },
	atm = { Density = 0.2, Offset = 0.05, Color = rgb(255, 222, 194), Decay = rgb(140, 116, 156), Glare = 0, Haze = 0.4 },
	bloom = { 0.3, 20, 2.2 },
	kolor = { Saturation = 0.12, Contrast = 0.08, Brightness = 0.02, TintColor = rgb(255, 247, 240) },
	promienie = { 0, 0.6 },
}
UF.SWIATLA.seria_miasto = {
	L = { ClockTime = 14.6, GeographicLatitude = 34, Brightness = 2.35, EnvironmentDiffuseScale = 0.6,
		EnvironmentSpecularScale = 0.4, Ambient = rgb(86, 80, 100), OutdoorAmbient = rgb(160, 150, 172),
		ColorShift_Top = rgb(255, 230, 196), ColorShift_Bottom = rgb(80, 72, 120), ShadowSoftness = 0.25,
		ExposureCompensation = -0.55 },
	atm = { Density = 0.2, Offset = 0.05, Color = rgb(255, 228, 204), Decay = rgb(150, 120, 160), Glare = 0, Haze = 0.5 },
	bloom = { 0.32, 22, 2.1 },
	kolor = { Saturation = 0.12, Contrast = 0.09, Brightness = 0, TintColor = rgb(255, 247, 240) },
	promienie = { 0.02, 0.6 },
}

local function pochodne(baza: any, L: { [string]: any }): any
	local z = table.clone(baza)
	z.L = table.clone(baza.L)
	for k, v in L do
		z.L[k] = v
	end
	return z
end
-- kamera patrzy na wschód, a słońce świeci kotom prosto w pyszczki: ciemniej, żeby biel i futro nie były wypalone
UF.SWIATLA.seria_zachod = pochodne(UF.SWIATLA.seria_las, { ExposureCompensation = -0.32, Brightness = 2.3 })

-- ===== pozy =====
local function m(a: any, b: any, u: number): any
	return A.miesz(a, b, u)
end
local PRZYSIAD: any = { LowerTorso = { 0, 0, 0, -0.24 }, UpperTorso = { -16, 0, 0 }, Head = { 22, 0, 0 },
	RightUpperLeg = { 46, 0, 0 }, LeftUpperLeg = { 46, 0, 0 }, RightLowerLeg = { -92, 0, 0 }, LeftLowerLeg = { -92, 0, 0 },
	RightFoot = { 46, 0, 0 }, LeftFoot = { 46, 0, 0 }, RightUpperArm = { -46, 0, 14 }, LeftUpperArm = { -46, 0, -14 },
	RightLowerArm = { 20, 0, 0 }, LeftLowerArm = { 20, 0, 0 }, Tail = { -10, 0, 0 } }
-- skok z łapą na nosie: prawy bark idzie do przodu (skręt tułowia), głowa w górę i trochę ku widzowi (widać pyszczek)
local PSTRYK: any = { UpperTorso = { -5, 38, 0 }, Head = { 20, -56, 0 }, RightUpperArm = { 101, 0, 10 },
	RightLowerArm = { 6, 0, 0, -0.2 }, LeftUpperArm = { -34, 0, -26 }, LeftLowerArm = { 24, 0, 0 },
	RightUpperLeg = { 26, 0, 6 }, RightLowerLeg = { -58, 0, 0 }, RightFoot = { -18, 0, 0 },
	LeftUpperLeg = { -18, 0, -6 }, LeftLowerLeg = { -34, 0, 0 }, LeftFoot = { -22, 0, 0 }, Tail = { 34, 10, 0 } }
local STOI: any = { UpperTorso = { 0, 0, 0 } }

-- kot patrzy na swoje łapy uniesione przed piersią
-- (łapy pod brodą, nie na policzkach: wyżej wchodzą w głowę — `kolizje.py` pokazuje to jako „WŁASNA Glowa”)
local LAPY: any = { UpperTorso = { -4, 0, 0 }, Head = { -8, 0, 0 }, RightUpperArm = { 31, 0, -26 }, LeftUpperArm = { 31, 0, 26 },
	RightLowerArm = { 50, 0, 0 }, LeftLowerArm = { 50, 0, 0 }, RightHand = { 14, 0, 0 }, LeftHand = { 14, 0, 0 } }

-- gracz pochylony nad małym kotem, dłonie na kolanach; u = 0 stoi, 1 najniżej
local function pozaPochyl(u: number, t: number): any
	return A.dodaj(H.ugiecie(26 * u), {
		LowerTorso = { -8 * u, 0, 0 },
		UpperTorso = { -34 * u + sin(t * 2.2) * 1.2, 0, 0 },
		Head = { 25 * u, sin(t * 1.7) * 4, 0 },
		RightUpperArm = { 27 * u, 0, 9 * u + 3 }, LeftUpperArm = { 27 * u, 0, -9 * u - 3 },
		RightLowerArm = { 8 * u + 4, 0, 0 }, LeftLowerArm = { 8 * u + 4, 0, 0 },
	})
end

-- Gdzie ma stać Crycket i jak wysoko skoczyć, żeby w pozie PSTRYK czubek prawej łapy dotknął nosa awatara.
-- `aw` stoi już w pozie z chwili dotknięcia; `kier` = dokąd patrzy Crycket (poziomo). Zwraca {miejsce, wysokość skoku, nos}.
local function miejscePstryku(aw: any, cr: any, kier: Vector3, y: number): (Vector3, number, Vector3)
	local gl = aw:czesc("Head") :: BasePart
	local nos = fk(aw, "Head") * V(0, -0.06, -gl.Size.Z / 2 - 0.03)
	local baza = V(nos.X, y, nos.Z)
	cr.podpora = false -- w skoku nogi są w powietrzu: bez podpierania
	cr:ustaw(baza, baza + kier)
	cr:poza(PSTRYK)
	local lapa = fk(cr, "RightHand") * V(0, -0.25, 0)
	cr.podpora = true
	local miejsce = baza - V(lapa.X - baza.X, 0, lapa.Z - baza.Z)
	return miejsce, nos.Y - lapa.Y, nos
end

-- Skok Crycketa: przysiad, wybicie, w chwili `tb` łapa na nosie (zawis `zaw` s), lądowanie z ugięciem.
local function skokPstryk(cr: any, miejsce: Vector3, kier: Vector3, wys: number, t: number, tb: number, zaw: number?): any
	local z = zaw or 0.1
	local up, dn = 0.24, 0.26
	local cel = miejsce + kier
	local h = 0
	if t > tb - up and t <= tb then
		local u = (t - tb + up) / up
		h = wys * (1 - (1 - u) ^ 2)
	elseif t > tb and t <= tb + z then
		h = wys
	elseif t > tb + z and t < tb + z + dn then
		local u = (t - tb - z) / dn
		h = wys * (1 - u * u)
	end
	local pz: any
	if t < tb - up then
		pz = m(STOI, PRZYSIAD, g(przedz(t, tb - up - 0.26, tb - up - 0.05)))
	elseif t < tb then
		pz = m(PRZYSIAD, PSTRYK, wyj(przedz(t, tb - up, tb - 0.02)))
	elseif t < tb + z then
		pz = PSTRYK
	elseif t < tb + z + dn then
		pz = m(PSTRYK, PRZYSIAD, g(przedz(t, tb + z + 0.05, tb + z + dn)))
	else
		pz = m(PRZYSIAD, STOI, g(przedz(t, tb + z + dn, tb + z + dn + 0.24)))
	end
	cr:ustaw(miejsce, cel, h)
	return pz
end

-- pojawienie się kota po zamianie: mały podskok i lądowanie z ugięciem (tz = chwila zamiany)
local function podskok(t: number, tz: number, wys: number): (number, any)
	local dl = 0.3
	local u = (t - tz) / dl
	local h = if u >= 0 and u < 1 then wys * 4 * u * (1 - u) else 0
	local ug = imp(t, tz + dl - 0.02, 0.26)
	return h, A.dodaj(H.ugiecie(26 * ug), { UpperTorso = { -8 * ug, 0, 0 },
		RightUpperArm = { 0, 0, 58 * (if u < 1 then 1 - wej(clamp(u, 0, 1)) else 0) },
		LeftUpperArm = { 0, 0, -58 * (if u < 1 then 1 - wej(clamp(u, 0, 1)) else 0) } })
end

local GLEBIA: { [number]: { number } } = { { 9, 5, 0.45 }, { 7, 5, 0.45 }, { 8.5, 5, 0.45 }, { 11, 6, 0.35 }, { 15, 12, 0.3 }, { 6, 6, 0.45 } }

-- klucze kamery z tabeli {t, poz, cel, fov} względem punktu `w`
local function klucze(lista: any, w: Vector3): any
	local k = {}
	for i, q in lista do
		k[i] = { t = q[1], poz = w + q[2], cel = w + q[3], fov = q[4] }
	end
	return k
end

local zrob: { [number]: () -> any } = {}
local SWIATLO: { [number]: string } = { "seria_las", "seria_las", "seria_zachod", "seria_miasto", "seria_zachod", "seria_las" }

-- ===== 1 · 0,0–2,4 · gracz „bacon” pochyla się nad małym kotem, kot podskakuje i pstryka go w nos, obłok, kot =====
-- Crycket z lewej, gracz z prawej, obaj trochę ku widzowi: widać pyszczek, twarz i łapę na nosie
-- (`kier` = dokąd patrzy Crycket, `kierA` = dokąd patrzy gracz, `przod` = kot po zamianie)
U.p1 = { ofiara = V(1.0, 0, -0.5), kier = V(0.97, 0, 0.24), kierA = V(-0.83, 0, 0.56), przod = V(-0.42, 0, 0.9), tb = 0.72, to = 0.82,
	kam = { { 0, V(-0.4, 2.75, 9.2), V(-0.4, 2.75, -0.2), 42 }, { 0.72, V(-0.35, 2.85, 8.6), V(-0.3, 2.95, -0.2), 42 },
		{ 1.2, V(-0.15, 2.75, 7.9), V(-0.1, 2.65, -0.4), 41 }, { 2.4, V(-0.6, 2.7, 7.3), V(-0.48, 2.5, -0.6), 40 } } }
local function scenkaNos(): any
	local W = P.walka
	local q = U.p1
	local vp = H.grunt(W + q.ofiara)
	local kier, ka = q.kier.Unit, q.kierA.Unit
	local cr = H.kot(vp, vp + kier, "brak")
	local aw = Z.awatar("boczek", vp, vp + ka)
	aw:poza(pozaPochyl(1, q.tb))
	local miejsce, wys, nos = miejscePstryku(aw, cr, kier, vp.Y)
	return { W = W, vp = vp, kier = kier, ka = ka, cr = cr, aw = aw, miejsce = H.grunt(miejsce), wys = wys, nos = nos }
end
zrob[1] = function()
	local q = U.p1
	local s = scenkaNos()
	local W, vp, kier, ka, cr, aw = s.W, s.vp, s.kier, s.ka, s.cr, s.aw
	local kb = Z.kot("boczek", vp, vp + ka)
	local oczyB, buziaB = H.oczyKota(kb), Z.buzia(kb)
	local oczyC = H.oczyKota(cr)
	local obl = Z.oblok(vp + V(0, 0.4, 0) + ka * 0.3, 4.0, 1.05, 11, 26)
	local gw = H.gwiazdka(0.75, "FFF6C8")
	local tb, to = q.tb, q.to
	local tz = to + 0.15 -- zamiana, gdy obłok jest najgęstszy
	return {
		czas = U.czasy[1],
		gladko = true,
		kamera = klucze(q.kam, W),
		klatka = function(t: number)
			-- gracz: od pierwszej klatki schodzi niżej ku kotu, w chwili pstryknięcia odskakuje głową
			if t < tz then
				local u = 0.62 + 0.38 * g(przedz(t, 0, 0.55))
				aw:ustaw(vp, vp + ka)
				local pz = pozaPochyl(u, q.tb)
				pz.Head = { pz.Head[1] + 16 * wyj(przedz(t, tb, tb + 0.08)), 0, 0 }
				aw:poza(pz)
				Z.schowaj(kb)
			else
				Z.schowaj(aw)
				local h, pp = podskok(t, tz, 0.7)
				kb:ustaw(vp, vp + q.przod, h)
				local lap = g(przedz(t, 1.62, 1.95))
				local trz = sin((t - 1.3) * 26) * imp(t, 1.3, 0.3)
				kb:poza(A.dodaj(H.zycieKota(t, 0.5), pp, { Head = { 0, 16 * trz, 0 } }, m({}, LAPY, lap)))
				oczyB(H.mruganie(t, { 1.42, 1.6 }), 1 + 0.22 * wyj(przedz(t, tz, tz + 0.2)))
				buziaB(0.75 * g(przedz(t, 1.25, 1.42)))
			end
			-- Crycket
			local pz = skokPstryk(cr, s.miejsce, kier, s.wys, t, tb, 0.12)
			-- w pierwszej klatce patrzy na widza, potem na gracza; po zamianie zadowolony kiwa głową do kamery
			local ob = g(przedz(t, 1.55, 1.95))
			local na = 1 - g(przedz(t, 0.12, 0.34))
			cr:poza(A.dodaj(pz, H.zycieKota(t, 0.8), { Head = { -4 * sin((t - 1.95) * 13) * (if t > 1.95 and t < 2.4 then 1 else 0), -36 * ob - 44 * na, 0 },
				UpperTorso = { 0, -24 * ob - 8 * na, 0 } }))
			oczyC(H.mruganie(t, { 0.25, 1.9 }), 1)
			gw((t - tb) / 0.32, s.nos)
			obl(t - to)
		end,
		wstrzasy = { { tb, 0.05, 0.12 }, { to + 0.02, 0.09, 0.25 } },
	}
end

-- ===== 2 · trzy koty wąchają „bacon”: zbliżenie, kot patrzy na swoje łapy, nosy z trzech stron, przełyka ślinę =====
U.p2 = { lewy = V(-2.15, 0, -1.1), prawy = V(2.15, 0, -1.1), tyl = V(0.2, 2.4, -1.55) }
zrob[2] = function()
	local W = P.walka + V(0, 0, 0)
	local q = U.p2
	local w0 = H.grunt(W)
	local kb = Z.kot("boczek", w0, w0 + V(0, 0, 5))
	local oczyB, buziaB = H.oczyKota(kb), Z.buzia(kb)
	local sas = {}
	for i, id in { "szary", "kremowy", "czarny" } do
		local k = Z.kot(id, w0 + V(0, 0, -4 - 2 * i), w0)
		sas[i] = { k = k, oczy = H.oczyKota(k), buzia = Z.buzia(k) }
	end
	local WACH = { 0.82, 1.0, 1.18 } -- pociągnięcia nosem
	return {
		czas = U.czasy[2],
		gladko = true,
		kamera = {
			{ t = 0, poz = W + V(0.1, 2.9, 7.0), cel = W + V(0, 3.0, 0), fov = 41 },
			{ t = 1.3, poz = W + V(0.05, 2.9, 6.6), cel = W + V(0, 3.2, 0), fov = 41 },
			{ t = 2.6, poz = W + V(0, 2.9, 6.2), cel = W + V(0, 3.35, 0), fov = 41 },
		},
		klatka = function(t: number)
			-- „bacon”: raz jedna łapa, raz druga; słyszy wąchanie, zamiera, zerka w lewo i w prawo, przełyka ślinę
			local lap = 1 - g(przedz(t, 1.22, 1.42))
			local lp = sin(clamp(t / 1.1, 0, 1) * math.pi * 2)
			local glowaY = 24 * g(przedz(t, 1.42, 1.56)) - 48 * g(przedz(t, 1.72, 1.88)) + 24 * g(przedz(t, 2.0, 2.12))
			local polk = imp(t, 2.18, 0.3)
			kb:ustaw(w0, w0 + V(0, 0, 5))
			kb:poza(A.dodaj(H.zycieKota(t, 0.3), m({}, LAPY, lap), {
				Head = { 4 * (1 - lap) - 9 * polk, glowaY + 11 * lp * lap, 0 },
				RightUpperArm = { 9 * math.max(0, lp) * lap, 0, 0 }, LeftUpperArm = { 9 * math.max(0, -lp) * lap, 0, 0 },
				LeftEar = { 0, 0, 34 * g(przedz(t, 1.3, 1.5)) }, RightEar = { 0, 0, -34 * g(przedz(t, 1.3, 1.5)) },
				UpperTorso = { 3 * polk, 0, 0 },
			}))
			oczyB(H.mruganie(t, { 0.35, 2.12 }), 1.12 + 0.22 * wyj(przedz(t, 1.26, 1.42)))
			buziaB(0.6 * (1 - g(przedz(t, 0.9, 1.05))) + 0.32 * g(przedz(t, 1.3, 1.42)) * (1 - g(przedz(t, 2.1, 2.2))))
			-- sąsiedzi: wsuwają się z boków, trzeci wyrasta znad głowy; pociągają nosem, potem się oblizują
			local miejsca = { q.lewy, q.prawy, q.tyl }
			local skad = { V(-2.6, 0, -0.2), V(2.6, 0, -0.2), V(0, -2.7, -0.3) }
			local wej0 = { 0.2, 0.34, 0.5 }
			for i, x in sas do
				local u = back(przedz(t, wej0[i], wej0[i] + 0.34), 0.9)
				local wach = 0
				for j, c in WACH do
					wach += imp(t, c + 0.03 * i + 0.01 * j, 0.15)
				end
				local liz = g(przedz(t, 1.45 + 0.1 * i, 1.6 + 0.1 * i)) * (1 - g(przedz(t, 2.3, 2.45)))
				local bok = sin((t - 1.45 - 0.1 * i) * 9)
				local poz = w0 + miejsca[i] + skad[i] * (1 - u)
				local cel = if i == 3 then w0 + V(0.1, 0, 6) else w0 + V(0, 0, 1.2)
				x.k:ustaw(poz, cel)
				x.k.podpora = i ~= 3
				local pochyl = if i == 3 then -10 else -9
				x.k:poza(A.dodaj(H.zycieKota(t + i * 0.7, 0.8), {
					UpperTorso = { pochyl, 0, 0 },
					Head = { (if i == 3 then -2 else 6) + 7 * wach, 0, (if i == 1 then -7 elseif i == 2 then 7 else 8 * sin(t * 2)) * u },
					RightUpperArm = { if i == 3 then 24 else -14, 0, 8 }, LeftUpperArm = { if i == 3 then 24 else -14, 0, -8 },
				}))
				x.oczy(H.mruganie(t, { 0.95 + 0.27 * i }), 1 + 0.12 * liz)
				x.buzia(0, liz, bok)
			end
		end,
		wstrzasy = {},
	}
end

-- ===== 3 · pogoń: „bacon” ucieka prosto na kamerę z łapami w górze, trzy koty za nim; kamera cofa się przed nim =====
-- biegną ku zachodowi (słońce świeci im w pyszczki)
U.p3 = { x0 = 1141, x1 = 1122, odl = 7.0, wys = 5.9, tory = { V(3.6, 0, -1.85), V(4.1, 0, 2.0), V(5.6, 0, 0.1) } }
zrob[3] = function()
	local q = U.p3
	local z0 = P.walka.Z
	local kb = Z.kot("boczek", H.grunt(V(q.x0, P.walka.Y, z0)), V(q.x0 - 5, P.walka.Y, z0))
	local oczyB, buziaB = H.oczyKota(kb), Z.buzia(kb)
	local gon = {}
	for i, id in { "szary", "kremowy", "czarny" } do
		local k = Z.kot(id, V(q.x0 + 6 + i, P.walka.Y, z0), V(q.x0, P.walka.Y, z0))
		gon[i] = { k = k, oczy = H.oczyKota(k), buzia = Z.buzia(k) }
	end
	local kurzB = H.kurz(V(q.x0, P.walka.Y + 0.15, z0), Color3.fromRGB(236, 214, 170), 0.8)
	local T = U.czasy[3]
	local function xl(t: number): number
		return q.x0 + (q.x1 - q.x0) * (t / T)
	end
	local function stan(x: number, z: number): Vector3
		return V(x, H.gruntRuchu(x, z, P.walka.Y), z)
	end
	local ost = 0
	local function kam(t: number, dod: number): (Vector3, Vector3)
		local x = xl(t)
		return V(x - q.odl + dod, P.walka.Y + q.wys, z0 + 0.5), V(x + 2.0, P.walka.Y + 2.35, z0)
	end
	local p0, c0 = kam(0, 0)
	local p1, c1 = kam(T, 0.6)
	return {
		czas = T,
		kamera = { { t = 0, poz = p0, cel = c0, fov = 44 }, { t = T, poz = p1, cel = c1, fov = 44 } },
		klatka = function(t: number)
			-- kamera jedzie równo z biegnącym (bez zwalniania na końcach)
			local u = t / T
			local x = xl(t)
			Film.ustawKamere(V(x - q.odl + 0.6 * u, P.walka.Y + q.wys + 0.05 * sin(t * 19), z0 + 0.5 + 0.12 * sin(t * 5)),
				V(x + 2.0, P.walka.Y + 2.35, z0), 44, 0, t)
			local zb = z0 + 0.35 * sin(t * 4.4)
			kb:ustaw(stan(x, zb), V(x - 6, P.walka.Y, zb))
			local f = t * 3.3
			local w = f * math.pi * 2
			kb:poza(A.dodaj(H.biegKota(f, 1), {
				RightUpperArm = { 118 - sin(w) * 48, 0, 18 + 16 * sin(t * 24) }, LeftUpperArm = { 118 + sin(w) * 48, 0, -18 + 16 * sin(t * 24 + 1) },
				RightLowerArm = { -24, 0, 0 }, LeftLowerArm = { -24, 0, 0 },
				Head = { 9, 26 * imp(t, 0.75, 0.6), 0 }, UpperTorso = { 9, 0, 0 },
			}))
			oczyB(0, 1.36)
			buziaB(0.95)
			for i, y in gon do
				local tor = q.tory[i]
				local xg = x + tor.X - (1.3 + 0.25 * i) * g(u)
				local zg = z0 + tor.Z + 0.12 * sin(t * 5 + i)
				-- trzeci pędzi susami: widać go nad głową uciekającego
				local sus = if i == 3 then 1.5 * sin(((t * 1.5 + 0.2) % 1) * math.pi) else 0
				y.k:ustaw(stan(xg, zg), V(xg - 6, P.walka.Y, zg), sus)
				y.k:poza(A.dodaj(H.biegKota(t * 3.05 + i * 0.31, 1), {
					RightUpperArm = { 44, 0, 0 }, LeftUpperArm = { 44, 0, 0 }, Head = { 2, 0, 5 * sin(t * 9 + i) } }))
				y.oczy(0, 1.12)
				y.buzia(0.55, 0.9, 0.55 * sin(t * 8 + i))
			end
			-- kurz spod łap co ćwierć sekundy
			local k = math.floor(t / 0.16)
			if k ~= ost then
				ost = k
				local pk = V(x + 0.9, P.walka.Y + 0.15, zb)
				;(kurzB.Parent :: BasePart).CFrame = CF(pk)
				kurzB:Emit(3)
			end
		end,
		wstrzasy = {},
	}
end

-- ===== 4 · „noob” przy otwartej bramie: zamiana, pewny krok… w wieżę tuż obok przejścia, trzy razy =====
-- kamera patrzy na +X (na bramę); z prawej strony kadru jest większe Z
-- kamery względem miejsca gracza (`noob`, y od bruku): {t, poz, cel, fov}; `tedy` = gdzie Crycket pokazuje przejście
-- `donica` stoi między przejściem a ścianą i zasłania żart, więc na czas ujęcia znika; bruk jest tu równy (y = 400,33)
U.p4 = { noob = V(55.4, 400.33, 4808.6), z = 4808.6, crKier = V(-0.24, 0, 0.97), kierA = V(-0.43, 0, -0.9), tedy = V(4.0, 0, -4.7),
	bum = { 2.28, 3.0, 3.62, 4.62 }, donica = V(58.6, 401.9, 4805.6),
	kam = { { 0, V(-9.0, 2.7, -1.6), V(0.6, 2.75, -1.7), 42 }, { 0.5, V(-8.8, 2.8, -1.7), V(0.6, 2.9, -1.7), 42 },
		{ 1.5, V(-7.6, 2.9, -1.9), V(5.6, 3.2, -1.7), 46 }, { 2.3, V(-6.4, 2.9, -3.1), V(5.6, 3.1, -2.7), 47 },
		{ 5.0, V(-5.7, 2.9, -3.4), V(5.6, 3.0, -2.6), 46 } } }
zrob[4] = function()
	local q = U.p4
	local br = H.bramaA()
	local sb = H.przywroc(br)
	H.otworz(br, 1)
	for _, og in sb.ogniwa do
		og[1].Transparency = 1
	end
	(br:FindFirstChild("Klodka") :: BasePart).Transparency = 1
	local vp = H.grunt(q.noob)
	H.schowaj(q.donica, V(2.4, 3.0, 2.4))
	local kier, ka = q.crKier.Unit, q.kierA.Unit
	local cr = H.kot(vp, vp + kier, "brak")
	local aw = Z.awatar("noob", vp, vp + ka)
	local tb, to = 0.42, 0.5
	local tz = to + 0.15
	local function pozaNooba(t: number): any
		local pz = pozaPochyl(0.3 + 0.22 * g(przedz(t, 0, 0.36)), t)
		-- prawą ręką macha nad głową (klasyczne „hi”)
		pz.RightUpperArm = { 6, 0, 160 }
		pz.RightLowerArm = { 0, 0, 28 * sin(t * 20) }
		return pz
	end
	aw:poza(pozaNooba(tb))
	local miejsce, wys, nos = miejscePstryku(aw, cr, kier, vp.Y)
	miejsce = H.grunt(miejsce)
	local kn = Z.kot("noob", vp, vp + ka)
	local oczyN, buziaN = H.oczyKota(kn), Z.buzia(kn)
	local oczyC = H.oczyKota(cr)
	local obl = Z.oblok(vp + V(0, 0.4, 0), 4.0, 1.05, 23, 26)
	local gw = H.gwiazdka(0.75, "FFF6C8")
	-- mur: najbliższa ścianka na wysokości głowy (kilka promieni), żeby nos dotknął jej, a nie wszedł w kamień
	local par = RaycastParams.new()
	par.FilterType = Enum.RaycastFilterType.Exclude
	par.FilterDescendantsInstances = { A.scena() }
	local mur = 61.43
	for _, dy in { 1.9, 2.3, 2.7, 3.1 } do
		for _, dz in { -0.7, 0, 0.7 } do
			local r = workspace:Raycast(V(vp.X, vp.Y + dy, q.z + dz), V(12, 0, 0), par)
			if r then
				mur = math.min(mur, r.Position.X)
			end
		end
	end
	U.mur4 = mur
	local xStyk = mur - 0.86 -- nos kota jest 0,82 przed środkiem głowy
	local gwB = H.gwiazdka(0.8, "FFE27A")
	local kurzM = H.kurz(V(mur - 0.2, vp.Y + 2.4, q.z), Color3.fromRGB(236, 224, 206), 0.7)
	local stuk = q.bum
	-- położenie wzdłuż X: marsz, odbicie po każdym uderzeniu, kolejne podejście
	local function xNooba(t: number): number
		if t < 1.66 then
			return vp.X
		elseif t < stuk[1] then
			return vp.X + (xStyk - vp.X) * przedz(t, 1.66, stuk[1])
		end
		for i = 1, #stuk do
			local a = stuk[i]
			local b = stuk[i + 1]
			if not b or t < b then
				local odb = if i == 4 then 0.12 else 0.55
				local wroc = if b then przedz(t, b - 0.34, b) else 0
				return xStyk - odb * wyj(przedz(t, a, a + 0.16)) * (1 - wej(wroc))
			end
		end
		return xStyk
	end
	return {
		czas = U.czasy[4],
		gladko = true,
		kamera = klucze(q.kam, vp),
		klatka = function(t: number)
			if t < tz then
				aw:ustaw(vp, vp + ka)
				local pz = pozaNooba(t)
				pz.Head = { pz.Head[1] + 16 * wyj(przedz(t, tb, tb + 0.08)), 0, 0 }
				aw:poza(pz)
				Z.schowaj(kn)
			else
				Z.schowaj(aw)
				local h, pp = podskok(t, tz, 0.6)
				local x = xNooba(t)
				-- obrót od Crycketa ku ścianie: dumny krok w „stronę przejścia”
				local ob = g(przedz(t, 1.42, 1.78))
				local kat0 = math.atan2(ka.Z, ka.X)
				local kat = kat0 + (2 * math.pi - kat0) * ob
				if kat0 < 0 then
					kat = kat0 * (1 - ob)
				end
				local poz = V(x, vp.Y, q.z)
				kn:ustaw(poz, poz + V(cos(kat), 0, sin(kat)) * 5, h)
				local idzie = g(przedz(t, 1.58, 1.74)) * (1 - g(przedz(t, stuk[1] - 0.06, stuk[1])))
				for i = 2, 4 do
					idzie = math.max(idzie, 0.8 * g(przedz(t, stuk[i] - 0.34, stuk[i] - 0.22)) * (1 - g(przedz(t, stuk[i] - 0.05, stuk[i]))))
				end
				local bum = 0
				for i, b in stuk do
					bum = math.max(bum, (if i == 4 then 0.6 else 1) * imp(t, b, 0.3))
				end
				-- spojrzenie w kamerę między trzecim a czwartym uderzeniem
				local spoj = g(przedz(t, 3.84, 4.02)) * (1 - g(przedz(t, 4.2, 4.36)))
				if spoj > 0 then
					local ks = kat - rad(56 * spoj) -- przez lewe ramię (ku −Z), tam stoi kamera
					kn:ustaw(poz, poz + V(cos(ks), 0, sin(ks)) * 5, h)
				end
				kn:poza(A.dodaj(H.zycieKota(t, 0.7), pp, H.chodKota((t - 1.4) * 2.6, idzie), {
					Head = { 13 * bum + 3 * idzie, 70 * spoj, 6 * bum },
					UpperTorso = { 9 * bum + 5 * idzie, 34 * spoj, 0 },
					RightUpperArm = { 0, 0, 24 * bum }, LeftUpperArm = { 0, 0, -24 * bum },
				}))
				local mrug = H.mruganie(t, { 0.98, 4.08, 4.2 })
				oczyN(mrug, 1.08)
				buziaN(0.35 * g(przedz(t, 0.95, 1.05)) * (1 - g(przedz(t, 1.36, 1.46))))
			end
			-- Crycket: pstryk, odsuwa się pod otwartą bramę, macha łapą „tędy”, po trzecim razie kręci głową
			local pz = skokPstryk(cr, miejsce, kier, wys, t, tb, 0.1)
			local idz = g(przedz(t, 1.0, 1.75))
			local cel = vp + q.tedy
			if idz > 0 then
				local pp = miejsce:Lerp(V(cel.X, miejsce.Y, cel.Z), idz)
				local kr = V(cel.X - miejsce.X, 0, cel.Z - miejsce.Z)
				local patrzNa = V(xNooba(t) - 3.2, 0, q.z) -- trochę ku widzowi, żeby było widać pyszczek
				local dok = (pp + kr.Unit * 4):Lerp(V(patrzNa.X, pp.Y, patrzNa.Z), g(przedz(t, 1.6, 1.95)))
				local gr = V(pp.X, vp.Y, pp.Z)
				cr:ustaw(gr, V(dok.X, gr.Y, dok.Z))
				pz = H.chodKota(t * 2.8, imp(t, 0.98, 0.84))
			end
			local macha = g(przedz(t, 2.42, 2.6)) * (1 - g(przedz(t, 3.55, 3.75)))
			local nie = g(przedz(t, 3.72, 3.95))
			-- prawa łapa jest od strony widza: najpierw „tędy!”, potem łapa na czole
			cr:poza(A.dodaj(pz, H.zycieKota(t, 0.8), {
				RightUpperArm = { 146 * macha + 122 * nie, 0, (44 + 20 * sin(t * 13)) * macha - 14 * nie },
				RightLowerArm = { 16 * macha + 40 * nie, 0, 0 },
				Head = { -12 * nie, 7 * sin((t - 3.72) * 9) * nie, 0 },
				UpperTorso = { -6 * nie, 0, 0 },
			}))
			oczyC(math.max(H.mruganie(t, { 0.2, 2.1, 3.2 }), 0.85 * nie), 1)
			gw((t - tb) / 0.32, nos)
			obl(t - to)
			local uderz = -1
			for _, b in stuk do
				if t >= b then
					uderz = (t - b) / 0.32
				end
			end
			gwB(uderz, V(mur - 0.12, vp.Y + 2.95, q.z - 0.55))
		end,
		zdarzenia = {
			{ t = stuk[1], fn = function() kurzM:Emit(7) end },
			{ t = stuk[2], fn = function() kurzM:Emit(6) end },
			{ t = stuk[3], fn = function() kurzM:Emit(6) end },
			{ t = stuk[4], fn = function() kurzM:Emit(4) end },
		},
		wstrzasy = { { tb, 0.05, 0.12 }, { to + 0.02, 0.08, 0.22 }, { stuk[1], 0.12, 0.2 }, { stuk[2], 0.1, 0.18 },
			{ stuk[3], 0.1, 0.18 }, { stuk[4], 0.05, 0.14 } },
	}
end

-- ===== 5 · gracz „AFK” → śpiący kot; Strażnik wkracza, bierze zamach, widzi „Zzz”… i omija go na palcach =====
-- pozycja bossa i kota wzdłuż ścieżki pod drugą bramą; kamera patrzy na +X
-- klip „ruch”: stopa uderza co 1/tempo s; przy tempie 1,724 i starcie w 0,243 s uderzenia wypadają w `kroki`
U.p5 = { kot = V(-8.2, 0, 1.3), kier = V(-0.24, 0, 0.97), kierA = V(-0.43, 0, -0.9), przod = V(-0.88, 0, -0.47), bossOd = 5.28, bossDo = -0.4, tempo = 1.724, start = 0.243,
	kam = { V(-19.0, 2.5, 0.5), V(-3.0, 4.15, -0.4), 48 }, kroki = { 0.92, 1.5, 2.08 }, zamach = 0.4,
	-- „ciii”: nadgarstek względem barku (układ tułowia), kierunek łokcia i miejsce palca względem środka pięści
	nadg = V(-3.3, -2.7, -2.2), lokiec = V(0.6, 0.1, -1), palec = V(0.02, -1.5, 0.6),
	omin = { V(-0.4, 0, 0), V(-1.0, 0, -2.0), V(-1.8, 0, -3.9), V(-2.6, 0, -5.6) } }
-- obrót kości, przy którym kończyna (−Y) wskazuje kierunek `u` w układzie rodzica, a jej przód trzyma się `przod`
local function koncz(u: Vector3, przod: Vector3): CFrame
	local gora = -u.Unit
	local prawo = przod:Cross(gora)
	if prawo.Magnitude < 1e-3 then
		prawo = V(1, 0, 0)
	end
	prawo = prawo.Unit
	local tyl = prawo:Cross(gora).Unit
	return CFrame.fromMatrix(Vector3.zero, prawo, gora, tyl)
end
-- dwie kości ręki Strażnika: od barku do punktu `cel` (układ tułowia, względem barku); łokieć ucieka ku `lok`
local function reka(cel: Vector3, lok: Vector3, a: number, b: number): (Vector3, Vector3)
	local d = math.min(cel.Magnitude, a + b - 0.05)
	local os = cel.Unit
	local x = (a * a - b * b + d * d) / (2 * d)
	local h = math.sqrt(math.max(0, a * a - x * x))
	local bok = (lok - os * lok:Dot(os)).Unit
	local l = os * x + bok * h
	return l, os * d - l
end
-- przechył całej postaci o `kat` stopni wokół stopy podporowej (`bok` = jej odległość od osi, + = prawa; `wys` = korzeń nad ziemią)
local function przechylNaStopie(cf: CFrame, kat: number, bok: number, wys: number): CFrame
	local os = CF(bok, -wys, 0)
	return cf * os * CFrame.Angles(0, 0, rad(kat)) * os:Inverse()
end
zrob[5] = function()
	local q = U.p5
	local sp = P.straznik
	local vp = H.grunt(sp + q.kot)
	local kier, ka = q.kier.Unit, q.kierA.Unit
	local cr = H.kot(vp, vp + kier, "brak")
	local aw = Z.awatar("gosc", vp, vp + ka)
	local tb, to = 0.36, 0.44
	local tz = to + 0.15
	local function pozaAfk(t: number): any
		-- AFK: stoi bez ruchu, ręce luźno, głowa lekko w dół
		return { Head = { -13, 0, 0 }, UpperTorso = { -27, 0, 0 }, LowerTorso = { -4, 0, 0 }, RightUpperArm = { 27, 0, 3 },
			LeftUpperArm = { 27, 0, -3 }, RightUpperLeg = { 4, 0, 0 }, LeftUpperLeg = { 4, 0, 0 } }
	end
	aw:poza(pozaAfk(0))
	local miejsce, wys, nos = miejscePstryku(aw, cr, kier, vp.Y)
	miejsce = H.grunt(miejsce)
	local ks = Z.kot("gosc", vp, vp + ka)
	local oczyS, buziaS = H.oczyKota(ks), Z.buzia(ks)
	local oczyC, buziaC = H.oczyKota(cr), Z.buzia(cr)
	local obl = Z.oblok(vp + V(0, 0.4, 0), 4.2, 1.05, 31, 26)
	local gw = H.gwiazdka(0.75, "FFF6C8")
	local afk = H.tabliczka(aw:czesc("Head"), "AFK", Color3.fromRGB(255, 255, 255), 0.95, 1.5)
	H.tabliczki[#H.tabliczki].off = V(0, 0, 1.45) -- obok głowy, żeby nie zasłaniał twarzy Strażnika
	local zz = H.zetki(ks:czesc("Head"), 1.35, V(0, 0, 0.9), 1.5)
	local zzOd = #H.tabliczki - 2
	local bab = H.blok(A.scena(), "Blysk", V(1, 1, 1), Z.SCHOWEK, "CDEBFF", Enum.Material.SmoothPlastic, Enum.PartType.Ball)
	bab.Transparency, bab.CastShadow = 0.25, false
	local st = H.straznik(sp + V(q.bossOd, 0, 0), vp)
	-- Strażnik ma pięść bez palców: na „ciii” wysuwa z niej jeden kamienny palec
	local piesc: BasePart? = nil
	local jasny = Color3.fromHex("E3CFB0")
	for _, d in st.hrp.Parent:GetDescendants() do
		if d:IsA("BasePart") and d.Parent and d.Parent.Name == "DlonP" then
			if d.Name == "Piesc" then
				piesc = d
			elseif d.Name == "Kostka 1" then
				jasny = d.Color
			end
		end
	end
	local palec = (piesc :: BasePart):Clone()
	palec:ClearAllChildren()
	palec.Name, palec.Size, palec.Transparency, palec.Anchored, palec.Color = "Palec", V(0.6, 1.6, 0.6), 1, false, jasny
	local wPal = Instance.new("Weld")
	wPal.Part0, wPal.Part1, wPal.C0 = piesc, palec, CF(q.palec)
	wPal.Parent = palec
	palec.CFrame = (piesc :: BasePart).CFrame * wPal.C0
	palec.Parent = (piesc :: BasePart).Parent
	local kurzK = H.kurz(sp, Color3.fromRGB(228, 206, 170), 1.8)
	local SIAD: any = { LeftUpperLeg = { 84, 0, -14 }, RightUpperLeg = { 84, 0, 14 }, LeftLowerLeg = { -6, 0, 0 }, RightLowerLeg = { -6, 0, 0 } }
	local kr = q.kroki
	local ZAMACH = 2.12 -- unosi rękę do ciosu
	local STOJ = 2.42 -- widzi śpiącego i zamiera
	local CICHO = 3.05 -- palec do ust
	local PALCE = 3.92 -- rusza na palcach
	local nk = 4 -- kroki na palcach
	local dk = (U.czasy[5] - PALCE + 0.1) / nk
	local function naPalcach(u: number): Vector3 -- u = 0..1 wzdłuż łamanej omijania
		local w = clamp(u, 0, 1) * (#q.omin - 1)
		local i = math.min(math.floor(w), #q.omin - 2)
		return (q.omin[i + 1] :: Vector3):Lerp(q.omin[i + 2], w - i)
	end
	return {
		czas = U.czasy[5],
		gladko = true,
		kamera = {
			{ t = 0, poz = sp + V(-16.9, 2.7, -0.1), cel = sp + V(-8.4, 2.8, -0.15), fov = 42 },
			{ t = 0.6, poz = sp + V(-16.8, 2.8, -0.1), cel = sp + V(-8.4, 2.9, -0.15), fov = 42 },
			{ t = 1.6, poz = sp + q.kam[1], cel = sp + q.kam[2], fov = q.kam[3] },
			{ t = 3.9, poz = sp + q.kam[1] + V(0.2, 0, -0.1), cel = sp + q.kam[2] + V(-0.1, 0, -0.2), fov = q.kam[3] },
			{ t = 5.6, poz = sp + q.kam[1] + V(0.3, 0, -0.3), cel = sp + q.kam[2] + V(-0.6, 0, -1.2), fov = q.kam[3] },
		},
		klatka = function(t: number)
			H.napisPrzezr(afk, if t < to + 0.05 then 0 else 1)
			if t < tz then
				aw:ustaw(vp, vp + ka)
				local pz = pozaAfk(t)
				pz.Head = { pz.Head[1] + 14 * wyj(przedz(t, tb, tb + 0.08)), 0, 0 }
				aw:poza(pz)
				Z.schowaj(ks)
			else
				Z.schowaj(aw)
				local h, pp = podskok(t, tz, 0.45)
				-- chwieje się, siada z opadającą głową i chrapie
				local siad = back(przedz(t, 1.0, 1.24), 0.6)
				local ch = H.chrapanie(t - 1.2, 1.7)
				ks:ustaw(vp, vp + q.przod, h + (UF.siadDy + 0.05) * siad)
				local chw = sin((t - 0.85) * 11) * imp(t, 0.82, 0.3)
				ks:poza(A.dodaj(H.zycieKota(t, 0.25), pp, m({}, SIAD, clamp(siad, 0, 1)), {
					UpperTorso = { (-7 + 4 * ch) * siad, 0, 7 * chw },
					Head = { (-11 + 6 * ch) * g(przedz(t, 0.86, 1.2)), 0, 9 * chw - 13 * siad },
					RightUpperArm = { 26 * siad, 0, 6 }, LeftUpperArm = { 26 * siad, 0, -6 },
				}))
				oczyS(g(przedz(t, 0.8, 0.98)), 1)
				buziaS(0.62 * imp(t, 0.72, 0.34) + 0.16 * ch * siad)
				-- bańka przy nosie rośnie z oddechem: z daleka widać, że śpi
				local rb = (0.1 + 0.27 * ch) * g(przedz(t, 1.3, 1.6))
				if rb > 0.01 then
					bab.Size = V(2, 2, 2) * rb
					bab.CFrame = CF(fk(ks, "Head") * V(0.2, -0.12 - 0.35 * rb, -0.83 - 0.9 * rb))
				else
					bab.CFrame = Z.SCHOWEK
				end
			end
			-- litery „Z” dopiero, gdy kot śpi
			if t > 1.25 then
				zz(t - 1.25)
				for i = zzOd, zzOd + 2 do -- obrys liter gaśnie razem z literą
					H.napisPrzezr(H.tabliczki[i].lab, H.tabliczki[i].lab.TextTransparency)
				end
			else
				for i = zzOd, zzOd + 2 do
					local tb0 = H.tabliczki[i]
					if tb0 then
						H.napisPrzezr(tb0.lab, 1)
					end
				end
			end
			-- Crycket: pstryk, słyszy kroki, zerka przez ramię i czmycha z kadru w lewo
			local pz = skokPstryk(cr, miejsce, kier, wys, t, tb, 0.1)
			local uc = przedz(t, 1.36, 2.0)
			local strach = g(przedz(t, 0.98, 1.12))
			if uc > 0 then
				local pp2 = miejsce + V(-5.2, 0, -3.6) * (uc ^ 1.4)
				cr:ustaw(V(pp2.X, H.gruntRuchu(pp2.X, pp2.Z, miejsce.Y), pp2.Z), pp2 + V(-5.2, 0, -3.6))
				pz = A.dodaj(H.biegKota(t * 3.4, 1), { RightUpperArm = { 80, 0, 20 }, LeftUpperArm = { 80, 0, -20 } })
			end
			if t < 2.02 then
				cr:poza(A.dodaj(pz, H.zycieKota(t, 0.6), { Head = { 14 * strach * (1 - g(uc * 4)), -30 * strach * (1 - g(uc * 4)), 0 },
					LeftEar = { 0, 0, 40 * strach }, RightEar = { 0, 0, -40 * strach } }))
				oczyC(0, 1 + 0.35 * strach)
				buziaC(0.7 * strach)
			else
				Z.schowaj(cr)
			end
			-- Strażnik
			local kl = st.klipy
			local x: number, dz: number, dyS: number, pochS: number, stopaS: number = 0, 0, 0, 0, 1.4
			local NAK: { [string]: CFrame } = {}
			if t < kr[3] + 0.1 then
				-- ciężki marsz: klip „ruch” gry, prędkość zgodna z krokiem klipu (1,7 studa/s przy tempie 1)
				local tm = math.max(0, t - q.start)
				local kon = kr[3] + 0.1 - q.start
				x = q.bossOd + (q.bossDo - q.bossOd) * clamp(tm / kon, 0, 1)
				kl:poza("ruch", (tm * q.tempo) % st.dl("ruch"))
			elseif t < STOJ then
				x = q.bossDo
				kl:poza("atak", q.zamach * g(przedz(t, kr[3] + 0.1, STOJ)))
			else
				x = q.bossDo
				local cis = g(przedz(t, CICHO - 0.22, CICHO + 0.12)) * (1 - g(przedz(t, PALCE - 0.12, PALCE + 0.1)))
				local opad = g(przedz(t, CICHO - 0.4, CICHO - 0.05))
				-- z zamachu wraca do spoczynku, prawa dłoń idzie do ust („shhh”)
				if opad < 1 then
					kl:poza("atak", q.zamach * (1 - opad))
				else
					kl:poza("idle", 0)
				end
				palec.Transparency = if cis > 0.45 then 0 else 1
				if cis > 0 then
					-- nadgarstek pod brodą, dłoń i palec pionowo w górę, przed ustami
					local l1, l2 = reka(q.nadg, q.lokiec, 2.5, 2.3)
					local r1 = koncz(l1, V(0, 0, -1))
					local r2 = r1:Inverse() * koncz(l2, V(0, 1, -0.3))
					NAK.RamieP = CF():Lerp(r1, cis)
					NAK.PrzedramieP = CF():Lerp(r2, cis)
					NAK.DlonP = CF():Lerp((r1 * r2):Inverse() * koncz(V(0, 1, 0), V(0, 0, -1)), cis)
				end
				-- na palcach: kolano wysoko, stopa miękko w dół, tułów kiwa się, łapy uniesione jak u skradającego się
				local pal = g(przedz(t, PALCE - 0.15, PALCE + 0.12))
				if t > PALCE - 0.15 then
					local tt = math.max(0, t - PALCE)
					local n = math.floor(tt / dk)
					local u = tt / dk - n
					local suw = g(clamp((u - 0.12) / 0.72, 0, 1))
					local p = naPalcach((n + suw) / nk)
					x, dz = p.X, p.Z
					local wzn = sin(clamp(u, 0, 1) * math.pi)
					local lewa = n % 2 == 0
					local A9 = 9 * pal
					local function noga(zamach: boolean): (number, number, number)
						if zamach then
							local ud = -A9 + 2 * A9 * suw + 44 * wzn * pal
							local go = -70 * wzn * pal
							return ud, go, -(ud + go) - 26 * wzn * pal
						end
						local ud = A9 - 2 * A9 * suw
						return ud, 0, -ud
					end
					local ul, gl, sl = noga(lewa)
					local ur, gr, sr = noga(not lewa)
					NAK.UdoL, NAK.GolenL, NAK.StopaL = CFrame.Angles(rad(ul), 0, 0), CFrame.Angles(rad(gl), 0, 0), CFrame.Angles(rad(sl), 0, 0)
					NAK.UdoP, NAK.GolenP, NAK.StopaP = CFrame.Angles(rad(ur), 0, 0), CFrame.Angles(rad(gr), 0, 0), CFrame.Angles(rad(sr), 0, 0)
					dyS = 0.22 * wzn * pal
					-- lewa noga w górze → ciężar na prawej: tułów idzie w prawo
					pochS, stopaS = (if lewa then -1 else 1) * 3.4 * wzn * pal, if lewa then 1.4 else -1.4
					local lap = CFrame.Angles(rad(34 * pal), 0, rad(-5 * pal))
					NAK.RamieL = lap
					NAK.PrzedramieL = CFrame.Angles(rad((60 + 8 * wzn) * pal), 0, 0)
					NAK.DlonL = CFrame.Angles(rad(-70 * pal), 0, 0)
					NAK.RamieP = (NAK.RamieP or CF()):Lerp(CFrame.Angles(rad(34), 0, rad(5)), pal)
					NAK.PrzedramieP = (NAK.PrzedramieP or CF()):Lerp(CFrame.Angles(rad(60 + 8 * wzn), 0, 0), pal)
					NAK.DlonP = CFrame.Angles(rad(-70 * pal), 0, 0)
				end
			end
			-- głowa: marsz — patrzy przed siebie; potem w dół na kota, przy „shhh” w kamerę, na palcach zerka na kota
			local dol = g(przedz(t, 1.3, 1.9))
			local prz = g(przedz(t, STOJ + 0.12, STOJ + 0.32)) * (1 - g(przedz(t, CICHO - 0.2, CICHO))) -- przekrzywia głowę
			local pal2 = g(przedz(t, PALCE, PALCE + 0.3))
			NAK.Glowa = CFrame.Angles(rad(-26 * dol), rad(-34 * pal2), rad(15 * prz))
			for _, n in { "Glowa", "RamieL", "RamieP", "PrzedramieL", "PrzedramieP", "DlonL", "DlonP", "UdoL", "UdoP", "GolenL", "GolenP", "StopaL", "StopaP" } do
				kl:ustawNakladke(n, NAK[n])
			end
			kl:zastosuj()
			local poz = V(sp.X + x, st.cf0.Position.Y + dyS, sp.Z + dz)
			-- idzie bokiem do kota, przodem prawie do kamery
			local patrz = V(vp.X - 4, poz.Y, vp.Z + dz * 0.75)
			st.hrp.CFrame = przechylNaStopie(CFrame.lookAt(poz, patrz), pochS, stopaS, st.cf0.Position.Y - sp.Y)
			gw((t - tb) / 0.32, nos)
			obl(t - to)
		end,
		zdarzenia = {
			{ t = kr[1], fn = function() (kurzK.Parent :: BasePart).CFrame = CF(sp + V(2.9, 0.3, 1.4)); kurzK:Emit(12) end },
			{ t = kr[2], fn = function() (kurzK.Parent :: BasePart).CFrame = CF(sp + V(1.0, 0.3, -1.4)); kurzK:Emit(12) end },
			{ t = kr[3], fn = function() (kurzK.Parent :: BasePart).CFrame = CF(sp + V(-0.8, 0.3, 1.4)); kurzK:Emit(12) end },
		},
		wstrzasy = { { tb, 0.05, 0.12 }, { to + 0.02, 0.08, 0.22 }, { kr[1], 0.2, 0.3 }, { kr[2], 0.26, 0.3 }, { kr[3], 0.32, 0.34 } },
	}
end

-- ===== 6 · Crycket sam na ścieżce, zauważa widza, podchodzi pod sam obiektyw: „you're next”, łapa, biel =====
U.p6 = { kam = V(0, 2.62, 6.9), start = V(-0.4, 0, -1.2), kier = V(0.9, 0, -0.43), konZ = 3.0, tb = 2.56, wypad = 1.42, wyciag = 0.75,
	lapa = { 29, -25, 58 } } -- cios w obiektyw: dodatek do ramienia w górę i do środka, zgięcie dłoni (poduszki ku widzowi)
zrob[6] = function()
	local q = U.p6
	local W = P.walka
	local start = H.grunt(W + q.start)
	local cr = H.kot(start, start + q.kier, "brak")
	local oczy, buzia = H.oczyKota(cr), Z.buzia(cr)
	local kam = W + q.kam
	local kon = H.grunt(V(kam.X, W.Y, W.Z + q.konZ))
	local kat0 = math.atan2(q.kier.Z, q.kier.X)
	local tb = q.tb
	-- biel pod sam obiektyw: kule wyrastają między łapą a kamerą
	local kule = {}
	local r = Random.new(5)
	for i = 1, 16 do
		local b = H.blok(A.scena(), "Blysk", V(1, 1, 1), Z.SCHOWEK, if i % 3 == 0 then "FFF4E0" else "FFFFFF", Enum.Material.Neon, Enum.PartType.Ball)
		b.CastShadow = false
		kule[i] = { b = b, x = r:NextNumber(-1, 1), y = r:NextNumber(-1, 1), op = r:NextNumber(0, 0.08) }
	end
	return {
		czas = U.czasy[6],
		gladko = true,
		kamera = {
			{ t = 0, poz = kam + V(0, 0, 0.5), cel = W + V(-0.2, 2.5, -1), fov = 40 },
			{ t = 1.0, poz = kam, cel = W + V(0, 2.5, 0), fov = 40 },
			{ t = 1.9, poz = kam + V(0, -0.1, 0), cel = kam + V(0, -0.12, -3), fov = 40 },
			{ t = 2.4, poz = kam + V(0, -0.2, 0), cel = kam + V(0, -0.2, -3), fov = 40 },
			{ t = 3.0, poz = kam + V(0, -0.2, 0), cel = kam + V(0, -0.2, -3), fov = 40 },
		},
		klatka = function(t: number)
			-- otrzepuje łapy, uszy łapią dźwięk, odwraca głowę, potem cały idzie ku kamerze
			local ob = g(przedz(t, 0.5, 0.92))
			local idz = przedz(t, 0.78, 1.72)
			local poz = start:Lerp(kon, g(idz))
			local doK = math.atan2(kam.Z - poz.Z, kam.X - poz.X)
			local kat = kat0 + (doK - kat0) * ob
			local skok = 0
			if t > tb - 0.2 and t < tb + 0.12 then
				skok = 0.16 * sin(clamp((t - tb + 0.2) / 0.32, 0, 1) * math.pi)
			end
			local dotyk = wyj(przedz(t, tb - 0.12, tb))
			poz += V(cos(kat), 0, sin(kat)) * q.wypad * dotyk -- wypad ku obiektywowi
			local gr = V(poz.X, H.gruntRuchu(poz.X, poz.Z, W.Y), poz.Z)
			cr:ustaw(gr, gr + V(cos(kat), 0, sin(kat)) * 5, skok)
			local ruch = imp(t, 0.74, 1.02)
			local otrz = sin(t * 26) * (1 - g(przedz(t, 0.3, 0.42)))
			local glowa = -70 * g(przedz(t, 0.34, 0.52)) * (1 - ob)
			local przech = 13 * g(przedz(t, 1.72, 1.92)) * (1 - g(przedz(t, tb - 0.3, tb - 0.1)))
			local lapa = g(przedz(t, tb - 0.42, tb - 0.14))
			cr:poza(A.dodaj(H.zycieKota(t, 0.9), H.chodKota(t * 2.5, ruch), {
				Head = { 4 * g(idz) + 8 * dotyk, glowa - 19 * dotyk, przech },
				RightUpperArm = { 40 * (1 - g(przedz(t, 0.3, 0.5))) + 102 * lapa + q.lapa[1] * dotyk, 0, 14 * lapa + q.lapa[2] * dotyk + 6 * otrz },
				-- łapa „strzela” w obiektyw: przedramię wysuwa się z rękawa (z przodu widać samą poduszkę)
				RightLowerArm = { 62 * (1 - g(przedz(t, 0.3, 0.5))) + 74 * lapa * (1 - dotyk), 0, 0, -q.wyciag * dotyk },
				RightHand = { q.lapa[3] * dotyk, 0, 0 },
				LeftUpperArm = { 40 * (1 - g(przedz(t, 0.3, 0.5))), 0, -6 * otrz },
				LeftLowerArm = { 62 * (1 - g(przedz(t, 0.3, 0.5))), 0, 0 },
				UpperTorso = { -5 * lapa - 1 * dotyk, 28 * dotyk, 0 },
				LeftEar = { 0, 0, -12 * imp(t, 0.24, 0.16) }, RightEar = { 0, 0, 12 * imp(t, 0.28, 0.16) },
			}))
			oczy(H.mruganie(t, { 1.28, 2.06 }), 1 + 0.12 * g(przedz(t, 1.7, 1.9)))
			buzia(0)
			local dt = t - tb - 0.09 -- łapa ma chwilę, żeby było ją widać
			for _, k in kule do
				local u = clamp((dt - k.op) / 0.2, 0, 1)
				if u <= 0 then
					k.b.CFrame = Z.SCHOWEK
				else
					local sz = 1.5 * back(u, 1)
					k.b.Size = V(sz, sz, sz)
					k.b.CFrame = CF(kam + V(k.x * 0.62, -0.2 + k.y * 1.1, -1.55 - 0.25 * (1 - u)))
				end
			end
		end,
		wstrzasy = { { tb, 0.05, 0.14 } },
	}
end

-- dla następnych filmów serii (UjeciaKot2 itd.): te same pozy, skok z łapą na nosie i podskok po zamianie
U.pomoc = { m = m, STOI = STOI, PRZYSIAD = PRZYSIAD, PSTRYK = PSTRYK, LAPY = LAPY, pozaPochyl = pozaPochyl,
	miejscePstryku = miejscePstryku, skokPstryk = skokPstryk, podskok = podskok, koncz = koncz, reka = reka,
	przechylNaStopie = przechylNaStopie }

function U.zrob(n: number): any
	A.wyczysc()
	table.clear(H.tabliczki)
	H.warstwaNapisow():ClearAllChildren()
	H.odkryj()
	UF.swiatlo(SWIATLO[n] or "seria_las")
	Z.glebia(GLEBIA[n])
	local u = zrob[n]()
	u.numer = n
	Z.zgasLampki()
	local k = u.klatka
	u.klatka = function(t: number)
		k(t)
		H.ustawTabliczki()
	end
	return u
end

function U.graj(n: number, skala: number?, przed: number?)
	Film.stop()
	Film.przesuniecie = 0
	local u = U.zrob(n)
	Film.graj(u, skala, przed)
	return u.czas
end

function U.stopklatka(n: number, t: number)
	Film.stop()
	local u = U.zrob(n)
	Film.przesuniecie = t
	Film.graj(u, 1e-6, 0)
	return u
end

return U
