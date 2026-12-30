--!strict
-- UjeciaWidz: scenki z widzami, którzy sami podali swój nick Roblox w komentarzu (klient, tryb Play w miejscu filmowym).
--   python -B swiat/zapowiedz_film/nagraj.py 1 --modul UjeciaWidz …
-- Szablon awatara: wdroz.py --nick <nick>=widz1; napis nad głową bierze się z atrybutu „Nick” szablonu (w repo nicka nie ma).
-- 1 „pizza”: łapa w nos, obłok, kot w tym samym swetrze i czapce; pizza ze swetra wyskakuje prawdziwa, kot łapie ją
--   w łapę, a Crycket zjada ją jednym kłapnięciem. Muzyka 100 uderzeń na minutę: ważne chwile leżą na siatce 0,3 s.
local RS = game:GetService("ReplicatedStorage")
local F = RS:WaitForChild("FilmZapowiedz")
local Film = require(F:WaitForChild("Film")) :: any
local A = require(F:WaitForChild("Aktorzy")) :: any
local Plany = require(F:WaitForChild("Plany")) :: any
local UF = require(F:WaitForChild("Ujecia")) :: any
local Z = require(F:WaitForChild("Zmiana")) :: any
local UK = require(F:WaitForChild("UjeciaKot")) :: any
local H, K = UF.pomoc, UK.pomoc
local P = Plany.P

local U = {}
U.czasy = { 5.4 }

local sin, cos, rad, clamp = math.sin, math.cos, math.rad, math.clamp
local V, CF, ANG = Vector3.new, CFrame.new, CFrame.Angles
local g, przedz, wyj, back, imp = H.g, H.przedz, H.wyj, H.back, H.imp
local fk, m = H.fk, K.m

local zrob: { [number]: () -> any } = {}
local SWIATLO: { [number]: string } = { "seria_las" }
local GLEBIA: { [number]: { number } } = { { 8.5, 5, 0.45 } }

-- kawałek pizzy z brył: środek w (0,0,0), skórka u góry (+Y), czubek w dół (−Y), widać go z obu stron (±Z)
local function pizza(): (CFrame, number, number?) -> ()
	local sc = A.scena()
	local w, h, gr = 0.96, 1.12, 0.15
	local lista = {}
	local function dodaj(roz: Vector3, cf: CFrame, kolor: string, ksz: Enum.PartType?)
		local b = H.blok(sc, "Pizza", roz, Z.SCHOWEK, kolor, Enum.Material.SmoothPlastic, ksz)
		b.CastShadow = false
		table.insert(lista, { b = b, r = roz, cf = cf })
	end
	local function trojkat(sz: number, wy: number, gru: number, y: number, kolor: string)
		for _, s in { 1, -1 } do
			dodaj(V(gru, wy, sz / 2), CFrame.fromMatrix(V(s * sz / 4, y, 0), V(0, 0, -s), V(0, -1, 0), V(-s, 0, 0)), kolor,
				Enum.PartType.Wedge)
		end
	end
	trojkat(w + 0.12, h + 0.14, gr * 0.72, -0.03, "D9953F") -- ciasto (cieńsze, wystaje obrysem)
	trojkat(w, h, gr, 0, "FFCE4A") -- ser
	dodaj(V(w + 0.24, 0.25, gr + 0.13), CF(0, h / 2 + 0.05, 0), "C67A2E") -- skórka
	for _, q in { { -0.21, 0.27, 0.27 }, { 0.2, 0.18, 0.25 }, { -0.03, -0.14, 0.22 } } do
		dodaj(V(gr + 0.05, q[3], q[3]), CF(q[1], q[2], 0) * ANG(0, rad(90), 0), "D8402F", Enum.PartType.Cylinder)
	end
	return function(cf: CFrame, sk: number, plasko: number?)
		local p = plasko or 1
		for _, q in lista do
			-- grubość leży w osi Z kawałka: dla klinów i kółek to oś X bryły, dla skórki oś Z
			local gX = math.abs(q.cf.RightVector.Z) > 0.5
			q.b.Size = V(q.r.X * sk * (if gX then p else 1), q.r.Y * sk, q.r.Z * sk * (if gX then 1 else p))
			q.b.CFrame = cf * CF(q.cf.Position * sk) * q.cf.Rotation
		end
	end
end

-- okruszki przy ugryzieniu
local function okruszki(): (number, Vector3) -> ()
	local r = Random.new(5)
	local l = {}
	for i = 1, 9 do
		local b = H.blok(A.scena(), "Blysk", V(0.1, 0.1, 0.1), Z.SCHOWEK, ({ "FFCE4A", "C67A2E", "D8402F" })[i % 3 + 1], Enum.Material.SmoothPlastic)
		b.CastShadow = false
		l[i] = { b = b, v = V(r:NextNumber(-1.6, 1.8), r:NextNumber(1.2, 3.4), r:NextNumber(0.5, 1.9)), s = r:NextNumber(0.07, 0.13), k = r:NextNumber(-9, 9) }
	end
	return function(dt: number, poz: Vector3)
		for _, q in l do
			if dt <= 0 or dt > 0.75 then
				q.b.CFrame = Z.SCHOWEK
			else
				local s = q.s * (1 - g(przedz(dt, 0.5, 0.75)))
				q.b.Size = V(s, s, s)
				q.b.CFrame = CF(poz + q.v * dt + V(0, -5.5 * dt * dt, 0)) * ANG(q.k * dt, q.k * dt * 0.7, 0)
			end
		end
	end
end

-- ===== 1 · pizza ze swetra =====
U.p1 = { ofiara = V(1.12, 0, -0.5), kier = UK.p1.kier, kierA = V(-0.78, 0, 0.62), przod = V(-0.16, 0, 1), tb = 0.9, to = 0.98,
	drga = 1.72, wyskok = 2.1, lapie = 2.7, oblizuje = 2.86, zamach = 3.22, kes = 3.6, wraca = 3.76, pusto = 4.3, widz = 4.58, polyka = 4.5,
	znakPizzy = CF(0, -0.1, -0.575) * ANG(0, math.pi, 0), skSwetra = 0.6, skReki = 1.18, cofa = 0.98, -- obrót: kawałek przodem do widza przez cały lot
	reka = { RightUpperArm = { 40, 0, 75 }, RightLowerArm = { 40, 0, 0 }, RightHand = { 10, 0, 0 } },
	chwyt = V(0, -0.16, 0), przechyl = 206, -- kąt kawałka w kadrze: czubkiem w górę i ku Crycketowi
	kes_poza = { UpperTorso = { -13, 4, 0 }, Head = { 10, -8, 0 }, RightUpperArm = { -30, 0, 20 }, LeftUpperArm = { -34, 0, -20 },
		RightLowerArm = { 24, 0, 0 }, LeftLowerArm = { 24, 0, 0 }, Tail = { 26, 0, 0 } },
	zamach_poza = { LowerTorso = { 0, 0, 0, -0.1 }, UpperTorso = { 10, -8, 0 }, Head = { 4, 0, 0 }, RightUpperArm = { -18, 0, 16 },
		LeftUpperArm = { -18, 0, -16 } },
	kam = { { 0, V(-0.3, 2.8, 9.0), V(-0.3, 2.85, -0.3), 42 }, { 0.9, V(-0.3, 2.85, 8.7), V(-0.28, 2.95, -0.3), 42 },
		{ 1.8, V(-0.3, 2.8, 8.5), V(-0.27, 2.78, -0.4), 42 }, { 2.5, V(-0.62, 2.8, 9.3), V(-0.6, 2.78, -0.4), 42 }, { 3.4, V(-0.62, 2.8, 9.2), V(-0.6, 2.76, -0.4), 42 },
		{ 4.3, V(-0.34, 2.75, 8.2), V(-0.3, 2.7, -0.4), 42 }, { 5.4, V(-0.28, 2.7, 8.0), V(-0.24, 2.66, -0.4), 42 } } }
zrob[1] = function()
	local W = P.walka
	local q = U.p1
	local vp = H.grunt(W + q.ofiara)
	local kier, ka, pr = q.kier.Unit, q.kierA.Unit, q.przod.Unit
	local cr = H.kot(vp, vp + kier, "brak")
	local aw = Z.awatar("widz1", vp, vp + ka)
	aw:poza(K.pozaPochyl(1, q.tb))
	local miejsce, wys, nos = K.miejscePstryku(aw, cr, kier, vp.Y)
	miejsce = H.grunt(miejsce)
	local kb = Z.kot("widz1", vp, vp + pr)
	local oczyB, buziaB = H.oczyKota(kb), Z.buzia(kb)
	local oczyC, buziaC = H.oczyKota(cr), Z.buzia(cr)
	local obl = Z.oblok(vp + V(0, 0.4, 0) + ka * 0.3, 4.0, 1.05, 23, 26)
	local gw, gp = H.gwiazdka(0.75, "FFF6C8"), H.gwiazdka(0.95, "FFE08A")
	local piz, okr = pizza(), okruszki()
	local wzor = RS.FilmAktorzy:FindFirstChild("Awatar_widz1")
	local nick = tostring(wzor and wzor:GetAttribute("Nick") or "you")
	H.tabliczka(aw:czesc("Head"), nick, Color3.new(1, 1, 1), 1.55, 2.6)
	H.tabliczka(kb:czesc("Head"), nick, Color3.new(1, 1, 1), 1.75, 2.6)
	local tb, to = q.tb, q.to
	local tz = to + 0.15
	local praw = pr:Cross(V(0, 1, 0)).Unit -- prawa strona kota = lewa strona kadru, tam stoi Crycket

	local function pozaKota(t: number): (number, any)
		local h, pp = K.podskok(t, tz, 0.6)
		local patrzy = g(przedz(t, 1.5, 1.68)) * (1 - g(przedz(t, q.wyskok, q.wyskok + 0.14))) -- na swój sweter
		local lec = g(przedz(t, q.wyskok, q.wyskok + 0.16)) * (1 - g(przedz(t, q.lapie - 0.12, q.lapie + 0.06))) -- za lecącą pizzą
		local ma = g(przedz(t, q.lapie - 0.12, q.lapie + 0.06)) * (1 - g(przedz(t, q.widz, q.widz + 0.2)))
		local reka = g(przedz(t, q.wyskok + 0.18, q.lapie - 0.06))
		local wid = g(przedz(t, q.widz, q.widz + 0.2)) -- do widza, uszy w dół
		local opad = g(przedz(t, q.widz + 0.1, q.widz + 0.55))
		local rad1 = imp(t, q.lapie, 0.4)
		local wzdr = imp(t, q.kes, 0.24)
		return h + 0.16 * rad1, A.dodaj(H.zycieKota(t, 1 - wid), pp, m({}, q.reka, reka * (1 - 0.35 * opad)), {
			Head = { -14 * patrzy + 20 * lec + 3 * ma - 7 * wid + 6 * wzdr, -8 * lec - 46 * ma + 10 * wid, 7 * wid },
			UpperTorso = { 5 * wzdr - 5 * opad, -8 * ma, 0 },
			LeftUpperArm = { 26 * patrzy, 0, -26 * lec - 16 * ma * (1 - wid) },
			LeftEar = { 0, 0, -34 * wid }, RightEar = { 0, 0, 34 * wid },
			Tail = { -26 * wid, 0, 0 },
		})
	end
	-- kawałek w łapie: skórka w dłoni, czubek w górę i ku Crycketowi, płasko do kamery
	local function wLapie(): CFrame
		local d = fk(kb, "RightHand") * q.chwyt
		local bok = V(1, 0, 0)
		local rot = CFrame.fromMatrix(V(0, 0, 0), bok, V(0, 1, 0), V(0, 0, 1)) * ANG(0, 0, rad(q.przechyl))
		return CF(d + V(0, 0, 0.27)) * rot * CF(0.34, -0.58 * q.skReki, 0) -- łapa trzyma skórkę bliżej końca, żeby róg nie wchodził w policzek
	end
	-- miejsce ugryzienia: pyszczek Crycketa na środku kawałka
	kb:ustaw(vp, vp + pr, 0)
	kb:poza(select(2, pozaKota(q.kes)))
	local cel = wLapie() * V(0, -0.26, 0)
	cr.podpora = false
	cr:ustaw(miejsce, miejsce + kier, 0)
	cr:poza(q.kes_poza)
	local pysk = fk(cr, "Head") * V(0, -0.25, -0.84)
	cr.podpora = true
	local skok = V(cel.X - pysk.X, 0, cel.Z - pysk.Z)
	local dy = math.max(0, cel.Y - pysk.Y)
	U.opis = string.format("miejsce %s, dosuniecie %s, w gore %.2f (roznica %.2f)", tostring(miejsce - vp), tostring(skok), dy, cel.Y - pysk.Y)

	return {
		czas = U.czasy[1],
		gladko = true,
		kamera = (function()
			local k = {}
			for i, s in q.kam do
				k[i] = { t = s[1], poz = W + s[2], cel = W + s[3], fov = s[4] }
			end
			return k
		end)(),
		klatka = function(t: number)
			if t < tz then
				-- gracz macha do kota, potem się nad nim pochyla
				local u = g(przedz(t, 0.24, 0.74))
				local ma = 1 - g(przedz(t, 0.2, 0.46))
				aw:ustaw(vp, vp + ka)
				local pz = K.pozaPochyl(u, tb)
				pz.Head = { pz.Head[1] - 10 * ma + 16 * wyj(przedz(t, tb, tb + 0.08)), pz.Head[2] + 14 * ma, 0 }
				aw:poza(A.dodaj(pz, { RightUpperArm = { 150 * ma, 0, (18 + 14 * sin(t * 22)) * ma }, RightLowerArm = { 16 * ma, 0, 0 } }))
				Z.schowaj(kb)
				piz(Z.SCHOWEK, q.skSwetra)
			else
				Z.schowaj(aw)
				local h, pz = pozaKota(t)
				kb:ustaw(vp, vp + pr, h)
				kb:poza(pz)
				local szok = g(przedz(t, q.wyskok, q.wyskok + 0.1)) * (1 - g(przedz(t, q.lapie, q.lapie + 0.2)))
				local szok2 = g(przedz(t, q.kes, q.kes + 0.06))
				oczyB(H.mruganie(t, { 1.55, 3.05, 4.2, 4.9 }), 1 + 0.2 * szok + 0.24 * szok2)
				buziaB(0.7 * szok + 0.55 * g(przedz(t, q.kes, q.kes + 0.08)) * (1 - g(przedz(t, 4.0, 4.2)))
					+ 0.5 * g(przedz(t, q.widz + 0.2, q.widz + 0.28)) * (1 - 0.5 * g(przedz(t, q.widz + 0.5, q.widz + 0.62))))
				-- pizza: nadruk na swetrze → drga → wyskakuje łukiem → w łapie → w pyszczku
				local tors = fk(kb, "UpperTorso")
				if t < q.wyskok then
					local d = g(przedz(t, q.drga, q.wyskok))
					piz(tors * q.znakPizzy * ANG(0, 0, rad(7 * d * sin(t * 44))), q.skSwetra * (1 + 0.16 * d), 0.35 + 0.3 * d)
				elseif t < q.lapie then
					local u = przedz(t, q.wyskok, q.lapie)
					local a, b = tors * q.znakPizzy, wLapie()
					local poz = a.Position:Lerp(b.Position, u) + V(0, 1.15 * 4 * u * (1 - u), 0) + pr * (0.75 * sin(math.pi * u))
					local kat = rad((q.przechyl - 360) * u - 360 * u) -- w prawo, w stronę Crycketa
					piz(CF(poz) * (a.Rotation:Lerp(CF(0, 0, 0), g(u))) * ANG(0, 0, kat), q.skSwetra * 1.16 + (q.skReki - q.skSwetra * 1.16) * back(clamp(u * 1.4, 0, 1), 0.8),
						0.65 + 0.35 * g(clamp(u * 3, 0, 1)))
				elseif t < q.kes then
					piz(wLapie(), q.skReki * (1 + 0.1 * imp(t, q.lapie, 0.2)))
				elseif t < q.kes + 0.1 then
					local u = przedz(t, q.kes, q.kes + 0.1)
					local cf = wLapie()
					local wp = fk(cr, "Head") * V(0, -0.25, -0.5)
					piz(CF(cf.Position:Lerp(wp, g(u))) * cf.Rotation, q.skReki * (1 - 0.8 * u))
				else
					piz(Z.SCHOWEK, q.skReki)
				end
			end
			-- Crycket: łapa w nos, patrzy za pizzą, oblizuje się, zamach, kłapnięcie, żuje i przełyka
			local pc: any
			if t < q.zamach then
				pc = K.skokPstryk(cr, miejsce, kier, wys, t, tb, 0.12)
				if t > q.wyskok then -- odskakuje o pół kroku, robi miejsce na pizzę
					local u = przedz(t, q.wyskok + 0.1, q.wyskok + 0.4)
					local p = miejsce - kier * (q.cofa * g(u))
					cr:ustaw(p, p + kier, 0.32 * sin(math.pi * u))
				end
			else
				local nap = g(przedz(t, q.zamach, q.zamach + 0.22))
				local rzut = wyj(przedz(t, q.kes - 0.13, q.kes))
				local wr = g(przedz(t, q.wraca, q.wraca + 0.26))
				local jest = rzut * (1 - wr)
				local podsk = 0.22 * sin(math.pi * przedz(t, q.wraca, q.wraca + 0.26))
				local p = (miejsce - kier * (q.cofa * (1 - 0.55 * wr))):Lerp(miejsce + skok, jest) - kier * (0.12 * nap * (1 - rzut))
				cr:ustaw(p, p + kier, dy * jest + podsk)
				pc = m(m({}, q.zamach_poza, nap), q.kes_poza, rzut)
				pc = m(pc, {}, wr)
			end
			local na = 1 - g(przedz(t, 0.14, 0.4)) -- w pierwszej klatce patrzy na widza
			local kot2 = g(przedz(t, 1.45, 1.7)) * (1 - g(przedz(t, q.zamach + 0.1, q.zamach + 0.3)))
			local lec = g(przedz(t, q.wyskok + 0.04, q.wyskok + 0.22)) * (1 - g(przedz(t, q.lapie - 0.1, q.lapie + 0.1)))
			local zuje = g(przedz(t, q.wraca + 0.2, q.wraca + 0.34)) * (1 - g(przedz(t, q.polyka - 0.1, q.polyka)))
			local lyk = imp(t, q.polyka, 0.34)
			local dow = g(przedz(t, q.wraca + 0.22, q.wraca + 0.5)) -- zadowolony, ku widzowi
			cr:poza(A.dodaj(pc, H.zycieKota(t, 0.8 + 0.5 * dow), {
				Head = { -6 * kot2 * (1 - lec) + 20 * lec + 5 * zuje * sin(t * 21) + 16 * lyk, -44 * na - 10 * kot2 - 40 * dow, 3 * zuje * sin(t * 10.5) },
				UpperTorso = { 3 * lyk, -8 * na - 20 * dow, 0 },
			}))
			oczyC(math.max(H.mruganie(t, { 0.3, 1.75, 2.95 }), 0.72 * zuje, 0.5 * lyk), 1 + 0.24 * g(przedz(t, q.lapie - 0.1, q.lapie + 0.05)) * (1 - g(przedz(t, q.kes, q.kes + 0.1))))
			local paszcza = g(przedz(t, q.kes - 0.14, q.kes - 0.03)) * (1 - g(przedz(t, q.kes + 0.05, q.kes + 0.12)))
			local liz = g(przedz(t, q.oblizuje, q.oblizuje + 0.08)) * (1 - g(przedz(t, q.zamach - 0.04, q.zamach + 0.05)))
			local liz2 = g(przedz(t, q.polyka + 0.16, q.polyka + 0.24)) * (1 - g(przedz(t, 5.24, 5.34)))
			buziaC(math.max(paszcza, 0.22 * zuje * math.max(0, sin(t * 21))), math.max(liz, liz2),
				if liz > 0 then -1 + 2 * g(przedz(t, q.oblizuje, q.zamach)) else -1 + 2 * g(przedz(t, q.polyka + 0.16, 5.3)))
			gw((t - tb) / 0.32, nos)
			gp((t - q.wyskok) / 0.34, vp + V(0, 1.5, 0) + pr * 0.95)
			okr(t - q.kes - 0.02, cel)
			obl(t - to)
		end,
		wstrzasy = { { tb, 0.05, 0.12 }, { to + 0.02, 0.09, 0.25 }, { q.kes, 0.07, 0.16 } },
	}
end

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
