--!nonstrict
-- Kocia armia: sen bez końca od strony gracza. Okno z zasadami i tablicą tygodnia, trzy karty mocy po każdym piętrze, podsumowanie po przebudzeniu.
-- Serwer: P.sen w serwer/Gra.luau, układ pięter i moce: D.SEN, D.MOCE i D.opis w wspolne/Dane.luau.
local W = game:GetService("ReplicatedStorage"):WaitForChild("Armia")
local D, R = require(W:WaitForChild("Dane")), require(W:WaitForChild("Rachunki"))
local U = require(script.Parent.Ui)
local G = require(script.Parent.Gracz)
local Hud = require(script.Parent.Hud)
local Dz = require(script.Parent.Dzwiek)
local E = require(script.Parent.Efekty)
local Kam = require(script.Parent.Kamera)
local Baza = require(script.Parent.Baza)
local Pokoje = require(script.Parent.Pokoje)
local Zas = require(script.Parent.Zasoby) :: any
local n, K, hex = U.n, U.K, U.hex
local V2, sin, abs, min, rnd = Vector2.new, math.sin, math.abs, math.min, math.random
local FIOL = hex("#C9A2FF")
local Sen = { trwa = false } -- trwa = gracz wybiera moc
local e: any = { karty = {} }
local korzen, pole
local stan: any = nil -- ostatnia wiadomość z serwera: wybor, moce, etap, naj, x, armia
local numer = 0 -- każde otwarcie wyboru ma swój numer, żeby spóźnione ruchy nie ruszały nowych kart

------------------------------------------------------------------ wybór mocy
local KW, KH, KO = 244, 338, 268
local function buduj()
	korzen = U.ekran("ArmiaSen", 6, true)
	pole = n("TextButton", { Name = "wybor", Text = "", AutoButtonColor = false, Selectable = false, Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(1, 1, 1), BackgroundTransparency = 1, Visible = false }, korzen)
	n("UIGradient", { Color = ColorSequence.new(hex("#1B0F45"), hex("#6A35B8")), Rotation = 90 }, pole)
	-- gwiazdy, które mrugają w tle
	e.gw = {}
	for i = 1, 16 do
		local g = n("ImageLabel", { Image = Zas.cz.gwiazda, Size = UDim2.fromOffset(14 + i % 4 * 7, 14 + i % 4 * 7), Position = UDim2.fromScale((i * 0.381) % 1, (i * 0.217) % 0.92 + 0.03), AnchorPoint = V2(0.5, 0.5), ImageColor3 = if i % 3 == 0 then hex("#FFE46B") else hex("#D9C2FF"), ImageTransparency = 1, BackgroundTransparency = 1, ZIndex = 1 }, pole)
		e.gw[i] = g
	end
	e.ks = U.ikona(pole, "i_ksiezyc", { size = UDim2.fromOffset(150, 150), pos = UDim2.new(1, -150, 0, 88), kotw = V2(0.5, 0.5), z = 1 })
	e.gora = n("Frame", { Size = UDim2.fromOffset(760, 110), Position = UDim2.new(0.5, 0, 0, 8), AnchorPoint = V2(0.5, 0), ZIndex = 3 }, pole)
	e.ta, e.taT = U.tasma(e.gora, "", { size = UDim2.fromOffset(450, 66), pos = UDim2.new(0.5, 0, 0, 34), kotw = V2(0.5, 0.5), kolor = K.fiol, roz = 38, z = 3 })
	e.pod = U.tekst(e.gora, "", 28, { size = UDim2.new(1, 0, 0, 34), pos = UDim2.fromOffset(0, 70), z = 4, maks = true, kolor = K.zolty })
	e.goraS = n("UIScale", {}, e.gora)
	-- następne piętro z bossem: jego twarz zamiast księżyca
	e.boss = n("Frame", { Size = UDim2.fromOffset(170, 170), Position = UDim2.new(1, -150, 0, 96), AnchorPoint = V2(0.5, 0.5), ZIndex = 3, Visible = false }, pole)
	e.bossI = U.ikona(e.boss, "i_czaszka", { size = UDim2.fromOffset(128, 128), pos = UDim2.fromScale(0.5, 0.44), kotw = V2(0.5, 0.5), z = 4 })
	e.bossT = U.tekst(e.boss, "NEXT: BOSS!", 25, { size = UDim2.new(1, 20, 0, 30), pos = UDim2.new(0.5, 0, 1, -34), kotw = V2(0.5, 0), z = 5, kolor = hex("#FF8A98") })
	-- dół: powrót, zebrane moce, rekord
	e.wstan = U.przycisk(pole, { size = UDim2.fromOffset(176, 62), pos = UDim2.new(0, 76, 1, -22), kotw = V2(0, 1), kolor = K.szary, tekst = "WAKE UP", roz = 27, z = 5, fn = function() Sen.obudz() end })
	e.rek = U.plytka(pole, { size = UDim2.fromOffset(196, 54), pos = UDim2.new(1, -76, 1, -24), kotw = V2(1, 1), rog = 27, z = 4 })
	U.ikona(e.rek, "i_puchar", { size = UDim2.fromOffset(60, 60), pos = UDim2.new(0, -6, 0.5, -2), kotw = V2(0, 0.5), z = 5 })
	e.rekT = U.tekst(e.rek, "", 24, { size = UDim2.new(1, -66, 1, 0), pos = UDim2.fromOffset(56, 0), z = 5, maks = true, x = Enum.TextXAlignment.Left })
	e.moce = n("Frame", { Size = UDim2.fromOffset(620, 58), Position = UDim2.new(0.5, 0, 1, -22), AnchorPoint = V2(0.5, 1), ZIndex = 4 }, pole)
	n("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center, VerticalAlignment = Enum.VerticalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder, Padding = UDim.new(0, 6) }, e.moce)
end
-- rząd mocy, które gracz już ma w tym śnie
local function pokazMoce(l, nowa: number?)
	for _, x in e.moce:GetChildren() do if x:IsA("GuiObject") then x:Destroy() end end
	Hud.rzadMocy(e.moce, l, 54, 600, nowa)
end
local function karta(i: number, nr: number, ile: number)
	local m = D.MOCE[nr]
	local rz = D.MOC_RZ[m.rz]
	local kol = hex(rz.kolor)
	local r = n("Frame", { Size = UDim2.fromOffset(KW, KH), AnchorPoint = V2(0.5, 0.5), Position = UDim2.new(0.5, (i - 2) * KO, 1.7, 0), Rotation = (i - 2) * 16, ZIndex = 3 + i }, pole)
	-- promienie za rzadszą kartą: osobno pod wszystkimi kartami, żeby nie świeciły po sąsiadach
	local pr
	if m.rz >= 2 then pr = n("ImageLabel", { Image = Zas.cz.promienie_tlo, ImageColor3 = kol, ImageTransparency = if m.rz == 3 then 0.25 else 0.6, Size = UDim2.fromOffset(KW * 2.1, KW * 2.1), Position = r.Position, AnchorPoint = V2(0.5, 0.5), BackgroundTransparency = 1, ZIndex = 2 }, pole) end
	local f = U.obraz(r, rz.ramka, { size = UDim2.fromOffset(KW, KH), z = 2, przycisk = true })
	local ik = U.ikona(f, m.ikona, { size = UDim2.fromOffset(142, 142), pos = UDim2.new(0.5, 0, 0, 98), kotw = V2(0.5, 0.5), z = 4 })
	U.tekst(f, m.nazwa, 31, { size = UDim2.new(1, -36, 0, 36), pos = UDim2.fromOffset(18, 174), z = 6, maks = true })
	U.tekst(f, string.upper(m.opis), 21, { size = UDim2.new(1, -62, 0, 76), pos = UDim2.new(0, 31, 1, -107), z = 6, zawijaj = true, maks = true, kolor = K.bialy })
	U.tasma(f, rz.nazwa, { size = UDim2.fromOffset(176, 42), pos = UDim2.new(0.5, 0, 0, 0), kotw = V2(0.5, 0.5), kolor = kol, roz = 23, z = 7, obrot = -2 })
	if ile > 0 then
		local z = U.plytka(f, { size = UDim2.fromOffset(74, 34), pos = UDim2.new(1, 6, 0, 30), kotw = V2(1, 0), rog = 17, przezr = 0.05, z = 8, kolor = hex("#2FA84A") })
		U.tekst(z, "LVL " .. ile + 1, 20, { z = 9 })
	end
	local q = { r = r, f = f, ik = ik, pr = pr, m = m, nr = nr, x = (i - 2) * KO, s = n("UIScale", {}, r), gotowa = false }
	U.klik(f, function() Sen.wybierz(i) end, true)
	return q
end
-- w: { wybor, moce, etap, naj, x, armia } i po piętrze jeszcze { pietro, pokonane, rybki, pudla, boss, rekord }
function Sen.pokaz(w)
	numer += 1
	local ja = numer
	stan = w
	Sen.trwa, Sen.wybrana = true, nil
	local nast = D.pietro(w.etap) or 1
	local pierwszy = (w.pokonane or 0) == 0
	U.zamknij(true)
	Hud.ustaw("nic")
	Hud.palec(nil)
	for _, q in e.karty do q.r:Destroy(); if q.pr then q.pr:Destroy() end end
	e.karty = {}
	e.taT.Text = if pierwszy then "FLOOR " .. nast else "FLOOR " .. nast - 1 .. " CLEARED!"
	e.ta.ImageColor3 = if pierwszy then K.fiol elseif w.boss then K.pom else K.ziel
	e.pod.Text = if pierwszy then (if (w.x or 1) > 1 then "PICK A POWER! FIRST DREAM TODAY: x" .. w.x .. " FISH" else "PICK YOUR FIRST POWER!") else "+" .. R.skrot(w.rybki or 0) .. " FISH" .. (if (w.pudla or 0) > 0 then "  +" .. w.pudla .. (if w.pudla > 1 then " BOXES" else " BOX") else "") .. "  ·  PICK A POWER!"
	local o = D.opis(w.etap)
	e.boss.Visible, e.ks.Visible = o.boss ~= nil, o.boss == nil
	if o.boss then U.zmienIkone(e.bossI, if U.jestIkona(o.boss) then o.boss else "i_czaszka") end
	e.rekT.Text = if (w.naj or 0) > 0 then "FLOOR " .. w.naj else "NO BEST YET"
	e.rek.BackgroundColor3 = if w.rekord then hex("#B8791A") else K.plyta
	pokazMoce(w.moce or {}, w.nowa)
	pole.Visible = true
	pole.BackgroundTransparency = 1
	U.ruch(pole, 0.35, { BackgroundTransparency = 0.16 })
	e.goraS.Scale = 0.4
	U.ruch(e.goraS, 0.32, { Scale = 1 }, Enum.EasingStyle.Back)
	-- pokój, do którego sen przejdzie za chwilę, wczytuje się pod kartami
	Pokoje.przygotuj(D.SWIATY[D.swiat(w.etap)].pokoj)
	Pokoje.przygotuj(D.SWIATY[D.swiat(w.etap + 3)].pokoj)
	local mam = {}
	for _, q in w.moce or {} do mam[q[1]] = q[2] end
	for i, nr in w.wybor do e.karty[i] = karta(i, nr, mam[nr] or 0) end
	task.spawn(function()
		task.wait(0.12)
		for i, q in e.karty do
			if ja ~= numer then return end
			U.ruch(q.r, 0.46, { Position = UDim2.new(0.5, q.x, 0.5, 14), Rotation = 0 }, Enum.EasingStyle.Back)
			Dz.graj("wyslij", { tempo = 0.9 + i * 0.12 })
			task.wait(0.13)
			if q.m.rz == 3 then
				Hud.blysk(hex("#FFC23D"), 0.5, 0.5)
				Dz.graj("fanfara2", { tempo = 1.1 })
				Kam.wstrzasnij(1, 0.3)
			elseif q.m.rz == 2 then Dz.graj("ulepsz", { tempo = 1.2 }) end
		end
		-- przez chwilę karty nie słuchają: gracz jeszcze stuka w ATTACK
		task.wait(0.45)
		if ja ~= numer then return end
		for _, q in e.karty do q.gotowa = true end
	end)
end
function Sen.wybierz(i: number)
	local q = e.karty[i]
	if not Sen.trwa or Sen.wybrana or not q or not q.gotowa then return end
	Sen.wybrana = i
	local ja = numer
	local kol = hex(D.MOC_RZ[q.m.rz].kolor)
	Dz.graj("klik2")
	Dz.graj(if q.m.rz == 3 then "fanfara3" else "ulepsz", { tempo = 1.1 })
	Hud.blysk(kol, 0.35, 0.45)
	q.r.ZIndex = 9
	for k, x in e.karty do if k ~= i then U.ruch(x.r, 0.3, { Position = UDim2.new(0.5, x.x * 1.5, 1.7, 0), Rotation = (k - 2) * 24 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In) end end
	U.ruch(q.r, 0.28, { Position = UDim2.new(0.5, 0, 0.5, 6) }, Enum.EasingStyle.Back)
	U.ruch(q.s, 0.28, { Scale = 1.16 }, Enum.EasingStyle.Back)
	task.spawn(function()
		task.wait(0.42)
		U.ruch(q.r, 0.24, { Position = UDim2.new(0.5, 0, 1, -50) }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
		U.ruch(q.s, 0.24, { Scale = 0.1 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
		local ok = G.prosba("sen", "moc", i)
		if not ok and ja == numer then
			-- serwer nie przyjął wyboru: karty wracają
			Dz.graj("odmowa")
			Sen.pokaz(stan)
		end
	end)
end
function Sen.zamknij()
	if not Sen.trwa then return end
	numer += 1
	Sen.trwa = false
	pole.Visible = false
	for _, q in e.karty do q.r:Destroy(); if q.pr then q.pr:Destroy() end end
	e.karty = {}
end
-- „WAKE UP”: po choćby jednym piętrze najpierw podsumowanie, a dom czeka pod przyciskiem
function Sen.obudz()
	if not Sen.trwa or Sen.wybrana then return end
	local w = stan
	Sen.zamknij()
	if (w.pokonane or 0) == 0 then Hud.naDom(); return end
	Sen.wynik({ co = "wynik", sen = true, wygrana = false, postep = 0, etap = w.etap, pietro = D.pietro(w.etap), pokonane = w.pokonane, naj = w.naj, rekord = w.byl, rybki = w.suma or 0, pudla = w.sumaP or 0, pudlo = w.pudlo, moce = w.moce, sam = true })
end

------------------------------------------------------------------ koniec snu
function Sen.wynik(w)
	Hud.ustaw("wynik")
	Hud.pokazWynik(w, {
		{ tekst = "DREAM AGAIN", kolor = K.fiol, fn = function() Hud.schowajWynik(); Sen.zasnij() end },
		{ tekst = "UPGRADE", kolor = K.nieb, fn = function() Hud.naDom(); task.wait(0.2); U.otworz("ulep") end },
		{ tekst = "HOME", kolor = K.szary, fn = function() Hud.naDom() end },
	})
	if w.rekord then Dz.graj("fanfara3"); Hud.blysk(FIOL, 0.4, 0.6) end
	task.delay(1.4, function() if Hud.tryb == "wynik" then Dz.muzyka("dom") end end)
end

------------------------------------------------------------------ piętro przeszło: krótka radość i karty
function Sen.pietro(t, w)
	Hud.bezBanerow()
	E.bezNapisow()
	Hud.pelny()
	Hud.kino(true)
	if w.boss then task.wait(1.12) end -- najpierw boss się rozpada
	Dz.graj("fanfara1", { tempo = 1.15 })
	Dz.graj("tlum", { glosnosc = 0.7 })
	Hud.duzy(if w.boss then "BOSS DOWN!" else "FLOOR " .. w.pietro .. "!", { roz = 92, kolor = if w.rekord then hex("#FFE46B") else FIOL, pod = if w.rekord then "NEW BEST!" elseif w.boss then Baza.KONIEC[w.boss] else nil, czas = if w.boss then 1.3 else 0.95, y = 0.4, od = 2.8 })
	Kam.wstrzasnij(1.1, 0.3)
	local h = t:bohaterPoz()
	if h then for i = 0, 2 do task.delay(i * 0.14, function() E.pyl("gwiazdozbior", h + Vector3.new((i - 1) * 9, 5, -7), { kolor = Color3.fromHSV(0.72 + i * 0.07, 0.45, 1) }) end) end end
	task.wait(if w.boss then 1.4 else 0.95)
	if t.faza == "koniec" and Hud.tryb == "walka" then Sen.pokaz(w) end
end

------------------------------------------------------------------ okno w domu
local ok: any = {}
local function budujOkno()
	local w = U.okno("sen", { tytul = "ENDLESS DREAM", kolor = K.fiol, ikona = "i_ksiezyc", w = 944, h = 482, naOtwarcie = function() Sen.odswiez(true) end })
	local l = n("Frame", { Size = UDim2.new(0.56, -8, 1, -118), Position = UDim2.fromOffset(4, 8), ZIndex = 3 }, w.t)
	for i, q in { { "i_ksiezyc", "SHORT FLOORS. NO LAST ONE." }, { "i_perk", "EVERY FLOOR: PICK A NEW POWER" }, { "i_koty", "YOUR CATS STAY WITH YOU" } } do
		local f = U.pudlo(l, { size = UDim2.new(1, 0, 0, 84), pos = UDim2.fromOffset(0, (i - 1) * 94), rog = 18, obrys = 3, kolor = hex("#8A5FD6"), kolorObrysu = hex("#4B2A8C"), z = 3 })
		U.ikona(f, q[1], { size = UDim2.fromOffset(84, 84), pos = UDim2.new(0, 4, 0.5, -2), kotw = V2(0, 0.5), z = 5 })
		U.tekst(f, q[2], 27, { size = UDim2.new(1, -112, 1, -10), pos = UDim2.fromOffset(96, 5), z = 5, maks = true, zawijaj = true, x = Enum.TextXAlignment.Left })
	end
	local p = U.pudlo(w.t, { size = UDim2.new(0.44, -8, 1, -118), pos = UDim2.new(1, -4, 0, 8), kotw = V2(1, 0), rog = 18, obrys = 3, kolor = hex("#3A2166"), kolorObrysu = hex("#241145"), z = 3 })
	U.tekst(p, "DEEPEST THIS WEEK", 25, { size = UDim2.new(1, -20, 0, 34), pos = UDim2.fromOffset(10, 6), z = 5, kolor = K.zolty, maks = true })
	ok.l = {}
	for i = 1, 5 do
		local r = n("Frame", { Size = UDim2.new(1, -28, 0, 42), Position = UDim2.fromOffset(14, 44 + (i - 1) * 45), ZIndex = 4 }, p)
		U.tekst(r, i .. ".", 25, { size = UDim2.fromOffset(32, 42), z = 5, x = Enum.TextXAlignment.Left, kolor = if i == 1 then K.zolty else K.bialy })
		local a = U.tekst(r, "", 25, { size = UDim2.new(1, -162, 1, 0), pos = UDim2.fromOffset(36, 0), z = 5, x = Enum.TextXAlignment.Left, maks = true })
		local b = U.tekst(r, "", 25, { size = UDim2.fromOffset(120, 42), pos = UDim2.new(1, 0, 0, 0), kotw = V2(1, 0), z = 5, x = Enum.TextXAlignment.Right, kolor = FIOL, maks = true })
		ok.l[i] = { r = r, a = a, b = b }
	end
	ok.pusto = U.tekst(p, "NOBODY YET.\nBE THE FIRST!", 30, { size = UDim2.new(1, -30, 1, -50), pos = UDim2.fromOffset(15, 44), z = 5, zawijaj = true })
	-- dół: rekord i przycisk
	local r = U.plytka(w.t, { size = UDim2.fromOffset(268, 78), pos = UDim2.new(0, 6, 1, -10), kotw = V2(0, 1), rog = 26, z = 4, kolor = hex("#8A5A2B"), przezr = 0.72 })
	U.ikona(r, "i_puchar", { size = UDim2.fromOffset(86, 86), pos = UDim2.new(0, -4, 0.5, -4), kotw = V2(0, 0.5), z = 5 })
	U.tekst(r, "YOUR BEST", 20, { size = UDim2.new(1, -96, 0, 26), pos = UDim2.fromOffset(86, 8), z = 5, x = Enum.TextXAlignment.Left })
	ok.naj = U.tekst(r, "", 32, { size = UDim2.new(1, -96, 0, 36), pos = UDim2.fromOffset(86, 34), z = 5, x = Enum.TextXAlignment.Left, kolor = K.zolty, maks = true })
	ok.b = U.przycisk(w.t, { size = UDim2.new(1, -296, 0, 98), pos = UDim2.new(1, -4, 1, -2), kotw = V2(1, 1), kolor = K.ziel, tekst = "FALL ASLEEP", roz = 44, pod = " ", podRoz = 22, z = 4, fn = function() Sen.zasnij() end })
	ok.x3 = U.tasma(ok.b.b, "x3 FISH TODAY!", { size = UDim2.fromOffset(210, 44), pos = UDim2.new(1, -86, 0, 2), kotw = V2(0.5, 0.5), kolor = K.czer, roz = 24, z = 8, obrot = 4 })
end
function Sen.odswiez(pobierz: boolean?)
	local p = G.p
	if not p or not ok.b then return end
	local s = p.sen or { naj = 0, dzien = 0 }
	ok.naj.Text = if (s.naj or 0) > 0 then "FLOOR " .. s.naj else "NONE YET"
	ok.b.pod.Text = "START ON FLOOR " .. D.pietroStart(p.rekord)
	ok.x3.Visible = (s.dzien or 0) ~= p.dzis
	local l = ok.top or {}
	ok.pusto.Visible = #l == 0
	for i, q in ok.l do
		local x = l[i]
		q.r.Visible = x ~= nil
		if x then q.a.Text, q.b.Text = x.nazwa, "FLOOR " .. x.pietro end
	end
	if pobierz then task.spawn(function() local w = G.prosba("sen", "top"); if w then ok.top = w.l; Sen.odswiez() end end) end
end
local prosi = false
function Sen.zasnij()
	if prosi or Sen.trwa then return end
	prosi = true
	local w = G.prosba("sen", "start")
	prosi = false
	if not w then Dz.graj("odmowa"); return end
	Dz.graj("pozytywka", { tempo = 0.8 })
	Hud.blysk(FIOL, 0.6, 0.35)
	Sen.pokaz(w)
end

function Sen.buduj() buduj(); budujOkno() end
function Sen.krok(_: number, t: number)
	if not pole or not pole.Visible then return end
	for i, g in e.gw do g.ImageTransparency = 0.25 + 0.6 * abs(sin(t * (0.7 + i % 5 * 0.16) + i)) end
	e.ks.Rotation = sin(t * 0.8) * 6
	if e.boss.Visible then e.bossI.Rotation = sin(t * 7) * 6 end
	for i, q in e.karty do
		q.ik.Rotation = sin(t * 2.1 + i) * 6
		q.ik.Position = UDim2.new(0.5, 0, 0, 98 + sin(t * 2.6 + i * 1.3) * 4)
		if q.pr then q.pr.Rotation, q.pr.Position = t * (if q.m.rz == 3 then 40 else 18), q.r.Position - UDim2.fromOffset(0, 16) end
	end
end
return Sen
