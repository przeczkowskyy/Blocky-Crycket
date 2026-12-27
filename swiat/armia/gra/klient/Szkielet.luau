--!nonstrict
-- Kocia armia: szkielet kota (przód = −Z) i klipy ruchu. Wspólny dla dużych kotów (Kot) i dla tłumu (Armia).
local KLIPY = game:GetService("ReplicatedStorage"):WaitForChild("Armia"):WaitForChild("Klipy")
local Sz = {}

-- nazwa, rodzic, położenie stawu względem rodzica
Sz.KOSCI = {
	{ "LowerTorso", 0, 0, 0.75, 0 },
	{ "UpperTorso", 1, 0, 0.25, 0 },
	{ "Head", 2, 0, 0.85, 0 },
	{ "LeftUpperArm", 2, -0.86, 0.71, 0 },
	{ "LeftLowerArm", 4, 0, -0.28, 0 },
	{ "LeftHand", 5, 0, -0.36, 0 },
	{ "RightUpperArm", 2, 0.86, 0.71, 0 },
	{ "RightLowerArm", 7, 0, -0.28, 0 },
	{ "RightHand", 8, 0, -0.36, 0 },
	{ "LeftUpperLeg", 1, -0.3, 0, 0 },
	{ "LeftLowerLeg", 10, 0, -0.3, 0 },
	{ "RightUpperLeg", 1, 0.3, 0, 0 },
	{ "RightLowerLeg", 12, 0, -0.3, 0 },
	{ "Tail", 1, -0.1, -0.45, 0.5 },
	{ "TailTip", 14, -0.65, -0.06, 0.55 },
}
Sz.N = #Sz.KOSCI
Sz.nr = {}
for i, k in Sz.KOSCI do Sz.nr[k[1]] = i end

local I = CFrame.identity
local klipy = {}
export type Klip = { dl: number, petla: boolean, pozy: { [number]: { CFrame } }, surowe: any }

function Sz.klip(nazwa: string): Klip
	local k = klipy[nazwa]
	if not k then
		local d = require(KLIPY:WaitForChild(nazwa)) :: any
		k = { dl = d.dl, petla = d.petla, pozy = {}, surowe = d }
		klipy[nazwa] = k
	end
	return k
end
-- poza w pełnej klatce f (0..dl): CFrame dla każdej kości z Sz.KOSCI
function Sz.poza(k: Klip, f: number): { CFrame }
	local p = k.pozy[f]
	if p then return p end
	local d = k.surowe
	local r = d.klatki[math.clamp(f, 0, #d.klatki - 1) + 1]
	p = table.create(Sz.N, I)
	local o = 1
	for i, nazwa in d.kosci do
		local t = d.tryb[i]
		local px, py, pz = 0, 0, 0
		if t == 2 then px, py, pz = r[o], r[o + 1], r[o + 2]; o += 3 end
		if t >= 1 then
			local v = Vector3.new(r[o], r[o + 1], r[o + 2])
			o += 3
			local n = Sz.nr[nazwa]
			if n then
				local kat = v.Magnitude
				local c = if kat > 1e-5 then CFrame.fromAxisAngle(v / kat, kat) else I
				p[n] = c + Vector3.new(px, py, pz)
			end
		end
	end
	k.pozy[f] = p
	return p
end
-- stawy konkretnego kota: wspólny szkielet z jego poprawkami (rest) i skalą
function Sz.stawy(model, s: number): { Vector3 }
	local w = {}
	for i, k in Sz.KOSCI do
		local r = model.rest and model.rest[k[1]]
		w[i] = (if r then Vector3.new(r[1], r[2], r[3]) else Vector3.new(k[3], k[4], k[5])) * s
	end
	return w
end
-- świat każdej kości z pozy (wynik wpisany do „w”)
function Sz.policz(w: { CFrame }, korzen: CFrame, stawy: { Vector3 }, poza: { CFrame }, s: number)
	for i, k in Sz.KOSCI do
		local r = k[2]
		local c = poza[i]
		if s ~= 1 then c = c.Rotation + c.Position * s end
		w[i] = (if r == 0 then korzen else w[r]) * (c + stawy[i])
	end
end
return Sz
