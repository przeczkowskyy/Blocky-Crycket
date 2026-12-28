--!strict
-- UjeciaKot2: scenki filmu 2 serii „Day N of turning you into a cat” (klient, tryb Play w miejscu filmowym).
--   python -B swiat/zapowiedz_film/nagraj.py 1-3 --modul UjeciaKot2 …      (zakończenie = scenka 6 filmu 1, plik u06.mp4)
-- 1 „999 ping”: gracz skacze po kadrze, pierwszy pstryk trafia w powietrze, drugi z wyprzedzeniem; kot wczytuje się
--   szary i łysy, a włosy lądują najpierw na Crycketcie · 2 „robux beggar”: tabliczka obraca się na FISH PLZ i spada
--   deszcz ryb · 3 „emote spammer”: kot tańczy dalej, twarde cięcie i za kotami tańczy boss.
-- Muzyka filmu ma 100 uderzeń na minutę, a każda scenka zaczyna się na uderzeniu: ważne chwile leżą na siatce 0,3 s.
local RS = game:GetService("ReplicatedStorage")
local F = RS:WaitForChild("FilmZapowiedz")
local Film = require(F:WaitForChild("Film")) :: any
local A = require(F:WaitForChild("Aktorzy")) :: any
local Plany = require(F:WaitForChild("Plany")) :: any
local UF = require(F:WaitForChild("Ujecia")) :: any
local Z = require(F:WaitForChild("Zmiana")) :: any
local UK = require(F:WaitForChild("UjeciaKot")) :: any -- światła serii i wspólne pozy
local H, K = UF.pomoc, UK.pomoc
local P = Plany.P

local U = {}
U.czasy = { 4.8, 5.4, 5.4 }

local sin, cos, rad, clamp = math.sin, math.cos, math.rad, math.clamp
local V, CF, ANG = Vector3.new, CFrame.new, CFrame.Angles
local g, przedz, wyj, back, imp = H.g, H.przedz, H.wyj, H.back, H.imp
local fk, m = H.fk, K.m

local BIT = 0.6 -- jedno uderzenie muzyki
local CZERWONY = Color3.fromRGB(255, 92, 78)

local zrob: { [number]: () -> any } = {}
local SWIATLO: { [number]: string } = { "seria_las", "seria_miasto", "seria_zachod" }
local GLEBIA: { [number]: { number } } = { { 9, 5, 0.45 }, { 9, 6, 0.35 }, { 15, 12, 0.3 } }

-- ===== 1 · „999 ping” =====
-- `skoki` = {od kiedy, przesunięcie względem miejsca (false = rozłączony), obrót}; w miejscu biegnie i nie rusza z miejsca
U.p1 = { ofiara = UK.p1.ofiara, kier = UK.p1.kier, kierA = UK.p1.kierA, przod = UK.p1.przod, tb1 = 0.6, tb2 = 1.5, to = 1.58,
	skoki = { { 0, V(0, 0, 0), 0 }, { 0.3, V(-0.9, 0, -5.6), 0 }, { 0.6, V(1.45, 0, -1.7), 0 }, { 0.9, V(0.3, 0, 0.6), 160 },
		{ 1.2, false, 0 }, { 1.4, V(0, 0, 0), 0 } },
	futro = 2.1, ubranie = 2.4, zryw = { 2.7, 3.0, V(0.85, 0, -1.8) }, cudze = 3.0, wlasne = 3.9, znika = 4.5 }
-- krótkie „zakłócenie” (cztery cienkie paski) w miejscu, z którego ktoś właśnie zniknął: skok ma wyglądać na lagi, nie na błąd montażu
local function zaklocenie(): (number, Vector3?) -> ()
	local paski = {}
	for i, o in { { 1.0, 2.3, 0.35, "7CF3FF" }, { 2.0, 1.6, -0.4, "FFFFFF" }, { 3.1, 2.5, 0.2, "FF8FDC" }, { 4.1, 1.4, -0.25, "7CF3FF" } } do
		local b = H.blok(A.scena(), "Blysk", V(o[2] :: number, 0.12, 0.06), Z.SCHOWEK, o[4] :: string, Enum.Material.Neon)
		b.CastShadow = false
		paski[i] = { b = b, h = o[1] :: number, x = o[3] :: number, s = o[2] :: number }
	end
	return function(dt: number, poz: Vector3?)
		for _, p in paski do
			if poz and dt >= 0 and dt < 0.13 then
				local u = dt / 0.13
				p.b.Size = V(p.s * (1 - 0.6 * u), 0.12 * (1 - 0.5 * u), 0.06)
				p.b.CFrame = CF((poz :: Vector3) + V(p.x * (1 + 1.5 * u), p.h, 0.3))
			else
				p.b.CFrame = Z.SCHOWEK
			end
		end
	end
end
zrob[1] = function()
	local W = P.walka
	local q = U.p1
	local vp = H.grunt(W + q.ofiara)
	local kier, ka = q.kier.Unit, q.kierA.Unit
	local cr = H.kot(vp, vp + kier, "brak")
	local aw = Z.awatar("lag", vp, vp + ka)
	local pozaNosa = K.pozaPochyl(1, q.tb2)
	aw:poza(pozaNosa)
	local miejsce, wys, nos = K.miejscePstryku(aw, cr, kier, vp.Y)
	miejsce = H.grunt(miejsce)
	local kb = Z.kot("lag", vp, vp + q.przod)
	local wczytaj = Z.wczytywanie(kb, "lag")
	local wlosy = Z.wlosy(kb)
	local oczyB, buziaB = H.oczyKota(kb), Z.buzia(kb)
	local oczyC, buziaC = H.oczyKota(cr), Z.buzia(cr)
	local obl = Z.oblok(vp + V(0, 0.4, 0) + ka * 0.3, 4.0, 1.05, 17, 26)
	local gw, gk = H.gwiazdka(0.75, "FFF6C8"), H.gwiazdka(0.9, "CFF4FF")
	local zak = zaklocenie()
	H.tabliczka(aw:czesc("Head"), "999 ping", CZERWONY, 1.5, 2.5)
	H.tabliczka(kb:czesc("Head"), "999 ping", CZERWONY, 1.85, 2.5)
	local tb1, tb2, to = q.tb1, q.tb2, q.to
	local tz = to + 0.15
	local stoi = {} -- miejsca skoków postawione na podłożu (jedno wypada na trawie za ścieżką)
	for i, s in q.skoki do
		stoi[i] = if s[2] then H.grunt(vp + s[2]) else false
	end
	local function gracz(t: number): (Vector3?, number)
		local o = 1
		for i, s in q.skoki do
			if t >= s[1] then
				o = i
			end
		end
		return if stoi[o] then stoi[o] else nil, q.skoki[o][3]
	end
	local SZTYWNY: any = { RightUpperArm = { 0, 0, 42 }, LeftUpperArm = { 0, 0, -42 } } -- jak awatar przed wczytaniem animacji
	local function pozaKota(t: number): any
		local h, pp = K.podskok(t, tz, 0.5)
		local zywy = g(przedz(t, q.futro, q.futro + 0.15))
		local lap = g(przedz(t, q.ubranie + 0.02, q.ubranie + 0.16)) * (1 - g(przedz(t, q.cudze, q.cudze + 0.12)))
		local naCr = g(przedz(t, q.cudze + 0.02, q.cudze + 0.18)) * (1 - g(przedz(t, q.wlasne, q.wlasne + 0.15)))
		local macha = g(przedz(t, q.wlasne + 0.2, q.wlasne + 0.36))
		return h, A.dodaj(H.zycieKota(t, zywy), pp, m(SZTYWNY, {}, zywy), m({}, K.LAPY, lap), {
			Head = { 9 * imp(t, q.futro, 0.24), -22 * naCr, 8 * naCr },
			UpperTorso = { 6 * imp(t, q.futro, 0.24), -8 * naCr, 0 },
			RightUpperArm = { 150 * macha, 0, (22 + 16 * sin(t * 24)) * macha }, RightLowerArm = { 14 * macha, 0, 0 },
			LeftEar = { 0, 0, 24 * naCr }, RightEar = { 0, 0, -24 * naCr },
		})
	end
	return {
		czas = U.czasy[1],
		gladko = true,
		kamera = {
			{ t = 0, poz = W + V(-0.1, 2.8, 9.3), cel = W + V(-0.15, 2.8, -0.4), fov = 42 },
			{ t = 1.5, poz = W + V(-0.15, 2.85, 8.9), cel = W + V(-0.15, 2.9, -0.4), fov = 42 },
			{ t = 2.6, poz = W + V(-0.5, 2.75, 8.2), cel = W + V(-0.42, 2.7, -0.4), fov = 42 },
			{ t = 4.8, poz = W + V(-0.55, 2.75, 7.8), cel = W + V(-0.46, 2.65, -0.4), fov = 42 },
		},
		klatka = function(t: number)
			-- gracz: biegnie w miejscu i przeskakuje; zawsze pstryknięty dopiero wtedy, gdy sam wskoczy pod łapę
			if t < tz then
				local poz, obr = gracz(t)
				if poz then
					aw:ustaw(poz, poz + (ANG(0, rad(obr), 0) * ka))
					if t >= q.skoki[6][1] then
						local pz = K.pozaPochyl(1, tb2)
						pz.Head = { pz.Head[1] + 16 * wyj(przedz(t, tb2, tb2 + 0.08)), 0, 0 }
						aw:poza(pz)
					else
						aw:poza(H.biegKota(t * 2.8, 0.85))
					end
				else
					Z.schowaj(aw)
				end
				Z.schowaj(kb)
				Z.postawWlosy(wlosy, kb, nil, false)
			else
				Z.schowaj(aw)
				local tp = math.min(t, q.znika)
				local h, pz = pozaKota(tp)
				local zryw = t >= q.zryw[1] and t < q.zryw[2]
				local poz = if zryw then vp + q.zryw[3] else vp
				kb:ustaw(poz, poz + q.przod, h)
				kb:poza(pz)
				wczytaj(t >= q.futro, t >= q.ubranie)
				oczyB(H.mruganie(t, { 1.95, 2.55, 3.1, 4.3 }), 1 + 0.25 * g(przedz(t, q.cudze, q.cudze + 0.1)) * (1 - g(przedz(t, q.wlasne + 0.2, q.wlasne + 0.35))))
				buziaB(0.6 * g(przedz(t, q.cudze + 0.02, q.cudze + 0.12)) * (1 - g(przedz(t, q.wlasne, q.wlasne + 0.12))))
			end
			-- Crycket: pierwszy skok w pustkę, rozgląda się, drugi skok w to samo miejsce
			local pc: any
			if t < tb1 + 0.34 then
				pc = K.skokPstryk(cr, miejsce, kier, wys, t, tb1, 0.08)
			elseif t < tb2 - 0.29 then
				cr:ustaw(miejsce, miejsce + kier, 0)
				pc = A.dodaj(K.PRZYSIAD, { Head = { 0, 44 * sin((t - tb1 - 0.34) / 0.27 * math.pi * 2), 0 } })
			else
				pc = K.skokPstryk(cr, miejsce, kier, wys, t, tb2, 0.12)
			end
			local ma = t >= q.cudze and t < q.wlasne -- cudze włosy na głowie
			local gora = g(przedz(t, q.cudze + 0.08, q.cudze + 0.24)) * (1 - g(przedz(t, q.cudze + 0.38, q.cudze + 0.5)))
			local kam = g(przedz(t, q.cudze + 0.38, q.cudze + 0.55)) * (1 - g(przedz(t, q.wlasne + 0.12, q.wlasne + 0.3)))
			local lapa = g(przedz(t, q.cudze + 0.3, q.cudze + 0.48)) * (1 - g(przedz(t, q.wlasne + 0.22, q.wlasne + 0.4)))
			cr:poza(A.dodaj(pc, H.zycieKota(t, 0.8), {
				Head = { 24 * gora, -36 * kam, 0 }, UpperTorso = { 0, -24 * kam, 0 },
				RightUpperArm = { 148 * lapa, 0, 25 * lapa }, RightLowerArm = { (20 + 8 * sin(t * 22)) * lapa, 0, 0 },
			}))
			oczyC(H.mruganie(t, { 0.2, 2.3, 3.7 }), 1 + 0.22 * g(przedz(t, q.cudze, q.cudze + 0.08)) * (1 - g(przedz(t, 4.1, 4.3))))
			buziaC(0.45 * g(przedz(t, q.cudze + 0.05, q.cudze + 0.15)) * (1 - g(przedz(t, 3.6, 3.75))))
			-- włosy: najpierw nie ma ich wcale, potem lądują na złym kocie, potem tyłem naprzód na właściwym; na końcu zostają w powietrzu
			if t >= tz then
				if ma then
					local sk = 1 - back(przedz(t, q.cudze, q.cudze + 0.16), 1.6)
					Z.postawWlosy(wlosy, kb, fk(cr, "Head") * CF(0, 0.9 * sk, 0), true)
				elseif t >= q.wlasne then
					local ob = 180 * (1 - back(przedz(t, q.wlasne + 0.14, q.wlasne + 0.4), 1.2))
					local gl = fk(kb, "Head") * ANG(0, rad(ob), 0)
					if t >= q.znika then
						local sp = math.max(0, t - q.znika - 0.16)
						Z.schowaj(kb)
						gl = CF(0, -30 * sp * sp, 0) * gl
					end
					Z.postawWlosy(wlosy, kb, gl, true)
				else
					Z.postawWlosy(wlosy, kb, nil, false)
				end
			end
			-- zakłócenia w miejscach, z których ktoś właśnie zniknął
			local dt, skad = -1, nil :: Vector3?
			for i = 2, 5 do
				local s = q.skoki[i]
				if t >= s[1] and t < s[1] + 0.13 then
					local p0 = stoi[i - 1]
					dt, skad = t - s[1], if p0 then p0 else nil
				end
			end
			for _, z in { { q.zryw[1], vp }, { q.zryw[2], vp + q.zryw[3] }, { q.znika, vp } } do
				if t >= z[1] and t < z[1] + 0.13 then
					dt, skad = t - z[1], z[2]
				end
			end
			zak(dt, skad)
			gw((t - tb2) / 0.32, nos)
			local iskra = if t < q.ubranie then q.futro else q.ubranie
			gk((t - iskra) / 0.3, vp + V(0, if t < q.ubranie then 3.0 else 1.5, 0) + q.przod * 1.0)
			obl(t - to)
		end,
		wstrzasy = { { tb2, 0.05, 0.12 }, { to + 0.02, 0.09, 0.25 } },
	}
end

-- ===== 2 · „robux beggar”: tabliczka obraca się na FISH PLZ, spada ryba… i cały deszcz ryb =====
-- kamera patrzy na +X (na wieżę przy bramie); z prawej strony kadru jest większe Z
U.p2 = { gracz = UK.p4.noob, kier = UK.p4.crKier, kierA = UK.p4.kierA, przod = V(-0.95, 0, -0.32), znak = V(0.9, 0, 1.65), odsun = V(-0.1, 0, -3.0),
	tb = 0.6, to = 0.68, obrot1 = 1.05, pierwsza = 1.8, deszcz = 2.4, koniec = 4.35, naCr = 3.3, obrot2 = 4.05, ostatnia = 5.0, ile = 140,
	prom = 2.2, wys = 1.85, grawitacja = 80,
	kam = { { 0, V(-9.3, 2.9, -1.0), V(0.6, 3.0, -0.75), 42 }, { 1.2, V(-9.1, 3.0, -0.95), V(0.6, 2.95, -0.62), 42 },
		{ 5.4, V(-8.8, 3.1, -0.9), V(0.5, 2.75, -0.6), 42 } } }
local KOLORY_RYB = { { "5AA9E6", "3B7DB8" }, { "F59A3C", "D9731F" }, { "F27FA5", "D0557F" }, { "B9C7D6", "8C9DB0" }, { "6CC9A1", "43A07A" } }
-- ryba z trzech brył: tułów, ogon na ukos i jedna czarna belka na wylot jako para oczu; przód = +X
local function ryba(i: number, sk: number?): (CFrame) -> ()
	local s = sk or 1
	local kol = KOLORY_RYB[(i % #KOLORY_RYB) + 1]
	local sc = A.scena()
	local tul = H.blok(sc, "Ryba", V(0.68, 0.36, 0.24) * s, Z.SCHOWEK, kol[1], Enum.Material.SmoothPlastic)
	local og = H.blok(sc, "Ryba", V(0.27, 0.27, 0.1) * s, Z.SCHOWEK, kol[2], Enum.Material.SmoothPlastic)
	local ok = H.blok(sc, "Ryba", V(0.1, 0.1, 0.3) * s, Z.SCHOWEK, "1B1622", Enum.Material.SmoothPlastic)
	return function(cf: CFrame)
		tul.CFrame = cf
		og.CFrame = cf * CF(-0.44 * s, 0, 0) * ANG(0, 0, rad(45))
		ok.CFrame = cf * CF(0.19 * s, 0.05 * s, 0)
	end
end
zrob[2] = function()
	local q = U.p2
	H.przywroc(H.bramaA())
	H.schowaj(UK.p4.donica, V(2.4, 3.0, 2.4))
	local vp = H.grunt(q.gracz)
	local kier, ka = q.kier.Unit, q.kierA.Unit
	local cr = H.kot(vp, vp + kier, "brak")
	local aw = Z.awatar("zebrak", vp, vp + ka)
	local tb, to = q.tb, q.to
	local tz = to + 0.15
	-- prosi: pochylony, ręce szeroko do przodu, podryguje
	local function pozaZebraka(t: number): any
		local pz = K.pozaPochyl(0.55 + 0.45 * g(przedz(t, 0, 0.45)), t)
		local b = 7 * sin(t * 15)
		pz.RightUpperArm, pz.LeftUpperArm = { 44 + b, 0, 40 }, { 44 + b, 0, -40 }
		pz.RightLowerArm, pz.LeftLowerArm = { 34, 0, 0 }, { 34, 0, 0 }
		return pz
	end
	aw:poza(pozaZebraka(tb))
	local miejsce, wys, nos = K.miejscePstryku(aw, cr, kier, vp.Y)
	miejsce = H.grunt(miejsce)
	local kz = Z.kot("zebrak", vp, vp + q.przod)
	local oczyK, buziaK = H.oczyKota(kz), Z.buzia(kz)
	local oczyC, buziaC = H.oczyKota(cr), Z.buzia(cr)
	local obl = Z.oblok(vp + V(-1.3, 0.4, 0), 4.0, 1.25, 29, 28) -- bliżej kamery, bo gracz wyciąga ręce ku widzowi
	local gw = H.gwiazdka(0.75, "FFF6C8")
	-- drewniana tabliczka na słupku; napis rysuje się na ekranie (SurfaceGui w tym trybie się nie pokazuje)
	local sc = A.scena()
	local zp = H.grunt(vp + q.znak)
	H.blok(sc, "Znak", V(0.28, 4.3, 0.28), CF(zp + V(0.24, 2.15, 0)), "7C5637", Enum.Material.Wood)
	local rama = H.blok(sc, "Znak", V(0.12, 1.36, 2.62), Z.SCHOWEK, "7C5637", Enum.Material.Wood)
	local deska = H.blok(sc, "Znak", V(0.2, 1.14, 2.4), Z.SCHOWEK, "E0BC88", Enum.Material.Wood)
	local srodek = zp + V(0, 4.25, 0)
	local napisy = {}
	for i, tekst in { "ROBUX PLZ", "FISH PLZ", "OK STOP" } do
		napisy[i] = H.tabliczka(deska, tekst, Color3.fromRGB(255, 255, 255), 0, 2.1)
	end
	-- kopiec: ryby lądują na wierzchu rosnącej kopuły, a środek wypełnia ciemniejsza bryła
	local rdzen = H.blok(sc, "Kopiec", V(1, 1, 1), Z.SCHOWEK, "4F7FA8", Enum.Material.SmoothPlastic)
	local siatka = Instance.new("SpecialMesh")
	siatka.MeshType = Enum.MeshType.Sphere
	siatka.Parent = rdzen
	local r = Random.new(41)
	local ryby = {}
	local function kopula(ro: number): number
		return q.wys * math.max(0, 1 - (math.max(0, ro - 0.3) / 2.1) ^ 1.6)
	end
	for i = 1, q.ile do
		local kat = i * 2.39996 + r:NextNumber(-0.4, 0.4)
		if i % 3 == 0 then -- co trzecia od strony widza (kamera stoi po stronie −X), żeby kopiec nie miał dziur z przodu
			kat = math.pi + r:NextNumber(-1.15, 1.15)
		end
		local ro = math.sqrt(0.9 + (q.prom * q.prom - 0.9) * r:NextNumber()) -- nie bliżej niż 0,95: tam jest tułów kota
		local u = ((i - 0.5) / q.ile) ^ 0.72 -- coraz gęściej
		ryby[i] = { f = ryba(i), x = ro * cos(kat), z = ro * sin(kat), h = kopula(ro) + r:NextNumber(0, 0.1),
			t = q.deszcz + (q.koniec - q.deszcz) * u, yaw = r:NextNumber(0, 6.28), prz = r:NextNumber(-20, 20), kiw = r:NextNumber(-14, 14),
			obr = r:NextNumber(-7, 7) }
	end
	local pierwsza, naGlowie, ostatnia = ryba(0, 1.35), ryba(4, 1.35), ryba(2, 1.35)
	local LEZY = ANG(rad(90), 0, 0) -- na boku
	local function spadek(tl: number, t: number): number -- wysokość nad miejscem lądowania
		local d = math.max(0, tl - t)
		return 0.5 * q.grawitacja * d * d
	end
	local kamera = {}
	for i, k in q.kam do
		kamera[i] = { t = k[1], poz = vp + k[2], cel = vp + k[3], fov = k[4] }
	end
	local szczyt = 1.2 -- wierzch włosów nad środkiem głowy kota
	return {
		czas = U.czasy[2],
		gladko = true,
		kamera = kamera,
		klatka = function(t: number)
			-- tabliczka: dwa obroty, za każdym razem inny napis
			local ob = 0
			for _, a in { q.obrot1, q.obrot2 } do
				ob += 180 * g(przedz(t, a, a + 0.36)) + 11 * H.drg(t, a + 0.34, 21, 7)
			end
			local cfZ = CF(srodek) * ANG(0, rad(ob), 0)
			deska.CFrame, rama.CFrame = cfZ, cfZ
			local prosto = math.abs(cos(rad(ob))) > 0.72
			local ktory = clamp(1 + math.floor((ob + 90) / 180), 1, 3)
			for i, n in napisy do
				-- napis leży na ekranie, więc gaśnie, gdy tabliczkę zasłania obłok
				H.napisPrzezr(n, if prosto and i == ktory and (t < to + 0.06 or t > 1.2) then 0 else 1)
			end
			-- ile kopca już jest
			local rosnie = clamp((t - q.deszcz) / (q.koniec - q.deszcz), 0, 1)
			local s = rosnie ^ 0.9
			-- gracz i kot
			if t < tz then
				aw:ustaw(vp, vp + ka)
				local pz = m(pozaZebraka(t), K.pozaPochyl(1, t), g(przedz(t, to, to + 0.1)))
				pz.Head = { pz.Head[1] + 16 * wyj(przedz(t, tb, tb + 0.08)), 0, 0 }
				aw:poza(pz)
				Z.schowaj(kz)
			else
				Z.schowaj(aw)
				local h, pp = K.podskok(t, tz, 0.6)
				local tl = q.pierwsza
				local prosi = g(przedz(t, 1.12, 1.3)) * (1 - g(przedz(t, tl + 0.42, tl + 0.56)))
				local radosc = g(przedz(t, tl + 0.5, tl + 0.68)) * (1 - g(przedz(t, 3.15, 3.4)))
				local ratunku = g(przedz(t, 3.4, 3.65))
				local wDol = g(przedz(t, tl + 0.22, tl + 0.38)) * (1 - g(przedz(t, tl + 0.52, tl + 0.66)))
				local puk = imp(t, tl, 0.18) + 0.7 * imp(t, 2.9, 0.16) + 0.7 * imp(t, 3.22, 0.16) + 0.7 * imp(t, 3.72, 0.16) + imp(t, q.ostatnia, 0.2)
				kz:ustaw(vp, vp + q.przod, h)
				kz:poza(A.dodaj(H.zycieKota(t, 0.5), pp, {
					Head = { -13 * puk - 20 * wDol + 10 * radosc + 14 * ratunku * (1 - g(przedz(t, 4.25, 4.45))), 7 * sin(t * 11) * ratunku, 6 * sin(t * 15) * radosc },
					UpperTorso = { -6 * prosi, 0, 0 },
					RightUpperArm = { (54 + 6 * sin(t * 15)) * prosi + 128 * radosc + 158 * ratunku, 0, -10 * prosi + 26 * radosc + (22 + 15 * sin(t * 21)) * ratunku },
					LeftUpperArm = { (54 + 6 * sin(t * 15)) * prosi + 128 * radosc + 158 * ratunku, 0, 10 * prosi - 26 * radosc - (22 + 15 * sin(t * 21 + 0.8)) * ratunku },
					RightLowerArm = { 24 * prosi, 0, 0 }, LeftLowerArm = { 24 * prosi, 0, 0 },
					LeftEar = { 0, 0, 30 * ratunku }, RightEar = { 0, 0, -30 * ratunku },
				}))
				oczyK(math.max(H.mruganie(t, { 1.35, 2.6, 3.9 }), puk), 1 + 0.3 * g(przedz(t, tl + 0.2, tl + 0.35)))
				buziaK(0.65 * g(przedz(t, tl + 0.24, tl + 0.36)) * (1 - 0.35 * ratunku))
			end
			-- pierwsza ryba: na głowę, chwila ciszy, zsuwa się przed łapy
			do
				local tl = q.pierwsza
				local gl = fk(kz, "Head") * V(0, szczyt, 0)
				local przodU = q.przod.Unit
				local dol = vp + przodU * 1.65 + V(0, 0.18, 0)
				if t < tl - 0.5 or t < tz then
					pierwsza(Z.SCHOWEK)
				elseif t < tl + 0.2 then
					pierwsza(CF(gl + V(0, 0.16 + spadek(tl, t), 0)) * ANG(0, 0.5, rad(200 * math.max(0, tl - t))) * LEZY)
				else
					local u = przedz(t, tl + 0.2, tl + 0.58)
					local w = vp + V(0, 3.8, 0)
					local p = w:Lerp(dol, wyj(u))
					local sp = przedz(u, 0.24, 1)
					pierwsza(CF(V(p.X, w.Y + (dol.Y - w.Y) * sp * sp, p.Z)) * ANG(0, 0.5 + 0.6 * u, rad(-90 * u * (1 - u))) * LEZY)
				end
			end
			-- po „OK STOP” chwila ciszy i jeszcze jedna, ostatnia
			do
				local d = t - q.ostatnia
				local gl = fk(kz, "Head") * V(0, szczyt, 0)
				local pod = if d > 0 then 0.1 * math.abs(sin(d * 13)) * math.exp(-6 * d) else spadek(q.ostatnia, t)
				ostatnia(if d < -0.5 then Z.SCHOWEK else CF(gl + V(0, 0.24 + pod, 0) + q.przod.Unit * 0.3) * ANG(0, 0.5, rad(220 * math.max(0, -d))) * LEZY)
			end
			-- deszcz ryb
			for _, f in ryby do
				local d = t - f.t
				if d < -0.5 then
					f.f(Z.SCHOWEK)
				else
					local y = vp.Y + 0.17 + f.h * s
					local pod = if d > 0 then 0.13 * math.abs(sin(d * 13)) * math.exp(-6 * d) else spadek(f.t, t)
					local kr = if d < 0 then f.obr * d else 0
					f.f(CF(vp.X + f.x, y + pod, vp.Z + f.z) * ANG(0, f.yaw, 0) * ANG(kr, 0, rad(f.kiw) + 0.6 * kr) * ANG(rad(90 + f.prz), 0, 0))
				end
			end
			if s > 0.06 then
				rdzen.CFrame = CF(vp)
				local sz = 3.3 * math.min(1, 1.4 * s) -- najpierw schowany pod łapami, żeby nie leżał jak talerz
				rdzen.Size = V(sz, 2 * 1.45 * s, sz)
			else
				rdzen.CFrame = Z.SCHOWEK
			end
			-- Crycket: pstryk, odsuwa się, patrzy w górę; jedna ryba ląduje mu na głowie i zostaje
			local pz = K.skokPstryk(cr, miejsce, kier, wys, t, tb, 0.1)
			local idz = g(przedz(t, 1.25, 1.85))
			local cel = vp + q.odsun
			if idz > 0 then
				local pp = miejsce:Lerp(V(cel.X, miejsce.Y, cel.Z), idz)
				local gr = V(pp.X, vp.Y, pp.Z)
				local dok = (pp + V(cel.X - miejsce.X, 0, cel.Z - miejsce.Z).Unit * 4):Lerp(V(vp.X - 1.6, pp.Y, vp.Z), g(przedz(t, 1.7, 2.0)))
				cr:ustaw(gr, V(dok.X, gr.Y, dok.Z))
				pz = H.chodKota(t * 2.8, imp(t, 1.24, 0.66))
			end
			local wGore = g(przedz(t, 2.45, 2.65)) * (1 - g(przedz(t, q.naCr + 0.08, q.naCr + 0.2)))
			local pukC = imp(t, q.naCr, 0.2)
			local naNas = g(przedz(t, q.naCr + 0.3, q.naCr + 0.5))
			cr:poza(A.dodaj(pz, H.zycieKota(t, 0.8), {
				Head = { 22 * wGore - 14 * pukC, -34 * naNas, 0 }, UpperTorso = { 0, -16 * naNas, 0 },
				LeftEar = { 0, 0, 20 * pukC }, RightEar = { 0, 0, -20 * pukC },
			}))
			oczyC(math.max(H.mruganie(t, { 0.25, 2.2 }), pukC, 0.5 * naNas), 1 + 0.15 * wGore)
			buziaC(0.4 * wGore)
			local glC = fk(cr, "Head")
			if t < q.naCr - 0.5 then
				naGlowie(Z.SCHOWEK)
			else
				local d = t - q.naCr
				local pod = if d > 0 then 0.1 * math.abs(sin(d * 13)) * math.exp(-6 * d) else spadek(q.naCr, t)
				naGlowie(glC * CF(0, 1.02 + pod, 0.05) * ANG(0, math.pi / 2 + 0.14 + (if d < 0 then 5 * d else 0), 0) * LEZY)
			end
			gw((t - tb) / 0.32, nos)
			obl(t - to)
		end,
		wstrzasy = { { tb, 0.05, 0.12 }, { to + 0.02, 0.08, 0.22 }, { 3.0, 0.03, 1.2 }, { q.koniec, 0.06, 0.2 }, { q.ostatnia, 0.05, 0.16 } },
	}
end

-- ===== 3 · „emote spammer”: tańczy, dostaje w nos, kot tańczy dalej; cięcie — cały szyk i boss w rytmie =====
U.p3 = { gracz = UK.p5.kot, kier = UK.p5.kier, kierA = UK.p5.kierA, przod = UK.p5.przod, tb = 1.2, to = 1.28, ciecie = 2.4, hej = 4.8,
	szyk = { { "tancerka", V(-9.9, 0, 0) }, { "", V(-8.6, 0, -2.2) }, { "lag", V(-8.6, 0, 2.2) }, { "boczek", V(-7.2, 0, -4.0) }, { "zebrak", V(-7.2, 0, 4.0) } },
	boss = V(-1.4, 0, 0),
	-- kadr wyżej, żeby dymek „/e dance” zmieścił się pod dwuwierszowym tytułem filmu
	kamA = { { 0, V(-17.1, 3.4, -0.1), V(-8.4, 3.8, 0.15), 42 }, { 1.2, V(-16.8, 3.5, -0.1), V(-8.4, 3.9, 0.1), 42 }, { 2.4, V(-16.5, 3.2, -0.35), V(-8.4, 3.3, -0.08), 42 } },
	kamB = { { 2.4, V(-19.4, 2.3, 0), V(-4.0, 5.2, 0), 51 }, { 5.4, V(-19.15, 2.25, 0), V(-4.0, 5.15, 0), 51 } } }
-- krok tańca: na każde uderzenie jedna łapa w górze, druga w dole, noga przytupuje, biodra i głowa w bok
local function taniec(t: number, bok: number?): any
	local b = t / BIT
	local n = math.floor(b)
	local w = sin((b - n) * math.pi) -- 0 na uderzeniu, 1 w połowie drogi
	local c = cos(b * math.pi) -- 1, −1, 1… na kolejnych uderzeniach
	local rz = bok or 20
	local a = 11 * (1 - w)
	local p: any = {
		LowerTorso = { 0, 9 * c, 4 * c },
		UpperTorso = { -5 - 5 * (1 - w), -15 * c, -6 * c },
		Head = { 9 * (1 - w) - 1, 8 * c, 9 * c },
		RightUpperArm = { 92 + 62 * c, 0, rz }, LeftUpperArm = { 92 - 62 * c, 0, -rz },
		RightLowerArm = { 40 - 20 * c, 0, 0 }, LeftLowerArm = { 40 + 20 * c, 0, 0 },
		RightUpperLeg = { a, 0, 0 }, LeftUpperLeg = { a, 0, 0 }, RightLowerLeg = { -2 * a, 0, 0 }, LeftLowerLeg = { -2 * a, 0, 0 },
		RightFoot = { a, 0, 0 }, LeftFoot = { a, 0, 0 },
		Tail = { 20, 28 * c, 0 }, TailTip = { 0, 32 * cos(b * math.pi - 0.9), 0 },
		LeftEar = { 0, 0, 12 * (1 - w) }, RightEar = { 0, 0, -12 * (1 - w) },
	}
	local s = if n % 2 == 0 then "Left" else "Right"
	p[s .. "UpperLeg"] = { a + 44 * w, 0, 0 }
	p[s .. "LowerLeg"] = { -2 * a - 66 * w, 0, 0 }
	p[s .. "Foot"] = { a + 22 * w, 0, 0 }
	return p
end
local HEJ: any = { UpperTorso = { 6, 0, 0 }, Head = { 12, 0, 0 }, RightUpperArm = { 156, 0, 26 }, LeftUpperArm = { 156, 0, -26 }, Tail = { 34, 0, 0 } }
zrob[3] = function()
	local q = U.p3
	local sp = P.straznik
	local vp = H.grunt(sp + q.gracz)
	local kier, ka = q.kier.Unit, q.kierA.Unit
	local cr = H.kot(vp, vp + kier, "brak")
	local aw = Z.awatar("tancerka", vp, vp + ka)
	local tb, to = q.tb, q.to
	local tz = to + 0.15
	aw:poza(taniec(tb, 34))
	local miejsce, wys, nos = K.miejscePstryku(aw, cr, kier, vp.Y)
	miejsce = H.grunt(miejsce)
	-- szyk: tancerka na czele, drugi jest Crycket; reszta czeka pod mapą do cięcia
	local koty = {}
	for i, s in q.szyk do
		local k = if s[1] == "" then cr else Z.kot(s[1], vp, vp + q.przod)
		koty[i] = { k = k, poz = H.grunt(sp + s[2]), oczy = H.oczyKota(k), buzia = Z.buzia(k) }
	end
	local kt = koty[1]
	local obl = Z.oblok(vp + V(0, 0.4, 0), 4.2, 1.05, 37, 26)
	local gw = H.gwiazdka(0.75, "FFF6C8")
	local st = H.straznik(sp + q.boss, sp + q.szyk[1][2])
	-- boss patrzy na −X, więc jego lewa stopa jest po stronie +Z
	local kurzL = H.kurz(sp + q.boss + V(-0.8, 0.3, 1.5), Color3.fromRGB(228, 206, 170), 1.7)
	local kurzP = H.kurz(sp + q.boss + V(-0.8, 0.3, -1.5), Color3.fromRGB(228, 206, 170), 1.7)
	-- komenda z czatu nad głową: gracz, kot, a na końcu boss
	local d1 = H.dymek(aw:czesc("Head"), "/e dance", 1.75, 2.9)
	local d2 = H.dymek(kt.k:czesc("Head"), "/e meow", 2.0, 2.7)
	local d3, w3 = H.dymek(st.hrp, "/e dance", 0, 5.4)
	w3.wys, w3.off = st.nadKorzeniem - 0.9, V(0, 0, 4.5)
	local function klucz(l: any, t: number): (Vector3, Vector3, number)
		local a, b = l[1], l[#l]
		for i = 1, #l - 1 do
			if t >= l[i][1] then
				a, b = l[i], l[i + 1]
			end
		end
		local u = g(przedz(t, a[1], b[1]))
		return sp + a[2]:Lerp(b[2], u), sp + a[3]:Lerp(b[3], u), a[4] + (b[4] - a[4]) * u
	end
	local p0, c0, f0 = klucz(q.kamA, 0)
	local wstrz = { { tb, 0.05, 0.12 }, { to + 0.02, 0.08, 0.22 }, { 1.8, 0.1, 0.22 } }
	local zdarz = {}
	for i = 0, 4 do -- przytupy bossa od cięcia do „hej”
		local tt = q.ciecie + i * BIT
		table.insert(wstrz, { tt, if i == 4 then 0.34 else 0.17, if i == 4 then 0.45 else 0.26 })
		if i > 0 then
			table.insert(zdarz, { t = tt, fn = function()
				if i ~= 2 then
					kurzL:Emit(10)
				end
				if i ~= 1 and i ~= 3 then
					kurzP:Emit(10)
				end
			end })
		end
	end
	return {
		czas = U.czasy[3],
		kamera = { { t = 0, poz = p0, cel = c0, fov = f0 } },
		klatka = function(t: number)
			local szeroko = t >= q.ciecie
			local pk, ck, fk0 = klucz(if szeroko then q.kamB else q.kamA, t)
			Film.ustawKamere(pk, ck, fk0, 0, t)
			H.przezr(d1, if t < to then 0 else 1)
			H.przezr(d2, if t > 1.6 and not szeroko then 0 else 1)
			H.przezr(d3, if t > 3.0 then 0 else 1)
			w3.r = 5.4 * back(przedz(t, 3.0, 3.18), 1.4) + 0.01
			-- „hej!” na ósmym uderzeniu: wyskok, a gdy boss tupnie, koty podrzuca
			local hej = g(przedz(t, q.hej - 0.36, q.hej - 0.16))
			local hop = 0.8 * imp(t, q.hej - 0.3, 0.3) + 0.6 * imp(t, q.hej + 0.05, 0.36)
			local tan = m(taniec(t), HEJ, hej)
			if not szeroko then
				-- zbliżenie: gracz tańczy, pstryk, kot tańczy dalej bez zgubienia kroku; Crycket się przyłącza
				if t < tz then
					aw:ustaw(vp, vp + ka)
					local pz = taniec(t, 34)
					pz.Head = { pz.Head[1] + 16 * wyj(przedz(t, tb, tb + 0.08)), pz.Head[2], pz.Head[3] }
					aw:poza(pz)
					Z.schowaj(kt.k)
				else
					Z.schowaj(aw)
					local h, pp = K.podskok(t, tz, 0.35)
					kt.k:ustaw(vp, vp + q.przod, h)
					kt.k:poza(A.dodaj(tan, pp))
					kt.oczy(H.mruganie(t, { 1.75 }), 1.08)
					kt.buzia(0.35 * g(przedz(t, 1.6, 1.75)))
				end
				local pz = K.skokPstryk(cr, miejsce, kier, wys, t, tb, 0.1)
				local tez = g(przedz(t, 1.8, 2.05))
				if t < tb - 0.24 then -- stoi pół kroku dalej (ręce gracza w tańcu), podchodzi tuż przed skokiem
					local mm = miejsce - kier * 0.5 * (1 - g(przedz(t, tb - 0.55, tb - 0.26)))
					cr:ustaw(mm, mm + kier, 0)
				elseif t > 1.7 then -- pół kroku w bok, żeby w tańcu nie zahaczać się łapami
					local mm = miejsce - kier * 0.6 * tez
					cr:ustaw(mm, mm + kier, 0.35 * math.sin(math.pi * przedz(t, 1.78, 2.06)))
				end
				cr:poza(A.dodaj(m(pz, taniec(t), tez), H.zycieKota(t, 0.5), { Head = { 7 * sin(t / BIT * math.pi) ^ 2 * (1 - tez) * (if t < 0.7 then 1 else 0), -36 * tez, 0 } }))
				koty[2].oczy(H.mruganie(t, { 0.5, 2.0 }), 1)
				for i = 3, #koty do
					Z.schowaj(koty[i].k)
				end
			else
				Z.schowaj(aw)
				for i, x in koty do
					x.k:ustaw(x.poz, x.poz + V(-5, 0, 0), hop)
					x.k:poza(tan)
					x.oczy(H.mruganie(t, { 2.9 + 0.23 * i, 4.35 }), 1 + 0.14 * hej)
					x.buzia(0.3 + 0.4 * hej)
				end
			end
			-- boss: do cięcia schowany, potem ten sam krok co koty
			local kl = st.klipy
			kl:poza("idle", 0)
			if not szeroko then
				kl:zastosuj()
				st.hrp.CFrame = Z.SCHOWEK
			else
				local b = t / BIT
				local n = math.floor(b)
				local w = sin((b - n) * math.pi) * (1 - hej)
				local c = cos(b * math.pi)
				local lewa = n % 2 == 0
				local function reka(znak: number): (CFrame, CFrame)
					local rx = 72 + 54 * c * znak
					return ANG(rad(rx + (128 - rx) * hej), 0, rad((9 + 9 * hej) * znak)), ANG(rad((58 - 16 * c * znak) * (1 - 0.7 * hej)), 0, 0)
				end
				local rp, pp = reka(1)
				local rl, pl = reka(-1)
				local a = 8 * (1 - w)
				local function noga(gora: boolean): (CFrame, CFrame, CFrame)
					local ud, go = a + (if gora then 40 * w else 0), -2 * a - (if gora then 64 * w else 0)
					return ANG(rad(ud), 0, 0), ANG(rad(go), 0, 0), ANG(rad(-(ud + go)), 0, 0)
				end
				local ul, gl, sl = noga(lewa)
				local ur, gr, sr = noga(not lewa)
				local NAK: { [string]: CFrame } = { RamieP = rp, PrzedramieP = pp, RamieL = rl, PrzedramieL = pl,
					UdoL = ul, GolenL = gl, StopaL = sl, UdoP = ur, GolenP = gr, StopaP = sr,
					Glowa = ANG(rad(-16 + 9 * (1 - w) + 14 * hej), rad(9 * c * (1 - hej)), rad(9 * c * (1 - hej))) }
				for nazwa, cf in NAK do
					kl:ustawNakladke(nazwa, cf)
				end
				kl:zastosuj()
				local skok = 1.3 * imp(t, q.hej - 0.32, 0.32)
				local pb = V(sp.X + q.boss.X, st.cf0.Position.Y - 0.06 * (1 - w) + skok, sp.Z + q.boss.Z)
				st.hrp.CFrame = K.przechylNaStopie(CFrame.lookAt(pb, pb + V(-5, 0, 0)), (if lewa then -1 else 1) * 3.6 * w, if lewa then 1.4 else -1.4,
					st.cf0.Position.Y - sp.Y)
			end
			gw((t - tb) / 0.32, nos)
			obl(if szeroko then -1 else t - to)
		end,
		zdarzenia = zdarz,
		wstrzasy = wstrz,
	}
end

-- kowadło z planu „brama A” stoi przed tabliczką żebraka: chowam je na czas scenki 2
local function kowadlo(widac: boolean)
	local plany = workspace:FindFirstChild("FilmZapowiedz") and workspace.FilmZapowiedz:FindFirstChild("Plany")
	local k = plany and plany:FindFirstChild("A") and plany.A:FindFirstChild("Kowadlo")
	for _, b in if k then k:GetDescendants() else {} do
		if b:IsA("BasePart") then
			b.Transparency = if widac then 0 else 1
		end
	end
end

function U.zrob(n: number): any
	A.wyczysc()
	table.clear(H.tabliczki)
	H.warstwaNapisow():ClearAllChildren()
	H.odkryj()
	UF.swiatlo(SWIATLO[n] or "seria_las")
	Z.glebia(GLEBIA[n])
	kowadlo(n ~= 2)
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
