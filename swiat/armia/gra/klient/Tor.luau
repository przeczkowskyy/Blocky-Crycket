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
	local t = setmetatable({ nr = nr, x0 = x0, wlasny = wlasny, folder = f, armia = Armia.nowa(x0, f, wlasny), baza = nil, opis = nil, faza = "pusty", m = nil, ostT = -9, bazaSwieza = false, wiesci = {} }, T)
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
	if self.baza then self.baza:zniszcz(); self.baza = nil end
	if self.graty then self.graty:zniszcz(); self.graty = nil end
	self.faza, self.opis = "pusty", nil
end
function T:zniszcz() self:wyczysc(); self.folder:Destroy() end

------------------------------------------------------------------ zdarzenia
local Z = {}
function Z.start(t, opis)
	t.armia:wyczysc()
	if not t.baza or not t.bazaSwieza or not t.opis or t.opis.etap ~= opis.etap or #t.opis.budynki ~= #opis.budynki then
		t:postawBaze(opis)
	else
		-- ta sama baza już stoi: przepinamy tylko numery
		t.opis = opis
		t.baza.po = {}
		for i, o in opis.budynki do local x = t.baza.l[i]; x.id, x.max = o.id, o.max; t.baza.po[o.id] = x end
		if t.wlasny and opis.zloty then t:postawGraty(opis) end
	end
	t.bazaSwieza = false
	t.baza.rzad = 1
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
	if w.wygrana then t.armia.wiwat = true else t.armia:odlec() end
	t:glos("wynik", w)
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
function Z.rzad(t, n) t.baza.rzad = n end
function Z.koniec(t, wyg) if t.wlasny and wyg then K.kop(8) end; t:glos("koniec", wyg) end
function Z.zly(t, id) t.baza:zly(id) end
function Z.unik(t, id) local p = t.armia:gdzie(id); if p and t.wlasny then E.napis(p + V3(0, 3, 0), "MISS", { kolor = hex("#D9C7FF"), wielkosc = 24, czas = 0.6 }) end end
function Z.aniol(t, a, k)
	local p = t.armia:gdzie(k)
	if p then E.pyl("swiatlo", p, { skala = 0.6 }); if t.wlasny then E.napis(p + V3(0, 4, 0), "SAVED!", { kolor = hex("#FFE46B"), wielkosc = 34 }); Dz.graj("aniol") end end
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
local POCISK = { yarn = "p_klebek", plane = "p_samolot", wizard = "p_magia", galaxy = "p_magia" }
function Z.rzut(t, id, celId, lot)
	local u = t.armia:kot(id)
	if not u then return end
	local x = t.baza and t.baza.po[celId]
	local cel = if x then x.poz + V3((rnd() - 0.5) * x.d.r, 3 + rnd() * 3, x.d.r * 0.5) else t.armia:gdzie(celId)
	if not cel then return end
	local kot = u.t.id
	E.pocisk(POCISK[kot] or "p_klebek", V3(u.x, u.y + 2.6 * u.s, u.z), cel, lot, { luk = if kot == "yarn" then 4 else 1.5, obrot = if kot == "yarn" then 9 else 0, przod = kot ~= "yarn", skala = 1.35 * u.s, slad = if kot == "wizard" or kot == "galaxy" then "zloto" else nil, koniec = function(z) E.pyl(if kot == "wizard" or kot == "galaxy" then "magia" else "trafienie", z, { skala = 0.8 }) end })
end
function Z.wybuch(t, id, p, b)
	t.armia.wyb[id] = true
	local z = t:poz(p, b, 4)
	E.pyl("wybuch", z, { skala = 1.7 })
	E.pyl("fala", z - V3(0, 3.6, 0), { skala = 1.7 })
	if t.wlasny then K.wstrzasnij(1.7, 0.35); K.kop(5); Dz.graj("bum") end
end
function Z.strzal(t, id, rodzaj, p, b, lot, kto)
	local fn
	if kto then
		if kto < 0 then fn = function() return t:bohaterPoz() end else fn = function() return t.armia:gdzie(kto) end end
	end
	t.baza:strzal(id, rodzaj, p, b, lot, fn)
end
function Z.krol(t, faza, czas) t.baza:fazaKrola(faza, czas); t:glos("krol", faza, czas) end
function Z.polkniety(t, id) t.armia.polk[id] = true; if t.wlasny then Dz.graj("polyka", { co = 0.12, tempo = 0.9 + rnd() * 0.3 }) end end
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
Z.skok = function() end
function T:zdarzenia(l)
	for _, z in l do
		local f = Z[z[1]]
		if f and (self.baza or z[1] == "start" or z[1] == "czeka" or z[1] == "pusty") then
			local ok, blad = pcall(f, self, z[2], z[3], z[4], z[5], z[6], z[7])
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
end
function T:krok(dt: number, teraz: number, lista, cele)
	if self.szalDo and teraz > self.szalDo then self.szalDo = nil; self.armia.szal = false end
	if self.baza then
		self.baza.bohater = self:bohaterPoz()
		self.baza:krok(dt, teraz, lista, cele)
	end
	if self.graty then self.graty:krok(dt, teraz, lista, cele) end
	self.armia:krok(dt, teraz, lista, cele)
	if self.armia.trzask then K.wstrzasnij(self.armia.trzask, 0.15); self.armia.trzask = nil end
end
T.S = S
return T
