--!native
--!optimize 2
-- Otwieranie kapsuły po golu. Cała scena jest funkcją czasu:
-- piłka odskakuje i zmienia się w kapsułę z uszami → trzy coraz mocniejsze szarpnięcia (toczy się po ziemi bez poślizgu) → skobel puszcza, wieko
-- odskakuje na zawiasie → wypływa orb → siada na ziemi i staje się bańką, w której losują się sylwetki → odsłonięcie → (duże rosną skokami)
-- → zwierzak zmienia się w iskry i małym orbem odlatuje do zagrody (+Z boiska). Po końcu nic nie zostaje.
-- SZCZERY ORB: barwa = Wzory.klasa wyniku (1 szary, 2 zielony, 3 niebieski, 4 fioletowy, 5 złoty), wielkość = wielkość zwierzaka, siła efektów = klasa (MOC).
--   Otwieranie.przygotuj(strefa)          -- wcześniej, np. przy wejściu na boisko: buduje siatki, potem graj startuje od razu
--   local o = Otwieranie.graj({ wynik, pilka = CFrame, kotek = CFrame, kamera, napis = function(co, dane) end, powrot = nil | CFrame | function() → CFrame, FOV })
--       -- nie oddaje klatek; powrot: dokąd kamera wraca pod koniec (np. kamera gracza), bez tego zostaje przy zwierzaku
--       -- napis: "tasma" { szansa, nazwa = "???", nr, ile, klasa } przy każdej sylwetce, "wynik" (wynik) przy odsłonięciu, "koniec"
--   o:ustaw(dt) → koniec?    o:kamera() → CFrame, FOV    o:przyspiesz()    o:usun()    o.CH: chwile (sekundy z o.t), np. do dźwięku    o.klasa: 1–5
local Lighting = game:GetService("Lighting")
local RS = game:GetService("ReplicatedStorage")
local Wspolne = RS:WaitForChild("Pojedynek"):WaitForChild("Wspolne")
local Crycket = RS:WaitForChild("Crycket")
local L = require(Wspolne:WaitForChild("Klocki"))
local S = require(Wspolne:WaitForChild("Siatki"))
local Katalog = require(Crycket:WaitForChild("Katalog"))
local Wzory = require(Crycket:WaitForChild("Wzory"))
local Boisko = require(Crycket:WaitForChild("BoiskoDane"))
local Zwierzaki = require(Crycket:WaitForChild("Zwierzaki"))
local Siatka = require(Crycket.Zwierzaki:WaitForChild("Siatka"))
local V3, CF, KAT, RGB = Vector3.new, CFrame.new, CFrame.Angles, Color3.fromRGB
local sin, cos, pi, max, min, clamp, abs, exp, floor, sqrt = math.sin, math.cos, math.pi, math.max, math.min, math.clamp, math.abs, math.exp, math.floor, math.sqrt
local TAU, Y, BIEL = 2 * pi, Vector3.yAxis, Color3.new(1, 1, 1)
local PLASKO = V3(1, 0, 1)
local gladko, mix, los, wyjscie, sprezyscie, klucze = L.gladko, L.mix, L.los, L.wyjscie, L.sprezyscie, L.klucze
local O = {}
O.__index = O

-- barwa klasy: odcienie z Katalog.RZADKOSCI, ale nasycone, bo dzienne światło i poświata je rozjaśniają. Części z Neonu dostają ją przez S.E.
local ORB = { RGB(166, 172, 190), RGB(36, 190, 78), RGB(28, 126, 255), RGB(180, 66, 250), RGB(255, 178, 16) }
local NIC = RGB(226, 232, 246) -- światło w szparze, zanim cokolwiek zdradzi
local WIELKOSC = { small = 0.42, normal = 0.58, big = 0.82, huge = 1.12, colossal = 1.50 } -- promień orbu
-- ile czego dostaje klasa. zawis: jak długo orb wisi nad kapsułą
local MOC = {
	{ luna = 0, ogon = 0.35, slup = 0, fale = 0, prom = 0, isk = 0, konf = 0, lampa = 0, noc = 0, blysk = 0, zawis = 0.10 },
	{ luna = 0.34, ogon = 0.60, slup = 0, fale = 1, prom = 0, isk = 7, konf = 0, lampa = 0.3, noc = 0.15, blysk = 0.45, zawis = 0.14 },
	{ luna = 0.50, ogon = 0.80, slup = 0.40, fale = 1, prom = 0, isk = 12, konf = 6, lampa = 0.55, noc = 0.40, blysk = 0.65, zawis = 0.20 },
	{ luna = 0.72, ogon = 0.95, slup = 0.75, fale = 2, prom = 8, isk = 18, konf = 12, lampa = 0.9, noc = 0.75, blysk = 0.85, zawis = 0.34 },
	{ luna = 0.95, ogon = 1.10, slup = 1.00, fale = 2, prom = 12, isk = 26, konf = 22, lampa = 1.35, noc = 1.00, blysk = 1.00, zawis = 0.50 },
}
local CUKIERKI = { RGB(255, 96, 170), RGB(72, 190, 255), RGB(255, 204, 52), RGB(110, 226, 120), RGB(176, 120, 255) }
local AKCENT = { gold = { RGB(255, 190, 44) }, rainbow = CUKIERKI, diamond = { RGB(150, 226, 255) } } -- wariant barwi tylko część iskier i konfetti
local PYL = { trawa = RGB(214, 226, 176), pustynia = RGB(246, 216, 158), candy = RGB(255, 220, 236) }

---------------------------------------------------------------- przygotowanie siatek
local wzorKr -- krąg na ziemi
local function krag()
	if not wzorKr then wzorKr = S.obrecz(BIEL, 0.20, 0) end
	return wzorKr:Clone()
end
function O.przygotuj(strefa)
	for _, id in { "kapsula", "orb", "znak" } do Zwierzaki.przygotuj(id) end
	if not wzorKr then krag():Destroy() end
	for _, p in Katalog.PETY do if not strefa or p.strefa == strefa then Zwierzaki.przygotuj(p.id, "cien") end end
end

---------------------------------------------------------------- oś czasu
local SRED = 2.9 -- średnica kapsuły; piłka ma 2 × Boisko.RP
local ZAT, LAD = 0.36, 0.52 -- zatrzask krawędzi, lądowanie
local WST = { { 0.82, 0.34, 0.27 }, { 1.31, 0.38, 0.44 }, { 1.84, 0.46, 0.66 } } -- szarpnięcia: start, długość, przechył (radiany)
local ZAM, OTW, ORBT = 2.46, 2.54, 2.60 -- skobel, wieko, wylot orbu
local KIWNIECIE = { { 0, 0 }, { 0.12, -0.13 }, { 0.36, 1 }, { 0.63, -0.40 }, { 0.83, 0.12 }, { 1, 0 } } -- zamach, przechył, odbicie z powrotem, spokój
local SZPARA = { 0.08, 0.13, 0.21 } -- o ile radianów uchyla się wieko
local function osCzasu(s, w)
	local n = max(1, w.szansa or 1)
	local kl = s.klasa
	local kon = Katalog.wg.ROZMIARY[w.rozmiar] or Katalog.wg.ROZMIARY.normal
	s.kk = kon.skala
	local wzr = {}
	for _, r in Katalog.ROZMIARY do
		if (r.skala > 1 and r.skala <= kon.skala) or (r.skala < 1 and kon.skala < 1) then table.insert(wzr, r.skala) end
	end
	s.WYL = ORBT + 0.24 + 0.02 * kl + MOC[kl].zawis -- koniec zawisu
	s.SPAD = s.WYL + 0.36
	-- kroki losowania: na początku wszystkie wyniki wyglądają podobnie, potem szansa ucieka w górę coraz większymi skokami
	local ile = 7 + 2 * kl
	local D = 0.70 + 0.19 * kl - 0.14 * max(0, #wzr - 1)
	s.kroki = {}
	local ost
	for i = 1, ile do
		local u = i / ile
		local v = if i == ile then n else max(1, floor(n ^ (u ^ 1.6) + 0.5))
		local id
		if i == ile then
			id = w.id
		else
			local k = floor(los(i, 3.1 + s.z) * #s.losowe) + 1
			for j = 0, #s.losowe - 1 do
				id = s.losowe[(k + j - 1) % #s.losowe + 1]
				if id ~= ost and (i < ile - 1 or id ~= w.id) then break end
			end
		end
		ost = id
		s.kroki[i] = { t = s.SPAD + 0.06 + D * (0.32 * (u - 1 / ile) + 0.68 * (u - 1 / ile) ^ 2.4), szansa = v, id = id, klasa = if i == ile then kl else min(kl, Wzory.klasaSzansy(s.strefa, v)) }
	end
	s.LK = s.kroki[ile].t
	s.ODS = s.LK + 0.30 + 0.055 * kl
	-- wielkość rośnie skokami
	s.wzrost = {}
	local t = s.ODS + 0.40
	for _, k in wzr do
		table.insert(s.wzrost, { t = t, k = k })
		t += 0.26
	end
	s.KY = max(s.ODS + 0.74 + 0.13 * kl, (if #wzr > 0 then s.wzrost[#wzr].t + 0.56 + 0.04 * kl else 0)) -- zwierzak zmienia się w iskry
	s.KON = s.KY + 0.66
	s.ZNIK = s.ODS + 0.12 -- kapsuła robi miejsce zwierzakowi
	s.CH = {
		zatrzask = ZAT, ladowanie = LAD, wstrzasy = { WST[1][1], WST[2][1], WST[3][1] }, zamek = ZAM, otwarcie = OTW, spadek = s.SPAD,
		kroki = s.kroki, odsloniecie = s.ODS, wzrost = s.wzrost, powrot = s.KY, koniec = s.KON,
	}
end
-- przechył kapsuły (radiany, + od kotka), uchylenie wieka i światło w szparze
local STRONA = { 1, -1, 1 } -- najmocniejsze szarpnięcie idzie od kotka
local function kiwa(t)
	local kat, szp, moc, nr = 0, 0, 0, 0
	for i, w in WST do
		local u = (t - w[1]) / w[2]
		if u > 0 then nr = i end
		if u > 0 and u < 1 then
			kat = w[3] * STRONA[i] * klucze(KIWNIECIE, u, 2)
			local p = max(0, sin(pi * min(1, u / 0.80))) ^ 0.8
			szp, moc = SZPARA[i] * p, (0.45 + 0.25 * i) * p
		end
	end
	return kat, szp, moc, nr
end

---------------------------------------------------------------- kadry. u: 0–1 postęp w obrębie kadru; s: scena albo sprawdzane ułożenie (te same pola)
-- Górna trzecia część ekranu jest na szansę i nazwę: zwraca wysokość, na którą patrzy kamera z wysokości h i odległości dal,
-- żeby czubek zwierzaka (wys) był najwyżej 25% połowy ekranu nad środkiem.
local function celuj(h, dal, wys, fov)
	local tg = math.tan(math.rad(fov / 2))
	local czubek = math.atan((wys - h) / dal) - math.atan(0.25 * tg)
	local srodek = math.atan((0.5 * wys - h) / dal) + math.atan(0.24 * tg)
	return h + dal * math.tan(max(czubek, srodek))
end
local BANKA = 0.52 -- promień bańki względem najwyższej sylwetki
local function kadr(s, nr, u)
	local cel, dal, h, y, fov
	if nr == 1 then
		cel, dal, h, y, fov = s.C - s.R * (s.st * 0.5), mix(10.6, 9.5, u), 3.3, 2.30, 50
	elseif nr == 2 then
		dal, h, fov = mix(9.4, 8.7, u), 2.7, 50
		cel, y = s.Q - s.R * (s.st * 0.7), celuj(h, dal, s.wysL * BANKA * 2 + 0.25, 50)
	else
		dal, h, fov = s.dal, 2.0 + 0.30 * s.wysK, s.fovK
		cel, y = s.Q2 - s.R * (s.st * 0.06 * dal), celuj(h, dal, s.wysK, fov)
	end
	return cel + s.F * dal + Y * h, cel + Y * y, fov
end

---------------------------------------------------------------- ustawienie sceny: gdzie stanie kapsuła, zwierzak i kamera
-- F: od sceny do widza, R: w prawo na ekranie, st: po której stronie kapsuły stanie zwierzak (kotek jest po drugiej).
-- Każde ułożenie jest rzutowane na ekran i dostaje karę za zasłanianie, za oczy kotka pod napisami, za wyjście poza boisko i za długi obrót kamery.
local KOT_W, KOT_H = 1.75, 6.0 -- połowa szerokości, wysokość
local OCZY = { V3(-0.89, 4.65, -1.5), V3(0.89, 4.65, -1.5) } -- w układzie kotka
local NAPIS_X, NAPIS_Y = 0.66, 0.30 -- od jakiej wysokości i do jakiej szerokości ekranu (połówki) sięgają napisy
local SKOS = 16 / 9
local function rzut(p, v, r, u, tg, X)
	local d = X - p
	local z = max(0.3, d:Dot(v))
	return d:Dot(r) / (z * tg * SKOS), d:Dot(u) / (z * tg), z
end
local function prostokat(p, v, r, u, tg, X, w, h) -- słup o połowie szerokości w i wysokości h, stojący w X → lewo, prawo, dół, góra, głębokość
	local x, y0, z = rzut(p, v, r, u, tg, X)
	local x1, y1 = rzut(p, v, r, u, tg, X + Y * h)
	local s = w / (z * tg * SKOS)
	return { min(x, x1) - s, max(x, x1) + s, y0, y1, z }
end
local function nachodzi(a, b) -- jaka część węższego jest zasłonięta (0–1)
	local x = min(a[2], b[2]) - max(a[1], b[1])
	local y = min(a[4], b[4]) - max(a[3], b[3])
	if x <= -0.03 or y <= 0 then return 0 end
	return (x + 0.03) / min(a[2] - a[1], b[2] - b[1])
end
local function dojazd(s, kam, x, dl) -- wejście kamery: łuk dookoła kapsuły → kąt, promień, wysokość, długość łuku; dl: 1 krótszą stroną, −1 dłuższą
	local p = kadr(s, 1, 0)
	local v0, v1 = kam.Position - s.C, p - s.C
	local r0, r1 = sqrt(v0.X * v0.X + v0.Z * v0.Z), sqrt(v1.X * v1.X + v1.Z * v1.Z)
	local k0, k1 = math.atan2(v0.X, v0.Z), math.atan2(v1.X, v1.Z)
	if r0 < 1 then k0 = k1 end
	local d = (k1 - k0 + pi) % TAU - pi
	if dl < 0 then d -= TAU * (if d > 0 then 1 else -1) end
	return k0 + d * x, mix(r0, r1, x), mix(v0.Y, v1.Y, x), abs(d)
end
local function ulozenie(s, a, kam)
	local B, K = a.pilka.Position, a.kotek.Position
	s.y = K.Y
	s.B, s.K, s.kam0 = B, K, kam
	local dane = Zwierzaki.dane(a.wynik.id)
	s.rk, s.wysK = dane.r * s.kk, dane.wys * s.kk
	s.wysL = 0 -- najwyższa sylwetka w losowaniu
	for _, id in s.losowe do s.wysL = max(s.wysL, Zwierzaki.dane(id).wys) end
	s.fovK = if s.kk > 3 then 56 else 50 -- kolosalny: trochę szerszy kadr zamiast cofania się za trybuny
	s.dal = clamp(s.wysK / (1.04 * math.tan(math.rad(s.fovK / 2))) + 0.75 * s.rk, 8.8, 21)
	local CI = Boisko.CF:Inverse()
	local bk = CI * K
	local naBoisku = abs(bk.X) < Boisko.SZER + 4 and bk.Z > -Boisko.DL - 4 and bk.Z < Boisko.TYL + 4
	local function poza(p, m) -- o ile studów punkt wystaje poza murawę albo wchodzi w bramkę
		if not naBoisku then return 0 end
		local q = CI * p
		local w = max(0, abs(q.X) - (Boisko.SZER - m)) + max(0, q.Z - (Boisko.TYL - m)) + max(0, 3 + m - Boisko.DL - q.Z)
		if abs(q.X) < 9 + m then w += max(0, -28 + m - q.Z) end
		return w
	end
	local function ziemia(p) return V3(p.X, s.y, p.Z) end
	local f0 = (kam.Position - K) * PLASKO
	f0 = if f0.Magnitude > 0.5 then f0.Unit else (-kam.LookVector * PLASKO).Unit
	local naj, wyn = 1e9, nil
	local w = { y = s.y, wysL = s.wysL, wysK = s.wysK, dal = s.dal, fovK = s.fovK }
	for kat = -168, 168, 24 do
		local F = KAT(0, math.rad(kat), 0) * f0
		local R = Y:Cross(F)
		for _, st in { 1, -1 } do
			for _, d in { { 4.6, 1.2 }, { 5.8, -0.6 }, { 5.0, 3.0 } } do -- kapsuła od kotka: w bok i ku widzowi
				w.F, w.R, w.st = F, R, st
				w.C = ziemia(K + R * (st * d[1]) + F * d[2])
				w.Q = ziemia(w.C + R * (st * 3.9) + F * 0.8)
				w.Q2 = ziemia(w.Q + R * (st * (s.rk - dane.r) * 0.55) - F * ((s.rk - dane.r) * 0.45))
				local P = { { kadr(w, 1, 1) }, { kadr(w, 2, 1) }, { kadr(w, 3, 1) } }
				local kara = abs(kat) * 0.013 + 0.12 * d[1] + 3 * poza(w.C, 2.5) + 3 * poza(w.Q, 2) + 3 * poza(w.Q2, s.rk + 0.8)
				for _, q in P do kara += 2.2 * poza(q[1], 0.8) end
				-- piłka nie przelatuje przez kotka
				local e = (w.C - B) * PLASKO
				local x = clamp((K - B):Dot(e) / max(0.01, e:Dot(e)), 0, 1)
				kara += 5 * max(0, 1.9 - ((B + e * x - K) * PLASKO).Magnitude)
				if kara >= naj then continue end
				for nr, q in P do
					local p = q[1]
					local v = (q[2] - p).Unit
					local r = v:Cross(Y).Unit
					local u = r:Cross(v)
					local tg = math.tan(math.rad(q[3] / 2))
					local kot = prostokat(p, v, r, u, tg, K, KOT_W, KOT_H)
					local kap = prostokat(p, v, r, u, tg, w.C, 0.60 * SRED, 1.55 * SRED)
					local pet = if nr == 2 then prostokat(p, v, r, u, tg, w.Q, s.wysL * BANKA, s.wysL * BANKA * 2) else prostokat(p, v, r, u, tg, w.Q2, s.rk + 0.1, s.wysK)
					if (K - p):Dot(v) > 0.8 then -- kotek przed kamerą
						if nr < 3 then kara += 9 * nachodzi(kot, kap) end
						if nr > 1 then
							kara += 12 * nachodzi(kot, pet)
							if (p - K):Dot(a.kotek.LookVector) > 0 then -- twarzą do kamery: oczy nie mogą być pod napisami
								local pod = 0
								for _, o in OCZY do
									local ex, ey = rzut(p, v, r, u, tg, a.kotek * o)
									pod = max(pod, min(NAPIS_X + 0.03 - abs(ex), ey + 0.06 - NAPIS_Y, 1.05 - ey))
								end
								if pod > 0 then kara += 3 + 8 * pod end
							end
						end
						if kot[5] < 6 then kara += 1.5 * (6 - kot[5]) end -- wielki kotek tuż przed kamerą
						if nr == 1 then kara += 2 * max(0, max(kot[1], -kot[2]) - 0.7) end -- na początku kotek ma być na ekranie
					else
						kara += 2
					end
					if nr == 2 then kara += 7 * nachodzi(kap, pet) end
				end
				if kara >= naj then continue end
				-- kamera w drodze omija kotka i nie zatacza pełnego koła
				local dr, ruch = 1, 1e9
				for _, dl in { 1, -1 } do
					local z, dd = 0, 0
					for i = 1, 7 do
						local k, ra, h, dk = dojazd(w, kam, i / 8, dl)
						dd = dk
						local q = w.C + V3(sin(k) * ra, h, cos(k) * ra)
						local o = ((q - K) * PLASKO).Magnitude
						if q.Y - s.y < KOT_H + 1.2 and (kam.Position - K).Magnitude > 4 then z += max(0, 3.2 - o) * 1.6 end
						z += 0.4 * poza(q, -2)
					end
					z += dd * 0.55
					if z < ruch then dr, ruch = dl, z end
				end
				kara += ruch
				if kara < naj then naj, wyn = kara, { F = F, R = R, st = st, C = w.C, Q = w.Q, Q2 = w.Q2, dr = dr } end
			end
		end
	end
	for k, v in wyn do s[k] = v end
	s.kara = naj
	s.przod = CFrame.lookAlong(Vector3.zero, s.F).Rotation -- przodem do widza
	local _, _, _, dk = dojazd(s, kam, 0, s.dr)
	s.WJAZD = 0.95 + 0.16 * dk -- dłuższy obrót trwa dłużej
end

---------------------------------------------------------------- budowa
local function smuga(s, k0, z, dysk, le)
	local x = L.Smuga.nowa(s.kotwica, k0, k0, z, dysk)
	x.b.LightEmission = le or 0.12 -- w dziennym świetle pełna emisja robi z każdej barwy biel
	return x
end
local function barwa(x, c)
	if x.kol ~= c then
		x.kol = c
		x.b.Color = ColorSequence.new(c)
	end
end
local function czesc(dom, ksztalt, kolor, mat)
	local p = Instance.new("Part")
	p.Shape, p.Color, p.Material, p.Size = ksztalt, kolor, mat or Enum.Material.SmoothPlastic, V3(0.3, 0.3, 0.3)
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow, p.Transparency, p.Parent = true, false, false, false, false, 1, dom
	return p
end
local KULA, WALEC, NEON = Enum.PartType.Ball, Enum.PartType.Cylinder, Enum.Material.Neon
local ZATRZASK = S.E(RGB(255, 196, 70))
local ZNIKA, NA_PYL = 9, 7 -- iskry znikającego zwierzaka, obłoczki pyłu na jedno zdarzenie
local function zbuduj(s)
	local dom, M, kl = s.dom, MOC[s.klasa], ORB[s.klasa]
	s.kotwica = czesc(dom, KULA, BIEL)
	s.kotwica.Name, s.kotwica.CFrame = "Kotwica", CF() -- smugi mają położenia świata, więc ta część nie rusza się z zera
	local function model(id)
		local w, st = {}, {}
		for _, k in Zwierzaki.dane(id).kosci do st[k[1]] = V3(k[3], k[4], k[5]) end
		for _, x in Siatka.wzor(Zwierzaki.dane(id), "zwykly") do
			local m = x.m:Clone()
			m.Name, m.Transparency, m.Parent = x.kosc, 1, dom
			w[x.kosc] = { m = m, b = m.Size, st = st[x.kosc] }
		end
		return w, st
	end
	s.kaps, s.kst = model("kapsula")
	s.kula = model("orb")
	-- klasa 1 to matowa kulka, reszta świeci własną barwą
	for n, x in { Kula = 0, Lapka = 0.45, Blik = 0.88 } do
		local m = s.kula[n].m
		if s.klasa == 1 then
			m.Material, m.Color = Enum.Material.SmoothPlastic, kl:Lerp(BIEL, x * 0.6)
		else
			m.Material, m.Color = NEON, S.E(kl:Lerp(BIEL, x))
		end
	end
	s.zar = czesc(dom, WALEC, s.zary[1], NEON) -- światło w środku kapsuły
	s.cienie = {}
	for i = 1, 2 do s.cienie[i] = czesc(dom, WALEC, RGB(38, 62, 96)) end
	s.kregi = {} -- 1–2: krąg pod bańką i zwierzakiem, dalej fale
	for i = 1, 2 + max(1, M.fale) do
		local m = krag()
		m.Transparency, m.Parent = 1, dom
		s.kregi[i] = { m = m, b = m.Size }
	end
	s.szpara = { smuga(s, NIC, 0.6, false, 0.35), smuga(s, NIC, 0.6, false, 0.35) } -- dwie połówki, gasną ku końcom
	s.pyl, s.prom, s.isk, s.konf, s.slup = {}, {}, {}, {}, {}
	for i = 1, 2 * NA_PYL do s.pyl[i] = czesc(dom, KULA, s.pylK) end
	for i = 1, max(ZNIKA, M.isk) do s.isk[i] = smuga(s, kl, 0.5, false, 0.30) end
	if M.luna > 0 then
		s.luna, s.luna2 = smuga(s, kl, -0.4, true), smuga(s, kl, -1.4, true)
		s.blysk = smuga(s, kl:Lerp(BIEL, 0.35), 1.6, true, 0.45)
	end
	if M.slup > 0 then s.slup = { smuga(s, s.swiatlo, -0.6), smuga(s, s.swiatlo:Lerp(BIEL, 0.45), -0.3, false, 0.45) } end
	for i = 1, M.prom do s.prom[i] = smuga(s, if i % 2 == 0 then s.swiatlo else s.swiatlo:Lerp(BIEL, 0.35), -3, false, 0.35) end
	local akc = AKCENT[s.wynik.wariant]
	for i = 1, M.konf do s.konf[i] = czesc(dom, KULA, if akc and i % 2 == 0 then akc[i // 2 % #akc + 1] else (if i % 3 == 0 then kl:Lerp(BIEL, 0.55) else kl)) end
	s.ogon = L.Wstega.nowa(s.kotwica, 6, { { k0 = kl, w = 1, a = 0.75 * M.ogon, le = 0.10, z = -0.1 }, { k0 = kl:Lerp(BIEL, 0.35), w = 0.42, a = 0.8 * M.ogon, le = 0.25 } })
	if M.lampa > 0 then
		s.latarnia = czesc(dom, KULA, BIEL)
		s.lampa = Instance.new("PointLight")
		s.lampa.Range, s.lampa.Brightness, s.lampa.Shadows, s.lampa.Color, s.lampa.Parent = 16, 0, false, kl, s.latarnia
	end
	s.syl = {}
	for _, id in s.losowe do
		if s.po then return end
		s.syl[id] = Zwierzaki.sama(id)
	end
	if s.po then return end -- usunięte w trakcie budowy: nic nie może zostać w Lighting ani w Workspace
	if M.noc > 0 then
		s.cc = Instance.new("ColorCorrectionEffect")
		s.cc.Name, s.cc.Enabled, s.cc.Parent = "SwiatloOtwierania", false, Lighting
	end
	dom.Parent = workspace
	s.gotowe = true
end

function O.graj(a)
	local w = a.wynik
	local s = setmetatable({ t = 0, wynik = w, napis = a.napis or function() end, dom = Instance.new("Folder"), z = (os.clock() * 7.13) % 50, nrKroku = 0, czeka = 0, brak = 0, zegar = 0 }, O)
	s.dom.Name = "Otwieranie"
	s.strefa = Katalog.wg.PETY[w.id].strefa
	s.klasa = clamp(Wzory.klasa(w.id, w.wariant, w.rozmiar), 1, 5)
	s.rO = (WIELKOSC[w.rozmiar] or WIELKOSC.normal) * (0.96 + 0.04 * s.klasa)
	local kl = ORB[s.klasa]
	s.jasny = kl:Lerp(BIEL, 0.45)
	s.swiatlo = if s.klasa == 5 then RGB(255, 222, 84) else kl -- słup i promienie: pomarańcz na tle błękitnego nieba robi się różowy
	s.neon, s.neonJ = S.E(kl), S.E(s.jasny)
	s.wSzparze = { NIC, NIC:Lerp(kl, 0.35), kl } -- światło w szczelinie przy kolejnych szarpnięciach
	s.zary = { S.E(NIC), S.E(s.wSzparze[2]), s.neon }
	s.pylK = PYL[s.strefa] or PYL.trawa
	s.powrot = a.powrot
	s.losowe = {} -- legenda miga wśród sylwetek tylko przy złotym orbie: przy innym na pewno jej nie ma
	for _, p in Katalog.PETY do
		if p.strefa == s.strefa and (p.id == w.id or s.klasa == 5 or p.rzadkosc ~= "legendary") then table.insert(s.losowe, p.id) end
	end
	osCzasu(s, w)
	local kam = a.kamera
	kam = if typeof(kam) == "Instance" then kam.CFrame elseif typeof(kam) == "CFrame" then kam else workspace.CurrentCamera.CFrame
	ulozenie(s, a, kam)
	s.pilka = a.pilka
	task.spawn(function()
		zbuduj(s)
		if s.po then s:usun() end
	end)
	task.spawn(function() -- właściwy zwierzak buduje się, gdy kapsuła się trzęsie
		local z = Zwierzaki.nowy(w.id, w.wariant, 1)
		if s.po or s.bezPeta then return z:usun() end
		s.pet = z
	end)
	return s
end
function O:usun() -- można wołać wiele razy i w dowolnej chwili, także w trakcie budowy
	self.po = true
	if self.cc then self.cc:Destroy() end
	for _, z in self.syl or {} do z:usun() end
	if self.pet then self.pet:usun() end
	self.cc, self.pet = nil, nil
	if self.syl then table.clear(self.syl) end
	self.dom:Destroy()
end
function O:przyspiesz() -- reszta w ok. 1,5 s: krótko do wyniku, a sam wynik da się jeszcze przeczytać
	self.szybko = true
end

---------------------------------------------------------------- kapsuła
local function rozmiar(c, v)
	if c.roz ~= v then
		c.roz = v
		c.m.Size = c.b * v
	end
end
local function krycie(m, x) if m.Transparency ~= x then m.Transparency = x end end
function O:_kapsula(t)
	local s, st = self, self.kst
	local x = min(1, t / LAD)
	local k = mix(2 * Boisko.RP, SRED, gladko(0.10, LAD, t))
	-- lot: łuk i pełny obrót w przód (w kierunku lotu), lądowanie przodem do widza; potem jedno niskie odbicie
	local p0, p1 = s.B, s.C
	local lot = (p1 - p0) * PLASKO
	local os = if lot.Magnitude > 0.1 then Y:Cross(lot.Unit) else s.R
	local rot = CFrame.fromAxisAngle(os, -TAU * (1 - x) ^ 1.5) * s.pilka.Rotation:Lerp(s.przod, gladko(0.05, 0.75, x))
	local px = p0:Lerp(p1, x)
	local wys = mix(p0.Y - s.y, 0.5 * SRED, x) + 4 * x * (1 - x) * 2.6
	local e = t - LAD
	if e > 0 then
		local q = e / 0.20
		wys = 0.5 * k + (if q < 1 then 4 * q * (1 - q) * 0.34 else 0)
	end
	local zgn = if e > 0 then 0.24 * exp(-16 * e) + (if e > 0.20 then 0.12 * exp(-9 * (e - 0.20)) * cos((e - 0.20) * 24) else 0) else -0.10 * sin(pi * x)
	-- szarpnięcia: środek kuli jedzie o kąt × promień, więc punkt styku nie ślizga się po ziemi
	local kat, szp, moc, nr = kiwa(t)
	kat *= s.st -- od teraz + w prawo ekranu
	local M = CFrame.fromAxisAngle(s.F, -kat) * KAT(0, 0.18 * kat, 0)
	-- skobel puszcza: przysiad, potem wieko odskakuje z przestrzeleniem
	local od = t - OTW
	zgn += 0.16 * gladko(ZAM - 0.12, OTW - 0.01, t) * (1 - gladko(OTW - 0.01, OTW + 0.05, t))
	if od > 0 then zgn -= 0.17 * exp(-7 * od) * cos(od * 18) end
	-- koniec: nadyma się i znika w obłoczku, żeby zwierzak miał miejsce
	local zn = t - s.ZNIK
	local skz = if zn <= 0 then 1 else max(0, (1 + 0.11 * clamp(zn / 0.10, 0, 1)) * (1 - gladko(0.08, 0.26, zn)))
	k *= skz
	if zn > 0 then wys = 0.5 * k end
	local sy = V3(1 + zgn * 0.5, 1 - zgn, 1 + zgn * 0.5)
	local srodek = V3(px.X, s.y + wys - 0.5 * k * zgn, px.Z) + s.R * (kat * 0.5 * k)
	local G = CF(srodek) * M * rot
	local jest = skz > 0.02
	local function daj(n, cf, sk)
		local c = s.kaps[n]
		krycie(c.m, if jest and sk > 0.01 then 0 else 1)
		if not jest or sk <= 0.01 then return end
		c.m.CFrame = cf
		rozmiar(c, sy * (k * sk))
	end
	local function staw(a, b) return CF((st[b] - st[a]) * sy * k) end
	-- złote krawędzie zjeżdżają z biegunów i zatrzaskują się na równiku
	local u = clamp((t - 0.12) / (ZAT - 0.12), 0, 1)
	local kr = (1 + 0.42 * (1 - u) ^ 2) * gladko(0, 0.18, u)
	local zj = 0.42 * (1 - u) ^ 1.6 * k
	local wieko = szp + (if od > 0 then 1.95 * (1 - exp(-6.5 * od) * cos(od * 12)) else 0)
	local Z = G * staw("Dol", "Gora") * KAT(wieko, 0, 0)
	daj("Dol", G, 1)
	daj("KrawD", G * CF(0, -zj, 0), kr)
	daj("Gora", Z, 1)
	local ZK = Z * staw("Gora", "KrawG")
	daj("KrawG", ZK * CF(0, zj, 0), kr)
	-- uszy wyskakują przy zatrzasku i potem spóźniają się za ruchem
	local uu = clamp((t - ZAT + 0.03) / 0.22, 0, 1)
	local ee = max(0, e)
	daj("Uszy", ZK * KAT(0.10 * exp(-8 * ee) * sin(ee * 26), 0, -0.10 * kat), if uu <= 0 then 0 else mix(0.62, 1, sprezyscie(uu)))
	-- skobel opada na dolną krawędź, przy szarpnięciach podzwania, na końcu odskakuje do góry
	local v = clamp((t - ZAT) / 0.16, 0, 1)
	local za, ez = t - ZAM, max(0, t - ZAT - 0.16)
	local skb = max(0, 1.9 * (1 - wyjscie(v, 2)) - 0.10 * exp(-9 * ez) * sin(ez * 34)) + 0.35 * abs(kat) + (if za > 0 then 2.5 * (1 - exp(-13 * za) * cos(za * 16)) else 0)
	daj("Skobel", Z * staw("Gora", "Skobel") * KAT(skb, 0, 0), if v <= 0 then 0 else sprezyscie(min(1, v * 1.6)))
	-- światło w środku: w szparze pod wiekiem, po otwarciu na dnie miski
	local b = max(1, nr)
	local sw = if od > 0 then (0.35 + 0.13 * s.klasa) * (1 - 0.6 * gladko(0.4, 1.3, od)) * skz else moc
	krycie(s.zar, if sw > 0.02 and jest then 1 - min(0.95, sw) else 1)
	if s.zar.Color ~= s.zary[b] then s.zar.Color = s.zary[b] end
	local gr = if od > 0 then 0.03 * k else (0.05 + 0.5 * sin(szp)) * k
	s.zar.Size = V3(gr, 0.80 * k, 0.80 * k)
	s.zar.CFrame = (if od > 0 then G * CF(0, -0.055 * k * sy.Y, 0) else G * CF(0, 0.5 * gr - 0.02 * k, 0) * KAT(0.5 * szp, 0, 0)) * KAT(0, 0, pi / 2)
	return G, k, kat, moc, s.wSzparze[b], nr, skz
end

---------------------------------------------------------------- orb
function O:_orb(t) -- wypływa z miski, wisi nad kapsułą, potem łukiem siada na ziemi
	local s, r = self, self.rO
	local a = s.C + Y * (0.42 * SRED)
	local h = s.C + s.F * 0.35 + Y * (0.62 * SRED + 0.9 + r)
	local b = s.Q + Y * (s.wysL * BANKA)
	local w = wyjscie(clamp((t - ORBT) / (0.34 + 0.02 * s.klasa), 0, 1), 3)
	local p = a:Lerp(h, w) + Y * (0.10 * sin((t - ORBT) * 7) * w)
	local x = clamp((t - s.WYL) / (s.SPAD - s.WYL), 0, 1)
	if x > 0 then p = p:Lerp(b, x * x * (1.6 - 0.6 * x)) + Y * (6 * x * (1 - x) * (1 - 0.3 * x)) end
	return p
end
function O:_odlot(t) -- mały orb z miejsca zwierzaka do zagrody: w górę, potem coraz szybciej w +Z boiska
	local s = self
	local x = clamp((t - s.KY - 0.16) / (s.KON - s.KY - 0.18), 0, 1)
	local a = s.Q2 + Y * (0.5 * s.wysK)
	local z = Boisko.CF:VectorToWorldSpace(Vector3.zAxis)
	return a + Y * (3.2 * wyjscie(x, 2) + 9 * x ^ 2.2) + z * (3 * x + 44 * x ^ 2.6), x
end
local function skala(s, t) -- wielkość zwierzaka po odsłonięciu
	local k = 1
	for _, w in s.wzrost do
		if t > w.t then k = mix(k, w.k, sprezyscie(min(1, (t - w.t) / 0.24))) end
	end
	return k
end

---------------------------------------------------------------- jedna chwila
function O:_rysuj(t)
	local s = self
	local zg = s.zegar -- ruchy w tle idą dalej, nawet gdy scena czeka na model
	local kam = s:kamera()
	L.kamera(kam.Position)
	local bok, gora, patrz = kam.RightVector, kam.UpVector, kam.LookVector
	local G, kk, kat, mocS, kolS, nrS, skz = s:_kapsula(t)
	local M, kl = MOC[s.klasa], ORB[s.klasa]
	local ODS, KY, SPAD = s.ODS, s.KY, s.SPAD
	local od, eo = t - OTW, t - ODS
	local dW = Zwierzaki.dane(s.wynik.id)

	-- który krok losowania trwa
	local nr = 0
	for i, k in s.kroki do if t >= k.t then nr = i end end
	local krok = s.kroki[nr]
	local ek = if krok then t - krok.t else 9
	local kP = if eo > 0 then skala(s, t) else 1
	local Qt = s.Q:Lerp(s.Q2, if s.kk ~= 1 then clamp((kP - 1) / (s.kk - 1), 0, 1) else 0)
	local napiecie = gladko(s.LK + 0.08, ODS - 0.06, t)

	-- przygaszenie świata od klasy: przy szarym orbie nic się nie dzieje
	if s.cc then
		local c = M.noc * gladko(WST[3][1], OTW + 0.1, t) * (1 - gladko(KY - 0.1, s.KON - 0.15, t))
		s.cc.Enabled = c > 0.01
		s.cc.Brightness, s.cc.Contrast, s.cc.Saturation = -0.07 * c, 0.05 * c, 0.08 * c
		s.cc.TintColor = BIEL:Lerp(RGB(222, 216, 250), c)
	end

	-- pasek światła w szczelinie, przechyla się razem z kapsułą
	local a = if od < 0 then mocS else 0
	if nrS == 3 and od < 0 then a = max(a, 0.30 * gladko(WST[3][1], WST[3][1] + 0.2, t)) end -- po trzecim szarpnięciu zostaje cienka linia
	if a > 0.02 then
		local c = G.Position + s.F * (0.50 * kk) + Y * (0.02 * kk)
		local d = CFrame.fromAxisAngle(s.F, -kat) * s.R
		for i, x in s.szpara do
			barwa(x, kolS)
			x:pokaz(c, c + d * ((if i == 1 then 0.85 else -0.85) * kk), 0.22 + 0.55 * a, 0.12 + 0.30 * a, 0.9 * a, 0)
		end
	else
		for _, x in s.szpara do x:schowaj() end
	end

	-- orb: kula z łapką. Najpierw leci, potem jest bańką dookoła sylwetek, na końcu mały odlatuje do zagrody
	local op, ore, okr, wid, leci = nil, 0, 0, 1, nil -- miejsce, promień, przezroczystość, widoczność dodatków, tor ogona
	local RB = s.wysL * BANKA
	if t >= ORBT and t < SPAD then
		op, leci = s:_orb(t), function(q) return s:_orb(q) end
		ore = s.rO * mix(0.30, 1, sprezyscie(clamp((t - ORBT) / 0.36, 0, 1))) * (1 + 0.035 * sin((t - ORBT) * 11))
	elseif t >= SPAD and eo < 0.12 then
		local q = clamp((t - SPAD) / 0.22, 0, 1)
		ore = mix(s.rO, RB, sprezyscie(q)) * (1 + 0.05 * exp(-10 * ek) - 0.07 * napiecie + (if eo > 0 then 0.09 + 1.6 * eo else 0))
		op = s.Q + Y * max(ore, RB) + s.R * (0.05 * napiecie * sin(zg * 68))
		okr, wid = mix(0, 0.66, gladko(0, 0.8, q)), 1 - gladko(0, 0.6, q)
		if eo > 0 then okr = mix(okr, 1, eo / 0.12) end
	elseif s.bezPeta and eo >= 0 and t < KY + 0.16 then -- model się nie zbudował: zamiast zwierzaka orb jego klasy
		op, ore = Qt + Y * (0.5 * s.wysK + 0.15 * sin(zg * 3)), s.rO * 1.3 * sprezyscie(clamp(eo / 0.25, 0, 1))
	elseif t >= KY + 0.16 and t < s.KON then
		local x
		op, x = s:_odlot(t)
		leci = function(q) return (s:_odlot(q)) end
		ore = (0.30 + 0.22 * s.rO) * sprezyscie(clamp((t - KY - 0.16) / 0.14, 0, 1)) * (1 - gladko(0.86, 1, x))
	end
	for n, c in s.kula do
		local kr = if op and ore > 0.02 then (if n == "Lapka" then 1 - (1 - okr) * wid elseif n == "Blik" then 1 - (1 - okr) * (0.45 + 0.55 * wid) else okr) else 1
		krycie(c.m, kr)
		if kr < 1 then
			rozmiar(c, 2 * ore)
			c.m.CFrame = CFrame.lookAt(op, kam.Position) * KAT(0, 0, 0.12 * sin(zg * 2.3)) -- przodem do kamery, lekko się kołysze
		end
	end
	if leci and ore > 0.02 then
		local dl = 0.10 + 0.03 * s.klasa
		local t0 = if t < SPAD then ORBT else KY + 0.16
		s.ogon:pokaz(function(u) return leci(max(t0, t - dl * u)) end, function(u) return (1 - u) * 1.7 * ore + 0.03, (1 - u) ^ 1.2 end)
	else
		s.ogon:schowaj()
	end
	-- poświata za orbem, bańką i zwierzakiem
	if s.luna then
		local p, r, m = op, ore * 2.1, 0.9
		if t >= SPAD and eo < 0 then
			r, m = RB * 1.75 * (1 + 0.10 * exp(-9 * ek)), 0.75 + 0.35 * napiecie
		elseif eo >= 0 and t < KY + 0.16 then
			p = nil
		end
		if p and ore > 0.02 then s.luna:dysk(p + patrz * 0.3, bok, r, min(0.95, M.luna * m)) else s.luna:schowaj() end
		if eo > 0 and t < KY + 0.3 then
			local h = dW.wys * kP
			s.luna2:dysk(Qt + Y * (0.52 * h) + patrz * 1.2, bok, (0.95 + 0.07 * s.klasa) * h * wyjscie(min(1, eo / 0.25), 3), min(0.9, M.luna * (0.55 + 0.45 * exp(-1.5 * eo)) * (1 - gladko(KY, KY + 0.3, t))))
		else
			s.luna2:schowaj()
		end
	end

	-- słup światła: przy otwarciu z miski, przy odsłonięciu pod zwierzakiem
	for i, x in s.slup do
		local q, p, w, h = od, s.C + Y * (0.5 * SRED), 1.0, 7
		if eo > -0.02 then q, p, w, h = eo + 0.02, Qt, 0.8 + 0.33 * dW.wys * kP, 6 + 1.5 * s.wysK end
		local ak = if q > 0 then gladko(0, 0.08, q) * (1 - gladko(0.22 + 0.10 * i, 0.70 + 0.15 * i, q)) * M.slup else 0
		if ak > 0.01 then
			x:pokaz(p, p + Y * (h * wyjscie(clamp(q / 0.30, 0, 1), 3) + 0.1), (if i == 1 then 1.7 else 0.7) * w, (if i == 1 then 3.0 else 1.2) * w, ak * (if i == 1 then 0.8 else 0.85), 0)
		else
			x:schowaj()
		end
	end

	-- krąg pod bańką i zwierzakiem, w barwie klasy
	local widK = gladko(SPAD, SPAD + 0.15, t) * (1 - gladko(KY - 0.05, KY + 0.22, t))
	local puls = if eo < 0 then exp(-9 * ek) else 0
	for i = 1, 2 do
		local c = s.kregi[i]
		local r = (if i == 1 then 1.0 else 1.24) * max(RB * 1.12, dW.r * kP * 1.45) * (1 + 0.07 * puls + 0.02 * sin(zg * 4 + i)) * sprezyscie(clamp((t - SPAD) / 0.3, 0, 1))
		local kr = widK * (if i == 1 then (if s.klasa == 1 then 0.70 else 0.95) else (if s.klasa >= 3 then 0.5 else 0))
		krycie(c.m, 1 - kr)
		if kr > 0.01 then
			local kol = if i == 1 then s.neon:Lerp(s.neonJ, 0.15 + 0.6 * puls) else s.neon
			if c.kol ~= kol then
				c.kol, c.m.Color = kol, kol
			end
			c.m.Size = V3(c.b.X * r, c.b.Y, c.b.Z * r)
			c.m.CFrame = CF(Qt.X, s.y + 0.07 + 0.02 * i, Qt.Z)
		end
	end
	-- fale: zatrzask, otwarcie, lądowanie orbu, odsłonięcie, wzrost. Szary orb ma tylko cichy krąg przy zatrzasku
	local fale = {}
	local function fala(t0, r, dl, kol, p) if t >= t0 and t < t0 + dl then table.insert(fale, { (t - t0) / dl, r, kol, p or Qt }) end end
	fala(ZAT, 1.5, 0.32, ZATRZASK, G.Position)
	if M.fale > 0 then
		fala(OTW, 2.6 + 0.6 * s.klasa, 0.50, s.neon, s.C)
		fala(SPAD, 2.4 + 0.4 * s.klasa, 0.45, s.neon)
		fala(ODS, 4.0 + 0.9 * s.klasa, 0.60, s.neon)
		if M.fale > 1 then fala(ODS + 0.12, 5.5 + 1.2 * s.klasa, 0.75, s.neonJ) end
		for _, w in s.wzrost do if w.k > 1 then fala(w.t, 2.0 + 2.2 * w.k, 0.42, s.neon) end end
	end
	for i = 3, #s.kregi do
		local c, f = s.kregi[i], fale[#fale - (i - 3)]
		if f then
			local r = 0.6 + f[2] * wyjscie(f[1], 3)
			c.m.Transparency = 1 - 0.95 * (1 - f[1]) ^ 1.4
			if c.kol ~= f[3] then
				c.kol, c.m.Color = f[3], f[3]
			end
			c.m.Size = V3(c.b.X * r, c.b.Y, c.b.Z * r)
			c.m.CFrame = CF(f[4].X, s.y + 0.14 + 0.02 * i, f[4].Z)
		else
			krycie(c.m, 1)
		end
	end

	-- cienie: pod kapsułą i pod orbem albo zwierzakiem
	local function cien(i, p, r, h)
		local c = s.cienie[i]
		local w = if p then clamp(1 - h / 9, 0, 1) else 0
		local jest = w > 0.02 and r > 0.05
		krycie(c, if jest then 1 - 0.38 * w else 1)
		if jest then
			c.Size = V3(0.04, 2 * r, 2 * r)
			c.CFrame = CF(p.X, s.y + 0.03 + 0.005 * i, p.Z) * KAT(0, 0, pi / 2)
		end
	end
	local gp = G.Position
	cien(1, if skz > 0.05 then gp else nil, 0.46 * kk, max(0, gp.Y - s.y - 0.5 * kk))
	if eo > 0 and t < KY + 0.25 then
		cien(2, Qt, dW.r * kP * 1.05 * (1 - gladko(KY, KY + 0.25, t)), 0)
	else
		cien(2, op, min(ore, 1.4) * 0.8, if op then max(0, op.Y - s.y - ore) else 0)
	end

	-- pył: lądowanie, szarpnięcia (po stronie, na którą się toczy), zniknięcie kapsuły, odsłonięcie, zniknięcie zwierzaka
	local grupa = {}
	local function pyl(t0, p, daleko, duzy, dl, strona) if t > t0 and t < t0 + dl then table.insert(grupa, { t0, p, daleko, duzy, dl, strona }) end end
	pyl(LAD, s.C, 1.3, 0.26, 0.34)
	for i, w in WST do pyl(w[1] + 0.08, s.C + s.R * (s.st * STRONA[i] * (0.5 + 0.3 * i)), 0.55 + 0.22 * i, 0.13 + 0.05 * i, 0.34, s.st * STRONA[i]) end
	pyl(ODS, s.Q, 1.3, 0.22, 0.42)
	pyl(s.ZNIK + 0.10, s.C + Y * 0.6, 1.5, 0.36, 0.46)
	pyl(KY + 0.10, Qt, 0.8 + 0.5 * s.rk, 0.16 + 0.05 * s.rk, 0.42)
	for i, p in s.pyl do
		local z = grupa[(i - 1) // NA_PYL + 1]
		if not z then
			krycie(p, 1)
			continue
		end
		local q = clamp((t - z[1]) / z[5], 0, 1)
		local j = (i - 1) % NA_PYL
		local f = TAU * (j / NA_PYL + 0.1 * los(j, z[1]))
		local d = if z[6] then s.R * (z[6] * (0.6 + 0.8 * los(j, 2))) + s.F * (j / (NA_PYL - 1) * 2 - 1) * 0.9 else V3(cos(f), 0, sin(f))
		local r = z[4] * (0.6 + 0.7 * los(j, 5 + z[1])) * max(0, sin(pi * min(1, q * 0.85 + 0.15))) ^ 0.7
		p.Transparency = 0.30 + 0.70 * q ^ 1.5
		p.Size = V3(1, 1, 1) * max(0.05, 2 * r)
		p.CFrame = CF(z[2] + d * (z[3] * (0.45 + 0.55 * wyjscie(q, 3))) + Y * (r * 0.7 + 0.5 * q * (0.4 + los(j, 7))))
	end

	-- sylwetki w bańce
	local jaki = if t >= SPAD and eo < 0 then (krok or s.kroki[1]).id else nil
	if jaki then
		local z = s.syl[jaki]
		local wej = sprezyscie(clamp((t - SPAD - 0.04) / 0.22, 0, 1))
		local pod = if krok then exp(-11 * ek) else 0
		z:rozmiar(max(0.05, 0.96 * wej * (1 + 0.14 * pod * (if nr == #s.kroki then 1.6 else 1) - 0.12 * napiecie)))
		local dr = napiecie * 0.05
		z:ustaw(CF(s.Q + s.R * (dr * sin(zg * 71)) + Y * (0.12 + 0.22 * pod)) * s.przod * KAT(0, -0.30 * s.st + 0.5 * pod * (if nr % 2 == 0 then 1 else -1), dr * 0.8 * sin(zg * 63)), { t = zg, oko = kam.Position })
	end
	if s.bylS ~= jaki then
		if s.bylS then s.syl[s.bylS]:pokaz(false) end
		if jaki then s.syl[jaki]:pokaz(true, s.dom) end
		s.bylS = jaki
	end

	-- właściwy zwierzak
	if s.pet then
		local widP = eo >= 0 and t < KY + 0.24
		if widP then
			local kon = (t - KY) / 0.24 -- na końcu wybija się w górę, wiruje i maleje do zera
			local wy = if kon > 0 then (1 + 0.12 * sin(pi * min(1, kon * 2))) * (1 - gladko(0.25, 1, kon)) else 1
			s.pet:rozmiar(max(0.02, kP * (0.55 + 0.45 * sprezyscie(clamp(eo / 0.24, 0, 1))) * wy))
			-- radosny skok z obrotem, przy każdym wzroście przysiad i kolejny podskok
			local sk, kr = 0, 0
			local x = eo / 0.56
			if x < 1 then sk, kr = 4 * x * (1 - x) * (0.8 + 0.22 * s.klasa), (if s.klasa > 1 then TAU * gladko(0, 1, x) else 0) end
			local zgn = if eo > 0.54 then exp(-9 * abs(eo - 0.60)) else 0
			for _, w in s.wzrost do
				local q = (t - w.t) / 0.26
				if q > 0 and q < 1 then sk += 4 * q * (1 - q) * 0.45 * w.k end
				if q > 1 and q < 2 then zgn = max(zgn, sin(pi * (q - 1))) end
			end
			if kon > 0 then sk, kr = sk + 0.5 * s.wysK * wyjscie(min(1, kon), 2), kr + TAU * kon * kon end
			s.pet:ustaw(CF(Qt) * s.przod * KAT(0, -0.30 * s.st + kr, 0), { t = zg, skok = sk, zgniot = zgn, radosc = max(0, 1 - max(0, eo - 0.7) * 0.6), patrz = 0.12 * s.st })
		end
		if s.bylP ~= widP then
			s.bylP = widP
			s.pet:pokaz(widP, s.dom)
		end
	end

	-- błysk (nie dla szarych) i promienie za zwierzakiem (fiolet i złoto)
	local srP = Qt + Y * (0.52 * dW.wys * kP)
	if s.blysk then
		local bl, br, bp = 0, 1, srP
		local function blysk(t0, dl, sila, r0, r1, p)
			local q = (t - t0) / dl
			if q > 0 and q < 1 then bl, br, bp = sila * (1 - q) ^ 1.5, r0 + r1 * wyjscie(q, 3), p end
		end
		blysk(OTW, 0.26, 0.8, 1.4, 2.0, s.C + Y * (0.6 * SRED))
		blysk(SPAD, 0.22, 0.7, 1.2, 1.4, s.Q + Y * RB)
		blysk(ODS - 0.03, 0.34, 1, 2.0, 1.2 + 0.4 * s.klasa, srP)
		blysk(KY + 0.10, 0.26, 0.8, 0.7, 0.5 * s.wysK, s.Q2 + Y * (0.6 * s.wysK))
		if bl > 0.01 then s.blysk:dysk(bp, bok, br, bl * M.blysk) else s.blysk:schowaj() end
	end
	local prA, prD, prS = 0, 1, srP -- krycie, długość, środek
	if eo > 0 then
		prA, prD = gladko(0, 0.12, eo) * widK * (0.62 + 0.30 * exp(-1.2 * eo)), (2.6 + 0.5 * s.klasa) * max(1, kP * 0.8) * wyjscie(min(1, eo / 0.4), 3)
	elseif t > ORBT and op then -- za orbem, a potem dopiero w napięciu tuż przed odsłonięciem
		local w = if t < SPAD then gladko(ORBT, ORBT + 0.3, t) else max(0.75 * napiecie, 1 - gladko(SPAD, SPAD + 0.25, t))
		prA, prD, prS = 0.70 * w, ore * 1.2 + 0.3 * s.klasa, op
	end
	for i, x in s.prom do
		if prA < 0.01 then
			x:schowaj()
		else
			local f = i / M.prom * TAU + zg * 0.5 + 0.15 * sin(zg * 0.9 + i)
			local d = bok * cos(f) + gora * sin(f)
			local dl = prD * (1 + 0.28 * los(i, 5))
			local sr = prS + patrz * 1.6
			x:pokaz(sr + d * 0.4, sr + d * dl, 0.25, 0.42 * dl, prA, 0)
		end
	end

	-- iskry: z miski przy otwarciu, do środka przed odsłonięciem, rozprysk przy odsłonięciu, na końcu tyle zostaje ze zwierzaka
	local akc = AKCENT[s.wynik.wariant]
	for i, x in s.isk do
		local a1, a2, a3 = los(i, 1), los(i, 2), los(i, 3)
		local f = TAU * (i / #s.isk + 0.05 * a1)
		local ma = i <= M.isk
		local kol = if akc and i % 2 == 0 and eo > 0 then akc[i // 2 % #akc + 1] else (if i % 3 == 0 then s.jasny else kl)
		if ma and od > 0 and od < 0.8 then
			local v = V3(cos(f) * (1.2 + 2.2 * a2), 6.0 + 4.5 * a3, sin(f) * (1.2 + 2.2 * a2))
			local q = od - 0.10 * a1
			local function m(q2) return s.C + Y * (0.5 * SRED) + v * q2 - Y * (9 * q2 * q2) end
			barwa(x, kol)
			x:pokaz(m(q), m(max(0, q - 0.045)), 0.22, 0.05, if q > 0 then max(0, sin(pi * clamp(q / 0.70, 0, 1))) ^ 0.7 else 0, 0)
		elseif ma and eo < 0 and t > s.LK then
			local cz = ODS - 0.08 - s.LK
			local q = ((t - s.LK) / cz * 1.6 + a1) % 1
			local wid2 = sin(pi * q) * gladko(s.LK, s.LK + 0.15, t) * (1 - gladko(ODS - 0.14, ODS - 0.05, t))
			local d = V3(cos(f + q * 1.6), 0.10 + 0.6 * a2, sin(f + q * 1.6))
			local r = RB * 0.9 + (2.0 + 0.8 * a3) * (1 - q) ^ 1.4
			local c = s.Q + Y * RB
			barwa(x, kol)
			x:pokaz(c + d * r, c + d * (r + 0.45 * (1.2 - q)), 0.18, 0.32, wid2 * 0.9, 0)
		elseif ma and eo > 0 and eo < 1.0 and t < KY + 0.05 then
			local d = V3(cos(f), 0.25 + 1.1 * a2, sin(f)).Unit
			local v = (3.6 + 0.8 * s.klasa) * (0.6 + 0.6 * a3)
			local function m(q) return srP + d * (0.8 + v * (1 - exp(-3.2 * q)) / 2.0) - Y * (2.2 * q * q) end
			barwa(x, kol)
			x:pokaz(m(eo), m(max(0, eo - 0.05)), 0.26, 0.05, (1 - clamp(eo / (0.6 + 0.4 * a1), 0, 1)) ^ 1.2, 0)
		elseif i <= ZNIKA and t > KY + 0.06 and t < s.KON then
			-- spirala dookoła znikającego zwierzaka, potem wszystkie doganiają mały orb
			local dl = s.KON - KY - 0.10
			local function m(tt)
				local q = clamp((tt - KY - 0.06) / dl, 0, 1)
				local g = f + 5 * q
				local c = s.Q2 + Y * ((0.15 + 0.6 * a2) * s.wysK + 1.2 * q)
				local w = c + V3(cos(g), 0, sin(g)) * ((0.5 + 0.5 * a3) * (s.rk + 0.4) * (1 - 0.6 * q))
				return w:Lerp((s:_odlot(tt - 0.03 - 0.10 * a1)), gladko(0.22 + 0.25 * a1, 0.85, q))
			end
			local q = clamp((t - KY - 0.06) / dl, 0, 1)
			barwa(x, kol)
			x:pokaz(m(t), m(t - 0.05), 0.24 + 0.05 * s.rk, 0.05, max(0, sin(pi * q ^ 0.6)) ^ 0.7, 0)
		else
			x:schowaj()
		end
	end
	-- cukrowe konfetti od niebieskich wzwyż: kulki odbijają się od trawy
	for i, p in s.konf do
		local q = eo - 0.04 * los(i, 9)
		local zycie = min(1.5 + 0.4 * los(i, 8), s.KON - ODS - 0.06)
		if q <= 0 or q > zycie then
			krycie(p, 1)
		else
			local f = 0.7 + (TAU - 1.4) * ((i - 0.5) / #s.konf + 0.05 * (los(i, 4) - 0.5)) -- nie leci prosto do widza, bo zasłoniłoby zwierzaka
			local d = s.F * cos(f) + s.R * sin(f)
			local v, vy = 2.0 + 3.4 * los(i, 5), 8 + 5 * los(i, 6)
			local g, h, tt, y0 = 24, 0, q, 0.5
			local t1 = (vy + sqrt(vy * vy + 2 * g * y0)) / g -- pierwszy lot, potem dwa niższe odbicia
			if tt < t1 then
				h = y0 + vy * tt - g / 2 * tt * tt
			else
				tt -= t1
				local vb = (g * t1 - vy) * 0.42
				if tt > 2 * vb / g then
					tt -= 2 * vb / g
					vb *= 0.4
				end
				h = max(0, vb * tt - g / 2 * tt * tt)
			end
			local r = (0.10 + 0.09 * los(i, 7)) * min(1, q / 0.08) * (1 - gladko(zycie - 0.35, zycie, q))
			krycie(p, 0)
			p.Size = V3(1, 1, 1) * max(0.05, 2 * r)
			p.CFrame = CF(s.Q + d * (1.2 + v * (1 - exp(-1.1 * q))) + Y * (h + r))
		end
	end

	-- lampa idzie za światłem
	if s.lampa then
		local lm, lp = 0, s.C + Y * (0.6 * SRED)
		if t < SPAD then
			lm = if od > 0 then 0.7 + 0.8 * exp(-4 * od) else 0 -- wcześniej zostawia na trawie odblask, który niczego nie znaczy
			if op then lp = op + s.F * 0.8 end
		else
			lm, lp = widK * (if eo > 0 then 0.6 + 1.2 * exp(-4 * eo) else 0.5 + 0.3 * napiecie + 0.2 * puls), Qt + Y * 2.2 + s.F * 1.6
		end
		s.latarnia.CFrame = CF(lp)
		s.lampa.Brightness = lm * M.lampa
	end
end

---------------------------------------------------------------- kamera: łuk do kapsuły, przejście na bańkę, odjazd przy odsłonięciu dużego, na końcu powrót do gracza
function O:kamera()
	local s, t = self, self.t
	local a = s.kam0
	local p1, c1 = kadr(s, 1, gladko(0.5, OTW, t))
	local p2, c2 = kadr(s, 2, gladko(s.SPAD, s.ODS, t))
	local p3, c3, f3 = kadr(s, 3, 0)
	local w2 = gladko(s.WYL - 0.10, s.SPAD + 0.22, t)
	local w3 = gladko(s.ODS - 0.02, s.ODS + (if s.kk > 1.2 then 0.40 + 0.26 * #s.wzrost else 0.45), t)
	local p, c = p1:Lerp(p2, w2):Lerp(p3, w3), c1:Lerp(c2, w2):Lerp(c3, w3)
	c += Y * (0.9 * sin(pi * clamp((t - ORBT) / (s.SPAD - ORBT), 0, 1)) ^ 2) -- za orbem w powietrzu
	-- drgnięcie: lądowanie, każde szarpnięcie, otwarcie i odsłonięcie rzadkiego
	local d = 0
	local function uderz(t0, sila)
		local e = t - t0
		if e > 0 and e < 0.4 then d += sila * exp(-12 * e) * sin(e * 46) end
	end
	uderz(LAD, 0.05)
	for i, w in WST do uderz(w[1] + 0.05, 0.03 + 0.025 * i) end
	uderz(OTW, 0.04 + 0.015 * s.klasa)
	if s.klasa >= 3 then uderz(s.ODS, 0.02 * s.klasa) end
	p, c = p + Y * d, c + Y * (0.6 * d)
	local w1 = gladko(0, s.WJAZD, t)
	if w1 < 1 then -- dojazd po łuku dookoła kapsuły, żeby nie przejechać przez kotka
		local k, r, h = dojazd(s, a, w1, s.dr)
		p = s.C + V3(sin(k) * r, h + (p.Y - p1.Y), cos(k) * r)
		c = (a.Position + a.LookVector * (a.Position - s.C).Magnitude):Lerp(c, gladko(0, 0.85 * s.WJAZD, t))
	end
	local fov = mix(50, f3, w3) - (if t > s.ODS then (0.6 + 0.35 * s.klasa) * exp(-7 * (t - s.ODS)) else 0)
	local cf = CFrame.lookAt(p, c)
	local wr = if s.powrot then gladko(s.KY + 0.06, s.KON, t) else 0
	if wr > 0 then
		local q, f = s.powrot, nil
		if type(q) == "function" then q, f = q() end
		if q then cf, fov = cf:Lerp(q, wr), mix(fov, f or 50, wr) end
	end
	return cf, fov
end

local CZEKA_SCENA, CZEKA_PET = 5, 4 -- najdłuższe czekanie na siatki; potem gra idzie dalej bez nich
function O:ustaw(dt)
	local s = self
	if s.po then return true end
	if not s.gotowe then -- pierwsze użycie: siatki jeszcze się budują, scena czeka na pierwszej klatce
		s.czeka += dt
		if s.czeka > CZEKA_SCENA then
			s.napis("wynik", s.wynik)
			s.napis("koniec")
			s:usun()
			return true
		end
		return false
	end
	s.zegar += dt
	local tempo = 1
	if s.szybko then
		s.tS = s.tS or s.t
		tempo = if s.t < s.ODS then max(1, (s.ODS - s.tS) / 0.5) else max(1, (s.KON - max(s.ODS, s.tS)) / 0.95)
	end
	local t = s.t + dt * tempo
	if s.t < s.ODS and t >= s.ODS and not s.pet and not s.bezPeta then -- zwierzak jeszcze się buduje: bańka drży dalej
		s.brak += dt
		if s.brak > CZEKA_PET then s.bezPeta = true else t = s.ODS - 0.001 end
	end
	s.t = t
	-- napisy
	local nr = s.nrKroku
	while s.kroki[nr + 1] and t >= s.kroki[nr + 1].t do nr += 1 end
	if nr > s.nrKroku then
		s.nrKroku = nr
		local k = s.kroki[nr]
		if t < s.ODS then s.napis("tasma", { szansa = k.szansa, nazwa = "???", nr = nr, ile = #s.kroki, klasa = k.klasa }) end
	end
	if t >= s.ODS and not s.bylWynik then
		s.bylWynik = true
		s.napis("wynik", s.wynik)
	end
	if t >= s.KON then
		s.napis("koniec")
		s:usun()
		return true
	end
	s:_rysuj(t)
	return false
end
return O
