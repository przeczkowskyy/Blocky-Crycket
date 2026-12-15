--[[
	PopisWyklucia — popis peta zaraz po wykluciu z jajka (Paweł 15.12.2026: „PET wykonuje popis po wykluciu się z jajka
	jako animacja”). ModuleScript w Workspace/PetyProba/Moduly; woła go scenka wyklucia. Tylko obraz u gracza.
	Pet zeskakuje ze skorupy na ziemię i robi swój klip: „popis” z efektami motywu (epicki, legendarny) albo „psota”
	bez efektów (reszta). Potem stoi w spoczynku, a efekty dogasają.

		local p = Popis.nowy({ u = uchwyt, pet = id, ziemia = CFrame, skad = CFrame?, bezEfektow = bool?, naUderzenie = fn? })
			u       uchwyt RigPetow (zbuduj albo uchwyt) — jego skala musi być skalą modelu w tej chwili
			ziemia  punkt na ziemi pod petem; przód peta = LookVector
			skad    skąd zeskakuje (punkt pod łapami w skorupie); bez niego pet od razu stoi na ziemi
			bezEfektow   sam klip, bez cząstek i części (kilka petów naraz przy ×2 i ×3)
			naUderzenie  wołane raz w szczycie popisu: wstrząs kamery i dźwięk robi scenka
		nowy() wraca od razu; scenkę można przerwać w dowolnej chwili (przestać wołać krok, zgas, schować model).
		p.czas          ile s trwa całość (zeskok, klip, dogasanie) — tyle ma czekać scenka
		p.uderzenieOd   s od startu do szczytu popisu (dźwięk, wstrząs kamery) albo nil u peta bez popisu
		p.dymek, p.dymek2, p.dymek_kolor, p.dymek2_kolor   napisy popisu („ROAR!”, „mew”) albo nil — rysuje je scenka
		Popis.krok(p, dt)  co klatkę: ustawia peta, klip i efekty (scenka nie woła wtedy Rig.krok ani PivotTo);
		                   zwraca "zeskok" | "popis" | "koniec"; po "koniec" można wołać dalej — pet oddycha w spoczynku
		Popis.zgas(p)      chowa efekty (na przykład przed schowaniem peta; znikają też razem z modelem)
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local P = {}
local Rig = require(script.Parent:WaitForChild("RigPetow"))
local Efekty = require(script.Parent:WaitForChild("EfektyPetow"))
local D = require(script.Parent:WaitForChild("DanePetow"))

local ZESKOK_S = 0.5
local LADOWANIE_S = 0.18 -- chwila na ziemi, zanim zacznie klip
local DOGASANIE_S = { popis = 1.7, psota = 0.3 } -- popis: kryształy, liście i woda chowają się ok. 2 s po uderzeniu

function P.nowy(w)
	local u = w.u
	local ER = D.efekty_rzadkosci
	local wl = (type(ER) == "table" and type(ER.pety) == "table" and ER.pety[w.pet]) or {}
	local klipy = u.dane.klipy
	local klip = if klipy.popis then "popis" elseif klipy.psota then "psota" else "radosc"
	local p = { u = u, ziemia = w.ziemia, skad = w.skad, klip = klip, t = 0, zagrany = false, uderzyl = -math.huge,
		H = (u.dane.wysokosc or 2.4) * u.skala, motyw = nil, uderzenieOd = nil, naUderzenie = w.naUderzenie,
		dymek = wl.dymek, dymek2 = wl.dymek2, dymek_kolor = wl.dymek_kolor, dymek2_kolor = wl.dymek2_kolor }
	p.start = if w.skad then ZESKOK_S + LADOWANIE_S else 0
	local dl = Rig.dlugosc(u.dane, klip)
	p.czas = p.start + dl + (DOGASANIE_S[klip] or 0.3)
	if klip == "popis" then
		p.uderzenieOd = p.start + (wl.uderzenie or 0.5) * dl
		if not w.bezEfektow then
			p.motyw = Efekty.nowy(wl.motyw, u, p.H)
		end
	end
	Rig.graj(u, "spoczynek")
	P.krok(p, 0)
	return p
end

function P.krok(p, dt: number): string
	p.t += dt
	local u, t = p.u, p.t
	local cf = p.ziemia
	local faza = if t < p.czas then "popis" else "koniec"
	if p.skad and t < ZESKOK_S then
		-- łuk: w górę i w dół, po drodze obraca się do przodu ziemi
		faza = "zeskok"
		local x = t / ZESKOK_S
		cf = p.skad:Lerp(p.ziemia, x) + Vector3.new(0, 4 * x * (1 - x) * 0.55 * p.H, 0)
	end
	if not p.zagrany and t >= p.start then
		p.zagrany = true
		Rig.graj(u, p.klip, 1, "spoczynek")
		Rig.krok(u, t - p.start)
	else
		Rig.krok(u, dt)
	end
	Rig.ustaw(u, cf)
	local teraz = os.clock()
	local przed = nil
	if p.uderzenieOd and p.zagrany and p.uderzyl < 0 then
		przed = p.uderzenieOd - t
		if przed <= 0 then
			p.uderzyl, przed = teraz, nil
			if p.naUderzenie then
				task.spawn(p.naUderzenie)
			end
		end
	end
	if p.motyw then
		Efekty.krok(p.motyw, { teraz = teraz, ziemia = cf, od = teraz - p.uderzyl, przed = przed, chod = false })
	end
	return faza
end

function P.zgas(p)
	if p.motyw then
		Efekty.pokaz(p.motyw, false)
		p.motyw = nil
	end
end

return P
