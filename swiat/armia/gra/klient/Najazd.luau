--!nonstrict
-- Kocia armia: najazd Króla. Ogromny odkurzacz spada przed domem, a cały serwer rzuca w niego swoimi kotami.
-- Król, kamera i lecące koty są tylko u klienta (każdy widzi go przed własnym domem). Życie, punkty i nagrody liczy serwer.
local Players = game:GetService("Players")
local ja = Players.LocalPlayer
local W = game:GetService("ReplicatedStorage"):WaitForChild("Armia")
local D, R = require(W:WaitForChild("Dane")), require(W:WaitForChild("Rachunki"))
local E = require(script.Parent.Efekty)
local K = require(script.Parent.Kamera)
local Dz = require(script.Parent.Dzwiek)
local U = require(script.Parent.Ui)
local G = require(script.Parent.Gracz)
local Hud = require(script.Parent.Hud)
local Armia = require(script.Parent.Armia)
local Baza = require(script.Parent.Baza)
local Dom = require(script.Parent.Dom)
local Sz = require(script.Parent.Szkielet)
local N = { trwa = false }
local V3, CF, ANG = Vector3.new, CFrame.new, CFrame.Angles
local sin, abs, pi, rnd, max, min, floor, exp, clamp = math.sin, math.abs, math.pi, math.random, math.max, math.min, math.floor, math.exp, math.clamp
local hex, n = U.hex, U.n
local TLO = hex("#3A2147")
local ZK, SK = 78, 1.45 -- gdzie stoi Król (z) i w jakiej jest skali: dalej wszedłby w wannę, szerzej w tablicę
local ZG = 25 -- gdzie stoi kot gracza
local KOT, OBCY = 1.7, 1.3 -- lecące koty są większe, bo ogląda się je z daleka; cudze trochę mniejsze, żeby nie zasłaniały Króla
N.kot = function(): any return nil end -- podstawia Start: kot gracza
N.wyjscie = function() end -- powrót do domu
N.otworz = function(nr: number, ile: number) end -- pudło prosto z ekranu nagrody

------------------------------------------------------------------ ekran
local e: any = {}
local q: any -- trwający najazd widziany przez gracza
local rzuc, zamknij
local MEDALE = { hex("#FFD53D"), hex("#D7DDE8"), hex("#F0A35E") }
function N.buduj()
	local r0, g0 = U.ekran("ArmiaNajazdPole", 4, true)
	e.pole = n("TextButton", { Size = UDim2.fromScale(1, 1), Text = "", AutoButtonColor = false, Selectable = false, BackgroundTransparency = 1 }, r0)
	local r, g = U.ekran("ArmiaNajazd", 5)
	e.g0, e.g, e.r = g0, g, r
	g0.Enabled, g.Enabled = false, false
	-- pasek życia
	local p = U.pudlo(r, { size = UDim2.fromOffset(560, 40), pos = UDim2.new(0.5, 0, 0, -12), kotw = Vector2.new(0.5, 0), kolor = TLO, rog = 20, obrys = 5 })
	local w = n("Frame", { Size = UDim2.new(1, -10, 1, -10), Position = UDim2.fromOffset(5, 5) }, p)
	e.bialy = n("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = hex("#FFF3DC") }, w)
	U.rog(e.bialy, 15)
	e.hp = n("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = U.K.czer, ZIndex = 2 }, w)
	U.rog(e.hp, 15)
	U.przejscie(e.hp, Color3.new(1, 1, 1), hex("#C98AA0"))
	e.hpT = U.tekst(p, "THE VACUUM KING", 24, { z = 5 })
	U.ikona(p, "krol", { size = UDim2.fromOffset(78, 78), pos = UDim2.new(0, -26, 0.5, 0), kotw = Vector2.new(0.5, 0.5), z = 6 })
	local cz = U.pudlo(r, { size = UDim2.fromOffset(92, 40), pos = UDim2.new(0.5, 292, 0, -12), kolor = TLO, rog = 20 })
	e.czas = U.tekst(cz, "0:57", 24, {})
	e.pasF, e.czF = p, cz
	-- najlepsi rzucający
	e.top = {}
	for i = 1, 3 do
		local f = U.pudlo(r, { size = UDim2.fromOffset(206, 34), pos = UDim2.new(1, -14, 0, 24 + i * 40), kotw = Vector2.new(1, 0), kolor = TLO, rog = 14, obrys = 3 })
		local m = n("Frame", { Size = UDim2.fromOffset(26, 26), Position = UDim2.fromOffset(5, 4), BackgroundColor3 = MEDALE[i], ZIndex = 3 }, f)
		U.rog(m, 13)
		U.tekst(m, tostring(i), 18, { z = 4, kolor = U.K.obrys, obrys = 0 })
		local a = U.tekst(f, "", 18, { size = UDim2.new(1, -104, 1, 0), pos = UDim2.fromOffset(38, 0), z = 4, maks = true, x = Enum.TextXAlignment.Left })
		local b = U.tekst(f, "", 18, { size = UDim2.fromOffset(58, 34), pos = UDim2.new(1, -8, 0, 0), kotw = Vector2.new(1, 0), z = 4, maks = true, x = Enum.TextXAlignment.Right, kolor = U.K.zolty })
		f.Visible = false
		e.top[i] = { f = f, a = a, b = b }
	end
	e.dom = U.przycisk(r, { size = UDim2.fromOffset(96, 44), pos = UDim2.fromOffset(14, 10), kolor = U.K.szary, tekst = "HOME", roz = 21, rog = 14, warga = 5, fn = function() zamknij(true) end })
	-- wielki przycisk rzutu: sam obrazek, bo stuknąć można w dowolne miejsce ekranu
	e.rzut = n("Frame", { Size = UDim2.fromOffset(156, 156), Position = UDim2.new(1, -22, 1, -22), AnchorPoint = Vector2.new(1, 1), BackgroundColor3 = U.K.pom, ZIndex = 3 }, r)
	U.rog(e.rzut, 78)
	U.obrys(e.rzut, 7)
	U.przejscie(e.rzut, Color3.new(1, 1, 1), hex("#D9B0A0"))
	e.rzutS = n("UIScale", {}, e.rzut)
	e.rzutI = U.ikona(e.rzut, "kot_box", { size = UDim2.fromOffset(128, 128), pos = UDim2.fromScale(0.5, 0.42), kotw = Vector2.new(0.5, 0.5), z = 5 })
	e.rzutT = U.tekst(e.rzut, "THROW!", 34, { size = UDim2.new(1, 10, 0, 44), pos = UDim2.new(0.5, 0, 1, -26), kotw = Vector2.new(0.5, 0.5), z = 7, maks = true })
	e.x2 = U.tekst(e.rzut, "x2", 54, { size = UDim2.fromOffset(90, 60), pos = UDim2.fromOffset(0, 0), kotw = Vector2.new(0.3, 0.3), z = 8, kolor = hex("#FFE46B") })
	e.x2.Rotation = -14
	e.lapa = U.ikona(e.rzut, "i_lapa", { size = UDim2.fromOffset(84, 84), pos = UDim2.fromScale(0.5, 0), kotw = Vector2.new(0.5, 1), z = 9 })
	e.lapa.Rotation = 180
	-- ile sam nabił
	local m = U.pudlo(r, { size = UDim2.fromOffset(190, 48), pos = UDim2.new(0, 14, 1, -14), kotw = Vector2.new(0, 1), kolor = TLO, rog = 24, obrys = 4 })
	U.ikona(m, "i_miecz", { size = UDim2.fromOffset(54, 54), pos = UDim2.new(0, -6, 0.5, 0), kotw = Vector2.new(0, 0.5), z = 4 })
	e.moje = U.tekst(m, "0", 30, { size = UDim2.new(1, -56, 1, 0), pos = UDim2.fromOffset(48, 0), z = 4, x = Enum.TextXAlignment.Left, kolor = U.K.zolty })
	e.mojeS = n("UIScale", {}, e.moje)
	e.mojeF = m
	e.podp = U.tekst(r, "TAP ANYWHERE TO THROW YOUR CATS!", 34, { size = UDim2.fromOffset(620, 44), pos = UDim2.fromScale(0.5, 0.72), kotw = Vector2.new(0.5, 0.5), z = 4 })
	e.podpS = n("UIScale", {}, e.podp)
	-- sterowanie: cały ekran, spacja, spust albo A
	local kont = Instance.new("InputContext")
	kont.Name, kont.Enabled = "ArmiaNajazd", false
	local a = Instance.new("InputAction")
	a.Name, a.Type = "Rzut", Enum.InputActionType.Bool
	for _, k in { e.pole, Enum.KeyCode.Space, Enum.KeyCode.F, Enum.KeyCode.ButtonR2, Enum.KeyCode.ButtonA } :: { any } do
		local b = Instance.new("InputBinding")
		if typeof(k) == "Instance" then b.UIButton = k else b.KeyCode = k end
		b.Parent = a
	end
	a.Parent = kont
	a.Pressed:Connect(function() if q then q.trzyma = 0.3; rzuc() end end)
	a.Released:Connect(function() if q then q.trzyma = nil end end)
	kont.Parent = ja
	e.kont = kont
end

------------------------------------------------------------------ koty w powietrzu
local folder = Instance.new("Folder")
folder.Name = "ArmiaNajazd"
folder.Parent = workspace
-- punkt na Królu, w który trafi kot: swój najczęściej w głowę, bo jest z przodu, cudze w bok, od którego lecą
local function punkt(bok: number, moj: boolean): Vector3
	local x = q.x
	if x.usta and rnd() < (if moj then 0.6 else 0.2) then return x.usta + V3((rnd() - 0.5) * 11, rnd() * 7, 2) * SK end
	local y = 5 + rnd() * 26
	return x.poz + V3((if bok > 0 then 1 else -1) * (4 + rnd() * 6), y, if y < 14 then -12 else -8) * SK
end
local function lec(id: string, war: number, od: Vector3, moj: boolean, pkt: number)
	if #q.loty >= (if moj then 30 else floor(12 * E.jakosc)) then
		if not moj then q.x.trz = min(1.2, q.x.trz + 0.2) end
		return
	end
	local ssie = q.faza == "ssie"
	table.insert(q.loty, { u = Armia.sam(id, war, if moj then KOT else OBCY, folder), t = 0, czas = (if ssie then 0.42 else 0.5) + rnd() * 0.12, od = od, cel = punkt(if moj then rnd() - 0.5 else od.X - G.x0, moj), ssie = ssie, luk = 8 + rnd() * 9, os = V3(rnd() - 0.5, rnd() - 0.5, (rnd() - 0.5) * 0.4).Unit, ob = 9 + rnd() * 8, moj = moj, id = id, war = war, pkt = pkt })
end
local function trafil(l, cf: CFrame)
	local x = q.x
	local z = cf.Position
	x.trz = min(1.7, x.trz + (if l.moj then 0.55 else 0.25))
	if l.ssie and not q.koniec then
		-- prosto do paszczy: zaraz się nim zakrztusi
		Armia.samKoniec(l.u)
		if #q.polkniete < 10 then table.insert(q.polkniete, { l.id, l.war }) end
		E.pyl("pop", z, { skala = 1.8 })
		if l.moj then Dz.graj("polyka", { tempo = 0.9 + rnd() * 0.4, co = 0.08 }) end
	else
		E.pyl("trafienie", z, { skala = if l.moj then 2.2 else 1.3 })
		if l.moj then E.pyl("gwiazdki", z, { skala = 1.6 }) end
		E.odlamek(l.u.cz, cf, { v = V3((rnd() - 0.5) * 50, 24 + rnd() * 18, -18 - rnd() * 26), czas = 0.85 + rnd() * 0.2, ziemia = 1.4, koniec = function() Armia.samKoniec(l.u) end })
		Dz.graj("lup", { tempo = 0.8 + rnd() * 0.5, glosnosc = if l.moj then 0.8 else 0.35, co = 0.05 })
	end
	if l.moj then
		local mocno = q.faza == "kaszel"
		E.napis(z + V3((rnd() - 0.5) * 6, 3, -4), tostring(floor(l.pkt * 10 + 0.5)) .. (if mocno then "!!" else ""), { kolor = if mocno then hex("#FFC23D") elseif l.war == 3 then hex("#FF9AD0") elseif l.war == 2 then hex("#FFE46B") else Color3.new(1, 1, 1), wielkosc = (if mocno then 66 else 46) + (l.war - 1) * 6, czas = 0.75, wznos = 7 })
		K.wstrzasnij(if mocno then 0.7 else 0.32, 0.1)
		q.moje += l.pkt
		e.moje.Text = R.skrot(floor(q.moje * 10 + 0.5))
		e.mojeS.Scale = 1.25
		U.ruch(e.mojeS, 0.2, { Scale = 1 })
	end
end
-- kot z talii na wielkim przycisku: ten poleci następny
local function nastepny()
	local t = G.p.talia
	local id, _, war = R.rozbij(t[q.nr % #t + 1])
	U.zmienIkone(e.rzutI, "kot_" .. id)
	e.rzutI.ImageColor3 = if war == 2 then hex("#FFE27A") else Color3.new(1, 1, 1)
end
rzuc = function()
	if not q or q.koniec or q.faza == "spada" or not q.h.poz then return end
	local t = os.clock()
	if t - q.ost < 0.13 or #G.p.talia == 0 then return end
	q.ost, q.ile = t, q.ile + 1
	q.nr = q.nr % #G.p.talia + 1
	local id, _, war = R.rozbij(G.p.talia[q.nr])
	G.akcja("rzut")
	lec(id, war, q.h.poz + V3((rnd() - 0.5) * 3, 3.5, 2), true, R.punktyRzutu(id, war, q.faza))
	q.h.kot:gora("atak", 2.6)
	Dz.graj("wyslij", { tempo = 0.9 + rnd() * 0.4 })
	e.rzutS.Scale = 0.86
	U.ruch(e.rzutS, 0.2, { Scale = 1 }, Enum.EasingStyle.Back)
	nastepny()
end

------------------------------------------------------------------ wejście i wyjście
function N.wejdz()
	if q or N.trwa then return end
	local h = N.kot()
	local c = ja.Character
	local hrp = c and c:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not h or not h.poz or not hrp or #G.p.talia == 0 then return end
	N.trwa = true
	U.zamknij(true)
	Hud.ustaw("nic")
	Hud.palec(nil)
	local x0 = G.x0
	hrp.Anchored = true
	hrp.CFrame = CF(x0, 2.05, ZG) * ANG(0, pi, 0)
	h.klip, h.obrot = nil, ANG(0, pi, 0)
	Dom.widac(G.tor, false) -- koty z talii będą latać, więc nie mogą leżeć na poduszkach
	Dom.brama(G.tor, false)
	local b = Baza.nowa(x0, { { id = 1, typ = "krol", p = -ZK, b = 0, max = 1, rzad = 1, skala = SK } }, folder, true, 1)
	b.krol.cf0 = CF(x0, 0, ZK)
	b.bohater = V3(x0, 3, ZG)
	q = { h = h, hrp = hrp, b = b, x = b.krol, x0 = x0, t = 0, loty = {}, polkniete = {}, nr = 0, ile = 0, ost = 0, moje = 0, faza = "spada", wys = 150, vy = 0, ladowal = false, kt = 0 }
	e.moje.Text = "0"
	e.bialy.Size, e.hp.Size = UDim2.fromScale(1, 1), UDim2.fromScale(1, 1)
	q.bialyV = 1
	for _, f in e.top do f.f.Visible = false end
	e.pasF.Visible, e.czF.Visible = true, true
	e.rzut.Visible, e.mojeF.Visible, e.podp.Visible, e.dom.b.Visible = true, true, true, true
	e.g0.Enabled, e.g.Enabled, e.kont.Enabled = true, true, true
	nastepny()
	Dz.muzyka("boss")
	local w = q -- kadr działa jeszcze chwilę po wyjściu, dopóki następna scena nie ustawi swojego
	K.ustaw("scena", function(dt)
		w.kt += dt
		local u = w.kt
		-- najpierw wzrok w niebo, skąd leci Król, potem spokojny kadr z lekkim kołysaniem
		if w.taniec then
			-- po wygranej kamera staje przed kotami, a one tańczą nad oknem z nagrodą
			w.taniec += dt
			local a, bl = sin(w.taniec * 0.45) * 0.42, 1 - exp(-w.taniec * 3)
			local od, s = 29 - 12 * bl, V3(x0, 0, ZG)
			return CFrame.lookAt(s + V3(sin(a) * od, 6.4, math.cos(a) * od), s + V3(0, 2 - 3.6 * bl, 0)), 62
		end
		local wys = w.wysP or 1
		return CFrame.lookAt(V3(x0 + sin(u * 0.37) * 3, 14, -5), V3(x0 + sin(u * 0.5) * 1.5, 17 + wys * 28, ZK)), 62
	end)
end
-- domowo = wrócić do domu (bez tego zostaje pusty kadr dla sceny otwierania)
zamknij = function(domowo: boolean?)
	if not q then return end
	local s = q
	q = nil
	N.trwa = false
	e.g0.Enabled, e.g.Enabled, e.kont.Enabled = false, false, false
	if e.nagroda then e.nagroda:Destroy(); e.nagroda = nil end
	for _, l in s.loty do Armia.samKoniec(l.u) end
	for _, l in s.tancerze or {} do Armia.samKoniec(l.u) end
	s.b:zniszcz()
	s.h.obrot, s.h.klip = nil, nil
	if s.hrp.Parent then s.hrp.CFrame, s.hrp.Anchored = CF(s.x0, 2.05, ZG), false end
	Dom.widac(G.tor, true)
	Dom.brama(G.tor, true)
	if domowo then N.wyjscie() end
end
N.zamknij = function() zamknij(false) end

------------------------------------------------------------------ nagroda
local function kafel(rodzic, ikona: string, txt: string, kolor: Color3, nr: number)
	local k = U.pudlo(rodzic, { size = UDim2.fromOffset(142, 116), kolor = kolor, rog = 18, obrys = 4, z = 8 })
	k.LayoutOrder = nr
	U.ikona(k, ikona, { size = UDim2.new(1, -20, 0.78, 0), pos = UDim2.new(0.5, 0, 0, -4), kotw = Vector2.new(0.5, 0), z = 9 })
	U.tekst(k, txt, 24, { size = UDim2.new(1, -14, 0, 28), pos = UDim2.new(0, 7, 1, -32), z = 10, maks = true })
	local s = n("UIScale", { Scale = 0 }, k)
	task.delay(0.25 + nr * 0.18, function() U.ruch(s, 0.24, { Scale = 1 }, Enum.EasingStyle.Back); Dz.graj("pop") end)
end
local function pokazNagrode(w)
	e.pasF.Visible, e.czF.Visible = false, false
	e.rzut.Visible, e.mojeF.Visible, e.podp.Visible, e.dom.b.Visible = false, false, false, false
	local f = U.pudlo(e.r, { size = UDim2.fromOffset(640, 270), pos = UDim2.new(0.5, 0, 1, -10), kotw = Vector2.new(0.5, 1), kolor = U.K.papier, rog = 28, obrys = 6, z = 6 })
	e.nagroda = f
	local t = U.pudlo(f, { size = UDim2.fromOffset(500, 74), pos = UDim2.new(0.5, 0, 0, -44), kotw = Vector2.new(0.5, 0), kolor = if w.padl then U.K.ziel else U.K.fiol, rog = 24, obrys = 6, z = 8 })
	U.tekst(t, if w.padl then "KING DOWN!" else "HE GOT AWAY!", 44, { size = UDim2.new(1, -20, 1, 0), pos = UDim2.fromOffset(10, 0), maks = true, z = 9 })
	local l = n("Frame", { Size = UDim2.new(1, -30, 0, 120), Position = UDim2.fromOffset(15, 40), ZIndex = 7 }, f)
	n("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center, Padding = UDim.new(0, 12), SortOrder = Enum.SortOrder.LayoutOrder }, l)
	kafel(l, "i_miecz", R.skrot(floor((w.pkt or 0) * 10)) .. " DAMAGE", hex("#D9C6FF"), 1)
	if w.rybki then kafel(l, "ryba", "+" .. R.skrot(w.rybki), hex("#FFE6A8"), 2) end
	if w.pudlo then kafel(l, D.skrzynki[w.pudlo].id, "+" .. w.ile .. (if w.ile > 1 then " BOXES" else " BOX"), hex("#FFD0A0"), 3) end
	if w.ja then kafel(l, "korona", "BEST THROWER!", hex("#FFE46B"), 4) end
	if not w.rybki then U.tekst(l, "THROW MORE CATS NEXT TIME!", 24, { size = UDim2.fromOffset(330, 116), z = 8, kolor = U.K.zolty, zawijaj = true }).LayoutOrder = 5 end
	local d = n("Frame", { Size = UDim2.new(1, -30, 0, 72), Position = UDim2.new(0, 15, 1, -84), ZIndex = 7 }, f)
	n("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center, Padding = UDim.new(0, 14), SortOrder = Enum.SortOrder.LayoutOrder }, d)
	if w.pudlo then
		U.przycisk(d, { size = UDim2.fromOffset(250, 72), kolor = U.K.pom, tekst = if w.ile > 1 then "OPEN " .. w.ile .. "!" else "OPEN BOX!", roz = 34, z = 8, fn = function()
			zamknij(false)
			N.otworz(w.pudlo, w.ile)
		end }).b.LayoutOrder = 1
	end
	U.przycisk(d, { size = UDim2.fromOffset(170, 72), kolor = U.K.nieb, tekst = "HOME", roz = 28, z = 8, fn = function() zamknij(true) end }).b.LayoutOrder = 2
	local s = n("UIScale", { Scale = 0.3 }, f)
	U.ruch(s, 0.3, { Scale = 0.94 }, Enum.EasingStyle.Back)
	-- kto odszedł od telefonu, sam wraca do domu
	task.delay(20, function() if e.nagroda == f then zamknij(true) end end)
end

------------------------------------------------------------------ wieści z serwera
function N.wiesc(w)
	if w.typ == "rzuty" then
		if not q or q.koniec then return end
		for i, r in w.l do
			if r[1] ~= G.tor then
				task.delay(rnd() * 0.18, function()
					if not q or q.koniec then return end
					local dx = clamp((r[1] - G.tor) * 64, -62, 62)
					lec(r[2], r[3], V3(q.x0 + dx + (rnd() - 0.5) * 8, 5, 30), false, 0)
				end)
			end
		end
	elseif w.typ == "krolT" then
		if not q then return end
		for i, f in e.top do
			local x = w.l[i]
			f.f.Visible = x ~= nil and not q.koniec
			if x then
				local moj = x[1] == ja.DisplayName
				f.a.Text, f.b.Text = if moj then "YOU" else x[1], R.skrot(x[2] * 10)
				f.f.BackgroundColor3 = if moj then hex("#7A4BC4") else TLO
			end
		end
	elseif w.typ == "krolN" then
		if not q then
			-- rzucał, ale wyszedł przed końcem: nagroda i tak jego
			if w.rybki then Hud.komunikat((if w.padl then "THE KING IS DOWN! +" else "THE KING GOT AWAY. +") .. R.skrot(w.rybki) .. " FISH" .. (if w.pudlo then " AND A BOX!" else ""), hex("#FFE46B"), 6, "krol") end
			return
		end
		local s = q
		s.koniec, s.trzyma = true, nil
		for _, f in e.top do f.f.Visible = false end
		e.rzut.Visible, e.podp.Visible = false, false
		if w.padl then
			e.hp.Size = UDim2.fromScale(0, 1)
			s.b:padl(1, function() return s.h.poz end)
			Dz.muzyka(nil)
			task.delay(1.2, function()
				if q ~= s then return end
				Dz.graj("wygrana")
				Dz.graj("tlum")
			end)
			-- cała drużyna tańczy z graczem
			task.delay(2.7, function()
				if q ~= s then return end
				Hud.blysk(Color3.new(1, 1, 1), 0.3, 0.7)
				s.h.klip, s.taniec, s.tancerze = "wiwat", 0, {}
				e.pasF.Visible, e.czF.Visible, e.mojeF.Visible, e.dom.b.Visible = false, false, false, false
				for i, k in G.p.talia do
					local id, _, war = R.rozbij(k)
					table.insert(s.tancerze, { u = Armia.sam(id, war, nil, folder), x = ({ -5.5, 5.5, -10.5, 10.5, 0 })[i] or 0, z = ({ -1, -1, -3.5, -3.5, -6 })[i] or -8, f = rnd() * 40 })
				end
				for i = 0, 9 do task.delay(0.1 + i * 0.3, function() if q == s then E.pyl("gwiazdozbior", V3(s.x0 + (i % 4 - 1.5) * 8, 7 + i % 3 * 2.5, ZG - 6), { kolor = Color3.fromHSV(i * 0.13 % 1, 0.6, 1), ile = 0.7 }); Dz.graj("pop", { tempo = 0.8 + i * 0.08 }) end end) end
				if w.ja then Hud.duzy("BEST THROWER!", { roz = 84, kolor = hex("#FFE46B"), pod = "YOU GET A BONUS BOX", czas = 1.8, y = 0.13, od = 3.2 })
				elseif w.mvp then Hud.duzy("BEST THROWER: " .. string.upper(w.mvp), { roz = 54, kolor = hex("#FFE46B"), czas = 2, y = 0.12 }) end
			end)
			task.delay(3.9, function() if q == s then pokazNagrode(w) end end)
			task.delay(6.6, function() if q == s then Dz.muzyka("dom") end end)
		else
			-- uciekł: podskakuje i odlatuje w górę
			s.ucieka = 0
			Dz.graj("ryk", { tempo = 1.2 })
			Dz.graj("przegrana")
			Hud.duzy("HE GOT AWAY!", { roz = 84, kolor = hex("#C9B6FF"), pod = floor((w.zostalo or 0) * 100 + 0.5) .. "% LEFT. HE WILL BE BACK!", czas = 2, y = 0.3 })
			Dz.muzyka(nil)
			task.delay(2, function() if q == s then pokazNagrode(w); Dz.muzyka("dom") end end)
		end
	end
end

------------------------------------------------------------------ klatka
local function widok(dt: number, teraz: number, lista, cele)
	local s = q
	local x = s.x
	s.t += dt
	local w, trwa, zostalo = R.wydarzenie(workspace:GetServerTimeNow(), workspace:GetAttribute("Wydarzenia"))
	local jest = trwa and w.id == "krol"
	local tu = D.WYDARZENIA.trwa - zostalo
	-- lądowanie: spada pod koniec pierwszej fazy; kto wszedł później, zastaje go na miejscu
	if not s.ladowal then
		local f, ile = nil, 0
		if jest then f, ile = R.fazaKrola(tu) end
		if f == "spada" then
			local u = clamp(ile / 0.75, 0, 1)
			s.wys = 170 * u * u
			s.wysP = u
			if u < 1 and not s.gwizd then s.gwizd = true; Dz.graj("spada", { tempo = 0.8 }) end
		else
			s.ladowal = true
			s.wys = 0
			if s.gwizd or s.t > 0.5 then
				K.wstrzasnij(3.4, 0.6)
				K.kop(12)
				E.pyl("fala", x.poz + V3(0, 0.5, 0), { skala = 4 })
				for i = 0, 7 do E.pyl("kurz", x.poz + V3(sin(i * 0.785) * 20, 1, math.cos(i * 0.785) * 18), { skala = 3, ile = 2 }) end
				Dz.graj("runiecie", { tempo = 0.65 })
				task.delay(0.25, function() Dz.graj("ryk") end)
				Hud.blysk(Color3.new(1, 1, 1), 0.35, 0.6)
				task.delay(0.5, function() if q == s and not s.koniec then Hud.duzy("THROW YOUR CATS!", { roz = 92, kolor = hex("#FFE46B"), pod = "TAP AS FAST AS YOU CAN", czas = 1.5, y = 0.3, od = 3.2 }) end end)
			end
		end
	end
	s.wysP = if s.ladowal then (s.wysP or 0) * exp(-6 * dt) else s.wysP or 1
	if s.ucieka then
		s.ucieka += dt
		s.wys = if s.ucieka < 0.5 then abs(sin(s.ucieka * 6.28)) * 4 else (s.ucieka - 0.5) ^ 2 * 130
	end
	x.cf0 = CF(s.x0, s.wys, ZK)
	-- co robi Król: ten sam rytm u wszystkich graczy
	if s.ladowal and not s.koniec and jest then
		local f, ile = R.fazaKrola(tu)
		if f ~= s.faza then
			s.faza = f
			s.b:fazaKrola(f or "wraca", ile)
			local mocno = f == "kaszel"
			e.rzut.BackgroundColor3 = if mocno then hex("#FFC928") else U.K.pom
			if mocno then
				-- wypluwa wszystkie połknięte koty
				for i, k in s.polkniete do
					task.delay(i * 0.09, function()
						if q ~= s or not x.usta then return end
						local u = Armia.sam(k[1], k[2], OBCY, folder)
						Armia.samKrok(u, CF(x.usta), "spadanie", 4, {}, {})
						E.odlamek(u.cz, CF(x.usta), { v = V3((rnd() - 0.5) * 46, 20 + rnd() * 20, -34 - rnd() * 20), czas = 1.1, ziemia = 1.4, koniec = function() Armia.samKoniec(u) end })
						E.pyl("pop", x.usta, { skala = 1.6 })
						Dz.graj("plucie", { co = 0.07 })
					end)
				end
				table.clear(s.polkniete)
			end
		end
	end
	local mocno = s.faza == "kaszel" and not s.koniec
	e.x2.Visible = mocno
	if mocno then e.x2.TextSize = 54 + sin(teraz * 14) * 8 end
	-- trzymanie palca rzuca samo; kto nic nie robi, temu koty rzucają się powoli same
	if s.trzyma then
		s.trzyma -= dt
		if s.trzyma <= 0 then s.trzyma = 0.19; rzuc() end
	elseif s.ladowal and not s.koniec and teraz - s.ost > (if s.ile == 0 then 2.6 else 1.6) then rzuc() end
	-- lecące koty
	for i = #s.loty, 1, -1 do
		local l = s.loty[i]
		l.t += dt
		local u = min(1, l.t / l.czas)
		if l.ssie and x.usta then l.cel = x.usta end
		local p = l.od:Lerp(l.cel, u) + V3(0, sin(u * pi) * l.luk, 0)
		local cf = CF(p) * CFrame.fromAxisAngle(l.os, l.ob * l.t) * CF(0, -1.6 * l.u.s, 0)
		if u >= 1 then
			table.remove(s.loty, i)
			trafil(l, cf)
		else
			local k = Sz.klip("spadanie")
			Armia.samKrok(l.u, cf, "spadanie", floor(l.t * 30) % k.dl, lista, cele)
		end
	end
	if s.tancerze then
		local k = Sz.klip("wiwat")
		for _, l in s.tancerze do Armia.samKrok(l.u, CF(s.x0 + l.x, 0, ZG + l.z) * ANG(0, pi, 0), "wiwat", floor(teraz * 33 + l.f) % k.dl, lista, cele) end
	end
	-- Król
	local hp = workspace:GetAttribute("Krol") or 0
	if not s.koniec then x.hp = max(0.01, hp) end
	s.b:krok(dt, teraz, lista, cele)
	-- ekran
	local h = if s.koniec and e.hp.Size.X.Scale == 0 then 0 else hp
	e.hp.Size = UDim2.fromScale(max(0.001, h), 1)
	s.bialyV += (h - s.bialyV) * (1 - exp(-3 * dt))
	e.bialy.Size = UDim2.fromScale(max(0.001, s.bialyV), 1)
	e.hpT.Text = "THE VACUUM KING  " .. math.ceil(h * 100) .. "%"
	e.czas.Text = if jest then R.czas(zostalo) else "0:00"
	e.czas.TextColor3 = if zostalo < 11 then hex("#FF8FA0") else Color3.new(1, 1, 1)
	e.podp.Visible = not s.koniec and s.ladowal and s.ile < 8
	e.podpS.Scale = 1 + abs(sin(teraz * 5)) * 0.06
	e.lapa.Visible = e.podp.Visible
	e.lapa.Position = UDim2.new(0.5, 0, 0, 6 - abs(sin(teraz * 6)) * 16)
	-- serwer nie przysłał końca (na przykład gracz nie zdążył rzucić): po chwili wraca do domu
	if not jest and not s.koniec then
		s.pusto = (s.pusto or 0) + dt
		if s.pusto > 1.5 then zamknij(true) end
	elseif jest and hp <= 0 and not s.koniec then
		s.pusto = (s.pusto or 0) + dt
		if s.pusto > 2 then zamknij(true) end
	end
end
local tik, byl = 0, nil
-- wolny = gracz stoi w domu i nic innego nie ma na ekranie
function N.krok(dt: number, teraz: number, wolny: boolean, lista, cele)
	if q then widok(dt, teraz, lista, cele); return end
	tik -= dt
	if tik > 0 then return end
	tik = 0.2
	local w, trwa, ile = R.wydarzenie(workspace:GetServerTimeNow(), workspace:GetAttribute("Wydarzenia"))
	local start = workspace:GetAttribute("Wydarzenia")
	if start == nil or not (trwa and w.id == "krol") then return end
	local nr = start + floor((workspace:GetServerTimeNow() - start) / D.WYDARZENIA.co) -- numer tego najazdu
	-- najpierw napis z zapowiedzią, po chwili kamera; drugi raz sam już nie wchodzi, zostaje pasek do stuknięcia
	if byl ~= nr and wolny and (workspace:GetAttribute("Krol") or 0) > 0 and ile > 8 and ile < D.WYDARZENIA.trwa - 0.9 and G.p and G.p.rekord >= 1 then
		byl = nr
		N.wejdz()
	end
end
return N
