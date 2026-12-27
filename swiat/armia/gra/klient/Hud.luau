--!nonstrict
-- Kocia armia: to, co widać cały czas. W domu: rybki, przyciski i wielkie CHARGE!. W walce: karty kotów, pasek bazy, ATTACK i ZOOMIES.
local RS = game:GetService("ReplicatedStorage")
local W = RS:WaitForChild("Armia")
local D, R = require(W:WaitForChild("Dane")), require(W:WaitForChild("Rachunki"))
local U = require(script.Parent.Ui)
local G = require(script.Parent.Gracz)
local Dz = require(script.Parent.Dzwiek)
local Zas = require(script.Parent.Zasoby) :: any
local E = require(script.Parent.Efekty)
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
	E.cisza = max(E.cisza, os.clock() + (o.czas or 1.1) + 0.1)
	e.duzyDo = os.clock() + (o.czas or 1.1) + 0.15
	if e.baner then o.y = max(o.y or 0.3, 0.56) end -- pod banerem, nie na nim
	if H.tryb ~= "walka" and e.przerwijKom then e.przerwijKom() end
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

------------------------------------------------------------------ komunikaty: zawsze jeden naraz, reszta czeka w kolejce
local kolejka, trwaK = {}, nil
local banery, trwaB = {}, false -- banery walki (para przyjaciół, mały boss) dzielą z komunikatami jedno miejsce, więc czekają na siebie
local nastepnyBaner
local function nastepnyKom()
	if trwaK or trwaB or #kolejka == 0 or not e.kom then return end
	-- wielki napis stoi w tym samym miejscu: komunikat czeka, aż zejdzie
	local czeka = (e.duzyDo or 0) - os.clock()
	if czeka > 0 then task.delay(czeka + 0.05, nastepnyKom); return end
	local q = table.remove(kolejka, 1)
	trwaK = q
	q.od = os.clock()
	E.szept = os.clock() + min(q.czas, 2.6)
	local szer = clamp(110 + #q.txt * 12.5, 260, 780)
	local f = U.plytka(e.kom, { size = UDim2.fromOffset(szer, 46), pos = UDim2.fromScale(0.5, 0), kotw = Vector2.new(0.5, 0), rog = 23, przezr = 0.14, z = 6 })
	if q.ikona then U.ikona(f, q.ikona, { size = UDim2.fromOffset(56, 56), pos = UDim2.new(0, 2, 0.5, 0), kotw = Vector2.new(0, 0.5), z = 8 }) end
	U.tekst(f, q.txt, 23, { kolor = q.kolor, size = UDim2.new(1, if q.ikona then -78 else -28, 1, 0), pos = UDim2.fromOffset(if q.ikona then 60 else 14, 0), maks = true, z = 8 })
	local s = n("UIScale", { Scale = 0.5 }, f)
	U.ruch(s, 0.2, { Scale = 1 }, Enum.EasingStyle.Back)
	task.spawn(function()
		local t0 = os.clock()
		-- gdy ktoś czeka, bieżący schodzi szybciej
		while os.clock() - t0 < q.czas and not (#kolejka + #banery > 0 and os.clock() - t0 > 1.4) do task.wait(0.1) end
		U.ruch(s, 0.14, { Scale = 0 })
		task.wait(0.15)
		f:Destroy()
		trwaK = nil
		nastepnyBaner()
		nastepnyKom()
	end)
end
-- wielki napis wjeżdża na komunikat: komunikat znika od razu, a nieprzeczytany wraca po nim
e.przerwijKom = function()
	local q = trwaK
	if not q then return end
	if os.clock() - q.od < 1.6 then table.insert(kolejka, 1, { txt = q.txt, kolor = q.kolor, czas = q.czas, ikona = q.ikona }) end
	q.czas = 0
end
function H.komunikat(txt: string, kolor: Color3?, czas: number?, ikona: string?)
	txt = string.upper(txt) -- w tym kroju małe litery m, n, e wyglądają inaczej niż reszta napisu
	if trwaK and trwaK.txt == txt then return end
	for _, q in kolejka do if q.txt == txt then return end end
	table.insert(kolejka, { txt = txt, kolor = kolor, czas = czas or 4, ikona = ikona })
	if #kolejka > 3 then table.remove(kolejka, 1) end
	nastepnyKom()
end

------------------------------------------------------------------ dom
local function budujDom()
	dom = n("Frame", { Name = "dom", Size = UDim2.fromScale(1, 1), Visible = false }, korzen)
	-- rybki i siła
	local r = U.plytka(dom, { size = UDim2.fromOffset(214, 56), pos = UDim2.fromOffset(20, 10), rog = 28 })
	U.ikona(r, "i_kopa", { size = UDim2.fromOffset(82, 82), pos = UDim2.new(0, -16, 0.5, -2), kotw = Vector2.new(0, 0.5), z = 4 })
	e.rybki = U.tekst(r, "0", 40, { size = UDim2.new(1, -78, 1, 0), pos = UDim2.fromOffset(68, 0), x = Enum.TextXAlignment.Left, z = 4, maks = true })
	e.rybkiS = n("UIScale", {}, e.rybki)
	e.dochod = U.tekst(dom, "", 19, { size = UDim2.fromOffset(180, 22), pos = UDim2.fromOffset(90, 66), x = Enum.TextXAlignment.Left, kolor = hex("#9CF58C"), obrys = 2 })
	local s = U.plytka(dom, { size = UDim2.fromOffset(142, 42), pos = UDim2.fromOffset(250, 17), rog = 21 })
	U.ikona(s, "i_miecz", { size = UDim2.fromOffset(48, 48), pos = UDim2.new(0, -6, 0.5, 0), kotw = Vector2.new(0, 0.5), z = 4 })
	e.moc = U.tekst(s, "", 25, { size = UDim2.new(1, -52, 1, 0), pos = UDim2.fromOffset(44, 0), x = Enum.TextXAlignment.Left, z = 4, kolor = K.zolty, maks = true })
	local sz = U.plytka(dom, { size = UDim2.fromOffset(142, 42), pos = UDim2.fromOffset(406, 17), kolor = hex("#1F7A38"), rog = 21 })
	U.ikona(sz, "i_koniczyna", { size = UDim2.fromOffset(50, 50), pos = UDim2.new(0, -8, 0.5, 0), kotw = Vector2.new(0, 0.5), z = 4 })
	e.szczT = U.tekst(sz, "", 21, { size = UDim2.new(1, -50, 1, 0), pos = UDim2.fromOffset(42, 0), z = 4, maks = true })
	e.szcz = sz
	-- lewa kolumna: okrągłe guziki z uszami; pojawiają się wtedy, gdy są potrzebne (na telefonie niżej jest gałka ruchu)
	local lewa = n("Frame", { Size = UDim2.fromOffset(280, 200), Position = UDim2.new(0, 14, 0, 100) }, dom)
	n("UIGridLayout", { CellSize = UDim2.fromOffset(80, 86), CellPadding = UDim2.fromOffset(10, 14), SortOrder = Enum.SortOrder.LayoutOrder }, lewa)
	e.przyc = {}
	for i, q in { { "koty", "i_koty", "CATS", K.nieb }, { "sklep", "i_sklep", "SHOP", K.czer }, { "ksiega", "i_ksiega", "INDEX", K.pom }, { "polka", "duck", "ITEMS", K.nieb }, { "zycia", "i_zycie", "LIVES", K.zolty }, { "sen", "i_ksiezyc", "DREAM", K.szary } } do
		local kom_ = n("Frame", { LayoutOrder = i }, lewa)
		local b = U.uszaty(kom_, { roz = 80, kolor = q[4], ikona = q[2], ikonaRoz = 0.64, podpis = q[3], podpisRoz = 19, fn = function() U.otworz(q[1]) end })
		if q[1] == "sen" then b.b.ImageColor3 = hex("#B98CFF") end -- fioletowy guzik z szarego
		e.przyc[q[1]] = { b = b, kom = kom_, znak = U.znaczek(b.b) }
	end
	-- prawy górny róg: ustawienia i zaproszenie znajomych
	U.uszaty(dom, { roz = 54, pos = UDim2.new(1, -16, 0, 6), kotw = Vector2.new(1, 0), kolor = K.szary, ikona = "i_zebatka", ikonaRoz = 0.7, fn = function() U.otworz("ustaw") end })
	local za = U.przycisk(dom, { size = UDim2.fromOffset(158, 56), pos = UDim2.new(1, -82, 0, 9), kotw = Vector2.new(1, 0), kolor = K.nieb, tekst = "INVITE", ikona = "i_koty", ikonaRoz = 0.9, roz = 24, pod = "+10% FISH", podRoz = 15, wciecie = 56, fn = function() H.zapros() end })
	e.zapros = za
	-- prawa strona: nagrody, obok oferta
	local pr = U.uszaty(dom, { roz = 92, pos = UDim2.new(1, -16, 0, 74), kotw = Vector2.new(1, 0), kolor = K.zolty, ikona = "i_prezent", ikonaRoz = 0.68, podpis = "", podpisRoz = 20, fn = function() U.otworz("nagrody") end })
	e.prezT = pr.t
	e.prezZ = U.znaczek(pr.b)
	e.prez = pr
	local of = U.uszaty(dom, { roz = 92, pos = UDim2.new(1, -122, 0, 74), kotw = Vector2.new(1, 0), kolor = K.czer, ikona = "kot_bucket", ikonaRoz = 0.78, podpis = "", podpisRoz = 18, fn = function() U.otworz("sklep") end })
	e.oferT = of.t
	e.ofer = of
	-- misja: na widoku tylko jedna, najbliższa końca; dotknięcie rozwija wszystkie trzy, gotowa odbiera nagrodę
	-- (nad nią, na wysokości 196, siedzi pasek wydarzeń: klient/Wydarzenia.luau)
	e.misje = {}
	e.misjeR = n("Frame", { Size = UDim2.fromOffset(236, 150), Position = UDim2.new(1, -16, 0, 246), AnchorPoint = Vector2.new(1, 0) }, dom)
	for i = 1, 3 do
		local f = U.plytka(e.misjeR, { size = UDim2.fromOffset(236, 46), pos = UDim2.fromOffset(0, (i - 1) * 50), rog = 16, przycisk = true })
		local ik = U.ikona(f, "i_miecz", { size = UDim2.fromOffset(44, 44), pos = UDim2.new(0, 2, 0.5, 0), kotw = Vector2.new(0, 0.5), z = 5 })
		local te = U.tekst(f, "", 18, { size = UDim2.new(1, -60, 0, 23), pos = UDim2.fromOffset(49, 3), z = 5, maks = true, x = Enum.TextXAlignment.Left })
		local tor = n("Frame", { Size = UDim2.new(1, -62, 0, 13), Position = UDim2.new(0, 50, 1, -18), BackgroundColor3 = hex("#140A1C"), ZIndex = 4 }, f)
		U.rog(tor, 7)
		local pas = n("Frame", { Size = UDim2.fromScale(0, 1), BackgroundColor3 = K.ziel, ZIndex = 5 }, tor)
		U.rog(pas, 7)
		local l = U.tekst(tor, "", 15, { z = 6 })
		e.misje[i] = { f = f, ik = ik, t = te, tor = tor, pas = pas, l = l, s = U.klik(f, function() H.dotknijMisje(i) end) }
	end
	-- dół: pudła, atak, ulepszenia
	local dol = n("Frame", { Size = UDim2.fromOffset(710, 128), Position = UDim2.new(0.5, 0, 1, -8), AnchorPoint = Vector2.new(0.5, 1) }, dom)
	local p1 = U.przycisk(dol, { size = UDim2.fromOffset(186, 96), pos = UDim2.new(0, 0, 1, 0), kotw = Vector2.new(0, 1), kolor = K.pom, tekst = "BOXES", ikona = "karton", roz = 31, wciecie = 78, ikonaRoz = 0.92, fn = function() U.otworz("pudla") end })
	local zp, zpT = U.znaczek(p1.b, { pos = UDim2.fromOffset(12, 8) }) -- po lewej, bo z prawej strony siedzi strzałka wyboru bazy
	e.pudla = { b = p1, znak = zp, znakT = zpT }
	local p2 = U.przycisk(dol, { size = UDim2.fromOffset(312, 120), pos = UDim2.new(0.5, 0, 1, 0), kotw = Vector2.new(0.5, 1), kolor = K.ziel, tekst = "CHARGE!", roz = 60, pod = "BASE 1", podRoz = 22, fn = function() if H.naBitwe then H.naBitwe(H.etap) end end })
	e.start = p2
	e.startS = n("UIScale", {}, p2.f)
	local p3 = U.przycisk(dol, { size = UDim2.fromOffset(186, 96), pos = UDim2.new(1, 0, 1, 0), kotw = Vector2.new(1, 1), kolor = K.nieb, tekst = "UPGRADE", ikona = "i_wyzej", roz = 31, wciecie = 66, ikonaRoz = 0.8, fn = function() U.otworz("ulep") end })
	e.ulep = { b = p3, znak = U.znaczek(p3.b) }
	-- wybór wcześniejszej bazy
	e.mniej = U.przycisk(dol, { size = UDim2.fromOffset(50, 50), pos = UDim2.new(0.5, -146, 1, -52), kotw = Vector2.new(0.5, 1), kolor = K.papier, tekst = "<", roz = 28, fn = function() H.wybierz((H.etap or 1) - 1) end, z = 6 })
	e.wiecej = U.przycisk(dol, { size = UDim2.fromOffset(50, 50), pos = UDim2.new(0.5, 146, 1, -52), kotw = Vector2.new(0.5, 1), kolor = K.papier, tekst = ">", roz = 28, fn = function() H.wybierz((H.etap or 1) + 1) end, z = 6 })
	e.cel = U.plytka(dom, { size = UDim2.fromOffset(420, 32), pos = UDim2.new(0.5, 0, 1, -134), kotw = Vector2.new(0.5, 1), rog = 16 })
	e.celT = U.tekst(e.cel, "", 19, { size = UDim2.new(1, -20, 1, 0), pos = UDim2.fromOffset(10, 0), maks = true })
	e.palec = U.ikona(dom, "i_lapa", { size = UDim2.fromOffset(90, 90), kotw = Vector2.new(0.5, 0.5), z = 20 })
	e.palec.Visible = false
end
function H.wybierz(i: number)
	local p = G.p
	if not p then return end
	local maks = min(p.etap, D.OSTATNI)
	H.etap = clamp(i, 1, maks)
	local o = D.opis(H.etap)
	e.start.pod.Text = "BASE " .. H.etap .. " · " .. string.upper(o.nazwa)
	e.start.kolor(if o.boss then K.czer elseif H.etap < maks then K.pom else K.ziel)
	e.mniej.b.Visible, e.wiecej.b.Visible = H.etap > 1, H.etap < maks
end
-- podpowiedź „co dalej”: następne pudło, boss albo życie
local function cel(p): string
	-- nowe życie podpowiadamy dopiero, gdy świat zdąży się pokazać (sam przycisk LIVES świeci od razu)
	if R.mozeZycie(p) and p.etap > R.doZycia(p) + 3 then return "NEW LIFE READY! ALL CATS x1.6" end
	local nast = D.SWIATY[D.swiat(min(p.etap, D.OSTATNI)) + 1]
	if nast and p.etap >= nast.od - 3 then return "BASE " .. nast.od - 1 .. " OPENS " .. nast.nazwa .. "!" end
	for i, s in D.skrzynki do
		if p.rekord < s.baza then return "BASE " .. s.baza .. " UNLOCKS THE " .. s.nazwa end
	end
	if p.etap > D.OSTATNI then return if (p.sen.naj or 0) > 0 then "HOW DEEP CAN YOU DREAM? BEST: FLOOR " .. p.sen.naj else "YOU WON! NOW TRY THE ENDLESS DREAM" end
	if p.zycia >= D.ZYCIA.max then return "ALL NINE LIVES USED. FINISH BASE " .. D.OSTATNI .. "!" end
	return "BASE " .. (R.doZycia(p)) .. " UNLOCKS LIFE " .. (p.zycia + 1) .. " OF 9"
end
-- przycisk, który dochodzi dopiero w trakcie gry: wyskakuje i przez chwilę ma napis NEW!
local function odslon(q, tak: boolean): boolean
	if q.jest == tak then return false end
	local pokaz = tak and q.jest == false and dom.Visible
	q.jest = tak
	q.kom.Visible = tak
	if not pokaz then return false end
	q.s = q.s or n("UIScale", {}, q.kom)
	q.s.Scale = 0.1
	U.ruch(q.s, 0.55, { Scale = 1 }, Enum.EasingStyle.Back)
	Dz.graj("ulepsz", { tempo = 1.15 })
	local t = U.tekst(q.b.b, "NEW!", 28, { size = UDim2.fromOffset(100, 32), pos = UDim2.new(0.5, 0, 0, -6), kotw = Vector2.new(0.5, 0.5), z = 12, kolor = K.zolty })
	t.Rotation = -8
	task.delay(9, function() t:Destroy() end)
	return true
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
	e.pudla.znakT.Text = if ile > 0 then tostring(min(99, ile)) else "!"
	if ile > 0 then e.pudla.znak.Visible = true end
	e.przyc.zycia.znak.Visible = R.mozeZycie(p)
	odslon(e.przyc.sklep, p.rekord >= 1)
	odslon(e.przyc.ksiega, p.rekord >= 2)
	odslon(e.przyc.polka, p.rekord >= D.POLKA.baza)
	odslon(e.przyc.zycia, p.zycia > 0 or p.rekord >= D.ZYCIA.baza - 3)
	if odslon(e.przyc.sen, p.rekord >= D.SEN.od) then H.komunikat("NEW: THE ENDLESS DREAM!", hex("#C9A2FF"), 5, "i_ksiezyc") end
	e.przyc.sen.znak.Visible = p.sen ~= nil and p.sen.dzien ~= p.dzis -- potrójne rybki za pierwszy sen dnia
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
	if not ok then H.komunikat("EVERY FRIEND HERE = +10% FISH!", K.bialy, 3.5, "i_koty") end
end
local rozwin = 0 -- do tej chwili widać wszystkie trzy misje
local function misje(p)
	local l = {}
	for i, q in e.misje do
		local m = p.misje and p.misje.l[i]
		q.f.Visible = false
		q.gotowa = m ~= nil and not m.wziete and m.ile >= m.cel
		if m and not m.wziete then
			table.insert(l, { i = i, q = q, u = m.ile / m.cel })
			local op
			for _, x in D.MISJE do if x.id == m.id then op = x end end
			if op then
				U.zmienIkone(q.ik, op.ikona)
				q.t.Text = if q.gotowa then "CLAIM!" else string.format(op.tekst, m.cel)
			end
			q.l.Text = m.ile .. " / " .. m.cel
			q.pas.Size = UDim2.fromScale(clamp(m.ile / m.cel, 0.02, 1), 1)
			q.f.BackgroundColor3, q.f.BackgroundTransparency = if q.gotowa then hex("#2FA84A") else K.plyta, if q.gotowa then 0 else 0.28
		end
	end
	table.sort(l, function(a, b) if a.q.gotowa ~= b.q.gotowa then return a.q.gotowa end; if a.u ~= b.u then return a.u > b.u end; return a.i < b.i end)
	local ile = if os.clock() < rozwin then 3 else 1
	for nr, x in l do
		x.q.f.Visible = nr <= ile
		x.q.f.Position = UDim2.fromOffset(0, (nr - 1) * 50)
	end
	e.misjeR.Visible = #l > 0 and p.rekord >= 1
end
function H.dotknijMisje(i: number)
	if e.misje[i].gotowa then if H.naMisje then H.naMisje(i) end return end
	rozwin = if os.clock() < rozwin then 0 else os.clock() + 6
	misje(G.p)
	task.delay(6.1, function() if G.p and os.clock() >= rozwin then misje(G.p) end end)
end
function H.nastepnyPrezent(p)
	local s = G.sekDnia()
	for i, q in D.prezenty do
		if not (p.prezenty.wziete and p.prezenty.wziete["p" .. i]) then return i, q.min * 60 - s end
	end
	return nil, 0
end

------------------------------------------------------------------ walka
-- karty kotów: szerokość, wysokość i odstęp; razem z energią zajmują środek dołu, po lewej zostaje gałka, po prawej ATTACK
local KS, KW, KO = 100, 122, 107
local function budujWalke()
	walka = n("Frame", { Name = "walka", Size = UDim2.fromScale(1, 1), Visible = false }, korzen)
	-- góra: jeden pasek na wszystko (postęp bazy albo życie bossa), obok zegar
	local g = n("Frame", { Size = UDim2.fromOffset(560, 54), Position = UDim2.new(0.5, 0, 0, -10), AnchorPoint = Vector2.new(0.5, 0) }, walka)
	e.gorny = g
	e.gp = U.pasek(g, { size = UDim2.new(1, 0, 0, 54), kolor = K.ziel, biel = true, z = 2 })
	e.gpI = U.ikona(g, "i_mapa", { size = UDim2.fromOffset(82, 82), pos = UDim2.new(0, 2, 0.5, -1), kotw = Vector2.new(0.5, 0.5), z = 8 })
	e.gpT = U.tekst(g, "", 27, { size = UDim2.new(1, -142, 1, -4), pos = UDim2.fromOffset(48, 0), x = Enum.TextXAlignment.Left, z = 8, maks = true })
	e.gpU = U.tekst(g, "", 27, { size = UDim2.new(0, 78, 1, -4), pos = UDim2.new(1, -96, 0, 0), x = Enum.TextXAlignment.Right, z = 8 })
	e.gpS = n("UIScale", {}, g)
	local z = n("Frame", { Size = UDim2.fromOffset(140, 54), Position = UDim2.new(0.5, 286, 0, -10) }, walka)
	e.zegarR = z
	U.ikona(z, "i_stoper", { size = UDim2.fromOffset(52, 52), pos = UDim2.new(0, 0, 0.5, -2), kotw = Vector2.new(0, 0.5), z = 4 })
	e.zegar = U.tekst(z, "1:40", 29, { size = UDim2.new(1, -56, 1, -4), pos = UDim2.fromOffset(54, 0), x = Enum.TextXAlignment.Left, z = 4 })
	-- pod paskiem: czego boją się wieże, które stoją teraz przed armią
	e.slab = n("Frame", { Size = UDim2.fromOffset(300, 44), Position = UDim2.new(0.5, 0, 0, 48), AnchorPoint = Vector2.new(0.5, 0), Visible = false }, walka)
	e.slabP = U.plytka(e.slab, { size = UDim2.fromOffset(200, 40), pos = UDim2.new(0.5, 0, 0, 0), kotw = Vector2.new(0.5, 0), rog = 20 })
	e.slabT = U.tekst(e.slabP, "WEAK TO", 21, { size = UDim2.new(0, 96, 1, 0), pos = UDim2.fromOffset(16, 0), x = Enum.TextXAlignment.Left, z = 4, kolor = K.zolty })
	e.slabI = {}
	for i = 1, 3 do e.slabI[i] = U.ikona(e.slabP, "r_tank", { size = UDim2.fromOffset(50, 50), pos = UDim2.new(0, 112 + (i - 1) * 50, 0.5, 0), kotw = Vector2.new(0, 0.5), z = 5 }) end
	e.slabS = n("UIScale", {}, e.slab)
	U.uGory(korzen, g, z, 560, function(y) e.yPod = y; e.slab.Position = UDim2.new(0.5, e.slabX or 0, 0, y); if H.tryb == "walka" then e.kom.Position = UDim2.new(0.5, 0, 0, y + 48) end end)
	-- lewy górny róg: rybki z tej walki i wyjście
	e.lupI = U.ikona(walka, "ryba", { size = UDim2.fromOffset(58, 58), pos = UDim2.fromOffset(10, -8), z = 4 })
	e.lup = U.tekst(walka, "0", 34, { size = UDim2.fromOffset(150, 44), pos = UDim2.fromOffset(70, -4), x = Enum.TextXAlignment.Left, z = 4 })
	e.lupS = n("UIScale", {}, e.lup)
	e.uciekaj = U.przycisk(walka, { size = UDim2.fromOffset(92, 44), pos = UDim2.fromOffset(14, 52), kolor = K.szary, tekst = "LEAVE", roz = 20, fn = function() if H.naDom then H.naDom() end end })
	-- dół: energia i liczba kotów, pod nimi karty
	local kb = n("Frame", { Size = UDim2.fromOffset(KO * 5, KW + 40), Position = UDim2.new(0.5, 0, 1, -8), AnchorPoint = Vector2.new(0.5, 1) }, walka)
	e.dolny = kb
	e.kartyR = n("Frame", { Size = UDim2.new(1, 0, 0, KW), Position = UDim2.fromScale(0, 1), AnchorPoint = Vector2.new(0, 1) }, kb)
	e.en = U.pasek(kb, { size = UDim2.fromOffset(392, 34), pos = UDim2.new(0.5, -44, 0, -4), kotw = Vector2.new(0.5, 0), kolor = K.nieb, z = 3 })
	for i = 1, 9 do n("Frame", { Size = UDim2.new(0, 2, 1, 0), Position = UDim2.fromScale(i / 10, 0), AnchorPoint = Vector2.new(0.5, 0), BackgroundColor3 = K.obrys, BackgroundTransparency = 0.45, ZIndex = 5 }, e.en.tor) end
	U.ikona(e.en.r, "i_piorun", { size = UDim2.fromOffset(58, 58), pos = UDim2.new(0, 0, 0.5, 0), kotw = Vector2.new(0.5, 0.5), z = 7 })
	e.enerT = U.tekst(e.en.r, "5", 25, { z = 8, size = UDim2.new(1, 0, 1, -2) })
	e.armiaR = n("Frame", { Size = UDim2.fromOffset(110, 40), Position = UDim2.new(0.5, 160, 0, -8) }, kb)
	U.ikona(e.armiaR, "i_armia", { size = UDim2.fromOffset(46, 46), pos = UDim2.new(0, 0, 0.5, 0), kotw = Vector2.new(0, 0.5), z = 4 })
	e.armia = U.tekst(e.armiaR, "0/6", 25, { size = UDim2.new(1, -46, 1, 0), pos = UDim2.fromOffset(46, 0), x = Enum.TextXAlignment.Left, z = 4 })
	-- atak i szał
	e.atak = U.uszaty(walka, { roz = 150, pos = UDim2.new(1, -14, 1, -26), kotw = Vector2.new(1, 1), kolor = K.pom, ikona = "i_pazury", ikonaRoz = 0.7, podpis = "ATTACK", podpisRoz = 25, cicho = true, z = 5 })
	e.szal = U.uszaty(walka, { roz = 112, pos = UDim2.new(1, -126, 1, -168), kotw = Vector2.new(1, 1), kolor = K.szary, podpis = "ZOOMIES", podpisRoz = 20, cicho = true, z = 5 })
	-- żółty guzik wypełnia szary od dołu
	e.szalK = n("Frame", { Size = UDim2.fromScale(1, 0), Position = UDim2.fromScale(0, 1), AnchorPoint = Vector2.new(0, 1), ClipsDescendants = true, ZIndex = 1 }, e.szal.b)
	U.obraz(e.szalK, "o_zolty", { size = UDim2.fromOffset(112, 112 * 213 / 198), pos = UDim2.fromScale(0, 1), kotw = Vector2.new(0, 1), z = 1 })
	U.ikona(e.szal.b, "i_piorun", { size = UDim2.fromScale(0.72, 0.72), pos = UDim2.fromScale(0.5, 0.54), kotw = Vector2.new(0.5, 0.5), z = 3 })
	e.szalP = U.tekst(e.szal.b, "0%", 26, { z = 7, pos = UDim2.fromScale(0, 0.04) })
	-- seria: mały licznik po prawej u góry, rośnie i zmienia kolor
	e.seria = n("Frame", { Size = UDim2.fromOffset(190, 84), Position = UDim2.new(1, -16, 0, 0), AnchorPoint = Vector2.new(1, 0), Visible = false }, walka)
	e.seriaS = n("UIScale", {}, e.seria)
	e.seriaL = U.tekst(e.seria, "x2", 52, { size = UDim2.new(1, 0, 0, 54), x = Enum.TextXAlignment.Right, z = 6 })
	e.seriaN = U.tekst(e.seria, "COMBO", 20, { size = UDim2.new(1, 0, 0, 22), pos = UDim2.fromOffset(0, 50), x = Enum.TextXAlignment.Right, z = 6 })
	local st = n("Frame", { Size = UDim2.fromOffset(104, 9), Position = UDim2.new(1, 0, 0, 74), AnchorPoint = Vector2.new(1, 0), BackgroundColor3 = K.plyta }, e.seria)
	U.rog(st, 5)
	e.seriaP = n("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = K.zolty }, st)
	U.rog(e.seriaP, 5)
	e.okrz = U.tekst(walka, "", 28, { size = UDim2.fromOffset(300, 40), pos = UDim2.new(1, -16, 0, 90), kotw = Vector2.new(1, 0), x = Enum.TextXAlignment.Right, z = 6 })
	e.okrzS = n("UIScale", {}, e.okrz)
	e.zbedne = { e.gorny, e.zegarR, e.lupI, e.lup, e.armiaR, e.uciekaj.b, kb }
end
-- pochwała za serię: przy liczniku COMBO, nie na środku pola walki
local nrOkrz = 0
function H.okrzyk(txt: string, kolor: Color3)
	nrOkrz += 1
	local ja = nrOkrz
	e.okrz.Text, e.okrz.TextColor3 = txt, kolor
	e.okrzS.Scale = 2.1
	U.ruch(e.okrzS, 0.22, { Scale = 1 }, Enum.EasingStyle.Back)
	task.delay(1.5, function()
		if ja ~= nrOkrz then return end
		U.ruch(e.okrzS, 0.15, { Scale = 0 })
		task.wait(0.16)
		if ja == nrOkrz then e.okrz.Text = "" end
	end)
end
-- chwila wygranej: karty i guziki zjeżdżają z ekranu, zostaje sama scena
function H.kino(tak: boolean)
	if (e.kino or false) == tak then return end
	e.kino = tak
	for _, q in { { e.dolny, UDim2.new(0.5, 0, 1, -8) }, { e.atak.b, UDim2.new(1, -14, 1, -26) }, { e.szal.b, UDim2.new(1, -126, 1, -168) } } do
		if tak then U.ruch(q[1], 0.3, { Position = q[2] + UDim2.fromOffset(0, 340) }, Enum.EasingStyle.Quad, Enum.EasingDirection.In) else U.ruch(q[1], 0.01, { Position = q[2] }) end
	end
	e.uciekaj.b.Visible = not tak and not e.prosto
	e.slabP.Visible = not tak
	if tak then e.okrz.Text = "" end
end
-- licznik serii: n uderzeń pod rząd, t sekund do końca
local STOPNIE = { { 100, "" }, { 75, "#C77BFF" }, { 50, "#FF6B9A" }, { 25, "#FF9A3D" }, { 10, "#FFE46B" }, { 0, "#FFFFFF" } }
function H.seria(ile: number, t: number)
	e.serT = t
	if ile == e.serN then return end
	local przed = e.serN or 0
	e.serN = ile
	if ile < 5 then
		if e.seria.Visible and not e.serGasnie then
			e.serGasnie = true
			U.ruch(e.seriaS, 0.16, { Scale = 0 })
			task.delay(0.17, function() if (e.serN or 0) < 5 then e.seria.Visible = false end; e.serGasnie = false end)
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
	local baza = 0.8 + 0.25 * min(1, ile / 100)
	e.seriaS.Scale = baza * (if ile - przed >= 4 then 1.25 else 1.1)
	U.ruch(e.seriaS, 0.17, { Scale = baza })
	if H.naSerie then H.naSerie(ile, przed) end
end
-- wstęp pokazuje tylko Króla, ATTACK i ZOOMIES
function H.prosto(tak: boolean)
	e.prosto = tak
	for _, x in e.zbedne do x.Visible = not tak end
	e.szal.b.Visible = not tak
	e.slab.Visible = false
end
-- karta: kot, jedno słowo (co robi), koszt; świeci się i ma „x2”, gdy wieża przed armią boi się tej klasy
function H.karty(talia)
	e.karty = {}
	for _, x in e.kartyR:GetChildren() do x:Destroy() end
	local ile = #talia
	for i, w in talia do
		local k = D.koty[w.id]
		local kl = D.klasy[k.klasa]
		local x0 = (i - (ile + 1) / 2) * KO
		local m = n("Frame", { Size = UDim2.fromOffset(KS, KW), Position = UDim2.new(0.5, x0, 1, 0), AnchorPoint = Vector2.new(0.5, 1), ZIndex = 2 }, e.kartyR)
		-- poświata za kartą
		local gl = n("Frame", { Size = UDim2.new(1, 12, 1, 10), Position = UDim2.new(0.5, 0, 0.5, 0), AnchorPoint = Vector2.new(0.5, 0.5), BackgroundColor3 = K.zolty, ZIndex = 1, Visible = false }, m)
		U.rog(gl, 20)
		local f, ik, na, ro = U.kartaKota(m, w.id, { size = UDim2.fromOffset(KS, KW), war = w.war, gw = w.gw, przycisk = true, podpis = kl.nazwa, podpisRoz = 21, podpisKolor = K.bialy, nazwa = false, z = 2 })
		ro.Size, ro.Position = UDim2.fromOffset(44, 44), UDim2.fromOffset(-7, -8)
		-- koszt
		local c = n("Frame", { Size = UDim2.fromOffset(36, 36), Position = UDim2.new(1, 7, 0, -7), AnchorPoint = Vector2.new(1, 0), BackgroundColor3 = K.nieb, ZIndex = 7 }, f)
		U.rog(c, 18)
		U.obrys(c, 3)
		U.tekst(c, tostring(k.koszt), 24, { z = 8 })
		if not U.dotyk() then U.tekst(f, tostring(i), 17, { size = UDim2.fromOffset(22, 22), pos = UDim2.new(1, -24, 0, 30), z = 8, kolor = K.zolty }) end
		-- trzy łapki: ile takich samych kotów stoi już na torze (trzeci = MEGA)
		local kr = {}
		for q = 1, 3 do
			local o = n("Frame", { Size = UDim2.fromOffset(15, 15), Position = UDim2.new(0.5, (q - 2) * 19, 1, -4), AnchorPoint = Vector2.new(0.5, 0.5), BackgroundColor3 = K.plyta, ZIndex = 7 }, f)
			U.rog(o, 8)
			U.obrys(o, 2.5)
			kr[q] = o
		end
		-- cień, który schodzi z karty, gdy zbiera się energia
		local ciem = n("Frame", { Size = UDim2.new(1, -8, 1, -6), Position = UDim2.fromOffset(4, 3), BackgroundColor3 = hex("#1B0B24"), BackgroundTransparency = 0.42, ZIndex = 5, Visible = false }, f)
		U.rog(ciem, 14)
		local x2 = U.tekst(f, "x2", 34, { size = UDim2.fromOffset(60, 40), pos = UDim2.new(0, 22, 0, 52), kotw = Vector2.new(0.5, 0.5), z = 8, kolor = K.zolty })
		x2.Rotation, x2.Visible = -12, false
		m.Name, x2.Name, ciem.Name = "karta" .. i, "x2", "ciemno"
		e.karty[i] = { f = f, m = m, x0 = x0, id = w.id, klasa = k.klasa, slowo = kl.nazwa, koszt = k.koszt, ciem = ciem, gl = gl, x2 = x2, kr = kr, na = na, s = n("UIScale", {}, m), ma = 0, stan = "", swieci = false }
		U.klik(f, function() end, true)
	end
	-- pierwsze bitwy: łapa pokazuje, że karty wysyłają koty
	e.palecW = U.ikona(e.kartyR, "i_lapa", { size = UDim2.fromOffset(84, 84), pos = UDim2.new(0.5, 0, 1, -10), kotw = Vector2.new(0.5, 0.5), z = 20 })
	e.palecW.Visible, e.palecW.Rotation = false, -30
	e.palecNr, e.bezKart = 1, 0
	if H.naKarty then H.naKarty(e.karty) end
end
H.rzucone = 0 -- rzuty w tej sesji: po trzech łapa przestaje podpowiadać
function H.podskocz(i: number, dobrze: boolean, rzut: boolean?)
	local k = e.karty and e.karty[i]
	if not k then return end
	if dobrze then
		e.bezKart, e.lekcja = -6, 0
		if rzut then H.rzucone += 1 end
		k.s.Scale = 0.84
		U.ruch(k.s, 0.26, { Scale = 1 }, Enum.EasingStyle.Back)
	else
		local p = UDim2.new(0.5, k.x0, 1, 0)
		task.spawn(function() for q = 1, 4 do k.m.Position = p + UDim2.fromOffset(if q % 2 == 0 then 5 else -5, 0); task.wait(0.03) end; k.m.Position = p end)
	end
end
-- czego boją się żywe wieże w rzędzie przed armią: zestaw klas
local function slabosci(m, opis): ({ [string]: boolean }, { string })
	local zb, l = {}, {}
	if not opis then return zb, l end
	e.opisPo = e.opisPo or {}
	for _, x in m.budynki do
		local q = e.opisPo[x.id]
		if q and q.rzad == m.rzad and x.hp > 0 and x.slaby and not zb[x.slaby] then zb[x.slaby] = true; table.insert(l, x.slaby) end
	end
	return zb, l
end
-- baner na środku pod paskiem: para przyjaciół albo wejście małego bossa. Jeden naraz, wjeżdża z boku
nastepnyBaner = function()
	if trwaB or trwaK or #banery == 0 or not walka.Visible then return end
	-- wielki napis (wejście bossa, CHARGE!) najpierw schodzi, potem wjeżdża baner
	local czeka = (e.duzyDo or 0) - os.clock()
	if czeka > 0 then task.delay(czeka + 0.05, nastepnyBaner); return end
	trwaB, e.baner = true, true
	local q = table.remove(banery, 1)
	local f = n("Frame", { Size = UDim2.fromOffset(560, 104), Position = UDim2.new(0.5, -900, 0, (e.yPod or 48) + 46), AnchorPoint = Vector2.new(0.5, 0), ZIndex = 7 }, walka)
	U.plytka(f, { size = UDim2.new(1, 0, 0, 58), pos = UDim2.fromOffset(0, 46), rog = 22, przezr = 0.12, z = 1 })
	U.tasma(f, q.tytul, { size = UDim2.fromOffset(q.szer or 400, 58), pos = UDim2.new(0.5, 0, 0, 30), kotw = Vector2.new(0.5, 0.5), kolor = q.kolor, roz = 33, z = 3 })
	local iks = {}
	for i, nazwa in q.ikony do
		local lewo = i == 1
		iks[i] = U.ikona(f, nazwa, { size = UDim2.fromOffset(112, 112), pos = UDim2.new(if lewo then 0 else 1, if lewo then 26 else -26, 0.5, -4), kotw = Vector2.new(0.5, 0.5), z = 5 })
	end
	U.tekst(f, q.tekst, 24, { size = UDim2.new(1, -170, 0, 36), pos = UDim2.new(0.5, 0, 0, 64), kotw = Vector2.new(0.5, 0), z = 4, maks = true, kolor = K.zolty })
	U.ruch(f, 0.32, { Position = UDim2.new(0.5, 0, 0, (e.yPod or 48) + 46) }, Enum.EasingStyle.Back)
	if q.dzwiek then Dz.graj(q.dzwiek[1], q.dzwiek[2]) end
	E.cisza = max(E.cisza, os.clock() + q.czas + 0.4)
	task.spawn(function()
		local t0 = os.clock()
		while os.clock() - t0 < q.czas do
			for i, x in iks do x.Rotation = sin(os.clock() * 7 + i) * 7 end
			task.wait()
		end
		U.ruch(f, 0.22, { Position = UDim2.new(0.5, 900, 0, (e.yPod or 48) + 46) }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
		task.wait(0.24)
		f:Destroy()
		trwaB, e.baner = false, false
		nastepnyBaner()
		nastepnyKom()
	end)
end
local function baner(q)
	if e.prosto then return end -- we wstępie nic nie zasłania Króla
	table.insert(banery, q)
	if #banery > 2 then table.remove(banery, 1) end
	nastepnyBaner()
end
-- dwa zaprzyjaźnione koty spotkały się na torze; nowa = gracz widzi tę parę pierwszy raz
function H.para(i: number, nowa: boolean)
	local q = D.pary[i]
	baner({ tytul = q.nazwa, tekst = (if nowa then "NEW DUO! " else "") .. string.upper(D.PARA[q.co].tekst), ikony = { "kot_" .. q.a, "kot_" .. q.b }, kolor = K.roz, czas = if nowa then 2.6 else 1.6, szer = 400, dzwiek = { if nowa then "fanfara1" else "ulepsz", { tempo = 1.1 } } })
end
-- mały boss: imię, co umie i kogo na niego wysłać
function H.maly(o)
	local c = D.CECHY[o.cecha]
	baner({ tytul = o.nazwa, tekst = c.nazwa .. "! " .. string.upper(c.tekst), ikony = { if U.jestIkona(o.typ) then o.typ else "i_czaszka", D.klasy[c.klasa].ikona }, kolor = K.czer, czas = 2.8, szer = 430, dzwiek = { "ryk", { tempo = 1.4, glosnosc = 0.6 } } })
end
-- koniec walki: nic już nie czeka w kolejce, a to, co wisi, zaraz zejdzie
function H.bezBanerow() table.clear(banery); table.clear(kolejka); if trwaK then trwaK.czas = 0 end end
function H.elementy() return e end
-- wydarzenie, które trwa (nil = żadne): deszcz podwaja rybki z całej walki, złota minuta wyróżnia przycisk pudeł
function H.wydarzenie(w)
	H.wyd = w
	if w and w.id == "deszcz" and walka.Visible then H.deszczowa = true end
	e.pudla.b.kolor(if w and w.id == "zloto" then hex("#FFC928") else K.pom)
end

------------------------------------------------------------------ wynik bitwy: nagrody, co zrobił który kot i jedna rada
local function budujWynik()
	wynik = n("Frame", { Name = "wynik", Size = UDim2.fromScale(1, 1), Visible = false }, korzen)
	e.wF, e.wP, e.wT, e.wPu, e.wTa = U.karton(wynik, { size = UDim2.fromOffset(760, 392), pos = UDim2.fromScale(0.5, 0.5), tytul = "BASE SMASHED!", tasma = 560, kolor = K.ziel, z = 3 })
	e.wS = n("UIScale", {}, e.wF)
	-- lewa strona: nagrody; prawa: drużyna
	e.wL = n("Frame", { Size = UDim2.new(1, -20, 0, 112), Position = UDim2.fromOffset(10, 4), ZIndex = 3 }, e.wP)
	n("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center, VerticalAlignment = Enum.VerticalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder, Padding = UDim.new(0, 12) }, e.wL)
	e.wD = n("Frame", { Size = UDim2.new(1, -20, 0, 78), Position = UDim2.fromOffset(10, 120), ZIndex = 3 }, e.wP)
	n("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center, VerticalAlignment = Enum.VerticalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder, Padding = UDim.new(0, 8) }, e.wD)
	e.wR = n("Frame", { Size = UDim2.new(1, -30, 0, 34), Position = UDim2.fromOffset(15, 202), ZIndex = 4 }, e.wP)
	e.wRi = U.ikona(e.wR, "r_tank", { size = UDim2.fromOffset(42, 42), pos = UDim2.new(0, 0, 0.5, 0), kotw = Vector2.new(0, 0.5), z = 5 })
	e.wO = U.tekst(e.wR, "", 23, { size = UDim2.new(1, -48, 1, 0), pos = UDim2.fromOffset(46, 0), z = 5, maks = true, kolor = K.zolty })
	e.wB = n("Frame", { Size = UDim2.new(1, -10, 0, 80), Position = UDim2.new(0, 5, 1, -72), ZIndex = 6 }, e.wP)
	n("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder, Padding = UDim.new(0, 12) }, e.wB)
end
local function kafel(nr: number, ikona: string, txt: string) return U.nagroda(e.wL, nr, ikona, txt) end
-- moce snu w jednym rzędzie: pod kartami i w podsumowaniu po pobudce; l = { { numer mocy, ile razy } }
function H.rzadMocy(rodzic: Instance, l: { any }, maks: number, szer: number, nowa: number?): { any }
	local skale = {}
	local roz = min(maks, szer / max(1, #l) - 6)
	for i, q in l do
		local m = D.MOCE[q[1]]
		local f = U.plytka(rodzic, { size = UDim2.fromOffset(roz, roz), rog = 14, z = 4, przezr = 0.35, kolor = hex(D.MOC_RZ[m.rz].ciemny) })
		f.LayoutOrder = i
		U.ikona(f, m.ikona, { size = UDim2.new(1, 2, 1, 2), pos = UDim2.fromScale(0.5, 0.5), kotw = Vector2.new(0.5, 0.5), z = 5 })
		if q[2] > 1 then U.tekst(f, "x" .. q[2], 20, { size = UDim2.fromOffset(34, 22), pos = UDim2.new(1, 5, 1, 5), kotw = Vector2.new(1, 1), z = 7, kolor = K.zolty }) end
		local s = n("UIScale", { Scale = if q[1] == nowa then 1.8 else 1 }, f)
		if q[1] == nowa then U.ruch(s, 0.4, { Scale = 1 }, Enum.EasingStyle.Back) end
		table.insert(skale, s)
	end
	return skale
end
-- raport drużyny: kot, ikona klasy i to, z czego był najlepszy
local CO = { dmg = "#FF8A5B", leczy = "#FF9CC8", boost = "#FFC05B" }
local function druzyna(w): { any }
	local l = {}
	if not w.druzyna or #w.druzyna == 0 then return l end
	local maks = 1
	for _, q in w.druzyna do maks = max(maks, q.ile) end
	for i, q in w.druzyna do
		local k = D.koty[q.id]
		local f = U.plytka(e.wD, { size = UDim2.fromOffset(122, 76), rog = 16, przezr = 0.2, z = 4 })
		f.LayoutOrder = i
		U.ikona(f, "kot_" .. q.id, { size = UDim2.fromOffset(62, 62), pos = UDim2.fromOffset(-4, -8), z = 5 })
		U.klasa(f, k.klasa, { size = UDim2.fromOffset(30, 30), pos = UDim2.new(1, 4, 0, -6), kotw = Vector2.new(1, 0), z = 6 })
		U.tekst(f, R.skrot(q.ile), 23, { size = UDim2.fromOffset(62, 26), pos = UDim2.fromOffset(56, 20), z = 6, maks = true, kolor = hex(CO[q.co] or "#FFFFFF") })
		local tor = n("Frame", { Size = UDim2.new(1, -16, 0, 12), Position = UDim2.new(0, 8, 1, -18), BackgroundColor3 = hex("#140A1C"), ZIndex = 5 }, f)
		U.rog(tor, 6)
		local p = n("Frame", { Size = UDim2.fromScale(0.02, 1), BackgroundColor3 = hex(CO[q.co] or "#FFFFFF"), ZIndex = 6 }, tor)
		U.rog(p, 6)
		if i == 1 then local z = U.tekst(f, "BEST CAT", 17, { size = UDim2.fromOffset(110, 20), pos = UDim2.new(0.5, 0, 0, 1), kotw = Vector2.new(0.5, 0.5), z = 8, kolor = K.zolty }); z.Rotation = -3 end
		table.insert(l, { n("UIScale", { Scale = 0 }, f), function() U.ruch(p, 0.5, { Size = UDim2.fromScale(clamp(q.ile / maks, 0.03, 1), 1) }) end })
	end
	return l
end
-- w: { wygrana, etap, rybki, postep, pudlo, pudla, odblok, pchniecia, polkaNowa, druzyna, rada }, akcje = { { tekst, kolor, fn } }
function H.pokazWynik(w, akcje)
	for _, r in { e.wL, e.wD, e.wB } do for _, x in r:GetChildren() do if x:IsA("GuiObject") then x:Destroy() end end end
	local wyg = w.wygrana
	e.wTa.ImageColor3 = if wyg then K.ziel else K.fiol
	local finalO = wyg and w.etap >= D.OSTATNI -- ostatnia baza w grze: własny napis i zaproszenie do snu bez końca
	e.wT.Text = if w.sen then (if w.rekord then "NEW BEST: FLOOR " .. w.naj .. "!" else "YOU WOKE UP!") elseif finalO then "YOU BEAT THE GAME!" elseif wyg then (if w.boss then "BOSS DOWN!" else "BASE " .. w.etap .. " SMASHED!") else (if w.postep > 0.8 then "SO CLOSE! " .. floor(w.postep * 100) .. "%" else floor(w.postep * 100) .. "% SMASHED")
	local kafle = {}
	local _, t, s = kafel(1, "ryba", "+0")
	table.insert(kafle, { s, function()
		local t0 = os.clock()
		while os.clock() - t0 < 0.7 and t.Parent do t.Text = "+" .. R.skrot(w.rybki * min(1, (os.clock() - t0) / 0.6)); Dz.graj("moneta", { co = 0.05, tempo = 1 + (os.clock() - t0) * 0.6, glosnosc = 0.6 }); task.wait() end
		t.Text = "+" .. R.skrot(w.rybki)
	end })
	if w.pudlo then local _, _, s2 = kafel(2, D.skrzynki[w.pudlo].id, "+" .. w.pudla .. (if w.pudla > 1 then " BOXES" else " BOX")); table.insert(kafle, { s2 }) end
	if w.pchniecia then local _, _, s3 = kafel(3, "duck", "+" .. w.pchniecia .. (if w.pchniecia > 1 then " PUSHES" else " PUSH")); table.insert(kafle, { s3 }) end
	if wyg and (w.seria or 0) >= 10 then local _, _, s4 = kafel(4, "i_piorun", "x" .. w.seria .. " COMBO"); table.insert(kafle, { s4 }) end
	if w.sen then
		if w.pokonane > 0 and not w.rekord then local _, _, s5 = kafel(5, "i_ksiezyc", "FLOOR " .. w.pietro - 1); table.insert(kafle, { s5 }) end
		local _, _, s6 = kafel(6, "i_puchar", if (w.naj or 0) > 0 then "BEST " .. w.naj else "NO BEST YET")
		table.insert(kafle, { s6 })
	end
	local dr = druzyna(w)
	for _, q in dr do table.insert(kafle, q) end
	-- obudził się sam: zamiast raportu drużyny moce, które zebrał w tym śnie
	if #dr == 0 and w.moce and #w.moce > 0 then for _, s in H.rzadMocy(e.wD, w.moce, 72, 700) do s.Scale = 0; table.insert(kafle, { s }) end end
	-- jedna wiadomość: nowość, a jak jej nie ma, to rada po przegranej
	local kl = w.rada and D.klasy[w.rada]
	e.wO.Text = if w.sam then "THE DREAM WAITS FOR YOU. COME BACK ANY TIME!" elseif finalO then "NOW TRY THE ENDLESS DREAM. IT NEVER ENDS!" elseif w.odblok then "NEW BOX: " .. D.skrzynki[w.odblok].nazwa .. "!" elseif w.polkaNowa then "NEW: THE SHELF! PUSH MUGS OFF IT!" elseif w.deszcz then "FISH RAIN: x2 FISH!" elseif not wyg and w.ruch then w.ruch.tekst elseif not wyg and kl then string.upper(kl.rada) elseif wyg and (w.premia or 0) >= 0.05 then "COMBO BONUS: +" .. floor(w.premia * 100 + 0.5) .. "% FISH!" elseif wyg then "" else "UPGRADE YOUR CATS AND TRY AGAIN!"
	local ik = if not wyg and w.ruch then w.ruch.ikona elseif not wyg and kl then kl.ikona elseif w.odblok and wyg then D.skrzynki[w.odblok].id elseif w.polkaNowa then "duck" else nil
	e.wRi.Visible = ik ~= nil
	if ik then U.zmienIkone(e.wRi, ik) end
	e.wO.Position, e.wO.Size = UDim2.fromOffset(if ik then 48 else 0, 0), UDim2.new(1, if ik then -48 else 0, 1, 0)
	for i, a in akcje do
		local b = U.przycisk(e.wB, { size = UDim2.fromOffset(if i == 1 then 252 else 178, 80), kolor = a.kolor, tekst = a.tekst, roz = if i > 1 then 28 elseif a.pod then 34 else 40, pod = a.pod, podRoz = if i == 1 then 20 else 17, fn = a.fn, z = 5 })
		b.b.LayoutOrder = i
	end
	-- po wygranej okno siada niżej, żeby nad nim było widać tańczące koty
	e.wF.AnchorPoint = Vector2.new(0.5, if wyg then 1 else 0.5)
	e.wF.Position = if wyg then UDim2.new(0.5, 0, 1, -8) else UDim2.new(0.5, 0, 0.5, 6)
	wynik.Visible = true
	e.wS.Scale = 0.3
	U.ruch(e.wS, 0.32, { Scale = if wyg then 0.86 else 1 }, Enum.EasingStyle.Back)
	task.spawn(function()
		task.wait(0.25)
		for _, k in kafle do
			U.ruch(k[1], 0.22, { Scale = 1 }, Enum.EasingStyle.Back)
			Dz.graj("pop")
			if k[2] then task.spawn(k[2]) end
			task.wait(0.14)
		end
	end)
end
function H.schowajWynik() wynik.Visible = false end

------------------------------------------------------------------ tryby i klatka
function H.ustaw(tryb: string)
	H.tryb = tryb
	H.kino(false)
	dom.Visible = tryb == "dom"
	walka.Visible = tryb == "walka"
	e.kom.Position = UDim2.new(0.5, 0, 0, if tryb == "walka" then (e.yPod or 48) + 48 else 98)
	if tryb ~= "wynik" then wynik.Visible = false end
	if tryb == "dom" and G.p then H.wybierz(min(G.p.etap, D.OSTATNI)) end
end
local stare = { rybki = -1 }
function H.migawka(m, opis, boss)
	m.budynki = m.budynki or {} -- wstęp podaje migawkę bez listy wież
	if not walka.Visible then return end
	e.pC = m.postep
	e.zegar.Text = R.czas(m.czas)
	e.zegar.TextColor3 = if m.czas < 15 then K.czer else K.bialy
	e.energia = m.energia
	e.enC = m.energia / D.ENERGIA.max
	e.enerT.Text = tostring(floor(m.energia))
	local pelno = #m.koty >= m.limit
	e.armia.Text = #m.koty .. "/" .. m.limit
	e.armia.TextColor3 = if pelno then K.zolty else K.bialy
	-- słabości rzędu przed armią
	local zb, l = slabosci(m, opis)
	local klucz = table.concat(l, "+")
	if klucz ~= e.slabK then
		e.slabK = klucz
		e.slab.Visible = #l > 0 and not e.prosto
		for i, ik in e.slabI do ik.Visible = l[i] ~= nil; if l[i] then U.zmienIkone(ik, D.klasy[l[i]].ikona) end end
		e.slabP.Size = UDim2.fromOffset(118 + #l * 50, 40)
		if #l > 0 then e.slabS.Scale = 1.3; U.ruch(e.slabS, 0.25, { Scale = 1 }, Enum.EasingStyle.Back) end
	end
	if e.karty then
		local sam = {}
		for _, k in m.koty do if (k.lvl or 0) == 0 then sam[k.kot] = (sam[k.kot] or 0) + 1 end end
		for i, k in e.karty do
			local ile = min(2, sam[k.id] or 0)
			local mega = ile >= (e.naMega or D.MEGA.ile) - 1
			if ile ~= k.ma then
				k.ma = ile
				for q, o in k.kr do o.BackgroundColor3 = if q <= ile then K.zolty else K.plyta end
			end
			local stan = if mega then "MEGA!" elseif pelno then "THROW" else k.slowo
			if stan ~= k.stan then
				k.stan = stan
				k.na.Text, k.na.TextColor3 = stan, if mega then K.zolty elseif pelno then hex("#FFB9DA") else K.bialy
			end
			local sw = zb[k.klasa] == true
			if sw ~= k.swieci then k.swieci = sw; k.x2.Visible = sw; k.gl.Visible = sw or mega end
			k.gl.Visible = sw or mega
			local moze = m.energia >= k.koszt
			-- pierwsza lekcja: ta sama ikona na karcie i nad wieżą to podwójne obrażenia
			if sw and moze and not e.uczylX2 and G.p and (G.p.wygrane or 0) >= 1 and (G.p.wygrane or 0) < 6 then
				e.uczylX2, e.lekcja, e.palecNr = true, os.clock() + 5, i
				H.komunikat("SAME PICTURE = x2 DAMAGE! TAP IT!", K.zolty, 4.5, D.klasy[k.klasa].ikona)
			end
			if moze and k.ciem.Visible then k.ciem.Visible = false; k.s.Scale = 1.12; U.ruch(k.s, 0.2, { Scale = 1 }) elseif not moze then k.ciem.Visible = true end
		end
	end
	H.seria(m.seria or 0, m.seriaT or 0)
	-- ma energię i miejsce, a od paru sekund nie wysłał kota: łapa pokazuje najlepszą kartę
	if e.palecW then
		local moze = m.energia >= 6 and (not pelno or H.rzucone < 3)
		if moze and pelno and not e.mowil and G.p and (G.p.wygrane or 0) < 12 then
			e.mowil = true
			H.komunikat("ARMY FULL! TAP A CAT TO THROW IT!", K.zolty, 3.5, "i_lapa")
		end
		e.bezKart = if moze then (e.bezKart or 0) + 0.1 else min(e.bezKart or 0, 0)
		local lekcja = os.clock() < (e.lekcja or 0)
		local pokaz = lekcja or (moze and e.bezKart > 2 and G.p ~= nil and (pelno or (G.p.wygrane or 0) < 4))
		if pokaz and not lekcja and not e.palecW.Visible then
			e.palecNr = 1
			for i, k in e.karty do if k.gl.Visible then e.palecNr = i break end end
		end
		e.palecW.Visible = pokaz
	end
	local ry = floor(m.rybki * (if G.p then R.mnoznikRybek(G.p) else 1) * (if H.deszczowa then D.WYDARZENIA.lista[1].rybki else 1))
	if ry ~= stare.lup then
		if ry > (stare.lup or 0) + 1 then e.lupS.Scale = 1.18; U.ruch(e.lupS, 0.18, { Scale = 1 }) end
		stare.lup = ry
		e.lup.Text = R.skrot(ry)
	end
	local sz = m.szalT > 0
	e.szalP.Text = if sz then tostring(math.ceil(m.szalT)) elseif m.szal >= 100 then "" else floor(m.szal) .. "%"
	e.szalU = if sz then m.szalT / 6 else m.szal / 100
	e.gotowySzal = m.szal >= 100
	if m.hp < (stare.hp or 1) - 0.01 then H.czerwien(0.22) end
	stare.hp = m.hp
	-- ostatni rząd to klatka: pasek mówi wprost, co teraz robić, i pokazuje jej życie
	local klatka
	for _, x in m.budynki do
		local q = e.opisPo and e.opisPo[x.id]
		if q and q.typ == "baza" and q.rzad == m.rzad then klatka = x.hp end
	end
	if klatka and not e.trybK and not e.prosto then
		H.boss("BREAK THE CAGE!", "i_klodka")
		e.trybK, e.gp.w.BackgroundColor3 = true, K.pom
	end
	e.bossC = if e.trybK then klatka or 0 else boss
	e.stopC = m.stop
end
-- wygrana: pasek dochodzi do końca, nawet gdy ostatnia migawka była chwilę wcześniej
function H.pelny() e.pC, e.pV = 1, 0.97; if e.trybB then e.bossC = 0 end end
-- przy bossie ten sam pasek pokazuje jego życie: czerwony, z jego twarzą i imieniem
function H.boss(nazwa: string?, typ: string?)
	e.trybB, e.trybK = nazwa ~= nil, false
	e.gorny.Visible = not e.prosto or nazwa ~= nil
	e.gp.w.BackgroundColor3 = if nazwa then K.czer else K.ziel
	e.gp.b.Visible = nazwa ~= nil
	e.gpU.Text = ""
	-- boss stoi pośrodku i jest wysoki: słabość schodzi mu z twarzy na lewo
	e.slabX = if nazwa and typ ~= "i_klodka" then -168 else 0
	e.slab.Position = UDim2.new(0.5, e.slabX, 0, e.yPod or 48)
	if nazwa then
		U.zmienIkone(e.gpI, if U.jestIkona(typ or "krol") then typ or "krol" else "i_czaszka")
		e.gpT.Text = nazwa
		e.bossV, e.bossC = 1, 1
		e.gpS.Scale = 1.25
		U.ruch(e.gpS, 0.35, { Scale = 1 }, Enum.EasingStyle.Back)
	end
end
function H.nowaBitwa(opis)
	local o = D.opis(opis.etap)
	local pietro = D.pietro(opis.etap)
	e.opisPo = {}
	for _, q in opis.budynki or {} do e.opisPo[q.id] = q end
	e.gpT.Text = if pietro then "FLOOR " .. pietro else "BASE " .. opis.etap .. " · " .. string.upper(o.nazwa)
	U.zmienIkone(e.gpI, if pietro then "i_ksiezyc" else "i_mapa")
	e.naMega = opis.mega or D.MEGA.ile
	e.pC, e.pV = 0, 0
	stare.lup, stare.hp = 0, 1
	H.deszczowa = H.wyd ~= nil and H.wyd.id == "deszcz"
	e.serN, e.serTecza, e.serGasnie = 0, false, false
	e.seria.Visible = false
	e.slabK = nil
	e.slab.Visible = false
	table.clear(banery)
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
			e.ofer.b.Visible = of ~= nil and p.rekord >= 1
			if of and e.oferId ~= of[1] then
				e.oferId = of[1]
				U.zmienIkone(e.ofer.ikona, of[2])
				e.oferT.Text = of[3]
				local zloty = of[3] == "CAT OF THE DAY"
				e.ofer.ikona.ImageColor3 = if zloty then hex("#FFE27A") else Color3.new(1, 1, 1)
				e.ofer.kolor(if zloty then K.pom else K.czer)
			end
			e.zapros.b.Visible = p.rekord >= 1
			local zn = min(D.ZNAJOMI.maks, p.przyj or 0)
			e.zapros.pod.Text = if zn > 0 then "+" .. zn * 10 .. "% FISH ON" else "+10% FISH"
			e.zapros.kolor(if zn > 0 then K.ziel else K.nieb)
			local lu = p.szczescieDo - workspace:GetServerTimeNow()
			local sr = (workspace:GetAttribute("SzczescieSerwera") or 0) - workspace:GetServerTimeNow()
			local l = max(lu, sr)
			e.szcz.Visible = l > 0
			if l > 0 then e.szczT.Text = (if lu > 0 and sr > 0 then "x4 " else "x2 ") .. R.czas(l) end
		end
	elseif walka.Visible then
		if e.trybB then
			local c = e.bossC or 1
			e.bossV = (e.bossV or 1) + (c - (e.bossV or 1)) * (1 - exp(-3 * dt))
			e.gp.ustaw(c)
			e.gp.ustaw(e.bossV, e.gp.b)
			e.gpU.Text = max(if c > 0 then 1 else 0, floor(c * 100 + 0.5)) .. "%"
		elseif e.pC then
			e.pV = (e.pV or 0) + (e.pC - (e.pV or 0)) * (1 - exp(-8 * dt))
			e.gp.ustaw(max(0.02, e.pV))
			e.gpU.Text = floor(e.pV * 100 + 0.5) .. "%"
		end
		if e.enC then
			e.enV = (e.enV or 0) + (e.enC - (e.enV or 0)) * (1 - exp(-12 * dt))
			e.en.ustaw(e.enV)
			local ma = e.enV * D.ENERGIA.max
			for i, k in e.karty or {} do
				if k.ciem.Visible then k.ciem.Size = UDim2.new(1, -8, clamp(1 - ma / k.koszt, 0.02, 1), -6) end
				if k.gl.Visible then
					local q = 0.5 + 0.5 * sin(teraz * 7 + i)
					k.gl.BackgroundTransparency = 0.1 + 0.45 * q
					if k.swieci then k.x2.Rotation = -12 + sin(teraz * 9) * 7 end
				end
			end
		end
		if e.seria.Visible then
			e.serT = max(0, (e.serT or 0) - dt)
			e.seriaP.Size = UDim2.fromScale(clamp(e.serT / D.SERIA.czas, 0.001, 1), 1)
			if e.serTecza then local c = Color3.fromHSV(teraz * 0.9 % 1, 0.55, 1); e.seriaL.TextColor3, e.seriaN.TextColor3, e.seriaP.BackgroundColor3 = c, c, c end
		end
		if e.palecW and e.palecW.Visible and e.karty[e.palecNr] then e.palecW.Position = UDim2.new(0.5, e.karty[e.palecNr].x0 + 18, 1, -72 + abs(sin(teraz * 6)) * 14) end
		if e.szalU then
			e.szalV = (e.szalV or 0) + (e.szalU - (e.szalV or 0)) * (1 - exp(-10 * dt))
			e.szalK.Size = UDim2.fromScale(1, clamp(e.szalV, 0, 1))
		end
		if e.gotowySzal then e.szal.s.Scale = 1 + abs(sin(teraz * 7)) * 0.1 end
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
	e.palecCel = if co == "start" then e.start.b elseif co == "pudla" then e.pudla.b.b elseif co == "ulep" then e.ulep.b.b elseif co == "zycia" then e.przyc.zycia.b.b else nil
	e.palec.Visible = e.palecCel ~= nil
	e.palec.Rotation = -30
end
function H.buduj()
	korzen = U.ekran("ArmiaHud", 2)
	e.korzen = korzen
	e.kom = n("Frame", { Size = UDim2.new(0, 780, 0, 50), Position = UDim2.new(0.5, 0, 0, 98), AnchorPoint = Vector2.new(0.5, 0), ZIndex = 6 }, korzen)
	budujDom()
	budujWalke()
	budujWynik()
	budujPelny()
	H.boss(nil)
	G.naZmiane(function(p, pelna)
		if not pelna then return end
		e.dochod.Text = if p.dochod <= 0 then "" elseif p.dochod < 1 then "+" .. max(1, floor(p.dochod * 60)) .. " /MIN" else "+" .. (if p.dochod < 10 then string.format("%.1f", p.dochod) else R.skrot(p.dochod)) .. " /SEC"
		e.moc.Text = R.skrot(p.moc)
		e.celT.Text = cel(p)
		misje(p)
		if dom.Visible then H.wybierz(min(H.etap or 99, min(p.etap, D.OSTATNI))) end
	end)
end
H.zas = Zas
return H
