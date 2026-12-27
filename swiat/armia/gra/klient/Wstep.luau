--!nonstrict
-- Kocia armia: pierwsze pół minuty. Bitwa liczona u gracza: naprawdę bije Króla, potem Król połyka całą armię i ucieka z nią do szafki.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local W = game:GetService("ReplicatedStorage"):WaitForChild("Armia")
local D, B, S = require(W:WaitForChild("Dane")), require(W:WaitForChild("Bitwa")), require(W:WaitForChild("Siec"))
local U = require(script.Parent.Ui)
local H = require(script.Parent.Hud)
local K = require(script.Parent.Kamera)
local E = require(script.Parent.Efekty)
local M = require(script.Parent.Modele)
local Dz = require(script.Parent.Dzwiek)
local I = { trwa = false }
local V3, CF, min = Vector3.new, CFrame.new, math.min
local hex = Color3.fromHex
local uid = Players.LocalPlayer.UserId
-- te koty gracz zobaczy, straci i będzie chciał odzyskać
local ARMIA = { "knight", "banana", "disco", "ninja", "wizard", "box", "sushi", "plane", "chef", "cactus", "yarn", "astro", "bucket", "sock", "umbrella" }
local b, ost = nil, 0

function I.cios()
	local t = os.clock()
	if not b or t - ost < 0.15 then return end
	ost = t
	if b:cios(uid) > 0 then b.bohaterowie[uid].cd = D.BOHATER.tempo end
end
function I.skok()
	if b and b:cios(uid, 3) > 0 then b.bohaterowie[uid].cd = D.BOHATER.tempo end
end
function I.szal() if b then b:szalStart() end end

local function postaw(tor, z)
	local c = Players.LocalPlayer.Character
	if not c then return end
	c:PivotTo(CF(tor.x0, 3, z))
	local h = c:FindFirstChild("HumanoidRootPart")
	if h then h.AssemblyLinearVelocity = Vector3.zero end
end
local function predkosc(v)
	local c = Players.LocalPlayer.Character
	local h = c and c:FindFirstChildOfClass("Humanoid")
	if h then h.WalkSpeed = v end
end

-- kamera odjeżdża od Króla płynnie i podnosi wzrok na jego twarz
local function oddal(cel: number, wyzej: number)
	task.spawn(function()
		local od, odW, t0 = K.boss, K.wyzej, os.clock()
		while os.clock() - t0 < 0.7 and I.trwa do
			local u = (os.clock() - t0) / 0.7
			K.boss, K.wyzej = od + (cel - od) * u, odW + (wyzej - odW) * u
			task.wait()
		end
	end)
end

-- odtwarza wstęp na podanym torze; wraca, gdy Król uciekł
function I.graj(tor)
	I.trwa, I.koniecRuchu = true, false
	local pomin = false
	b = B.nowa({ etap = 10, talia = { { id = "knight", gw = 0, war = 1 } }, sila = 1, limit = 30, regen = 0 })
	-- własne odległości i życie: pierwsza wieża pada po trzech sekundach, Król stoi blisko
	local krol
	b.razemHp = 0
	b.klasyT = {} -- wstęp jest prosty: bez ikon słabości
	for _, x in b.budynki do
		x.slaby = nil
		if x.typ == "krol" then krol = x; x.p, x.max, x.hp = 118, 120000, 120000; x.start, x.ft, x.cd = true, 999, 3.5
		else x.p, x.max, x.hp, x.sila = 48, 2600, 2600, 0 end
		b.razemHp += x.max
	end
	b.fala, b.czas = {}, 999
	-- graty zostają tylko tam, gdzie nie stoi wieża ani Król
	local ukryte = {}
	for i, g in b.graty do if math.abs(g.p - 48) < 11 or g.p > 100 then g.padl = true; ukryte[i] = true; b.gratow -= 1 end end
	b.zloty = nil
	for i, id in ARMIA do
		local rz = (i - 1) // 5
		local j = b:wstawKota({ id = id, gw = 0, war = if i == 3 then 2 else 1 }, 15 - rz * 4.5, ((i - 1) % 5 - 2) * 5)
		if j then j.hp, j.max, j.dmg = 1e9, 1e9, 230 end
	end
	local h = b:bohater(uid)
	h.max, h.hp, h.dmg = 1e9, 1e9, 1500
	local opis = { tor = tor.nr, uid = uid, nazwa = "", etap = 10, faza = "trwa", budynki = S.opis(b), ukryte = ukryte, talia = { { id = "knight", gw = 0, war = 1 } }, zycia = 0 }
	tor:zdarzenia({ { "start", opis } })
	b.zd = {}
	postaw(tor, -8)
	predkosc(26)
	H.nowaBitwa(opis)
	H.prosto(true)
	H.ustaw("walka")
	K.boss, K.wyzej = 0.3, 3
	K.ustaw("walka")
	Dz.muzyka("wstep")
	H.blysk(Color3.new(1, 1, 1), 0.6, 1)
	H.duzy("SMASH THE BASE!", { roz = 84, pod = if U.dotyk() then "TAP ATTACK!" else "CLICK TO ATTACK!", czas = 2.2, y = 0.26 })
	local e = H.elementy()
	local dalej = U.przycisk(e.atak.b.Parent, { size = UDim2.fromOffset(104, 50), pos = UDim2.fromOffset(16, 6), kolor = U.K.szary, tekst = "SKIP", roz = 24, fn = function() pomin = true end })

	local akum, t, etapik, tKrol, cd = 0, 0, 1, 0, 0
	local koniec = false
	local faza = "walka"
	while not koniec do
		local dt = min(0.1, RunService.Heartbeat:Wait())
		if pomin then break end
		akum += dt
		t += dt
		while akum >= 0.1 do
			akum -= 0.1
			local poz = tor:bohaterPoz()
			h.jest = false
			if poz then b:bohater(uid, -poz.Z, poz.X - tor.x0) end
			cd -= 0.1
			h.cd = (h.cd or 0) - 0.1
			if h.jest and h.cd <= 0 and faza == "walka" then h.cd = if b:cios(uid) > 0 then D.BOHATER.tempo else 0.05 end
			b:krok(0.1)
			tor:migawka(S.dekoduj(S.koduj(b, tor.nr, uid)))
			if #b.zd > 0 then tor:zdarzenia(b.zd); b.zd = {} end
			table.clear(b.traf)
			H.seria(b.seria, b.seriaT)
		end
		local hp = krol.hp / krol.max
		if etapik >= 2 then
			H.migawka({ postep = 0, czas = 99, energia = 0, koty = b.koty, limit = 30, rybki = 0, szalT = b.szalT, szal = b.szal, hp = 1, ko = 0, stop = false, seria = b.seria, seriaT = b.seriaT }, opis, hp)
		end
		if etapik == 1 and b.rzad >= 2 then
			etapik, tKrol = 2, t
			H.boss("VACUUM KING")
			Dz.graj("ryk")
			K.wstrzasnij(1.8, 0.8)
			K.kop(8)
			H.duzy("VACUUM KING", { roz = 100, kolor = hex("#FF6B81"), pod = "HIT HIM!", czas = 1.8, y = 0.62, od = 3 })
			oddal(0.5, 9)
		elseif etapik == 2 and hp < 0.8 then
			etapik = 3
			b.szal = 100
			e.szal.b.Visible = true
			H.duzy("ZOOMIES READY!", { roz = 66, kolor = hex("#FFE46B"), czas = 1.4, y = 0.66 })
		elseif etapik == 3 and b.szalT <= 0 and b.szal >= 100 and hp < 0.62 then
			b:szalStart()
		end
		if faza == "walka" and etapik >= 2 and (hp < 0.45 or t - tKrol > 17) then
			faza = "wdech"
			krol.faza, krol.ft = "wdech", 1.7
			b:zdarz("krol", "wdech", 1.7)
			b.szalT = 0
			I.koniecRuchu = true
			tor.armia.szal = false
			Dz.muzyka(nil)
			Dz.graj("narasta")
			H.duzy("OH NO...", { roz = 96, kolor = hex("#FF6B81"), czas = 1.7, y = 0.66 })
			H.czerwien(1)
			predkosc(9)
		elseif faza == "wdech" and krol.faza == "ssie" then
			faza = "ssie"
			krol.ft = 3.2
			K.wstrzasnij(1.3, 3)
			H.czerwien(1)
		elseif faza == "ssie" then
			-- nikt nie ucieka: im dłużej ssie, tym mocniej ciągnie
			for _, k in b.koty do
				if k.hp > 0 then
					if k.p > krol.p - 9 then k.p = krol.p - 9 end
					k.p += 26 * dt
					if krol.p - k.p < krol.r + 2 then k.hp = 0; b:zdarz("polkniety", k.id) end
				end
			end
			if #b.koty == 0 or krol.faza ~= "ssie" then koniec = true end
		end
	end
	dalej.b:Destroy()
	-- Król z pełnym brzuchem ucieka do ciemnej szafki
	local kr = tor.baza and tor.baza.krol
	if not pomin and kr then
		tor.armia:wyczysc()
		tor.baza:fazaKrola("wraca", 0)
		e.atak.b.Visible, e.szal.b.Visible = false, false
		Dz.graj("kaszel", { tempo = 0.7 })
		E.napis(kr.poz + V3(0, 30, 14), "BUUURP!", { waga = 5, kolor = hex("#B7F05A"), wielkosc = 74, czas = 1.5, wznos = 4, obrot = -6 })
		H.pasy(70, 0.4)
		local od, t0 = kr.cf0, os.clock()
		K.ustaw("scena", function()
			local z = kr.poz.Z
			return CFrame.lookAt(V3(tor.x0 - 14, 17, z + 62), V3(tor.x0 + 2, 17, z)), 60
		end)
		task.wait(1.1)
		H.duzy("HE ATE YOUR ARMY!", { roz = 78, kolor = hex("#FF6B81"), czas = 2.3, y = 0.22 })
		Dz.graj("ssie", { tempo = 1.3, glosnosc = 0.5 })
		t0 = os.clock()
		while os.clock() - t0 < 2 do
			local u = (os.clock() - t0) / 2
			kr.cf0 = CF(0, math.abs(math.sin(u * 22)) * 1.4, -170 * u * u) * od
			kr.poz = kr.cf0.Position
			if math.random() < 0.3 then E.pyl("kurz", kr.poz + V3((math.random() - 0.5) * 16, 1, 8), { skala = 1.6 }) end
			K.wstrzasnij(0.4, 0.1)
			task.wait()
		end
	end
	H.blysk(Color3.new(0, 0, 0), 0.7, 1)
	H.pasy(0, 0.3)
	H.boss(nil)
	e.atak.b.Visible = true
	H.prosto(false)
	H.ustaw("nic")
	K.boss, K.wyzej = 0, 0
	tor:zdarzenia({ { "pusty" } })
	postaw(tor, 30)
	predkosc(D.BOHATER.pred)
	b = nil
	I.trwa, I.koniecRuchu = false, false
	return pomin
end
-- kot został sam na dywanie; obok niego spada z góry pierwsze pudło i trzęsie się, dopóki ktoś go nie otworzy.
-- h = kot gracza (Bohaterowie). Zwraca funkcję, która zabiera pudło
function I.pudlo(x0: number, h)
	local w = M.rzecz("karton", 1.05, workspace)
	local x, z, obrot, jest, ladowanie = x0 + 8.4, 27, 0.5, true, false
	M.ustaw(w, CF(x, 60, z) * CFrame.Angles(0, obrot, 0))
	local u0 = 0
	K.ustaw("scena", function(dt)
		u0 += dt
		local bl = 1 - math.exp(-u0 * 1.4)
		return CFrame.lookAt(V3(x0 + 0.5 + bl * 1.2, 6.4 - bl * 0.8, 11 + bl * 2.4), V3(x0 + 3.6, 4.9, 29)), 45
	end)
	task.spawn(function()
		local t = 0
		Dz.graj("spada", { glosnosc = 0.7 })
		while jest do
			t += min(0.05, RunService.Heartbeat:Wait())
			local y, rz, rx = 0, 0, 0
			if t < 0.42 then
				local u = t / 0.42
				y, rz, rx = 52 * (1 - u * u), (1 - u) * 1.4, (1 - u) * 0.8
			else
				if not ladowanie then
					ladowanie = true
					K.wstrzasnij(1.5, 0.3)
					K.kop(5)
					Dz.graj("runiecie", { tempo = 1.1 })
					E.pyl("fala", V3(x, 0.5, z), { skala = 1.6, kolor = hex("#FFF3DC") })
					for i = 0, 5 do local a = i * 1.05; E.pyl("kurz", V3(x + math.cos(a) * 5, 1, z + math.sin(a) * 4), { skala = 1.3 }) end
					-- kot aż podskakuje
					if h then h.klip = "skok"; task.delay(0.5, function() h.klip = nil end) end
				end
				local q = t - 0.42
				if q < 0.34 then
					-- jedno odbicie
					local u = q / 0.34
					y, rz = 4.4 * 4 * u * (1 - u), math.sin(u * math.pi) * 0.16
				else
					-- coś w środku chce wyjść: trzy szarpnięcia i chwila ciszy
					local c = (q - 0.34) % 0.95
					local s = math.max(0, 1 - c / 0.55)
					y, rz, rx = math.abs(math.sin(c * 26)) * 0.7 * s, math.sin(c * 34) * 0.09 * s, math.sin(c * 21) * 0.05 * s
				end
			end
			M.ustaw(w, CF(x, y + 0.7, z) * CFrame.Angles(rx, obrot, rz)) -- (dywan ma grubość: niżej prześwituje przez wejście)
		end
		M.zniszcz(w)
	end)
	return function() jest = false end
end
return I
