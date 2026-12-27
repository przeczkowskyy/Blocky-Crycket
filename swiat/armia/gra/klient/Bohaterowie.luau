--!nonstrict
-- Kocia armia: koty graczy. Postać Robloxa jest niewidzialna, a na jej miejscu każdy klient rysuje kota z przedmiotem w łapie.
local Players = game:GetService("Players")
local W = game:GetService("ReplicatedStorage"):WaitForChild("Armia")
local D = require(W:WaitForChild("Dane"))
local Kot = require(script.Parent.Kot)
local E = require(script.Parent.Efekty)
local Dz = require(script.Parent.Dzwiek)
local ja = Players.LocalPlayer
local H = { l = {}, moj = nil }
local V3 = Vector3.new
local folder = Instance.new("Folder")
folder.Name = "ArmiaBohaterowie"
folder.Parent = workspace

local function usun(plr)
	local h = H.l[plr]
	if h then h.kot:zniszcz(); if h.tab then h.tab:Destroy() end; H.l[plr] = nil; if H.moj == h then H.moj = nil end end
end
local function dodaj(plr)
	if H.l[plr] then return end
	local h = { plr = plr, kot = Kot.nowy("hero", { rodzic = folder }), cd = 0, ko = false, ciosy = 0, kat = 0, ziemia = true }
	H.l[plr] = h
	if plr == ja then H.moj = h end
end
Players.PlayerRemoving:Connect(usun)

-- cios widoczny u klienta; serwer liczy obrażenia sam
function H.zamach(h, sila: boolean?)
	h.nr = ((h.nr or 0) % 2) + 1
	h.kot:gora("atak", if sila then 2.1 else 1.9)
	h.cd = D.BOHATER.tempo
	h.zamT = 0.34
end
-- tory: tablica torów (do sprawdzenia, czy kot stoi przy celu)
function H.krok(dt: number, tory, lista, cele)
	for _, plr in Players:GetPlayers() do
		local c = plr.Character
		local hrp = c and c:FindFirstChild("HumanoidRootPart")
		local hum = c and c:FindFirstChildOfClass("Humanoid")
		if not hrp or not hum then usun(plr); continue end
		if not H.l[plr] then dodaj(plr) end
		local h = H.l[plr]
		local rz = c:GetAttribute("Rzecz")
		if rz ~= h.kot.przedmiot and not h.bezRzeczy then h.kot:trzymaj(rz) end
		if c:GetAttribute("Vip") and not h.kot.korona then h.kot:zalozKorone() end
		local v = hrp.AssemblyLinearVelocity
		local pl = math.sqrt(v.X * v.X + v.Z * v.Z)
		local wPow = hum.FloorMaterial == Enum.Material.Air and hrp.Position.Y > 2.6
		h.pr = (h.pr or 0) + (pl - (h.pr or 0)) * (1 - math.exp(-14 * dt))
		local kot = h.kot
		h.cd -= dt
		if h.ko then
			kot:klip("upadek", { pred = 1.7, przejscie = 0.08 })
		elseif h.klip then
			kot:klip(h.klip)
		elseif wPow then
			kot:klip(if v.Y > 0 then "skok" else "spadanie")
			h.ziemia = false
		elseif h.pr > 2 then
			kot:klip("bieg", { pred = math.clamp(h.pr / 15, 0.7, 2.3) })
		else
			kot:klip("idle")
		end
		if not wPow and not h.ziemia then
			h.ziemia = true
			E.pyl("kurz", hrp.Position - V3(0, 1.6, 0), { skala = 0.8 })
			if h == H.moj then Dz.graj("laduj") end
		end
		-- samoczynne machanie, gdy cel jest w zasięgu
		local tor = tory[c:GetAttribute("Tor") or 0]
		h.tor = tor
		local cios = c:GetAttribute("Cios") or 0
		if cios ~= h.ciosy then
			h.ciosy = cios
			if h ~= H.moj and not h.ko then H.zamach(h, true) end
		end
		if tor and tor.faza == "trwa" and tor.baza and h.cd <= 0 and not h.ko then
			local x, o = tor.baza:najblizszy(hrp.Position)
			local w, ow = tor.armia:potworObok(hrp.Position, D.BOHATER.zasieg + 2)
			if (x and o < D.BOHATER.zasieg) or w or (tor.graty and tor.graty:obok(hrp.Position, 7.5)) then
				H.zamach(h)
				if h == H.moj and H.naCios then H.naCios(if o < D.BOHATER.zasieg then x else nil, w) end
			end
		end
		local cf = hrp.CFrame * CFrame.new(0, -2, 0)
		-- przy machaniu kot robi krótki wypad do przodu i obraca się do celu
		if h.zamT then
			h.zamT -= dt
			if h.zamT <= 0 then h.zamT = nil else cf *= CFrame.new(0, 0, -math.sin(math.min(1, h.zamT / 0.34) * math.pi) * 1.1) end
		end
		if h.obrot then cf = CFrame.new(cf.Position) * h.obrot end
		h.poz = hrp.Position
		if h.ukryty then
			if h.ukryty == true then kot.folder.Parent = nil; h.ukryty = 1 end
		else
			if kot.folder.Parent ~= folder then kot.folder.Parent = folder end
			kot:krok(dt, cf, lista, cele)
		end
	end
end
function H.ukryj(h, tak: boolean) if tak then if not h.ukryty then h.ukryty = true end else h.ukryty = nil end end
function H.gracz(uid: number)
	for plr, h in H.l do if plr.UserId == uid then return h end end
	return nil
end
return H
