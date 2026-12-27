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
local function czysc(x) for _, c in x:GetChildren() do if c:IsA("GuiObject") then c:Destroy() end end end

------------------------------------------------------------------ PUDŁA: każde z własną tablicą szans
local pud = { nr = 1 }
local function budujPudla()
	local w = U.okno("pudla", { tytul = "MYSTERY BOXES", kolor = K.pom, ikona = "karton", w = 900, h = 474, naOtwarcie = function(nr)
		local p = G.p
		if nr then pud.nr = nr else
			for i = 1, #D.skrzynki do if R.odblokowana(p, i) then pud.nr = i end end
			for i = #D.skrzynki, 1, -1 do if (p.darmowe[D.skrzynki[i].id] or 0) > 0 then pud.nr = i; break end end
		end
		-- wybrane pudło na środku listy, żeby było widać też następne zamknięte
		local function przewin(czas: number)
			local ce = Vector2.new(0, max(0, (pud.nr - 3) * 73 * U.skala))
			if czas > 0 then U.ruch(pud.lista, czas, { CanvasPosition = ce }) else pud.lista.CanvasPosition = ce end
		end
		przewin(0)
		task.delay(0.27, przewin, 0.3) -- długość listy znana jest dopiero, gdy okno urośnie do pełnej wielkości
		P.odswiezPudla()
	end })
	pud.lista = U.przewijaj(w.t, { size = UDim2.new(0, 210, 1, -8), pos = UDim2.fromOffset(2, 4) })
	n("UIListLayout", { Padding = UDim.new(0, 7), SortOrder = Enum.SortOrder.LayoutOrder }, pud.lista)
	pud.kafle = {}
	for i, s in D.skrzynki do
		local k = U.pudlo(pud.lista, { size = UDim2.new(1, 0, 0, 66), kolor = K.krem, przycisk = true, rog = 16, obrys = 4, z = 3 })
		k.LayoutOrder = i
		U.klik(k, function() pud.nr = i; P.odswiezPudla() end)
		local ik = U.ikona(k, s.id, { size = UDim2.fromOffset(68, 68), pos = UDim2.new(0, -4, 0.5, 0), kotw = Vector2.new(0, 0.5), z = 4 })
		U.tekst(k, s.nazwa, 18, { size = UDim2.new(1, -70, 0, 24), pos = UDim2.fromOffset(64, 8), x = Enum.TextXAlignment.Left, maks = true, z = 5 })
		local c = U.tekst(k, "", 19, { size = UDim2.new(1, -70, 0, 24), pos = UDim2.fromOffset(64, 32), x = Enum.TextXAlignment.Left, z = 5, kolor = K.zolty, maks = true })
		local z, zt = U.znaczek(k, { pos = UDim2.fromOffset(54, 12) }) -- na rogu obrazka, żeby nie zasłaniał nazwy
		pud.kafle[i] = { k = k, ik = ik, c = c, z = z, zt = zt }
	end
	local pr = n("Frame", { Size = UDim2.new(1, -220, 1, -12), Position = UDim2.fromOffset(212, 6), ZIndex = 3 }, w.t)
	pud.nazwa = U.tekst(pr, "", 30, { size = UDim2.new(0, 330, 0, 34), pos = UDim2.fromOffset(4, 0), x = Enum.TextXAlignment.Left, z = 4 })
	pud.opis = U.tekst(pr, "", 17, { size = UDim2.new(0, 330, 0, 22), pos = UDim2.fromOffset(6, 34), x = Enum.TextXAlignment.Left, z = 4, kolor = K.ciemny, obrys = 0, pismo = true })
	local l = U.pudlo(pr, { size = UDim2.fromOffset(300, 54), pos = UDim2.new(1, -4, 0, 2), kotw = Vector2.new(1, 0), kolor = K.ziel, rog = 16, obrys = 3, z = 3 })
	U.ikona(l, "i_koniczyna", { size = UDim2.fromOffset(62, 62), pos = UDim2.new(0, -8, 0.5, 0), kotw = Vector2.new(0, 0.5), z = 5 })
	pud.szcz = U.tekst(l, "", 20, { size = UDim2.new(1, -58, 0, 26), pos = UDim2.fromOffset(52, 3), z = 5, maks = true })
	pud.dzies = U.tekst(l, "", 16, { size = UDim2.new(1, -58, 0, 20), pos = UDim2.fromOffset(52, 29), z = 5, maks = true, kolor = K.zolty })
	pud.karty = n("Frame", { Size = UDim2.new(1, 0, 0, 206), Position = UDim2.fromOffset(0, 64), ZIndex = 3 }, pr)
	n("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center, Padding = UDim.new(0, 8) }, pud.karty)
	pud.odm = U.tekst(pr, "", 17, { size = UDim2.new(1, 0, 0, 24), pos = UDim2.fromOffset(0, 272), z = 4, rich = true, maks = true })
	local d = n("Frame", { Size = UDim2.new(1, 0, 0, 84), Position = UDim2.new(0, 0, 1, -86), ZIndex = 4 }, pr)
	pud.b1 = U.przycisk(d, { size = UDim2.new(0, 262, 1, 0), pos = UDim2.fromOffset(4, 0), kolor = K.ziel, tekst = "OPEN", roz = 42, pod = "25", podRoz = 20, fn = function() P.otworz(1) end })
	pud.b3 = U.przycisk(d, { size = UDim2.new(0, 116, 1, 0), pos = UDim2.fromOffset(278, 0), kolor = K.pom, tekst = "x3", roz = 36, pod = "", podRoz = 17, fn = function() P.otworz(3) end })
	pud.b8 = U.przycisk(d, { size = UDim2.new(0, 116, 1, 0), pos = UDim2.fromOffset(406, 0), kolor = K.roz, tekst = "x8", roz = 36, pod = "", podRoz = 17, fn = function() P.otworz(8) end })
	pud.auto = U.przycisk(d, { size = UDim2.new(0, 112, 1, 0), pos = UDim2.fromOffset(534, 0), kolor = K.nieb, tekst = "AUTO", roz = 28, pod = "", podRoz = 15, fn = function()
		if G.p.karnety.auto then P.otworz(if G.p.rekord >= 8 then 8 elseif G.p.rekord >= 3 then 3 else 1, true) else U.otworz("sklep") end
	end })
	pud.zam = U.tekst(pr, "", 30, { size = UDim2.new(1, 0, 0, 84), pos = UDim2.new(0, 0, 1, -86), z = 6, kolor = hex("#FFB0BC") })
end
function P.odswiezPudla()
	local p = G.p
	if not p or not pud.lista then return end
	for i, s in D.skrzynki do
		local k = pud.kafle[i]
		local ot = R.odblokowana(p, i)
		k.k.BackgroundColor3 = if i == pud.nr then K.zolty elseif ot then K.krem else hex("#A695AE")
		k.ik.ImageColor3 = if ot then Color3.new(1, 1, 1) else hex("#2A1633")
		local dar = p.darmowe[s.id] or 0
		k.c.Text = if not ot then "BASE " .. s.baza elseif dar > 0 then "FREE x" .. dar else R.skrot(s.cena) .. " FISH"
		k.c.TextColor3 = if not ot then hex("#FFB0BC") elseif dar > 0 then hex("#9CF58C") else K.zolty
		k.z.Visible = dar > 0
		k.zt.Text = tostring(min(dar, 99))
	end
	local s = D.skrzynki[pud.nr]
	local ot = R.odblokowana(p, pud.nr)
	pud.nazwa.Text, pud.opis.Text = s.nazwa, s.opis
	local sz = szczescie(p)
	local l = (p.licznik[s.id] or 0) % 10
	pud.szcz.Text = "YOUR LUCK x" .. string.format("%.2g", sz)
	local zl = D.ZLOTE_PUDLO - (p.otwarte.razem or 0) -- siódme pudło w życiu: pewny złoty kot
	pud.dzies.Text = if zl == 1 then "NEXT BOX: GOLDEN CAT, 100%!" elseif zl > 1 then "SURE GOLDEN CAT IN " .. zl .. " BOXES" elseif l == 9 then "NEXT BOX: 5x LUCK!" else "5x LUCK BOX IN " .. (10 - l)
	local szanse = R.szanse(pud.nr, sz * (if l == 9 then 5 else 1))
	czysc(pud.karty)
	for i, q in s.koty do
		local k = D.koty[q.kot]
		local r = D.rzadkosci[k.rzadkosc]
		local znam = p.ksiega[q.kot .. "1"] or p.ksiega[q.kot .. "2"] or p.ksiega[q.kot .. "3"]
		local f = U.kartaKota(pud.karty, q.kot, { size = UDim2.fromOffset(122, 200), cien = not znam and not ot, nazwa = false, z = 3 })
		f.LayoutOrder = i
		f.ImageLabel.Size = UDim2.fromOffset(118, 108)
		local pas = n("Frame", { Size = UDim2.new(1, 0, 0, 92), Position = UDim2.new(0, 0, 1, -92), BackgroundColor3 = hex("#2A1633"), BackgroundTransparency = 0.25, ZIndex = 3 }, f)
		U.rog(pas, 12)
		U.tekst(f, if znam or ot then string.upper(k.nazwa) else "???", 16, { size = UDim2.new(1, -8, 0, 20), pos = UDim2.new(0, 4, 1, -90), z = 5, maks = true })
		U.tekst(f, U.szansa(math.max(1, floor(1 / szanse[i] + 0.5))), 24, { size = UDim2.new(1, -6, 0, 28), pos = UDim2.new(0, 3, 1, -70), z = 5, maks = true, kolor = if k.rzadkosc == "secret" then hex("#FF9A2E") else hex(r.kolor) })
		U.tekst(f, R.procent(szanse[i]), 18, { size = UDim2.new(1, -8, 0, 20), pos = UDim2.new(0, 4, 1, -43), z = 5, maks = true })
		U.tekst(f, r.nazwa, 13, { size = UDim2.new(1, -8, 0, 16), pos = UDim2.new(0, 4, 1, -20), z = 5, maks = true, kolor = hex(r.napis or r.kolor) })
		if not znam then local nw = U.tekst(f, "NEW", 18, { size = UDim2.fromOffset(50, 22), pos = UDim2.fromOffset(-4, -4), z = 8, kolor = K.zolty }); nw.Rotation = -12 end
	end
	local mo, wyd = odmiany()
	local so = sz * mo * (if l == 9 then 5 else 1)
	local t = min(1, so / D.odmiany[3].szansa)
	local z = if zl == 1 then 1 - t else min(1 - t, so / D.odmiany[2].szansa)
	pud.odm.Text = (if mo > 1 then '<font color="#8CE8FF">' .. wyd.nazwa .. " x" .. mo .. "!</font>   " else "") .. '<font color="#FFD53D">GOLDEN x2 POWER: ' .. R.procent(z) .. '</font>   <font color="#FF9AC4">RAINBOW x5 POWER: ' .. R.procent(t) .. "</font>"
	local dar = p.darmowe[s.id] or 0
	local function cena(ile) local c = max(0, ile - dar) * s.cena; return if c == 0 then "FREE" else R.skrot(c) .. " FISH", p.rybki >= c end
	for _, q in { { pud.b1, 1, 0, K.ziel }, { pud.b3, 3, 3, K.pom }, { pud.b8, 8, 8, K.roz } } do
		local b, ile, od, kol = q[1], q[2], q[3], q[4]
		b.b.Visible = ot
		local wolno = p.rekord >= od or p.karnety.auto
		local c, stac = cena(ile)
		b.pod.Text = if wolno then c else "BASE " .. od
		b.kolor(if wolno and stac then kol else K.szary)
	end
	pud.auto.b.Visible = ot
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
	local w = U.okno("polka", { tytul = "KNOCK IT OFF!", kolor = hex("#1FB5A3"), ikona = "duck", w = 900, h = 478, naOtwarcie = function() po.wyb = nil; P.odswiezPolke() end })
	po.karty = n("Frame", { Size = UDim2.new(1, -8, 0, 200), Position = UDim2.fromOffset(4, 8), ZIndex = 3 }, w.t)
	n("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center, Padding = UDim.new(0, 7), SortOrder = Enum.SortOrder.LayoutOrder }, po.karty)
	po.info = U.pudlo(w.t, { size = UDim2.new(1, -16, 0, 82), pos = UDim2.fromOffset(8, 216), kolor = hex("#3A2147"), rog = 16, obrys = 3, z = 3 })
	po.infoI = U.ikona(po.info, "spoon", { size = UDim2.fromOffset(84, 84), pos = UDim2.new(0, 0, 0.5, 0), kotw = Vector2.new(0, 0.5), z = 5 })
	po.infoN = U.tekst(po.info, "", 22, { size = UDim2.new(1, -270, 0, 26), pos = UDim2.fromOffset(92, 6), x = Enum.TextXAlignment.Left, z = 5, maks = true, rich = true })
	po.infoO = U.tekst(po.info, "", 18, { size = UDim2.new(1, -270, 0, 21), pos = UDim2.fromOffset(92, 32), x = Enum.TextXAlignment.Left, z = 5, maks = true, kolor = hex("#9CF58C") })
	po.infoS = U.tekst(po.info, "", 17, { size = UDim2.new(1, -270, 0, 20), pos = UDim2.fromOffset(92, 55), x = Enum.TextXAlignment.Left, z = 5, maks = true, kolor = hex("#FFE6BF") })
	po.b = U.przycisk(po.info, { size = UDim2.fromOffset(156, 60), pos = UDim2.new(1, -10, 0.5, 0), kotw = Vector2.new(1, 0.5), kolor = K.ziel, tekst = "EQUIP", roz = 24, z = 5, fn = function()
		local p = G.p
		if not po.wyb or p.przedmiot == po.wyb or (p.przedmioty[po.wyb] or 0) < 1 then Dz.graj("odmowa"); return end
		p.przedmiot = po.wyb
		P.odswiezPolke()
		G.prosba("przedmiot", po.wyb)
	end })
	po.b1 = U.przycisk(w.t, { size = UDim2.fromOffset(292, 88), pos = UDim2.new(0, 8, 1, -96), kolor = K.ziel, tekst = "PUSH ONE", roz = 38, pod = "", podRoz = 20, z = 4, fn = function() P.polka(1) end })
	po.b5 = U.przycisk(w.t, { size = UDim2.fromOffset(270, 88), pos = UDim2.new(0, 312, 1, -96), kolor = K.pom, tekst = "PUSH ALL " .. D.POLKA.ile, roz = 34, pod = "", podRoz = 18, z = 4, fn = function() P.polka(D.POLKA.ile) end })
	local l = U.pudlo(w.t, { size = UDim2.fromOffset(262, 58), pos = UDim2.new(1, -8, 1, -80), kotw = Vector2.new(1, 0), kolor = K.ziel, rog = 16, obrys = 3, z = 3 })
	U.ikona(l, "i_koniczyna", { size = UDim2.fromOffset(66, 66), pos = UDim2.new(0, -8, 0.5, 0), kotw = Vector2.new(0, 0.5), z = 5 })
	po.szcz = U.tekst(l, "", 21, { size = UDim2.new(1, -64, 0, 28), pos = UDim2.fromOffset(56, 4), z = 5, maks = true })
	U.tekst(l, "SAME ITEM = +1 LEVEL", 16, { size = UDim2.new(1, -64, 0, 20), pos = UDim2.fromOffset(56, 32), z = 5, maks = true, kolor = K.zolty })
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
		local kol = if x.rzadkosc == "secret" then hex("#FF9A2E") else hex(r.kolor)
		local f = U.kartaRzeczy(po.karty, x.id, { size = UDim2.fromOffset(115, 196), lvl = lvl, nazwa = false, wys = 100, przycisk = true, z = 3 })
		f.LayoutOrder = i
		if po.wyb == x.id then f.UIStroke.Color = Color3.new(1, 1, 1) end
		local pas = n("Frame", { Size = UDim2.new(1, 0, 0, 92), Position = UDim2.new(0, 0, 1, -92), BackgroundColor3 = hex("#2A1633"), BackgroundTransparency = 0.25, ZIndex = 3 }, f)
		U.rog(pas, 12)
		U.tekst(f, string.upper(x.nazwa), 15, { size = UDim2.new(1, -8, 0, 20), pos = UDim2.new(0, 4, 1, -90), z = 5, maks = true })
		U.tekst(f, U.szansa(max(1, floor(1 / szanse[i] + 0.5))), 24, { size = UDim2.new(1, -6, 0, 28), pos = UDim2.new(0, 3, 1, -70), z = 5, maks = true, kolor = kol })
		U.tekst(f, R.procent(szanse[i]), 16, { size = UDim2.new(1, -8, 0, 18), pos = UDim2.new(0, 4, 1, -43), z = 5, maks = true })
		U.tekst(f, if lvl > 0 then "LEVEL " .. lvl else r.nazwa, 14, { size = UDim2.new(1, -8, 0, 17), pos = UDim2.new(0, 4, 1, -22), z = 5, maks = true, kolor = if lvl > 0 then hex("#9CF58C") else hex(r.napis or r.kolor) })
		if p.przedmiot == x.id then
			local z = U.pudlo(f, { size = UDim2.fromOffset(74, 22), pos = UDim2.new(1, 4, 0, -5), kotw = Vector2.new(1, 0), kolor = K.ziel, rog = 9, obrys = 3, z = 8 })
			U.tekst(z, "IN PAW", 14, { z = 9 })
		end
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
	po.szcz.Text = "YOUR LUCK x" .. string.format("%.2g", sz)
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
local function efekt(p, id: string, l: number): string
	if id == "sila" then return "x" .. string.format("%.2f", 1.12 ^ l)
	elseif id == "armia" then return tostring(D.ARMIA0 + l + (if p.karnety.wiecej then 6 else 0)) .. " cats"
	elseif id == "pazury" then return "x" .. string.format("%.2f", 1.14 ^ l)
	elseif id == "energia" then return "+" .. 7 * l .. "%"
	elseif id == "rybki" then return "+" .. 10 * l .. "%"
	elseif id == "szczescie" then return "x" .. string.format("%.2f", 1 + 0.06 * l)
	elseif id == "drzemka" then return "+" .. 15 * l .. "%"
	else return "+" .. math.floor(0.8 * l / D.BOHATER.pred * 100 + 0.5) .. "%" end
end
local function budujUlep()
	local w = U.okno("ulep", { tytul = "UPGRADES", kolor = K.nieb, ikona = "i_wyzej", w = 880, h = 470, naOtwarcie = function() P.odswiezUlep() end })
	local s = U.przewijaj(w.t, {})
	n("UIGridLayout", { CellSize = UDim2.new(0.5, -6, 0, 88), CellPadding = UDim2.fromOffset(10, 9), SortOrder = Enum.SortOrder.LayoutOrder }, s)
	for i, u in D.ulepszenia do
		local k = U.pudlo(s, { size = UDim2.new(), kolor = K.krem, rog = 18, obrys = 4, z = 3 })
		k.LayoutOrder = i
		U.ikona(k, IKU[u.id], { size = UDim2.fromOffset(80, 80), pos = UDim2.new(0, 0, 0.5, 0), kotw = Vector2.new(0, 0.5), z = 4 })
		U.tekst(k, u.nazwa, 21, { size = UDim2.new(1, -236, 0, 24), pos = UDim2.fromOffset(84, 8), x = Enum.TextXAlignment.Left, z = 5, maks = true })
		U.tekst(k, u.opis, 14, { size = UDim2.new(1, -236, 0, 18), pos = UDim2.fromOffset(84, 33), x = Enum.TextXAlignment.Left, z = 5, maks = true, kolor = K.ciemny, obrys = 0, pismo = true })
		local t = U.tekst(k, "", 18, { size = UDim2.new(1, -236, 0, 22), pos = UDim2.fromOffset(84, 55), x = Enum.TextXAlignment.Left, z = 5, maks = true, rich = true })
		local b
		b = U.przycisk(k, { size = UDim2.fromOffset(132, 66), pos = UDim2.new(1, -8, 0.5, 0), kotw = Vector2.new(1, 0.5), kolor = K.ziel, tekst = "0", roz = 24, ikona = "ryba", wciecie = 44, ikonaRoz = 0.8, z = 5, fn = function() P.ulepsz(u.id, 1) end })
		-- przytrzymanie kupuje dalej
		b.b.MouseButton1Down:Connect(function()
			local ja = {}
			ul.trzyma = ja
			task.delay(0.45, function() while ul.trzyma == ja and U.otwarte == w do P.ulepsz(u.id, 1); task.wait(0.09) end end)
		end)
		b.b.MouseButton1Up:Connect(function() ul.trzyma = nil end)
		b.b.MouseLeave:Connect(function() ul.trzyma = nil end)
		ul.k[u.id] = { k = k, t = t, b = b }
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

------------------------------------------------------------------ KOTY: drużyna i kolekcja
local ko = {}
local function budujKoty()
	local w = U.okno("koty", { tytul = "MY CATS", kolor = K.nieb, ikona = "i_koty", w = 900, h = 478, naOtwarcie = function() ko.wyb = nil; P.odswiezKoty() end })
	ko.druz = n("Frame", { Size = UDim2.fromOffset(500, 116), Position = UDim2.fromOffset(8, 8), ZIndex = 3 }, w.t)
	n("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, Padding = UDim.new(0, 8), SortOrder = Enum.SortOrder.LayoutOrder }, ko.druz)
	ko.moc = U.tekst(w.t, "", 24, { size = UDim2.fromOffset(330, 28), pos = UDim2.new(1, -8, 0, 6), kotw = Vector2.new(1, 0), z = 4, kolor = K.zolty, maks = true })
	U.przycisk(w.t, { size = UDim2.fromOffset(164, 66), pos = UDim2.new(1, -182, 0, 48), kotw = Vector2.new(1, 0), kolor = K.ziel, tekst = "EQUIP BEST", roz = 24, z = 4, fn = function() G.prosba("talia", "najlepsza"); P.odswiezKoty() end })
	local b = U.przycisk(w.t, { size = UDim2.fromOffset(164, 66), pos = UDim2.new(1, -8, 0, 48), kotw = Vector2.new(1, 0), kolor = K.fiol, tekst = "MERGE ALL", roz = 24, pod = "3 SAME = 1 STAR", podRoz = 14, z = 4, fn = function()
		local l = G.prosba("polacz")
		if l and #l > 0 then
			Dz.graj("polacz")
			local x = l[#l]
			for _, q in l do if R.mocKlucza(q[1]) > R.mocKlucza(x[1]) then x = q end end
			local id, gw = R.rozbij(x[1])
			H.komunikat("Merged! " .. D.koty[id].nazwa .. " " .. string.rep("*", gw) .. " is x1.6 stronger", K.zolty, 3, "kot_" .. id)
		else
			Dz.graj("odmowa")
			H.komunikat("Get 3 of the same cat to merge them", K.bialy, 2.5, "i_gwiazda")
		end
		P.odswiezKoty()
	end })
	ko.zn = U.znaczek(b.b)
	ko.lista = U.przewijaj(w.t, { size = UDim2.new(1, -16, 1, -224), pos = UDim2.fromOffset(8, 132) })
	n("UIGridLayout", { CellSize = UDim2.fromOffset(94, 108), CellPadding = UDim2.fromOffset(9, 10), SortOrder = Enum.SortOrder.LayoutOrder }, ko.lista)
	ko.info = U.pudlo(w.t, { size = UDim2.new(1, -16, 0, 80), pos = UDim2.new(0, 8, 1, -86), kolor = hex("#3A2147"), rog = 16, obrys = 3, z = 3 })
	ko.infoI = U.ikona(ko.info, "i_koty", { size = UDim2.fromOffset(84, 84), pos = UDim2.new(0, 0, 0.5, 0), kotw = Vector2.new(0, 0.5), z = 5 })
	ko.infoN = U.tekst(ko.info, "", 22, { size = UDim2.new(1, -270, 0, 26), pos = UDim2.fromOffset(92, 6), x = Enum.TextXAlignment.Left, z = 5, maks = true, rich = true })
	ko.infoO = U.tekst(ko.info, "", 17, { size = UDim2.new(1, -270, 0, 20), pos = UDim2.fromOffset(92, 32), x = Enum.TextXAlignment.Left, z = 5, maks = true, kolor = hex("#9CF58C") })
	ko.infoS = U.tekst(ko.info, "", 16, { size = UDim2.new(1, -270, 0, 20), pos = UDim2.fromOffset(92, 53), x = Enum.TextXAlignment.Left, z = 5, maks = true, kolor = hex("#FFE6BF") })
	ko.b = U.przycisk(ko.info, { size = UDim2.fromOffset(150, 60), pos = UDim2.new(1, -10, 0.5, 0), kotw = Vector2.new(1, 0.5), kolor = K.ziel, tekst = "EQUIP", roz = 24, z = 5, fn = function()
		local kl, p = ko.wyb, G.p
		if not kl then return end
		local t = table.clone(p.talia)
		local i = table.find(t, kl)
		if i then
			if #t <= 1 then Dz.graj("odmowa"); return end
			table.remove(t, i)
		else
			local id = R.rozbij(kl)
			for j, q in t do if R.rozbij(q) == id then table.remove(t, j); break end end
			if #t >= D.TALIA then
				-- pełna drużyna: wypada najsłabszy
				local s, sj = math.huge, 1
				for j, q in t do if R.mocKlucza(q) < s then s, sj = R.mocKlucza(q), j end end
				table.remove(t, sj)
			end
			table.insert(t, kl)
		end
		p.talia = t
		P.odswiezKoty()
		G.prosba("talia", t)
	end })
end
local function wybierzKota(kl: string)
	ko.wyb = kl
	local p = G.p
	local id, gw, war = R.rozbij(kl)
	local k = D.koty[id]
	local m = R.sila(p) * D.GWIAZDKA ^ gw * D.odmiany[war].moc
	U.zmienIkone(ko.infoI, "kot_" .. id)
	ko.infoN.Text = (if war > 1 then D.odmiany[war].nazwa .. " " else "") .. string.upper(k.nazwa) .. '  <font color="' .. D.rzadkosci[k.rzadkosc].kolor .. '">' .. (if k.rzadkosc == "secret" then '<font color="#FF9A2E">SECRET</font>' else D.rzadkosci[k.rzadkosc].nazwa) .. "</font>  " .. D.role[k.rola].nazwa
	ko.infoO.Text = k.umie
	ko.infoS.Text = "HP " .. R.skrot(k.hp * m) .. "   DMG " .. R.skrot(k.dmg * m) .. "   COST " .. k.koszt .. "   " .. k.opis
	local wT = table.find(p.talia, kl) ~= nil
	ko.b.t.Text = if wT then "REMOVE" else "EQUIP"
	ko.b.kolor(if wT then K.czer else K.ziel)
end
function P.odswiezKoty()
	local p = G.p
	if not p or not ko.lista then return end
	czysc(ko.druz)
	for i = 1, D.TALIA do
		local kl = p.talia[i]
		if kl then
			local id, gw, war = R.rozbij(kl)
			local f = U.kartaKota(ko.druz, id, { size = UDim2.fromOffset(92, 112), war = war, gw = gw, przycisk = true, podpis = R.skrot(R.mocKlucza(kl) * R.sila(p)) })
			f.LayoutOrder = i
			U.klik(f, function() wybierzKota(kl) end)
		else
			local f = U.pudlo(ko.druz, { size = UDim2.fromOffset(92, 112), kolor = hex("#D9C6B0"), rog = 14 })
			f.LayoutOrder = i
			U.tekst(f, "EMPTY", 16, {})
		end
	end
	ko.moc.Text = "TEAM POWER " .. R.skrot(R.mocArmii(p))
	czysc(ko.lista)
	local l, lacz = {}, false
	for kl, ile in p.koty do table.insert(l, { kl, ile, R.mocKlucza(kl) }); if ile >= D.DO_LACZENIA then lacz = true end end
	table.sort(l, function(a, b) if a[3] ~= b[3] then return a[3] > b[3] end; return a[1] < b[1] end)
	for i, q in l do
		local id, gw, war = R.rozbij(q[1])
		local f = U.kartaKota(ko.lista, id, { size = UDim2.new(), war = war, gw = gw, przycisk = true, nazwaRoz = 14 })
		f.LayoutOrder = i
		if q[2] > 1 then U.tekst(f, "x" .. q[2], 19, { size = UDim2.fromOffset(50, 22), pos = UDim2.new(1, -4, 0, 2), kotw = Vector2.new(1, 0), x = Enum.TextXAlignment.Right, z = 6, kolor = if q[2] >= 3 then hex("#9CF58C") else nil }) end
		if table.find(p.talia, q[1]) then local z = U.ikona(f, "i_miecz", { size = UDim2.fromOffset(32, 32), pos = UDim2.new(1, 6, 1, -20), kotw = Vector2.new(1, 1), z = 7 }); z.Rotation = 10 end
		U.klik(f, function() wybierzKota(q[1]) end)
	end
	ko.zn.Visible = lacz
	local w = if ko.wyb and p.koty[ko.wyb] then ko.wyb else p.talia[1]
	if w then wybierzKota(w) end
end

------------------------------------------------------------------ KSIĘGA: zestawy po pięć kotów z jednego pudła, nieznane jako cienie; pełny zestaw daje premię na zawsze
local ks = {}
local function budujKsiege()
	local w = U.okno("ksiega", { tytul = "CAT INDEX", kolor = K.fiol, ikona = "i_ksiega", w = 900, h = 478, naOtwarcie = function() P.odswiezKsiege() end })
	ks.war = 1
	ks.zak = {}
	for i, q in { { "NORMAL", K.krem }, { "GOLDEN", K.zolty }, { "RAINBOW", K.roz } } do
		ks.zak[i] = U.przycisk(w.t, { size = UDim2.fromOffset(150, 46), pos = UDim2.fromOffset(10 + (i - 1) * 160, 8), kolor = q[2], tekst = q[1], roz = 22, rog = 14, warga = 5, z = 4, fn = function() ks.war = i; P.odswiezKsiege() end })
	end
	ks.ile = U.tekst(w.t, "", 26, { size = UDim2.fromOffset(360, 30), pos = UDim2.new(1, -14, 0, 4), kotw = Vector2.new(1, 0), x = Enum.TextXAlignment.Right, z = 4, kolor = K.zolty })
	ks.prem = U.tekst(w.t, "", 17, { size = UDim2.fromOffset(360, 22), pos = UDim2.new(1, -14, 0, 33), kotw = Vector2.new(1, 0), x = Enum.TextXAlignment.Right, z = 4 })
	ks.lista = U.przewijaj(w.t, { size = UDim2.new(1, -16, 1, -66), pos = UDim2.fromOffset(8, 60) })
	n("UIListLayout", { Padding = UDim.new(0, 12), SortOrder = Enum.SortOrder.LayoutOrder }, ks.lista)
end
function P.odswiezKsiege()
	local p = G.p
	czysc(ks.lista)
	local mam, w = 0, ks.war
	for _ in p.ksiega do mam += 1 end
	ks.ile.Text = "FOUND " .. mam .. " / " .. #D.kolejnosc * 3
	for i, z in ks.zak do z.f.BackgroundTransparency = if i == w then 0 else 0.45 end
	local kn = R.komplety(p)
	ks.prem.Text = if kn > 0 then (if kn > 1 then kn .. " SETS DONE: +" else "1 SET DONE: +") .. floor(kn * D.KOMPLET.rybki * 100 + 0.5) .. "% FISH, +" .. floor(kn * D.KOMPLET.sila * 100 + 0.5) .. "% POWER" else "FULL SET = BONUS FOREVER"
	ks.prem.TextColor3 = if kn > 0 then hex("#9CF58C") else hex("#E9DDF2")
	for nr, s in D.skrzynki do
		local r = n("Frame", { Size = UDim2.new(1, 0, 0, 148), LayoutOrder = nr, ZIndex = 3 }, ks.lista)
		local ma, z = R.komplet(p, nr, w)
		local pelny = ma == z
		local k = U.pudlo(r, { size = UDim2.fromOffset(184, 144), kolor = if pelny then K.ziel else K.krem, rog = 16, z = 3 })
		U.ikona(k, s.id, { size = UDim2.fromOffset(72, 72), pos = UDim2.new(0.5, 0, 0, 2), kotw = Vector2.new(0.5, 0), z = 4 })
		U.tekst(k, s.nazwa, 17, { size = UDim2.new(1, -10, 0, 20), pos = UDim2.fromOffset(5, 72), z = 5, maks = true })
		U.tekst(k, if pelny then "SET COMPLETE!" else ma .. " / " .. z, if pelny then 17 else 22, { size = UDim2.new(1, -10, 0, 24), pos = UDim2.fromOffset(5, 92), z = 5, maks = true, kolor = K.zolty })
		U.tekst(k, "+10% FISH, +5% POWER", 14, { size = UDim2.new(1, -10, 0, 18), pos = UDim2.fromOffset(5, 119), z = 5, maks = true, kolor = if pelny then K.bialy else hex("#E9DDF2") })
		for i, q in s.koty do
			local jest = p.ksiega[q.kot .. w]
			U.kartaKota(r, q.kot, { size = UDim2.fromOffset(120, 144), pos = UDim2.fromOffset(196 + (i - 1) * 129, 0), war = w, cien = not jest, podpis = U.szansa(D.koty[q.kot].szansa * D.odmiany[w].szansa), podpisKolor = if jest then K.zolty else hex("#D9C7FF"), podpisRoz = 16 })
		end
	end
end

------------------------------------------------------------------ SKLEP
local skl = { b = {} }
local IKS = { rybki2 = "ryba", vip = "korona", luck2 = "i_koniczyna", auto = "i_otworz", wiecej = "i_armia", zestaw = "i_prezent", pudla3 = "zabawki", pudla10 = "sejf", rybkiM = "ryba", rybkiD = "ryba", serwer = "i_koniczyna" }
local KOLS = { rybki2 = hex("#FFD98A"), vip = hex("#FFC23D"), luck2 = hex("#8FE58B"), auto = hex("#8FD3FF"), wiecej = hex("#C9A2FF"), zestaw = hex("#FF9FC4"), pudla3 = hex("#FFB06B"), pudla10 = hex("#FF8C6B"), rybkiM = hex("#8FD3FF"), rybkiD = hex("#6BB8FF"), serwer = hex("#8FE58B") }
local LOSOWE = { pudla3 = true, pudla10 = true, luck2 = true, serwer = true, rybkiM = true, rybkiD = true, zestaw = true }
local function budujSklep()
	local w = U.okno("sklep", { tytul = "SHOP", kolor = K.roz, ikona = "i_sklep", w = 900, h = 478, naOtwarcie = function() P.odswiezSklep() end })
	local s = U.przewijaj(w.t, {})
	n("UIListLayout", { Padding = UDim.new(0, 8), SortOrder = Enum.SortOrder.LayoutOrder }, s)
	skl.nota = U.tekst(s, "", 17, { size = UDim2.new(1, 0, 0, 22), kolor = K.ciemny, obrys = 0, pismo = true })
	skl.nota.LayoutOrder = 0
	local po = {}
	for _, l in { D.produkty, D.karnety } do for _, x in l do po[x.id] = x end end
	local lewa = Enum.TextXAlignment.Left
	local function karta(r, x, i, szer, wys, szerT)
		local k = U.pudlo(r, { size = UDim2.fromOffset(szer, wys), kolor = KOLS[x.id], rog = 18, obrys = 4, z = 3 })
		k.LayoutOrder = i
		n("UIGradient", { Rotation = 90, Color = ColorSequence.new(Color3.new(1, 1, 1), hex("#CDBBD2")) }, k)
		local ik = math.min(wys - 24, 98)
		U.ikona(k, IKS[x.id], { size = UDim2.fromOffset(ik, ik), pos = UDim2.new(0, 8, 0.5, 0), kotw = Vector2.new(0, 0.5), z = 4 })
		local l = ik + 16
		local st = if szerT then UDim2.fromOffset(szerT, 0) else UDim2.new(1, -l - 10, 0, 0)
		U.tekst(k, x.nazwa, 24, { size = st + UDim2.fromOffset(0, 28), pos = UDim2.fromOffset(l, 6), z = 5, maks = true, x = lewa })
		U.tekst(k, x.opis, 16, { size = st + UDim2.fromOffset(0, 38), pos = UDim2.fromOffset(l, 34), z = 6, zawijaj = true, obrys = 2, pismo = true, x = lewa, y = Enum.TextYAlignment.Top })
		local b = U.przycisk(k, { size = UDim2.new(0, 100, 0, 42), pos = UDim2.new(0, l, 1, -8), kotw = Vector2.new(0, 1), kolor = K.ziel, tekst = "", roz = 24, rog = 13, warga = 5, z = 6, fn = function() P.kup(x.id) end })
		local c = U.tekst(k, "", 15, { size = UDim2.new(1, -l - 112, 0, 36), pos = UDim2.new(0, l + 107, 1, -10), kotw = Vector2.new(0, 1), z = 6, x = lewa, rich = true, obrys = 2 })
		skl.b[x.id] = { b = b, x = x, k = k, c = c }
		return k
	end
	-- pakiet startowy na samej górze, na całą szerokość
	local z = karta(s, po.zestaw, 1, 846, 128, 300)
	skl.zestaw = z
	skl.wzest = {}
	for i, q in { { "kot_bucket", 0.6, "BUCKET CAT" }, { "karton", 0.745, "5 BOXES" }, { "ryba", 0.89, "FISH" } } do
		local ik = U.ikona(z, q[1], { size = UDim2.fromOffset(92, 92), pos = UDim2.new(q[2], 0, 0.5, -10), kotw = Vector2.new(0.5, 0.5), z = 4, obrot = (i - 2) * 6 })
		local te = U.tekst(z, q[3], 19, { size = UDim2.fromOffset(118, 24), pos = UDim2.new(q[2], 0, 1, -6), kotw = Vector2.new(0.5, 1), z = 6 })
		skl.wzest[i] = { ik = ik, t = te }
	end
	-- kot dnia: bez losowania, zawsze złoty, z odliczaniem do północy
	local kd = U.pudlo(s, { size = UDim2.fromOffset(846, 136), kolor = hex("#FFB92E"), rog = 18, obrys = 4, z = 3, tnij = true })
	kd.LayoutOrder = 2
	n("UIGradient", { Rotation = 90, Color = ColorSequence.new(Color3.new(1, 1, 1), hex("#F2A08A")) }, kd)
	skl.kd = { k = kd }
	skl.kd.karta = n("Frame", { Size = UDim2.fromOffset(112, 116), Position = UDim2.fromOffset(10, 8), BackgroundTransparency = 1, ZIndex = 4 }, kd)
	skl.kd.tyt = U.tekst(kd, "CAT OF THE DAY", 20, { size = UDim2.fromOffset(430, 24), pos = UDim2.fromOffset(136, 8), z = 5, x = lewa, kolor = K.zolty })
	skl.kd.nazwa = U.tekst(kd, "", 34, { size = UDim2.fromOffset(440, 38), pos = UDim2.fromOffset(136, 31), z = 5, maks = true, x = lewa })
	skl.kd.rzad = U.tekst(kd, "", 19, { size = UDim2.fromOffset(440, 22), pos = UDim2.fromOffset(136, 70), z = 5, maks = true, x = lewa, rich = true })
	skl.kd.umie = U.tekst(kd, "", 17, { size = UDim2.fromOffset(440, 22), pos = UDim2.fromOffset(136, 95), z = 5, maks = true, obrys = 2, pismo = true, x = lewa })
	skl.kd.czas = U.tekst(kd, "", 20, { size = UDim2.fromOffset(236, 26), pos = UDim2.new(1, -14, 0, 14), kotw = Vector2.new(1, 0), z = 5, maks = true })
	skl.kd.b = U.przycisk(kd, { size = UDim2.fromOffset(190, 62), pos = UDim2.new(1, -36, 1, -18), kotw = Vector2.new(1, 1), kolor = K.ziel, tekst = "", roz = 32, rog = 16, z = 6, fn = function()
		local o = G.p.oferta
		if not o or o.kupiony then Dz.graj("odmowa"); return end
		P.kup(R.produktOferty(o))
	end })
	skl.kd.c = U.tekst(kd, "", 17, { size = UDim2.fromOffset(190, 18), pos = UDim2.new(1, -36, 1, -84), kotw = Vector2.new(1, 1), z = 6, rich = true, obrys = 2 })
	local function sekcja(tyt, ids, nr, wys, szer)
		local t = U.tekst(s, tyt, 26, { size = UDim2.new(1, 0, 0, 30), x = lewa })
		t.LayoutOrder = nr
		local r = n("Frame", { Size = UDim2.new(1, 0, 0, wys), LayoutOrder = nr + 1, ZIndex = 3, AutomaticSize = Enum.AutomaticSize.Y }, s)
		n("UIGridLayout", { CellSize = UDim2.fromOffset(szer, wys), CellPadding = UDim2.fromOffset(9, 10), SortOrder = Enum.SortOrder.LayoutOrder }, r)
		for i, id in ids do karta(r, po[id], i, szer, wys) end
		table.insert(skl.sekcje, { t = t, r = r, ids = ids })
	end
	skl.sekcje = {}
	sekcja("LUCKY BOXES", { "pudla3", "pudla10", "serwer" }, 3, 128, 276)
	sekcja("FOREVER PASSES", { "luck2", "vip", "rybki2", "wiecej", "auto" }, 5, 128, 276)
	sekcja("FISH", { "rybkiM", "rybkiD" }, 7, 116, 418)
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
		U.kartaKota(q.karta, o.kot, { size = UDim2.fromScale(1, 1), war = D.KOT_DNIA.odmiana, nazwa = false, z = 4 })
	end
	q.nazwa.Text = "GOLDEN " .. string.upper(k.nazwa)
	q.rzad.Text = '<font color="' .. r.kolor .. '">' .. r.nazwa .. '</font>   <font color="#FFF1B8">x' .. D.odmiany[D.KOT_DNIA.odmiana].moc .. " POWER. NO LUCK NEEDED!</font>"
	q.umie.Text = k.umie
	local cena = 0
	for _, x in D.produkty do if x.id == R.produktOferty(o) then cena = x.cena end end
	q.b.t.Text = if o.kupiony then "YOURS!" elseif p.probny then "FREE" else cena .. " R$"
	q.b.kolor(if o.kupiony then K.szary else K.ziel)
	q.c.Text = if p.probny and not o.kupiony then "<s>" .. cena .. " R$</s>" else ""
	P.odliczKota()
end
function P.odswiezSklep()
	local p = G.p
	skl.nota.Text = if p.probny then "PRIVATE TEST: everything here is free for now" else "Random items show exact odds in the Boxes window"
	for id, q in skl.b do
		local mam = p.karnety[id] or (id == "zestaw" and p.zestaw)
		q.b.t.Text = if mam then "OWNED" elseif p.probny then "FREE" else q.x.cena .. " R$"
		q.c.Text = if p.probny and not mam then "<s>" .. q.x.cena .. " R$</s>" else ""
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
function P.kup(id: string)
	local w = G.prosba("kup", id)
	if w and w.mam then H.komunikat("You already own this", K.bialy, 2) return end
	P.nagroda(w)
end

------------------------------------------------------------------ DZIEWIĘĆ ŻYĆ
local zy = {}
local function budujZycia()
	local w = U.okno("zycia", { tytul = "NINE LIVES", kolor = K.czer, ikona = "i_zycie", w = 760, h = 440, naOtwarcie = function() P.odswiezZycia() end })
	local r = n("Frame", { Size = UDim2.new(1, -20, 0, 72), Position = UDim2.fromOffset(10, 10), ZIndex = 3 }, w.t)
	n("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center, Padding = UDim.new(0, 6) }, r)
	zy.s = {}
	for i = 1, 9 do zy.s[i] = U.ikona(r, "i_serce", { size = UDim2.fromOffset(68, 68), z = 4 }) end
	zy.t = U.tekst(w.t, "", 28, { size = UDim2.new(1, -30, 0, 34), pos = UDim2.fromOffset(15, 92), z = 4, maks = true })
	local a = U.pudlo(w.t, { size = UDim2.new(0.5, -18, 0, 110), pos = UDim2.fromOffset(12, 134), kolor = hex("#C8F2B8"), rog = 16, z = 3 })
	U.tekst(a, "YOU GET", 21, { size = UDim2.new(1, 0, 0, 26), pos = UDim2.fromOffset(0, 4), z = 4 })
	U.tekst(a, "ALL CATS x1.6 STRONGER\nx1.6 FISH, FOREVER", 20, { size = UDim2.new(1, -10, 0, 70), pos = UDim2.fromOffset(5, 34), z = 4, zawijaj = true, kolor = K.zolty })
	local b = U.pudlo(w.t, { size = UDim2.new(0.5, -18, 0, 110), pos = UDim2.new(0.5, 6, 0, 134), kolor = hex("#FFC9CF"), rog = 16, z = 3 })
	U.tekst(b, "YOU KEEP / LOSE", 21, { size = UDim2.new(1, 0, 0, 26), pos = UDim2.fromOffset(0, 4), z = 4 })
	U.tekst(b, "KEEP: ALL CATS, ITEMS, LUCK\nLOSE: FISH, UPGRADES, BASE", 18, { size = UDim2.new(1, -10, 0, 70), pos = UDim2.fromOffset(5, 34), z = 4, zawijaj = true })
	zy.b = U.przycisk(w.t, { size = UDim2.fromOffset(420, 86), pos = UDim2.new(0.5, 0, 1, -12), kotw = Vector2.new(0.5, 1), kolor = K.czer, tekst = "NEW LIFE", roz = 40, z = 4, fn = function()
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
	local w = U.okno("nagrody", { tytul = "REWARDS", kolor = K.zolty, ikona = "i_prezent", w = 900, h = 478, naOtwarcie = function() P.odswiezNagrody() end })
	U.tekst(w.t, "COME BACK EVERY DAY", 22, { size = UDim2.new(1, -20, 0, 26), pos = UDim2.fromOffset(10, 6), x = Enum.TextXAlignment.Left, z = 4 })
	for i, q in D.dni do
		local f = U.pudlo(w.t, { size = UDim2.new(1 / 7, -10, 0, 138), pos = UDim2.new((i - 1) / 7, 6, 0, 36), kolor = K.krem, rog = 16, przycisk = true, z = 3 })
		U.tekst(f, "DAY " .. i, 18, { size = UDim2.new(1, 0, 0, 22), pos = UDim2.fromOffset(0, 4), z = 5 })
		U.ikona(f, IKN[q.co], { size = UDim2.fromOffset(76, 76), pos = UDim2.new(0.5, 0, 0, 24), kotw = Vector2.new(0.5, 0), z = 4 })
		local t = U.tekst(f, "", 16, { size = UDim2.new(1, -8, 0, 32), pos = UDim2.new(0, 4, 1, -36), z = 5, zawijaj = true })
		U.klik(f, function() if G.p.dzien.data < G.p.dzis and (G.p.dzien.nr % 7) + 1 == i then pokazNagrode(G.prosba("dzien")) else Dz.graj("odmowa") end end)
		na.d[i] = { f = f, t = t, q = q }
	end
	U.tekst(w.t, "PLAY AND GET GIFTS", 22, { size = UDim2.new(1, -20, 0, 26), pos = UDim2.fromOffset(10, 184), x = Enum.TextXAlignment.Left, z = 4 })
	for i, q in D.prezenty do
		local f = U.pudlo(w.t, { size = UDim2.new(1 / 6, -10, 0, 126), pos = UDim2.new((i - 1) / 6, 6, 0, 214), kolor = K.krem, rog = 16, przycisk = true, z = 3 })
		U.ikona(f, IKN[q.co], { size = UDim2.fromOffset(74, 74), pos = UDim2.new(0.5, 0, 0, 2), kotw = Vector2.new(0.5, 0), z = 4 })
		local t = U.tekst(f, "", 20, { size = UDim2.new(1, -8, 0, 24), pos = UDim2.new(0, 4, 1, -30), z = 5, maks = true })
		local o = U.tekst(f, if q.co == "rybki" then q.x .. " WINS OF FISH" else nazwaNagrody(q.co, q.x), 14, { size = UDim2.new(1, -8, 0, 18), pos = UDim2.new(0, 4, 1, -50), z = 5, maks = true })
		o.TextColor3 = K.zolty
		U.klik(f, function() pokazNagrode(G.prosba("prezent", i)) end)
		na.p[i] = { f = f, t = t, q = q }
	end
	local pole = n("TextBox", { Size = UDim2.new(1, -196, 0, 42), Position = UDim2.new(0, 8, 1, -48), BackgroundColor3 = Color3.new(1, 1, 1), PlaceholderText = "CODE (try MEOW)", Text = "", FontFace = H.zas.czcionka, TextSize = 22, TextColor3 = K.ciemny, ClearTextOnFocus = false, ZIndex = 4 }, w.t)
	U.rog(pole, 14)
	U.obrys(pole, 3)
	U.przycisk(w.t, { size = UDim2.fromOffset(172, 46), pos = UDim2.new(1, -8, 1, -4), kotw = Vector2.new(1, 1), kolor = K.ziel, tekst = "REDEEM", roz = 24, rog = 14, warga = 5, z = 4, fn = function() if #pole.Text > 0 then pokazNagrode(G.prosba("kod", pole.Text)); pole.Text = "" end end })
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
		x.f.BackgroundColor3 = if dzis then K.ziel elseif byl then hex("#B7A9B5") else K.krem
		x.t.Text = if dzis then "CLAIM!" elseif byl then "DONE" else nazwaNagrody(x.q.co, if x.q.co == "rybki" then max(x.q.ile, wyg * x.q.ile / 300) else x.q.ile)
	end
	local s = G.sekDnia()
	for i, x in na.p do
		local wz = p.prezenty.wziete and p.prezenty.wziete["p" .. i]
		local ile = x.q.min * 60 - s
		x.f.BackgroundColor3 = if wz then hex("#B7A9B5") elseif ile <= 0 then K.ziel else K.krem
		x.t.Text = if wz then "DONE" elseif ile <= 0 then "CLAIM!" else R.czas(ile)
	end
end

------------------------------------------------------------------ USTAWIENIA
local us = {}
local function budujUstaw()
	local w = U.okno("ustaw", { tytul = "SETTINGS", kolor = K.szary, ikona = "i_zebatka", w = 560, h = 458, naOtwarcie = function() P.odswiezUstaw() end })
	for i, q in { { "muzyka", "MUSIC" }, { "dzwiek", "SOUND" }, { "bieg", "AUTO RUN IN FIGHTS" }, { "najlepsze", "ALWAYS EQUIP BEST" } } do
		local y = 12 + (i - 1) * 70
		U.tekst(w.t, q[2], 28, { size = UDim2.new(1, -190, 0, 60), pos = UDim2.fromOffset(20, y), x = Enum.TextXAlignment.Left, z = 4 })
		us[q[1]] = U.przycisk(w.t, { size = UDim2.fromOffset(140, 60), pos = UDim2.new(1, -16, 0, y), kotw = Vector2.new(1, 0), kolor = K.ziel, tekst = "ON", roz = 28, z = 4, fn = function()
			local u = G.p.ustaw
			u[q[1]] = u[q[1]] == false
			P.odswiezUstaw()
			G.prosba("ustaw", q[1], u[q[1]])
		end })
	end
	-- skróty dla nas; w otwartej grze ich nie ma
	us.lazienka = U.przycisk(w.t, { size = UDim2.new(0.5, -18, 0, 62), pos = UDim2.new(0, 12, 1, -10), kotw = Vector2.new(0, 1), kolor = K.nieb, tekst = "TEST: BATHROOM", roz = 22, z = 4, fn = function()
		U.zamknij(true)
		if G.prosba("proba", "lazienka") then H.naDom() end
	end })
	us.nowa = U.przycisk(w.t, { size = UDim2.new(0.5, -18, 0, 62), pos = UDim2.new(1, -12, 1, -10), kotw = Vector2.new(1, 1), kolor = K.czer, tekst = "TEST: START OVER", roz = 22, z = 4, fn = function(q)
		if us.pewny then G.prosba("proba", "nowa"); return end
		us.pewny = true
		q.t.Text = "TAP AGAIN: ALL GONE"
		task.delay(3, function() us.pewny = false; q.t.Text = "TEST: START OVER" end)
	end })
end
function P.odswiezUstaw()
	local u = G.p.ustaw
	for _, k in { "muzyka", "dzwiek", "bieg", "najlepsze" } do
		local jest = u[k] ~= false
		us[k].t.Text = if jest then "ON" else "OFF"
		us[k].kolor(if jest then K.ziel else K.czer)
	end
	us.lazienka.b.Visible, us.nowa.b.Visible = G.p.probny == true, G.p.probny == true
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
			if o == "pudla" then P.odswiezPudla() elseif o == "polka" then P.odswiezPolke() elseif o == "koty" then P.odswiezKoty() elseif o == "sklep" then P.odswiezSklep() elseif o == "zycia" then P.odswiezZycia() elseif o == "nagrody" then P.odswiezNagrody() end
		end
	end)
	G.naZakup(function(w) P.nagroda(w) end)
end
return P
