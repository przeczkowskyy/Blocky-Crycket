--!nonstrict
-- Kocia armia: serwer. Osiem torów, każdy gracz ma swój; walkę, pudła i nagrody liczy tylko serwer.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local PolicyService = game:GetService("PolicyService")
local RS = game:GetService("ReplicatedStorage")
local W = RS:WaitForChild("Armia")
local D, R, B, S = require(W:WaitForChild("Dane")), require(W:WaitForChild("Rachunki")), require(W:WaitForChild("Bitwa")), require(W:WaitForChild("Siec"))
local Zapis = require(script.Parent.Zapis)
local Sklep = require(script.Parent.Sklep)
local Pomiar = require(script.Parent.Pomiar)
local T = D.TOR
local floor, min, max, clamp = math.floor, math.min, math.max, math.clamp

local siec = RS:FindFirstChild("ArmiaSiec") or Instance.new("Folder")
siec.Name = "ArmiaSiec"
local Z = {}
for _, r in S.REMOTY do
	local x = siec:FindFirstChild(r[2]) or Instance.new(r[1])
	x.Name, x.Parent = r[2], siec
	Z[r[2]] = x
end
siec.Parent = RS

local G = {}
local gracze: { [Player]: any } = {}
local tory: { [number]: any } = {} -- tor → sesja gracza
local serwerSzczescie = 0
G.gracze = gracze

local function xToru(i) return (i - 4.5) * 64 end
local function dzis() return floor(os.time() / 86400) end
local function najPudlo(pr)
	local nr = 1
	for i = 1, #D.skrzynki do if R.odblokowana(pr, i) then nr = i end end
	return nr
end
G.najPudlo = najPudlo
local function dajPudlo(pr, nr, ile) local id = D.skrzynki[nr].id; pr.darmowe[id] = (pr.darmowe[id] or 0) + ile end
G.dajPudlo = dajPudlo
local function dajRybki(pr, n, skad: string?) n = floor(n); pr.rybki += n; pr.zdobyte += n; Pomiar.zrodlo(pr, skad or "Gameplay", n); return n end
G.dajRybki = dajRybki
-- wartość jednej wygranej na obecnym etapie: miara wszystkich nagród
local function wygrana(pr) return B.skala(min(D.OSTATNI, max(1, pr.rekord))).rybki * R.mnoznikRybek(pr) end
G.wygrana = wygrana
function G.szczescie(pr) return R.szczescie(pr, os.time(), if serwerSzczescie > os.time() then 2 else 1) end
function G.wlaczSzczescieSerwera(min_, kto)
	serwerSzczescie = max(serwerSzczescie, os.time()) + min_ * 60
	workspace:SetAttribute("SzczescieSerwera", serwerSzczescie)
	Z.Ogloszenie:FireAllClients({ typ = "serwer", kto = kto })
end
-- wydarzenie, które właśnie trwa (deszcz rybek, złota minuta); plan zna też klient z atrybutu „Wydarzenia”
local wydStart = os.time() + D.WYDARZENIA.pierwsze
local function wydarzenie(): any
	local w, trwa = R.wydarzenie(os.time(), wydStart)
	return if trwa then w else nil
end
local function planWydarzen(start) wydStart = start; workspace:SetAttribute("Wydarzenia", start) end

------------------------------------------------------------------ wysyłanie
local POLA = { "rybki", "etap", "rekord", "zycia", "ulep", "koty", "talia", "ksiega", "otwarte", "licznik", "przedmioty", "przedmiot", "pchniecia", "dzien", "prezenty", "darmowe", "karnety", "szczescieDo", "ustaw", "wstep", "wygrane", "kody", "zestaw", "krok", "swiat", "przyj", "misje", "oferta", "pary", "sen" }
local function wyslijStan(g, pelny)
	if pelny then
		local p = {}
		for _, k in POLA do p[k] = g.pr[k] end
		p.moc, p.dochod, p.dzis, p.sekDnia, p.tester, p.testKarnety = R.mocArmii(g.pr), R.dochod(g.pr), dzis(), g.sekDnia, g.tester, g.pr.testKarnety
		Z.Stan:FireClient(g.plr, p)
		g.pelny = false
	elseif not g.pelny then -- pełny stan już czeka na wysłanie: nie wolno skasować jego znacznika
		Z.Stan:FireClient(g.plr, { rybki = g.pr.rybki })
	end
	local ls = g.plr:FindFirstChild("leaderstats")
	if ls then
		ls.Base.Value = g.pr.rekord
		ls.Fish.Value = R.skrot(g.pr.rybki)
		ls.Lives.Value = g.pr.zycia
	end
end
local function wszystkim(g, ...) Z.Zdarzenia:FireAllClients(g.tor, ...) end
local function opisToru(g)
	return { tor = g.tor, uid = g.plr.UserId, nazwa = g.plr.DisplayName, etap = g.b.etap, faza = g.faza, budynki = S.opis(g.b), talia = g.b.talia, zycia = g.pr.zycia, vip = g.pr.karnety.vip == true, zloty = if g.faza == "trwa" and g.b.zloty then { p = g.b.zloty.p, b = g.b.zloty.b } else nil, mega = g.b.naMega }
end

------------------------------------------------------------------ znajomi na serwerze: premia do rybek dla obu stron
local function znajomi()
	local l = {}
	for _, g in gracze do if g.pr then table.insert(l, g) end end
	for i, g in l do
		for j = i + 1, #l do
			local q = l[j]
			if g.zna[q.uid] == nil then
				local ok, w = pcall(function() return g.plr:IsFriendsWithAsync(q.uid) end)
				if ok and w then g.zna[q.uid], q.zna[g.uid] = true, true end -- „nie” sprawdzamy znowu za minutę, bo mogą się poznać
			end
		end
	end
	for _, g in l do
		local n = 0
		for _, q in l do if q ~= g and g.zna[q.uid] then n += 1 end end
		if g.pr.przyj ~= n then g.pr.przyj = n; g.pelny = true end
	end
end

------------------------------------------------------------------ bitwa
-- sen = gotowe opcje bitwy na piętrze snu (R.pietroSnu)
local function nowaBitwa(g, etap, sen: any)
	local t = {}
	for i, k in g.pr.talia do
		local id, gw, war = R.rozbij(k)
		t[i] = { id = id, gw = gw, war = war }
	end
	local o = sen or { etap = etap, sila = R.sila(g.pr), limit = R.limit(g.pr), regen = R.regen(g.pr) }
	o.talia = t
	g.b = B.nowa(o)
	local h = g.b:bohater(g.uid)
	h.max, h.dmg, h.rzecz = R.bohaterHp(g.pr), R.bohaterDmg(g.pr) * (sen and sen.mnoz.pazury or 1), g.pr.przedmiot
	h.hp = h.max
	g.cd, g.ostCios, g.wDeszczu = 0.5, 0, false
end
local function postaw(g, p, naTorze)
	local c = g.plr.Character
	if not c then return end
	local x = xToru(g.tor)
	c:PivotTo(if naTorze then CFrame.new(x, 3, -p) else CFrame.lookAt(Vector3.new(x, 3, 30), Vector3.new(x, 3, 0)))
	local h = c:FindFirstChild("HumanoidRootPart")
	if h then h.AssemblyLinearVelocity = Vector3.zero end
end
local function predkosc(g, w)
	local c = g.plr.Character
	local h = c and c:FindFirstChildOfClass("Humanoid")
	if h then h.WalkSpeed = w or R.bohaterPred(g.pr); h.JumpHeight = if w == 0 or g.faza == "trwa" then 0 else 9 end
end
G.predkosc = predkosc

-- co widzą inni przy kocie gracza: przedmiot w łapie i korona VIP
local function wyglad(g)
	local c = g.plr.Character
	if not c then return end
	c:SetAttribute("Rzecz", g.pr.przedmiot)
	c:SetAttribute("Vip", g.pr.karnety.vip == true)
end
G.wyglad = wyglad

-- postęp misji; „naj” = liczy się najlepszy wynik, nie suma
local function misja(g, id, n, naj)
	for _, m in g.pr.misje.l do
		if m.id == id and n > 0 then m.ile = min(m.cel, if naj then max(m.ile, n) else m.ile + n) end
	end
end
-- co zrobiły koty w tej walce: każdy raz, z tym, w czym był najlepszy
local function raport(b)
	local l = {}
	for id, s in b.st do
		local razem = s.dmg + s.leczy + s.boost
		if razem > 0 then
			local co = if s.leczy > s.dmg and s.leczy >= s.boost then "leczy" elseif s.boost > s.dmg then "boost" else "dmg"
			table.insert(l, { id = id, co = co, ile = floor(razem), mega = s.mega })
		end
	end
	table.sort(l, function(a, q) return a.ile > q.ile end)
	while #l > 5 do table.remove(l) end
	return l
end
-- rada po przegranej: klasa, której najbardziej brakowało, a gracz ma takiego kota
local function rada(b, pr): string?
	local ma, wTalii, uzyte = {}, {}, {}
	for k in pr.koty do local id = R.rozbij(k); if D.koty[id] then ma[D.koty[id].klasa] = true end end
	for _, q in b.talia do wTalii[D.koty[q.id].klasa] = true end
	for id, s in b.st do local kl = D.koty[id].klasa; uzyte[kl] = (uzyte[kl] or 0) + s.ile end
	local l = {}
	for _, x in b.budynki do
		if x.hp > 0 and x.rzad == b.rzad then
			if x.tarcza and x.tarcza > 0 then table.insert(l, 1, "bomba") end
			if x.slaby then table.insert(l, x.slaby) end
		end
	end
	if b.polegle >= 8 then table.insert(l, 1, "leczy"); table.insert(l, 2, "tank") end
	if #b.wrogowie >= 6 then table.insert(l, 1, "walka") end
	table.insert(l, "wzmacnia")
	for _, kl in l do if ma[kl] and (not wTalii[kl] or (uzyte[kl] or 0) < 3) then return kl end end
	return nil
end
-- wspólny koniec każdej walki: misje, rybki i nowe pary
local function rozlicz(g, wyg, skad): number
	local b, pr = g.b, g.pr
	misja(g, "wygraj", if wyg then 1 else 0)
	misja(g, "wieze", b.zbite)
	misja(g, "wyslij", b.wyslane)
	misja(g, "szal", b.szalow)
	misja(g, "graty", b.rozbite)
	misja(g, "seria", b.seriaMaks, true)
	misja(g, "mega", b.mega)
	misja(g, "perfekt", b.perfekty)
	return dajRybki(pr, b.rybki * R.mnoznikRybek(pr) * (if wyg then 1 else 0.7) * (if g.wDeszczu then D.WYDARZENIA.lista[1].rybki else 1), skad)
end
-- pary, które spotkały się pierwszy raz: zostają w księdze i płacą
local function nowePary(g, w)
	local nowe = {}
	for i in g.b.pary do
		local kl = tostring(i)
		if not g.pr.pary[kl] then g.pr.pary[kl] = true; table.insert(nowe, i) end
	end
	if #nowe > 0 then w.pary, w.paryRybki = nowe, dajRybki(g.pr, max(20, wygrana(g.pr) * D.NOWA_PARA) * #nowe, "Duo") end
end
local function poWalce(g, wyg, w)
	g.pelny = true
	predkosc(g)
	wyglad(g)
	Z.Zdarzenia:FireClient(g.plr, g.tor, { { w.co, w } })
	for _, q in gracze do if q ~= g then Z.Zdarzenia:FireClient(q.plr, g.tor, { { "koniecToru", wyg } }) end end
end

------------------------------------------------------------------ sen bez końca: krótkie piętra, po każdym jedna moc do wyboru, armia idzie dalej
-- g.run = { wariant, pietro, od, moce = { [nr] = ile }, wybor = { nr, nr, nr }?, koty?, szal, pokonane, rybki, pudla, x, rekord }
local function listaMocy(run)
	local l = {}
	for i = 1, #D.MOCE do if run.moce[i] then table.insert(l, { i, run.moce[i] }) end end
	return l
end
local function etapSnu(run): number return run.wariant * 1000 + run.pietro end
local function wyborMocy(g, lepsze: boolean)
	local run = g.run
	run.wybor = R.losujMoce(g.pr.talia, run.moce, lepsze, math.random)
	g.faza = "wybor"
	return { wybor = run.wybor, moce = listaMocy(run), etap = etapSnu(run), naj = g.pr.sen.naj, x = run.x, armia = run.koty and #run.koty or nil }
end
local function pietroBitwa(g)
	local run = g.run
	nowaBitwa(g, etapSnu(run), R.pietroSnu(g.pr, run, B.skala(min(D.OSTATNI, max(1, g.pr.rekord))).rybki))
	g.faza, g.stoi = "trwa", false
	postaw(g, g.b.start - 2, true)
	predkosc(g)
	if run.koty then g.b:wracaja(run.koty) end
	g.b:oddzial(if run.koty then max(3, floor(g.b.limit / 4)) else nil)
	Z.Zdarzenia:FireAllClients(g.tor, { { "start", opisToru(g) } })
end
-- sen się kończy: przegrana, powrót do domu albo wyjście z gry
local function koniecSnu(g)
	local run = g.run
	if not run then return end
	g.run = nil
	if run.pokonane > 0 then
		task.spawn(Zapis.rankingSnu, g.uid, run.pietro - 1)
		Pomiar.sen(g.plr, run.pietro - 1, run.pokonane, run.od)
	end
end
local function koniecPietra(g)
	local b, pr, run = g.b, g.pr, g.run
	local wyg = b.koniec == "wygrana"
	g.faza = "koniec"
	local n = rozlicz(g, wyg, "Dream")
	run.rybki += n
	if wyg then
		local boss, pudla = b.opis.boss ~= nil, 0
		if run.pokonane == 0 then pr.sen.dzien = dzis() end -- potrójne rybki za pierwszy sen dnia schodzą dopiero po pierwszym piętrze
		if boss then pudla += 1 end
		local rekord = run.pietro > pr.sen.naj
		if rekord then
			pr.sen.naj = run.pietro
			run.rekord = true
			if run.pietro % D.SEN.rekordCo == 0 then pudla += D.SEN.rekordPudla end
		end
		if pudla > 0 then dajPudlo(pr, najPudlo(pr), pudla); run.pudla += pudla end
		run.koty, run.szal = b:ocalale(), b.szal
		run.pokonane += 1
		run.pietro += 1
		local w: any = wyborMocy(g, boss)
		w.co, w.pietro, w.pokonane, w.rybki, w.pudla, w.boss, w.rekord, w.seria = "pietro", run.pietro - 1, run.pokonane, n, pudla, boss, rekord, b.seriaMaks
		w.byl, w.suma, w.sumaP, w.pudlo = run.rekord == true, run.rybki, run.pudla, if run.pudla > 0 then najPudlo(pr) else nil -- na podsumowanie, gdy gracz obudzi się sam
		nowePary(g, w)
		poWalce(g, true, w)
	else
		local w: any = { co = "wynik", wygrana = false, sen = true, etap = b.etap, pietro = run.pietro, pokonane = run.pokonane, naj = pr.sen.naj, rekord = run.rekord == true, rybki = run.rybki, pudla = run.pudla, pudlo = if run.pudla > 0 then najPudlo(pr) else nil, moce = listaMocy(run), postep = b:postep(), druzyna = raport(b), rada = rada(b, pr) }
		pr.sen.ile += 1
		nowePary(g, w)
		koniecSnu(g)
		poWalce(g, false, w)
	end
end
local function koniecBitwy(g)
	if g.run then koniecPietra(g); return end
	local b, pr = g.b, g.pr
	local wyg = b.koniec == "wygrana"
	g.faza = "koniec"
	local w = { co = "wynik", wygrana = wyg, etap = b.etap, deszcz = g.wDeszczu, rybki = rozlicz(g, wyg), postep = b:postep(), czas = b.t, wyslane = b.wyslane, boss = b.opis.boss, seria = b.seriaMaks, premia = if wyg then B.premiaSerii(b.seriaMaks) else 0, druzyna = raport(b), rada = if wyg then nil else rada(b, pr) }
	if wyg then
		pr.wygrane += 1
		local pierwszy = pr.rekord < b.etap
		local przed = najPudlo(pr)
		if b.etap == pr.etap then pr.etap = min(pr.etap + 1, D.OSTATNI + 1) end
		if pierwszy then
			pr.rekord = b.etap
			if pr.zycia == 0 then Pomiar.baza(g.plr, b.etap) end
			local nr = najPudlo(pr)
			local ile = if b.opis.boss then 3 else 1
			dajPudlo(pr, nr, ile)
			w.pudlo, w.pudla, w.rekord = nr, ile, true
			if nr > przed then w.odblok = nr end
			task.spawn(Zapis.ranking, g.uid, pr.rekord + pr.zycia * 1000)
		end
		-- półka: darmowe kubki przy jej otwarciu, za każdego bossa i co piątą wygraną
		if pr.rekord >= D.POLKA.baza then
			pr.bezPolki = (pr.bezPolki or 0) + 1
			local ile = 0
			if pierwszy and b.etap == D.POLKA.baza then ile, w.polkaNowa = 2, true elseif pierwszy and b.opis.boss then ile = 3 elseif pr.bezPolki >= D.POLKA.coWygranych then ile = 1 end
			if ile > 0 then
				pr.bezPolki = 0
				pr.pchniecia = (pr.pchniecia or 0) + ile
				w.pchniecia = ile
			end
		end
	else
		pr.przegrane = (pr.przegrane or 0) + 1
	end
	nowePary(g, w)
	Pomiar.walka(g.plr, wyg, b.etap, b.t, pr.zycia)
	poWalce(g, wyg, w)
end

-- deszcz rybek: serwer zrzuca je koło kota i sam sprawdza, na którą kot wbiegł
local PODUSZKI = { { -13.5, 9 }, { 13.5, 9 }, { -19, 23 }, { 19, 23 }, { 0, 5.5 } } -- tu leżą koty (klient/Dom.luau)
local function deszcz(g, dt, pada)
	local l, E = g.deszcz, D.DESZCZ
	if not pada and #l == 0 then return end
	local c = g.plr.Character
	local h = c and c:FindFirstChild("HumanoidRootPart")
	if not h or not g.gotowy then return end
	local x, z, x0 = h.Position.X, h.Position.Z, xToru(g.tor)
	g.deszczT -= dt
	if pada and g.deszczT <= 0 and #l < E.naraz and g.faza ~= "koniec" and g.faza ~= "wybor" then
		g.deszczT, g.deszczNr = E.co, g.deszczNr % 999 + 1
		local rx, rz
		if g.faza == "trwa" then -- na torze przed kotem, żeby zbierał w biegu
			rx, rz = x0 + (math.random() - 0.5) * 22, max(-(T.baza - 14), z - 8 - math.random() * 26)
		else -- w domu na dywanie i przed nim, nigdy na poduszce
			for _ = 1, 8 do
				rx, rz = x0 + (math.random() - 0.5) * 32, 11 + math.random() * 27
				local wolne = true
				for _, p in PODUSZKI do if (rx - x0 - p[1]) ^ 2 + (rz - p[2]) ^ 2 < 49 then wolne = false end end
				if wolne then break end
			end
		end
		local los = math.random()
		local r = if los < 1 / E.rodzaje[3].szansa then 3 elseif los < 1 / E.rodzaje[2].szansa then 2 else 1
		table.insert(l, { nr = g.deszczNr, x = rx, z = rz, t = 0, r = r })
		Z.Ogloszenie:FireClient(g.plr, { typ = "rybka", nr = g.deszczNr, x = rx, z = rz, r = r })
	end
	for i = #l, 1, -1 do
		local r = l[i]
		r.t += dt
		if r.t >= E.spada * 0.85 and (r.x - x) ^ 2 + (r.z - z) ^ 2 < E.zasieg ^ 2 then
			local ile = dajRybki(g.pr, max(2, wygrana(g.pr) * E.wart) * E.rodzaje[r.r].x, "FishRain")
			table.remove(l, i)
			Z.Ogloszenie:FireClient(g.plr, { typ = "zlapana", nr = r.nr, ile = ile })
			wyslijStan(g, false)
		elseif r.t > E.spada + E.lezy then table.remove(l, i) end
	end
end

local function krokBitwy(g, dt)
	local b = g.b
	local h = b:bohater(g.uid)
	local c = g.plr.Character
	local hrp = c and c:FindFirstChild("HumanoidRootPart")
	h.jest = false
	if hrp then
		local p, bok = -hrp.Position.Z, hrp.Position.X - xToru(g.tor)
		if p > -12 and math.abs(bok) < 24 then b:bohater(g.uid, p, bok) end
	end
	local stoi = h.ko > 0
	if stoi ~= g.stoi then g.stoi = stoi; predkosc(g, if stoi then 0 else nil) end
	g.cd -= dt
	-- skok na cel: jeden trzykrotny cios, gdy tylko serwer zobaczy kota przy celu
	if g.skokT then
		g.skokT -= dt
		if h.jest and h.ko <= 0 and b:cios(g.uid, 3) > 0 then g.skokT, g.cd = nil, D.BOHATER.tempo
		elseif g.skokT <= 0 then g.skokT = nil end
	end
	if h.jest and g.cd <= 0 and h.ko <= 0 then
		if b:cios(g.uid) > 0 then g.cd += D.BOHATER.tempo; if g.cd < 0 then g.cd = 0 end else g.cd = 0.05 end
	end
	b:krok(dt)
	local u = S.koduj(b, g.tor, g.uid)
	Z.Migawka:FireClient(g.plr, u)
	g.parz = not g.parz
	if g.parz then
		for _, q in gracze do
			if q ~= g and q.gotowy and math.abs(q.tor - g.tor) <= 2 then Z.Migawka:FireClient(q.plr, u) end
		end
	end
	if #b.zd > 0 then
		wszystkim(g, b.zd)
		b.zd = {}
	end
	table.clear(b.traf)
	if b.koniec then koniecBitwy(g) end
end

------------------------------------------------------------------ prośby klienta (każda sprawdzana na serwerze)
local P = {}
local function liczba(x, a, b)
	if type(x) ~= "number" or x ~= x then return nil end
	return clamp(floor(x), a, b)
end
function P.gotowy(g)
	g.gotowy = true
	local l = {}
	for _, q in gracze do if q.b then table.insert(l, opisToru(q)) end end
	wyslijStan(g, true)
	local sen = g.sen
	g.sen = nil
	return { tor = g.tor, tory = l, sen = sen, zapis = g.zapis, losowaniaOk = g.losowaniaOk }
end
function P.wstep(g)
	if g.pr.wstep then return false end
	g.pr.wstep = true
	Pomiar.krok(g.plr, 2)
	dajPudlo(g.pr, 1, 1)
	g.pelny = true
	return true
end
-- gracz obejrzał wejście do świata, więc następnym razem już go nie pokazujemy
function P.swiat(g)
	local nr = D.swiat(min(g.pr.etap, D.OSTATNI))
	if nr > (g.pr.swiat or 1) then
		g.pr.swiat = nr
		g.pelny = true
		Z.Ogloszenie:FireAllClients({ typ = "swiat", kto = g.plr.DisplayName, nr = nr })
	end
	return nr
end
-- skróty dla nas, widzi je tylko twórca gry: następny świat z armią typową dla tego miejsca (testy/tempo.luau), przepustki, gra od zera
local SKROT = { [11] = { 19, 8, 19, 5 }, [21] = { 36, 15, 36, 11 }, [31] = { 50, 22, 50, 16 }, [41] = { 64, 24, 64, 19 }, [51] = { 78, 24, 78, 20 } }
function P.proba(g, co)
	if not g.tester or g.faza == "trwa" then return false end
	local pr = g.pr
	if co == "swiat" then
		local nr = D.swiat(min(pr.etap, D.OSTATNI)) + 1
		local od = if D.SWIATY[nr] then D.SWIATY[nr].od else D.OSTATNI + 1
		if pr.etap >= od then return false end
		pr.etap, pr.rekord, pr.swiat, pr.wstep, pr.krok = od, max(pr.rekord, od - 1), min(nr - 1, #D.SWIATY), true, 20
		for i, id in { "sila", "armia", "pazury", "energia" } do pr.ulep[id] = max(pr.ulep[id] or 0, SKROT[od][i]) end
		for id, l in { rybki = 6, szczescie = 3, szybkosc = 4 } do pr.ulep[id] = max(pr.ulep[id] or 0, l) end
		for i, s in D.skrzynki do
			if R.odblokowana(pr, i) then
				for _, q in s.koty do
					local r = D.koty[q.kot].rzadkosc
					if r ~= "mythic" and r ~= "secret" and not pr.ksiega[q.kot .. "1"] then R.dodaj(pr, q.kot, 1) end
				end
			end
		end
		pr.talia = R.najlepszaTalia(pr)
		pr.rybki = max(pr.rybki, G.wygrana(pr) * 20)
		dajPudlo(pr, najPudlo(pr), 3)
		g.pelny = true
		return true
	elseif co == "karnety" then
		pr.testKarnety = not pr.testKarnety or nil
		Sklep.karnety(G, g)
		g.pelny = true
		return true
	elseif co == "nowa" then
		local k, tk = pr.karnety, pr.testKarnety
		g.pr = Zapis.odNowa(pr)
		g.pr.karnety, g.pr.testKarnety = k, tk
		if g.zapis then Zapis.zapisz(g.uid, g.pr, true) end
		g.zapis = false
		g.plr:Kick("Fresh start! Join again and play from the very beginning.")
		return true
	end
	return false
end
function P.krok(g, n)
	n = liczba(n, 1, 20)
	if n and n > (g.pr.krok or 1) then g.pr.krok = n; g.pelny = true end
	return true
end
function P.bitwa(g, etap)
	if g.faza == "trwa" or #g.pr.talia == 0 then return false end
	local pr = g.pr
	local maks = min(pr.etap, D.OSTATNI)
	koniecSnu(g)
	nowaBitwa(g, liczba(etap, 1, maks) or maks)
	g.faza = "trwa"
	postaw(g, g.b.start - 2, true)
	predkosc(g)
	g.stoi = false
	g.b:oddzial()
	if pr.rekord == 0 and pr.zycia == 0 then Pomiar.krok(g.plr, 4) end
	Z.Zdarzenia:FireAllClients(g.tor, { { "start", opisToru(g) } })
	return true
end
-- sen: „start” daje pierwszy wybór mocy, „moc” wybiera jedną z trzech i zaczyna piętro, „top” to najlepsi w tym tygodniu
function P.sen(g, co, a)
	local pr = g.pr
	if co == "start" then
		if g.faza == "trwa" or #pr.talia == 0 or pr.rekord < D.SEN.od then return nil end
		koniecSnu(g)
		local p = D.pietroStart(pr.rekord)
		g.run = { wariant = math.random(D.SEN.warianty), pietro = p, od = p, moce = {}, pokonane = 0, rybki = 0, pudla = 0, x = if pr.sen.dzien ~= dzis() then D.SEN.pierwszy else 1 }
		-- głębszy start: moce za przeskoczone piętra już są
		for _ = 1, p // 10 do local i = R.losujMoce(pr.talia, g.run.moce, false, math.random)[1]; g.run.moce[i] = (g.run.moce[i] or 0) + 1 end
		return wyborMocy(g, true)
	elseif co == "moc" then
		local run, i = g.run, liczba(a, 1, 3)
		if not run or not run.wybor or not i or g.faza == "trwa" then return nil end
		local nr = run.wybor[i]
		if not nr then return nil end
		run.moce[nr] = (run.moce[nr] or 0) + 1
		run.wybor = nil
		pietroBitwa(g)
		return true
	elseif co == "top" then return { l = G.topSen or {}, naj = pr.sen.naj, start = D.pietroStart(pr.rekord), x = if pr.sen.dzien ~= dzis() then D.SEN.pierwszy else 1 } end
	return nil
end
function P.dom(g)
	if g.faza == "trwa" then g.b.koniec = "przegrana"; koniecBitwy(g) end
	koniecSnu(g)
	nowaBitwa(g, min(g.pr.etap, D.OSTATNI))
	g.faza = "dom"
	postaw(g, 0, false)
	predkosc(g)
	wyslijStan(g, true) -- przed zdarzeniem: dom od razu zna nową bazę i nowy świat
	Z.Zdarzenia:FireAllClients(g.tor, { { "czeka", opisToru(g) } })
	return true
end
function P.otworz(g, nr, ile)
	nr, ile = liczba(nr, 1, #D.skrzynki), liczba(ile, 1, 8)
	if not nr or not ile then return nil end
	local pr, s = g.pr, D.skrzynki[nr]
	if not R.odblokowana(pr, nr) then return { zamkniete = s.baza } end
	if ile > 1 and pr.rekord < (if ile > 3 then 8 else 3) and not pr.karnety.auto then return { zamkniete = if ile > 3 then 8 else 3 } end
	local mam = min(pr.darmowe[s.id] or 0, ile :: number)
	local koszt = (ile - mam) * s.cena
	if pr.rybki < koszt then return { brak = koszt - pr.rybki } end
	if mam > 0 then pr.darmowe[s.id] -= mam; if pr.darmowe[s.id] <= 0 then pr.darmowe[s.id] = nil end end
	pr.rybki -= koszt
	Pomiar.wydatek(pr, "box_" .. s.id, koszt)
	misja(g, "otworz", ile)
	return G.losuj(g, nr, ile, 1)
end
-- losowanie z pudła; dodatkowe = mnożnik szczęścia (np. pudła 5x ze sklepu)
function G.losuj(g, nr, ile, dodatkowe)
	local pr, s, w = g.pr, D.skrzynki[nr], {}
	local wyd = wydarzenie()
	if (pr.otwarte.razem or 0) == 0 then Pomiar.krok(g.plr, 3) end
	Pomiar.pudlo(pr, s.id, ile)
	for _ = 1, ile do
		local l = (pr.licznik[s.id] or 0) + 1
		pr.licznik[s.id] = l
		local x5 = l % 10 == 0
		local szcz = G.szczescie(pr) * (if x5 then 5 else 1) * dodatkowe
		local kot = R.losujKota(nr, szcz, math.random)
		-- trzy pierwsze pudła w życiu zawsze dają nowego kota, żeby od razu było widać, że armia rośnie
		if (pr.otwarte.razem or 0) < 3 then
			for _ = 1, 40 do
				if not pr.ksiega[kot .. "1"] then break end
				kot = R.losujKota(nr, szcz, math.random)
			end
		end
		local war = R.losujOdmiane(szcz * (if wyd then wyd.odmiany else 1), math.random)
		if (pr.otwarte.razem or 0) + 1 == D.ZLOTE_PUDLO then war = max(war, 2) end
		local nowy, ktory, gw = R.zPudla(pr, kot, war)
		pr.otwarte.razem = (pr.otwarte.razem or 0) + 1
		local szansa = D.koty[kot].szansa * D.odmiany[war].szansa
		table.insert(w, { kot = kot, war = war, nowy = nowy, szansa = szansa, x5 = x5, szczescie = szcz, ile = ktory, gw = gw })
		if szansa >= 100 then
			task.delay(6, function() Z.Ogloszenie:FireAllClients({ typ = "kot", kto = g.plr.DisplayName, kot = kot, war = war, szansa = szansa }) end)
		end
	end
	if pr.ustaw.najlepsze ~= false then pr.talia = R.najlepszaTalia(pr) else R.poprawTalie(pr) end
	g.pelny = true
	local ks = 0
	for _ in pr.ksiega do ks += 1 end
	-- zloto = ile pudeł zostało do pewnego złotego kota (0 = właśnie wypadł)
	local do_ = D.ZLOTE_PUDLO - pr.otwarte.razem
	return { pudlo = nr, koty = w, ksiega = ks, licznik = pr.licznik[s.id], zloto = if do_ + ile > 0 then max(0, do_) else nil }
end
-- półka: jeden kubek albo cały rząd naraz
function P.polka(g, ile)
	ile = if ile == D.POLKA.ile then D.POLKA.ile else 1
	local pr = g.pr
	if pr.rekord < D.POLKA.baza then return { zamkniete = D.POLKA.baza } end
	local mam = min(pr.pchniecia or 0, ile)
	local koszt = (ile - mam) * B.cenaPolki(pr.rekord)
	if pr.rybki < koszt then return { brak = koszt - pr.rybki } end
	pr.pchniecia = (pr.pchniecia or 0) - mam
	pr.rybki -= koszt
	Pomiar.wydatek(pr, "shelf", koszt)
	local w = {}
	for _ = 1, ile do
		local x = R.losujPrzedmiot(G.szczescie(pr), math.random)
		local nowy = not pr.przedmioty[x.id]
		pr.przedmioty[x.id] = (pr.przedmioty[x.id] or 0) + 1
		local mamT = R.przedmiot(pr)
		local moc = R.mocPrzedmiotu(pr, x)
		if not mamT or moc > R.mocPrzedmiotu(pr, mamT) then pr.przedmiot = x.id end
		table.insert(w, { rzecz = x.id, nowy = nowy, lvl = R.lvlPrzedmiotu(pr, x.id), moc = moc, szansa = x.szansa, w = pr.przedmiot == x.id })
		if x.szansa >= 25 then
			task.delay(6, function() Z.Ogloszenie:FireAllClients({ typ = "przedmiot", kto = g.plr.DisplayName, id = x.id, szansa = x.szansa }) end)
		end
	end
	g.pelny = true
	wyglad(g)
	return { polka = true, rzeczy = w }
end
function P.ulepsz(g, id, ile)
	local u = type(id) == "string" and R.ulep(id)
	if not u then return nil end
	local n, pr = 0, g.pr
	for _ = 1, (liczba(ile, 1, 100) or 1) do
		local l = R.lvl(pr, id)
		local c = R.cenaUlepszenia(id, l)
		if l >= u.max or pr.rybki < c then break end
		pr.rybki -= c
		Pomiar.wydatek(pr, "up_" .. id, c)
		pr.ulep[id] = l + 1
		n += 1
	end
	if n > 0 then
		misja(g, "ulepsz", n)
		g.pelny = true
		if g.faza ~= "trwa" then predkosc(g) end
	end
	return n
end
function P.talia(g, l)
	local pr = g.pr
	if l == "najlepsza" then
		pr.ustaw.najlepsze = true
		pr.talia = R.najlepszaTalia(pr)
	elseif type(l) == "table" and #l <= D.TALIA then
		local t = {}
		for _, k in l do if type(k) == "string" and #k < 24 and pr.koty[k] then table.insert(t, k) end end
		pr.ustaw.najlepsze = false
		pr.talia = t
		R.poprawTalie(pr)
	end
	g.pelny = true
	return true
end
function P.polacz(g)
	local w = R.polacz(g.pr)
	if g.pr.ustaw.najlepsze ~= false then g.pr.talia = R.najlepszaTalia(g.pr) else R.poprawTalie(g.pr) end
	g.pelny = true
	return w
end
function P.przedmiot(g, id)
	if type(id) == "string" and g.pr.przedmioty[id] then g.pr.przedmiot = id; g.pelny = true; wyglad(g); return true end
	return false
end
function P.zycie(g)
	if g.faza == "trwa" or not R.odrodz(g.pr) then return false end
	Pomiar.zycie(g.plr, g.pr.zycia)
	Z.Ogloszenie:FireAllClients({ typ = "zycie", kto = g.plr.DisplayName, uid = g.uid, ile = g.pr.zycia })
	P.dom(g)
	predkosc(g)
	g.pelny = true
	return g.pr.zycia
end
-- nagroda dnia: siedem dni w kółko, pominięty dzień nie zeruje postępu
function P.dzien(g)
	local pr, d = g.pr, dzis()
	if pr.dzien.data >= d then return nil end
	pr.dzien.data = d
	pr.dzien.nr = (pr.dzien.nr or 0) % #D.dni + 1
	local n = D.dni[pr.dzien.nr]
	local w = { co = n.co, ile = n.ile }
	if n.co == "rybki" then w.ile = dajRybki(pr, max(n.ile, wygrana(pr) * n.ile / 300), "TimedReward")
	elseif n.co == "skrzynka" then w.pudlo = najPudlo(pr); dajPudlo(pr, w.pudlo, n.ile)
	else pr.szczescieDo = max(pr.szczescieDo, os.time()) + n.ile * 60 end
	if pr.karnety.vip then w.vip = najPudlo(pr); dajPudlo(pr, w.vip, 1) end -- VIP: codziennie dodatkowe pudło
	g.pelny = true
	return w
end
function P.prezent(g, i)
	i = liczba(i, 1, #D.prezenty)
	local pr = g.pr
	if not i then return nil end
	if pr.prezenty.data ~= dzis() then pr.prezenty = { data = dzis(), wziete = {} } end
	local n = D.prezenty[i]
	local kl = "p" .. i
	if pr.prezenty.wziete[kl] or g.sekDnia < n.min * 60 then return nil end
	pr.prezenty.wziete[kl] = true
	local w = { co = n.co, ile = n.x }
	if n.co == "rybki" then w.ile = dajRybki(pr, wygrana(pr) * n.x, "TimedReward")
	elseif n.co == "skrzynka" then w.pudlo = najPudlo(pr); dajPudlo(pr, w.pudlo, n.x)
	else pr.szczescieDo = max(pr.szczescieDo, os.time()) + n.x * 60 end
	g.pelny = true
	return w
end
-- odbiór misji; trzecia odebrana daje premię i następną rundę
function P.misja(g, i)
	i = liczba(i, 1, 3)
	local pr = g.pr
	local m = i and pr.misje.l[i]
	if not m or m.wziete or m.ile < m.cel then return nil end
	m.wziete = true
	local n = D.NAGRODY_MISJI[i]
	local w = { co = n.co, ile = n.ile }
	if n.co == "rybki" then w.ile = dajRybki(pr, max(60, wygrana(pr) * n.ile), "Quest") else w.pudlo = najPudlo(pr); dajPudlo(pr, w.pudlo, n.ile) end
	local komplet = true
	for _, q in pr.misje.l do komplet = komplet and q.wziete end
	if komplet then
		w.premia, w.premiaPudlo = D.RUNDY_MISJI.premia, najPudlo(pr)
		dajPudlo(pr, w.premiaPudlo, w.premia)
		if pr.misje.runda < D.RUNDY_MISJI.ile then R.noweMisje(pr, g.uid, dzis(), pr.misje.runda + 1) end
	end
	g.pelny = true
	return w
end
function P.kod(g, t)
	if type(t) ~= "string" or #t > 20 then return nil end
	t = string.upper(t)
	local k = D.kody[t]
	if not k then return { zly = true } end
	if g.pr.kody[t] then return { byl = true } end
	g.pr.kody[t] = true
	local w = {}
	if k.rybki then w.co, w.ile = "rybki", dajRybki(g.pr, max(k.rybki, wygrana(g.pr) * 3), "Code") end
	if k.szczescie then w.co, w.ile = "szczescie", k.szczescie; g.pr.szczescieDo = max(g.pr.szczescieDo, os.time()) + k.szczescie * 60 end
	if k.skrzynka then w.co, w.ile, w.pudlo = "skrzynka", k.skrzynka, najPudlo(g.pr); dajPudlo(g.pr, w.pudlo, k.skrzynka) end
	g.pelny = true
	return w
end
local USTAWIENIA = { muzyka = true, dzwiek = true, auto = true, najlepsze = true, bieg = true }
function P.ustaw(g, k, v)
	if type(k) == "string" and USTAWIENIA[k] and type(v) == "boolean" then g.pr.ustaw[k] = v; g.pelny = true end
	return true
end
function P.kup(g, id) return Sklep.kup(G, g, id) end
function P.ranking(g)
	local l = {}
	for _, x in G.top or {} do table.insert(l, x) end
	return l
end

------------------------------------------------------------------ najazd Króla: wspólny boss, w którego każdy rzuca swoimi kotami
local krol -- { hp, max, udzial = { [uid] = { pkt, ile, nazwa, g } }, rzuty, tik, koniec }
local boty = 0 -- tylko próby w Studio: udawani sąsiedzi
local function dopisz(uid: number, nazwa: string, g)
	local u = krol.udzial[uid]
	if u then return u end
	u = { pkt = 0, ile = 0, nazwa = nazwa, g = g }
	-- każdy kolejny rzucający dokłada Królowi życia, więc walka trwa podobnie długo w pojedynkę i w ósemkę
	if next(krol.udzial) then krol.hp += D.NAJAZD.nastepny; krol.max += D.NAJAZD.nastepny end
	krol.udzial[uid] = u
	return u
end
local function krolKoniec(padl: boolean)
	krol.koniec = true
	local naj
	local ilu = 0
	for _, u in krol.udzial do
		ilu += 1
		if not naj or u.pkt > naj.pkt then naj = u end
	end
	workspace:SetAttribute("Krol", if padl then 0 else max(0.001, krol.hp / krol.max))
	for _, u in krol.udzial do
		local g = u.g
		if not g or gracze[g.plr] ~= g then continue end
		local w = { typ = "krolN", padl = padl, mvp = naj.nazwa, ja = u == naj, pkt = floor(u.pkt + 0.5), zostalo = max(0, krol.hp / krol.max) } :: any
		if u.pkt >= D.NAJAZD.minimum then
			w.rybki = dajRybki(g.pr, wygrana(g.pr) * D.NAJAZD.rybki * (if padl then 1 else 0.35), "KingInvasion")
			if padl then w.pudlo, w.ile = najPudlo(g.pr), if u == naj then 2 else 1; dajPudlo(g.pr, w.pudlo, w.ile) end
			g.pelny = true
		end
		Pomiar.krol(g.plr, padl, u.pkt, ilu)
		Z.Ogloszenie:FireClient(g.plr, w)
	end
end
local function rzut(g)
	if not krol or krol.koniec or g.faza == "trwa" or #g.pr.talia == 0 then return end
	local t = os.clock()
	g.rzuty = min(4, (g.rzuty or 4) + (t - (g.rzutT or t)) * D.NAJAZD.naSekunde)
	g.rzutT = t
	if g.rzuty < 1 then return end
	local _, _, zostalo = R.wydarzenie(workspace:GetServerTimeNow(), wydStart)
	local faza = R.fazaKrola(D.WYDARZENIA.trwa - zostalo)
	if faza == "spada" then return end
	g.rzuty -= 1
	local u = dopisz(g.uid, g.plr.DisplayName, g)
	u.ile += 1
	local id, _, war = R.rozbij(g.pr.talia[(u.ile - 1) % #g.pr.talia + 1])
	local pkt = R.punktyRzutu(id, war, faza)
	u.pkt += pkt
	krol.hp -= pkt
	table.insert(krol.rzuty, { g.tor, id, war })
	if krol.hp <= 0 then krolKoniec(true) end
end
local function krokKrola(wyd) -- co 0,1 s
	local jest = wyd ~= nil and wyd.id == "krol"
	if jest and not krol then
		krol = { hp = D.NAJAZD.hp, max = D.NAJAZD.hp, udzial = {}, rzuty = {}, tik = 0 }
		workspace:SetAttribute("Krol", 1)
	elseif krol and not jest then
		if not krol.koniec then krolKoniec(false) end
		krol = nil
		task.delay(1, function() if not krol then workspace:SetAttribute("Krol", nil) end end)
	elseif krol and not krol.koniec then
		krol.tik += 1
		for i = 1, boty do
			if krol.tik > 34 and math.random() < 0.3 then
				local id = D.kolejnosc[math.random(#D.kolejnosc)]
				local u = dopisz(-i, "Neighbour" .. i, nil)
				u.pkt += 1.4
				krol.hp -= 1.4
				table.insert(krol.rzuty, { (i + 3) % 8 + 1, id, math.random(3) })
				if krol.hp <= 0 then krolKoniec(true); return end
			end
		end
		if #krol.rzuty > 0 and krol.tik % 2 == 0 then Z.Ogloszenie:FireAllClients({ typ = "rzuty", l = krol.rzuty }); krol.rzuty = {} end
		if krol.tik % 3 == 0 then workspace:SetAttribute("Krol", max(0.001, krol.hp / krol.max)) end
		if krol.tik % 8 == 0 then
			local l = {}
			for _, u in krol.udzial do table.insert(l, { u.nazwa, floor(u.pkt + 0.5) }) end
			table.sort(l, function(a, b) return a[2] > b[2] end)
			while #l > 3 do table.remove(l) end
			Z.Ogloszenie:FireAllClients({ typ = "krolT", l = l })
		end
	end
end

Z.Prosba.OnServerInvoke = function(plr, co, a, b)
	local g = gracze[plr]
	if not g or type(co) ~= "string" or not P[co] then return nil end
	local t = os.clock()
	g.zeton = min(14, (g.zeton or 14) + (t - (g.zetonT or t)) * 9)
	g.zetonT = t
	if g.zeton < 1 then return nil end
	g.zeton -= 1
	return P[co](g, a, b)
end
-- szybkie rzeczy w trakcie walki, bez odpowiedzi
Z.Akcja.OnServerEvent:Connect(function(plr, co, a)
	local g = gracze[plr]
	if g and co == "rzut" then rzut(g); return end
	if not g or g.faza ~= "trwa" then return end
	local t = os.clock()
	if co == "cios" then
		if t - g.ostCios < 0.15 then return end
		g.ostCios = t
		if g.b:cios(g.uid) > 0 then g.cd = D.BOHATER.tempo end
		local c = plr.Character
		if c then c:SetAttribute("Cios", ((c:GetAttribute("Cios") or 0) + 1) % 1000) end
	elseif co == "skok" then
		if t - (g.ostSkok or 0) < 0.95 then return end
		g.ostSkok = t
		g.skokT = 0.6
		local c = plr.Character
		if c then c:SetAttribute("Cios", ((c:GetAttribute("Cios") or 0) + 1) % 1000) end
	elseif co == "wyslij" then
		local nr = liczba(a, 1, D.TALIA)
		if nr then g.b:wyslij(nr, g.uid) end
	elseif co == "szal" then
		g.b:szalStart()
	end
end)

------------------------------------------------------------------ wejście i wyjście
local function wolnyTor()
	for _, i in { 4, 5, 3, 6, 2, 7, 1, 8 } do if not tory[i] then return i end end
	return nil
end
local function postacGotowa(g, c)
	local hum = c:WaitForChild("Humanoid", 10)
	if not hum then return end
	c:SetAttribute("Tor", g.tor)
	wyglad(g)
	hum.Died:Connect(function() task.wait(1); if g.plr.Parent then g.plr:LoadCharacterAsync() end end)
	task.wait()
	postaw(g, if g.faza == "trwa" then g.b.start else T.start, g.faza == "trwa")
	predkosc(g)
end
function G.wejdz(plr)
	if gracze[plr] then return end
	local tor = wolnyTor()
	if not tor then plr:Kick("This house is full. Please join again."); return end
	local g = { plr = plr, uid = plr.UserId, tor = tor, faza = "dom", sekDnia = 0, cd = 0, ostCios = 0, losowaniaOk = true, zna = {}, deszcz = {}, deszczT = 0, deszczNr = 0 }
	tory[tor] = g
	local pr, wolno, powod = Zapis.wczytaj(plr.UserId)
	if not plr.Parent then
		if tory[tor] == g then tory[tor] = nil end
		if wolno then Zapis.zapisz(plr.UserId, pr, true) end
		return
	end
	if RunService:IsStudio() and workspace:GetAttribute("ProbaStan") then -- próby: start od podanego stanu
		for k, v in game:GetService("HttpService"):JSONDecode(workspace:GetAttribute("ProbaStan")) do pr[k] = v end
	end
	g.pr, g.zapis = pr, wolno
	g.tester = plr.UserId == game.CreatorId and game.CreatorType == Enum.CreatorType.User
	if not wolno then warn("[zapis] gra bez zapisu:", powod) end
	if pr.prezenty.data ~= dzis() then pr.prezenty = { data = dzis(), wziete = {} } end
	pr.prezenty.wziete = pr.prezenty.wziete or {}
	R.poprawTalie(pr)
	pr.przyj = 0
	if pr.misje.data ~= dzis() then R.noweMisje(pr, plr.UserId, dzis(), 1) end
	if pr.oferta.data ~= dzis() then R.nowaOferta(pr, dzis()) end
	Sklep.karnety(G, g)
	-- rybki zarobione, gdy koty spały bez gracza
	if pr.ostatnio > 0 then
		local sek = min(R.maksSen(pr), os.time() - pr.ostatnio)
		if sek > 60 then
			local n = floor(R.dochod(pr) * sek * 0.6)
			if n > 0 then dajRybki(pr, n, "Idle"); g.sen = { rybki = n, sek = sek } end
		end
	end
	pcall(function()
		local i = PolicyService:GetPolicyInfoForPlayerAsync(plr)
		g.losowaniaOk = not i.ArePaidRandomItemsRestricted
	end)
	plr:SetAttribute("Tor", tor)
	local ls = Instance.new("Folder")
	ls.Name = "leaderstats"
	for _, n in { { "IntValue", "Base" }, { "StringValue", "Fish" }, { "IntValue", "Lives" } } do
		local v = Instance.new(n[1])
		v.Name, v.Parent = n[2], ls
	end
	ls.Parent = plr
	gracze[plr] = g
	if not pr.wstep then Pomiar.krok(plr, 1) end
	nowaBitwa(g, min(pr.etap, D.OSTATNI))
	plr.CharacterAdded:Connect(function(c) postacGotowa(g, c) end)
	plr:LoadCharacterAsync()
	Z.Zdarzenia:FireAllClients(tor, { { "czeka", opisToru(g) } })
	wyslijStan(g, true)
	znajomi()
end
function G.wyjdz(plr)
	local g = gracze[plr]
	if not g then return end
	gracze[plr] = nil
	if tory[g.tor] == g then tory[g.tor] = nil end
	Z.Zdarzenia:FireAllClients(g.tor, { { "pusty" } })
	g.pr.ostatnio = os.time()
	koniecSnu(g)
	Pomiar.wyslij(plr, g.pr)
	if g.zapis then Zapis.zapisz(g.uid, g.pr, true) end
	znajomi()
end

------------------------------------------------------------------ pętle
function G.start()
	Players.CharacterAutoLoads = false
	planWydarzen(wydStart)
	Players.PlayerAdded:Connect(G.wejdz)
	Players.PlayerRemoving:Connect(G.wyjdz)
	for _, p in Players:GetPlayers() do task.spawn(G.wejdz, p) end
	local akum, sek = 0, 0
	RunService.Heartbeat:Connect(function(dt)
		akum += min(dt, 0.5)
		while akum >= 0.1 do
			akum -= 0.1
			local wyd = wydarzenie()
			local pada = wyd ~= nil and wyd.id == "deszcz"
			krokKrola(wyd)
			for _, g in gracze do
				if pada and g.faza == "trwa" then g.wDeszczu = true end
				deszcz(g, 0.1, pada)
				if g.faza == "trwa" then
					local ok, blad = pcall(krokBitwy, g, 0.1)
					if not ok then warn("[bitwa]", blad); g.b.koniec = "przegrana"; g.faza = "koniec" end
				end
				if g.pelny then wyslijStan(g, true) end
			end
		end
		sek += dt
		if sek >= 1 then
			sek -= 1
			for _, g in gracze do
				g.sekDnia += 1
				g.pr.czas += 1
				local n = R.dochod(g.pr) + (g.reszta or 0)
				g.reszta = n % 1
				if n >= 1 then dajRybki(g.pr, n, "Idle") end
				wyslijStan(g, false)
			end
		end
	end)
	task.spawn(function() -- zapis co minutę, każdy gracz w innej chwili
		while true do
			task.wait(60)
			for _, g in gracze do
				g.pr.ostatnio = os.time()
				Pomiar.wyslij(g.plr, g.pr)
				if g.pr.misje.data ~= dzis() then R.noweMisje(g.pr, g.uid, dzis(), 1); g.pelny = true end
				if g.pr.oferta.data ~= dzis() then R.nowaOferta(g.pr, dzis()); g.pelny = true end
				if g.zapis then task.spawn(Zapis.zapisz, g.uid, g.pr); task.wait(0.4) end
			end
			pcall(znajomi)
		end
	end)
	task.spawn(function() -- tablice najlepszych co dwie minuty: bazy i sny tego tygodnia
		local imiona = {}
		local function imie(uid: number): string
			if not imiona[uid] then
				local ok, n = pcall(function() return Players:GetNameFromUserIdAsync(uid) end)
				if not ok then return "?" end
				imiona[uid] = n
			end
			return imiona[uid]
		end
		while true do
			local l = {}
			for i, x in Zapis.najlepsi(10) do l[i] = { nazwa = imie(x.uid), zycia = x.wynik // 1000, baza = x.wynik % 1000 } end
			G.top = l
			l = {}
			for i, x in Zapis.najlepsiSnu(5) do l[i] = { nazwa = imie(x.uid), pietro = x.wynik } end
			G.topSen = l
			task.wait(120)
		end
	end)
	if RunService:IsStudio() then -- próby: ustawienie stanu gracza jednym wywołaniem
		-- udawany sąsiad: prawdziwa walka i prawdziwe migawki na obcym torze, tylko bez postaci
		local function sasiad(o)
			local x: any = { tor = o.tor, uid = o.tor, plr = { UserId = o.tor, DisplayName = "Neighbour" .. o.tor }, pr = R.nowyProfil(), faza = "dom" }
			for _, k in o.koty do R.dodaj(x.pr, k[1], k[2]) end
			x.pr.ulep, x.pr.talia, x.pr.karnety = { sila = o.moc, armia = 12, pazury = o.moc, energia = 8 }, R.najlepszaTalia(x.pr), { vip = true }
			nowaBitwa(x, o.baza)
			Z.Zdarzenia:FireAllClients(o.tor, { { "czeka", opisToru(x) } })
			task.wait(o.czeka or 3)
			x.faza = "trwa"
			x.b:oddzial()
			Z.Zdarzenia:FireAllClients(o.tor, { { "start", opisToru(x) } })
			local p = 2
			while not x.b.koniec do
				task.wait(0.1)
				local cel = T.baza - 8
				for _, w in x.b.budynki do if w.hp > 0 then cel = min(cel, w.p - 5) end end
				p = min(cel, p + 2.2)
				x.b:bohater(x.uid, p, 0)
				x.b:cios(x.uid)
				for i = 1, D.TALIA do x.b:wyslij(i) end
				x.b:szalStart()
				x.b:krok(0.1)
				Z.Migawka:FireAllClients(S.koduj(x.b, o.tor, x.uid))
				if #x.b.zd > 0 then Z.Zdarzenia:FireAllClients(o.tor, x.b.zd); x.b.zd = {} end
				table.clear(x.b.traf)
			end
			Z.Zdarzenia:FireAllClients(o.tor, { { "koniecToru", x.b.koniec == "wygrana" } })
			task.wait(4)
			Z.Zdarzenia:FireAllClients(o.tor, { { "pusty" } })
		end
		local f = Instance.new("BindableFunction")
		f.Name = "ArmiaProba"
		f.OnInvoke = function(zmiany)
			local _, g = next(gracze)
			if not g then return nil end
			for k, v in zmiany or {} do
				if k == "daj" then for _, x in v do R.dodaj(g.pr, x[1], x[2] or 1) end; g.pr.talia = R.najlepszaTalia(g.pr)
				elseif k == "ulep" then for u, l in v do g.pr.ulep[u] = l end
				elseif k == "darmowe" then for u, l in v do g.pr.darmowe[u] = l end
				elseif k == "koniec" then if g.faza == "trwa" then g.b.koniec = v end -- „wygrana” albo „przegrana” od razu
				elseif k == "rzedy" then if g.b then for _, x in g.b.budynki do if x.rzad < g.b.ostatni then x.tarcza = 0; g.b:rani(x, x.max * 3, true) end end end -- wieże padają, zostaje ostatni rząd
				elseif k == "krolHp" then if g.b then for _, x in g.b.budynki do if x.rzad == g.b.ostatni then x.hp = x.max * v end end end
				elseif k == "zlota" then D.ZLOTY.szansa = v
				elseif k == "sasiad" then task.spawn(sasiad, v)
				elseif k == "wydarzenie" then planWydarzen(os.time() + 4 - (v - 1) * D.WYDARZENIA.co) -- 1 deszcz, 2 najazd Króla, 3 złota minuta: za cztery sekundy
				elseif k == "boty" then boty = v -- tylu udawanych sąsiadów rzuca w Króla
				elseif k == "rzecz" then D.probaRzeczy = 2; if g.b then for _, h in g.b.bohaterowie do h.rzecz = v end end -- co drugi cios efekt tego przedmiotu
				elseif k == "misje" then for i, m in g.pr.misje.l do if i <= v then m.ile = m.cel end end
				else g.pr[k] = v end
			end
			g.pelny = true
			return { rybki = g.pr.rybki, etap = g.pr.etap, rekord = g.pr.rekord, talia = g.pr.talia, faza = g.faza, zloty = g.b and g.b.zloty, tor = g.tor }
		end
		f.Parent = script.Parent
	end
	game:BindToClose(function()
		local n = 0
		for _, g in gracze do
			if g.zapis then
				n += 1
				g.pr.ostatnio = os.time()
				task.spawn(function() Zapis.zapisz(g.uid, g.pr, true); n -= 1 end)
			end
		end
		local t = os.clock()
		while n > 0 and os.clock() - t < 25 do task.wait(0.1) end
	end)
end
return G
