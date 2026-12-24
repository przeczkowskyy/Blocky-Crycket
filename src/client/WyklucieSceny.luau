--!nonstrict
--[[
	WyklucieSceny — duże sceny krain przy otwieraniu jajka (Paweł 22.12.2026: „zajmij się ulepszaniem efektów otwierania jaj
	dla każdego biomu”). Pierwsza wersja (MOTYWY w WyklucieCandy) to same drobne cząstki: od czwartego kliknięcia wszystkie
	krainy wyglądały prawie tak samo. Tu każda kraina opowiada swoją historię bryłami:
	  las       las się budzi: pędy z latarenkami i grzyby otaczają jajko, za petem wyrasta drzewo z owocami
	  bagno     bagno połyka jajko: kałuża i bąble, jeden wielki bąbel, plusk, pet na lilii
	  dzungla   dżungla oplata jajko: pnącze i pięć kwiatów na skorupie, za petem olbrzymi kwiat
	  pustynia  piasek oddaje skarb: obeliski i brama, wir piasku, słońce nad piramidą
	  gory      lawina: kryształy i zaspy, śnieżne kule toczą się na boki, za petem szczyty
	  lodowiec  lód pęka: igloo z bloków wokół jajka, za petem zorza (kraina jeszcze nie zbudowana — wpis czeka)

	Ten sam rytm wszędzie: z każdym kliknięciem coś dorasta (poziom 1–5) → przy ładowaniu pochyla się do jajka i drży →
	BOOM odrzuca wszystko na zewnątrz → przy odsłonie za petem rośnie tło, tym większe, im rzadszy pet (Common i
	Uncommon tylko drobiazgi, Rare małe, Epic średnie, Legendary największe) → na końcu wszystko chowa się w ziemi.
	Owoce, słońce, flaga i środki kwiatów świecą kolorem rzadkości.

	Miary w metrach pliku jajka (razem z jego skalą); przód jajka to −Z, zero to podstawa gniazda. Wszystko tylko u
	klienta, części zakotwiczone, bez kolizji, jedna pula na scenkę; stojąca grupa nie jest ruszana w klatce.

	WS.nowa(j, folder, w) → S | nil     w = { kraina, ranga, kol, wiele }
	WS.klik(S, u, t) · WS.etap(S, nr) · WS.laduj(S, u) · WS.boom(S, t) · WS.odslona(S, t) · WS.zjazd(S, t) · WS.krok(S, t, dt)
	Jak cofnąć: usunąć krainę z KRAINY (zostają same cząstki) albo wołanie scena(…) z WyklucieCandy.
]]
local WS = {}

local PIERSCIEN = "rbxassetid://138711758310934" -- KuzniaPierscien (assets/manifest.json)
local BIEL = Color3.new(1, 1, 1)
local PI = math.pi
local GRUNT = -0.84 -- ziemia wokół podestu [m]

-- napisy etapów 1–3 i słowo wybuchu (czwarty etap zdradza rzadkość i jest wspólny)
WS.NAPISY = {
	las = { "RUSTLE…", "SNAP!", "FOREST WAKES!", "WHOOSH!" },
	bagno = { "BLUB BLUB…", "BLOOP!", "IT'S BUBBLING!", "SPLASH!" },
	dzungla = { "SWISH…", "BLOOM!", "IT'S BLOOMING!", "KA-BLOOM!" },
	pustynia = { "RUMBLE…", "SAND SHIFTS!", "A TEMPLE RISES!", "KABOOM!" },
	gory = { "BRRR…", "CRACK!", "IT'S FREEZING!", "AVALANCHE!" },
	lodowiec = { "CREAK…", "CLONK!", "THE ICE GLOWS!", "SHATTER!" },
	premium = { "TWINKLE…", "CRUNCH!", "STARS INSIDE!", "SUGAR RUSH!" }, -- STARCANDY EGG (D-332), bez własnej sceny z brył
}
-- konfetti od Epic w barwach krainy
WS.KONFETTI = {
	las = { "8BD94F", "4FAF45", "FFE36A", "FF7A6B" },
	bagno = { "A6F05A", "4FC3E8", "FF8FC7", "E9FFD0" },
	dzungla = { "FF68BA", "FF9632", "46C8FF", "FFD646" },
	pustynia = { "FFC53A", "2FC7B5", "D9489B", "FFF0CC" },
	gory = { "FFFFFF", "BFE8FF", "8FD3FF", "FF6B6B" },
	lodowiec = { "9FE3F5", "5CFFB0", "B98CFF", "FF8FD8" },
	premium = { "FF8FD8", "FFD65E", "B78CFF", "7EDBFF" },
}
-- dźwięki krainy (nazwy z JajkoKoroweClient): przy kliknięciu, przy wyrastaniu tła za petem: { nazwa, głośność, tempo }
WS.DZWIEKI = {
	las = { klik = { "swist", 0.3, 1.5 }, tlo = { "swist", 0.6, 0.7 } },
	bagno = { klik = { "plusk", 0.45, 1.1 }, tlo = { "plusk", 0.6, 0.6 } },
	dzungla = { klik = { "brzdek", 0.3, 1.0 }, tlo = { "czar", 0.55, 0.9 } },
	pustynia = { klik = { "huk", 0.22, 1.5 }, tlo = { "huk", 0.5, 0.7 } },
	gory = { klik = { "brzdek", 0.25, 1.6 }, tlo = { "huk", 0.55, 0.6 } },
	lodowiec = { klik = { "brzdek", 0.28, 1.35 }, tlo = { "czar", 0.55, 1.3 } },
	premium = { klik = { "brzdek", 0.28, 1.7 }, tlo = { "czar", 0.55, 1.15 } },
}

------------------------------------------------------------------ drobiazgi
local function lerp(a: number, b: number, u: number): number
	return a + (b - a) * u
end
local function zacisk(x: number): number
	return math.clamp(x, 0, 1)
end
local function wyjscie(x: number): number
	return 1 - (1 - zacisk(x)) ^ 4
end
local function sprezyscie(x: number): number
	x = zacisk(x)
	return 1 + 2.9 * (x - 1) ^ 3 + 1.9 * (x - 1) ^ 2
end
local function los(a: number, b: number): number
	return a + (b - a) * math.random()
end
local function hex(h: string): Color3
	return Color3.fromHex(h)
end
local function v3(x: number, y: number, z: number): Vector3
	return Vector3.new(x, y, z)
end
local function obrot(x: number, y: number, z: number): CFrame -- stopnie
	return CFrame.Angles(math.rad(x), math.rad(y), math.rad(z))
end

------------------------------------------------------------------ klocki sceny
-- część: "kula" (elipsoida), "blok", "walec" (oś pionowa), "klin"; rozmiar w metrach
local function czesc(S: any, ksztalt: string, roz: Vector3, barwa: Color3, neon: boolean?): any
	local c: any = Instance.new(if ksztalt == "klin" then "WedgePart" else "Part")
	c.Name = "ScenaKrainy"
	c.Anchored, c.CanCollide, c.CanTouch, c.CanQuery, c.CastShadow = true, false, false, false, false
	c.Material = if neon then Enum.Material.Neon else Enum.Material.SmoothPlastic
	c.Color = barwa
	c.Transparency = 1
	if ksztalt == "kula" then
		if math.abs(roz.X - roz.Y) < 0.001 and math.abs(roz.X - roz.Z) < 0.001 then
			c.Shape = Enum.PartType.Ball
		else
			local m = Instance.new("SpecialMesh") -- Ball nie umie elipsoidy
			m.MeshType = Enum.MeshType.Sphere
			m.Parent = c
		end
	elseif ksztalt == "walec" then
		c.Shape = Enum.PartType.Cylinder
	end
	c.Size = v3(0.05, 0.05, 0.05)
	c.Parent = S.f
	S.ile += 1
	return c
end

--[[ grupa: kilka brył rosnących razem ze swojej stopy. opc: czas (wyrastanie), zwloka (po odsłonie), pochyl (ile bierze ze
	wspólnego pochylenia: + na zewnątrz), kolysz (lekkie kiwanie), wysuw (wyjeżdża spod ziemi o tyle metrów zamiast rosnąć),
	opusc (o ile metrów zniża się, gdy pet stanie na ziemi pod kartą), buja i wznos (bąble), kreci (obrót wokół osi patrzenia, rad/s), kat0 i kat1 (rozchylanie, np. płatki lilii) ]]
local function grupa(S: any, poz: Vector3, opc: any?): any
	local o = opc or {}
	local od = v3(poz.X, 0, poz.Z)
	local rozm = o.rozm or 1
	if S.wiele and not S.tlo then -- jajka co 4,6 m: to, co rośnie wokół gniazda, jest ciaśniejsze i mniejsze (licząc od podstawy −0,3 m)
		poz = v3(poz.X * 0.76, (poz.Y + 0.3) * S.rz - 0.3, poz.Z)
		rozm *= S.rz
	end
	local g = { p = poz * S.s, obr = o.obr or CFrame.identity, b = {}, czas = o.czas or 0.42, zwloka = o.zwloka or 0,
		pochyl = o.pochyl or 0, kolysz = if S.wiele then 0 else (o.kolysz or 0), wysuw = o.wysuw, buja = o.buja or 0, wznos = o.wznos or 0,
		kreci = o.kreci or 0, opusc = o.opusc or 0, kat0 = math.rad(o.kat0 or 0), kat1 = math.rad(o.kat1 or 0), faza = #S.grupy * 1.7, rozm = rozm, rozmCel = rozm,
		os = if od.Magnitude > 0.05 then Vector3.yAxis:Cross(od).Unit else Vector3.xAxis, k = 0, stan = nil }
	table.insert(S.grupy, g)
	return g
end

-- bryła w grupie; poz względem stopy grupy
local function dodaj(S: any, g: any, ksztalt: string, roz: Vector3, poz: Vector3, barwa: Color3, obr: CFrame?, opc: any?): any
	local o = opc or {}
	local c = czesc(S, ksztalt, roz, barwa, o.neon)
	local r = obr or CFrame.identity
	if ksztalt == "walec" then -- walec Robloxa leży wzdłuż X
		roz, r = v3(roz.Y, roz.X, roz.Z), r * CFrame.Angles(0, 0, PI / 2)
	end
	table.insert(g.b, { c = c, roz = roz * S.s, p = poz * S.s, r = r, prz = o.prz or 0 })
	if o.swieci then -- od czwartego etapu przechodzi w kolor rzadkości
		table.insert(S.swiecace, { c = c, baza = barwa, moc = o.moc or 0.85 })
	end
	return c
end

-- odcinek łodygi od A do B jako wydłużona kula
local function odcinek(S: any, g: any, A: Vector3, B: Vector3, gr: number, barwa: Color3)
	dodaj(S, g, "kula", v3(gr, gr, (B - A).Magnitude * 1.35), (A + B) / 2, barwa, CFrame.lookAt((A + B) / 2, B).Rotation)
end

local function pokaz(g: any, t: number)
	if not g.od then
		g.od = t
		g.znik = nil
	end
end

local function schowaj(g: any, t: number, czas: number?)
	if g.od and not g.znik then
		g.znik, g.czasZ = t, czas or 0.35
	end
end

local function krokGrupy(S: any, g: any, root: CFrame, t: number, dt: number)
	if not g.od then
		return
	end
	local u = (t - g.od) / g.czas
	local k = if u <= 0 then 0 else sprezyscie(u)
	if g.znik then
		k *= 1 - zacisk((t - g.znik) / g.czasZ) ^ 2
	end
	if k <= 0.02 then
		if g.stan then
			for _, b in g.b do
				b.c.Transparency = 1
			end
			g.stan = nil
		end
		if g.znik and t > g.znik then
			g.od, g.znik = nil, nil
		end
		return
	end
	g.rozm = lerp(g.rozm, g.rozmCel, 1 - math.exp(-9 * dt))
	-- kliknięcie: wszystko, co już stoi, podskakuje razem z jajkiem
	local q = t - S.klikT
	local imp = if q > 0 and q < 0.7 and u > 1 then math.exp(-q * 7) * math.sin(q * 24) * 0.09 else 0
	local kat = S.wych * g.pochyl + g.kolysz * math.sin(t * 1.9 + g.faza)
	if g.kat1 ~= g.kat0 then
		kat += lerp(g.kat0, g.kat1, sprezyscie(u * 0.75))
	end
	local dy = g.buja * math.sin(t * 1.8 + g.faza) * S.s + g.wznos * math.max(0, t - g.od) * S.s
	if g.opusc > 0 and S.siadT then
		local q2 = zacisk((t - S.siadT) / 0.75)
		dy -= g.opusc * q2 * q2 * (3 - 2 * q2) * S.s
	end
	local kr = if g.kreci ~= 0 then g.kreci * (t - g.od) + 0.9 * (1 - wyjscie(u * 0.6)) else 0
	local sk = k * g.rozm * (1 + imp)
	if g.wysuw then
		dy -= g.wysuw * (1 - k) * S.s
		sk = g.rozm
	end
	local suma = sk + kat * 1.37 + dy * 0.71 + kr * 0.31
	if g.stan and math.abs(suma - g.stan) < 0.0006 then
		return -- stoi bez ruchu
	end
	local cf = root * CFrame.new(g.p + v3(0, dy, 0)) * CFrame.fromAxisAngle(g.os, kat) * g.obr
	if kr ~= 0 then
		cf *= CFrame.Angles(0, 0, kr)
	end
	for _, b in g.b do
		b.c.Size = b.roz * sk
		b.c.CFrame = cf * CFrame.new(b.p * sk) * b.r
		if not g.stan then
			b.c.Transparency = b.prz
		end
	end
	g.stan = suma
end

-- okruchy: pula brył rzucanych przy wybuchu (liście, krople, płatki, bryłki lodu)
local function okruchy(S: any, nazwa: string, ile: number, w: any)
	local l = S.okr[nazwa] or {}
	S.okr[nazwa] = l
	for i = 1, ile do
		local r = w.roz * los(0.75, 1.25)
		table.insert(l, { c = czesc(S, w.ksztalt or "kula", r, hex(w.barwy[(i - 1) % #w.barwy + 1]), w.neon), roz = r * S.s, prz = w.prz or 0 })
	end
end

-- w: v (na boki), g (w górę), graw, opor, zyje, r (promień startu), plask (rozpłaszcza się na ziemi)
local function rozrzut(S: any, nazwa: string, t: number, w: any)
	local l, root, s = S.okr[nazwa] or {}, S.j.korzen.CFrame, S.s
	for i, o in l do
		local a = i / #l * 2 * PI + los(-0.25, 0.25)
		local v, r = los(w.v[1], w.v[2]), w.r or 0.9
		local start = o.start or v3(math.cos(a) * r, S.E + los(-0.7, 0.8), math.sin(a) * r)
		if o.start then
			a = math.atan2(start.Z, start.X)
		end
		o.poz = (root * CFrame.new(start * s)).Position
		local przod = if math.sin(a) < 0 then 0.35 else 1 -- w stronę kamery wolniej, żeby nic nie zasłoniło ekranu
		o.v = root:VectorToWorldSpace(v3(math.cos(a) * v, los(w.g[1], w.g[2]), math.sin(a) * v * przod) * s)
		o.obr = CFrame.Angles(los(0, 6), los(0, 6), los(0, 6))
		o.w = v3(los(-6, 6), los(-6, 6), los(-6, 6))
		o.t0, o.zyje, o.graw, o.opor, o.plask, o.lezy = t, los(w.zyje[1], w.zyje[2]), w.graw * s, w.opor or 0, w.plask, false
		o.c.Transparency = o.prz
	end
end

local function krokOkruchow(S: any, root: CFrame, t: number, dt: number)
	local dno = root.Position.Y + (GRUNT + 0.06) * S.s
	for _, l in S.okr do
		for _, o in l do
			if o.t0 then
				local w = t - o.t0
				local k = 1 - zacisk((w - o.zyje) / 0.35) ^ 2
				if k <= 0.02 then
					o.t0 = nil
					o.c.Transparency = 1
				else
					if not o.lezy then
						o.v = (o.v - v3(0, o.graw * dt, 0)) * math.exp(-o.opor * dt)
						o.poz += o.v * dt
						o.obr = CFrame.Angles(o.w.X * dt, o.w.Y * dt, o.w.Z * dt) * o.obr
						if o.poz.Y < dno and o.v.Y < 0 then
							o.lezy = true
							o.poz = v3(o.poz.X, dno, o.poz.Z)
							if o.plask then
								o.obr = CFrame.identity
							end
						end
					end
					o.c.Size = if o.lezy and o.plask then v3(o.roz.X * 1.7, o.roz.Y * 0.3, o.roz.Z * 1.7) * k else o.roz * k
					o.c.CFrame = CFrame.new(o.poz) * o.obr
				end
			end
		end
	end
end

------------------------------------------------------------------ wspólne kształty
-- kwiatek: trzy skrzyżowane elipsoidy (sześć płatków) i środek; płaszczyzna XZ, przodem w górę
local function kwiatek(S: any, g: any, sr: Vector3, d: number, barwa: Color3, obr: CFrame, srodek: Color3?)
	for i = 0, 2 do
		dodaj(S, g, "kula", v3(d, d * 0.2, d * 0.36), sr, barwa, obr * obrot(0, i * 60, 0))
	end
	dodaj(S, g, "kula", v3(1, 0.8, 1) * d * 0.32, sr + obr * v3(0, d * 0.1, 0), srodek or hex("FFE36A"), obr, { swieci = true })
end

-- drobne kwiatki, które wyskakują wokół gniazda przy każdej odsłonie, także dla Common
local MIEJSCA = { { 1.75, -1.05 }, { -1.8, -0.95 }, { 2.25, -0.1 }, { -2.3, 0.0 } }
local function kwiatkiWokol(S: any, barwy: { string }, d: number)
	for i, m in MIEJSCA do
		if not (S.wiele and i > 2) then
			local g = grupa(S, v3(m[1], 0.02, m[2]), { zwloka = 0.08 * i, kolysz = 0.04 })
			odcinek(S, g, v3(0, 0, 0), v3(0, 0.36, 0), 0.08, hex("3E9A45"))
			kwiatek(S, g, v3(0, 0.42, 0), d, hex(barwy[(i - 1) % #barwy + 1]), obrot(-38, 20 * i, 0))
			table.insert(S.final, g)
		end
	end
end

-- kryształ: słup obrócony o 45° i kostka na sztorc jako czubek
local function krysztal(S: any, g: any, stopa: Vector3, h: number, d: number, barwa: Color3, pochyl: CFrame, opc: any?)
	local r = pochyl * obrot(0, 45, 0)
	dodaj(S, g, "blok", v3(d, h * 0.8, d), stopa + pochyl * v3(0, h * 0.4, 0), barwa, r, opc)
	dodaj(S, g, "blok", v3(d, d, d) * 0.8, stopa + pochyl * v3(0, h * 0.8, 0), barwa:Lerp(BIEL, 0.25), r * obrot(45, 0, 35.26), opc)
end

local KRAINY: any = {}

------------------------------------------------------------------ LAS
-- pęd: wygięta do jajka łodyga z liśćmi i latarenką na końcu
local function ped(S: any, poz: Vector3, h: number, wygiecie: number)
	local LODYGA, LISC, LISC2 = hex("3E8E3A"), hex("7FD04A"), hex("4FAF45")
	local g = grupa(S, poz, { pochyl = 1, kolysz = 0.025, czas = 0.5 })
	local do_ = v3(-poz.X, 0, -poz.Z).Unit -- w stronę jajka
	local p, ile = v3(0, -0.15, 0), 4
	for i = 1, ile do
		local u = i / ile
		local n = v3(0, h * u, 0) + do_ * (wygiecie * u ^ 2.4)
		odcinek(S, g, p, n, lerp(0.36, 0.19, u), LODYGA)
		if i == 2 or i == 3 then
			local st = if i == 2 then 1 else -1
			-- liść przodem do widza, lekko w górę
			dodaj(S, g, "kula", v3(1.05, 0.56, 0.16), n + v3(st * 0.5, 0.16, -0.1), if i == 2 then LISC else LISC2, obrot(-18, 0, st * 26))
		end
		p = n
	end
	local zwis = p + do_ * 0.1 - v3(0, 0.2, 0)
	dodaj(S, g, "kula", v3(0.56, 0.26, 0.56), zwis + v3(0, 0.17, 0), LISC2)
	dodaj(S, g, "kula", v3(0.44, 0.5, 0.44), zwis - v3(0, 0.08, 0), hex("FFE05A"), nil, { neon = true, swieci = true })
	return g
end

local function grzyb(S: any, poz: Vector3, h: number, barwa: string)
	local g = grupa(S, poz, { pochyl = 0.5, czas = 0.36 })
	dodaj(S, g, "kula", v3(0.26, h, 0.26), v3(0, h * 0.4, 0), hex("FFF1DC"))
	dodaj(S, g, "kula", v3(0.72, 0.46, 0.72), v3(0, h * 0.86, 0), hex(barwa))
	dodaj(S, g, "kula", v3(0.18, 0.1, 0.18), v3(-0.13, h * 0.86 + 0.17, -0.2), BIEL)
	dodaj(S, g, "kula", v3(0.13, 0.08, 0.13), v3(0.18, h * 0.86 + 0.14, -0.2), BIEL)
	return g
end

KRAINY.las = function(S: any)
	S.kroki = {
		{ ped(S, v3(2.05, 0, 0.1), 1.5, 0.5), grzyb(S, v3(1.72, 0, -0.95), 0.5, "E8483F") },
		{ ped(S, v3(-2.05, 0, 0.15), 1.75, 0.55), grzyb(S, v3(-1.8, 0, -0.85), 0.62, "FF8A3C") },
		{ ped(S, v3(2.2, 0, 1.0), 2.6, 0.85) },
		{ ped(S, v3(-2.25, 0, 1.0), 2.9, 0.95), grzyb(S, v3(-2.45, 0, -0.1), 0.42, "E8483F") },
		{ ped(S, v3(1.35, 0, 1.75), 3.7, 1.0), ped(S, v3(-1.35, 0, 1.75), 3.85, 1.0) },
	}
	okruchy(S, "liscie", if S.wiele then 6 else 12, { roz = v3(0.85, 0.1, 0.46), barwy = { "7FD04A", "4FAF45", "B4E24E", "F2B53A" } })
	S.naBoom = function(t: number)
		rozrzut(S, "liscie", t, { v = { 4, 7 }, g = { 3, 6.5 }, graw = 5.5, opor = 1.1, zyje = { 1.1, 1.8 } })
	end
	S.naFinal = function()
		kwiatkiWokol(S, { "FF8FB8", "FFFFFF", "FFB03A", "B98CFF" }, 0.62)
		local m = S.miara({ 0, 0, 0.64, 0.88, 1.14 })
		if m <= 0 then
			return
		end
		local x, z = 0, 3.7
		local KORA, KORA2 = hex("9A6338"), hex("7E4E2C")
		local pien = grupa(S, v3(x, GRUNT, z), { czas = 0.55 })
		dodaj(S, pien, "kula", v3(2.4, 1.0, 1.9) * m, v3(0, 0.1, 0), KORA2)
		odcinek(S, pien, v3(0, 0, 0), v3(0.12, 2.6, 0) * m, 1.15 * m, KORA)
		odcinek(S, pien, v3(0.1, 2.1, 0) * m, v3(-1.25, 3.7, -0.1) * m, 0.55 * m, KORA)
		odcinek(S, pien, v3(0.1, 2.1, 0) * m, v3(1.35, 3.9, -0.1) * m, 0.55 * m, KORA2)
		table.insert(S.final, pien)
		-- korona w trzech wyskokach; różowa, bo zielona ginęła na tle lasu (Play 22.12)
		local KORONA = { { { -1.7, 4.3, 0, 2.7, "F2679F" }, { 1.8, 4.5, 0, 2.8, "E8558F" } }, { { 0, 5.2, 0.3, 3.5, "FF86B4" }, { -0.9, 3.9, -0.5, 1.9, "FFA9C9" } },
			{ { 1.0, 5.9, -0.2, 2.2, "FFB6D2" }, { -1.1, 5.9, -0.1, 2.0, "FFA9C9" } } }
		if not S.wiele then -- niskie boczne gałęzie: widać je obok karty peta
			table.insert(KORONA[1], { -3.1, 3.2, 0, 2.0, "FF86B4" })
			table.insert(KORONA[1], { 3.2, 3.4, 0, 2.1, "FF86B4" })
			table.insert(KORONA[2], { -3.5, 2.6, -0.4, 1.2, "FFB6D2" })
			table.insert(KORONA[2], { 3.7, 2.8, -0.4, 1.25, "FFB6D2" })
			odcinek(S, pien, v3(-0.9, 3.1, -0.1) * m, v3(-2.9, 3.1, -0.1) * m, 0.36 * m, KORA2)
			odcinek(S, pien, v3(1.0, 3.3, -0.1) * m, v3(3.0, 3.3, -0.1) * m, 0.36 * m, KORA)
		end
		for n, l in KORONA do
			local g = grupa(S, v3(x, GRUNT + 2.6 * m, z), { zwloka = 0.16 + 0.09 * n, czas = 0.5 })
			for _, b in l do
				dodaj(S, g, "kula", v3(b[4], b[4] * 0.82, b[4] * 0.8) * m, v3(b[1], b[2] - 2.6, b[3]) * m, hex(b[5]))
			end
			table.insert(S.final, g)
		end
		-- owoce w kolorze rzadkości, od strony widza
		local ow = grupa(S, v3(x, GRUNT + 4.6 * m, z - 1.35 * m), { zwloka = 0.55, czas = 0.4 })
		for _, b in { { -2.2, -0.5 }, { -1.1, 0.6 }, { 0.15, -0.35 }, { 1.0, 0.95 }, { 2.3, -0.2 }, { -0.35, 1.75 }, { 1.75, 0.5 } } do
			dodaj(S, ow, "kula", v3(0.42, 0.46, 0.42) * m, v3(b[1], b[2], 0) * m, S.kol, nil, { neon = true })
		end
		table.insert(S.final, ow)
	end
end

------------------------------------------------------------------ BAGNO
local function babel(S: any, poz: Vector3, d: number, opc: any?): any
	local o = opc or {}
	local g = grupa(S, poz, { buja = o.buja or 0.07, wznos = o.wznos, czas = 0.55, zwloka = o.zwloka })
	dodaj(S, g, "kula", v3(d, d, d), Vector3.zero, hex("A8F060"), nil, { prz = 0.42, swieci = true })
	dodaj(S, g, "kula", v3(d * 0.2, d * 0.32, d * 0.08), v3(-d * 0.2, d * 0.2, -d * 0.4), BIEL, obrot(24, 24, 30), { prz = 0.05 })
	return g
end

KRAINY.bagno = function(S: any)
	local SZLAM, SZLAM2, JASNY = hex("7FD63E"), hex("5CB332"), hex("B2F06A")
	local kaluza = grupa(S, v3(0, 0.0, 0), { czas = 0.6, rozm = 0.6 })
	dodaj(S, kaluza, "kula", v3(5.0, 0.42, 4.6), v3(0, 0, 0), SZLAM)
	local function kopiec(x: number, z: number, d: number, h: number): any
		local g = grupa(S, v3(x, 0, z), { czas = 0.5, pochyl = 0.3, buja = if S.wiele then 0 else 0.02 })
		dodaj(S, g, "kula", v3(d, h, d * 0.9), v3(0, h * 0.12, 0), SZLAM2)
		dodaj(S, g, "kula", v3(d * 0.6, h * 0.8, d * 0.5), v3(d * 0.2, h * 0.36, -d * 0.12), SZLAM)
		dodaj(S, g, "kula", v3(d * 0.2, h * 0.12, d * 0.12), v3(d * 0.12, h * 0.74, -d * 0.2), JASNY)
		return g
	end
	S.kroki = {
		{ kaluza, babel(S, v3(2.35, 0.85, -0.5), 0.95), kopiec(2.05, 0.55, 1.1, 0.8) },
		{ babel(S, v3(-2.4, 0.95, -0.45), 1.05), kopiec(-2.1, 0.6, 1.2, 0.9) },
		{ babel(S, v3(2.4, 2.3, 0.4), 1.2), kopiec(1.6, -1.15, 0.8, 0.6) },
		{ babel(S, v3(-2.45, 2.55, 0.4), 1.3), kopiec(-1.65, -1.1, 0.9, 0.62) },
		{ babel(S, v3(1.55, 3.65, 0.6), 1.1), babel(S, v3(-1.3, 3.95, 0.7), 0.9) },
	}
	local bable = { S.kroki[1][2], S.kroki[2][1], S.kroki[3][1], S.kroki[4][1], S.kroki[5][1], S.kroki[5][2] }
	S.naKlik = function(p: number)
		kaluza.rozmCel = S.rz * (0.6 + 0.09 * p)
	end
	-- wielki bąbel połyka jajko przy ładowaniu; małe bąble wpadają w niego po kolei
	local wielki = czesc(S, "kula", v3(1, 1.02, 1), hex("A8F060"))
	local blik = czesc(S, "kula", v3(0.2, 0.3, 0.1), BIEL)
	local korona, ileK = {}, if S.wiele then 8 else 13
	for i = 1, ileK do
		korona[i] = czesc(S, "kula", v3(0.4, 0.5, 0.4), if i % 3 == 0 then JASNY else SZLAM)
	end
	S.naLaduj = function(u: number, t: number)
		for i, g in bable do
			if u > 0.1 * i then
				schowaj(g, t, 0.14)
			end
		end
	end
	S.wlasne = function(root: CFrame, t: number)
		local s = S.s
		local d, prz = 0, 1
		if S.boomT then
			local u = (t - S.boomT) / 0.12
			d, prz = lerp(4.0, 5.4, zacisk(u)), lerp(0.4, 1, zacisk(u))
		elseif S.ciasno > 0 then
			d, prz = lerp(1.6, 4.0, wyjscie(S.ciasno * 1.15)), lerp(0.75, 0.5, S.ciasno)
		end
		if prz < 0.99 then
			local f = 0.045 * math.sin(t * 21)
			wielki.Size = v3(d * (1 + f), d * (1.04 - f), d * (1 + f)) * s
			wielki.CFrame = root * CFrame.new(0, S.E * s, 0)
			wielki.Color = hex("A8F060"):Lerp(S.kol, 0.75 * S.barwaU)
			blik.Size = v3(d * 0.13, d * 0.24, d * 0.06) * s
			blik.CFrame = root * CFrame.new(v3(-0.27 * d, S.E + 0.27 * d, -0.33 * d) * s) * obrot(30, 30, 34)
		end
		wielki.Transparency, blik.Transparency = prz, if prz < 0.9 then 0.1 else 1
		-- korona wody: krople po paraboli, wydłużone w locie
		local w = if S.boomT then (t - S.boomT) / 0.85 else 2
		for i, c in korona do
			if w > 0 and w < 1 then
				local a = i / ileK * 2 * PI
				local wys = (if i % 2 == 0 then 3.3 else 2.4) * 4 * w * (1 - w)
				local r, pr = lerp(1.3, 3.5, w), math.abs(1 - 2 * w)
				local k = 1 - w ^ 4
				c.Size = v3(0.5, 0.5 + 0.8 * pr, 0.5) * k * s
				c.CFrame = root * CFrame.new(v3(math.cos(a) * r, 0.2 + wys, math.sin(a) * r) * s) * CFrame.Angles(0, -a, 0) * CFrame.Angles(0, 0, -0.5 * (if w < 0.5 then 1 else -1) * pr)
				c.Transparency = 0
			elseif c.Transparency < 1 then
				c.Transparency = 1
			end
		end
	end
	okruchy(S, "krople", if S.wiele then 6 else 12, { roz = v3(0.36, 0.36, 0.36), barwy = { "7FD63E", "B2F06A", "5CB332" } })
	S.naBoom = function(t: number)
		rozrzut(S, "krople", t, { v = { 3, 7 }, g = { 4, 8 }, graw = 13, zyje = { 0.9, 1.5 }, plask = true })
	end
	S.naFinal = function()
		-- lilia rozchyla się pod petem: im rzadszy, tym więcej i dłuższych płatków
		local m = S.miara({ 0.72, 0.8, 0.98, 1.22, 1.45 })
		local R1, R2, B = hex("FF7FBE"), hex("FFB3DA"), hex("FFE3F1")
		local function wieniec(ile: number, dl: number, szer: number, r: number, kat: number, barwa: Color3, zw: number, tyl: boolean?)
			for i = 1, ile do
				local a = if tyl then lerp(-68, 68, (i - 1) / (ile - 1)) else (i + 0.5) / ile * 360
				local k = math.rad(a)
				local g = grupa(S, v3(math.sin(k) * r, 0.15, math.cos(k) * r), { zwloka = zw + 0.02 * i, czas = 0.6, kat0 = -6, kat1 = kat, obr = obrot(0, a, 0) })
				dodaj(S, g, "kula", v3(szer, dl, 0.2), v3(0, dl * 0.46, 0), barwa)
				dodaj(S, g, "kula", v3(szer * 0.46, dl * 0.62, 0.2), v3(0, dl * 0.4, -0.05), barwa:Lerp(BIEL, 0.45))
				table.insert(S.final, g)
			end
		end
		if S.ranga >= 4 and not S.wiele then
			wieniec(7, 5.2, 1.75, 1.8, 24, R1, 0.12, true)
		end
		wieniec(if S.ranga >= 3 then 8 else 6, 1.75 * m, 0.95 * m, 1.35, 56, R1, 0, false)
		if S.ranga >= 3 then
			wieniec(6, 1.35 * m, 0.8 * m, 1.15, 34, R2, 0.1, false)
		end
		for i = 1, if S.ranga >= 2 and not S.wiele then 1 + S.ranga else 0 do
			local g = babel(S, v3((if i % 2 == 0 then 1 else -1) * (1.9 + 0.5 * i), 0.6 + 0.5 * i, 1.4 + 0.4 * i), 0.5 + 0.13 * i, { wznos = 0.28, buja = 0.1, zwloka = 0.12 * i })
			table.insert(S.final, g)
		end
	end
end

------------------------------------------------------------------ DŻUNGLA
-- promień skorupy co 1/12 wysokości (zmierzony z siatki jajka) — pnącze leży na jajku, a nie w nim
local PROFIL = { 0.434, 0.71, 0.852, 0.927, 0.968, 0.976, 0.974, 0.949, 0.898, 0.815, 0.707, 0.56, 0.32 }
local function naSkorupie(h: number, kat: number, luz: number): Vector3 -- h 0–1, kąt od przodu; y od dna jajka
	local x = math.clamp(h, 0, 1) * 12
	local i = math.min(11, math.floor(x))
	local r = lerp(PROFIL[i + 1], PROFIL[i + 2], x - i) + luz
	local a = math.rad(kat)
	return v3(math.sin(a) * r, h * 2.7, -math.cos(a) * r)
end

KRAINY.dzungla = function(S: any)
	local PN, PN2 = hex("2F8A3E"), hex("4FB348")
	local BARWY = { "FF5FB2", "FF9632", "FFD23C", "B26BFF", "FF5FB2" }
	-- wysokość i kąt pięciu kwiatów; pnącze przechodzi przez nie po spirali
	local WEZLY = { { 0.04, -390 }, { 0.27, 30 }, { 0.42, 330 }, { 0.62, 750 }, { 0.77, 1050 }, { 0.97, 1440 } }
	S.pnacze, S.kwiaty = {}, {}
	local nr, poprz = 0, nil
	for w = 1, #WEZLY - 1 do
		local A, B = WEZLY[w], WEZLY[w + 1]
		local n = math.ceil((B[2] - A[2]) / 27)
		for i = 0, n - 1 do
			local u = i / n
			local kat, h = lerp(A[2], B[2], u), lerp(A[1], B[1], u)
			local p = naSkorupie(h, kat, 0.05)
			if poprz and (p.Z < 0.3 or poprz.Z < 0.3) then -- tył jajka jest niewidoczny
				nr += 1
				local gr = lerp(0.2, 0.13, h)
				table.insert(S.pnacze, { c = czesc(S, "kula", v3(gr, gr, 0.5), if nr % 2 == 0 then PN else PN2), roz = v3(gr, gr, (p - poprz).Magnitude * 1.4),
					cf = CFrame.lookAt((p + poprz) / 2, p), prog = (w - 1 + u) / 5 })
				if nr % 5 == 0 and p.Z < 0 then
					local q = naSkorupie(h + 0.045, kat, 0.12)
					table.insert(S.pnacze, { c = czesc(S, "kula", v3(0.36, 0.08, 0.2), hex("7FD04A")), roz = v3(0.4, 0.09, 0.22),
						cf = CFrame.lookAt(q, q + v3(q.X, 0, q.Z)) * obrot(70, 0, if nr % 10 == 0 then 35 else -35), prog = (w - 1 + u) / 5 })
				end
			end
			poprz = p
		end
		if w <= 5 then -- kwiat na końcu odcinka
			local h, kat = B[1], if w == 5 then 0 else B[2]
			local p = naSkorupie(h, kat, 0.08)
			local d = lerp(0.62, 0.86, w / 5)
			local cf = if w == 5 then CFrame.new(0, 2.76, -0.1) * obrot(-18, 0, 0) else CFrame.lookAt(p, p + v3(p.X, 0.12, p.Z)) * obrot(-90, 0, 0)
			local k = { cf = cf, b = {}, t0 = nil }
			for i = 0, 2 do
				table.insert(k.b, { c = czesc(S, "kula", v3(d, 0.1, 0.3), hex(BARWY[w])), roz = v3(d, d * 0.2, d * 0.38), cf = obrot(0, i * 60, 0) })
			end
			local sr = czesc(S, "kula", v3(0.2, 0.18, 0.2), hex(if w == 3 then "FF7A3C" else "FFE36A"))
			table.insert(k.b, { c = sr, roz = v3(1, 0.8, 1) * d * 0.34, cf = CFrame.new(0, d * 0.1, 0) })
			table.insert(S.swiecace, { c = sr, baza = sr.Color })
			S.kwiaty[w] = k
		end
	end
	-- wielkie liście za jajkiem od trzeciego kliknięcia
	local function lisc(x: number, z: number, h: number, kat: number, barwa: string): any
		local g = grupa(S, v3(x, 0, z), { pochyl = 0.8, kolysz = 0.03, czas = 0.5, opusc = 0.42 * h }) -- liście schodzą, żeby odsłonić kwiat
		dodaj(S, g, "kula", v3(1.25, h, 0.16), v3(0, h * 0.47, 0), hex(barwa), obrot(0, 0, kat))
		dodaj(S, g, "kula", v3(0.13, h * 0.9, 0.1), v3(0, h * 0.47, -0.08), hex("B6EE6A"), obrot(0, 0, kat))
		return g
	end
	S.kroki = { {}, { lisc(2.0, 0.9, 2.1, -22, "2F9A4A") }, { lisc(-2.0, 0.9, 2.4, 22, "2F9A4A") }, { lisc(1.5, 1.6, 3.5, -14, "3FB154") }, { lisc(-1.5, 1.6, 3.8, 14, "3FB154"), lisc(0, 1.9, 4.3, 0, "2F8A3E") } }
	S.wzrost = 0
	S.naKlik = function(p: number, t: number)
		for i = 1, p do
			if S.kwiaty[i] and not S.kwiaty[i].t0 then
				S.kwiaty[i].t0 = t + 0.16
			end
		end
	end
	S.wlasne = function(_root: CFrame, t: number, dt: number)
		local j, s = S.j, S.s
		if S.boomT or not j.cialo then
			if not S.zerwane then
				S.zerwane = true
				for _, b in S.pnacze do
					b.c.Transparency = 1
				end
				for _, k in S.kwiaty do
					for _, b in k.b do
						b.c.Transparency = 1
					end
				end
			end
			return
		end
		S.wzrost = lerp(S.wzrost, S.poziom / 5, 1 - math.exp(-7 * dt))
		local bok, pion = j.bok or 1, j.pion or 1
		local roz = 1 + 0.75 * (j.roz or 0) -- pękająca skorupa rozpycha pnącze
		local function miejsce(cf: CFrame): CFrame
			return j.cialo * CFrame.new(cf.Position.X * bok * roz * s, cf.Position.Y * pion * s, cf.Position.Z * bok * roz * s) * cf.Rotation
		end
		for _, b in S.pnacze do
			local k = zacisk((S.wzrost - b.prog) * 14)
			if k > 0.02 then
				b.c.Size = b.roz * k * s
				b.c.CFrame = miejsce(b.cf)
				b.c.Transparency = 0
			end
		end
		for i, k in S.kwiaty do
			local u = if k.t0 then sprezyscie((t - k.t0) / 0.4) else 0
			if u > 0.02 then
				local q = t - S.klikT
				u *= 1 + (if q > 0 and q < 0.6 then 0.22 * math.exp(-q * 7) * math.sin(q * 22) else 0) + 0.12 * S.ciasno * math.sin(t * 34 + i)
				local cf = miejsce(k.cf) * CFrame.Angles(0, 0.25 * math.sin(t * 1.4 + i), 0)
				for _, b in k.b do
					b.c.Size = b.roz * u * s
					b.c.CFrame = cf * CFrame.new(b.cf.Position * u * s) * b.cf.Rotation
					b.c.Transparency = 0
				end
			end
		end
	end
	okruchy(S, "platki", if S.wiele then 8 else 18, { roz = v3(0.52, 0.1, 0.32), barwy = { "FF5FB2", "FF9632", "FFD23C", "46C8FF", "B26BFF" } })
	okruchy(S, "wasy", if S.wiele then 3 else 7, { roz = v3(0.18, 0.18, 0.8), barwy = { "2F8A3E", "4FB348" } })
	S.naBoom = function(t: number)
		rozrzut(S, "platki", t, { v = { 3.5, 7.5 }, g = { 3.5, 7 }, graw = 4.5, opor = 1.3, zyje = { 1.2, 2.1 } })
		rozrzut(S, "wasy", t, { v = { 4, 7 }, g = { 3, 6 }, graw = 11, zyje = { 0.6, 1.0 } })
		schowaj(S.kroki[5][2], t, 0.3) -- środkowy liść zasłaniałby olbrzymi kwiat
	end
	S.naFinal = function()
		kwiatkiWokol(S, { "FF5FB2", "FFD23C", "46C8FF", "FF9632" }, 0.68)
		local m = S.miara({ 0, 0, 0.6, 0.82, 1.06 })
		if m <= 0 then
			return
		end
		-- olbrzymi kwiat jak aureola za petem
		local y, z = 3.2, 2.7
		local lod = grupa(S, v3(0, GRUNT, z + 0.5), { czas = 0.45 })
		odcinek(S, lod, v3(0, 0, 0), v3(0, y - GRUNT, 0), 0.5 * m, hex("2F8A3E"))
		for i = -1, 1, 2 do
			dodaj(S, lod, "kula", v3(1.3, 3.4, 0.2) * m, v3(i * 1.35 * m, 1.5 * m, 0), hex("3FB154"), obrot(0, 0, -i * 42))
		end
		table.insert(S.final, lod)
		local function platki(ile: number, dl: number, szer: number, zz: number, barwa: string, kreci: number, zw: number, faza: number)
			local g = grupa(S, v3(0, y, z + zz), { czas = 0.6, zwloka = zw, kreci = kreci, opusc = 0.95 * m })
			for i = 1, ile do
				local a = (i + faza) / ile * 360
				local r = obrot(0, 0, a)
				dodaj(S, g, "kula", v3(szer, dl, 0.24) * m, r * v3(0, dl * 0.56 * m, 0), hex(barwa), r * obrot(-10, 0, 0))
			end
			table.insert(S.final, g)
			return g
		end
		if S.ranga >= 4 then
			platki(10, 3.5, 0.95, 0.3, "3FB154", -0.1, 0.1, 0.5)
		end
		platki(9, 2.6, 1.3, 0.1, "FF5FB2", 0.16, 0.16, 0)
		local sr = platki(9, 1.7, 0.85, -0.12, "FF9632", 0.16, 0.26, 0.5)
		dodaj(S, sr, "kula", v3(1.5, 1.5, 0.6) * m, v3(0, 0, -0.1), S.kol, nil, { neon = S.ranga >= 3 })
	end
end

------------------------------------------------------------------ PUSTYNIA
local function obelisk(S: any, x: number, z: number, h: number, d: number): any
	local g = grupa(S, v3(x, -0.3, z), { wysuw = h + 0.7, czas = 0.6, pochyl = 0.25 })
	dodaj(S, g, "blok", v3(d, h, d), v3(0, h / 2, 0), hex("D39A4A"))
	dodaj(S, g, "blok", v3(d * 1.35, 0.26, d * 1.35), v3(0, 0.13, 0), hex("A9702F"))
	dodaj(S, g, "blok", v3(d * 1.12, 0.16, d * 1.12), v3(0, h * 0.42, 0), hex("25BBAA"))
	dodaj(S, g, "blok", v3(d * 1.12, 0.12, d * 1.12), v3(0, h * 0.8, 0), hex("D9489B"))
	dodaj(S, g, "blok", v3(d * 1.3, 0.16, d * 1.3), v3(0, h, 0), hex("A9702F"))
	return g
end

KRAINY.pustynia = function(S: any)
	local PIACH, PIACH2, ZLOTO = hex("E6B45E"), hex("C98F3F"), hex("FFC02E")
	local function wydma(x: number, z: number, d: number, h: number): any
		local g = grupa(S, v3(x, -0.12, z), { czas = 0.5 })
		dodaj(S, g, "kula", v3(d, h, d * 0.8), Vector3.zero, PIACH)
		dodaj(S, g, "kula", v3(d * 0.6, h * 0.75, d * 0.5), v3(d * 0.32, -0.02, -d * 0.18), PIACH2)
		return g
	end
	local function zlotaKula(g: any, h: number)
		dodaj(S, g, "kula", v3(0.44, 0.44, 0.44), v3(0, h + 0.26, 0), ZLOTO, nil, { swieci = true })
	end
	local o1, o2 = obelisk(S, 2.2, -0.1, 1.5, 0.42), obelisk(S, -2.2, -0.05, 1.75, 0.42)
	local o3, o4 = obelisk(S, 2.25, 1.35, 3.6, 0.62), obelisk(S, -2.25, 1.35, 3.6, 0.62)
	zlotaKula(o1, 1.5)
	zlotaKula(o2, 1.75)
	-- brama: belka spina wysokie obeliski, na niej tarcza słońca
	local belka = grupa(S, v3(0, 3.42, 1.35), { czas = 0.42 })
	dodaj(S, belka, "blok", v3(5.6, 0.42, 0.8), Vector3.zero, hex("D39A4A"))
	dodaj(S, belka, "blok", v3(5.9, 0.16, 0.92), v3(0, 0.27, 0), hex("25BBAA"))
	dodaj(S, belka, "walec", v3(1.15, 0.2, 1.15), v3(0, 0.5, -0.42), ZLOTO, obrot(90, 0, 0), { swieci = true })
	dodaj(S, belka, "walec", v3(0.75, 0.24, 0.75), v3(0, 0.5, -0.44), hex("FFE08A"), obrot(90, 0, 0))
	S.kroki = {
		{ o1, wydma(1.75, -1.0, 1.3, 0.6) },
		{ o2, wydma(-1.8, -0.95, 1.4, 0.66) },
		{ o3, wydma(2.5, 0.6, 1.6, 0.9) },
		{ o4, wydma(-2.55, 0.65, 1.7, 0.95) },
		{ belka },
	}
	-- wir piasku: pierścienie jeden nad drugim, lejek szerszy u góry, i krążące bryłki
	local kregi, bryly = {}, {}
	for i = 1, if S.wiele then 4 else 6 do
		local p = czesc(S, "blok", v3(1, 0.04, 1), PIACH)
		local d = {}
		for n, sciana in { Enum.NormalId.Top, Enum.NormalId.Bottom } do
			local k = Instance.new("Decal")
			k.Texture, k.Face, k.Color3, k.Transparency = PIERSCIEN, sciana, if i % 2 == 0 then PIACH else PIACH2, 1
			k.Parent = p
			d[n] = k
		end
		kregi[i] = { p = p, d = d }
	end
	for i = 1, if S.wiele then 5 else 10 do
		local r = los(0.2, 0.36)
		bryly[i] = { c = czesc(S, if i % 3 == 0 then "kula" else "blok", v3(r, r, r), if i % 4 == 0 then hex("25BBAA") else (if i % 2 == 0 then PIACH else PIACH2)), roz = r, f = los(0, 6), h = i / 10 }
	end
	S.wlasne = function(root: CFrame, t: number)
		local s, u = S.s, S.ciasno
		local b = if S.boomT then zacisk((t - S.boomT) / 0.45) else 0
		local widac = if S.boomT then 1 - b else zacisk(u * 3)
		S.wir = (S.wir or 0) + (S.dt or 0) * (4 + 9 * u)
		for i, k in kregi do
			local h = i / #kregi
			local prz = 1 - 0.85 * widac * zacisk(u * 7 - i + 1)
			if prz < 0.98 or k.d[1].Transparency < 0.98 then
				local d = (lerp(2.4, 4.6, h) * lerp(1.15, 0.9, u) + 5 * wyjscie(b)) * s
				k.p.Size = v3(d, 0.04, d)
				k.p.CFrame = root * CFrame.new(v3(0.14 * math.sin(S.wir * 0.7 + i), -0.1 + 3.5 * h + 0.6 * b, 0.14 * math.cos(S.wir * 0.7 + i)) * s)
					* CFrame.Angles(0.16 * math.sin(S.wir + i * 1.3), S.wir, 0.16 * math.cos(S.wir + i * 1.3))
				for _, n in k.d do
					n.Transparency = prz
				end
			end
		end
		for i, k in bryly do
			local w = widac * zacisk(u * 4 - k.h * 2)
			if w > 0.05 then
				local a, h = S.wir * (1.1 - 0.35 * k.h) + k.f, (k.h + t * 0.35) % 1
				local r = lerp(1.35, 2.25, h) + 3 * wyjscie(b)
				k.c.Size = v3(k.roz, k.roz, k.roz) * w * s
				k.c.CFrame = root * CFrame.new(v3(math.cos(a) * r, 0.1 + 3.3 * h, math.sin(a) * r) * s) * CFrame.Angles(a, i, a * 1.3)
				k.c.Transparency = 0
			elseif k.c.Transparency < 1 then
				k.c.Transparency = 1
			end
		end
	end
	okruchy(S, "piach", if S.wiele then 8 else 16, { roz = v3(0.34, 0.34, 0.34), barwy = { "E6B45E", "C98F3F", "FFC02E" } })
	S.naBoom = function(t: number)
		rozrzut(S, "piach", t, { v = { 3, 7 }, g = { 5, 9 }, graw = 13, zyje = { 0.8, 1.3 }, plask = true })
		for i, g in { belka, o3, o4 } do -- brama zapada się w piasek i odsłania piramidę
			schowaj(g, t + 0.25 * i, 0.45)
		end
	end
	S.naFinal = function()
		-- skarb: klejnoty i złoto wyskakują z piasku także przy zwykłym pecie
		for i, m in MIEJSCA do
			if not (S.wiele and i > 2) then
				local g = grupa(S, v3(m[1] * 1.02, 0.0, m[2]), { zwloka = 0.08 * i })
				dodaj(S, g, "blok", v3(0.36, 0.36, 0.36), v3(0, 0.3, 0), hex(({ "25BBAA", "D9489B", "3F8CFF", "25BBAA" })[i]), obrot(45, 20, 35.26))
				dodaj(S, g, "walec", v3(0.46, 0.1, 0.46), v3(0.34, 0.12, -0.14), ZLOTO, obrot(18, 0, 12))
				dodaj(S, g, "walec", v3(0.4, 0.1, 0.4), v3(-0.3, 0.1, -0.1), ZLOTO, obrot(-14, 0, -16))
				table.insert(S.final, g)
			end
		end
		local m = S.miara({ 0, 0, 0.66, 0.88, 1.1 })
		if m <= 0 then
			return
		end
		local szczyt = 0
		if S.ranga >= 3 then -- schodkowa piramida (płaska z tyłu, żeby nie weszła w mapę)
			local ile = if S.ranga >= 4 then 5 else 4
			for i = 1, ile do
				local szer = lerp(8.6, 2.2, (i - 1) / (ile - 1)) * m
				local hs = 0.72 * m
				local g = grupa(S, v3(0, GRUNT + (i - 1) * hs, 4.6), { zwloka = 0.07 * (i - 1), czas = 0.42, wysuw = 1.4 })
				dodaj(S, g, "blok", v3(szer, hs, 2.4 - 0.3 * i), v3(0, hs / 2, 0), hex(if i % 2 == 0 then "3F5FDC" else "2A45B8")) -- lazuryt: piaskowa ginęła na tle mapy
				dodaj(S, g, "blok", v3(szer + 0.24, hs * 0.2, 2.6 - 0.3 * i), v3(0, hs * 0.92, 0), ZLOTO)
				table.insert(S.final, g)
			end
			szczyt = GRUNT + ile * 0.72 * m
		else
			szczyt = 1.6
		end
		-- słońce wschodzi nad piramidą: tarcza w kolorze rzadkości i zaokrąglone promienie
		local sl = grupa(S, v3(0, szczyt + 1.35 * m, 4.9), { zwloka = 0.34, czas = 0.7, wysuw = 3.4 * m, kreci = 0.22 })
		dodaj(S, sl, "walec", v3(2.5, 0.3, 2.5) * m, Vector3.zero, S.kol, obrot(90, 0, 0), { neon = true })
		dodaj(S, sl, "walec", v3(1.8, 0.4, 1.8) * m, Vector3.zero, S.kol:Lerp(BIEL, 0.35), obrot(90, 0, 0))
		for i = 1, 12 do
			local r = obrot(0, 0, i * 30)
			dodaj(S, sl, "kula", v3(0.42, if i % 2 == 0 then 0.95 else 0.7, 0.3) * m, r * v3(0, 1.75 * m, 0), if i % 2 == 0 then ZLOTO else hex("FF9A3C"), r)
		end
		table.insert(S.final, sl)
	end
end

------------------------------------------------------------------ GÓRY
local function kepaLodu(S: any, x: number, z: number, h: number): any
	local g = grupa(S, v3(x, -0.1, z), { pochyl = 0.9, czas = 0.36 })
	local st = if x >= 0 then 1 else -1
	-- barwy głębsze niż na podglądzie: światło mapy robiło z błękitu biel; najmniejszy kryształ bierze kolor rzadkości
	krysztal(S, g, Vector3.zero, h, 0.42 + 0.06 * h, hex("4FAEF5"), obrot(4, 0, -7 * st))
	krysztal(S, g, v3(0.36 * st, 0, -0.16), h * 0.62, 0.36, hex("86CCFB"), obrot(-10, 0, -24 * st), { swieci = true, moc = 1 })
	krysztal(S, g, v3(-0.32 * st, 0, -0.1), h * 0.48, 0.32, hex("2F8DE4"), obrot(-8, 0, 16 * st))
	return g
end

KRAINY.gory = function(S: any)
	local SNIEG, CIEN = hex("F3F9FF"), hex("CFE4F6")
	local function zaspa(x: number, z: number, d: number, h: number): any
		local g = grupa(S, v3(x, -0.05, z), { czas = 0.5 })
		dodaj(S, g, "kula", v3(d, h, d * 0.85), Vector3.zero, SNIEG)
		dodaj(S, g, "kula", v3(d * 0.6, h * 0.8, d * 0.55), v3(-d * 0.3, 0, -d * 0.12), CIEN)
		table.insert(S.zaspy, g)
		return g
	end
	S.zaspy = {}
	S.kroki = {
		{ kepaLodu(S, 2.1, 0.0, 1.5), zaspa(1.65, -1.1, 1.3, 0.8) },
		{ kepaLodu(S, -2.1, 0.05, 1.75), zaspa(-1.7, -1.05, 1.4, 0.85) },
		{ kepaLodu(S, 2.35, 1.0, 2.6), zaspa(2.4, 0.3, 1.6, 1.1) },
		{ kepaLodu(S, -2.4, 1.0, 2.9), zaspa(-2.45, 0.35, 1.7, 1.15) },
		{ kepaLodu(S, 1.2, 1.8, 3.8), kepaLodu(S, -1.2, 1.8, 4.1) },
	}
	S.naLaduj = function(u: number)
		for _, g in S.zaspy do
			g.rozmCel = S.rz * (1 + 0.45 * u)
		end
	end
	-- lawina: śnieżne kule toczą się we wszystkie strony i rosną
	local kule, ile = {}, if S.wiele then 8 else 14
	for i = 1, ile do
		kule[i] = { c = czesc(S, "kula", v3(1, 1, 1), if i % 3 == 0 then CIEN else SNIEG), a = i / ile * 2 * PI + los(-0.15, 0.15), d = los(0.85, 1.35), v = los(0.85, 1.15) }
	end
	S.wlasne = function(root: CFrame, t: number)
		local w = if S.boomT then (t - S.boomT) / 1.15 else -1
		for _, k in kule do
			local u = w * k.v
			if u > 0 and u < 1 then
				local r = lerp(1.2, if S.wiele then 3.4 else 6.8, 1 - (1 - u) ^ 2)
				local d = k.d * lerp(0.5, 1.15, zacisk(u * 1.6)) * (1 - zacisk((u - 0.72) / 0.28) ^ 2)
				local y = lerp(1.1, GRUNT + d * 0.4, zacisk(u * 2.4) ^ 2) + 0.5 * math.abs(math.sin(u * 9)) * (1 - u)
				k.c.Size = v3(d, d, d) * S.s
				k.c.CFrame = root * CFrame.new(v3(math.cos(k.a) * r, y, math.sin(k.a) * r) * S.s) * CFrame.Angles(u * 9, 0, u * 5)
				k.c.Transparency = 0
			elseif k.c.Transparency < 1 then
				k.c.Transparency = 1
			end
		end
	end
	okruchy(S, "lod", if S.wiele then 5 else 12, { ksztalt = "blok", roz = v3(0.22, 0.6, 0.22), barwy = { "4FAEF5", "86CCFB", "2F8DE4" } })
	S.naBoom = function(t: number)
		rozrzut(S, "lod", t, { v = { 4, 8 }, g = { 4, 8 }, graw = 13, zyje = { 0.7, 1.2 } })
		for i = 1, 2 do -- pierwsze kryształy pękają, tylne zostają za petem
			for _, g in S.kroki[i] do
				schowaj(g, t, 0.12)
			end
		end
	end
	S.naFinal = function()
		for i, m in MIEJSCA do
			if not (S.wiele and i > 2) then
				local g = grupa(S, v3(m[1], -0.05, m[2]), { zwloka = 0.07 * i, czas = 0.34 })
				krysztal(S, g, Vector3.zero, 0.75, 0.26, hex("8CD0FF"), obrot(-12, 0, -14 * math.sign(m[1])))
				krysztal(S, g, v3(0.2, 0, -0.1), 0.45, 0.2, hex("BDE7FF"), obrot(-16, 0, 18))
				table.insert(S.final, g)
			end
		end
		local m = S.miara({ 0, 0, 0.56, 0.72, 0.88 })
		if m <= 0 then
			return
		end
		-- szczyty: dwa kliny plecami do siebie i śnieżna czapa z zaokrąglonym brzegiem
		local function szczyt(x: number, z: number, h: number, szer: number, barwa: string, zw: number): any
			local g = grupa(S, v3(x * m, GRUNT, z), { zwloka = zw, czas = 0.6 })
			local H, W, D = h * m, szer * m, 1.5 * m
			local c = 0.42 -- wysokość czapy
			for i = -1, 1, 2 do
				dodaj(S, g, "klin", v3(D, H, W / 2), v3(i * W / 4, H / 2, 0), hex(barwa), obrot(0, -90 * i, 0))
				dodaj(S, g, "klin", v3(D * 1.12, H * c, W / 2 * c), v3(i * W / 4 * c, H * (1 - c / 2) + 0.05, 0), SNIEG, obrot(0, -90 * i, 0))
				dodaj(S, g, "kula", v3(W * 0.21, H * 0.15, D * 1.1), v3(i * W * 0.13, H * (1 - c), 0), SNIEG)
			end
			dodaj(S, g, "kula", v3(W * 0.18, H * 0.2, D * 1.1), v3(0, H * (1 - c) - 0.02, 0), SNIEG)
			table.insert(S.final, g)
			return g
		end
		local gl = szczyt(0, 4.4, 7.2, 6.0, "7C88AD", 0.1)
		if S.ranga >= 3 then
			szczyt(-3.5, 3.8, 4.8, 4.4, "8E9ABD", 0.02)
			szczyt(3.6, 3.8, 5.3, 4.6, "8E9ABD", 0.05)
		end
		if S.ranga >= 4 then
			szczyt(-6.4, 4.6, 3.6, 3.8, "7C88AD", 0.18)
			szczyt(6.5, 4.6, 3.9, 3.8, "7C88AD", 0.2)
		end
		-- flaga zdobywcy w kolorze rzadkości
		dodaj(S, gl, "walec", v3(0.12, 1.5, 0.12) * m, v3(0, 7.8, 0) * m, hex("8A5A34"))
		dodaj(S, gl, "blok", v3(1.15, 0.62, 0.1) * m, v3(0.6, 8.2, 0) * m, S.kol, obrot(0, 0, -6), { neon = S.ranga >= 3 })
	end
end

------------------------------------------------------------------ LODOWIEC (czeka na budowę krainy; w grze nie ma jeszcze jajka z tą krainą)
KRAINY.lodowiec = function(S: any)
	local BARWY = { "8ADCF2", "C3F0FF", "6CC4E8", "A9E8F8" }
	local RZ = { { 7, 2.1 }, { 7, 2.1 }, { 7, 2.0 }, { 6, 1.8 }, { 5, 1.4 } } -- igloo: ile bloków w rzędzie i promień
	S.okr.bloki = {}
	for n, r in RZ do
		S.kroki[n] = {}
		for i = 1, r[1] do
			local a = lerp(-112, 112, (i - 1) / (r[1] - 1)) + (if n % 2 == 0 then 8 else -4)
			local k = math.rad(a)
			local poz = v3(math.sin(k) * r[2], 0.05 + 0.68 * (n - 1), math.cos(k) * r[2])
			local g = grupa(S, poz, { czas = 0.34, pochyl = 0.5 })
			local roz = v3(1.12 * r[2] / 2.1, 0.62, 0.55)
			local barwa = hex(BARWY[(i + n) % 4 + 1])
			dodaj(S, g, "blok", roz, v3(0, 0.33, 0), barwa, obrot(if n == 5 then -28 else 0, a, 0), { prz = 0.12, swieci = (i + n) % 3 == 0 })
			table.insert(S.kroki[n], g)
			if (i + n) % 2 == 0 then
				table.insert(S.okr.bloki, { c = czesc(S, "blok", roz, barwa), roz = roz * S.s * 0.8, prz = 0.1, start = poz })
			end
		end
	end
	S.naBoom = function(t: number)
		for _, l in S.kroki do
			for _, g in l do
				schowaj(g, t, 0.05)
			end
		end
		rozrzut(S, "bloki", t, { v = { 4, 7.5 }, g = { 4, 8 }, graw = 12, zyje = { 0.9, 1.5 } })
	end
	local pasy = {}
	S.wlasne = function(root: CFrame, t: number)
		local s = S.s
		local u = if S.odsT then wyjscie((t - S.odsT - 0.15) / 0.9) else 0
		if S.zjazdT then
			u *= 1 - zacisk((t - S.zjazdT) / 0.35)
		end
		for _, p in pasy do
			p.w.Enabled = u > 0.02
			if u > 0.02 then
				local f = p.x * 0.75 + p.n * 1.9
				local h = p.h * u * (0.88 + 0.12 * math.sin(t * 1.3 + f * 1.7))
				local dol = root * CFrame.new(v3(p.x + 0.15 * math.sin(t * 0.8 + f), p.y + 0.35 * math.sin(t * 0.9 + f), p.z + 0.5 * math.sin(t * 0.7 + f)) * s)
				p.a0.WorldPosition = dol.Position
				p.a1.WorldPosition = (dol * CFrame.new(v3(0.25 * math.sin(t * 0.6 + f), h, 0) * s)).Position
			end
		end
	end
	S.naFinal = function()
		for i, m in MIEJSCA do
			local g = grupa(S, v3(m[1], -0.05, m[2]), { zwloka = 0.07 * i, czas = 0.34 })
			krysztal(S, g, Vector3.zero, 0.85, 0.28, hex("8ADCF2"), obrot(-12, 0, -14 * math.sign(m[1])))
			table.insert(S.final, g)
		end
		local m = S.miara({ 0, 0, 0.6, 0.8, 1.0 })
		if m <= 0 then
			return
		end
		-- zorza: pionowe wstęgi światła obok siebie; góra i dół rozpływają się, sąsiednie nachodzą na siebie
		local Z = { hex("3FF09A"), hex("3FC4FF"), hex("A86BFF"), S.kol }
		local kotwica = czesc(S, "blok", v3(0.1, 0.1, 0.1), BIEL)
		kotwica.CFrame = S.j.korzen.CFrame
		local ile = if S.wiele then 9 else 14
		for n = 1, if S.ranga >= 3 and not S.wiele then 2 else 1 do
			for i = 1, ile do
				local q = (i - 1) / (ile - 1)
				local b = q * 2.98
				local k = math.floor(b)
				local w = Instance.new("Beam")
				local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
				a0.Parent, a1.Parent = kotwica, kotwica
				w.Attachment0, w.Attachment1 = a0, a1
				w.FaceCamera, w.Segments, w.LightInfluence, w.LightEmission = true, 1, 0, 0.35
				w.Width0, w.Width1 = 0.75 * m * S.s, 1.05 * m * S.s
				w.Color = ColorSequence.new(Z[k + 1]:Lerp(Z[k + 2], b - k))
				w.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.14, 0.45), NumberSequenceKeypoint.new(0.45, 0.62),
					NumberSequenceKeypoint.new(1, 1) })
				w.Enabled = false
				w.Parent = kotwica
				table.insert(pasy, { w = w, a0 = a0, a1 = a1, x = lerp(-5, 5, q) * m, n = n, z = 3.2 + 0.9 * n, y = 0.2 + 1.3 * n * m,
					h = (3.9 + 0.6 * math.sin(i * 0.8 + n * 2)) * m * (0.55 + 0.45 * math.sin(PI * math.clamp(q, 0.08, 0.92))) })
			end
		end
	end
end

------------------------------------------------------------------ wołane ze scenki
function WS.nowa(j: any, f: Instance, w: any): any
	local rob = KRAINY[w.kraina]
	if not rob then
		return nil
	end
	local S: any = { j = j, f = f, s = j.skala, E = j.srodekY / j.skala, ranga = w.ranga or 0, kol = w.kol or BIEL, wiele = w.wiele or false,
		grupy = {}, kroki = {}, final = {}, okr = {}, swiecace = {}, ile = 0, poziom = 0, klikT = -10, ciasno = 0, wych = 0, vWych = 0, wychCel = 0,
		barwaU = 0, barwaCel = 0, barwaByla = 0, rz = if w.wiele then 0.86 else 1, tlo = false }
	-- wielkość tła za petem wg rzadkości; przy ×2 i ×3 tło mają tylko Epic i Legendary, mniejsze (jajka stoją co 4,6 m)
	S.miara = function(lista: { number }): number
		local m = lista[S.ranga + 1] or 0
		if S.wiele then
			return if S.ranga >= 3 then m * 0.6 else (if lista[1] > 0 then m * 0.85 else 0)
		end
		return m
	end
	rob(S)
	return S
end

function WS.klik(S: any, u: number, t: number)
	local cel = math.clamp(math.ceil(u * 5 - 0.01), 1, 5)
	S.klikT = t
	for p = S.poziom + 1, cel do
		for i, g in S.kroki[p] or {} do
			pokaz(g, t + 0.04 * (i - 1))
		end
	end
	S.poziom = math.max(S.poziom, cel)
	if S.naKlik then
		S.naKlik(S.poziom, t)
	end
end

local function final(S: any)
	if S.naFinal then
		local rob = S.naFinal
		S.naFinal = nil
		S.tlo = true
		rob()
		S.zTlem = S.miara({ 0, 0, 1, 1, 1 }) > 0 -- duże tło mają Rare i wyżej (przy ×2/×3 Epic i wyżej)
	end
end

-- 3: tło za petem budowane z wyprzedzeniem (nie w klatce wybuchu); 4: świecące części biorą kolor rzadkości
function WS.etap(S: any, nr: number)
	if nr >= 3 then
		final(S)
	end
	if nr >= 4 and S.ranga > 0 then
		S.barwaCel = 1
	end
end

function WS.laduj(S: any, u: number, t: number)
	S.ciasno = u
	S.wychCel = -0.17 * u
	if S.naLaduj then
		S.naLaduj(u, t)
	end
end

function WS.boom(S: any, t: number)
	final(S)
	S.boomT = t
	S.vWych, S.wychCel = 9, 0.2
	if S.naBoom then
		S.naBoom(t)
	end
end

function WS.odslona(S: any, t: number)
	S.odsT, S.wychCel = t, 0.08
	for _, g in S.final do
		pokaz(g, t + g.zwloka)
	end
end

-- pet stanął przed gniazdem, kamera schodzi za nim, a u góry kadru jest karta
function WS.siada(S: any, t: number)
	S.siadT = t
end

function WS.zjazd(S: any, t: number)
	S.zjazdT = t
	for i, g in S.grupy do
		if g.od and g.od > t then
			g.od = nil
		else
			schowaj(g, t + 0.006 * (i % 12), 0.3)
		end
	end
end

function WS.krok(S: any, t: number, dt: number)
	local root = S.j.korzen.CFrame
	S.dt = dt
	-- wspólne pochylenie: sprężyna (do jajka przy ładowaniu, na zewnątrz po wybuchu); drżenie tuż przed wybuchem
	local d = math.min(dt, 1 / 30)
	S.vWych += (-150 * (S.wych - S.wychCel) - 11 * S.vWych) * d
	S.wych += S.vWych * d
	if S.ciasno > 0 and not S.boomT then
		S.wych += 0.012 * S.ciasno * math.sin(t * 47)
	end
	if S.barwaCel > 0 and S.barwaU < 0.995 then
		S.barwaU = lerp(S.barwaU, S.barwaCel, 1 - math.exp(-4 * dt))
		if S.barwaU - S.barwaByla > 0.02 then
			S.barwaByla = S.barwaU
			for _, w in S.swiecace do
				w.c.Color = w.baza:Lerp(S.kol, (w.moc or 0.85) * S.barwaU)
			end
		end
	end
	for _, g in S.grupy do
		krokGrupy(S, g, root, t, dt)
	end
	krokOkruchow(S, root, t, dt)
	if S.wlasne then
		S.wlasne(root, t, dt)
	end
end

return WS
