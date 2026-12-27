--!nonstrict
-- Kocia armia: jeden tor. Zbiera migawki i zdarzenia (z serwera albo z lokalnego wstępu) i zamienia je na ruch, dym i hałas.
local W = game:GetService("ReplicatedStorage"):WaitForChild("Armia")
local D, B = require(W:WaitForChild("Dane")), require(W:WaitForChild("Bitwa"))
local Armia = require(script.Parent.Armia)
local Baza = require(script.Parent.Baza)
local Graty = require(script.Parent.Graty)
local E = require(script.Parent.Efekty)
local K = require(script.Parent.Kamera)
local H = require(script.Parent.Bohaterowie)
local Dz = require(script.Parent.Dzwiek)
local Szt = require(script.Parent.Sztuczki)
local Sz = require(script.Parent.Szkielet)
local S = B.S
local T = {}
T.__index = T
local V3 = Vector3.new
local rnd, max, min = math.random, math.max, math.min
local hex = Color3.fromHex

function T.nowy(nr: number, wlasny: boolean)
	local f = Instance.new("Folder")
	f.Name = "tor" .. nr
	f.Parent = workspace
	local x0 = (nr - 4.5) * 64
	local t = setmetatable({ nr = nr, x0 = x0, wlasny = wlasny, folder = f, armia = Armia.nowa(x0, f, wlasny), baza = nil, opis = nil, faza = "pusty", m = nil, ostT = -9, bazaSwieza = false, loty = {}, wiesci = {} }, T)
	t.armia.cel = function(x, z)
		local p = V3(x, 0, z)
		local w = t.armia:potworObok(p, 9)
		if w then return V3(w.x, 0, w.z) end
		local q = t.baza and t.baza:najblizszy(p)
		return q and q.poz
	end
	t.armia.paszcza = function() local k = t.baza and t.baza.krol; return k and k.usta end
	return t
end
function T:poz(p: number, b: number, y: number?): Vector3 return V3(self.x0 + b, y or 0, -p) end
function T:naWiesc(fn) table.insert(self.wiesci, fn) end
function T:glos(...) for _, f in self.wiesci do f(...) end end
function T:bohaterPoz(): Vector3?
	local h = self.opis and H.gracz(self.opis.uid)
	return h and h.poz
end
function T:postawBaze(opis)
	if self.baza then self.baza:zniszcz() end
	self.opis = opis
	-- nokaut z poprzedniej walki nie przechodzi do następnej
	local h = H.gracz(opis.uid)
	if h then h.ko = false end
	self.baza = Baza.nowa(self.x0, opis.budynki, self.folder, self.wlasny, opis.etap)
	self.bazaSwieza = true
	self:postawGraty(opis)
end
-- graty widać na własnym torze i u sąsiadów; dalej i tak zasłania je kuchnia
function T:postawGraty(opis)
	if self.graty then self.graty:zniszcz(); self.graty = nil end
	if self.bezGratow or not (self.wlasny or self.obok) then return end
	self.graty = Graty.nowe(self.x0, opis.etap, self.folder, self.wlasny, opis.zloty, opis.ukryte)
end
function T:wyczysc()
	self.armia:wyczysc()
	for _, l in self.loty do Armia.samKoniec(l.u) end
	table.clear(self.loty)
	if self.baza then self.baza:zniszcz(); self.baza = nil end
	if self.graty then self.graty:zniszcz(); self.graty = nil end
	if self.wlasny then H.bezZycia() end
	self.faza, self.opis = "pusty", nil
end
function T:zniszcz() self:wyczysc(); self.folder:Destroy() end

------------------------------------------------------------------ zdarzenia
local Z = {}
local function wylotBossa(x) return x.usta or x.poz + V3(0, 14, 12) end
function Z.start(t, opis)
	t.armia:wyczysc()
	if not t.baza or not t.bazaSwieza or not t.opis or t.opis.etap ~= opis.etap or #t.opis.budynki ~= #opis.budynki then
		t:postawBaze(opis)
	else
		-- ta sama baza już stoi: przepinamy tylko numery
		t.opis = opis
		t.baza:przepnij(opis.budynki)
		if t.wlasny and opis.zloty then t:postawGraty(opis) end
	end
	t.bazaSwieza = false
	t.baza.rzad, t.baza.trwa = 1, true
	t.armia.lod = D.opis(opis.etap).boss == "mroz"
	t.faza, t.m = "trwa", nil
	task.spawn(Armia.przygotuj, opis.talia)
	t:glos("start", opis)
end
function Z.czeka(t, opis)
	t.armia:wyczysc()
	t:postawBaze(opis)
	t.faza = "dom"
	t:glos("czeka", opis)
end
function Z.pusty(t) t:wyczysc() end
function Z.wynik(t, w)
	t.faza = "koniec"
	t.armia.szal = false
	if t.baza then t.baza.trwa = false end
	if t.wlasny then H.bezZycia() end
	if w.wygrana then t.armia.wiwat = true else t.armia:odlec() end
	t:glos("wynik", w)
end
-- piętro snu przeszło: armia zostaje na torze i tańczy, a gracz wybiera moc
function Z.pietro(t, w)
	t.faza = "koniec"
	t.armia.szal = false
	if t.baza then t.baza.trwa = false end
	if t.wlasny then H.bezZycia() end
	t.armia.wiwat = true
	t:glos("pietro", w)
end
function Z.koniecToru(t, wyg)
	t.faza = "koniec"
	t.armia.szal = false
	if wyg then t.armia.wiwat = true else t.armia:odlec() end
end
function Z.runelo(t, id)
	t.baza:padl(id, function() return t:bohaterPoz() end, function() if t.wlasny then Dz.graj("moneta", { tempo = 0.95 + rnd() * 0.2, co = 0.03 }); t:glos("rybka") end end)
	t:glos("runelo", id)
end
local function rybka(t) if t.wlasny then Dz.graj("moneta", { tempo = 0.95 + rnd() * 0.2, co = 0.03 }); t:glos("rybka") end end
function Z.graty(t, numery)
	if t.graty then t.graty:pekly(numery, function() return t:bohaterPoz() end, function() rybka(t) end) end
	t:glos("graty", #numery)
end
function Z.jackpot(t, ile)
	local z = t.graty and t.graty:jackpot(function() return t:bohaterPoz() end, function() rybka(t) end)
	t:glos("jackpot", ile, z)
end
function Z.chaos(t) t:glos("chaos") end
function Z.rzad(t, n) t.baza.rzad = n; t:glos("rzad", n) end
function Z.koniec(t, wyg) if t.wlasny and wyg then K.kop(8) end; t:glos("koniec", wyg) end
function Z.zly(t, id) t.baza:zly(id) end
function Z.unik(t, id) local p = t.armia:gdzie(id); if p and t.wlasny then E.napis(p + V3(0, 3, 0), "MISS", { waga = 1, kolor = hex("#D9C7FF"), wielkosc = 24, czas = 0.6 }) end end
function Z.aniol(t, a, k)
	local p = t.armia:gdzie(k)
	if p then E.pyl("swiatlo", p, { skala = 0.6 }); if t.wlasny then E.napis(p + V3(0, 4, 0), "SAVED!", { waga = 2, kolor = hex("#FFE46B"), wielkosc = 34 }); Dz.graj("aniol") end end
end
function Z.leczy(t, k, cel) local p = t.armia:gdzie(cel); if p then E.pyl("leczenie", p + V3(0, 1, 0)) end end
function Z.banan(t, id, p, b)
	local od = t.armia:gdzie(id)
	if not od then return end
	for i = 1, 3 do E.pocisk("skorka", od, t:poz(p + 4 + rnd() * 5, b + (i - 2) * 4, 0.3), 0.35, { luk = 4, obrot = 9, skala = 1.2, koniec = function(z) E.pyl("kurz", z, { ile = 0.4 }) end }) end
	if t.wlasny then Dz.graj("boing", { tempo = 1.4, glosnosc = 0.6 }) end
end
function Z.tupniecie(t, id, p, b)
	local z = t:poz(p, b, 0.4)
	E.pyl("fala", z, { skala = 1.5 })
	E.pyl("wybuch", z + V3(0, 2, 0), { skala = 1.1, kolor = hex("#CFE6FF") })
	if t.wlasny then K.wstrzasnij(1.4, 0.35); Dz.graj("bum") end
end
function Z.erupcja(t, id, p, b)
	local od = t.armia:gdzie(id) or t:poz(p, b, 6)
	E.pyl("lawa", od + V3(0, 5, 0), { skala = 1.3 })
	if t.wlasny then K.wstrzasnij(0.8, 0.9); Dz.graj("erupcja") end
	task.delay(0.7, function()
		if t.faza ~= "trwa" or not t.baza then return end
		for _, x in t.baza.l do if not x.padl and math.abs(x.p - p) < 34 then E.pyl("wybuch", x.poz + V3(0, 4, 3), { skala = 1.2, kolor = hex("#FF7A2E") }) end end
		if t.wlasny then K.wstrzasnij(1.6, 0.3); Dz.graj("bum", { tempo = 0.8 }) end
	end)
end
function Z.stop(t, id, czas)
	local p = t.armia:gdzie(id)
	if p then E.pyl("fala", p, { skala = 3, kolor = hex("#B58CFF") }); E.pyl("magia", p, { skala = 1.6 }) end
	t:glos("stop", czas)
	if t.wlasny then Dz.graj("stop") end
end
function Z.dziura(t, id, p, b)
	local z = t:poz(p, b, 7)
	for i = 0, 5 do
		task.delay(i * 0.16, function()
			E.pyl("magia", z + V3((rnd() - 0.5) * 8, (rnd() - 0.5) * 8, (rnd() - 0.5) * 6), { skala = 1 + i * 0.25, kolor = if i % 2 == 0 then hex("#6A2BFF") else hex("#FF9A2E") })
			if t.wlasny then K.wstrzasnij(0.3 + i * 0.12, 0.2) end
		end)
	end
	task.delay(1, function() E.pyl("wybuch", z, { skala = 2, kolor = hex("#B58CFF") }); E.pyl("fala", z - V3(0, 6, 0), { skala = 2.5, kolor = hex("#B58CFF") }); if t.wlasny then K.wstrzasnij(2, 0.4); Dz.graj("bum", { tempo = 0.65 }) end end)
	if t.wlasny then Dz.graj("dziura") end
end
function Z.swiatlo(t, id) local p = t.armia:gdzie(id); if p then E.pyl("swiatlo", p, { skala = 0.8 }) end end
function Z.ogien(t, id)
	local u = t.armia:kot(id)
	if not u then return end
	for i = 0, 5 do
		task.delay(i * 0.07, function()
			local k = V3(-math.sin(u.yaw), -0.12, -math.cos(u.yaw))
			E.pyl("ogien", V3(u.x, u.y + 3.4 * u.s, u.z) + k * 2.4, { kier = k, skala = 1.2, ile = 0.6 })
		end)
	end
	if t.wlasny then Dz.graj("ogien", { co = 0.4 }) end
end
-- piosenka syreny leci nutkami do wieży, a wieża zasypia (sen rysuje Baza)
function Z.spiew(t, id, cel, czas)
	local od = t.armia:gdzie(id)
	local x = t.baza and t.baza.po[cel]
	if not od or not x then return end
	for i = 0, 6 do
		task.delay(i * 0.09, function()
			local u = i / 6
			local p = od:Lerp(x.poz + V3(0, x.wys * 0.7, 4), u) + V3(math.sin(i * 1.9) * 2, 3 + math.sin(u * 3.14) * 6, 0)
			E.pyl("serca", p, { ile = 0.5, kolor = Color3.fromHSV((0.5 + i * 0.07) % 1, 0.5, 1) })
			E.pyl("banki", p, { ile = 0.6 })
		end)
	end
	if t.wlasny then Dz.graj("pozytywka", { tempo = 0.8, co = 0.3 }); E.napis(od + V3(0, 4, 0), "LA LA LA", { waga = 1, kolor = hex("#8CE8FF"), wielkosc = 30, czas = 1 }) end
end
-- rekin połyka potwora: potwór znika w paszczy
function Z.chaps(t, id, cel)
	local u = t.armia:kot(id)
	local w = t.armia.w[cel]
	if not u then return end
	local p = V3(u.x, u.y + 3 * u.s, u.z)
	if w then
		t.armia.w[cel] = nil
		E.odlamek({ { p = w.p, off = w.off } }, CFrame.new(w.x, 1, w.z), { v = (p - V3(w.x, 1, w.z)) / 0.18, g = 0, av = V3(16, 5, 9), czas = 0.18, ziemia = -99 })
	end
	u.chaps = 0.35
	E.pyl("woda", p, { skala = 1.3 })
	if t.wlasny then E.napis(p + V3(0, 3.5, 0), "CHOMP!", { waga = 1, kolor = hex("#8CE8FF"), wielkosc = 40, czas = 0.8 }); Dz.graj("polyka", { tempo = 0.7, co = 0.1 }) end
end
-- fala Trytona: ta sama woda co u Króla Sedesa, tylko płynie w drugą stronę
function Z.fala(t, id, p, czas)
	local od = t.armia:gdzie(id)
	if od then E.pyl("wybuch", od + V3(0, 3, 0), { kolor = hex("#8CE8FF"), skala = 1.1 }); E.pyl("woda", od + V3(0, 5, 0), { skala = 2.2, ile = 2 }) end
	Szt.fala(t.x0, p, czas, t.wlasny)
end
-- taco: tacocat czytany wspak to nadal tacocat
function Z.taco(t, id)
	local u = t.armia:kot(id)
	if not u then return end
	u.wstaje = 0.6
	local p = V3(u.x, u.y + 2, u.z)
	E.pyl("wybuch", p, { skala = 0.7, kolor = hex("#FFD45C") })
	E.pyl("konfetti", p, { ile = 0.6, kolor = hex("#8CDB5E") })
	if t.wlasny then E.napis(p + V3(0, 4, 0), "TACOCAT = TACOCAT", { waga = 1, kolor = hex("#FFE46B"), wielkosc = 28, czas = 1.1 }); Dz.graj("boing", { tempo = 1.3, co = 0.1 }) end
end
-- moc NINE LIVES ze snu: kot, który padł, wstaje jeszcze raz
function Z.wstaje(t, id)
	local u = t.armia:kot(id)
	if not u then return end
	u.wstaje = 0.6
	local p = V3(u.x, u.y + 2, u.z)
	E.pyl("swiatlo", p, { skala = 0.7, kolor = hex("#C9A2FF") })
	E.pyl("serca", p + V3(0, 2, 0), { kolor = hex("#FF9AC4") })
	if t.wlasny then E.napis(p + V3(0, 4, 0), "NINE LIVES!", { waga = 1, kolor = hex("#E5C7FF"), wielkosc = 30, czas = 0.9 }); Dz.graj("aniol", { tempo = 1.4, co = 0.4, glosnosc = 0.5 }) end
end
-- urodziny: konfetti i całe towarzystwo skacze
function Z.impreza(t, id, p, b)
	local od = t.armia:gdzie(id) or t:poz(p, b, 3)
	for i = 0, 5 do
		task.delay(i * 0.08, function() E.pyl("konfetti", od + V3((rnd() - 0.5) * 12, 4 + rnd() * 3, (rnd() - 0.5) * 12), { kolor = Color3.fromHSV(rnd(), 0.6, 1) }) end)
	end
	E.pyl("fala", V3(od.X, 0.5, od.Z), { skala = 1.7, kolor = hex("#FF9AC4") })
	for _, u in t.armia.u do if (u.x - od.X) ^ 2 + (u.z - od.Z) ^ 2 < 900 then u.impreza = 4 end end
	if t.wlasny then E.napis(od + V3(0, 6, 0), "PARTY!", { waga = 1, kolor = hex("#FF9AC4"), wielkosc = 48, czas = 1 }); Dz.graj("gwizdek", { co = 0.3 }); Dz.graj("sprezyna", { tempo = 1.3 }) end
end
function Z.placi(t, id)
	local p = t.armia:gdzie(id)
	if not p or not t.wlasny then return end
	E.rybki(p + V3(0, 2, -2), 3, function() return t:bohaterPoz() end, function() Dz.graj("moneta", { tempo = 1.1, co = 0.04 }); t:glos("rybka") end)
	E.pyl("zloto", p + V3(0, 2, -2))
end
------------------------------------------------------------------ klasy: trafiona karta, MEGA, pary i popisy pojedynczych kotów
local PURR = { "PURRFECT!", "CLAWSOME!", "MEOWCH!", "RIGHT CAT!" }
function Z.perfekt(t, id, cel, czas)
	t.armia.skoki[id] = czas
	local x = t.baza.po[cel]
	if not x then return end
	if t.wlasny then Dz.graj("wyslij", { tempo = 1.5, co = 0.03 }) end
	task.delay(czas, function()
		t.armia.skoki[id] = nil
		if t.baza == nil or x.padl then return end
		local p = x.poz + V3((rnd() - 0.5) * x.d.r, x.wys * 0.55, x.d.r)
		E.pyl("wybuch", p, { skala = 0.9, kolor = hex("#FFE12E") })
		E.pyl("gwiazdki", p, { skala = 1.6 })
		if t.wlasny then
			K.wstrzasnij(0.6, 0.16)
			Dz.graj("lup", { tempo = 0.7, co = 0.05 })
			E.napis(p + V3(0, 4, 0), PURR[rnd(#PURR)], { waga = 1, kolor = hex("#FFE12E"), wielkosc = 42, czas = 0.8 })
		end
	end)
end
function Z.mega(t, id, lvl, idy)
	local u = t.armia:kot(id)
	local p = t.armia:gdzie(id) or t:poz(20, 0, 3)
	local duzy = lvl >= 2
	E.pyl("swiatlo", p, { skala = if duzy then 1.8 else 1.1 })
	E.pyl("gwiazdozbior", p + V3(0, 3, 0), { ile = if duzy then 1.2 else 0.6, kolor = if duzy then hex("#FF9AC4") else hex("#FFE46B") })
	if not t.wlasny then return end
	K.wstrzasnij(if duzy then 1.5 else 0.8, 0.3)
	Dz.graj("ulepsz", { tempo = if duzy then 0.75 else 1.05 })
	Dz.graj("fanfara1", { co = 1, glosnosc = 0.6 })
	E.napis(p + V3(0, 7, 0), (D.MEGA.nazwy[lvl] or "MEGA") .. " CAT!", { waga = if duzy then 5 else 4, kolor = if duzy then hex("#FF9AC4") else hex("#FFE46B"), wielkosc = if duzy then 60 else 44, czas = 1.1, wznos = 6 })
	t:glos("mega", if u then u.t.id else nil, lvl)
end
-- para: serce między dwoma przyjaciółmi i baner z tym, co im to daje
function Z.para(t, i, a, b)
	for _, id in { a, b } do local p = t.armia:gdzie(id); if p then E.pyl("serca", p + V3(0, 3, 0), { ile = 2 }); E.pyl("swiatlo", p, { skala = 0.6, kolor = hex("#FF9AC4") }) end end
	t:glos("para", i)
end
function Z.paraMoc(t, i, a, b)
	local q = D.pary[i]
	local kol = if q.co == "lecz" then hex("#8CFFB0") elseif q.co == "tarcza" then hex("#8CD8FF") else hex("#FFE46B")
	for _, id in { a, b } do
		local p = t.armia:gdzie(id)
		if p then E.pyl("fala", V3(p.X, 0.5, p.Z), { skala = 1.1, kolor = kol }); E.pyl("serca", p + V3(0, 2, 0)) end
	end
	if q.co == "lecz" then for _, u in t.armia.u do E.pyl("leczenie", V3(u.x, u.y + 2, u.z), { ile = 0.5 }) end
	elseif q.co == "usypia" and t.wlasny then Dz.graj("strach", { tempo = 0.7, co = 1 }) end
	if t.wlasny then Dz.graj("aniol", { co = 1, tempo = 1.2, glosnosc = 0.6 }) end
end
function Z.paraBum(t, a, b, cel, czas)
	local x = t.baza.po[cel]
	if not x then return end
	for i, id in { a, b } do
		local od = t.armia:gdzie(id)
		if od then E.pocisk("p_magia", od + V3(0, 2, 0), x.poz + V3((i - 1.5) * 4, x.wys * 0.5, x.d.r * 0.6), czas, { luk = 12, obrot = 10, skala = 2, slad = "zloto" }); E.pyl("serca", od + V3(0, 3, 0)) end
	end
	task.delay(czas, function()
		if not t.baza then return end
		local p = x.poz + V3(0, x.wys * 0.5, x.d.r)
		E.pyl("wybuch", p, { skala = 1.7, kolor = hex("#FF9AC4") })
		E.pyl("serca", p, { ile = 3 })
		E.pyl("fala", V3(p.X, 0.5, p.Z), { skala = 1.6, kolor = hex("#FF9AC4") })
		if t.wlasny then K.wstrzasnij(1.3, 0.3); Dz.graj("bum", { tempo = 0.9 }); E.napis(p + V3(0, 5, 0), "FRIENDS!", { waga = 3, kolor = hex("#FF9AC4"), wielkosc = 54, czas = 1 }) end
	end)
end
function Z.spa(t, id)
	local p = t.armia:gdzie(id)
	if not p then return end
	E.pyl("para", p, { skala = 0.9, ile = 0.6, kolor = hex("#D8FFE6") })
	E.pyl("fala", V3(p.X, 0.5, p.Z), { skala = 1, kolor = hex("#8CFFB0") })
	for _, u in t.armia.u do if (u.x - p.X) ^ 2 + (u.z - p.Z) ^ 2 < 220 then E.pyl("leczenie", V3(u.x, u.y + 2, u.z), { ile = 0.6 }) end end
end
function Z.nokaut(t, id, cel)
	local p = t.armia:gdzie(id)
	local x = t.baza.po[cel]
	local z = if x then x.poz + V3((rnd() - 0.5) * x.d.r, x.wys * 0.5, x.d.r) else t.armia:gdzie(cel)
	if not z then return end
	E.pyl("wybuch", z, { skala = 0.9, kolor = hex("#FF6B7C") })
	E.pyl("gwiazdki", z, { skala = 1.6 })
	if t.wlasny then K.wstrzasnij(0.8, 0.18); Dz.graj("lup", { tempo = 0.6 }); E.napis(z + V3(0, 3, 0), "KNOCKOUT!", { waga = 2, kolor = hex("#FF8A5B"), wielkosc = 48, czas = 0.9 }) end
end
function Z.tarcza(t, id)
	local x = t.baza.po[id]
	if not x then return end
	local p = x.poz + V3(0, x.wys * 0.5, x.d.r * 0.6)
	E.pyl("mydlo", p, { skala = 3, ile = 2 })
	E.pyl("fala", V3(p.X, 0.5, p.Z), { skala = 1.8, kolor = hex("#8CD8FF") })
	if t.wlasny then K.wstrzasnij(1, 0.25); Dz.graj("skorupa"); E.napis(p + V3(0, 6, 0), "SHIELD DOWN!", { waga = 5, kolor = hex("#8CD8FF"), wielkosc = 52, czas = 1.1 }) end
end
function Z.rodzi(t, id)
	local x = t.baza.po[id]
	if not x then return end
	E.pyl("pop", x.poz + V3(0, 3, x.d.r + 3), { skala = 2 })
	x.trz = 1
	if t.wlasny then Dz.graj("polyka", { tempo = 0.8, co = 0.3 }) end
end
function Z.wielkiBum(t, id, p, b)
	local q = t:poz(p, b, 5)
	E.pyl("wybuch", q, { skala = 2.8 })
	E.pyl("fala", V3(q.X, 0.5, q.Z), { skala = 3 })
	if t.wlasny then K.wstrzasnij(2.2, 0.5); Dz.graj("bum", { tempo = 0.7 }); E.napis(q + V3(0, 8, 0), "KABOOM!", { waga = 5, kolor = hex("#FFB23D"), wielkosc = 76, czas = 1.1 }) end
end
------------------------------------------------------------------ nowi bossowie: fala mrozu, szczeknięcie, klaps
function Z.mroz(t, id, czas)
	local x = t.baza.po[id]
	if not x then return end
	for i = 1, 15 do
		task.delay(0.1 + i * 0.1, function()
			if not t.baza or x.padl then return end
			for k = -1, 1 do E.pyl("para", t:poz(x.p - 6 - i * 5.2, k * 10 + rnd() * 4 - 2, 1.5), { skala = 0.8, ile = 0.5, kolor = hex("#BFF1FF") }) end
			if t.wlasny then K.wstrzasnij(0.3, 0.12) end
		end)
	end
	if t.wlasny then Dz.graj("wiatr", { tempo = 0.7 }); task.delay(1.2, function() Dz.graj("skorupa", { tempo = 0.8 }) end) end
end
function Z.szczek(t, id)
	local x = t.baza.po[id]
	if not x then return end
	local p = wylotBossa(x)
	E.pyl("fala", V3(p.X, 0.6, p.Z + 8), { skala = 3, kolor = hex("#FFE0B0") })
	E.pyl("ssanie", p, { kier = V3(0, -0.2, 1), skala = 2, ile = 2 })
	if t.wlasny then K.wstrzasnij(1.3, 0.25); Dz.graj("ryk", { tempo = 1.7 }); E.napis(p + V3(rnd() * 10 - 5, 8, 6), "WOOF!", { waga = 3, kolor = hex("#FFD45C"), wielkosc = 80, czas = 0.7, obrot = rnd(-10, 10) }) end
end
function Z.klaps(t, id, p, b, czas)
	local x = t.baza.po[id]
	if not x then return end
	if t.wlasny then E.znak(t:poz(p, b), 11, czas) end
	x.klaps = { poz = t:poz(p, b), t = 0, czas = czas }
end
function Z.uwolnione(t, id, idy)
	local x = t.baza.po[id]
	if not x then return end
	E.pyl("wybuch", x.poz + V3(0, 8, 12), { skala = 1.6, kolor = hex("#FFE46B") })
	E.pyl("serca", x.poz + V3(0, 10, 12), { ile = 4 })
	if t.wlasny then K.wstrzasnij(1.2, 0.3); Dz.graj("tlum"); E.napis(x.poz + V3(0, 22, 12), "FREE!", { waga = 5, kolor = hex("#9CF58C"), wielkosc = 78, czas = 1.2 }) end
end
-- przedmiot w łapie gracza zadziałał
local RZ = { spoon = { "BONK!", "#FFD45C", "boing", 0.7 }, duck = { "QUACK!", "#FFE46B", "boing", 1.7 }, fish = { "SLAP!", "#8CE8FF", "plusk", 1.3 }, laser = { nil, nil, "laser", 1 }, opener = { "FREE CAT!", "#FFC23D", "puszka", 1.1 }, dot = { "A DOT!", "#FF6B7C", "gwizdek", 1.3 }, slipper = {} }
function Z.rzecz(t, _, id, p, b)
	local q, cel, od = RZ[id], t:poz(p, b, 3), t:bohaterPoz()
	if not q then return end
	if id == "slipper" then
		if not od then return end
		local a = od + V3(0, 2.4, 0)
		E.pocisk("slipper", a, cel, 0.2, { obrot = 26, skala = 0.6, koniec = function()
			E.pyl("trafienie", cel)
			E.pocisk("slipper", cel, a, 0.26, { obrot = 26, skala = 0.6, luk = 3 })
		end })
		return
	end
	if t.wlasny then
		if q[1] then E.napis(cel + V3(0, 3.5, 0), q[1], { waga = 1, kolor = hex(q[2]), wielkosc = 38, czas = 0.7 }) end
		Dz.graj(q[3], { tempo = q[4], co = 0.12, glosnosc = 0.7 })
	end
	if id == "spoon" then E.pyl("gwiazdki", cel); if t.wlasny then K.wstrzasnij(0.5, 0.14) end
	elseif id == "duck" then E.pyl("fala", t:poz(p, b, 0.7), { skala = 1.6, kolor = hex("#FFE46B") })
	elseif id == "fish" then E.pyl("woda", cel, { skala = 1.2 }); E.pyl("gwiazdki", cel)
	elseif id == "opener" then E.pyl("wybuch", t:poz(p, b, 1.5), { skala = 0.7, kolor = hex("#FFC23D") }); E.pyl("zloto", t:poz(p, b, 1.5))
	elseif id == "dot" then E.znak(t:poz(p, b), 3.4, 1.4); E.pyl("swiatlo", t:poz(p, b, 1), { skala = 1.2, kolor = hex("#FF3B4E") })
	elseif id == "laser" and od then
		-- promien zamiata caly tor: od lap kota az do bazy, po drodze sypie iskrami
		local t0, ost = E.czas, -1
		E.promien("rzecz", function() local h = t:bohaterPoz(); return h and h + V3(0, 2.6, -1) end, function()
			local w = min(1, (E.czas - t0) / 0.5)
			local z = t:poz(p - 56 + w * 78, b, 0.9)
			local n = math.floor(w * 7)
			if n ~= ost then
				ost = n
				E.pyl("trafienie", z, { skala = 1.3, kolor = hex("#FF4D6A") })
			end
			return z
		end, 0.62, 3.4)
		if t.wlasny then K.wstrzasnij(0.45, 0.5) end
	end
end
local POCISK = { yarn = "p_klebek", plane = "p_samolot", wizard = "p_magia", galaxy = "p_magia" }
local PROMIEN = { sunflower = { "#FFD23D", 2.6, 0.32, "#FFF3B0" }, robot = { "#5CE8FF", 1.5, 0.2, "#CFF8FF" } } -- kolor, grubość, czas, kolor iskier
function Z.rzut(t, id, celId, lot)
	local u = t.armia:kot(id)
	if not u then return end
	local x = t.baza and t.baza.po[celId]
	local cel = if x then x.poz + V3((rnd() - 0.5) * x.d.r, 3 + rnd() * 3, x.d.r * 0.5) else t.armia:gdzie(celId)
	if not cel then return end
	local kot = u.t.id
	local pr = PROMIEN[kot]
	if pr then
		-- słonecznik świeci słońcem, robot strzela z oczu
		E.promien(kot, function() return V3(u.x, u.y + (if kot == "robot" then 3.7 else 3.2) * u.s, u.z) - V3(math.sin(u.yaw), 0, math.cos(u.yaw)) * u.s end, function() return if x and x.padl then nil else cel end, pr[3], pr[2] * u.s, hex(pr[1]))
		E.pyl("trafienie", cel, { skala = 1.1, kolor = hex(pr[4]) })
		if t.wlasny then Dz.graj("laser", { tempo = if kot == "robot" then 1.7 else 0.8, co = 0.25, glosnosc = 0.35 }) end
		return
	end
	if kot == "skeleton" then
		-- kość leci, uderza i wraca do łapy
		local od = V3(u.x, u.y + 2.6 * u.s, u.z)
		E.pocisk("p_kosc", od, cel, lot, { luk = 1.5, obrot = 22, os = V3(0, 1, 0), skala = 1.15 * u.s, koniec = function(z)
			E.pyl("trafienie", z, { skala = 0.8 })
			E.pocisk("p_kosc", z, od, 0.32, { luk = 3, obrot = -22, os = V3(0, 1, 0), skala = 1.15 * u.s, cel = function() return t.armia:gdzie(id) end })
		end })
		return
	end
	E.pocisk(POCISK[kot] or "p_klebek", V3(u.x, u.y + 2.6 * u.s, u.z), cel, lot, { luk = if kot == "yarn" then 4 else 1.5, obrot = if kot == "yarn" then 9 else 0, przod = kot ~= "yarn", skala = 1.35 * u.s, slad = if kot == "wizard" or kot == "galaxy" then "zloto" else nil, koniec = function(z) E.pyl(if kot == "wizard" or kot == "galaxy" then "magia" else "trafienie", z, { skala = 0.8 }) end })
end
-- pełna armia: kot z karty leci od gracza jak kula, wali w wieżę i odbija się za kadr
function Z.armata(t, id, war, celId, czas, uid, koszt)
	local x = t.baza and t.baza.po[celId]
	if not x or #t.loty >= (if t.wlasny then 8 else 2) then return end
	local h = uid and H.gracz(uid)
	local od = (h and h.poz or t:poz(0, 0)) + V3((rnd() - 0.5) * 3, 3.4, -1)
	local cel = x.poz + V3((rnd() - 0.5) * x.d.r, min(x.wys * 0.55, 7), x.d.r * 0.7)
	table.insert(t.loty, { u = Armia.sam(id, war, 1.35, t.folder), t = 0, czas = czas, od = od, cel = cel, koszt = koszt or 2, luk = 5 + (cel - od).Magnitude * 0.16, os = V3(rnd() - 0.5, rnd() - 0.5, (rnd() - 0.5) * 0.4).Unit, ob = 10 + rnd() * 8, slad = 0 })
	E.pyl("pop", od, { skala = 1.2 })
	if t.wlasny then
		Dz.graj("wyslij", { tempo = 0.85 + rnd() * 0.4 })
		if h and h.kot then h.kot:gora("atak", 2.6) end
	end
end
function T:trafil(l, cf: CFrame)
	local z, w = cf.Position, 0.8 + l.koszt * 0.17
	E.pyl("wybuch", z, { skala = w })
	E.pyl("trafienie", z, { skala = 1.4 + l.koszt * 0.2 })
	E.pyl("fala", V3(z.X, 0.6, z.Z), { skala = 0.8 + l.koszt * 0.14 })
	E.odlamek(l.u.cz, cf, { v = V3((rnd() - 0.5) * 46, 26 + rnd() * 16, 14 + rnd() * 18), czas = 0.8 + rnd() * 0.2, ziemia = 1.2, koniec = function() Armia.samKoniec(l.u) end })
	if self.wlasny then
		E.pyl("gwiazdki", z, { skala = 1.3 })
		K.wstrzasnij(min(1.5, 0.45 + l.koszt * 0.13), 0.2)
		Dz.graj("lup", { tempo = 0.8 + rnd() * 0.4, co = 0.05 })
		Dz.graj("bum", { tempo = max(0.7, 1.35 - l.koszt * 0.08), glosnosc = min(0.9, 0.35 + l.koszt * 0.08), co = 0.08 })
	end
end
function Z.wybuch(t, id, p, b)
	t.armia.wyb[id] = true
	local z = t:poz(p, b, 4)
	E.pyl("wybuch", z, { skala = 1.7 })
	E.pyl("fala", z - V3(0, 3.6, 0), { skala = 1.7 })
	if t.wlasny then K.wstrzasnij(1.7, 0.35); K.kop(5); Dz.graj("bum") end
end
function Z.strzal(t, id, rodzaj, p, b, lot, kto, wiel)
	local fn
	if kto and kto ~= 0 then
		if kto < 0 then fn = function() return t:bohaterPoz() end else fn = function() return t.armia:gdzie(kto) end end
	end
	t.baza:strzal(id, rodzaj, p, b, lot, fn, wiel)
end
function Z.krol(t, faza, czas) t.baza:fazaKrola(faza, czas); t:glos("krol", faza, czas) end
function Z.polkniety(t, id) t.armia.polk[id] = true; if t.wlasny then Dz.graj("polyka", { co = 0.12, tempo = 0.9 + rnd() * 0.3 }) end end
function Z.banka(t, id) t.armia:wBanke(id); t:glos("banka") end
function Z.pekla(t, id, gracz) t.armia:pekaBanka(id, gracz) end
function Z.powodz(t, id, czas) t.baza:powodz(id, czas); t:glos("powodz") end
function Z.ko(t, uid)
	local h = H.gracz(uid)
	if h then h.ko = true; E.pyl("gwiazdki", (h.poz or t:poz(0, 0)) + V3(0, 3, 0)) end
	t:glos("ko", uid)
end
function Z.wstal(t, uid)
	local h = H.gracz(uid)
	if h then h.ko = false; if h.poz then E.pyl("swiatlo", h.poz, { skala = 0.5 }) end end
	t:glos("wstal", uid)
end
function Z.szal(t)
	t.armia.szal = true
	t.szalDo = os.clock() + 6
	if t.wlasny then K.kop(10); K.wstrzasnij(0.8, 0.5); Dz.graj("szal") end
	for _, u in t.armia.u do E.pyl("zloto", V3(u.x, 2, u.z)) end
	t:glos("szal")
end
Z.potwor = function() end
------------------------------------------------------------------ koty z ogrodu i z kliniki
function Z.skok(t, id, p, b, czas)
	local u = t.armia:kot(id)
	if not u or u.t.id ~= "frog" then return end
	t.armia.skoki[id] = czas
	if t.wlasny then Dz.graj("sprezyna", { tempo = 1.25, co = 0.08, glosnosc = 0.6 }) end
end
function Z.zaba(t, id, p, b)
	t.armia.skoki[id] = nil
	local z = t:poz(p, b, 0.5)
	E.pyl("fala", z, { skala = 0.9, kolor = hex("#9BE87A") })
	E.pyl("woda", z + V3(0, 1, 0), { kolor = hex("#8CDB5E") })
	E.pyl("wybuch", z + V3(0, 2, 0), { skala = 0.6, kolor = hex("#8CDB5E") })
	if t.wlasny then
		K.wstrzasnij(0.45, 0.14)
		Dz.graj("plusk", { tempo = 1.2, co = 0.08, glosnosc = 0.7 })
		E.napis(z + V3(0, 5, 0), "RIBBIT!", { waga = 1, kolor = hex("#B4F58C"), wielkosc = 40, czas = 0.7 })
	end
end
function Z.zarodniki(t, id)
	local u = t.armia:kot(id)
	if not u then return end
	local z = V3(u.x, u.y + 4 * u.s, u.z)
	E.pyl("para", z, { skala = 0.7, ile = 0.7, kolor = hex("#E9C8FF") })
	E.pyl("pylek", z, { ile = 5, kolor = hex("#FFE9A6") })
	E.pyl("fala", V3(z.X, 0.5, z.Z), { skala = 1.7 * u.s, kolor = hex("#E9C8FF") })
	for _, k in t.armia.u do if (k.x - z.X) ^ 2 + (k.z - z.Z) ^ 2 < 300 then E.pyl("leczenie", V3(k.x, k.y + 2, k.z), { ile = 0.5 }) end end
	if t.wlasny then Dz.graj("szelest", { tempo = 0.8, co = 0.3, glosnosc = 0.6 }) end
end
-- tęcza jednorożca: sześć wstęg przelatuje przez cały tor
local TECZA = { "#FF5C6C", "#FF9A3D", "#FFE14A", "#6EE36B", "#4FB4FF", "#B46BFF" }
function Z.tecza(t, id, p0, czas)
	local od = t.armia:gdzie(id)
	if not od then return end
	local t0 = E.czas
	local function front(): number return p0 + math.clamp((E.czas - t0 - 0.3) / 0.88, 0, 1) * 92 end
	for i, h in TECZA do
		local x = (i - 3.5) * 1.55
		E.promien("tecza", function()
			local ogon = p0 + max(0, (E.czas - t0 - 0.95) / 0.7) * 92 -- koniec wstęgi dogania początek
			return t:poz(min(ogon, front() - 0.5), 0, 4) + V3(od.X - t.x0 + x, math.sin(E.czas * 9 + i * 0.5) * 0.4, 0)
		end, function() return t:poz(front(), 0, 4) + V3((od.X - t.x0) * 0.4 + x * 1.8, math.sin(E.czas * 9 + i * 0.5 + 2) * 0.8, 0) end, 1.6, 4.2, hex(h))
	end
	E.pyl("swiatlo", od, { skala = 1.6, kolor = hex("#FFC4F0") })
	for i = 1, 11 do
		task.delay(0.3 + i * 0.08, function()
			if not t.baza then return end
			local z = t:poz(p0 + i * 8, (od.X - t.x0) * 0.4, 4)
			E.pyl("gwiazdozbior", z, { ile = 0.35, kolor = hex(TECZA[(i - 1) % 6 + 1]) })
			if i % 2 == 0 then E.pyl("wybuch", z, { skala = 0.8, kolor = hex(TECZA[i % 6 + 1]) }) end
			if t.wlasny then K.wstrzasnij(0.5, 0.12) end
		end)
	end
	if t.wlasny then
		Dz.graj("lup", { tempo = 0.6 })
		Dz.graj("fanfara1", { tempo = 1.25, co = 1 })
		E.napis(od + V3(0, 7, 0), "TASTE IT!", { waga = 3, kolor = hex("#FFC4F0"), wielkosc = 60, czas = 1 })
	end
end
function Z.bandaz(t, id, cel, czas)
	local od, x = t.armia:gdzie(id), t.baza.po[cel]
	if not od or not x then return end
	E.pocisk("p_rolka", od + V3(0, 1, 0), x.poz + V3(0, x.wys * 0.4, x.d.r * 0.6), 0.22, { luk = 3, obrot = 22, skala = 0.6 })
	E.pyl("kurz", x.poz + V3(0, 3, x.d.r), { kolor = hex("#FFF9EC"), skala = 1.4 })
	if t.wlasny then Dz.graj("szelest", { tempo = 1.3, co = 0.2 }); E.napis(x.poz + V3(0, x.wys * 0.7, x.d.r), "WRAPPED!", { waga = 2, kolor = hex("#FFF3D6"), wielkosc = 40, czas = 0.8 }) end
end
function Z.reanim(t, id, kto)
	local u, od = t.armia:kot(kto), t.armia:gdzie(id)
	if u then
		u.wstaje = 0.6
		E.pyl("swiatlo", V3(u.x, u.y + 2, u.z), { skala = 0.8, kolor = hex("#B6FFD0") })
		E.pyl("leczenie", V3(u.x, u.y + 2, u.z), { ile = 2 })
	end
	if od then E.promien("lekarz", function() return t.armia:gdzie(id) end, function() return t.armia:gdzie(kto) end, 0.35, 2, hex("#6EF5A0")) end
	if t.wlasny and (u or od) then
		Dz.graj("aniol", { tempo = 1.25, co = 0.3, glosnosc = 0.7 })
		E.napis((if u then V3(u.x, u.y, u.z) else od) + V3(0, 6, 0), "ALL BETTER!", { waga = 2, kolor = hex("#9CF5BE"), wielkosc = 40, czas = 1 })
	end
end
function Z.wampir(t, id, cel)
	local a, b = t.armia:gdzie(id), t.armia:gdzie(cel)
	if a then E.pyl("serca", a + V3(0, 2, 0), { ile = 0.5, kolor = hex("#FF2E4C") }) end
	if b then E.pyl("leczenie", b + V3(0, 1, 0), { kolor = hex("#FF6B7C"), ile = 0.7 }) end
end
function Z.faraon(t, id)
	local p = t.armia:gdzie(id)
	if not p then return end
	E.pyl("swiatlo", p + V3(0, 7, 0), { skala = 1.5 })
	E.pyl("fala", V3(p.X, 0.5, p.Z), { skala = 2.4, kolor = hex("#FFD23D") })
	for _, u in t.armia.u do if (u.x - p.X) ^ 2 + (u.z - p.Z) ^ 2 < 900 then E.pyl("zloto", V3(u.x, u.y + 2, u.z), { ile = 0.5 }) end end
	if t.wlasny then Dz.graj("stempel", { tempo = 0.7, co = 1 }); E.napis(p + V3(0, 9, 0), "BOW.", { waga = 2, kolor = hex("#FFD23D"), wielkosc = 50, czas = 1 }) end
end
function Z.strachy(t, id, cel)
	local p = t.armia:gdzie(cel)
	if not p then return end
	E.pyl("gwiazdki", p + V3(0, 2, 0), { ile = 0.7 })
	if t.wlasny then E.napis(p + V3(0, 3.5, 0), "EEK!", { waga = 1, kolor = hex("#FFD9A6"), wielkosc = 34, czas = 0.7 }) end
end
function T:zdarzenia(l)
	for _, z in l do
		local f = Z[z[1]]
		if f and (self.baza or z[1] == "start" or z[1] == "czeka" or z[1] == "pusty") then
			local ok, blad = pcall(f, self, z[2], z[3], z[4], z[5], z[6], z[7], z[8])
			if not ok then warn("[tor]", z[1], blad) end
		end
	end
end

------------------------------------------------------------------ migawki i klatka
function T:migawka(m)
	if self.faza ~= "trwa" or not self.baza then return end
	local teraz = os.clock()
	local dur = math.clamp(teraz - self.ostT, 0.06, 0.24)
	self.ostT = teraz
	-- stara migawka z poprzedniej bitwy albo spóźniona
	if self.m and m.t < self.m.t - 0.01 and self.m.t - m.t < 50 then return end
	self.m = m
	self.armia:migawka(m.koty, m.wrogowie, teraz, dur)
	self.baza:stan(m.budynki)
	self.baza:trafienia(m.traf)
	if self.wlasny then self.hp, self.ko = m.hp, m.ko end
end
function T:krok(dt: number, teraz: number, lista, cele)
	if self.szalDo and teraz > self.szalDo then self.szalDo = nil; self.armia.szal = false end
	if self.wlasny and self.faza == "trwa" and self.hp then
		self.ko = max(0, (self.ko or 0) - dt)
		H.zycie(self.hp, self.ko, dt)
	end
	if self.baza then
		self.baza.bohater = self:bohaterPoz()
		self.baza:krok(dt, teraz, lista, cele)
	end
	if self.graty then self.graty:krok(dt, teraz, lista, cele) end
	for i = #self.loty, 1, -1 do
		local l = self.loty[i]
		l.t += dt
		local u = min(1, l.t / l.czas)
		local p = l.od:Lerp(l.cel, u) + V3(0, math.sin(u * math.pi) * l.luk, 0)
		local cf = CFrame.new(p) * CFrame.fromAxisAngle(l.os, l.ob * l.t) * CFrame.new(0, -1.6 * l.u.s, 0)
		if u >= 1 then
			table.remove(self.loty, i)
			self:trafil(l, cf)
		else
			Armia.samKrok(l.u, cf, "spadanie", math.floor(l.t * 30) % Sz.klip("spadanie").dl, lista, cele)
			if l.t > l.slad then l.slad = l.t + 0.05; E.pyl("kurz", p, { ile = 0.35, skala = 0.7 }) end
		end
	end
	self.armia:krok(dt, teraz, lista, cele)
	if self.armia.trzask then K.wstrzasnij(self.armia.trzask, 0.15); self.armia.trzask = nil end
end
T.S = S
return T
