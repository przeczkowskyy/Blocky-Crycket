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
export type Klip = { nazwa: string, dl: number, petla: boolean, pozy: { [number]: { CFrame } }, kij: { [string]: { [number]: { CFrame } } }, surowe: any }

function Sz.klip(nazwa: string): Klip
	local k = klipy[nazwa]
	if not k then
		local d = require(KLIPY:WaitForChild(nazwa)) :: any
		k = { nazwa = nazwa, dl = d.dl, petla = d.petla, pozy = {}, kij = {}, surowe = d }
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
-- Koty z rzeczą w prawej łapie: gdy się cieszą, czarują albo lecą, ta łapa zostaje z boku, a rzecz celuje w górę i na zewnątrz.
-- Bez tego patelnia, miecz albo trójząb zasłaniały pyszczek i wchodziły w czapkę.
local KIJ = { wizard = 0.64, triton = 0.3, mermaid = 0.3 } -- kij trzymany w połowie, wzdłuż łapy: wychylenie na zewnątrz
local RZECZ = { chef = true, ninja = true, bucket = true, knight = true, towel = true, angel = true, nurse = true, splash = true, queen = true, alien = true, skeleton = true, doctor = true, pharaoh = true } -- trzymana za koniec, w poprzek łapy
local ZRZECZA = { wiwat = true, skok = true, spadanie = true, czar = true }
local RUA, RLA, RH = Sz.nr.RightUpperArm, Sz.nr.RightLowerArm, Sz.nr.RightHand
-- przedramię: koniec rzeczy idzie w górę i na zewnątrz, a jej wierzch (jajko na patelni, płaz miecza) patrzy na kamerę
local GORA_BOK
do
	local z = -Vector3.new(0.46, 0.86, -0.22).Unit
	local x = Vector3.new(-0.62, 0.34, -0.7):Cross(z).Unit
	GORA_BOK = CFrame.fromMatrix(Vector3.zero, x, z:Cross(x), z)
end
function Sz.pozaKota(id: string, k: Klip, f: number): { CFrame }
	local p = Sz.poza(k, f)
	local kij = KIJ[id]
	if not (kij or RZECZ[id]) or not ZRZECZA[k.nazwa] then return p end
	local zb = k.kij[id]
	if not zb then zb = {}; k.kij[id] = zb end
	local q = zb[f]
	if not q then
		q = table.clone(p)
		local faza = f / k.dl * math.pi * 2
		local wiwat = k.nazwa == "wiwat" or k.nazwa == "czar"
		local pomp = if wiwat then math.abs(math.sin(faza)) * 0.24 else 0.1
		if kij then
			q[RUA], q[RLA] = CFrame.new(0, pomp, 0) * CFrame.Angles(0, 0, 1.2), CFrame.Angles(0, 0, -1.2 - kij - (if k.nazwa == "czar" then math.sin(faza) * 0.16 else 0))
		else
			local ramie = CFrame.Angles(0, 0, 0.9)
			q[RUA] = CFrame.new(0, pomp, 0) * ramie
			q[RLA] = ramie:Inverse() * CFrame.Angles(0, 0, if wiwat then math.sin(faza) * 0.14 else 0) * GORA_BOK -- lekko nią wymachuje
		end
		q[RH] = I
		zb[f] = q
	end
	return q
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
