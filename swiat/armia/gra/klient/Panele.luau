--!nonstrict
-- Kocia armia: okna — pudła z szansami, ulepszenia, koty, księga, sklep, dziewięć żyć, nagrody i ustawienia.
local W = game:GetService("ReplicatedStorage"):WaitForChild("Armia")
local D, R = require(W:WaitForChild("Dane")), require(W:WaitForChild("Rachunki"))
local B = require(W:WaitForChild("Bitwa"))
local U = require(script.Parent.Ui)
local G = require(script.Parent.Gracz)
local H = require(script.Parent.Hud)
local Dz = require(script.Parent.Dzwiek)
local P = {}
local hex, n, K = U.hex, U.n, U.K
local min, max, floor = math.min, math.max, math.floor
local zajete = false
local function szczescie(p): number
	local teraz = workspace:GetServerTimeNow()
	return R.szczescie(p, teraz, if (workspace:GetAttribute("SzczescieSerwera") or 0) > teraz then 2 else 1)
end
-- złota minuta mnoży szanse na odmiany; okno zawsze pokazuje prawdziwe szanse następnego pudła
local function odmiany(): (number, any)
	local w, trwa = R.wydarzenie(workspace:GetServerTimeNow(), workspace:GetAttribute("Wydarzenia"))
	return if trwa then w.odmiany else 1, w
end
-- tyle rybek daje jedna wygrana walka na najlepszej bazie gracza (tak samo liczy serwer)
local function wygrana(p): number return B.skala(min(D.OSTATNI, max(1, p.rekord))).rybki * R.mnoznikRybek(p) end
local function czysc(x) for _, c in x:GetChildren() do if c:IsA("GuiObject") then c:Destroy() end end end
local LEWA = Enum.TextXAlignment.Left
local ROBUX = utf8.char(0xE002) -- znak Robuxa wbudowany w czcionki Robloxa
local BRAZ, KARTON = hex("#8A5A33"), hex("#F3D9AE")
local PO_ID: { [string]: any } = {} -- przepustki i produkty po identyfikatorze
for _, l in { D.produkty :: any, D.karnety } do for _, x in l do PO_ID[x.id] = x end end
-- kawałek tektury na papierze: spokojne tło dla rzędów i kafli
local function kafel(rodzic, o)
	return U.pudlo(rodzic, { size = o.size, pos = o.pos, kotw = o.kotw, kolor = o.kolor or KARTON, rog = o.rog or 16, obrys = o.obrys or 3, kolorObrysu = o.kolorObrysu or BRAZ, z = o.z or 3, przycisk = o.przycisk, tnij = o.tnij })
end
-- zwykły napis na papierze: ciemny, bez obrysu
local function opis(rodzic, txt, roz, o)
	o.kolor, o.obrys, o.pismo = o.kolor or K.ciemny, 0, true
	return U.tekst(rodzic, txt, roz, o)
end

------------------------------------------------------------------ PUDŁA: każde z własną tablicą szans
local pud = { nr = 1 }
local function budujPudla()
	local w = U.okno("pudla", { tytul = "MYSTERY BOXES", kolor = K.pom, ikona = "karton", w = 944, h = 482, naOtwarcie = function(nr, szczesliwe)
		local p = G.p
		pud.sz5 = szczesliwe == true
		if nr then pud.nr = nr else
			for i = 1, #D.skrzynki do if R.odblokowana(p, i) then pud.nr = i end end
			for i = #D.skrzynki, 1, -1 do if (p.darmowe[D.skrzynki[i].id] or 0) > 0 then pud.nr = i; break end end
		end
		-- wybrane pudło na środku listy, żeby było widać też następne zamknięte
		local function przewin(czas: number)
			local ce = Vector2.new(0, max(0, (pud.nr - 3) * 77 * U.skala))
			if czas > 0 then U.ruch(pud.lista, czas, { CanvasPosition = ce }) else pud.lista.CanvasPosition = ce end
		end
		przewin(0)
		task.delay(0.27, przewin, 0.3) -- długość listy znana jest dopiero, gdy okno urośnie do pełnej wielkości
		P.odswiezPudla()
	end })
	pud.lista = U.przewijaj(w.t, { size = UDim2.new(0, 206, 1, -2), pos = UDim2.fromOffset(-4, 1) })
	n("UIListLayout", { Padding = UDim.new(0, 7), SortOrder = Enum.SortOrder.LayoutOrder }, pud.lista)
	pud.kafle = {}
	for i, s in D.skrzynki do
		local k = kafel(pud.lista, { size = UDim2.new(1, 0, 0, 70), przycisk = true })
		k.LayoutOrder = i
		U.klik(k, function() pud.nr = i; pud.sz5 = false; P.odswiezPudla() end)
		local ik = U.ikona(k, s.id, { size = UDim2.fromOffset(70, 70), pos = UDim2.new(0, -4, 0.5, 0), kotw = Vector2.new(0, 0.5), z = 4 })
		U.tekst(k, s.nazwa, 18, { size = UDim2.new(1, -72, 0, 24), pos = UDim2.fromOffset(66, 9), x = LEWA, maks = true, z = 5 })
		local ry = U.ikona(k, "ryba", { size = UDim2.fromOffset(26, 26), pos = UDim2.fromOffset(65, 35), z = 5 })
		local c = U.tekst(k, "", 22, { size = UDim2.new(1, -72, 0, 26), pos = UDim2.fromOffset(66, 35), x = LEWA, z = 5, kolor = K.zolty, maks = true })
		local z, zt = U.znaczek(k, { pos = UDim2.fromOffset(56, 12) }) -- na rogu obrazka, żeby nie zasłaniał nazwy
		pud.kafle[i] = { k = k, ik = ik, c = c, z = z, zt = zt, ry = ry }
	end
	local pr = n("Frame", { Size = UDim2.new(1, -208, 1, 0), Position = UDim2.fromOffset(208, 0), ZIndex = 3 }, w.t)
	pud.nazwa = U.tekst(pr, "", 30, { size = UDim2.new(0, 268, 0, 36), pos = UDim2.fromOffset(4, 3), x = LEWA, z = 4, maks = true })
	local a = U.plytka(pr, { size = UDim2.fromOffset(156, 38), pos = UDim2.new(1, -272, 0, 2), kotw = Vector2.new(1, 0), rog = 19 })
	U.ikona(a, "i_koniczyna", { size = UDim2.fromOffset(48, 48), pos = UDim2.new(0, -8, 0.5, 0), kotw = Vector2.new(0, 0.5), z = 5 })
	pud.szcz = U.tekst(a, "", 22, { size = UDim2.new(1, -50, 1, 0), pos = UDim2.fromOffset(42, 0), z = 5, maks = true })
	local c = U.plytka(pr, { size = UDim2.fromOffset(256, 38), pos = UDim2.new(1, -4, 0, 2), kotw = Vector2.new(1, 0), rog = 19 })
	U.ikona(c, "i_gwiazda", { size = UDim2.fromOffset(44, 44), pos = UDim2.new(0, -6, 0.5, -1), kotw = Vector2.new(0, 0.5), z = 5 })
	pud.dzies = U.tekst(c, "", 20, { size = UDim2.new(1, -54, 1, 0), pos = UDim2.fromOffset(42, 0), z = 5, maks = true, kolor = K.zolty })
	pud.karty = n("Frame", { Size = UDim2.new(1, 0, 0, 222), Position = UDim2.fromOffset(0, 48), ZIndex = 3 }, pr)
	n("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center, Padding = UDim.new(0, 8), SortOrder = Enum.SortOrder.LayoutOrder }, pud.karty)
	pud.odm = U.tekst(pr, "", 19, { size = UDim2.new(1, -8, 0, 28), pos = UDim2.fromOffset(4, 276), z = 4, rich = true, maks = true })
	-- dotknięta karta mówi, co robi ten kot
	pud.op = U.plytka(pr, { size = UDim2.new(1, -8, 0, 36), pos = UDim2.fromOffset(4, 272), rog = 18, przezr = 0.08, z = 7 })
	pud.op.Visible = false
	pud.opI = U.ikona(pud.op, "r_tank", { size = UDim2.fromOffset(44, 44), pos = UDim2.new(0, 2, 0.5, -1), kotw = Vector2.new(0, 0.5), z = 8 })
	pud.opT = U.tekst(pud.op, "", 19, { size = UDim2.new(1, -62, 1, 0), pos = UDim2.fromOffset(50, 0), x = LEWA, z = 8, rich = true, maks = true, pismo = true, obrys = 0 })
	local d = n("Frame", { Size = UDim2.new(1, 0, 0, 90), Position = UDim2.new(0, 0, 1, -92), ZIndex = 4 }, pr)
	pud.b1 = U.przycisk(d, { size = UDim2.new(0, 272, 1, 0), pos = UDim2.fromOffset(2, 0), kolor = K.ziel, tekst = "OPEN", roz = 44, pod = "25", podRoz = 22, fn = function() P.otworz(1) end })
	pud.b3 = U.przycisk(d, { size = UDim2.new(0, 136, 1, 0), pos = UDim2.fromOffset(282, 0), kolor = K.pom, tekst = "x3", roz = 38, pod = "", podRoz = 19, fn = function() P.otworz(3) end })
	pud.b8 = U.przycisk(d, { size = UDim2.new(0, 136, 1, 0), pos = UDim2.fromOffset(426, 0), kolor = K.roz, tekst = "x8", roz = 38, pod = "", podRoz = 19, fn = function() P.otworz(8) end })
	pud.auto = U.przycisk(d, { size = UDim2.new(0, 136, 1, 0), pos = UDim2.fromOffset(570, 0), kolor = K.nieb, tekst = "AUTO", roz = 32, pod = "", podRoz = 18, fn = function()
		if G.p.karnety.auto then P.otworz(if G.p.rekord >= 8 then 8 elseif G.p.rekord >= 3 then 3 else 1, true) else U.otworz("sklep") end
	end })
	-- te same pudła za Robuxy: dokładne szanse widać tuż nad ceną
	pud.r = {}
	for i, q in { { "pudla3", "3 BOXES" }, { "pudla10", "10 BOXES" } } do
		pud.r[i] = U.przycisk(d, { size = UDim2.new(0, 344, 1, 0), pos = UDim2.fromOffset(2 + (i - 1) * 360, 0), kolor = K.ziel, tekst = ROBUX .. PO_ID[q[1]].cena, roz = 40, pod = q[2] .. (if PO_ID[q[1]].dop then "   " .. PO_ID[q[1]].dop else ""), podRoz = 20, fn = function() P.kup(q[1]) end })
	end
	pud.zam = U.tekst(pr, "", 34, { size = UDim2.new(1, 0, 0, 90), pos = UDim2.new(0, 0, 1, -92), z = 6, kolor = hex("#FFB0BC") })
end
local function opiszKota(id: string)
	local k = D.koty[id]
	local kl = D.klasy[k.klasa]
	U.zmienIkone(pud.opI, kl.ikona)
	pud.opT.Text = '<font color="' .. kl.kolor .. '">' .. U.imie(id) .. "</font>  " .. k.umie
	pud.op.Visible = true
	local ja = {}
	pud.opJa = ja
	task.delay(6, function() if pud.opJa == ja then pud.op.Visible = false end end)
end
function P.odswiezPudla()
	local p = G.p
	if not p or not pud.lista then return end
	for i, s in D.skrzynki do
		local k = pud.kafle[i]
		local ot = R.odblokowana(p, i)
		k.k.BackgroundColor3 = if i == pud.nr then K.zolty elseif ot then KARTON else hex("#B9AAB9")
		k.ik.ImageColor3 = if ot then Color3.new(1, 1, 1) else hex("#2A1633")
		local dar = p.darmowe[s.id] or 0
		local cena = ot and dar == 0
		k.ry.Visible = cena
		k.c.Position = UDim2.fromOffset(if cena then 94 else 66, 35)
		k.c.Size = UDim2.new(1, if cena then -100 else -72, 0, 26)
		k.c.Text = if not ot then "BASE " .. s.baza elseif dar > 0 then "FREE x" .. dar else R.skrot(s.cena)
		k.c.TextColor3 = if not ot then hex("#FFB0BC") elseif dar > 0 then hex("#9CF58C") else K.zolty
		k.z.Visible = dar > 0
		k.zt.Text = tostring(min(dar, 99))
	end
	local s = D.skrzynki[pud.nr]
	local ot = R.odblokowana(p, pud.nr)
	local sz5 = pud.sz5 and ot
	pud.nazwa.Text = if sz5 then "LUCKY " .. s.nazwa else s.nazwa
	if pud.opNr ~= pud.nr then pud.opNr = pud.nr; pud.op.Visible = false end
	local sz = szczescie(p) * (if sz5 then 5 else 1)
	local l = (p.licznik[s.id] or 0) % 10
	pud.szcz.Text = "x" .. string.format("%.3g", sz) .. " LUCK"
	local zl = D.ZLOTE_PUDLO - (p.otwarte.razem or 0) -- siódme pudło w życiu: pewny złoty kot
	pud.dzies.Text = if zl == 1 then "NEXT: GOLDEN CAT!" elseif zl > 1 then "GOLDEN CAT IN " .. zl elseif l == 9 then "NEXT BOX: 5x LUCK!" else "5x LUCK IN " .. (10 - l)
	local szanse = R.szanse(pud.nr, sz * (if l == 9 then 5 else 1))
	czysc(pud.karty)
	for i, q in s.koty do
		local k = D.koty[q.kot]
		local r = D.rzadkosci[k.rzadkosc]
		local kl = D.klasy[k.klasa]
		local znam = p.ksiega[q.kot .. "1"] or p.ksiega[q.kot .. "2"] or p.ksiega[q.kot .. "3"]
		local m = n("Frame", { Size = UDim2.new(0, 110, 1, 0), LayoutOrder = i, ZIndex = 3 }, pud.karty)
		local f = U.kartaKota(m, q.kot, { size = UDim2.fromOffset(110, 152), cien = not znam and not ot, nazwaRoz = 20, przycisk = true, z = 3 })
		U.klik(f, function() if znam or ot then opiszKota(q.kot) end end)
		U.tekst(m, if znam or ot then kl.nazwa else r.nazwa, 17, { size = UDim2.new(1, 4, 0, 20), pos = UDim2.fromOffset(-2, 153), z = 5, maks = true, kolor = if znam or ot then hex(kl.kolor) else hex(r.napis or r.kolor) })
		U.tekst(m, U.szansaK(1 / szanse[i]), 26, { size = UDim2.new(1, 2, 0, 28), pos = UDim2.fromOffset(-1, 172), z = 5, maks = true, kolor = if k.rzadkosc == "secret" then hex("#FF9A2E") elseif k.rzadkosc == "common" then Color3.new(1, 1, 1) else hex(r.kolor) })
		opis(m, R.procent(szanse[i]), 18, { size = UDim2.new(1, 0, 0, 20), pos = UDim2.fromOffset(0, 200), z = 5 })
		if ot and not znam then
			local nw = U.tasma(m, "NEW!", { size = UDim2.fromOffset(62, 28), pos = UDim2.new(1, 6, 0, 4), kotw = Vector2.new(1, 0.5), kolor = K.czer, roz = 18, z = 9, obrot = 10 })
			nw.Name = "nowy"
		end
	end
	local mo, wyd = odmiany()
	local so = sz * mo * (if l == 9 then 5 else 1)
	local tt = min(1, so / D.odmiany[3].szansa)
	local zz = if zl == 1 then 1 - tt else min(1 - tt, so / D.odmiany[2].szansa)
	pud.odm.Text = (if mo > 1 then '<font color="#8CE8FF">' .. wyd.nazwa .. " x" .. mo .. "!</font>   " else "") .. '<font color="#FFD53D">GOLDEN x2 POWER: ' .. R.procent(zz) .. '</font>    <font color="#FF9AC4">RAINBOW x5 POWER: ' .. R.procent(tt) .. "</font>"
	local dar = p.darmowe[s.id] or 0
	local function cena(ile) local c = max(0, ile - dar) * s.cena; return if c == 0 then "FREE" else R.skrot(c) .. " FISH", p.rybki >= c end
	for _, q in { { pud.b1, 1, 0, K.ziel }, { pud.b3, 3, 3, K.pom }, { pud.b8, 8, 8, K.roz } } do
		local b, ile, od, kol = q[1], q[2], q[3], q[4]
		b.b.Visible = ot and not sz5
		local wolno = p.rekord >= od or p.karnety.auto
		local c, stac = cena(ile)
		b.pod.Text = if wolno then c else "BASE " .. od
		b.kolor(if wolno and stac then kol else K.szary)
	end
	pud.auto.b.Visible = ot and not sz5
	for _, q in pud.r do q.b.Visible = sz5 end
	pud.auto.pod.Text = if p.karnety.auto then "ON" else "GET PASS"
	pud.zam.Text = if ot then "" else "BEAT BASE " .. s.baza .. " TO UNLOCK"
end
-- otwarcie: serwer losuje od razu, klient robi przedstawienie
function P.otworz(ile: number, auto: boolean?)
	if zajete then return end
	local p, s = G.p, D.skrzynki[pud.nr]
	local koszt = max(0, ile - (p.darmowe[s.id] or 0)) * s.cena
	if p.rybki < koszt then
		Dz.graj("odmowa")
		H.komunikat("You need " .. R.skrot(koszt - p.rybki) .. " more fish. Smash a base!", K.zolty, 2.5, "ryba")
		return
	end
	zajete = true
	local w = G.prosba("otworz", pud.nr, ile)
	zajete = false
	if not w then return end
	if w.zamkniete then Dz.graj("odmowa"); H.komunikat("Beat base " .. w.zamkniete .. " first!", K.zolty, 2.5, "i_klodka"); return end
	if w.brak then Dz.graj("odmowa"); return end
	U.zamknij(true)
	P.pokazLosowanie(w, { auto = auto, nr = pud.nr, ile = ile })
end
P.pokazLosowanie = function() end -- podstawia Start (Otwieranie)

------------------------------------------------------------------ PÓŁKA: przedmioty dla własnego kota gracza
local po = {}
local function mocTxt(x: number): string return "x" .. (string.gsub(string.gsub(string.format("%.2f", x), "0+$", ""), "%.$", "")) end
local function budujPolke()
	local w = U.okno("polka", { tytul = "KNOCK IT OFF!", kolor = K.morski, ikona = "duck", w = 944, h = 482, naOtwarcie = function() po.wyb = nil; P.odswiezPolke() end })
	po.karty = n("Frame", { Size = UDim2.new(1, 0, 0, 210), Position = UDim2.fromOffset(0, 4), ZIndex = 3 }, w.t)
	n("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center, Padding = UDim.new(0, 9), SortOrder = Enum.SortOrder.LayoutOrder }, po.karty)
	po.info = kafel(w.t, { size = UDim2.new(1, -8, 0, 92), pos = UDim2.fromOffset(4, 216), kolor = hex("#3A2147"), kolorObrysu = K.obrys })
	po.infoI = U.ikona(po.info, "spoon", { size = UDim2.fromOffset(92, 92), pos = UDim2.new(0, 0, 0.5, 0), kotw = Vector2.new(0, 0.5), z = 5 })
	po.infoN = U.tekst(po.info, "", 25, { size = UDim2.new(1, -290, 0, 30), pos = UDim2.fromOffset(100, 6), x = LEWA, z = 5, maks = true, rich = true })
	po.infoO = U.tekst(po.info, "", 20, { size = UDim2.new(1, -290, 0, 24), pos = UDim2.fromOffset(100, 36), x = LEWA, z = 5, maks = true, kolor = hex("#9CF58C"), pismo = true, obrys = 0 })
	po.infoS = U.tekst(po.info, "", 18, { size = UDim2.new(1, -290, 0, 22), pos = UDim2.fromOffset(100, 62), x = LEWA, z = 5, maks = true, kolor = hex("#FFE6BF") })
	po.b = U.przycisk(po.info, { size = UDim2.fromOffset(170, 70), pos = UDim2.new(1, -10, 0.5, 0), kotw = Vector2.new(1, 0.5), kolor = K.ziel, tekst = "EQUIP", roz = 28, z = 5, fn = function()
		local p = G.p
		if not po.wyb or p.przedmiot == po.wyb or (p.przedmioty[po.wyb] or 0) < 1 then Dz.graj("odmowa"); return end
		p.przedmiot = po.wyb
		P.odswiezPolke()
		G.prosba("przedmiot", po.wyb)
	end })
	po.b1 = U.przycisk(w.t, { size = UDim2.fromOffset(300, 88), pos = UDim2.new(0, 4, 1, -90), kolor = K.ziel, tekst = "PUSH ONE", roz = 40, pod = "", podRoz = 22, z = 4, fn = function() P.polka(1) end })
	po.b5 = U.przycisk(w.t, { size = UDim2.fromOffset(290, 88), pos = UDim2.new(0, 314, 1, -90), kolor = K.pom, tekst = "PUSH ALL " .. D.POLKA.ile, roz = 36, pod = "", podRoz = 20, z = 4, fn = function() P.polka(D.POLKA.ile) end })
	local l = U.plytka(w.t, { size = UDim2.fromOffset(180, 40), pos = UDim2.new(1, -60, 1, -88), kotw = Vector2.new(1, 0), rog = 20 })
	U.ikona(l, "i_koniczyna", { size = UDim2.fromOffset(50, 50), pos = UDim2.new(0, -8, 0.5, 0), kotw = Vector2.new(0, 0.5), z = 5 })
	po.szcz = U.tekst(l, "", 22, { size = UDim2.new(1, -54, 1, 0), pos = UDim2.fromOffset(46, 0), z = 5, maks = true })
	opis(w.t, "SAME ITEM = +1 LEVEL", 19, { size = UDim2.fromOffset(290, 26), pos = UDim2.new(1, -4, 1, -38), kotw = Vector2.new(1, 0), z = 5 })
end
function P.odswiezPolke()
	local p = G.p
	if not p or not po.karty then return end
	local sz = szczescie(p)
	local szanse = R.szansePolki(sz)
	if not po.wyb then po.wyb = p.przedmiot or "spoon" end
	czysc(po.karty)
	for i, x in D.przedmioty do
		local r = D.rzadkosci[x.rzadkosc]
		local lvl = R.lvlPrzedmiotu(p, x.id)
		local kol = if x.rzadkosc == "secret" then hex("#FF9A2E") elseif x.rzadkosc == "common" then Color3.new(1, 1, 1) else hex(r.kolor)
		local m = n("Frame", { Size = UDim2.new(0, 116, 1, 0), LayoutOrder = i, ZIndex = 3 }, po.karty)
		if po.wyb == x.id then
			local g = n("Frame", { Size = UDim2.fromOffset(126, 171), Position = UDim2.fromOffset(-5, -5), BackgroundColor3 = K.zolty, ZIndex = 2 }, m)
			U.rog(g, 20)
			U.obrys(g, 2, BRAZ)
		end
		local f = U.kartaRzeczy(m, x.id, { size = UDim2.fromOffset(116, 161), lvl = lvl, podpis = if lvl > 0 then "LEVEL " .. lvl else "???", podpisRoz = 20, podpisKolor = if lvl > 0 then hex("#9CF58C") else Color3.new(1, 1, 1), nazwa = false, przycisk = true, z = 3 })
		U.tekst(m, U.szansaK(1 / szanse[i]), 25, { size = UDim2.new(1, 0, 0, 28), pos = UDim2.fromOffset(0, 162), z = 5, maks = true, kolor = kol })
		opis(m, R.procent(szanse[i]), 17, { size = UDim2.new(1, 0, 0, 19), pos = UDim2.fromOffset(0, 189), z = 5 })
		if p.przedmiot == x.id then U.tasma(m, "IN PAW", { size = UDim2.fromOffset(104, 32), pos = UDim2.new(1, 10, 0, 4), kotw = Vector2.new(1, 0.5), kolor = K.ziel, roz = 18, z = 9, obrot = 6 }) end
		U.klik(f, function() po.wyb = x.id; P.odswiezPolke() end)
	end
	local x = U.rzeczP(po.wyb)
	local r, lvl = D.rzadkosci[x.rzadkosc], R.lvlPrzedmiotu(p, x.id)
	U.zmienIkone(po.infoI, U.ikonaRzeczy(x.id))
	po.infoI.ImageColor3 = if lvl > 0 then Color3.new(1, 1, 1) else hex("#120818")
	po.infoN.Text = string.upper(x.nazwa) .. '  <font color="' .. (if x.rzadkosc == "secret" then "#FF9A2E" else r.kolor) .. '">' .. r.nazwa .. "</font>"
	po.infoO.Text = x.opis
	po.infoS.Text = "YOUR CAT HITS " .. mocTxt(if lvl > 0 then R.mocPrzedmiotu(p, x) else x.moc) .. " HARDER" .. (if lvl >= D.POLKA.maks then "   MAX LEVEL" elseif lvl > 0 then "   LEVEL " .. lvl .. "/" .. D.POLKA.maks else "")
	po.b.t.Text = if lvl == 0 then "NOT FOUND" elseif p.przedmiot == x.id then "IN PAW" else "EQUIP"
	po.b.kolor(if lvl == 0 then K.szary elseif p.przedmiot == x.id then K.zolty else K.ziel)
	po.szcz.Text = "x" .. string.format("%.3g", sz) .. " LUCK"
	local c, dar = B.cenaPolki(p.rekord), p.pchniecia or 0
	for _, q in { { po.b1, 1, K.ziel }, { po.b5, D.POLKA.ile, K.pom } } do
		local koszt = max(0, q[2] - dar) * c
		q[1].pod.Text = if koszt == 0 then (if q[2] == 1 then "FREE x" .. dar else "FREE") else R.skrot(koszt) .. " FISH"
		q[1].kolor(if p.rybki >= koszt then q[3] else K.szary)
	end
end
function P.polka(ile: number)
	if zajete then return end
	local p = G.p
	local koszt = max(0, ile - (p.pchniecia or 0)) * B.cenaPolki(p.rekord)
	if p.rybki < koszt then
		Dz.graj("odmowa")
		H.komunikat("You need " .. R.skrot(koszt - p.rybki) .. " more fish. Smash a base!", K.zolty, 2.5, "ryba")
		return
	end
	zajete = true
	local w = G.prosba("polka", ile)
	zajete = false
	if not w or not w.rzeczy then Dz.graj("odmowa"); return end
	U.zamknij(true)
	P.pokazLosowanie(w, { nr = "polka", ile = ile })
end

------------------------------------------------------------------ ULEPSZENIA
local ul = { k = {} }
local IKU = { sila = "i_miecz", armia = "i_armia", pazury = "i_pazury", energia = "i_piorun", rybki = "ryba", szczescie = "i_koniczyna", drzemka = "i_ksiezyc", szybkosc = "i_lapa" }
local function razy(x: number): string return "x" .. (if x < 100 then string.format("%.2f", x) else R.skrot(x)) end
local function efekt(p, id: string, l: number): string
	if id == "sila" then return razy(1.12 ^ l)
	elseif id == "armia" then return tostring(D.ARMIA0 + l + (if p.karnety.wiecej then 6 else 0)) .. " cats"
	elseif id == "pazury" then return razy(1.14 ^ l)
	elseif id == "energia" then return "+" .. 7 * l .. "%"
	elseif id == "rybki" then return "+" .. 10 * l .. "%"
	elseif id == "szczescie" then return "x" .. string.format("%.2f", 1 + 0.06 * l)
	elseif id == "drzemka" then return "+" .. 15 * l .. "%"
	else return "+" .. math.floor(0.8 * l / D.BOHATER.pred * 100 + 0.5) .. "%" end
end
local function budujUlep()
	local w = U.okno("ulep", { tytul = "UPGRADES", kolor = K.nieb, ikona = "i_wyzej", w = 944, h = 482, naOtwarcie = function() P.odswiezUlep() end })
	local s = U.przewijaj(w.t, {})
	n("UIGridLayout", { CellSize = UDim2.new(0.5, -6, 0, 94), CellPadding = UDim2.fromOffset(10, 7), SortOrder = Enum.SortOrder.LayoutOrder }, s)
	for i, u in D.ulepszenia do
		local k = kafel(s, { size = UDim2.new() })
		k.LayoutOrder = i
		U.ikona(k, IKU[u.id], { size = UDim2.fromOffset(84, 84), pos = UDim2.new(0, 2, 0.5, 0), kotw = Vector2.new(0, 0.5), z = 4 })
		U.tekst(k, u.nazwa, 24, { size = UDim2.new(1, -250, 0, 28), pos = UDim2.fromOffset(92, 6), x = LEWA, z = 5, maks = true })
		opis(k, u.opis, 17, { size = UDim2.new(1, -250, 0, 20), pos = UDim2.fromOffset(93, 35), x = LEWA, z = 5, maks = true })
		local tt = U.tekst(k, "", 21, { size = UDim2.new(1, -250, 0, 25), pos = UDim2.fromOffset(92, 58), x = LEWA, z = 5, maks = true, rich = true })
		local b
		b = U.przycisk(k, { size = UDim2.fromOffset(144, 76), pos = UDim2.new(1, -8, 0.5, 0), kotw = Vector2.new(1, 0.5), kolor = K.ziel, tekst = "0", roz = 28, ikona = "ryba", wciecie = 50, ikonaRoz = 0.74, z = 5, fn = function() P.ulepsz(u.id, 1) end })
		-- przytrzymanie kupuje dalej
		b.b.MouseButton1Down:Connect(function()
			local ja = {}
			ul.trzyma = ja
			task.delay(0.45, function() while ul.trzyma == ja and U.otwarte == w do P.ulepsz(u.id, 1); task.wait(0.09) end end)
		end)
		b.b.MouseButton1Up:Connect(function() ul.trzyma = nil end)
		b.b.MouseLeave:Connect(function() ul.trzyma = nil end)
		ul.k[u.id] = { k = k, t = tt, b = b }
	end
end
local wDrodze = 0
function P.ulepsz(id: string, ile: number)
	local p = G.p
	local u = R.ulep(id) :: any
	local l = R.lvl(p, id)
	local c = R.cenaUlepszenia(id, l)
	if l >= u.max or p.rybki < c then Dz.graj("odmowa", { co = 0.4 }); return end
	if wDrodze > 3 then return end
	-- pokazujemy skutek od razu, serwer i tak przyśle prawdziwy stan
	p.rybki -= c
	p.ulep[id] = l + 1
	p.moc = R.mocArmii(p)
	Dz.graj("ulepsz", { tempo = 0.95 + (l % 8) * 0.05 })
	local k = ul.k[id]
	if k then
		local s = k.k:FindFirstChildOfClass("UIScale") or n("UIScale", {}, k.k)
		s.Scale = 1.05
		U.ruch(s, 0.16, { Scale = 1 })
	end
	P.odswiezUlep()
	wDrodze += 1
	G.prosba("ulepsz", id, ile)
	wDrodze -= 1
	if P.poUlepszeniu then P.poUlepszeniu(id) end
end
function P.odswiezUlep()
	local p = G.p
	if not p then return end
	for _, u in D.ulepszenia do
		local k = ul.k[u.id]
		if not k then continue end
		local l = R.lvl(p, u.id)
		if l >= u.max then
			k.t.Text = "LV " .. l .. "  " .. efekt(p, u.id, l)
			k.b.t.Text = "MAX"
			k.b.kolor(K.zolty)
		else
			k.t.Text = "LV " .. l .. "  " .. efekt(p, u.id, l) .. '  <font color="#8CFF7A">' .. efekt(p, u.id, l + 1) .. "</font>"
			local c = R.cenaUlepszenia(u.id, l)
			k.b.t.Text = R.skrot(c)
			k.b.kolor(if p.rybki >= c then K.ziel else K.szary)
		end
	end
end

------------------------------------------------------------------ KOTY: kolekcja, duża karta wybranego kota i pary przyjaciół
local ko = { zak = 1 }
local function znany(p, id: string): boolean return (p.ksiega[id .. "1"] or p.ksiega[id .. "2"] or p.ksiega[id .. "3"]) ~= nil end
-- pary, w których gra ten kot: { numer, drugi kot }
local function paryKota(id: string)
	local l = {}
	for i, q in D.pary do
		if q.a == id then table.insert(l, { i, q.b }) elseif q.b == id then table.insert(l, { i, q.a }) end
	end
	return l
end
local function buzia(rodzic, id: string, znam: boolean, o)
	local f = U.pudlo(rodzic, { size = o.size, pos = o.pos, kotw = o.kotw, kolor = if znam then hex(D.rzadkosci[D.koty[id].rzadkosc].kolor) else hex("#8F8399"), rog = 14, obrys = 3, z = o.z or 4, przycisk = o.przycisk, tnij = true })
	local i = U.ikona(f, "kot_" .. id, { size = UDim2.fromScale(1.12, 1.12), kotw = Vector2.new(0.5, 0.5), pos = UDim2.fromScale(0.5, 0.52), z = 5 })
	if not znam then i.ImageColor3 = hex("#2A1633") end
	return f
end
local function budujKoty()
	local w = U.okno("koty", { tytul = "MY CATS", kolor = K.nieb, ikona = "i_koty", w = 944, h = 482, naOtwarcie = function(z) ko.wyb = nil; ko.zak = z or 1; P.odswiezKoty() end })
	ko.z1 = U.przycisk(w.t, { size = UDim2.fromOffset(120, 50), pos = UDim2.fromOffset(2, 0), kolor = K.nieb, tekst = "CATS", roz = 25, z = 4, fn = function() ko.zak = 1; P.odswiezKoty() end })
	ko.z2 = U.przycisk(w.t, { size = UDim2.fromOffset(196, 50), pos = UDim2.fromOffset(128, 0), kolor = K.nieb, tekst = "DUOS", roz = 25, ikona = "i_para", ikonaRoz = 0.95, wciecie = 58, z = 4, fn = function() ko.zak = 2; P.odswiezKoty() end })
	-- zakładka z kotami
	ko.lewa = n("Frame", { Size = UDim2.new(0, 592, 1, 0), ZIndex = 3 }, w.t)
	ko.bNaj = U.przycisk(ko.lewa, { size = UDim2.fromOffset(128, 50), pos = UDim2.fromOffset(330, 0), kolor = K.ziel, tekst = "BEST TEAM", roz = 20, z = 4, fn = function() G.prosba("talia", "najlepsza"); P.odswiezKoty() end })
	local b = U.przycisk(ko.lewa, { size = UDim2.fromOffset(128, 50), pos = UDim2.fromOffset(464, 0), kolor = K.fiol, tekst = "MERGE ALL", roz = 20, z = 4, fn = function()
		local l = G.prosba("polacz")
		if l and #l > 0 then
			Dz.graj("polacz")
			local x = l[#l]
			for _, q in l do if R.mocKlucza(q[1]) > R.mocKlucza(x[1]) then x = q end end
			ko.wyb = x[1]
		else
			Dz.graj("odmowa")
		end
		P.odswiezKoty()
	end })
	ko.zn = U.znaczek(b.b)
	ko.lista = U.przewijaj(ko.lewa, { size = UDim2.new(1, 0, 1, -58), pos = UDim2.fromOffset(-4, 56) })
	n("UIListLayout", { Padding = UDim.new(0, 5), SortOrder = Enum.SortOrder.LayoutOrder }, ko.lista)
	ko.t1 = U.tekst(ko.lista, "", 22, { size = UDim2.new(1, 0, 0, 26), x = LEWA, z = 4, rich = true })
	ko.t1.LayoutOrder = 1
	ko.t2 = U.tekst(ko.lista, "ALL CATS", 22, { size = UDim2.new(1, 0, 0, 28), x = LEWA, z = 4, rich = true })
	ko.t2.LayoutOrder = 3
	for i, k in { "druz", "reszta" } do
		local f = n("Frame", { Size = UDim2.new(1, 0, 0, 0), AutomaticSize = Enum.AutomaticSize.Y, LayoutOrder = i * 2, ZIndex = 3 }, ko.lista)
		n("UIGridLayout", { CellSize = UDim2.fromOffset(106, 147), CellPadding = UDim2.fromOffset(8, 9), SortOrder = Enum.SortOrder.LayoutOrder }, f)
		ko[k] = f
	end
	-- duża karta: kim jest, co robi jego klasa, co umie on sam i z kim się przyjaźni
	local i = kafel(w.t, { size = UDim2.new(0, 314, 1, 0), pos = UDim2.new(1, 0, 0, 0), kotw = Vector2.new(1, 0), kolor = hex("#3A2147"), kolorObrysu = K.obrys, rog = 20 })
	ko.info = i
	ko.infoK = n("Frame", { Size = UDim2.fromOffset(104, 144), Position = UDim2.fromOffset(10, 10), ZIndex = 4 }, i)
	ko.infoN = U.tekst(i, "", 26, { size = UDim2.new(1, -134, 0, 32), pos = UDim2.fromOffset(124, 8), x = LEWA, z = 5, maks = true })
	ko.infoR = U.tekst(i, "", 18, { size = UDim2.new(1, -134, 0, 20), pos = UDim2.fromOffset(124, 40), x = LEWA, z = 5, maks = true })
	ko.staty = {}
	for q, s in { { "HP", hex("#9CF58C") }, { "DMG", hex("#FFB36B") }, { "COST", hex("#8CE8FF") } } do
		local y = 66 + (q - 1) * 30
		local f = U.plytka(i, { size = UDim2.new(1, -134, 0, 27), pos = UDim2.fromOffset(124, y), rog = 10, przezr = 0.2 })
		U.tekst(f, s[1], 17, { size = UDim2.new(0, 60, 1, 0), pos = UDim2.fromOffset(9, 0), x = LEWA, z = 5, kolor = s[2] })
		ko.staty[q] = U.tekst(f, "", 21, { size = UDim2.new(1, -68, 1, 0), pos = UDim2.new(1, -9, 0, 0), kotw = Vector2.new(1, 0), x = Enum.TextXAlignment.Right, z = 5, maks = true })
	end
	local function wiersz(y: number, wys: number)
		local ik = U.ikona(i, "i_gwiazda", { size = UDim2.fromOffset(46, 46), pos = UDim2.new(0, 8, 0, y + wys / 2), kotw = Vector2.new(0, 0.5), z = 5 })
		local tt = U.tekst(i, "", 19, { size = UDim2.new(1, -70, 0, wys), pos = UDim2.fromOffset(60, y), x = LEWA, z = 5, zawijaj = true, pismo = true, obrys = 0, rich = true, maks = true })
		return ik, tt
	end
	ko.klI, ko.klT = wiersz(162, 50)
	ko.umI, ko.umT = wiersz(214, 56)
	ko.prI, ko.prT = wiersz(274, 52)
	U.zmienIkone(ko.prI, "i_para")
	ko.przyj = n("Frame", { Size = UDim2.new(1, -66, 0, 52), Position = UDim2.fromOffset(60, 274), ZIndex = 5 }, i)
	n("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, Padding = UDim.new(0, 7), SortOrder = Enum.SortOrder.LayoutOrder }, ko.przyj)
	ko.b = U.przycisk(i, { size = UDim2.new(1, -18, 0, 66), pos = UDim2.new(0.5, 0, 1, -7), kotw = Vector2.new(0.5, 1), kolor = K.ziel, tekst = "EQUIP", roz = 30, z = 5, fn = function()
		local kl, p = ko.wyb, G.p
		if not kl then return end
		local ta = table.clone(p.talia)
		local q = table.find(ta, kl)
		if q then
			if #ta <= 1 then Dz.graj("odmowa"); return end
			table.remove(ta, q)
		else
			local id = R.rozbij(kl)
			for j, x in ta do if R.rozbij(x) == id then table.remove(ta, j); break end end
			if #ta >= D.TALIA then
				-- pełna drużyna: wypada najsłabszy
				local s, sj = math.huge, 1
				for j, x in ta do if R.mocKlucza(x) < s then s, sj = R.mocKlucza(x), j end end
				table.remove(ta, sj)
			end
			table.insert(ta, kl)
		end
		p.talia = ta
		P.odswiezKoty()
		G.prosba("talia", ta)
	end })
	-- zakładka z parami
	ko.duo = n("Frame", { Size = UDim2.fromScale(1, 1), ZIndex = 3 }, w.t)
	opis(ko.duo, "Two friends in one fight unlock a bonus. Find all " .. #D.pary .. "!", 21, { size = UDim2.new(1, -340, 0, 50), pos = UDim2.fromOffset(338, 0), x = LEWA, z = 4, maks = true })
	ko.pary = U.przewijaj(ko.duo, { size = UDim2.new(1, 6, 1, -58), pos = UDim2.fromOffset(-4, 56) })
	n("UIGridLayout", { CellSize = UDim2.new(0.5, -6, 0, 96), CellPadding = UDim2.fromOffset(10, 9), SortOrder = Enum.SortOrder.LayoutOrder }, ko.pary)
end
local function wybierzKota(kl: string)
	ko.wyb = kl
	local p = G.p
	local id, gw, war = R.rozbij(kl)
	local k = D.koty[id]
	local kla = D.klasy[k.klasa]
	local r = D.rzadkosci[k.rzadkosc]
	local m = R.sila(p) * D.GWIAZDKA ^ gw * D.odmiany[war].moc
	czysc(ko.infoK)
	U.kartaKota(ko.infoK, id, { size = UDim2.fromOffset(104, 144), war = war, gw = gw, nazwa = false, podpis = kla.nazwa, podpisRoz = 20, podpisKolor = hex(kla.kolor), klasa = false, z = 4 })
	ko.infoN.Text = U.imie(id)
	ko.infoR.Text = (if war > 1 then D.odmiany[war].nazwa .. " " else "") .. r.nazwa
	ko.infoR.TextColor3 = if war == 2 then K.zolty elseif war == 3 then hex("#FF9AC4") else hex(r.napis or r.kolor)
	ko.staty[1].Text, ko.staty[2].Text, ko.staty[3].Text = R.skrot(k.hp * m), R.skrot(k.dmg * m), tostring(k.koszt)
	U.zmienIkone(ko.klI, kla.ikona)
	ko.klT.Text = '<font color="' .. kla.kolor .. '">' .. kla.nazwa .. ".</font> " .. kla.zasada
	ko.umT.Text = k.umie
	czysc(ko.przyj)
	local l = paryKota(id)
	ko.prT.Text = if #l == 0 then "No duo yet" else ""
	for j, q in l do
		local ma, zn = p.pary[tostring(q[1])], znany(p, q[2])
		local f = buzia(ko.przyj, q[2], zn, { size = UDim2.fromOffset(52, 52), przycisk = true })
		f.LayoutOrder = j
		if ma then U.ikona(f, "i_gwiazda", { size = UDim2.fromOffset(22, 22), pos = UDim2.new(1, 0, 0, 0), kotw = Vector2.new(1, 0), z = 8 }) end
		U.klik(f, function() ko.zak, ko.paraNr = 2, q[1]; P.odswiezKoty() end)
	end
	if #l == 1 then
		-- jedna para: obok buzi jest miejsce na nazwę
		local q = D.pary[l[1][1]]
		local tt = U.tekst(ko.przyj, if p.pary[tostring(l[1][1])] then q.nazwa .. "\n" .. D.PARA[q.co].tekst else "SECRET DUO", 17, { size = UDim2.fromOffset(184, 52), x = LEWA, z = 5, zawijaj = true, pismo = true, obrys = 0, maks = true, kolor = K.zolty })
		tt.LayoutOrder = 9
	end
	local wT = table.find(p.talia, kl) ~= nil
	ko.b.t.Text = if wT then "REMOVE" else "PUT IN TEAM"
	ko.b.kolor(if wT then K.czer else K.ziel)
	if ko.ramka then ko.ramka:Destroy(); ko.ramka = nil end
	local f = ko.pola and ko.pola[kl]
	if f and f.Parent then
		ko.ramka = n("Frame", { Name = "ramka", Size = UDim2.new(1, 6, 1, 6), Position = UDim2.fromOffset(-3, -3), ZIndex = 0 }, f)
		U.rog(ko.ramka, 18)
		U.obrys(ko.ramka, 5, K.zolty)
	end
end
local function odswiezPary(p)
	czysc(ko.pary)
	local l = {}
	for i, q in D.pary do
		local ma, a, b = p.pary[tostring(i)], znany(p, q.a), znany(p, q.b)
		-- najpierw to, co da się odkryć teraz, potem odkryte, na końcu nieznane koty
		table.insert(l, { i = i, q = q, ma = ma, a = a, b = b, kol = if ma then 2 elseif a and b then 1 elseif a or b then 3 else 4 })
	end
	table.sort(l, function(x, y) if x.kol ~= y.kol then return x.kol < y.kol end; return x.i < y.i end)
	for nr, x in l do
		local f = kafel(ko.pary, { size = UDim2.new(), kolor = if x.ma then hex("#FFE07A") elseif x.kol == 1 then hex("#C9F0B4") else hex("#DCCBC0") })
		f.LayoutOrder = nr
		buzia(f, x.q.a, x.a, { size = UDim2.fromOffset(74, 74), pos = UDim2.new(0, 10, 0.5, 0), kotw = Vector2.new(0, 0.5) })
		buzia(f, x.q.b, x.b, { size = UDim2.fromOffset(74, 74), pos = UDim2.new(0, 102, 0.5, 0), kotw = Vector2.new(0, 0.5) })
		U.ikona(f, "i_para", { size = UDim2.fromOffset(46, 46), pos = UDim2.new(0, 93, 0.5, 4), kotw = Vector2.new(0.5, 0.5), z = 7 })
		U.tekst(f, if x.ma then x.q.nazwa else "???", 24, { size = UDim2.new(1, -198, 0, 30), pos = UDim2.fromOffset(188, 10), x = LEWA, z = 5, maks = true, kolor = if x.ma then K.zolty else nil })
		opis(f, if x.ma then D.PARA[x.q.co].tekst elseif x.kol == 1 then "Send both at once!" else "Find them in boxes", 20, { size = UDim2.new(1, -198, 0, 26), pos = UDim2.fromOffset(188, 42), x = LEWA, z = 5, maks = true })
		if not x.ma then opis(f, "+" .. R.skrot(max(20, wygrana(p) * D.NOWA_PARA)) .. " fish", 17, { size = UDim2.new(1, -198, 0, 20), pos = UDim2.fromOffset(188, 67), x = LEWA, z = 5, maks = true, kolor = hex("#B4570F") }) end
	end
end
function P.odswiezKoty()
	local p = G.p
	if not p or not ko.lista then return end
	local ile = 0
	for _ in p.pary do ile += 1 end
	ko.z2.t.Text = "DUOS " .. ile .. "/" .. #D.pary
	ko.z1.kolor(if ko.zak == 1 then K.zolty else K.krem)
	ko.z2.kolor(if ko.zak == 2 then K.zolty else K.krem)
	ko.lewa.Visible, ko.info.Visible, ko.duo.Visible = ko.zak == 1, ko.zak == 1, ko.zak == 2
	if ko.zak == 2 then odswiezPary(p); return end
	czysc(ko.druz)
	czysc(ko.reszta)
	ko.pola = {}
	local l, lacz = {}, false
	for kl, il in p.koty do
		table.insert(l, { kl, il, R.mocKlucza(kl), table.find(p.talia, kl) })
		if il >= D.DO_LACZENIA then lacz = true end
	end
	table.sort(l, function(a, b)
		if (a[4] ~= nil) ~= (b[4] ~= nil) then return a[4] ~= nil end
		if a[4] and b[4] then return a[4] < b[4] end
		if a[3] ~= b[3] then return a[3] > b[3] end
		return a[1] < b[1]
	end)
	local reszta = 0
	for i, q in l do
		local id, gw, war = R.rozbij(q[1])
		local f = U.kartaKota(if q[4] then ko.druz else ko.reszta, id, { size = UDim2.new(), war = war, gw = gw, przycisk = true, nazwaRoz = 20 })
		f.LayoutOrder = i
		ko.pola[q[1]] = f
		if q[2] > 1 then U.tekst(f, "x" .. q[2], 24, { size = UDim2.fromOffset(50, 26), pos = UDim2.new(1, -4, 0, 4), kotw = Vector2.new(1, 0), x = Enum.TextXAlignment.Right, z = 6, kolor = if q[2] >= 3 then hex("#9CF58C") else nil }) end
		U.klik(f, function() wybierzKota(q[1]) end)
		if not q[4] then reszta += 1 end
	end
	for i = #p.talia + 1, D.TALIA do
		local f = kafel(ko.druz, { size = UDim2.new(), kolor = hex("#E4D2BE") })
		f.LayoutOrder = 900 + i
		opis(f, "EMPTY", 20, {})
	end
	ko.t1.Text = "YOUR TEAM " .. #p.talia .. "/" .. D.TALIA .. '   <font color="#FFD53D">POWER ' .. R.skrot(R.mocArmii(p)) .. "</font>"
	ko.t2.Text = if reszta > 0 then "MORE CATS" else "OPEN BOXES TO GET MORE CATS"
	ko.zn.Visible = lacz
	local w = if ko.wyb and p.koty[ko.wyb] then ko.wyb else p.talia[1]
	if w then wybierzKota(w) end
end

------------------------------------------------------------------ KSIĘGA: zestawy kotów z jednego pudła, nieznane jako cienie; pełny zestaw daje premię na zawsze
local ks = {}
local function budujKsiege()
	local w = U.okno("ksiega", { tytul = "CAT INDEX", kolor = K.fiol, ikona = "i_ksiega", w = 944, h = 482, naOtwarcie = function() P.odswiezKsiege() end })
	ks.war = 1
	ks.zak = {}
	for i, q in { "NORMAL", "GOLDEN", "RAINBOW" } do
		ks.zak[i] = U.przycisk(w.t, { size = UDim2.fromOffset(146, 50), pos = UDim2.fromOffset(2 + (i - 1) * 152, 0), kolor = K.krem, tekst = q, roz = 23, z = 4, fn = function() ks.war = i; P.odswiezKsiege() end })
	end
	ks.ile = U.tekst(w.t, "", 28, { size = UDim2.fromOffset(200, 50), pos = UDim2.new(1, -4, 0, 0), kotw = Vector2.new(1, 0), x = Enum.TextXAlignment.Right, z = 4, kolor = K.zolty, maks = true })
	ks.prem = opis(w.t, "", 18, { size = UDim2.new(1, -676, 0, 50), pos = UDim2.fromOffset(466, 0), z = 4, zawijaj = true, maks = true })
	ks.lista = U.przewijaj(w.t, { size = UDim2.new(1, 6, 1, -58), pos = UDim2.fromOffset(-4, 56) })
	n("UIListLayout", { Padding = UDim.new(0, 12), SortOrder = Enum.SortOrder.LayoutOrder }, ks.lista)
end
function P.odswiezKsiege()
	local p = G.p
	czysc(ks.lista)
	local mam, w = 0, ks.war
	for _ in p.ksiega do mam += 1 end
	ks.ile.Text = mam .. " / " .. #D.kolejnosc * 3
	for i, z in ks.zak do z.kolor(if i ~= w then K.krem elseif i == 3 then K.roz else K.zolty) end
	local kn = R.komplety(p)
	ks.prem.Text = if kn > 0 then kn .. (if kn > 1 then " full sets: +" else " full set: +") .. floor(kn * D.KOMPLET.rybki * 100 + 0.5) .. "% fish, +" .. floor(kn * D.KOMPLET.sila * 100 + 0.5) .. "% power" else "A full set gives a bonus forever"
	for nr, s in D.skrzynki do
		local r = n("Frame", { Size = UDim2.new(1, 0, 0, 158), LayoutOrder = nr, ZIndex = 3 }, ks.lista)
		local ma, z = R.komplet(p, nr, w)
		local pelny = ma == z
		local k = kafel(r, { size = UDim2.fromOffset(150, 156), kolor = if pelny then hex("#9BE08A") else KARTON })
		U.ikona(k, s.id, { size = UDim2.fromOffset(84, 84), pos = UDim2.new(0.5, 0, 0, 2), kotw = Vector2.new(0.5, 0), z = 4 })
		U.tekst(k, s.nazwa, 18, { size = UDim2.new(1, -10, 0, 22), pos = UDim2.fromOffset(5, 83), z = 5, maks = true })
		U.tekst(k, if pelny then "DONE!" else ma .. " / " .. z, 25, { size = UDim2.new(1, -10, 0, 27), pos = UDim2.fromOffset(5, 104), z = 5, maks = true, kolor = K.zolty })
		opis(k, "+10% fish, +5% power", 15, { size = UDim2.new(1, -8, 0, 18), pos = UDim2.fromOffset(4, 133), z = 5, maks = true })
		for i, q in s.koty do
			local jest = p.ksiega[q.kot .. w]
			local f = U.kartaKota(r, q.kot, { size = UDim2.fromOffset(113, 157), pos = UDim2.fromOffset(160 + (i - 1) * 121, 0), war = w, cien = not jest, przycisk = true, nazwaRoz = 17, podpis = U.szansaK(D.koty[q.kot].szansa * D.odmiany[w].szansa), podpisKolor = if jest then K.zolty else hex("#E9DDF2"), podpisRoz = 20 })
			U.klik(f, function()
				if jest and G.p.koty then
					-- znany kot: pokazujemy jego dużą kartę, jeżeli gracz go ma
					for kl in G.p.koty do if R.rozbij(kl) == q.kot then U.otworz("koty"); wybierzKota(kl); return end end
				end
				Dz.graj("odmowa", { co = 0.3 })
			end)
		end
	end
end

------------------------------------------------------------------ SKLEP
local skl = { b = {} }
local IKS = { rybki2 = "ryba", vip = "korona", luck2 = "i_koniczyna", auto = "i_otworz", wiecej = "i_armia", zestaw = "i_prezent", pudla3 = "zabawki", pudla10 = "sejf", rybkiM = "ryba", rybkiD = "ryba", serwer = "i_koniczyna" }
local KOLS = { rybki2 = hex("#FFD98A"), vip = hex("#FFC23D"), luck2 = hex("#8FE58B"), auto = hex("#8FD3FF"), wiecej = hex("#C9A2FF"), zestaw = hex("#FF9FC4"), pudla3 = hex("#FFB06B"), pudla10 = hex("#FF8C6B"), rybkiM = hex("#8FD3FF"), rybkiD = hex("#6BB8FF"), serwer = hex("#8FE58B") }
local LOSOWE = { pudla3 = true, pudla10 = true, luck2 = true, serwer = true, rybkiM = true, rybkiD = true, zestaw = true }
local SZANSE = { pudla3 = true, pudla10 = true, zestaw = true } -- losowanie za Robuxy: szanse trzeba móc zobaczyć przed zakupem
local SZ = 886 -- szerokość rzędu w sklepie
local function budujSklep()
	local w = U.okno("sklep", { tytul = "SHOP", kolor = K.roz, ikona = "i_sklep", w = 944, h = 482, naOtwarcie = function() P.odswiezSklep() end })
	local s = U.przewijaj(w.t, { size = UDim2.new(1, 8, 1, 0), pos = UDim2.fromOffset(-4, 0) })
	n("UIListLayout", { Padding = UDim.new(0, 9), SortOrder = Enum.SortOrder.LayoutOrder }, s)
	skl.nota = opis(s, "", 18, { size = UDim2.new(1, 0, 0, 22) })
	skl.nota.LayoutOrder = 0
	local po2 = PO_ID
	-- cena zawsze na zielonym guziku; przy losowaniu guzik z dokładnymi szansami, przy większej paczce wstążka z oszczędnością
	local function karta(r, x, i, szer, wys, szerT)
		local k = kafel(r, { size = UDim2.fromOffset(szer, wys), kolor = KOLS[x.id], rog = 18, obrys = 4, kolorObrysu = K.obrys })
		k.LayoutOrder = i
		U.przejscie(k, Color3.new(1, 1, 1), hex("#D8C6D8"))
		local ik = math.min(wys - 20, 104)
		U.ikona(k, IKS[x.id], { size = UDim2.fromOffset(ik, ik), pos = UDim2.new(0, 6, 0.5, 0), kotw = Vector2.new(0, 0.5), z = 4 })
		local l = ik + 14
		local st = if szerT then UDim2.fromOffset(szerT, 0) else UDim2.new(1, -l - 8, 0, 0)
		U.tekst(k, x.nazwa, 26, { size = st + UDim2.fromOffset(0, 30), pos = UDim2.fromOffset(l, 6), z = 5, maks = true, x = LEWA })
		U.tekst(k, x.opis, 18, { size = st + UDim2.fromOffset(0, 42), pos = UDim2.fromOffset(l, 37), z = 6, zawijaj = true, obrys = 0, pismo = true, x = LEWA, y = Enum.TextYAlignment.Top, maks = true, kolor = K.obrys })
		local b = U.przycisk(k, { size = UDim2.new(0, 122, 0, 52), pos = UDim2.new(0, l - 2, 1, -5), kotw = Vector2.new(0, 1), kolor = K.ziel, tekst = "", roz = 27, z = 6, fn = function() P.kup(x.id) end })
		if SZANSE[x.id] then
			U.przycisk(k, { size = UDim2.fromOffset(104, 44), pos = UDim2.new(0, 6, 1, -5), kotw = Vector2.new(0, 1), kolor = K.nieb, tekst = "ODDS", roz = 22, z = 6, fn = function()
				local naj = 1
				for nr = 1, #D.skrzynki do if R.odblokowana(G.p, nr) then naj = nr end end
				U.otworz("pudla", naj, x.id ~= "zestaw")
			end })
		end
		local c = x.dop and U.tasma(k, x.dop, { size = UDim2.fromOffset(104, 30), pos = UDim2.new(1, 4, 0, 4), kotw = Vector2.new(1, 0.5), kolor = K.czer, roz = 19, z = 9, obrot = 5 })
		skl.b[x.id] = { b = b, x = x, k = k, c = c }
		return k
	end
	-- pakiet startowy na samej górze, na całą szerokość
	local zz = karta(s, po2.zestaw, 1, SZ, 136, 320)
	skl.zestaw = zz
	skl.wzest = {}
	for i, q in { { "kot_bucket", 0.62, "BUCKET CAT" }, { "karton", 0.765, "5 BOXES" }, { "ryba", 0.91, "FISH" } } do
		local ik = U.ikona(zz, q[1], { size = UDim2.fromOffset(98, 98), pos = UDim2.new(q[2], 0, 0.5, -12), kotw = Vector2.new(0.5, 0.5), z = 4, obrot = (i - 2) * 6 })
		local te = U.tekst(zz, q[3], 20, { size = UDim2.fromOffset(126, 26), pos = UDim2.new(q[2], 0, 1, -6), kotw = Vector2.new(0.5, 1), z = 6, maks = true })
		skl.wzest[i] = { ik = ik, t = te }
	end
	-- kot dnia: bez losowania, zawsze złoty, z odliczaniem do północy
	local kd = kafel(s, { size = UDim2.fromOffset(SZ, 154), kolor = hex("#FFC94A"), rog = 18, obrys = 4, kolorObrysu = K.obrys })
	kd.LayoutOrder = 2
	U.przejscie(kd, Color3.new(1, 1, 1), hex("#F2A08A"))
	skl.kd = { k = kd }
	skl.kd.karta = n("Frame", { Size = UDim2.fromOffset(102, 141), Position = UDim2.fromOffset(9, 6), BackgroundTransparency = 1, ZIndex = 4 }, kd)
	skl.kd.tyt = U.tekst(kd, "CAT OF THE DAY", 23, { size = UDim2.fromOffset(470, 27), pos = UDim2.fromOffset(124, 8), z = 5, x = LEWA, kolor = K.zolty })
	skl.kd.nazwa = U.tekst(kd, "", 38, { size = UDim2.fromOffset(490, 42), pos = UDim2.fromOffset(124, 35), z = 5, maks = true, x = LEWA })
	skl.kd.rzad = U.tekst(kd, "", 21, { size = UDim2.fromOffset(490, 25), pos = UDim2.fromOffset(124, 79), z = 5, maks = true, x = LEWA, rich = true })
	skl.kd.umie = U.tekst(kd, "", 19, { size = UDim2.fromOffset(490, 40), pos = UDim2.fromOffset(124, 106), z = 5, zawijaj = true, y = Enum.TextYAlignment.Top, obrys = 0, pismo = true, x = LEWA, maks = true, kolor = K.obrys })
	skl.kd.czas = U.tekst(kd, "", 22, { size = UDim2.fromOffset(236, 28), pos = UDim2.new(1, -12, 0, 12), kotw = Vector2.new(1, 0), z = 5, maks = true })
	skl.kd.b = U.przycisk(kd, { size = UDim2.fromOffset(206, 74), pos = UDim2.new(1, -26, 1, -8), kotw = Vector2.new(1, 1), kolor = K.ziel, tekst = "", roz = 36, z = 6, fn = function()
		local o = G.p.oferta
		if not o or o.kupiony then Dz.graj("odmowa"); return end
		P.kup(R.produktOferty(o))
	end })
	local function sekcja(tyt, ids, nr, wys, szer)
		local tt = U.tekst(s, tyt, 28, { size = UDim2.new(1, 0, 0, 32), x = LEWA })
		tt.LayoutOrder = nr
		local r = n("Frame", { Size = UDim2.new(1, 0, 0, wys), LayoutOrder = nr + 1, ZIndex = 3, AutomaticSize = Enum.AutomaticSize.Y }, s)
		n("UIGridLayout", { CellSize = UDim2.fromOffset(szer, wys), CellPadding = UDim2.fromOffset(10, 10), SortOrder = Enum.SortOrder.LayoutOrder }, r)
		for i, id in ids do karta(r, po2[id], i, szer, wys) end
		table.insert(skl.sekcje, { t = tt, r = r, ids = ids })
	end
	skl.sekcje = {}
	sekcja("LUCKY BOXES", { "pudla3", "pudla10", "serwer" }, 3, 138, 288)
	sekcja("FOREVER PASSES", { "luck2", "vip", "rybki2", "wiecej", "auto" }, 5, 138, 288)
	sekcja("FISH", { "rybkiM", "rybkiD" }, 7, 128, 437)
	task.spawn(function()
		while true do
			task.wait(0.5)
			if U.otwarte and U.otwarte.nazwa == "sklep" then P.odliczKota() end
		end
	end)
end
-- do północy (UTC) zostało tyle; ten sam zegar co na serwerze
function P.odliczKota()
	local o = G.p.oferta
	local t = 86400 - math.floor(workspace:GetServerTimeNow()) % 86400
	skl.kd.czas.Text = (if o and o.kupiony then "NEW CAT IN " else "GONE IN ") .. R.czas(t)
end
local function odswiezKotaDnia()
	local p, q = G.p, skl.kd
	local o = p.oferta
	q.k.Visible = o ~= nil
	if not o then return end
	local k = D.koty[o.kot]
	local r = D.rzadkosci[k.rzadkosc]
	if q.jaki ~= o.kot then
		q.jaki = o.kot
		q.karta:ClearAllChildren()
		U.kartaKota(q.karta, o.kot, { size = UDim2.fromScale(1, 1), war = D.KOT_DNIA.odmiana, nazwa = false, podpis = D.klasy[k.klasa].nazwa, podpisRoz = 20, podpisKolor = K.bialy, z = 4 })
	end
	q.nazwa.Text = "GOLDEN " .. string.upper(k.nazwa)
	q.rzad.Text = '<font color="' .. r.kolor .. '">' .. r.nazwa .. '</font>   <font color="#FFF1B8">x' .. D.odmiany[D.KOT_DNIA.odmiana].moc .. " POWER. NO LUCK NEEDED!</font>"
	q.umie.Text = k.umie
	local cena = 0
	for _, x in D.produkty do if x.id == R.produktOferty(o) then cena = x.cena end end
	q.b.t.Text = if o.kupiony then "YOURS!" else ROBUX .. cena
	q.b.kolor(if o.kupiony then K.szary else K.ziel)
	P.odliczKota()
end
function P.odswiezSklep()
	local p = G.p
	skl.nota.Text = if G.losowaniaOk then "Tap ODDS to see the exact chance of every cat before you buy" else ""
	for id, q in skl.b do
		local mam = p.karnety[id] or (id == "zestaw" and p.zestaw)
		q.b.t.Text = if mam then "OWNED" else ROBUX .. q.x.cena
		if q.c then q.c.Visible = not mam end
		q.b.kolor(if mam then K.szary else K.ziel)
		q.k.Visible = (G.losowaniaOk or not LOSOWE[id]) and not (id == "zestaw" and mam)
	end
	local naj = 1
	for i = 1, #D.skrzynki do if R.odblokowana(p, i) then naj = i end end
	U.zmienIkone(skl.wzest[2].ik, D.skrzynki[naj].id)
	skl.wzest[2].t.Text = "5 BOXES"
	skl.wzest[3].t.Text = "+" .. R.skrot(math.max(2500, B.skala(math.min(D.OSTATNI, math.max(1, p.rekord))).rybki * R.mnoznikRybek(p) * 8)) .. " FISH"
	odswiezKotaDnia()
	for _, q in skl.sekcje do
		local sa = false
		for _, id in q.ids do sa = sa or skl.b[id].k.Visible end
		q.t.Visible, q.r.Visible = sa, sa
	end
end
function P.nagroda(w)
	if not w then return end
	if w.losowanie then U.zamknij(true); P.pokazLosowanie(w.losowanie, { nr = w.losowanie.pudlo })
	elseif w.rybki then Dz.graj("kasa"); H.komunikat("+" .. R.skrot(w.rybki) .. " fish!", K.zolty, 3, "ryba")
	elseif w.zestaw then Dz.graj("kasa"); H.komunikat("Starter pack: Bucket Cat, 5 boxes and fish!", K.zolty, 4, "kot_bucket")
	elseif w.karnet then Dz.graj("kasa"); H.komunikat("Yours forever. Thank you!", K.zolty, 3, "korona")
	elseif w.serwer then Dz.graj("kasa") end
	P.odswiezSklep()
end
-- okno zakupu Robloksa zasłania cały ekran, więc nagrodę pokazujemy dopiero, gdy gracz je zamknie
local kupuje = 0
do
	local MPS = game:GetService("MarketplaceService")
	MPS.PromptProductPurchaseFinished:Connect(function() kupuje = 0 end)
	MPS.PromptGamePassPurchaseFinished:Connect(function() kupuje = 0 end)
end
function P.kup(id: string)
	local w = G.prosba("kup", id)
	if w and w.okno then kupuje = os.clock(); return end
	if w and w.mam then H.komunikat("You already own this", K.bialy, 2) return end
	if w and w.tester then H.komunikat("You made this game: turn passes on in SETTINGS", K.bialy, 4) return end
	P.nagroda(w)
end

------------------------------------------------------------------ DZIEWIĘĆ ŻYĆ
local zy = {}
local function budujZycia()
	local w = U.okno("zycia", { tytul = "NINE LIVES", kolor = K.czer, ikona = "i_zycie", w = 800, h = 466, naOtwarcie = function() P.odswiezZycia() end })
	local r = n("Frame", { Size = UDim2.new(1, 0, 0, 78), Position = UDim2.fromOffset(0, 6), ZIndex = 3 }, w.t)
	n("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center, Padding = UDim.new(0, 6) }, r)
	zy.s = {}
	for i = 1, 9 do zy.s[i] = U.ikona(r, "i_serce", { size = UDim2.fromOffset(74, 74), z = 4 }) end
	zy.t = U.tekst(w.t, "", 28, { size = UDim2.new(1, -10, 0, 34), pos = UDim2.fromOffset(5, 90), z = 4, maks = true })
	local a = kafel(w.t, { size = UDim2.new(0.5, -10, 0, 142), pos = UDim2.fromOffset(4, 132), kolor = hex("#BDEBA6"), kolorObrysu = hex("#3F8F3A") })
	U.tekst(a, "YOU GET", 24, { size = UDim2.new(1, 0, 0, 30), pos = UDim2.fromOffset(0, 5), z = 4 })
	U.tekst(a, "x1.6 CAT POWER\nx1.6 FISH, FOREVER", 25, { size = UDim2.new(1, -16, 0, 90), pos = UDim2.fromOffset(8, 40), z = 4, zawijaj = true, kolor = K.zolty })
	local b = kafel(w.t, { size = UDim2.new(0.5, -10, 0, 142), pos = UDim2.new(1, -4, 0, 132), kotw = Vector2.new(1, 0), kolor = hex("#FFC2C8"), kolorObrysu = hex("#B8475A") })
	U.tekst(b, "KEEP AND LOSE", 24, { size = UDim2.new(1, 0, 0, 30), pos = UDim2.fromOffset(0, 5), z = 4 })
	U.tekst(b, "KEEP: CATS, ITEMS, LUCK\nLOSE: FISH, UPGRADES, BASE", 21, { size = UDim2.new(1, -16, 0, 90), pos = UDim2.fromOffset(8, 40), z = 4, zawijaj = true })
	zy.b = U.przycisk(w.t, { size = UDim2.fromOffset(420, 96), pos = UDim2.new(0.5, 0, 1, -4), kotw = Vector2.new(0.5, 1), kolor = K.czer, tekst = "NEW LIFE", roz = 40, z = 4, fn = function()
		if not R.mozeZycie(G.p) then Dz.graj("odmowa"); return end
		if zy.pewny then
			zy.pewny = false
			U.zamknij(true)
			local nr = G.prosba("zycie")
			if nr then P.poZyciu(nr) end
		else
			zy.pewny = true
			zy.b.t.Text = "TAP AGAIN!"
			task.delay(3, function() zy.pewny = false; P.odswiezZycia() end)
		end
	end })
end
P.poZyciu = function() end
function P.odswiezZycia()
	local p = G.p
	for i, x in zy.s do x.ImageColor3 = if i <= p.zycia then Color3.new(1, 1, 1) else hex("#5A4162"); x.ImageTransparency = if i <= p.zycia then 0 else 0.35 end
	local ok = R.mozeZycie(p)
	zy.t.Text = if p.zycia >= 9 then "ALL NINE LIVES USED. LEGEND." elseif ok then "YOUR CATS ARE READY FOR LIFE " .. p.zycia + 1 .. "!" else "BEAT BASE " .. R.doZycia(p) .. " TO GET LIFE " .. p.zycia + 1
	if not zy.pewny then zy.b.t.Text = if ok then "NEW LIFE!" else "BASE " .. p.etap - 1 .. " / " .. R.doZycia(p) end
	zy.b.kolor(if ok then K.czer else K.szary)
end

------------------------------------------------------------------ NAGRODY: dzień po dniu, prezenty za grę, kody
local na = { d = {}, p = {} }
local function nazwaNagrody(co, ile) return if co == "rybki" then R.skrot(ile) .. " FISH" elseif co == "skrzynka" then ile .. (if ile > 1 then " BOXES" else " BOX") else "x2 LUCK " .. ile .. " MIN" end
local IKN = { rybki = "ryba", skrzynka = "karton", szczescie = "i_koniczyna" }
local function pokazNagrode(w)
	if not w then Dz.graj("odmowa"); return end
	if w.zly then Dz.graj("odmowa"); H.komunikat("That code does not work", K.bialy, 2.5); return end
	if w.byl then Dz.graj("odmowa"); H.komunikat("You already used this code", K.bialy, 2.5); return end
	Dz.graj("kasa")
	H.komunikat("+" .. nazwaNagrody(w.co, w.ile) .. "!", K.zolty, 3, if w.pudlo then D.skrzynki[w.pudlo].id else IKN[w.co])
	if w.vip then H.komunikat("VIP: +1 " .. D.skrzynki[w.vip].nazwa .. " EVERY DAY!", hex("#FFC23D"), 3.5, D.skrzynki[w.vip].id) end
	P.odswiezNagrody()
end
H.naMisje = function(i: number)
	local w = G.prosba("misja", i)
	if not w then Dz.graj("odmowa"); return end
	pokazNagrode(w)
	if w.premia then
		task.wait(0.9)
		Dz.graj("fanfara2")
		H.duzy("ALL QUESTS DONE!", { roz = 84, kolor = hex("#9CF58C"), pod = "+" .. w.premia .. " " .. D.skrzynki[w.premiaPudlo].nazwa .. " AND NEW QUESTS", czas = 2.2, y = 0.34, od = 3 })
	end
end
local function budujNagrody()
	local w = U.okno("nagrody", { tytul = "REWARDS", kolor = K.zolty, ikona = "i_prezent", w = 944, h = 482, naOtwarcie = function() P.odswiezNagrody() end })
	U.tekst(w.t, "COME BACK EVERY DAY", 24, { size = UDim2.new(1, -20, 0, 28), pos = UDim2.fromOffset(6, 0), x = LEWA, z = 4 })
	for i, q in D.dni do
		local f = kafel(w.t, { size = UDim2.new(1 / 7, -8, 0, 148), pos = UDim2.new((i - 1) / 7, 4, 0, 31), przycisk = true })
		U.tekst(f, "DAY " .. i, 21, { size = UDim2.new(1, 0, 0, 24), pos = UDim2.fromOffset(0, 4), z = 5 })
		U.ikona(f, IKN[q.co], { size = UDim2.fromOffset(82, 82), pos = UDim2.new(0.5, 0, 0, 25), kotw = Vector2.new(0.5, 0), z = 4 })
		local tt = U.tekst(f, "", 20, { size = UDim2.new(1, -8, 0, 40), pos = UDim2.new(0, 4, 1, -43), z = 5, zawijaj = true, maks = true })
		U.klik(f, function() if G.p.dzien.data < G.p.dzis and (G.p.dzien.nr % 7) + 1 == i then pokazNagrode(G.prosba("dzien")) else Dz.graj("odmowa") end end)
		na.d[i] = { f = f, t = tt, q = q }
	end
	U.tekst(w.t, "PLAY AND GET GIFTS", 24, { size = UDim2.new(1, -20, 0, 28), pos = UDim2.fromOffset(6, 184), x = LEWA, z = 4 })
	for i, q in D.prezenty do
		local f = kafel(w.t, { size = UDim2.new(1 / 6, -8, 0, 138), pos = UDim2.new((i - 1) / 6, 4, 0, 215), przycisk = true })
		U.ikona(f, IKN[q.co], { size = UDim2.fromOffset(80, 80), pos = UDim2.new(0.5, 0, 0, 1), kotw = Vector2.new(0.5, 0), z = 4 })
		local tt = U.tekst(f, "", 24, { size = UDim2.new(1, -8, 0, 28), pos = UDim2.new(0, 4, 1, -31), z = 5, maks = true })
		local o = U.tekst(f, if q.co == "rybki" then "FISH x" .. q.x else nazwaNagrody(q.co, q.x), 19, { size = UDim2.new(1, -8, 0, 23), pos = UDim2.new(0, 4, 1, -55), z = 5, maks = true })
		o.TextColor3 = K.zolty
		U.klik(f, function() pokazNagrode(G.prosba("prezent", i)) end)
		na.p[i] = { f = f, t = tt, q = q }
	end
	local pole = n("TextBox", { Size = UDim2.new(1, -196, 0, 40), Position = UDim2.new(0, 6, 1, -43), BackgroundColor3 = Color3.new(1, 1, 1), PlaceholderText = "CODE (try MEOW)", Text = "", FontFace = H.zas.czcionka, TextSize = 22, TextColor3 = K.ciemny, ClearTextOnFocus = false, ZIndex = 4 }, w.t)
	U.rog(pole, 14)
	U.obrys(pole, 3, BRAZ)
	U.przycisk(w.t, { size = UDim2.fromOffset(176, 52), pos = UDim2.new(1, -2, 1, 3), kotw = Vector2.new(1, 1), kolor = K.ziel, tekst = "REDEEM", roz = 24, rog = 14, warga = 5, z = 4, fn = function() if #pole.Text > 0 then pokazNagrode(G.prosba("kod", pole.Text)); pole.Text = "" end end })
	task.spawn(function() while true do task.wait(1); if U.otwarte and U.otwarte.nazwa == "nagrody" then P.odswiezNagrody() end end end)
end
function P.odswiezNagrody()
	local p = G.p
	local mozna = p.dzien.data < p.dzis
	local nast = p.dzien.nr % 7 + 1
	local wyg = 45 * 1.55 ^ (max(1, p.rekord) - 1) * R.mnoznikRybek(p)
	for i, x in na.d do
		local byl = if mozna then (nast > 1 and i < nast) else i <= p.dzien.nr
		local dzis = mozna and i == nast
		x.f.BackgroundColor3 = if dzis then K.ziel elseif byl then hex("#C9BCC6") else KARTON
		x.t.Text = if dzis then "CLAIM!" elseif byl then "DONE" else nazwaNagrody(x.q.co, if x.q.co == "rybki" then max(x.q.ile, wyg * x.q.ile / 300) else x.q.ile)
	end
	local s = G.sekDnia()
	for i, x in na.p do
		local wz = p.prezenty.wziete and p.prezenty.wziete["p" .. i]
		local ile = x.q.min * 60 - s
		x.f.BackgroundColor3 = if wz then hex("#C9BCC6") elseif ile <= 0 then K.ziel else KARTON
		x.t.Text = if wz then "DONE" elseif ile <= 0 then "CLAIM!" else R.czas(ile)
	end
end

------------------------------------------------------------------ USTAWIENIA
local us = {}
local function budujUstaw()
	local w = U.okno("ustaw", { tytul = "SETTINGS", kolor = K.szary, ikona = "i_zebatka", w = 620, h = 466, naOtwarcie = function() P.odswiezUstaw() end })
	for i, q in { { "muzyka", "MUSIC" }, { "dzwiek", "SOUND" }, { "bieg", "AUTO RUN IN FIGHTS" }, { "najlepsze", "ALWAYS BEST TEAM" } } do
		local y = 8 + (i - 1) * 74
		local f = kafel(w.t, { size = UDim2.new(1, -8, 0, 68), pos = UDim2.fromOffset(4, y) })
		U.tekst(f, q[2], 27, { size = UDim2.new(1, -180, 1, 0), pos = UDim2.fromOffset(18, 0), x = LEWA, z = 4, maks = true })
		us[q[1]] = U.przycisk(f, { size = UDim2.fromOffset(136, 60), pos = UDim2.new(1, -5, 0.5, 0), kotw = Vector2.new(1, 0.5), kolor = K.ziel, tekst = "ON", roz = 30, z = 4, fn = function()
			local u = G.p.ustaw
			u[q[1]] = u[q[1]] == false
			P.odswiezUstaw()
			G.prosba("ustaw", q[1], u[q[1]])
		end })
	end
	-- skróty twórcy gry; nikt inny ich nie widzi, a serwer i tak by odmówił
	local function skrot(i: number, tekst: string, kolor, fn)
		return U.przycisk(w.t, { size = UDim2.new(1 / 3, -8, 0, 72), pos = UDim2.new((i - 1) / 3, 4, 1, -4), kotw = Vector2.new(0, 1), kolor = kolor, tekst = tekst, roz = 19, z = 4, fn = fn })
	end
	us.dalej = skrot(1, "TEST: NEXT WORLD", K.nieb, function()
		U.zamknij(true)
		if G.prosba("proba", "swiat") then H.naDom() else H.komunikat("THAT WAS THE LAST WORLD!", K.bialy, 3) end
	end)
	us.karnety = skrot(2, "TEST: PASSES", K.fiol, function() G.prosba("proba", "karnety") end)
	us.nowa = skrot(3, "TEST: START OVER", K.czer, function(q)
		if us.pewny then G.prosba("proba", "nowa"); return end
		us.pewny = true
		q.t.Text = "TAP AGAIN: ALL GONE"
		task.delay(3, function() us.pewny = false; q.t.Text = "TEST: START OVER" end)
	end)
end
function P.odswiezUstaw()
	local u = G.p.ustaw
	for _, k in { "muzyka", "dzwiek", "bieg", "najlepsze" } do
		local jest = u[k] ~= false
		us[k].t.Text = if jest then "ON" else "OFF"
		us[k].kolor(if jest then K.ziel else K.czer)
	end
	for _, q in { us.dalej, us.karnety, us.nowa } do q.b.Visible = G.p.tester == true end
	us.karnety.t.Text = if G.p.testKarnety then "PASSES: ALL ON" else "PASSES: ALL OFF"
	Dz.ustaw(u.dzwiek ~= false, u.muzyka ~= false)
end

function P.buduj()
	U.budujOkna()
	budujPudla()
	budujPolke()
	budujUlep()
	budujKoty()
	budujKsiege()
	budujSklep()
	budujZycia()
	budujNagrody()
	budujUstaw()
	G.naZmiane(function(_, pelna)
		local o = U.otwarte and U.otwarte.nazwa
		if o == "ulep" then P.odswiezUlep() elseif pelna then
			if o == "pudla" then P.odswiezPudla() elseif o == "polka" then P.odswiezPolke() elseif o == "koty" then P.odswiezKoty() elseif o == "sklep" then P.odswiezSklep() elseif o == "zycia" then P.odswiezZycia() elseif o == "ustaw" then P.odswiezUstaw() elseif o == "nagrody" then P.odswiezNagrody() end
		end
	end)
	G.naZakup(function(w)
		while kupuje > 0 and os.clock() - kupuje < 90 do task.wait(0.1) end
		P.nagroda(w)
	end)
end
return P
