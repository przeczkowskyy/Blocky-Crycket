--!nonstrict
-- Kocia armia: to, co widać cały czas. W domu: rybki, przyciski i wielkie CHARGE!. W walce: karty kotów, pasek bazy, ATTACK i ZOOMIES.
local RS = game:GetService("ReplicatedStorage")
local W = RS:WaitForChild("Armia")
local D, R = require(W:WaitForChild("Dane")), require(W:WaitForChild("Rachunki"))
local U = require(script.Parent.Ui)
local G = require(script.Parent.Gracz)
local Dz = require(script.Parent.Dzwiek)
local Zas = require(script.Parent.Zasoby) :: any
local H = { tryb = "nic" }
local hex, n, K = U.hex, U.n, U.K
local floor, max, min, clamp, sin, abs, exp = math.floor, math.max, math.min, math.clamp, math.sin, math.abs, math.exp
local korzen, dom, walka, wynik
local e = {}

------------------------------------------------------------------ warstwa pełnego ekranu: błysk, czerwone brzegi, pasy filmowe
local pelny
local function budujPelny()
	pelny = U.ekran("ArmiaBlysk", 30, true)
	e.blysk = n("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(1, 1, 1), BackgroundTransparency = 1, ZIndex = 9 }, pelny)
	e.wini = {}
	for i, q in { { UDim2.fromScale(1, 0.24), UDim2.fromScale(0, 0), 90 }, { UDim2.fromScale(1, 0.24), UDim2.fromScale(0, 0.76), 270 }, { UDim2.fromScale(0.16, 1), UDim2.fromScale(0, 0), 0 }, { UDim2.fromScale(0.16, 1), UDim2.fromScale(0.84, 0), 180 } } do
		local f = n("Frame", { Size = q[1], Position = q[2], BackgroundColor3 = hex("#FF2E4C"), BackgroundTransparency = 1 }, pelny)
		n("UIGradient", { Rotation = q[3], Transparency = NumberSequence.new(0, 1) }, f)
		e.wini[i] = f
	end
	e.czas = n("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = hex("#6A4BFF"), BackgroundTransparency = 1 }, pelny)
	e.gora = n("Frame", { Size = UDim2.new(1, 0, 0, 0), BackgroundColor3 = Color3.new(0, 0, 0), ZIndex = 5 }, pelny)
	e.dol = n("Frame", { Size = UDim2.new(1, 0, 0, 0), Position = UDim2.fromScale(0, 1), AnchorPoint = Vector2.new(0, 1), BackgroundColor3 = Color3.new(0, 0, 0), ZIndex = 5 }, pelny)
	e.duzy = U.tekst(pelny, "", 90, { size = UDim2.new(1, 0, 0, 150), pos = UDim2.fromScale(0.5, 0.3), kotw = Vector2.new(0.5, 0.5), z = 8 })
	e.duzyS = n("UIScale", {}, e.duzy)
	e.duzy2 = U.tekst(pelny, "", 32, { size = UDim2.new(1, 0, 0, 50), pos = UDim2.new(0.5, 0, 0.3, 78), kotw = Vector2.new(0.5, 0.5), z = 8, kolor = K.zolty })
end
function H.blysk(kolor: Color3?, czas: number?, sila: number?)
	e.blysk.BackgroundColor3 = kolor or Color3.new(1, 1, 1)
	e.blysk.BackgroundTransparency = 1 - (sila or 0.85)
	U.ruch(e.blysk, czas or 0.3, { BackgroundTransparency = 1 })
end
function H.pasy(ile: number, czas: number?)
	U.ruch(e.gora, czas or 0.3, { Size = UDim2.new(1, 0, 0, ile) })
	U.ruch(e.dol, czas or 0.3, { Size = UDim2.new(1, 0, 0, ile) })
end
function H.czerwien(sila: number) e.czer = max(e.czer or 0, sila) end
local nrDuzy = 0
-- wielki napis na środku; drugi wiersz opcjonalny
function H.duzy(txt: string, o)
	o = o or {}
	nrDuzy += 1
	local ja = nrDuzy
	e.duzy.Text, e.duzy.TextColor3, e.duzy.TextSize = txt, o.kolor or K.bialy, o.roz or 88
	e.duzy2.Text = o.pod or ""
	e.duzy.Position, e.duzy2.Position = UDim2.fromScale(0.5, o.y or 0.3), UDim2.new(0.5, 0, o.y or 0.3, (o.roz or 88) * 0.86)
	e.duzy.Rotation = o.obrot or 0
	e.duzyS.Scale = o.od or 2.2
	e.duzy.TextTransparency, e.duzy2.TextTransparency = 0, 0
	U.ruch(e.duzyS, 0.2, { Scale = 1 }, Enum.EasingStyle.Back)
	task.delay(o.czas or 1.1, function()
		if ja ~= nrDuzy then return end
		U.ruch(e.duzyS, 0.18, { Scale = 0.6 })
		task.wait(0.14)
		if ja == nrDuzy then e.duzy.Text, e.duzy2.Text = "", "" end
	end)
end

-- otwarcie okna gasi wielki napis, bo zasłaniałby jego treść
U.naOkno = function(otwarte: boolean)
	if otwarte and e.duzy then nrDuzy += 1; e.duzy.Text, e.duzy2.Text = "", "" end
end

------------------------------------------------------------------ komunikaty u góry
local kom = {}
function H.komunikat(txt: string, kolor: Color3?, czas: number?, ikona: string?)
	local f = U.pudlo(e.kom, { size = UDim2.fromOffset(560, 42), kolor = hex("#3A2147"), rog = 21, obrys = 3, z = 6 })
	f.BackgroundTransparency = 0.12
	if ikona then U.ikona(f, ikona, { size = UDim2.fromOffset(46, 46), pos = UDim2.new(0, 6, 0.5, 0), kotw = Vector2.new(0, 0.5), z = 8 }) end
	U.tekst(f, txt, 21, { kolor = kolor, size = UDim2.new(1, if ikona then -70 else -24, 1, 0), pos = UDim2.fromOffset(if ikona then 56 else 12, 0), maks = true, z = 8 })
	local s = n("UIScale", { Scale = 0.5 }, f)
	U.ruch(s, 0.2, { Scale = 1 }, Enum.EasingStyle.Back)
	table.insert(kom, f)
	if #kom > 3 then local q = table.remove(kom, 1); if q then q:Destroy() end end
	task.delay(czas or 4, function()
		U.ruch(s, 0.16, { Scale = 0 })
		task.wait(0.17)
		local i = table.find(kom, f)
		if i then table.remove(kom, i) end
		f:Destroy()
	end)
end

------------------------------------------------------------------ dom
local function budujDom()
	dom = n("Frame", { Name = "dom", Size = UDim2.fromScale(1, 1), Visible = false }, korzen)
	-- rybki i siła
	local r = U.pudlo(dom, { size = UDim2.fromOffset(236, 58), pos = UDim2.fromOffset(14, 10), kolor = hex("#3A2147"), rog = 24 })
	U.ikona(r, "ryba", { size = UDim2.fromOffset(74, 74), pos = UDim2.new(0, -10, 0.5, 0), kotw = Vector2.new(0, 0.5), z = 4 })
	e.rybki = U.tekst(r, "0", 38, { size = UDim2.new(1, -70, 1, 0), pos = UDim2.fromOffset(62, 0), x = Enum.TextXAlignment.Left, z = 4 })
	e.rybkiS = n("UIScale", {}, e.rybki)
	e.rybkaBox = r
	e.dochod = U.tekst(dom, "", 18, { size = UDim2.fromOffset(220, 22), pos = UDim2.fromOffset(74, 70), x = Enum.TextXAlignment.Left, kolor = hex("#9CF58C"), obrys = 2 })
	local s = U.pudlo(dom, { size = UDim2.fromOffset(170, 38), pos = UDim2.fromOffset(262, 20), kolor = hex("#3A2147"), rog = 19, obrys = 3 })
	U.ikona(s, "i_miecz", { size = UDim2.fromOffset(44, 44), pos = UDim2.new(0, -6, 0.5, 0), kotw = Vector2.new(0, 0.5), z = 4 })
	e.moc = U.tekst(s, "", 22, { size = UDim2.new(1, -46, 1, 0), pos = UDim2.fromOffset(40, 0), x = Enum.TextXAlignment.Left, z = 4, kolor = K.zolty })
	-- lewa kolumna
	-- (tylko dwa rzędy: niżej na telefonie jest gałka ruchu)
	local lewa = n("Frame", { Size = UDim2.fromOffset(256, 190), Position = UDim2.new(0, 14, 0, 102) }, dom)
	n("UIGridLayout", { CellSize = UDim2.fromOffset(74, 74), CellPadding = UDim2.fromOffset(10, 16), SortOrder = Enum.SortOrder.LayoutOrder }, lewa)
	e.przyc = {}
	for i, q in { { "sklep", "i_sklep", "SHOP", K.roz }, { "koty", "i_koty", "CATS", K.nieb }, { "ksiega", "i_ksiega", "INDEX", K.fiol }, { "zycia", "i_zycie", "LIVES", K.czer }, { "polka", "duck", "ITEMS", hex("#1FB5A3") } } do
		local b = U.przycisk(lewa, { size = UDim2.fromOffset(74, 74), kolor = q[4], ikona = q[2], ikonaRoz = 0.92, rog = 20, fn = function() U.otworz(q[1]) end })
		b.b.LayoutOrder = i
		U.tekst(b.b, q[3], 16, { size = UDim2.new(1, 20, 0, 20), pos = UDim2.new(0.5, 0, 1, -6), kotw = Vector2.new(0.5, 0), z = 8 })
		e.przyc[q[1]] = { b = b, znak = U.znaczek(b.b) }
	end
	-- prawy górny róg: ustawienia i zaproszenie znajomych
	U.przycisk(dom, { size = UDim2.fromOffset(54, 54), pos = UDim2.new(1, -16, 0, 10), kotw = Vector2.new(1, 0), kolor = K.szary, ikona = "i_zebatka", ikonaRoz = 0.86, rog = 16, warga = 5, fn = function() U.otworz("ustaw") end })
	local za = U.przycisk(dom, { size = UDim2.fromOffset(168, 54), pos = UDim2.new(1, -80, 0, 10), kotw = Vector2.new(1, 0), kolor = K.nieb, tekst = "INVITE", ikona = "i_koty", ikonaRoz = 1, roz = 24, pod = "+10% FISH EACH", podRoz = 13, wciecie = 48, rog = 16, warga = 5, fn = function() H.zapros() end })
	e.zapros = za
	-- prawa strona: nagrody, obok oferta, pod nimi szczęście
	local pr = U.przycisk(dom, { size = UDim2.fromOffset(92, 92), pos = UDim2.new(1, -16, 0, 80), kotw = Vector2.new(1, 0), kolor = K.zolty, ikona = "i_prezent", ikonaRoz = 0.95, rog = 24, fn = function() U.otworz("nagrody") end })
	e.prezT = U.tekst(pr.b, "", 20, { size = UDim2.new(1, 40, 0, 24), pos = UDim2.new(0.5, 0, 1, -8), kotw = Vector2.new(0.5, 0), z = 8 })
	e.prezZ = U.znaczek(pr.b)
	e.prez = pr
	local of = U.przycisk(dom, { size = UDim2.fromOffset(92, 92), pos = UDim2.new(1, -122, 0, 80), kotw = Vector2.new(1, 0), kolor = K.roz, ikona = "kot_bucket", ikonaRoz = 1.02, rog = 24, fn = function() U.otworz("sklep") end })
	e.oferT = U.tekst(of.b, "", 17, { size = UDim2.new(1, 34, 0, 24), pos = UDim2.new(0.5, 0, 1, -8), kotw = Vector2.new(0.5, 0), z = 8, kolor = K.zolty })
	e.ofer = of
	local sz = U.pudlo(dom, { size = UDim2.fromOffset(132, 38), pos = UDim2.fromOffset(446, 20), kolor = K.ziel, rog = 19, obrys = 3 })
	U.ikona(sz, "i_koniczyna", { size = UDim2.fromOffset(46, 46), pos = UDim2.new(0, -8, 0.5, 0), kotw = Vector2.new(0, 0.5), z = 4 })
	e.szczT = U.tekst(sz, "", 19, { size = UDim2.new(1, -44, 1, 0), pos = UDim2.fromOffset(38, 0), z = 4 })
	e.szcz = sz
	-- misje: zawsze trzy następne cele na widoku, gotowa świeci na zielono
	e.misje = {}
	-- (nad nimi, na wysokości 204, siedzi pasek wydarzeń: klient/Wydarzenia.luau)
	e.misjeR = n("Frame", { Size = UDim2.fromOffset(226, 140), Position = UDim2.new(1, -16, 0, 256), AnchorPoint = Vector2.new(1, 0) }, dom)
	for i = 1, 3 do
		local f = U.pudlo(e.misjeR, { size = UDim2.fromOffset(226, 40), pos = UDim2.fromOffset(0, (i - 1) * 46), kolor = hex("#3A2147"), rog = 13, obrys = 3, przezr = 0.12, przycisk = true })
		local ik = U.ikona(f, "i_miecz", { size = UDim2.fromOffset(38, 38), pos = UDim2.new(0, 2, 0.5, 0), kotw = Vector2.new(0, 0.5), z = 5 })
		local t = U.tekst(f, "", 16, { size = UDim2.new(1, -52, 0, 20), pos = UDim2.fromOffset(43, 3), z = 5, maks = true, x = Enum.TextXAlignment.Left })
		local tor = n("Frame", { Size = UDim2.new(1, -56, 0, 11), Position = UDim2.new(0, 44, 1, -16), BackgroundColor3 = hex("#1E0F28"), ZIndex = 4 }, f)
		U.rog(tor, 6)
		local pas = n("Frame", { Size = UDim2.fromScale(0, 1), BackgroundColor3 = K.ziel, ZIndex = 5 }, tor)
		U.rog(pas, 6)
		local l = U.tekst(tor, "", 13, { z = 6 })
		e.misje[i] = { f = f, ik = ik, t = t, tor = tor, pas = pas, l = l, s = U.klik(f, function() if H.naMisje then H.naMisje(i) end end) }
	end
	-- dół: pudła, atak, ulepszenia
	local dol = n("Frame", { Size = UDim2.fromOffset(700, 128), Position = UDim2.new(0.5, 0, 1, -12), AnchorPoint = Vector2.new(0.5, 1) }, dom)
	local p1 = U.przycisk(dol, { size = UDim2.fromOffset(184, 96), pos = UDim2.new(0, 0, 1, 0), kotw = Vector2.new(0, 1), kolor = K.pom, tekst = "BOXES", ikona = "karton", roz = 29, wciecie = 72, ikonaRoz = 0.95, fn = function() U.otworz("pudla") end })
	e.pudla = { b = p1, znak = U.znaczek(p1.b) }
	local p2 = U.przycisk(dol, { size = UDim2.fromOffset(300, 118), pos = UDim2.new(0.5, 0, 1, 0), kotw = Vector2.new(0.5, 1), kolor = K.ziel, tekst = "CHARGE!", roz = 58, pod = "BASE 1", podRoz = 22, warga = 10, rog = 26, fn = function() if H.naBitwe then H.naBitwe(H.etap) end end })
	e.start = p2
	e.startS = n("UIScale", {}, p2.f)
	local p3 = U.przycisk(dol, { size = UDim2.fromOffset(184, 96), pos = UDim2.new(1, 0, 1, 0), kotw = Vector2.new(1, 1), kolor = K.nieb, tekst = "UPGRADE", ikona = "i_wyzej", roz = 30, wciecie = 66, ikonaRoz = 0.82, fn = function() U.otworz("ulep") end })
	e.ulep = { b = p3, znak = U.znaczek(p3.b) }
	-- wybór wcześniejszej bazy
	e.mniej = U.przycisk(dol, { size = UDim2.fromOffset(46, 46), pos = UDim2.new(0.5, -140, 1, -50), kotw = Vector2.new(0.5, 1), kolor = K.papier, tekst = "<", roz = 26, rog = 14, warga = 4, fn = function() H.wybierz((H.etap or 1) - 1) end, z = 6 })
	e.wiecej = U.przycisk(dol, { size = UDim2.fromOffset(46, 46), pos = UDim2.new(0.5, 140, 1, -50), kotw = Vector2.new(0.5, 1), kolor = K.papier, tekst = ">", roz = 26, rog = 14, warga = 4, fn = function() H.wybierz((H.etap or 1) + 1) end, z = 6 })
	e.cel = U.pudlo(dom, { size = UDim2.fromOffset(430, 34), pos = UDim2.new(0.5, 0, 1, -140), kotw = Vector2.new(0.5, 1), kolor = hex("#3A2147"), rog = 17, obrys = 3, przezr = 0.15 })
	e.celT = U.tekst(e.cel, "", 18, { size = UDim2.new(1, -20, 1, 0), pos = UDim2.fromOffset(10, 0), maks = true })
	e.palec = U.ikona(dom, "i_lapa", { size = UDim2.fromOffset(90, 90), kotw = Vector2.new(0.5, 0.5), z = 20 })
	e.palec.Visible = false
end
function H.wybierz(i: number)
	local p = G.p
	if not p then return end
	local maks = min(p.etap, D.OSTATNI)
	H.etap = clamp(i, 1, maks)
	local o = D.etapy[(H.etap - 1) % #D.etapy + 1]
	e.start.pod.Text = "BASE " .. H.etap .. " · " .. string.upper(o.nazwa)
	e.start.kolor(if o.boss then K.czer elseif H.etap < maks then K.pom else K.ziel)
	e.mniej.b.Visible, e.wiecej.b.Visible = H.etap > 1, H.etap < maks
end
-- podpowiedź „co dalej”: następne pudło, boss albo życie
local function cel(p): string
	-- nowe życie podpowiadamy dopiero, gdy świat zdąży się pokazać (sam przycisk LIVES świeci od razu)
	if R.mozeZycie(p) and p.etap > R.doZycia(p) + 3 then return "NEW LIFE READY! ALL CATS x1.6 STRONGER" end
	local nast = D.SWIATY[D.swiat(min(p.etap, D.OSTATNI)) + 1]
	if nast and p.etap >= nast.od - 3 then return "BEAT BASE " .. nast.od - 1 .. " TO ENTER " .. nast.nazwa .. "!" end
	for i, s in D.skrzynki do
		if p.rekord < s.baza then return "BEAT BASE " .. s.baza .. " TO UNLOCK THE " .. s.nazwa end
	end
	if p.etap > D.OSTATNI then return D.WKROTCE .. " OPENS SOON. COLLECT MORE LIVES!" end
	return "BEAT BASE " .. (R.doZycia(p)) .. " TO GET LIFE " .. (p.zycia + 1) .. " OF 9"
end
-- przycisk, który dochodzi dopiero w trakcie gry: wyskakuje i przez chwilę ma napis NEW!
local function odslon(q, tak: boolean)
	if q.b.b.Visible == tak and q.juz then return end
	local pokaz = tak and q.juz and dom.Visible
	q.b.b.Visible, q.juz = tak, true
	if not pokaz then return end
	q.s = q.s or n("UIScale", {}, q.b.b)
	q.s.Scale = 0.1
	U.ruch(q.s, 0.55, { Scale = 1 }, Enum.EasingStyle.Back)
	Dz.graj("ulepsz", { tempo = 1.15 })
	local t = U.tekst(q.b.b, "NEW!", 28, { size = UDim2.fromOffset(100, 32), pos = UDim2.new(0.5, 0, 0, -6), kotw = Vector2.new(0.5, 0.5), z = 12, kolor = K.zolty })
	t.Rotation = -8
	task.delay(9, function() t:Destroy() end)
end
-- co można teraz kupić, żeby zapalić czerwone znaczki
function H.znaczki(p)
	local ul = false
	for _, u in D.ulepszenia do local l = R.lvl(p, u.id); if l < u.max and p.rybki >= R.cenaUlepszenia(u.id, l) then ul = true end end
	e.ulep.znak.Visible = ul
	local pu = false
	for i, s in D.skrzynki do if R.odblokowana(p, i) and (p.rybki >= s.cena or (p.darmowe[s.id] or 0) > 0) then pu = true end end
	e.pudla.znak.Visible = pu
	local ile = 0
	for _, x in p.darmowe do ile += x end
	e.pudla.b.t.Text = if ile > 0 then "OPEN " .. ile else "BOXES"
	e.przyc.zycia.znak.Visible = R.mozeZycie(p)
	odslon(e.przyc.polka, p.rekord >= D.POLKA.baza)
	odslon(e.przyc.zycia, p.zycia > 0 or p.rekord >= D.ZYCIA.baza - 3)
	e.przyc.polka.znak.Visible = (p.pchniecia or 0) > 0
	local lacz = false
	for _, x in p.koty do if x >= D.DO_LACZENIA then lacz = true end end
	e.przyc.koty.znak.Visible = lacz
end
-- jedna oferta naraz, dopiero po drugiej bazie: najpierw zabawa, potem sklep
local OFERTY = { { "zestaw", "kot_bucket", "STARTER PACK" }, { "rybki2", "ryba", "x2 FISH" }, { "vip", "korona", "VIP" }, { "luck2", "i_koniczyna", "x2 LUCK" }, { "wiecej", "i_armia", "+6 CATS" }, { "auto", "i_otworz", "AUTO OPEN" } }
local function oferta(p)
	if p.rekord < 2 then return nil end
	-- kot dnia zaraz po pakiecie startowym, dopóki dziś nie kupiony
	if (p.zestaw or not G.losowaniaOk) and p.oferta and not p.oferta.kupiony then return { "kot_" .. p.oferta.kot, "kot_" .. p.oferta.kot, "CAT OF THE DAY" } end
	for _, q in OFERTY do
		local mam = p.karnety[q[1]] or (q[1] == "zestaw" and p.zestaw)
		if not mam and (G.losowaniaOk or (q[1] ~= "zestaw" and q[1] ~= "luck2")) then return q end
	end
	return nil
end
function H.zapros()
	local ok = pcall(function()
		local SS = game:GetService("SocialService")
		local ja = game:GetService("Players").LocalPlayer
		if SS:CanSendGameInviteAsync(ja) then SS:PromptGameInvite(ja) else error("nie") end
	end)
	if not ok then H.komunikat("Every friend on this server gives you +10% fish!", K.bialy, 3.5, "i_koty") end
end
local function misje(p)
	local l = {}
	for i, q in e.misje do
		local m = p.misje and p.misje.l[i]
		q.f.Visible = false
		q.gotowa = m ~= nil and not m.wziete and m.ile >= m.cel
		if m and not m.wziete then
			table.insert(l, { i = i, q = q })
			local op
			for _, x in D.MISJE do if x.id == m.id then op = x end end
			U.zmienIkone(q.ik, op.ikona)
			q.t.Text = if q.gotowa then "CLAIM YOUR REWARD!" else string.format(op.tekst, m.cel)
			q.l.Text = m.ile .. " / " .. m.cel
			q.pas.Size = UDim2.fromScale(clamp(m.ile / m.cel, 0.02, 1), 1)
			q.f.BackgroundColor3, q.f.BackgroundTransparency = if q.gotowa then hex("#2FA84A") else hex("#3A2147"), if q.gotowa then 0 else 0.12
		end
	end
	-- gotowe do odebrania na górze; na telefonie najwyżej dwie, bo niżej jest przycisk skoku
	table.sort(l, function(a, b) if a.q.gotowa ~= b.q.gotowa then return a.q.gotowa end; return a.i < b.i end)
	for nr, x in l do
		x.q.f.Visible = nr <= (if U.dotyk() then 2 else 3)
		x.q.f.Position = UDim2.fromOffset(0, (nr - 1) * 46)
	end
	e.misjeR.Visible = #l > 0 and p.rekord >= 1
end
function H.nastepnyPrezent(p)
	local s = G.sekDnia()
	for i, q in D.prezenty do
		if not (p.prezenty.wziete and p.prezenty.wziete["p" .. i]) then return i, q.min * 60 - s end
	end
	return nil, 0
end

------------------------------------------------------------------ walka
local function budujWalke()
	walka = n("Frame", { Name = "walka", Size = UDim2.fromScale(1, 1), Visible = false }, korzen)
	local g = U.pudlo(walka, { size = UDim2.fromOffset(470, 34), pos = UDim2.new(0.5, 0, 0, 30), kotw = Vector2.new(0.5, 0), kolor = hex("#3A2147"), rog = 17 })
	local w = n("Frame", { Size = UDim2.new(1, -8, 1, -8), Position = UDim2.fromOffset(4, 4), ClipsDescendants = false }, g)
	e.post = n("Frame", { Size = UDim2.fromScale(0, 1), BackgroundColor3 = K.ziel }, w)
	U.rog(e.post, 13)
	U.przejscie(e.post, Color3.new(1, 1, 1), hex("#C9E8B0"))
	e.postT = U.tekst(g, "", 21, { z = 5 })
	e.baza = U.tekst(walka, "", 24, { size = UDim2.fromOffset(560, 28), pos = UDim2.new(0.5, 0, 0, 0), kotw = Vector2.new(0.5, 0), kolor = K.zolty })
	local cz = U.pudlo(walka, { size = UDim2.fromOffset(92, 40), pos = UDim2.new(0.5, 246, 0, 27), kolor = hex("#3A2147"), rog = 20 })
	e.zegar = U.tekst(cz, "1:40", 24, {})
	-- boss
	e.boss = U.pudlo(walka, { size = UDim2.fromOffset(560, 40), pos = UDim2.new(0.5, 0, 0, 74), kotw = Vector2.new(0.5, 0), kolor = hex("#3A2147"), rog = 20, obrys = 5 })
	local bw = n("Frame", { Size = UDim2.new(1, -10, 1, -10), Position = UDim2.fromOffset(5, 5) }, e.boss)
	e.bossB = n("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = hex("#FFF3DC") }, bw)
	U.rog(e.bossB, 15)
	e.bossP = n("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = K.czer, ZIndex = 2 }, bw)
	U.rog(e.bossP, 15)
	U.przejscie(e.bossP, Color3.new(1, 1, 1), hex("#C98AA0"))
	e.bossT = U.tekst(e.boss, "", 24, { z = 5 })
	e.bossI = U.ikona(e.boss, "krol", { size = UDim2.fromOffset(78, 78), pos = UDim2.new(0, -26, 0.5, 0), kotw = Vector2.new(0.5, 0.5), z = 6 })
	-- zdobyte rybki i armia
	local r = U.pudlo(walka, { size = UDim2.fromOffset(170, 46), pos = UDim2.fromOffset(14, 10), kolor = hex("#3A2147"), rog = 23 })
	U.ikona(r, "ryba", { size = UDim2.fromOffset(62, 62), pos = UDim2.new(0, -10, 0.5, 0), kotw = Vector2.new(0, 0.5), z = 4 })
	e.lup = U.tekst(r, "0", 30, { size = UDim2.new(1, -58, 1, 0), pos = UDim2.fromOffset(52, 0), x = Enum.TextXAlignment.Left, z = 4 })
	e.lupS = n("UIScale", {}, e.lup)
	local a = U.pudlo(walka, { size = UDim2.fromOffset(128, 40), pos = UDim2.fromOffset(14, 66), kolor = hex("#3A2147"), rog = 20, obrys = 3 })
	U.ikona(a, "i_armia", { size = UDim2.fromOffset(48, 48), pos = UDim2.new(0, -6, 0.5, 0), kotw = Vector2.new(0, 0.5), z = 4 })
	e.armia = U.tekst(a, "0/6", 24, { size = UDim2.new(1, -46, 1, 0), pos = UDim2.fromOffset(42, 0), x = Enum.TextXAlignment.Left, z = 4 })
	e.uciekaj = U.przycisk(walka, { size = UDim2.fromOffset(86, 40), pos = UDim2.fromOffset(14, 116), kolor = K.szary, tekst = "LEAVE", roz = 19, rog = 14, warga = 5, fn = function() if H.naDom then H.naDom() end end })
	-- karty kotów
	local kb = n("Frame", { Size = UDim2.fromOffset(500, 134), Position = UDim2.new(0.5, 0, 1, -8), AnchorPoint = Vector2.new(0.5, 1) }, walka)
	e.kartyR = n("Frame", { Size = UDim2.new(1, 0, 0, 102), Position = UDim2.fromScale(0, 1), AnchorPoint = Vector2.new(0, 1) }, kb)
	local en = U.pudlo(kb, { size = UDim2.fromOffset(430, 24), pos = UDim2.new(0.5, 14, 0, 0), kotw = Vector2.new(0.5, 0), kolor = hex("#3A2147"), rog = 12, obrys = 3 })
	local ew = n("Frame", { Size = UDim2.new(1, -6, 1, -6), Position = UDim2.fromOffset(3, 3) }, en)
	e.ener = n("Frame", { Size = UDim2.fromScale(0.5, 1), BackgroundColor3 = K.nieb }, ew)
	U.rog(e.ener, 9)
	for i = 1, 9 do n("Frame", { Size = UDim2.new(0, 3, 1, 0), Position = UDim2.fromScale(i / 10, 0), BackgroundColor3 = hex("#3A2147"), ZIndex = 3 }, ew) end
	U.ikona(en, "i_piorun", { size = UDim2.fromOffset(48, 48), pos = UDim2.new(0, -14, 0.5, 0), kotw = Vector2.new(0.5, 0.5), z = 5 })
	e.enerT = U.tekst(en, "5", 20, { z = 6 })
	-- atak i szał
	e.atak = U.przycisk(walka, { size = UDim2.fromOffset(136, 136), pos = UDim2.new(1, -18, 1, -16), kotw = Vector2.new(1, 1), kolor = K.pom, ikona = "i_pazury", ikonaRoz = 0.86, rog = 68, warga = 9, z = 5 })
	U.tekst(e.atak.b, "ATTACK", 22, { size = UDim2.new(1, 20, 0, 24), pos = UDim2.new(0.5, 0, 1, -22), kotw = Vector2.new(0.5, 0), z = 8 })
	e.szal = U.przycisk(walka, { size = UDim2.fromOffset(104, 104), pos = UDim2.new(1, -150, 1, -96), kotw = Vector2.new(1, 1), kolor = K.szary, ikona = "i_piorun", ikonaRoz = 0.8, rog = 52, warga = 7, z = 5 })
	e.szalT = U.tekst(e.szal.b, "ZOOMIES", 18, { size = UDim2.new(1, 30, 0, 22), pos = UDim2.new(0.5, 0, 1, -16), kotw = Vector2.new(0.5, 0), z = 8 })
	e.szalP = U.tekst(e.szal.b, "0%", 24, { z = 7 })
	e.ko = U.tekst(walka, "", 46, { size = UDim2.fromOffset(600, 60), pos = UDim2.fromScale(0.5, 0.56), kotw = Vector2.new(0.5, 0.5), kolor = hex("#FFB0BC") })
	-- seria: licznik po prawej, rośnie i zmienia kolor
	e.seria = n("Frame", { Size = UDim2.fromOffset(260, 132), Position = UDim2.new(1, -28, 0.37, 0), AnchorPoint = Vector2.new(1, 0.5), Visible = false }, walka)
	e.seriaS = n("UIScale", {}, e.seria)
	e.seriaL = U.tekst(e.seria, "x2", 82, { size = UDim2.new(1, 0, 0, 84), x = Enum.TextXAlignment.Right, z = 6 })
	e.seriaN = U.tekst(e.seria, "COMBO", 28, { size = UDim2.new(1, 0, 0, 30), pos = UDim2.fromOffset(0, 78), x = Enum.TextXAlignment.Right, z = 6 })
	local st = U.pudlo(e.seria, { size = UDim2.fromOffset(150, 16), pos = UDim2.new(1, 0, 0, 114), kotw = Vector2.new(1, 0), kolor = hex("#3A2147"), rog = 8, obrys = 3 })
	local sw = n("Frame", { Size = UDim2.new(1, -6, 1, -6), Position = UDim2.fromOffset(3, 3) }, st)
	e.seriaP = n("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = K.zolty }, sw)
	U.rog(e.seriaP, 5)
	-- życie własnego kota
	local z = U.pudlo(walka, { size = UDim2.fromOffset(170, 20), pos = UDim2.fromOffset(16, 166), kolor = hex("#3A2147"), rog = 10, obrys = 3 })
	local zw = n("Frame", { Size = UDim2.new(1, -6, 1, -6), Position = UDim2.fromOffset(3, 3) }, z)
	e.hp = n("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = K.czer }, zw)
	U.rog(e.hp, 7)
	e.hpT = U.tekst(z, "YOU", 14, { z = 5, obrys = 2 })
	e.postR, e.zegarR = g, cz
	e.zbedne = { g, e.baza, cz, r, a, e.uciekaj.b, kb, z }
end
-- licznik serii: n uderzeń pod rząd, t sekund do końca
local STOPNIE = { { 100, "" }, { 75, "#C77BFF" }, { 50, "#FF6B9A" }, { 25, "#FF9A3D" }, { 10, "#FFE46B" }, { 0, "#FFFFFF" } }
function H.seria(ile: number, t: number)
	e.serT = t
	if ile == e.serN then return end
	local przed = e.serN or 0
	e.serN = ile
	if ile < 3 then
		if e.seria.Visible and not e.serGasnie then
			e.serGasnie = true
			U.ruch(e.seriaS, 0.16, { Scale = 0 })
			task.delay(0.17, function() if (e.serN or 0) < 3 then e.seria.Visible = false end; e.serGasnie = false end)
		end
		return
	end
	e.serGasnie = false
	e.seria.Visible = true
	e.seriaL.Text = "x" .. ile
	e.serTecza = ile >= 100
	for _, s in STOPNIE do
		if ile >= s[1] then
			if s[2] ~= "" then local c = hex(s[2]); e.seriaL.TextColor3, e.seriaN.TextColor3, e.seriaP.BackgroundColor3 = c, c, c end
			break
		end
	end
	local baza = 0.72 + 0.4 * min(1, ile / 100)
	e.seriaS.Scale = baza * (if ile - przed >= 4 then 1.42 else 1.2)
	U.ruch(e.seriaS, 0.17, { Scale = baza })
	e.seria.Rotation = (math.random() - 0.5) * 9
	if H.naSerie then H.naSerie(ile, przed) end
end
-- wstęp pokazuje tylko Króla, ATTACK i ZOOMIES
function H.prosto(tak: boolean)
	e.prosto = tak
	for _, x in e.zbedne do x.Visible = not tak end
	e.szal.b.Visible = not tak
end
-- karty talii: ikona, koszt, klawisz
function H.karty(talia)
	e.karty = {}
	for _, x in e.kartyR:GetChildren() do x:Destroy() end
	local ile = #talia
	for i, w in talia do
		local k = D.koty[w.id]
		local f = U.kartaKota(e.kartyR, w.id, { size = UDim2.fromOffset(90, 100), pos = UDim2.new(0.5, (i - (ile + 1) / 2) * 98, 1, 0), kotw = Vector2.new(0.5, 1), war = w.war, gw = w.gw, przycisk = true, nazwaRoz = 14 })
		local c = n("Frame", { Size = UDim2.fromOffset(34, 34), Position = UDim2.new(1, 8, 0, -8), AnchorPoint = Vector2.new(1, 0), BackgroundColor3 = K.nieb, ZIndex = 7 }, f)
		U.rog(c, 17)
		U.obrys(c, 3)
		U.tekst(c, tostring(k.koszt), 22, { z = 8 })
		if not U.dotyk() then U.tekst(f, tostring(i), 16, { size = UDim2.fromOffset(20, 20), pos = UDim2.fromOffset(4, 2), z = 8, kolor = K.zolty }) end
		local ciem = n("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = hex("#2A1633"), BackgroundTransparency = 0.45, ZIndex = 6, Visible = false }, f)
		U.rog(ciem, 14)
		-- pełna armia: karta nie gaśnie, tylko rzuca kotem w bazę
		local rz = n("Frame", { Size = UDim2.new(1, 6, 0, 30), Position = UDim2.new(0.5, 0, 1, 3), AnchorPoint = Vector2.new(0.5, 1), BackgroundColor3 = K.pom, ZIndex = 5, Visible = false }, f)
		U.rog(rz, 10)
		U.obrys(rz, 3)
		U.tekst(rz, "THROW", 21, { z = 8 })
		e.karty[i] = { f = f, koszt = k.koszt, ciem = ciem, rz = rz, s = U.klik(f, function() end, true), pelna = false }
	end
	-- pierwsze bitwy: łapa pokazuje, że karty wysyłają koty
	e.palecW = U.ikona(e.kartyR, "i_lapa", { size = UDim2.fromOffset(84, 84), pos = UDim2.new(0.5, (1 - (ile + 1) / 2) * 98 + 26, 1, -10), kotw = Vector2.new(0.5, 0.5), z = 20 })
	e.palecW.Visible, e.palecW.Rotation = false, -30
	e.palecWX = (1 - (ile + 1) / 2) * 98 + 26
	e.bezKart = 0
	if H.naKarty then H.naKarty(e.karty) end
end
H.rzucone = 0 -- rzuty w tej sesji: po trzech łapa przestaje podpowiadać
function H.podskocz(i: number, dobrze: boolean, rzut: boolean?)
	local k = e.karty and e.karty[i]
	if not k then return end
	if dobrze then
		e.bezKart = -6
		if rzut then H.rzucone += 1 end
		k.s.Scale = 0.86
		U.ruch(k.s, 0.24, { Scale = 1 }, Enum.EasingStyle.Back)
	else
		local p = k.f.Position
		task.spawn(function() for q = 1, 4 do k.f.Position = p + UDim2.fromOffset(if q % 2 == 0 then 5 else -5, 0); task.wait(0.03) end; k.f.Position = p end)
	end
end
function H.elementy() return e end
-- wydarzenie, które trwa (nil = żadne): deszcz podwaja rybki z całej walki, złota minuta wyróżnia przycisk pudeł
function H.wydarzenie(w)
	H.wyd = w
	if w and w.id == "deszcz" and walka.Visible then H.deszczowa = true end
	e.pudla.b.kolor(if w and w.id == "zloto" then hex("#FFC928") else K.pom)
end

------------------------------------------------------------------ wynik bitwy
local function budujWynik()
	wynik = n("Frame", { Name = "wynik", Size = UDim2.fromScale(1, 1), Visible = false }, korzen)
	local f = n("Frame", { Size = UDim2.fromOffset(620, 372), Position = UDim2.fromScale(0.5, 0.5), AnchorPoint = Vector2.new(0.5, 0.5) }, wynik)
	e.wS = n("UIScale", {}, f)
	e.wF = f
	e.wP = U.pudlo(f, { size = UDim2.new(1, 0, 1, -64), pos = UDim2.fromOffset(0, 64), kolor = K.papier, rog = 28, obrys = 6 })
	e.wW = U.pudlo(f, { size = UDim2.fromOffset(520, 84), pos = UDim2.new(0.5, 0, 0, 18), kotw = Vector2.new(0.5, 0), kolor = K.ziel, rog = 24, obrys = 6, z = 4 })
	e.wT = U.tekst(e.wW, "", 48, { z = 6, size = UDim2.new(1, -20, 1, 0), pos = UDim2.fromOffset(10, 0), maks = true })
	e.wL = n("Frame", { Size = UDim2.new(1, -40, 0, 120), Position = UDim2.fromOffset(20, 52), ZIndex = 3 }, e.wP)
	n("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center, VerticalAlignment = Enum.VerticalAlignment.Center, Padding = UDim.new(0, 14) }, e.wL)
	e.wO = U.tekst(e.wP, "", 22, { size = UDim2.new(1, -30, 0, 30), pos = UDim2.fromOffset(15, 176), z = 4, maks = true, kolor = K.zolty })
	e.wB = n("Frame", { Size = UDim2.new(1, -30, 0, 78), Position = UDim2.new(0, 15, 1, -90), ZIndex = 4 }, e.wP)
	n("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center, Padding = UDim.new(0, 14) }, e.wB)
end
local function kafel(ikona, txt, kolor)
	local k = U.pudlo(e.wL, { size = UDim2.fromOffset(150, 116), kolor = kolor, rog = 18, obrys = 4, z = 4 })
	U.ikona(k, ikona, { size = UDim2.new(1, -20, 0.78, 0), pos = UDim2.new(0.5, 0, 0, -4), kotw = Vector2.new(0.5, 0), z = 5 })
	local t = U.tekst(k, txt, 24, { size = UDim2.new(1, -20, 0, 28), pos = UDim2.new(0, 10, 1, -32), z = 6, maks = true })
	local s = n("UIScale", { Scale = 0 }, k)
	return k, t, s
end
-- co: { wygrana, etap, rybki, postep, pudlo, pudla, odblok, pchniecia, polkaNowa }, akcje = { { tekst, kolor, fn } }
function H.pokazWynik(w, akcje)
	for _, x in e.wL:GetChildren() do if x:IsA("GuiObject") then x:Destroy() end end
	for _, x in e.wB:GetChildren() do if x:IsA("GuiObject") then x:Destroy() end end
	local wyg = w.wygrana
	e.wW.BackgroundColor3 = if wyg then K.ziel else K.fiol
	local finalO = wyg and w.etap >= D.OSTATNI -- ostatnia baza w grze: własny napis i zapowiedź
	e.wT.Text = if finalO then "YOU BEAT THE KING!" elseif wyg then (if w.boss then "BOSS DOWN!" else "BASE " .. w.etap .. " SMASHED!") else (if w.postep > 0.8 then "SO CLOSE! " .. floor(w.postep * 100) .. "%" else floor(w.postep * 100) .. "% SMASHED")
	local kafle = {}
	local _, t, s = kafel("ryba", "+0", hex("#FFE6A8"))
	table.insert(kafle, { s, function()
		local t0 = os.clock()
		while os.clock() - t0 < 0.7 and t.Parent do t.Text = "+" .. R.skrot(w.rybki * min(1, (os.clock() - t0) / 0.6)); Dz.graj("moneta", { co = 0.05, tempo = 1 + (os.clock() - t0) * 0.6, glosnosc = 0.6 }); task.wait() end
		t.Text = "+" .. R.skrot(w.rybki)
	end })
	if w.pudlo then local _, _, s2 = kafel(D.skrzynki[w.pudlo].id, "+" .. w.pudla .. (if w.pudla > 1 then " BOXES" else " BOX"), hex("#FFD0A0")); table.insert(kafle, { s2 }) end
	if w.pchniecia then local _, _, s3 = kafel("duck", "+" .. w.pchniecia .. (if w.pchniecia > 1 then " PUSHES" else " PUSH"), hex("#9FF0E4")); table.insert(kafle, { s3 }) end
	if wyg and (w.seria or 0) >= 10 then local _, _, s4 = kafel("i_piorun", "x" .. w.seria .. " COMBO", hex("#E9C9FF")); table.insert(kafle, { s4 }) end
	e.wO.Text = if finalO then D.WKROTCE .. " OPENS SOON. COLLECT MORE LIVES!" elseif w.odblok then "NEW BOX UNLOCKED: " .. D.skrzynki[w.odblok].nazwa .. "!" elseif w.polkaNowa then "NEW: THE SHELF! PUSH MUGS TO FIND ITEMS!" elseif w.deszcz then "FISH RAIN: x2 FISH FROM THIS FIGHT!" elseif wyg and (w.premia or 0) >= 0.05 then "COMBO BONUS: +" .. floor(w.premia * 100 + 0.5) .. "% FISH!" elseif wyg then "" else "UPGRADE YOUR CATS AND SMASH IT!"
	for i, a in akcje do
		local b = U.przycisk(e.wB, { size = UDim2.fromOffset(if i == 1 then 240 else 168, 78), kolor = a.kolor, tekst = a.tekst, roz = if i == 1 then 36 else 26, fn = a.fn, z = 5 })
		b.b.LayoutOrder = i
	end
	e.wF.Size = UDim2.fromOffset(if #kafle > 3 then 724 else 620, 372)
	-- po wygranej okno siada niżej, żeby nad nim było widać tańczące koty
	e.wF.AnchorPoint = Vector2.new(0.5, if wyg then 1 else 0.5)
	e.wF.Position = if wyg then UDim2.new(0.5, 0, 1, -8) else UDim2.fromScale(0.5, 0.5)
	wynik.Visible = true
	e.wS.Scale = 0.3
	U.ruch(e.wS, 0.32, { Scale = if wyg then 0.88 else 1 }, Enum.EasingStyle.Back)
	task.spawn(function()
		task.wait(0.25)
		for _, k in kafle do
			U.ruch(k[1], 0.22, { Scale = 1 }, Enum.EasingStyle.Back)
			Dz.graj("pop")
			if k[2] then task.spawn(k[2]) end
			task.wait(0.18)
		end
	end)
end
function H.schowajWynik() wynik.Visible = false end

------------------------------------------------------------------ tryby i klatka
function H.ustaw(tryb: string)
	H.tryb = tryb
	dom.Visible = tryb == "dom"
	walka.Visible = tryb == "walka"
	if tryb ~= "wynik" then wynik.Visible = false end
	if tryb == "dom" and G.p then H.wybierz(min(G.p.etap, D.OSTATNI)) end
end
local stare = { rybki = -1 }
function H.migawka(m, etapOpis, boss)
	if not walka.Visible then return end
	e.pC = m.postep
	e.zegar.Text = R.czas(m.czas)
	e.zegar.TextColor3 = if m.czas < 15 then K.czer else K.bialy
	e.enC = m.energia / D.ENERGIA.max
	e.enerT.Text = tostring(floor(m.energia))
	e.armia.Text = #m.koty .. "/" .. m.limit
	if e.karty then
		local pelno = #m.koty >= m.limit
		for _, k in e.karty do
			local nie = m.energia < k.koszt
			if k.rz.Visible ~= pelno then k.rz.Visible = pelno end
			if k.ciem.Visible ~= nie then
				k.ciem.Visible = nie
				if not nie then k.s.Scale = 1.12; U.ruch(k.s, 0.2, { Scale = 1 }) end
			end
		end
	end
	H.seria(m.seria or 0, m.seriaT or 0)
	-- ma energię i miejsce, a od paru sekund nie wysłał kota
	if e.palecW then
		local pelno = #m.koty >= m.limit
		local moze = m.energia >= 6 and (not pelno or H.rzucone < 3)
		if moze and pelno and not e.mowil and G.p and (G.p.wygrane or 0) < 12 then
			e.mowil = true
			H.komunikat("ARMY FULL! TAP A CAT TO THROW IT!", K.zolty, 3.5, "i_lapa")
		end
		e.bezKart = if moze then (e.bezKart or 0) + 0.1 else min(e.bezKart or 0, 0)
		e.palecWY = if pelno then -46 else -14 -- nie zasłania napisu THROW
		e.palecW.Visible = moze and e.bezKart > 2 and G.p ~= nil and (pelno or (G.p.wygrane or 0) < 4)
	end
	local ry = floor(m.rybki * (if G.p then R.mnoznikRybek(G.p) else 1) * (if H.deszczowa then D.WYDARZENIA.lista[1].rybki else 1))
	if ry ~= stare.lup then
		if ry > (stare.lup or 0) + 1 then e.lupS.Scale = 1.18; U.ruch(e.lupS, 0.18, { Scale = 1 }) end
		stare.lup = ry
		e.lup.Text = R.skrot(ry)
	end
	local sz = m.szalT > 0
	e.szalP.Text = if sz then tostring(math.ceil(m.szalT)) elseif m.szal >= 100 then "GO!" else floor(m.szal) .. "%"
	e.szal.kolor(if sz then K.zolty elseif m.szal >= 100 then K.roz else K.szary)
	e.gotowySzal = m.szal >= 100
	if m.hp < (stare.hp or 1) - 0.01 then H.czerwien(0.5) end
	stare.hp = m.hp
	e.hp.Size = UDim2.fromScale(max(0.02, m.hp), 1)
	e.ko.Text = if m.ko > 0 then "KNOCKED OUT! " .. math.ceil(m.ko) else ""
	e.bossC = boss
	e.stopC = m.stop
end
-- wygrana: pasek dochodzi do końca, nawet gdy ostatnia migawka była chwilę wcześniej
function H.pelny() e.pC, e.pV = 1, 0.97 end
-- przy bossie jego pasek zajmuje miejsce paska bazy
function H.boss(nazwa: string?, typ: string?)
	e.boss.Visible = nazwa ~= nil
	e.postR.Visible = nazwa == nil and not e.prosto
	-- pasek bossa stoi na samej górze i sam mówi, z kim walczymy: pod nim ma być widać twarz bossa
	e.baza.Visible = nazwa == nil and not e.prosto
	e.boss.Position = UDim2.new(0.5, 0, 0, -12)
	e.zegarR.Position = if nazwa then UDim2.new(0.5, 292, 0, -12) else UDim2.new(0.5, 246, 0, 27)
	if nazwa then U.zmienIkone(e.bossI, typ or "krol") end
	if nazwa then e.bossT.Text = nazwa; e.bossV, e.bossC = 1, 1 end
end
function H.nowaBitwa(opis)
	local o = D.etapy[(opis.etap - 1) % #D.etapy + 1]
	e.baza.Text = "BASE " .. opis.etap .. " · " .. string.upper(o.nazwa)
	e.pC, e.pV = 0, 0
	stare.lup, stare.hp = 0, 1
	H.deszczowa = H.wyd ~= nil and H.wyd.id == "deszcz"
	e.serN, e.serTecza, e.serGasnie = 0, false, false
	e.seria.Visible = false
	e.lup.Text = "0"
	H.karty(opis.talia)
	H.boss(nil)
end
local pokR = 0
function H.krok(dt: number, teraz: number)
	if e.czer and e.czer > 0 then
		e.czer = max(0, e.czer - dt * 1.4)
		for _, f in e.wini do f.BackgroundTransparency = 1 - e.czer end
	end
	local cel_ = if e.stopC and walka.Visible then 0.78 else 1
	if abs(e.czas.BackgroundTransparency - cel_) > 0.005 then e.czas.BackgroundTransparency += (cel_ - e.czas.BackgroundTransparency) * (1 - exp(-10 * dt)) end
	if dom.Visible and G.p then
		local r = G.p.rybki
		if r ~= pokR then
			local d = r - pokR
			pokR = if abs(d) < 1 then r else pokR + d * (1 - exp(-10 * dt))
			if abs(r - pokR) < 1 then pokR = r end
			local t = R.skrot(pokR)
			if e.rybki.Text ~= t then e.rybki.Text = t end
			if d > max(20, r * 0.02) and not e.bum then e.bum = true; e.rybkiS.Scale = 1.25; U.ruch(e.rybkiS, 0.25, { Scale = 1 }); task.delay(0.3, function() e.bum = false end) end
		end
		e.startS.Scale = 1 + abs(sin(teraz * 3)) * 0.028
		if H.wyd and H.wyd.id == "zloto" then e.pudla.b.s.Scale = 1 + abs(sin(teraz * 5)) * 0.07 end
		for i, q in e.misje do if q.gotowa then q.ik.Rotation = sin(teraz * 9 + i) * 14 elseif q.ik.Rotation ~= 0 then q.ik.Rotation = 0 end end
		stare.t = (stare.t or 0) - dt
		if stare.t <= 0 then
			stare.t = 0.5
			local p = G.p
			H.znaczki(p)
			local i, s = H.nastepnyPrezent(p)
			-- jeden przycisk na nagrodę dnia i prezenty za grę
			local dzis = p.dzien.data < p.dzis
			local wez = dzis or (i ~= nil and s <= 0)
			e.prezT.Text = if wez then "CLAIM!" elseif i then R.czas(s) else "REWARDS"
			e.prezZ.Visible, e.prezT.TextColor3 = wez, if wez then hex("#9CF58C") else K.bialy
			local of = oferta(p)
			e.ofer.b.Visible = of ~= nil
			if of and e.oferId ~= of[1] then
				e.oferId = of[1]
				U.zmienIkone(e.ofer.ikona, of[2])
				e.oferT.Text = of[3]
				local zloty = of[3] == "CAT OF THE DAY"
				e.ofer.ikona.ImageColor3 = if zloty then hex("#FFE27A") else Color3.new(1, 1, 1)
				e.ofer.kolor(if zloty then hex("#FFA41F") else K.roz)
			end
			e.zapros.b.Visible = p.rekord >= 1
			local zn = min(D.ZNAJOMI.maks, p.przyj or 0)
			e.zapros.pod.Text = if zn > 0 then "+" .. zn * 10 .. "% FISH ON" else "+10% FISH EACH"
			e.zapros.kolor(if zn > 0 then K.ziel else K.nieb)
			local lu = p.szczescieDo - workspace:GetServerTimeNow()
			local sr = (workspace:GetAttribute("SzczescieSerwera") or 0) - workspace:GetServerTimeNow()
			local l = max(lu, sr)
			e.szcz.Visible = l > 0
			if l > 0 then e.szczT.Text = (if lu > 0 and sr > 0 then "x4 " else "x2 ") .. R.czas(l) end
		end
	elseif walka.Visible then
		if e.pC then
			e.pV = (e.pV or 0) + (e.pC - (e.pV or 0)) * (1 - exp(-8 * dt))
			e.post.Size = UDim2.fromScale(max(0.03, e.pV), 1)
			e.postT.Text = floor(e.pV * 100 + 0.5) .. "%"
		end
		if e.enC then
			e.enV = (e.enV or 0) + (e.enC - (e.enV or 0)) * (1 - exp(-12 * dt))
			e.ener.Size = UDim2.fromScale(max(0.02, e.enV), 1)
		end
		if e.boss.Visible and e.bossC then
			e.bossP.Size = UDim2.fromScale(max(0.001, e.bossC), 1)
			e.bossV += (e.bossC - e.bossV) * (1 - exp(-3 * dt))
			e.bossB.Size = UDim2.fromScale(max(0.001, e.bossV), 1)
		end
		if e.seria.Visible then
			e.serT = max(0, (e.serT or 0) - dt)
			e.seriaP.Size = UDim2.fromScale(clamp(e.serT / D.SERIA.czas, 0.001, 1), 1)
			if e.serTecza then local c = Color3.fromHSV(teraz * 0.9 % 1, 0.55, 1); e.seriaL.TextColor3, e.seriaN.TextColor3, e.seriaP.BackgroundColor3 = c, c, c end
		end
		if e.palecW and e.palecW.Visible then e.palecW.Position = UDim2.new(0.5, e.palecWX, 1, (e.palecWY or -14) + abs(sin(teraz * 6)) * 16) end
		if e.gotowySzal then e.szal.s.Scale = 1 + abs(sin(teraz * 7)) * 0.09 end
	end
	if e.palec.Visible and e.palecCel then
		local c = e.palecCel
		if c.Parent then
			local a, s = c.AbsolutePosition - dom.AbsolutePosition, c.AbsoluteSize
			e.palec.Position = UDim2.fromOffset((a.X + s.X * 0.72) / U.skala, (a.Y + s.Y * 0.95 + abs(sin(teraz * 6)) * 16) / U.skala)
		end
	end
end
-- łapa pokazuje, co kliknąć (pierwsze minuty)
function H.palec(co: any)
	e.palecCel = if co == "start" then e.start.b elseif co == "pudla" then e.pudla.b.b elseif co == "ulep" then e.ulep.b.b else nil
	e.palec.Visible = e.palecCel ~= nil
	e.palec.Rotation = -30
end
function H.buduj()
	korzen = U.ekran("ArmiaHud", 2)
	e.korzen = korzen
	e.kom = n("Frame", { Size = UDim2.new(0, 560, 0, 150), Position = UDim2.new(0.5, 0, 0, 118), AnchorPoint = Vector2.new(0.5, 0), ZIndex = 6 }, korzen)
	n("UIListLayout", { Padding = UDim.new(0, 6), HorizontalAlignment = Enum.HorizontalAlignment.Center }, e.kom)
	budujDom()
	budujWalke()
	budujWynik()
	budujPelny()
	H.boss(nil)
	G.naZmiane(function(p, pelna)
		if not pelna then return end
		e.dochod.Text = if p.dochod <= 0 then "" elseif p.dochod < 1 then "+" .. max(1, floor(p.dochod * 60)) .. " /MIN WHILE CATS NAP" else "+" .. (if p.dochod < 10 then string.format("%.1f", p.dochod) else R.skrot(p.dochod)) .. " /S WHILE CATS NAP"
		e.moc.Text = R.skrot(p.moc)
		e.celT.Text = cel(p)
		misje(p)
		if dom.Visible then H.wybierz(min(H.etap or 99, min(p.etap, D.OSTATNI))) end
	end)
end
H.zas = Zas
return H
