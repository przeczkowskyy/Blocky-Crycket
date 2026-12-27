--!nonstrict
-- Kocia armia: klient. Składa ekrany, tory, kamerę, sterowanie i pierwsze minuty w jedną grę.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local StarterGui = game:GetService("StarterGui")
local TextChatService = game:GetService("TextChatService")
local ja = Players.LocalPlayer
local gui = ja:WaitForChild("PlayerGui")
local W = game:GetService("ReplicatedStorage"):WaitForChild("Armia")
local D, R = require(W:WaitForChild("Dane")), require(W:WaitForChild("Rachunki"))
local S = require(W:WaitForChild("Siec"))
local Bitwa = require(W:WaitForChild("Bitwa"))
local M = require(script.Parent.Modele)
local E = require(script.Parent.Efekty)
local K = require(script.Parent.Kamera)
local Dz = require(script.Parent.Dzwiek)
local U = require(script.Parent.Ui)
local G = require(script.Parent.Gracz)
local Hud = require(script.Parent.Hud)
local P = require(script.Parent.Panele)
local Zas = require(script.Parent.Zasoby) :: any
local O = require(script.Parent.Otwieranie)
local Tor = require(script.Parent.Tor)
local Baza = require(script.Parent.Baza)
local Boh = require(script.Parent.Bohaterowie)
local Dom = require(script.Parent.Dom)
local Wstep = require(script.Parent.Wstep)
local Ruch = require(script.Parent.Ruch)
local Szt = require(script.Parent.Sztuczki)
local Pokoje = require(script.Parent.Pokoje)
local Swiat = require(script.Parent.Swiat)
local Wy = require(script.Parent.Wydarzenia)
local Naj = require(script.Parent.Najazd)
local Sen = require(script.Parent.Sen)
local hex, V3 = Color3.fromHex, Vector3.new
local min, abs = math.min, math.abs

------------------------------------------------------------------ ekrany Robloxa, które by się nakładały
task.spawn(function()
	for _ = 1, 20 do
		local ok = pcall(function()
			for _, x in { Enum.CoreGuiType.Backpack, Enum.CoreGuiType.EmotesMenu, Enum.CoreGuiType.Health, Enum.CoreGuiType.PlayerList } do StarterGui:SetCoreGuiEnabled(x, false) end
			StarterGui:SetCore("ResetButtonCallback", false)
		end)
		if ok then break end
		task.wait(0.5)
	end
end)
pcall(function()
	local c = TextChatService:FindFirstChildOfClass("ChatWindowConfiguration")
	if c then c.VerticalAlignment, c.HeightScale = Enum.VerticalAlignment.Bottom, 0.6 end
end)
-- gałka Robloxa na telefonie zaczyna od ciemnego prostokąta na pół ekranu: gałka zostaje, prostokąt znika
task.spawn(function()
	local f = gui:WaitForChild("TouchGui", 30)
	f = f and f:WaitForChild("TouchControlFrame", 10)
	f = f and f:WaitForChild("DynamicThumbstickFrame", 10)
	if f and not f:FindFirstChildOfClass("UIGradient") then
		local g = Instance.new("UIGradient")
		g.Transparency = NumberSequence.new(1)
		g.Parent = f
	end
end)

Hud.buduj()
P.buduj() -- buduje też okna
O.buduj()
Wy.buduj()
Wy.naZmiane = P.odswiezPudla
Wy.kot = function() return Boh.moj and Boh.moj.poz end
Naj.buduj()
Sen.buduj()
Naj.kot = function() return Boh.moj end
Wy.naKrola = Naj.wejdz
Dom.tablice()
Dz.wczytaj()

------------------------------------------------------------------ tory
local tory: { [number]: any } = {}
local czekajace -- opis własnego toru, który przyszedł w trakcie wstępu
local function tor(nr: number)
	local t = tory[nr]
	if not t then
		t = Tor.nowy(nr, nr == G.tor)
		t.obok = abs(nr - G.tor) == 1
		tory[nr] = t
	end
	return t
end
local function obsluz(nr: number, l)
	if Wstep.trwa and nr == G.tor then
		for _, z in l do if z[1] == "czeka" or z[1] == "start" then czekajace = l end end
		return
	end
	for _, z in l do
		if z[1] == "czeka" then Dom.ustaw(nr, z[2]); Dom.widac(nr, true); if nr ~= G.tor then Dom.brama(nr, true) end
		elseif z[1] == "start" then Dom.ustaw(nr, z[2]); Dom.widac(nr, false)
		elseif z[1] == "pusty" then Dom.ustaw(nr, nil) end
	end
	tor(nr):zdarzenia(l)
end

local wolno = 0 -- krótkie zatrzymanie obrazu przy mocnym ciosie
local megaMow = 0 -- lekcja o MEGA najwyżej dwa razy na wejście do gry
------------------------------------------------------------------ seria: co dziesiątki okrzyk nad kotem i coraz wyższy dźwięk
local OKRZYKI = { { 10, "NICE!", "#FFE46B" }, { 25, "PAWSOME!", "#FF9A3D" }, { 50, "CLAWSOME!", "#FF6B9A" }, { 75, "MEOWGNIFICENT!", "#C77BFF" }, { 100, "CATASTROPHE!", "#8CE8FF" }, { 150, "PURRFECT CHAOS!", "#9CF58C" }, { 200, "UNSTOPPAWBLE!", "#FFE46B" }, { 300, "CAT-MAGEDDON!", "#FF6B81" } }
Hud.naSerie = function(ile: number, przed: number)
	Dz.graj("polacz", { tempo = 0.8 + min(1.2, ile / 80), glosnosc = 0.22, co = 0.07 })
	for _, o in OKRZYKI do
		if ile >= o[1] and przed < o[1] then
			local h = Boh.moj
			if h and h.poz then
				E.pyl("gwiazdozbior", h.poz + V3(0, 6, 0), { kolor = hex(o[3]), ile = 0.6 })
			end
			Hud.okrzyk(o[2], hex(o[3]))
			K.kop(5)
			Dz.graj("ulepsz", { tempo = 0.9 + min(0.8, o[1] / 150) })
		end
	end
end

------------------------------------------------------------------ bitwa: start, wynik, powrót do domu
local mojOpis, prosi = nil, false
-- świat, do którego gracz właśnie doszedł, a jeszcze go nie widział
local function nowySwiat(): number?
	local p = G.p
	if not p or p.rekord < 1 or Wstep.trwa then return nil end
	local nr = D.swiat(min(p.etap, D.OSTATNI))
	return if nr > (p.swiat or 1) then nr else nil
end
local function wejdzDoSwiata(nr: number)
	if Swiat.trwa then return end
	Hud.ustaw("nic")
	Hud.palec(nil)
	Swiat.wejscie(nr, { x0 = G.x0, podmien = function() Pokoje.dla(D.SWIATY[nr].od) end })
	G.p.swiat = nr
	G.prosba("swiat")
	K.ustaw("dom")
	Hud.ustaw("dom")
	Dz.muzyka("dom")
	Dom.radosc(G.tor)
end
-- (Hud.naDom dostaje treść niżej)
local function domowo(etap: number?)
	if Swiat.trwa then return end -- scena nowego życia sama na końcu wraca do domu
	Dom.brama(G.tor, true)
	Dom.widac(G.tor, true)
	Sen.zamknij()
	Hud.boss(nil)
	K.boss, K.wyzej = 0, 0
	K.ustaw("dom")
	Hud.ustaw("dom")
	local nr = nowySwiat()
	Pokoje.dla(if nr then D.SWIATY[nr].od - 1 else etap or (if mojOpis then mojOpis.etap else 1))
	Dz.muzyka("dom")
	if G.p then Pokoje.nastepny(G.p.rekord) end
	if nr then task.spawn(wejdzDoSwiata, nr) end
end
local function bitwa(etap: number?)
	if prosi or Wstep.trwa or O.trwa or Swiat.trwa or Sen.trwa then return end
	if nowySwiat() and (etap == nil or etap >= D.SWIATY[D.swiat(G.p.etap)].od) then Hud.naDom(); return end
	prosi = true
	Hud.palec(nil)
	U.zamknij(true)
	Hud.schowajWynik()
	local ok = G.prosba("bitwa", etap)
	prosi = false
	if not ok and Hud.tryb ~= "walka" then Dz.graj("odmowa") end
end
Hud.naBitwe = bitwa
Hud.naDom = function()
	if prosi then return end
	prosi = true
	Hud.schowajWynik()
	G.prosba("dom")
	prosi = false
end
-- pierwsze pudło prosto z ekranu wyniku
local function otworzNagrode(nr: number, ile: number)
	if O.trwa then return end
	Hud.schowajWynik()
	local w = G.prosba("otworz", nr, ile)
	if not w or not w.koty then Hud.naDom(); return end
	P.pokazLosowanie(w, { nr = nr, ile = ile, po = function() Hud.naDom() end })
end
Naj.wyjscie = function() domowo(); Dom.radosc(G.tor) end
Naj.otworz = otworzNagrode
-- po przegranej: ruch, który najbardziej wzmocni gracza, od razu na dużym przycisku
local RUCHY = {
	zycie = { okno = "zycia", tekst = "NEW LIFE", pod = "ALL CATS x1.6", kolor = U.K.czer, ikona = "i_zycie", rada = "STUCK? A NEW LIFE MAKES ALL CATS x1.6 STRONGER!" },
	talia = { okno = "koty", tekst = "MY CATS", pod = "PICK STRONGER ONES", kolor = U.K.nieb, ikona = "i_koty", rada = "YOU OWN STRONGER CATS. PUT THEM IN YOUR TEAM!" },
	darmowe = { okno = "pudla", tekst = "OPEN BOXES", pod = "%d FREE", kolor = U.K.pom, ikona = "karton", rada = "FREE BOXES ARE WAITING. FIND A STRONGER CAT!" },
	ulep = { okno = "ulep", tekst = "UPGRADE", pod = "%d READY", kolor = U.K.nieb },
	pudlo = { okno = "pudla", tekst = "OPEN BOXES", pod = "STRONGER CATS", kolor = U.K.pom },
}
local porazki, porazkaNa = 0, 0 -- przegrane na tej samej bazie, dopóki jej nie zdobędzie
local function pokazWynik(w)
	if w.sen then Sen.wynik(w); return end
	local a = {}
	local p = G.p
	if w.wygrana then
		if w.etap >= porazkaNa then porazki, porazkaNa = 0, 0 end
	elseif w.etap == porazkaNa then porazki += 1
	else porazki, porazkaNa = 1, w.etap end
	if w.wygrana then
		if w.pudlo then
			local ile = min(w.pudla or 1, 8)
			table.insert(a, { tekst = if ile > 1 then "OPEN " .. ile .. "!" else "OPEN BOX!", kolor = U.K.pom, fn = function() otworzNagrode(w.pudlo, ile) end })
		elseif p and w.etap < D.OSTATNI then
			table.insert(a, { tekst = "NEXT BASE", kolor = U.K.ziel, fn = function() bitwa(min(w.etap + 1, p.etap)) end })
		elseif p then
			table.insert(a, { tekst = "DREAM", kolor = U.K.fiol, fn = function() Hud.schowajWynik(); Sen.zasnij() end })
		end
		table.insert(a, { tekst = "HOME", kolor = U.K.nieb, fn = function() Hud.naDom() end })
	else
		local ruch, ile = nil, 0
		if p then ruch, ile = R.najlepszyRuch(p, porazki, w.postep) end
		local q = ruch and RUCHY[ruch]
		if q then
			if q.rada then w.ruch = { tekst = q.rada, ikona = q.ikona } end
			table.insert(a, { tekst = q.tekst, pod = string.format(q.pod, ile), kolor = q.kolor, fn = function() Hud.naDom(); task.wait(0.2); U.otworz(q.okno, if ruch == "pudlo" then ile else nil) end })
		else
			w.ruch = { tekst = "NEED MORE FISH? SMASH AN EASIER BASE AGAIN!", ikona = "ryba" }
		end
		-- prawie się udało albo nie ma czego kupić: duży przycisk to TRY AGAIN
		table.insert(a, if q and w.postep <= 0.8 then 2 else 1, { tekst = "TRY AGAIN", kolor = U.K.ziel, fn = function() bitwa(w.etap) end })
		table.insert(a, { tekst = "HOME", kolor = U.K.szary, fn = function() Hud.naDom() end })
	end
	Hud.ustaw("wynik")
	Hud.pokazWynik(w, a)
	-- po fanfarze wraca muzyka, żeby ekran wyniku nie był niemy
	task.delay(if w.wygrana then 3.4 else 1.6, function() if Hud.tryb == "wynik" then Dz.muzyka("dom") end end)
end
-- po wygranej kamera staje przed kotami, a one tańczą
local function kadrWygranej(t)
	local h = Boh.moj
	if not h or not h.poz then return end
	local s = V3(t.x0, 0, -(D.TOR.baza - 2))
	h.ko, h.obrot = false, CFrame.identity
	Ruch.sus(s, h, function()
		h.klip = "wiwat"
		E.pyl("fala", s + V3(0, 0.4, 0), { skala = 0.8 })
		Dz.graj("laduj")
	end)
	t.armia:szereg(s.X, s.Z, os.clock())
	local u = 0
	K.ustaw("scena", function(dt)
		u += dt
		local a = math.sin(u * 0.45) * 0.42
		local bl = 1 - math.exp(-u * 3)
		local od = 27 - 12.5 * bl
		local poz = s + V3(math.sin(a) * od, 6.2, -math.cos(a) * od)
		return CFrame.lookAt(poz, s + V3(0, 2 - 3.6 * bl, 0)), 62
	end)
end
local paryTeraz = {} -- pary pokazane w tej walce: baner raz na bitwę
local function podepnij(t)
	t:naWiesc(function(co, x, y)
		if co == "start" then
			mojOpis = x
			Sen.zamknij()
			local o, pietro = D.opis(x.etap), D.pietro(x.etap)
			if not pietro or pietro % 5 == 1 then table.clear(paryTeraz) end -- we śnie te same pary przypominamy co pięć pięter
			Hud.schowajWynik()
			if Boh.moj then Boh.moj.klip, Boh.moj.obrot = nil, nil end
			Hud.nowaBitwa(x)
			Hud.ustaw("walka")
			Dom.brama(G.tor, false)
			K.boss, K.wyzej = 0, 0
			K.ustaw("walka")
			Hud.blysk(if pietro then hex("#C9A2FF") else Color3.new(1, 1, 1), 0.3, 0.7)
			local sw = Pokoje.dla(x.etap, true)
			Dz.muzyka(if o.boss then "boss" elseif pietro then "noc" else sw.muzyka)
			Dz.graj("gwizdek")
			if o.boss then
				local imie = D.imieBossa(o.boss)
				Hud.boss(imie, o.boss)
				Hud.duzy(imie, { roz = 92, kolor = hex("#FF6B81"), pod = if pietro then "BOSS ON FLOOR " .. pietro else "BOSS", czas = 1.9, y = 0.42, od = 3 })
				K.wstrzasnij(1, 0.5)
				Dz.graj("ryk")
				if D.jak(o.boss) == "krol" then K.boss = 0.6 end
			elseif pietro then
				Hud.duzy("FLOOR " .. pietro, { roz = 96, kolor = hex("#D9BCFF"), czas = 0.8, y = 0.42 })
			else
				Hud.duzy("CHARGE!", { roz = 96, kolor = hex("#FFE46B"), czas = 0.8, y = 0.42 })
				if x.zloty then
					task.delay(1.1, function() if Hud.tryb == "walka" then Hud.komunikat("GOLDEN TIN! RUN AND GRAB IT!", hex("#FFE46B"), 4, "puszka"); Dz.graj("szczescie", { glosnosc = 0.6 }) end end)
				elseif o.trik and G.p and G.p.rekord < x.etap then
					task.delay(1.4, function() if Hud.tryb == "walka" then Hud.komunikat("NEW: " .. string.upper(D.budynki[o.trik].nazwa) .. "! " .. (D.budynki[o.trik].trik or ""), hex("#FFE46B"), 4, if U.jestIkona(o.trik) then o.trik else nil) end end)
				end
			end
		elseif co == "czeka" then
			mojOpis = x
			if Boh.moj and not Swiat.trwa then Boh.moj.klip, Boh.moj.obrot = nil, nil end
			domowo(x.etap)
		elseif co == "pietro" then
			Ruch.przerwij()
			if t.graty then t.graty:koniec() end
			Sen.pietro(t, x)
		elseif co == "wynik" then
			Ruch.przerwij()
			if t.graty then t.graty:koniec() end
			Hud.bezBanerow()
			E.bezNapisow()
			if x.wygrana then Hud.pelny(); Hud.kino(true) end
			Dz.muzyka(nil)
			if x.wygrana then
				-- boss pęka na raty przez 1,15 s: kamera czeka na jego koniec, a baner wchodzi razem z wybuchem
				task.wait(if x.boss then 1.12 else 0.55)
				Dz.graj("wygrana")
				Dz.graj("tlum")
				Hud.duzy(if x.boss then "BOSS DOWN!" else "SMASHED!", { roz = 96, kolor = hex("#FFE46B"), pod = if x.boss then Baza.KONIEC[x.boss] else nil, czas = 1.3, y = 0.42, od = 3 })
				K.wstrzasnij(1.4, 0.4)
				local q = t:poz(D.TOR.baza - 6, 0, 10)
				for i = 0, 3 do task.delay(i * 0.22, function() E.pyl("gwiazdozbior", q + V3((i - 1.5) * 9, 4, 6), { kolor = Color3.fromHSV(i * 0.23, 0.6, 1) }) end) end
				task.wait(if x.boss then 1.5 else 0.6)
				if Hud.tryb == "walka" then
					Hud.ustaw("wynik")
					kadrWygranej(t)
					local h = Boh.moj
					for i = 0, 7 do
						task.delay(0.15 + i * 0.32, function()
							if K.tryb == "scena" and h and h.poz then E.pyl("gwiazdozbior", h.poz + V3((i % 4 - 1.5) * 7, 6 + i % 3 * 2, 5), { kolor = Color3.fromHSV(i * 0.13 % 1, 0.6, 1), ile = 0.7 }); Dz.graj("pop", { tempo = 0.8 + i * 0.08 }) end
						end)
					end
				end
				task.wait(1.35)
			else
				Dz.graj("przegrana")
				Hud.duzy(if x.sen then "YOU WOKE UP!" elseif x.postep > 0.8 then "SO CLOSE!" else "TIME'S UP!", { roz = 90, kolor = hex("#C9B6FF"), czas = 1.2, y = 0.42 })
				task.wait(1.3)
			end
			if (Hud.tryb == "walka" or Hud.tryb == "wynik") and t.faza == "koniec" then pokazWynik(x) end
		elseif co == "koniec" and x then
			-- ostatni cios w zwolnionym tempie: najpierw wybuch, potem świat staje
			task.delay(0.1, function() wolno = 0.5; K.kop(-6) end)
		elseif co == "chaos" then
			if Wstep.trwa then return end
			Hud.komunikat("TOTAL CHAOS! +15% FISH!", hex("#8CE8FF"), 3, "ryba")
			Dz.graj("tlum")
		elseif co == "jackpot" then
			Hud.duzy("JACKPOT!", { roz = 104, kolor = hex("#FFE46B"), pod = "+" .. R.skrot(x * (if G.p then R.mnoznikRybek(G.p) else 1)) .. " FISH", czas = 1.6, y = 0.42, od = 3.4 })
			Hud.blysk(hex("#FFE46B"), 0.45, 0.6)
			K.wstrzasnij(1.5, 0.4)
			Dz.graj("kasa")
			Dz.graj("fanfara2")
			wolno = 0.16
		elseif co == "szal" then
			Hud.duzy("ZOOMIES!!!", { roz = 92, kolor = hex("#FF9ECF"), czas = 0.8, y = 0.42, od = 3, obrot = -4 })
			Hud.blysk(hex("#FF9ECF"), 0.4, 0.5)
		elseif co == "runelo" then
			wolno = math.max(wolno, 0.07)
		elseif co == "rzad" then
			-- przed armią stoi teraz mały boss: kto to i kogo na niego wysłać
			for _, q in (mojOpis and mojOpis.budynki) or {} do if q.mini and q.rzad == x then Hud.maly(q) end end
		elseif co == "mega" then
			K.kop(4)
			megaMow += 1
			if G.p and (G.p.wygrane or 0) < 6 and y == 1 and megaMow <= 2 then Hud.komunikat("3 SAME CATS = 1 MEGA CAT!", hex("#FFE46B"), 3, "i_mega") end
		elseif co == "para" then
			local q = D.pary[x]
			local znane = G.p and G.p.pary and G.p.pary[tostring(x)]
			-- znaną parę baner przypomina tylko na początku gry; potem widać ją po sercach nad kotami
			if not paryTeraz[x] then paryTeraz[x] = true; if not znane or (G.p and (G.p.wygrane or 0) < 12) then Hud.para(x, not znane) end end
		elseif co == "ko" and x == ja.UserId then
			Hud.czerwien(0.42)
			Dz.graj("kotpada")
		end
	end)
end

------------------------------------------------------------------ otwieranie pudeł
P.pokazLosowanie = function(w, o) task.spawn(O.pokaz, w, o) end
O.naStart = function()
	Naj.zamknij()
	Hud.ustaw("nic")
	Hud.palec(nil)
	Dz.scisz(true)
end
O.naKoniec = function()
	Dz.scisz(false)
	if Hud.tryb == "nic" then
		K.ustaw("dom")
		Hud.ustaw("dom")
	end
	Dom.radosc(G.tor)
end
-- „otwórz jeszcze raz”: cena następnego otwarcia albo nic, gdy brakuje rybek
O.mozna = function(nr, ile)
	if nr == "polka" then
		local koszt = math.max(0, ile - (G.p.pchniecia or 0)) * Bitwa.cenaPolki(G.p.rekord)
		return if G.p.rybki < koszt then nil elseif koszt == 0 then "FREE" else R.skrot(koszt) .. " FISH"
	end
	local p, s = G.p, D.skrzynki[nr]
	if not p or not s then return nil end
	local c = math.max(0, ile - (p.darmowe[s.id] or 0)) * s.cena
	if p.rybki < c then return nil end
	return if c == 0 then "FREE" else R.skrot(c) .. " FISH"
end
O.nastepne = function(nr, ile)
	if nr == "polka" then
		local q = G.prosba("polka", ile)
		return if q and q.rzeczy then q else nil
	end
	local w = G.prosba("otworz", nr, ile)
	return if w and w.koty then w else nil
end
P.poUlepszeniu = function(id)
	local q = tory[G.tor]
	local z = V3(G.x0, 1, 24)
	E.pyl("zloto", z, { skala = 2 })
	if (G.p.krok or 1) < 5 then G.prosba("krok", 5) end
	Dom.radosc(G.tor)
	return q
end
P.poZyciu = function(nr: number)
	U.zamknij(true)
	Hud.palec(nil)
	local c = Players.LocalPlayer.Character
	task.spawn(Swiat.noweZycie, nr, Boh.moj, c and c:FindFirstChild("HumanoidRootPart"), function()
		domowo()
		Dom.radosc(G.tor)
	end)
end

------------------------------------------------------------------ sterowanie (Input Action System)
local ostCios = 0
local function cios()
	if Hud.tryb ~= "walka" or U.otwarte then return end
	local h = Boh.moj
	local t = os.clock()
	if not h or h.ko or Ruch.leci or t - ostCios < 0.16 then return end
	ostCios = t
	-- cel za daleko na pazury: kot skacze prosto na niego
	local tq = tory[G.tor]
	if h.poz and tq and tq.baza and tq.faza == "trwa" and not tq.armia:potworObok(h.poz, D.BOHATER.zasieg + 2) then
		local x, o = tq.baza:najblizszy(h.poz)
		if x and o >= D.BOHATER.zasieg and Ruch.skocz(x.poz, o, h, function(z)
			Boh.zamach(h, true)
			if Wstep.trwa then Wstep.skok() else G.akcja("skok") end
			E.pyl("pazur", z:Lerp(x.poz, 0.5) + V3(0, 3, 0), { skala = 1.8 })
			E.pyl("fala", V3(z.X, 0.4, z.Z), { skala = 0.9 })
			K.wstrzasnij(0.9, 0.18)
			K.kop(4)
			Dz.graj("runiecie", { tempo = 1.5, glosnosc = 0.5 })
			wolno = 0.06
		end) then
			Dz.graj("lapa", { tempo = 0.7 })
			K.kop(-3)
			return
		end
	end
	Boh.zamach(h, true)
	Dz.graj("lapa", { tempo = 0.95 + math.random() * 0.2 })
	if Wstep.trwa then Wstep.cios() else G.akcja("cios") end
	local q = tory[G.tor]
	if h.poz and q and q.baza then
		local x, o = q.baza:najblizszy(h.poz)
		local w = q.armia:potworObok(h.poz, D.BOHATER.zasieg + 2)
		if w or (x and o < D.BOHATER.zasieg) then
			local c = if w then V3(w.x, 2.5, w.z) else h.poz:Lerp(x.poz, 0.55) + V3(0, 2.5, 0)
			E.pyl("pazur", c)
			K.wstrzasnij(0.35, 0.1)
			wolno = 0.045
		end
	end
end
Boh.naCios = function(x, w)
	local h = Boh.moj
	if h and h.poz then E.pyl("pazur", (if w then V3(w.x, 2.5, w.z) elseif x then h.poz:Lerp(x.poz, 0.5) + V3(0, 2.5, 0) else h.poz + V3(0, 2, -3)), { skala = 0.8 }) end
end
local function wyslij(i: number)
	if Hud.tryb ~= "walka" or Wstep.trwa then return end
	local q = tory[G.tor]
	local k = mojOpis and mojOpis.talia[i]
	if not k or not q or not q.m then return end
	local ok = q.m.energia >= D.koty[k.id].koszt
	Hud.podskocz(i, ok, #q.m.koty >= q.m.limit)
	if ok then G.akcja("wyslij", i) else Dz.graj("odmowa", { co = 0.3, glosnosc = 0.6 }) end
end
local function szal()
	if Hud.tryb ~= "walka" then return end
	if Wstep.trwa then Wstep.szal(); return end
	local q = tory[G.tor]
	if q and q.m and q.m.szal >= 100 then G.akcja("szal") end
end
local kontekst = Instance.new("InputContext")
kontekst.Name = "ArmiaWalka"
local function akcja(nazwa: string, klawisze, fn)
	local a = Instance.new("InputAction")
	a.Name, a.Type = nazwa, Enum.InputActionType.Bool
	for _, k in klawisze do
		local w = Instance.new("InputBinding")
		if typeof(k) == "Instance" then w.UIButton = k else w.KeyCode = k end
		w.Parent = a
	end
	a.Parent = kontekst
	a.Pressed:Connect(fn)
	return a
end
local el = Hud.elementy()
akcja("Cios", { el.atak.b, Enum.KeyCode.MouseLeftButton, Enum.KeyCode.F, Enum.KeyCode.ButtonR2, Enum.KeyCode.ButtonX }, cios)
akcja("Szal", { el.szal.b, Enum.KeyCode.Q, Enum.KeyCode.ButtonY }, szal)
local LICZBY = { { Enum.KeyCode.One, Enum.KeyCode.DPadLeft }, { Enum.KeyCode.Two, Enum.KeyCode.DPadUp }, { Enum.KeyCode.Three, Enum.KeyCode.DPadRight }, { Enum.KeyCode.Four, Enum.KeyCode.DPadDown }, { Enum.KeyCode.Five, Enum.KeyCode.ButtonL1 } }
local kartyAkcje = {}
for i, l in LICZBY do kartyAkcje[i] = akcja("Kot" .. i, l, function() wyslij(i) end) end
kontekst.Parent = ja
Hud.naKarty = function(karty)
	for i, k in karty do
		local a = kartyAkcje[i]
		local w = a:FindFirstChild("karta")
		if w then w:Destroy() end
		w = Instance.new("InputBinding")
		w.Name, w.UIButton = "karta", k.f
		w.Parent = a
	end
end
-- domowe skróty: E/spacja nie są potrzebne, pad otwiera walkę przyciskiem A z zaznaczonego guzika

------------------------------------------------------------------ zdarzenia z serwera
G.Migawka.OnClientEvent:Connect(function(u)
	local m = S.dekoduj(u)
	if Wstep.trwa and m.tor == G.tor then return end
	local t = tory[m.tor]
	if not t then return end
	t:migawka(m)
	if m.tor == G.tor and t.faza == "trwa" and t.baza then
		local bh
		local o = mojOpis and D.opis(mojOpis.etap)
		if o and o.boss then
			local s, ile = 0, 0
			for _, x in m.budynki do
				local q = t.baza.po[x.id]
				if q and q.typ == o.boss then s += x.hp; ile += 1 end
			end
			bh = if ile > 0 then s / ile else 0
			if D.jak(o.boss) == "krol" then
				local blisko = m.rzad >= 2
				K.boss += ((if blisko then 1 else 0.5) - K.boss) * 0.08
				K.wyzej += ((if blisko then 6 else 0) - K.wyzej) * 0.08
			end
		end
		Hud.migawka(m, mojOpis, bh)
	end
end)
G.Ogloszenie.OnClientEvent:Connect(function(x)
	if x.typ == "rzuty" or x.typ == "krolT" or x.typ == "krolN" then Naj.wiesc(x)
	elseif x.typ == "rybka" then Wy.rybka(x)
	elseif x.typ == "zlapana" then Wy.zlapana(x)
	elseif (x.typ == "kot" or x.typ == "przedmiot") and (O.trwa or x.kto == ja.DisplayName) then
		return -- swoje trafienie gracz widzi na scenie, a cudze nie może zasłaniać jego pudła
	elseif x.typ == "kot" then
		local k = D.koty[x.kot]
		local r = D.rzadkosci[k.rzadkosc]
		Hud.komunikat(x.kto .. " got " .. (if x.war == 3 then "RAINBOW " elseif x.war == 2 then "GOLDEN " else "") .. k.nazwa .. "!  1 in " .. R.skrot(x.szansa), hex(r.napis or r.kolor), 5, "kot_" .. x.kot)
	elseif x.typ == "przedmiot" then
		for _, q in D.przedmioty do if q.id == x.id then Hud.komunikat(x.kto .. " found " .. q.nazwa .. "!  1 in " .. x.szansa, hex(D.rzadkosci[q.rzadkosc].napis or D.rzadkosci[q.rzadkosc].kolor), 5, if q.id == "laser" then "laserek" else q.id) end end
	elseif x.typ == "swiat" then
		if x.kto ~= ja.DisplayName and D.SWIATY[x.nr] then Hud.komunikat(x.kto .. " reached " .. D.SWIATY[x.nr].nazwa .. "!", hex("#8CE8FF"), 5, "i_gwiazda") end
	elseif x.typ == "zycie" then
		if x.uid ~= ja.UserId then Hud.komunikat(x.kto .. " reached LIFE " .. x.ile .. " OF 9!", hex("#FFE46B"), 5, "i_zycie") end
	elseif x.typ == "serwer" then
		Dz.graj("fanfara3")
		Hud.duzy("SERVER LUCK x2!", { roz = 84, kolor = hex("#9CF58C"), pod = "THANKS TO " .. string.upper(x.kto), czas = 3, y = 0.3 })
	end
end)

------------------------------------------------------------------ podpowiedzi pierwszych minut
local function podpowiedz()
	local p = G.p
	if not p or Hud.tryb ~= "dom" or U.otwarte or O.trwa or Wstep.trwa then Hud.palec(nil); return end
	local krok = p.krok or 1
	local wolne = 0
	for _, x in p.darmowe do wolne += x end
	if p.rekord == 0 then Hud.palec("start")
	elseif wolne > 0 and p.rekord <= 3 then Hud.palec("pudla")
	elseif krok < 5 then
		local stac = false
		for _, u in D.ulepszenia do if p.rybki >= R.cenaUlepszenia(u.id, R.lvl(p, u.id)) then stac = true end end
		Hud.palec(if stac then "ulep" else "start")
	elseif p.rekord <= 2 then Hud.palec("start")
	elseif porazki >= 2 and R.mozeZycie(p) then Hud.palec("zycia") -- drugi raz ta sama ściana: łapa pokazuje dziewięć żyć
	else Hud.palec(nil) end
end

------------------------------------------------------------------ klatka
local lista, cele = E.listaP, E.listaC
local licznikK, sumaK = 0, 0
local stan = { klatki = 60, kroki = 0 }
local podT, smugaT = 0, 0
RunService:BindToRenderStep("Armia", Enum.RenderPriority.Camera.Value + 1, function(dt)
	dt = min(dt, 0.1)
	licznikK += 1
	sumaK += dt
	if sumaK >= 1 then
		stan.klatki = licznikK / sumaK
		licznikK, sumaK = 0, 0
		-- słaby telefon: mniej cząstek i napisów, zamiast mniej kotów
		E.jakosc = if stan.klatki < 28 then 0.35 elseif stan.klatki < 42 then 0.65 else 1
	end
	local teraz = os.clock()
	local d = dt
	if wolno > 0 then wolno -= dt; d = dt * 0.15 end
	E.podPaskiem = Hud.tryb == "walka"
	E.krok(d)
	Boh.krok(d, tory, lista, cele)
	for nr, t in tory do
		if nr == G.tor then t:krok(d, teraz, lista, cele)
		elseif abs(nr - G.tor) <= 2 then
			t.akum = (t.akum or 0) + dt
			if t.akum >= (if abs(nr - G.tor) == 1 then 0.033 else 0.066) then t:krok(t.akum, teraz, lista, cele); t.akum = 0 end
		end
	end
	Dom.cicho = O.trwa -- liczby zarobku nie wchodzą na scenę otwierania
	Dom.krok(dt, teraz, G.tor, lista, cele)
	Szt.krok(d, lista, cele)
	Pokoje.krok(dt, Boh.moj and Boh.moj.poz)
	Wy.krok(d, teraz, (Hud.tryb == "dom" or Hud.tryb == "walka" or Hud.tryb == "wynik") and not O.trwa and not Swiat.trwa and not Wstep.trwa, lista, cele)
	Naj.krok(dt, teraz, Hud.tryb == "dom" and not U.otwarte and not O.trwa and not Swiat.trwa and not Wstep.trwa, lista, cele)
	O.krok(dt)
	Hud.krok(dt, teraz)
	Sen.krok(dt, teraz)
	M.krok(teraz)
	E.przesun()
	local h = Boh.moj
	local mt = tory[G.tor]
	-- szał: smugi pędu mijają kamerę
	if mt and mt.armia.szal and h and h.poz then
		smugaT -= dt
		if smugaT <= 0 then
			smugaT = 0.035
			local bok = (if math.random() < 0.5 then -1 else 1) * (6 + math.random() * 16)
			E.pyl("ssanie", V3(h.poz.X + bok, 1.5 + math.random() * 13, h.poz.Z - 26 - math.random() * 14), { kier = V3(0, 0, 1), skala = 1.5, ile = 0.4 })
		end
	end
	if h and mt then Ruch.krok(dt, mt, h, Hud.tryb == "walka" and mt.faza == "trwa" and not Wstep.koniecRuchu, if mt.m then mt.m.hp else 1) end
	K.rzad = if mt and mt.baza then mt.baza:zywyRzad() else 999
	K.krok(dt, h and h.poz, G.x0)
	U.sterowanie(((Wstep.trwa and not Wstep.koniecRuchu) or Hud.tryb == "dom" or Hud.tryb == "walka") and not U.otwarte and not O.trwa and not Swiat.trwa)
	podT -= dt
	if podT <= 0 then
		podT = 0.3
		podpowiedz()
		if G.nowyZestaw and G.nowyZestaw() and Hud.tryb == "dom" and not U.otwarte and not O.trwa then
			G.nowyZestaw(true)
			Dz.graj("fanfara3")
			Hud.duzy("SET COMPLETE!", { roz = 96, kolor = hex("#FFE46B"), pod = "+10% FISH AND +5% CAT POWER, FOREVER", czas = 2.6, y = 0.33, od = 3.2 })
			Dom.radosc(G.tor)
		end
	end
end)
G.stanKlienta = stan

------------------------------------------------------------------ wejście do gry
local kolejka = {}
local gotowy = false
local zestawow -- ile pełnych zestawów kotów było ostatnio
local nowyZestaw = false
G.Zdarzenia.OnClientEvent:Connect(function(nr, l) if gotowy then obsluz(nr, l) else table.insert(kolejka, { nr, l }) end end)
G.naZmiane(function(p, pelna)
	if pelna then
		local z = R.komplety(p)
		if zestawow and z > zestawow then nowyZestaw = true end
		zestawow = z
		Dz.ustaw(p.ustaw.dzwiek ~= false, p.ustaw.muzyka ~= false)
		Ruch.sam = p.ustaw.bieg ~= false
		if mojOpis and tory[G.tor] and tory[G.tor].faza == "dom" and not Wstep.trwa then
			local l = {}
			for i, k in p.talia do local id, gw, war = R.rozbij(k); l[i] = { id = id, gw = gw, war = war } end
			Dom.koty(G.tor, l)
		end
	end
end)
G.nowyZestaw = function(kasuj: boolean?) local x = nowyZestaw; if kasuj then nowyZestaw = false end; return x end
while not G.p do task.wait(0.05) end
local w = G.prosba("gotowy")
while not w do task.wait(0.5); w = G.prosba("gotowy") end
G.tor, G.x0, G.losowaniaOk = w.tor, (w.tor - 4.5) * 64, w.losowaniaOk
while not (Boh.moj and Boh.moj.poz) do task.wait() end
for nr = 1, 8 do Dom.ustaw(nr, nil); tor(nr) end
podepnij(tor(G.tor))
-- najpierw to, co będzie widać od razu
do
	local l = {}
	for _, id in (if G.p.wstep then { "hero" } else { "hero", "knight", "banana", "disco", "ninja", "wizard", "box" }) do for _, n in M.nazwyKota("koty", id) do table.insert(l, n) end end
	for _, id in { "krol", "butelka", "laser", "baza" } do for _, n in M.nazwyKota("rzeczy", id) do table.insert(l, n) end end
	local gotowe = false
	local kuchnia = workspace:FindFirstChild("Kuchnia")
	task.spawn(function()
		M.wczytaj(l, if kuchnia then { kuchnia } else {}, function(i, z) gui:SetAttribute("ArmiaPostep", i / math.max(1, z)) end)
		gotowe = true
	end)
	-- na wolnym łączu najwyżej 10 sekund; pasek na ekranie ładowania pokazuje, że coś się dzieje
	local t0 = os.clock()
	while not gotowe and os.clock() - t0 < 10 do task.wait() end
end
local mojStart
for _, o in w.tory do
	if o.tor == G.tor then mojStart = o else obsluz(o.tor, { { if o.faza == "trwa" then "start" else "czeka", o } }) end
end
gotowy = true
for _, q in kolejka do
	if q[1] == G.tor then
		for _, z in q[2] do if z[1] == "czeka" then mojStart = z[2] end end
	else obsluz(q[1], q[2]) end
end
gui:SetAttribute("ArmiaGotowa", true)
if not G.p.wstep then
	local ok, blad = pcall(function() return Wstep.graj(tor(G.tor)) end)
	if not ok then warn("[wstep]", blad); Wstep.trwa = false; Hud.prosto(false) end
	obsluz(G.tor, czekajace or { { "czeka", mojStart } })
	Hud.ustaw("nic")
	Dz.muzyka("dom")
	Hud.duzy("GET THEM BACK!", { roz = 92, kolor = hex("#FFE46B"), pod = "OPEN YOUR FIRST BOX", czas = 2.1, y = 0.2, od = 3 })
	local zabierz = Wstep.pudlo(G.x0, Boh.moj)
	task.delay(3.4, zabierz)
	G.prosba("wstep")
	task.wait(2.2)
	local q = G.prosba("otworz", 1, 1)
	if q and q.koty then P.pokazLosowanie(q, { nr = 1, ile = 1, pierwsze = true }) else domowo() end
else
	obsluz(G.tor, { { "czeka", mojStart } })
	if w.sen and w.sen.rybki > 0 then
		task.wait(0.6)
		Dz.graj("kasa")
		Hud.duzy("+" .. R.skrot(w.sen.rybki), { roz = 110, kolor = hex("#FFE46B"), pod = "FISH FROM YOUR NAPPING CATS", czas = 3, y = 0.34 })
		E.rybki(V3(G.x0, 6, 10), 14, function() return Boh.moj and Boh.moj.poz end)
		task.wait(3)
	end
	if G.p.dzien.data < G.p.dzis and G.p.rekord >= 1 and Hud.tryb == "dom" and not U.otwarte then U.otworz("nagrody") end
end
if w.zapis == false then
	task.spawn(function()
		while Hud.tryb ~= "dom" do task.wait(0.5) end
		Hud.komunikat("Saving is off right now. Progress may not be kept.", hex("#FF8FA0"), 8)
	end)
end
task.spawn(function()
	while true do
		Dom.ranking(G.prosba("ranking") or {})
		task.wait(90)
	end
end)
-- reszta modeli dociąga się w tle, żeby nic nie wskakiwało w kadr
task.spawn(function()
	pcall(function()
		local l = {}
		for _, x in Zas.ikony do table.insert(l, x) end
		for _, x in { Zas.ui_okno, Zas.ui_guziki, Zas.ui_karty } do table.insert(l, x) end
		game:GetService("ContentProvider"):PreloadAsync(l)
	end)
	-- najpierw najlepsze pudło gracza i jego koty: to je otworzy jako pierwsze; pudeł daleko przed nim wcale nie ruszamy
	local gotowe = {}
	local function pudla()
		local naj = 1
		for i = 1, #D.skrzynki do if R.odblokowana(G.p, i) then naj = i end end
		for i = min(naj + 1, #D.skrzynki), 1, -1 do
			local s = D.skrzynki[if i == naj + 1 then naj elseif i == naj and naj < #D.skrzynki then naj + 1 else i]
			if not gotowe[s.id] then
				gotowe[s.id] = true
				M.wczytaj(M.nazwyKota(if M.dane.rzeczy[s.id] then "rzeczy" else "kuchnia", s.id))
				for _, q in s.koty do M.wczytaj(M.nazwyKota("koty", q.kot)) end
			end
		end
	end
	pudla()
	for _, id in { "karton", "klebek", "klebek2", "kurz", "puszka", "duck", "ryba", "zabawki", "robot", "sejf", "korona", "bomba", "wanienka", "kosmos", "lodowka", "donica", "konewka_o", "transporterek" } do
		M.wczytaj(M.nazwyKota(if M.dane.rzeczy[id] then "rzeczy" else "kuchnia", id))
	end
	Pokoje.nastepny(G.p.rekord)
	task.wait(3)
	-- przedmioty z półki i kubek
	local l = { "u_kubek_Rzecz", "u_zegar_Rzecz" }
	for _, x in D.przedmioty do table.insert(l, "r_" .. U.ikonaRzeczy(x.id) .. "_Rzecz") end
	M.wczytaj(l)
	while true do task.wait(5); pudla() end
end)

------------------------------------------------------------------ próby w Studio (w grze tego nie ma)
if RunService:IsStudio() then
	local f = Instance.new("BindableFunction")
	f.Name = "ArmiaProba"
	f.OnInvoke = function(co, a, b, c)
		if co == "losuj" then -- a = nr pudła, b = { { kot, odmiana } }
			local l = {}
			for i, x in b do l[i] = { kot = x[1], war = x[2] or 1, nowy = x[4] == nil, ile = x[4], gw = x[5], szansa = D.koty[x[1]].szansa * D.odmiany[x[2] or 1].szansa, x5 = x[3] == true } end
			U.zamknij(true)
			P.pokazLosowanie({ pudlo = a, koty = l, ksiega = 7, licznik = 7 }, { nr = a, ile = #l, auto = c == true })
		elseif co == "polka" then -- a = { { przedmiot, nowy?, poziom? } }
			local l = {}
			for i, x in a do local d = U.rzeczP(x[1]); l[i] = { rzecz = x[1], nowy = x[2] ~= false, lvl = x[3] or 1, moc = d.moc * (1 + 0.1 * ((x[3] or 1) - 1)), szansa = d.szansa, w = i == 1 } end
			U.zamknij(true)
			P.pokazLosowanie({ polka = true, rzeczy = l }, { nr = "polka", ile = #l })
		elseif co == "dotknij" then O.dotknij()
		elseif co == "okno" then U.zamknij(true); if a then U.otworz(a, b, c) end
		elseif co == "bitwa" then task.spawn(bitwa, a)
		elseif co == "dom" then task.spawn(Hud.naDom)
		elseif co == "sen" then task.spawn(Sen.zasnij)
		elseif co == "moc" then Sen.wybierz(a or 1)
		elseif co == "stan" then
			local h, q = Boh.moj, tory[G.tor]
			return { tryb = Hud.tryb, okno = U.otwarte and U.otwarte.nazwa, wstep = Wstep.trwa, losuje = O.trwa, klatki = math.floor(stan.klatki + 0.5), p = h and h.poz and -h.poz.Z, faza = q and q.faza, koty = q and q.m and #q.m.koty, postep = q and q.m and q.m.postep, czas = q and q.m and q.m.czas, hp = q and q.m and q.m.hp, energia = q and q.m and q.m.energia, rybki = G.p.rybki, etap = G.p.etap, rekord = G.p.rekord }
		end
		return true
	end
	f.Parent = gui
end
