--!nonstrict
-- Kocia armia: ruch własnego kota w walce. Gdy nikt nie steruje, kot sam biegnie za armią; ATTACK z daleka to skok z pazurami na cel.
local Players = game:GetService("Players")
local W = game:GetService("ReplicatedStorage"):WaitForChild("Armia")
local D = require(W:WaitForChild("Dane"))
local E = require(script.Parent.Efekty)
local ja = Players.LocalPlayer
local Q = { sam = true, leci = nil :: any }
local V3, CF, sin, pi, min, max, clamp = Vector3.new, CFrame.new, math.sin, math.pi, math.min, math.max, math.clamp
local SKOK_CO, SKOK_DALEKO = 1.05, 44

local ster: any -- sterowanie Robloxa (klawisze, gałka na telefonie, pad)
task.spawn(function()
	local pm = ja:WaitForChild("PlayerScripts"):WaitForChild("PlayerModule", 30)
	if pm then
		local ok, m = pcall(function() return (require(pm) :: any):GetControls() end)
		if ok then ster = m end
	end
end)
local bezruch, ostSkok, wraca = 9, -9, false

function Q.steruje(): boolean
	if not ster then return false end
	local ok, v = pcall(ster.GetMoveVector, ster)
	return ok and v ~= nil and v.X * v.X + v.Z * v.Z > 0.01
end
local function korpus(): BasePart?
	local c = ja.Character
	return c and c:FindFirstChild("HumanoidRootPart") :: BasePart?
end
function Q.gotowy(): boolean return not Q.leci and os.clock() - ostSkok >= SKOK_CO end
-- skok na punkt przy celu; poCo wołane przy lądowaniu
function Q.skocz(cel: Vector3, odl: number, h, poCo: (Vector3) -> ()): boolean
	local r = korpus()
	if not r or not Q.gotowy() or odl > SKOK_DALEKO then return false end
	local od = r.Position
	local k = V3(cel.X - od.X, 0, cel.Z - od.Z)
	if k.Magnitude < 1 then return false end
	k = k.Unit
	local daleko = max(2, odl - 3)
	ostSkok = os.clock()
	Q.leci = { t = 0, czas = 0.17 + daleko / 120, od = od, do_ = od + k * daleko, wys = 2.6 + daleko * 0.17, kier = CFrame.lookAt(Vector3.zero, k), po = poCo, h = h }
	h.klip = "skok"
	E.pyl("kurz", od - V3(0, 1.6, 0), { skala = 1.3 })
	return true
end
-- popisowy sus po wygranej, niezależny od walki
function Q.sus(do_: Vector3, h, poCo: () -> ())
	local r = korpus()
	if not r then poCo(); return end
	local od = r.Position
	Q.leci = { t = 0, czas = 0.5, od = od, do_ = V3(do_.X, od.Y, do_.Z), wys = 7, kier = CFrame.identity, po = poCo, h = h, zawsze = true }
	h.klip = "skok"
end
function Q.przerwij()
	if Q.leci then Q.leci.h.klip = nil; Q.leci = nil end
end

-- walka = trwa bitwa na własnym torze; hp = życie kota 0..1
function Q.krok(dt: number, tor, h, walka: boolean, hp: number)
	local r = korpus()
	local s = Q.leci
	if s then
		if not r or (not walka and not s.zawsze) or (h.ko and not s.zawsze) then Q.przerwij(); return end
		s.t += dt
		local u = min(1, s.t / s.czas)
		local p = s.od:Lerp(s.do_, u)
		r.CFrame = CF(p.X, s.od.Y + sin(u * pi) * s.wys, p.Z) * s.kier
		r.AssemblyLinearVelocity = Vector3.zero
		if u > 0.55 then h.klip = "spadanie" end
		if u >= 1 then
			h.klip = nil
			Q.leci = nil
			s.po(p)
		end
		return
	end
	if not walka or not r or not h or h.ko or not tor.baza then bezruch = 0.2; return end
	if Q.steruje() then bezruch = 0; return end
	bezruch += dt
	if not Q.sam or bezruch < 0.5 then return end
	-- przód armii
	local p, bok = -r.Position.Z, r.Position.X - tor.x0
	local przod, ile = -99, 0
	for _, u in tor.armia.u do
		przod = max(przod, -u.z)
		ile += 1
	end
	if hp < 0.35 then wraca = true elseif hp > 0.8 then wraca = false end
	local kx, kz = 0, 0
	local rzad = tor.baza:zywyRzad()
	if p > rzad - 2 then
		-- pogoń za potworem wyprowadziła kota za wieże: wraca przed rząd, środkiem przerwy między nimi
		kz = 1
	elseif wraca then
		-- ranny kot leczy się tuż za armią: nie zostaje w tyle, żeby kamera nie zgubiła walki
		if p > max(6, przod - 20) then kz = 1 elseif ile > 0 and p < przod - 26 then kz = -1 end
	else
		local x, o = tor.baza:najblizszy(r.Position)
		local w = tor.armia:potworObok(r.Position, 15)
		if w and -w.z < rzad - 1 then
			local dx, dz = w.x - r.Position.X, w.z - r.Position.Z
			local d = math.sqrt(dx * dx + dz * dz)
			if d > D.BOHATER.zasieg - 1.5 then kx, kz = dx / d, dz / d end
		elseif x and o > D.BOHATER.zasieg - 3.5 and (ile == 0 or p < przod + 5) then
			local dx, dz = x.poz.X - r.Position.X, x.poz.Z - r.Position.Z
			-- do rzędu biegniemy prosto, na boki dopiero przy celu
			if math.abs(dz) > 26 then dx = clamp(-bok, -4, 4) end
			local d = math.sqrt(dx * dx + dz * dz)
			if d > 0.5 then kx, kz = dx / d, dz / d end
		end
	end
	if kx ~= 0 or kz ~= 0 then ja:Move(V3(kx, 0, kz), false) end
end
return Q
