--!native
--!optimize 2
-- OBROŃCY NA BOISKU: 1–3 koty z zieloną opaską. Jeden goni gracza z piłką i próbuje wślizgu, pozostali zachodzą mu drogę, ale nie podchodzą.
-- Wślizg zawsze zapowiada przysiad, znak nad głową i pas na murawie (ZAPOWIEDZ sekund). Kierunek jest wtedy już ustalony, więc skręt w bok go omija,
-- a po pudle obrońca leży chwilę bez ruchu.
--   local s = Obroncy.nowe(rodzic, strefa)                  strefa: id z Katalog.STREFY; koty budują się w tle
--   s:ustaw(t, dt, { p, v, pilka, ma }) → nil | { co = "wybita", v = Vector3 } | { co = "wykopana" }     wszystko w układzie boiska
--   s:reset()  s:pokaz(tak)  s:usun()
-- Część z logiką liczy na zwykłych liczbach i nie dotyka gry, więc test Crycket11/narzedzia/obroncy_test/uruchom.py uruchamia dokładnie ten kod.
local O = {}
local sin, cos, max, min, exp, abs, sqrt, pi = math.sin, math.cos, math.max, math.min, math.exp, math.abs, math.sqrt, math.pi

---------------------------------------------------------------- PARAMETRY (tu się stroi trudność; gracz bez butów biega 17, z najlepszymi 30,6)
-- goni: szybkość pościgu; zachodzi: szybkość pozostałych; zasieg: z jakiej odległości zaczyna wślizg; wslizg: szybkość wślizgu; slizg: ile trwa (s)
-- wyprzedza: 0 celuje w gracza tam, gdzie jest, 1 dokładnie tam, gdzie będzie; celuje: przez tyle z zapowiedzi jeszcze poprawia kierunek, potem jest on
-- zamrożony (im bliżej 0,45, tym trudniej uciec); przerwa: spokój między wślizgami całej drużyny (s); lezy: ile leży po pudle (s)
-- trafia: promień trafienia w piłkę lub w gracza; odstep: bliżej pozostali nie podchodzą; skret: jak szybko zmienia kierunek
O.PARAMETRY = {
	trawa = { ilu = 1, goni = 12.5, zachodzi = 10, zasieg = 8.0, wslizg = 20, slizg = 0.42, wyprzedza = 0.55, celuje = 0.24, przerwa = 2.4, lezy = 1.7, trafia = 1.35, odstep = 11, skret = 4.0 },
	pustynia = { ilu = 2, goni = 18.5, zachodzi = 15, zasieg = 10.0, wslizg = 31, slizg = 0.46, wyprzedza = 0.95, celuje = 0.33, przerwa = 1.1, lezy = 1.3, trafia = 1.6, odstep = 9.5, skret = 5.5 },
	candy = { ilu = 3, goni = 24.0, zachodzi = 21, zasieg = 12.0, wslizg = 42, slizg = 0.46, wyprzedza = 1.0, celuje = 0.38, przerwa = 0.55, lezy = 1.0, trafia = 1.75, odstep = 8.5, skret = 7.0 },
}
O.ZAPOWIEDZ = 0.45 -- tyle trwa przysiad ze znakiem
O.WSTAJE = 0.40
local DOTYK, SPOKOJ_DOTYK = 1.75, 0.9 -- lekki kontakt: odległość od obrońcy w biegu; po nim obrońca stoi tyle sekund
local LUZNA = 3.0 -- tyle sekund po wybiciu obrońcy walczą o luźną piłkę
local SZER, PRZOD, TYL = 26, -22, 58 -- boisko gracza (BoiskoDane i pętla gry)

---------------------------------------------------------------- LOGIKA: same liczby
-- stany: "patrol", "goni", "zachodzi", "znak" (zapowiedź), "wslizg", "lezy", "wstaje", "stoi" (po kontakcie), "bije" (wykop luźnej piłki), "cieszy"
local Lg = {}
Lg.__index = Lg
function O.logika(strefa, ilu, los)
	local P = O.PARAMETRY[strefa] or O.PARAMETRY.trawa
	local u = setmetatable({ P = P, koty = {}, los = los or math.random }, Lg)
	for i = 1, ilu or P.ilu do u.koty[i] = {} end
	u:reset()
	return u
end
function Lg:reset()
	local n = #self.koty
	for i, k in self.koty do
		k.nr = i
		k.dx, k.dz = if n == 1 then 0 else -13 + 26 * (i - 1) / (n - 1), if i % 2 == 1 then 4 else 12 -- miejsce patrolu
		k.x, k.z, k.vx, k.vz, k.kat = k.dx, k.dz, 0, 0, pi -- kat jak w pętli gry: 0 patrzy na bramkę (−Z)
		k.stan, k.od, k.sx, k.sz = "patrol", 0, 0, 1
	end
	self.t, self.wolne, self.kto, self.zmiana, self.luzna = 0, 1.2, nil, 0, 0
end
local function stan(k, t, s) k.stan, k.od = s, t end
local function dal(x, z) return sqrt(x * x + z * z) end
-- px, pz gracz; vx, vz jego prędkość; bx, by, bz piłka; ma: gracz prowadzi piłkę → nil | "wybita", vx, vy, vz | "wykopana"
function Lg:krok(dt, px, pz, vx, vz, bx, by, bz, ma)
	local P, koty = self.P, self.koty
	self.t += dt
	local t = self.t
	self.wolne -= dt
	self.luzna = if ma then 0 else self.luzna - dt
	local pred = dal(vx, vz)
	local w, wx, wy, wz
	local walka = ma or self.luzna > 0

	-- kto atakuje: ten, kto ma najbliżej do miejsca, w którym gracz będzie za pół sekundy; zmiana najwyżej co 0,4 s
	local kto = self.kto
	if kto and (kto.stan == "znak" or kto.stan == "wslizg") then
		-- zajęty wślizgiem
	elseif walka and (t >= self.zmiana or not kto) then
		self.zmiana = t + 0.4
		local cx, cz = if ma then px + 0.5 * vx else bx, if ma then pz + 0.5 * vz else bz
		local naj, nd = nil, 1e9
		for _, k in koty do
			if k.stan == "patrol" or k.stan == "goni" or k.stan == "zachodzi" then
				local d = dal(cx - k.x, cz - k.z) - (if k == kto then 2.5 else 0)
				if d < nd then naj, nd = k, d end
			end
		end
		kto = naj
	elseif not walka then
		kto = nil
	end
	self.kto = kto

	local strona = 0
	for _, k in koty do
		local e = t - k.od
		local s = k.stan
		local cx, cz, pr = nil, nil, 0 -- dokąd i jak szybko biegnie
		if s == "patrol" or s == "goni" or s == "zachodzi" then
			if not walka then
				if s ~= "patrol" then stan(k, t, "patrol") end
				cx, cz = k.dx + 5 * sin(t * 0.55 + k.nr * 2.1), k.dz + 3.5 * cos(t * 0.43 + k.nr * 1.3)
				pr = if dal(cx - k.x, cz - k.z) > 6 then 9 else 4
			elseif k == kto then
				if s ~= "goni" then stan(k, t, "goni") end
				if ma then
					local d = dal(bx - k.x, bz - k.z)
					local tt = min(0.8, d / (P.goni + 4)) * P.wyprzedza
					cx, cz, pr = bx + vx * tt, bz + vz * tt, P.goni
					if d < P.zasieg and self.wolne <= 0 then
						stan(k, t, "znak")
						k.sx, k.sz = (bx - k.x) / max(d, 0.1), (bz - k.z) / max(d, 0.1)
						kto = k
					end
				else -- luźna piłka
					cx, cz, pr = bx, bz, P.goni
					if dal(bx - k.x, bz - k.z) < 1.6 and by < 2.2 then stan(k, t, "bije") end
				end
			else -- zachodzi drogę: staje przed graczem, raz z jednej, raz z drugiej strony, i nie podchodzi bliżej niż `odstep`
				if s ~= "zachodzi" then stan(k, t, "zachodzi") end
				strona += 1
				local bok = if strona % 2 == 1 then 1 else -1
				local fx, fz = 0, -1
				if pred > 4 then fx, fz = vx / pred, vz / pred end
				cx, cz, pr = px + fx * 13 - fz * bok * 8, pz + fz * 13 + fx * bok * 8, P.zachodzi
				local d = dal(k.x - px, k.z - pz)
				if d < P.odstep then -- cofa się, żeby zawsze zostawała droga ucieczki
					cx, cz = k.x + (k.x - px) / max(d, 0.1) * 6, k.z + (k.z - pz) / max(d, 0.1) * 6
				end
				cx, cz = math.clamp(cx, -SZER + 4, SZER - 4), math.clamp(cz, PRZOD + 2, TYL - 5)
				if dal(cx - k.x, cz - k.z) < 1.2 then pr = 0 end
			end
			-- lekki kontakt w biegu: piłka odskakuje o kilka kroków w bok, a obrońca na chwilę staje
			if ma and not w and min(dal(px - k.x, pz - k.z), dal(bx - k.x, bz - k.z) + 0.35) < DOTYK then
				local fx, fz = vx, vz
				if pred < 2 then fx, fz = px - k.x, pz - k.z end
				local m = max(0.1, dal(fx, fz))
				fx, fz = fx / m, fz / m
				local bok = if (px - k.x) * -fz + (pz - k.z) * fx >= 0 then 1 else -1 -- od obrońcy
				if (px - fz * bok * 9 > SZER - 3) or (px - fz * bok * 9 < -SZER + 3) then bok = -bok end -- nie w bandę
				w, wx, wy, wz = "wybita", -fz * bok * 12 + fx * 3.5, 15, fx * bok * 12 + fz * 3.5
				stan(k, t, "stoi")
				self.luzna, self.wolne, self.zmiana, kto = LUZNA, max(self.wolne, 1.2), t + 0.5, nil
			end
		elseif s == "znak" then -- przysiad: hamuje, celuje, potem zamraża kierunek
			if e < P.celuje then
				local d = dal(bx - k.x, bz - k.z)
				local tt = (O.ZAPOWIEDZ - e + d / P.wslizg) * P.wyprzedza
				local ax, az = bx + vx * tt - k.x, bz + vz * tt - k.z
				local m = max(0.1, dal(ax, az))
				local x = 1 - exp(-dt * 14)
				k.sx, k.sz = k.sx + (ax / m - k.sx) * x, k.sz + (az / m - k.sz) * x
				m = max(0.01, dal(k.sx, k.sz))
				k.sx, k.sz = k.sx / m, k.sz / m
			end
			cx, cz, pr = k.x + k.sx, k.z + k.sz, P.goni * 0.25 * (1 - e / O.ZAPOWIEDZ)
			if not ma then
				stan(k, t, "patrol")
			elseif e >= O.ZAPOWIEDZ then
				stan(k, t, "wslizg")
			end
		elseif s == "wslizg" then
			local v = P.wslizg * (1 - 0.45 * min(1, e / P.slizg))
			k.vx, k.vz = k.sx * v, k.sz * v
			local gx, gz = k.x + k.sx * 1.3, k.z + k.sz * 1.3 -- stopy, którymi trafia
			if ma and not w and min(dal(bx - gx, bz - gz), dal(px - gx, pz - gz) + 0.15) < P.trafia then
				w = "wykopana"
				stan(k, t, "cieszy")
				self.wolne, kto, self.zmiana = P.przerwa + 1.5, nil, t + 1.2
			elseif e > P.slizg then
				stan(k, t, "lezy")
				self.wolne, kto = P.przerwa, nil
			end
		elseif s == "bije" then -- dopadł luźnej piłki: zamach i wykop
			if ma or dal(bx - k.x, bz - k.z) > 2.8 then
				stan(k, t, "patrol")
			elseif e > 0.22 then
				w = "wykopana"
				stan(k, t, "cieszy")
				self.wolne, self.luzna, kto = P.przerwa + 1.5, 0, nil
			end
		elseif s == "lezy" then
			if e > P.lezy then stan(k, t, "wstaje") end
		elseif s == "wstaje" then
			if e > O.WSTAJE then stan(k, t, "patrol") end
		elseif s == "stoi" then
			if e > SPOKOJ_DOTYK then stan(k, t, "patrol") end
		elseif s == "cieszy" then
			if e > 1.6 then stan(k, t, "patrol") end
		end
		-- ruch
		if k.stan ~= "wslizg" then
			local gx, gz = 0, 0
			if cx and pr > 0 then
				local m = max(0.05, dal(cx - k.x, cz - k.z))
				local v = pr * min(1, m / 2.5 + 0.15)
				gx, gz = (cx - k.x) / m * v, (cz - k.z) / m * v
			end
			local x = 1 - exp(-dt * (if cx then P.skret else 9))
			k.vx, k.vz = k.vx + (gx - k.vx) * x, k.vz + (gz - k.vz) * x
		end
		for _, i in koty do -- obrońcy nie wchodzą na siebie
			if i ~= k then
				local ax, az = k.x - i.x, k.z - i.z
				local d = dal(ax, az)
				if d < 4 and d > 0.01 and k.stan ~= "wslizg" then
					k.x += ax / d * (4 - d) * min(1, dt * 5)
					k.z += az / d * (4 - d) * min(1, dt * 5)
				end
			end
		end
		k.x = math.clamp(k.x + k.vx * dt, -SZER + 1.6, SZER - 1.6)
		k.z = math.clamp(k.z + k.vz * dt, PRZOD, TYL - 2)
		-- obrót
		local ax, az = k.vx, k.vz
		if k.stan == "znak" or k.stan == "wslizg" or k.stan == "lezy" or k.stan == "wstaje" then
			ax, az = k.sx, k.sz
		elseif k.stan == "stoi" or k.stan == "bije" or (k.stan == "zachodzi" and dal(ax, az) < 3) then
			ax, az = bx - k.x, bz - k.z
		end
		if dal(ax, az) > 0.4 then
			local r = (math.atan2(-ax, -az) - k.kat + pi) % (2 * pi) - pi
			local d = r * (1 - exp(-dt * (if k.stan == "wslizg" then 30 else 10)))
			k.kat += d
			k.obrot = d / max(dt, 1e-3)
		end
	end
	self.kto = kto
	return w, wx, wy, wz
end

---------------------------------------------------------------- WYGLĄD
-- futro i strój tych samych siatek co kotek gracza, w innych barwach; każda strefa ma swoją drużynę
local FUTRO = {
	trawa = { F28A2E = "9AA6BE", D9601C = "66738F", ["7A3410"] = "3A4460", FFD9A6 = "F1F3F8", E88A78 = "F0A3A8", FFF6E8 = "3D4A70", F0544A = "46C878", ["3C5FD0"] = "2B3452", FFF3DC = "46C878" },
	pustynia = { F28A2E = "B98A62", D9601C = "8A5F40", ["7A3410"] = "4E3222", FFD9A6 = "F6E6CC", E88A78 = "EFA08C", FFF6E8 = "274B3D", F0544A = "5AD684", ["3C5FD0"] = "1C362D", FFF3DC = "F2C14E" },
	candy = { F28A2E = "5B4C7C", D9601C = "3E3260", ["7A3410"] = "241B3E", FFD9A6 = "E9DDF6", E88A78 = "F29AC0", FFF6E8 = "F4EEFF", F0544A = "3FD69A", ["3C5FD0"] = "2F8F70", FFF3DC = "3FD69A" },
}
local OPASKA, WEZEL = "2FB866", "1F8A4C"
local function klocekDanych(siatka, ax, ay, az, bx, by, bz, barwa) -- prostopadłościan w zapisie DaneKota (tysięczne studa)
	local n = #siatka.v / 3
	for _, x in { ax, bx } do
		for _, y in { ay, by } do
			for _, z in { az, bz } do
				table.insert(siatka.v, x)
				table.insert(siatka.v, y)
				table.insert(siatka.v, z)
			end
		end
	end
	-- numery: 1 aaa, 2 aab, 3 aba, 4 abb, 5 baa, 6 bab, 7 bba, 8 bbb
	for _, s in { { 1, 2, 4, 3 }, { 5, 7, 8, 6 }, { 1, 5, 6, 2 }, { 3, 4, 8, 7 }, { 1, 3, 7, 5 }, { 2, 6, 8, 4 } } do
		for _, q in { { s[1], s[2], s[3] }, { s[1], s[3], s[4] } } do
			for _, i in q do table.insert(siatka.t, n + i) end
			table.insert(siatka.t, barwa)
		end
	end
end
function O.dane(wz, strefa) -- przemalowany kotek z zieloną opaską; `wz` zostaje nietknięte
	local f = FUTRO[strefa] or FUTRO.trawa
	local d = { kosci = wz.kosci, barwy = {}, siatki = table.clone(wz.siatki) }
	for i, b in wz.barwy do d.barwy[i] = f[b] or b end
	table.insert(d.barwy, OPASKA)
	table.insert(d.barwy, WEZEL)
	local o, n = #d.barwy - 1, #d.barwy
	local s = { kosc = "Head", neon = false, v = {}, t = {} }
	klocekDanych(s, -885, 1175, -790, 885, 1365, -715, o) -- pasek z przodu, po bokach i z tyłu; głowa kotka to 1,7 × 1,5
	klocekDanych(s, -885, 1175, 715, 885, 1365, 790, o)
	klocekDanych(s, -890, 1175, -760, -815, 1365, 760, o)
	klocekDanych(s, 815, 1175, -760, 890, 1365, 760, o)
	klocekDanych(s, 180, 1140, 760, 460, 1400, 930, n) -- węzeł i dwa końce
	klocekDanych(s, 60, 760, 800, 240, 1190, 870, o)
	klocekDanych(s, 380, 700, 800, 560, 1190, 870, o)
	table.insert(d.siatki, s)
	return d, d.barwy[1]
end

local S = {}
S.__index = S
function O.nowe(rodzic, strefa)
	local Crycket = game:GetService("ReplicatedStorage"):WaitForChild("Crycket")
	local Dane, Postac, Skladanka = require(Crycket:WaitForChild("BoiskoDane")), require(Crycket:WaitForChild("Postac")), require(Crycket:WaitForChild("Skladanka"))
	local wpis = require(Crycket:WaitForChild("Katalog")).wg.STREFY[strefa]
	local ilu = wpis and wpis.obroncy or 1
	local s = setmetatable({ u = O.logika(strefa, ilu), C = Dane.CF, rodzic = rodzic, wid = {}, widac = true, gotowe = false }, S)
	s.dom = Instance.new("Folder")
	s.dom.Name = "Obroncy"
	s.dom.Parent = rodzic
	task.spawn(function() -- pierwszy kotek powstaje z siatek, następne to jego kopie
		local ok, e = pcall(function()
			local dane, powieki = O.dane(Skladanka.dane("Ataki", "zwykly"), strefa)
			local wz = Postac.nowa(dane, nil, nil)
			for _, o in wz.oczy do o.lid.Color = Color3.fromHex(powieki) end
			local kopie = { wz }
			for i = 2, ilu do
				local dom = wz.dom:Clone()
				local z, na, mapa = wz.dom:GetChildren(), dom:GetChildren(), {}
				for j, x in z do mapa[x] = na[j] end
				local k = setmetatable({ dom = dom, k = wz.k, st = wz.st, cz = {}, oczy = {}, konce = {}, mrug = 1 + i, cien = mapa[wz.cien] }, getmetatable(wz))
				for j, c in wz.cz do k.cz[j] = { m = mapa[c.m], k = c.k } end
				for j, o in wz.oczy do k.oczy[j] = { x = o.x, lid = mapa[o.lid], a = mapa[o.a], b = mapa[o.b] } end
				kopie[i] = k
			end
			if s.koniec then
				for _, k in kopie do k:usun() end
				return
			end
			for i, k in kopie do s.wid[i] = s:_ozdoby(k, i) end
			s.gotowe = true
		end)
		if not ok then warn("Obrońcy: " .. tostring(e)) end
	end)
	return s
end
local function czesc(dom, ksztalt, rozm, kolor, neon)
	local p = Instance.new("Part")
	p.Name, p.Shape, p.Size, p.Color, p.Material, p.Transparency = "Znak", ksztalt, rozm, Color3.fromHex(kolor), if neon then Enum.Material.Neon else Enum.Material.SmoothPlastic, 1
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
	p.Parent = dom
	return p
end
function S:_ozdoby(kot, i)
	local d = self.dom
	local w = { kot = kot, faza = i * 1.7, bieg = 0, skret = 0, prz = 0, kur = {}, gw = {}, nrK = 0, kurOd = 0, kuca = 0, broni = 0, zam = 0, kop = 0, ra = 0, sm = 0 }
	local V3 = Vector3.new
	w.kreska = czesc(d, Enum.PartType.Cylinder, V3(1.3, 0.62, 0.62), "FF5A48", true) -- wykrzyknik: walec i kulka wyglądają tak samo z każdej strony
	w.kropka = czesc(d, Enum.PartType.Ball, V3(0.66, 0.66, 0.66), "FF5A48", true)
	w.pas = czesc(d, Enum.PartType.Block, V3(1.8, 0.05, 4), "FF7A5C", true) -- pas na murawie: tędy pojedzie wślizg
	for j = 1, 8 do w.kur[j] = { p = czesc(d, Enum.PartType.Ball, V3(0.5, 0.5, 0.5), if j % 2 == 0 then "FFEED0" else "FFFCF4"), od = -9 } end
	for j = 1, 3 do w.gw[j] = czesc(d, Enum.PartType.Ball, V3(0.36, 0.36, 0.36), if j == 2 then "9FE8FF" else "FFD35A", true) end
	kot:pokaz(self.widac, d)
	return w
end

function S:ustaw(t, dt, g)
	if not self.gotowe or not self.widac then return nil end
	dt = min(dt, 0.1)
	local co, x, y, z = self.u:krok(dt, g.p.X, g.p.Z, g.v.X, g.v.Z, g.pilka.X, g.pilka.Y, g.pilka.Z, g.ma)
	for i, k in self.u.koty do self:_rysuj(self.wid[i], k, t, dt, g) end
	if co == "wybita" then return { co = co, v = Vector3.new(x, y, z) } elseif co then return { co = co } end
	return nil
end

local function ku(a, b, dt, szybko) return a + (b - a) * (1 - exp(-dt * szybko)) end
function S:_rysuj(w, k, t, dt, g)
	local V3, CF, KAT = Vector3.new, CFrame.new, CFrame.Angles
	local e, s = self.u.t - k.od, k.stan
	local pred = dal(k.vx, k.vz)
	local jedzie, lezy = s == "wslizg", s == "lezy"
	local C = self.C
	w.bieg = ku(w.bieg, if jedzie or lezy then 0 else min(1, pred / 15), dt, 12)
	w.skret = ku(w.skret, if jedzie then 0 else math.clamp((k.obrot or 0) / 6, -1, 1), dt, 8)
	w.faza += (pred / (4.6 * max(1, pred / 24))) * 2 * pi * dt * (if jedzie then 0 else 1)
	w.broni = ku(w.broni, if s == "znak" then 1 elseif s == "zachodzi" and pred < 5 then 0.8 else 0, dt, 16)
	w.zam = ku(w.zam, if s == "znak" then 0.55 elseif s == "bije" then 1 else 0, dt, 18)
	w.kop = ku(w.kop, if jedzie or (s == "cieszy" and e < 0.30) then 1 else 0, dt, 22)
	w.ra = ku(w.ra, if s == "cieszy" and e > 0.40 then 1 else 0, dt, 12)
	w.sm = ku(w.sm, if lezy then 1 else 0, dt, 10)
	-- przechył całego kotka: w wślizgu jedzie na plecach nogami do przodu, po pudle leży, potem się podnosi
	local cel = if jedzie then 1.10 elseif lezy then 1.42 else 0
	w.prz = ku(w.prz, cel, dt, if s == "cieszy" then 14 elseif jedzie then 22 else 11)
	local skok = if s == "cieszy" and e > 0.40 then 0.9 * abs(sin((e - 0.40) * 6.5)) * (1 - max(0, e - 1.3) / 0.3) else 0
	local baza = C * CF(k.x, 0, k.z) * KAT(0, k.kat, 0)
	local pz = w.prz / 1.42
	local kiwa = if lezy then 0.10 * sin(e * 9) * exp(-1.2 * e) else 0
	local cf = baza * CF(0, 0.55 * pz, 0.4 * pz) * KAT(w.prz, 0, kiwa)
	w.kot:ustaw(cf, {
		t = t + k.nr * 1.9, dt = dt, bieg = w.bieg, faza = w.faza, skret = w.skret, broni = w.broni, zamach = w.zam, kop = w.kop,
		radosc = w.ra, smutek = w.sm, skok = max(0, skok), ped = Vector3.zero,
	})
	w.kuca = ku(w.kuca, if s == "znak" then 1 else 0, dt, 18)
	if w.kuca > 0.01 then -- przysiad: tułów i głowa niżej, stopy zostają na murawie
		local dol = V3(0, -0.42 * w.kuca, 0)
		for _, c in w.kot.cz do
			local ile = if c.k:find("Foot") then 0 elseif c.k:find("LowerLeg") then 0.45 elseif c.k:find("UpperLeg") then 0.8 else 1
			if ile > 0 then c.m.CFrame += dol * ile end
		end
		for _, o in w.kot.oczy do for _, p in { o.lid, o.a, o.b } do p.CFrame += dol end end
	end
	local dl = 1 + 0.35 * pz
	w.kot.cien.Size, w.kot.cien.CFrame = V3(0.04, 3.2, 3.2 * dl), baza * CF(0, 0.05, 1.3 * pz) * KAT(0, 0, pi / 2)
	-- znak nad głową: wyskakuje sprężyście, przed samym wślizgiem rośnie
	local zn = 0
	if s == "znak" then
		local x = min(1, e / 0.14)
		zn = (1 + 2.4 * (x - 1) ^ 3 + 1.4 * (x - 1) ^ 2) * (1 + 0.18 * max(0, e - 0.28) / 0.17)
	elseif jedzie then
		zn = 1 - min(1, e / 0.12)
	end
	for _, p in { w.kreska, w.kropka } do p.Transparency = if zn > 0.03 then 0 else 1 end
	if zn > 0.03 then
		local gora = baza * V3(0, 6.5, 0)
		w.kreska.Size, w.kreska.CFrame = V3(1.35, 0.62, 0.62) * zn, CF(gora + V3(0, 0.95 * zn, 0)) * KAT(0, 0, pi / 2)
		w.kropka.Size, w.kropka.CFrame = V3(0.66, 0.66, 0.66) * zn, CF(gora - V3(0, 0.28 * zn, 0))
	end
	-- pas na murawie w kierunku wślizgu
	local P = self.u.P
	local droga = P.wslizg * P.slizg * 0.78 + 1.5
	local kr = if s == "znak" then min(1, e / 0.12) elseif jedzie then 1 - min(1, e / 0.25) else 0
	w.pas.Transparency = if kr > 0.02 then 1 - 0.42 * kr else 1
	if kr > 0.02 then
		local ile = droga * (if s == "znak" then 0.35 + 0.65 * min(1, e / P.celuje) else 1)
		local kier = CFrame.lookAlong(Vector3.zero, V3(k.sx, 0, k.sz))
		w.pas.Size = V3(1.7, 0.05, ile)
		w.pas.CFrame = C * CF(k.x, 0.07, k.z) * kier * CF(0, 0, -ile / 2 - 1)
	end
	-- kurz spod wślizgu i przy biegu
	w.kurOd -= dt
	if (jedzie or (w.bieg > 0.75 and pred > 10)) and w.kurOd <= 0 then
		w.kurOd = if jedzie then 0.055 else 0.21
		w.nrK = w.nrK % #w.kur + 1
		local q = w.kur[w.nrK]
		q.od, q.w = t, (if jedzie then 0.85 else 0.42) * (0.7 + 0.6 * math.random())
		q.x = C * V3(k.x + (math.random() - 0.5) * 1.2, 0.2, k.z + (math.random() - 0.5) * 1.2)
	end
	for _, q in w.kur do
		local d = (t - q.od) / 0.5
		if d < 0 or d >= 1 then
			q.p.Transparency = 1
		else
			local r = q.w * min(1, d / 0.2 + 0.2) * (1 - max(0, (d - 0.35) / 0.65) ^ 2)
			q.p.Transparency, q.p.Size, q.p.CFrame = 0, V3(r, r, r), CF(q.x + V3(0, 0.9 * d, 0))
		end
	end
	-- kulki krążą nad ogłuszoną głową
	local ogl = if lezy then min(1, e / 0.2) * (1 - max(0, e - P.lezy + 0.2) / 0.2) else 0
	for j, p in w.gw do
		p.Transparency = if ogl > 0.05 then 0 else 1
		if ogl > 0.05 then
			local f = t * 5.5 + j / 3 * 2 * pi
			local gl = baza * V3(0, 0, 4.3)
			p.Size = V3(0.38, 0.38, 0.38) * ogl
			p.CFrame = CF(gl + V3(cos(f) * 1.5, 2.6 + 0.2 * sin(f * 2), sin(f) * 1.5))
		end
	end
end
function S:reset() self.u:reset() end
function S:pokaz(tak)
	self.widac = tak
	self.dom.Parent = if tak then self.rodzic else nil
	for _, w in self.wid do w.kot:pokaz(true, self.dom) end
end
function S:usun()
	self.koniec = true
	for _, w in self.wid do w.kot:usun() end
	self.dom:Destroy()
end
return O
