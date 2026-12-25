-- Trening w lobby: kotek stawia bramkę, staje naprzeciwko i sam w nią kopie. Każde kopnięcie zgłasza serwerowi init.client.
-- Wszystko w układzie lobby (Swiat.lobby()). Rytm: zamach → kop → piłka w siatce → odbita wraca pod łapę.
local Crycket = game:GetService("ReplicatedStorage"):WaitForChild("Crycket")
local Wspolne = game:GetService("ReplicatedStorage"):WaitForChild("Pojedynek"):WaitForChild("Wspolne")
local Swiat = require(Crycket:WaitForChild("Swiat"))
local Katalog = require(Crycket:WaitForChild("Katalog"))
local Modele = require(Crycket:WaitForChild("Modele"))
local Boisko = require(Crycket:WaitForChild("BoiskoDane"))
local S = require(Wspolne:WaitForChild("Siatki"))
local Rzeczy = require(script.Parent:WaitForChild("Rzeczy"))
local V3, CF, KAT = Vector3.new, CFrame.new, CFrame.Angles
local sin, cos, pi, min, max, exp = math.sin, math.cos, math.pi, math.min, math.max, math.exp
local RP = Boisko.RP
local T = {}
T.__index = T
local DAL, PILKA = 9.5, 2.0 -- bramka i piłka przed kotkiem
local KOP, LOT, WRACA = 0.36, 0.20, 0.42 -- chwile w cyklu (s)

local function gladko(a, b, x)
	local u = math.clamp((x - a) / (b - a), 0, 1)
	return u * u * (3 - 2 * u)
end
function T.nowy(rodzic)
	local dom = Instance.new("Folder")
	dom.Name = "Trening"
	local s = setmetatable({ dom = dom, rodzic = rodzic, trwa = false, modele = {} }, T)
	s.pilka = S.pilka()
	s.pilka.Size *= 2 * RP
	s.pilka.Name, s.pilka.Parent = "Pilka", dom
	return s
end
local function wolne(p, d) -- czy na bramkę jest tu miejsce
	local b = p + d * DAL
	local q = Swiat.wypchnij(b, 3.9)
	return (q - b).Magnitude < 0.05
end
-- p: kotek, kat: dokąd patrzy; zwraca kąt, w którym stanie, albo nil, gdy wszędzie ciasno
function T:start(t, p, kat, bramka)
	local dobry
	for _, o in { 0, 0.4, -0.4, 0.8, -0.8, 1.3, -1.3, 1.9, -1.9, 2.5, -2.5, pi } do
		local k = kat + o
		if wolne(p, V3(-sin(k), 0, -cos(k))) then
			dobry = k
			break
		end
	end
	if not dobry then return nil end
	self.trwa, self.od, self.p, self.kat, self.kopy, self.traf = true, t, p, dobry, 0, 0
	self.d = V3(-sin(dobry), 0, -cos(dobry))
	self.cel, self.uderz = V3(0, 2, 0), -9
	self:model(bramka)
	self.dom.Parent = self.rodzic
	return dobry
end
function T:model(id)
	self.id = id
	task.spawn(function()
		if not self.modele[id] then
			local d = Rzeczy.dane("Bramki", id)
			if not d then return end
			self.modele[id] = Modele.nowy(d, 1)
		end
		for k, m in self.modele do m.dom.Parent = if k == self.id then self.dom else nil end
	end)
end
function T:stop()
	self.trwa = false
	self.dom.Parent = nil
end
-- → { zamach, kop, skok }, czy właśnie padło kopnięcie, punkt siatki w świecie (gdy piłka właśnie doleciała)
function T:ustaw(t)
	local C = Swiat.lobby()
	local e = t - self.od
	local okres = Katalog.TRENING.odstep
	local start = 0.45 -- najpierw spada bramka
	local przod = CFrame.lookAlong(self.p, self.d)
	local bram = CFrame.lookAlong(self.p + self.d * DAL, -self.d) * KAT(0, pi, 0) -- otwarta strona (+Z) do kotka
	local spad = if e < 0.35 then 9 * (1 - (e / 0.35) ^ 2) else 0.35 * exp(-6 * (e - 0.35)) * math.abs(cos(18 * (e - 0.35)))
	local d = t - self.uderz
	local drg = if d >= 0 then exp(-7 * d) * cos(26 * d) else 0
	local m = self.modele[self.id]
	if m then
		local cf = C * bram * CF(0, spad, 0) * KAT(-0.05 * drg, 0, 0)
		for _, c in m.cz do c.m.CFrame = cf end
	end
	local w = { zamach = 0, kop = 0, skok = 0 }
	local x = e - start
	local kopnal, trafil = false, nil
	local lezy = self.p + self.d * PILKA + V3(0, RP, 0)
	local pil, obr = lezy, 0
	if x >= 0 then
		local nr = math.floor(x / okres)
		local u = x - nr * okres
		w.zamach = gladko(0.02, KOP - 0.08, u) * (1 - gladko(KOP - 0.08, KOP, u))
		w.kop = gladko(KOP - 0.06, KOP + 0.02, u) * (1 - gladko(KOP + 0.10, KOP + 0.36, u))
		w.skok = 0.35 * sin(pi * math.clamp((u - KOP) / 0.3, 0, 1))
		local siatka = (bram * CF(self.cel + V3(0, 0, -1.5))).Position
		if u >= KOP and self.kopy <= nr then
			self.kopy = nr + 1
			kopnal = true
			self.cel = V3((math.random() - 0.5) * 4.6, 1.0 + 2.4 * math.random(), 0)
			siatka = (bram * CF(self.cel + V3(0, 0, -1.5))).Position
		end
		local od = if u >= KOP then u - KOP else u + okres - KOP -- czas od ostatniego kopnięcia
		if self.kopy > 0 then
			if od < LOT then
				local q = od / LOT
				pil = lezy:Lerp(siatka, q) + V3(0, 0.9 * sin(pi * q), 0)
			elseif od < LOT + WRACA then
				local q = (od - LOT) / WRACA
				pil = siatka:Lerp(lezy, q) + V3(0, 1.5 * sin(pi * q) + 0.5 * math.abs(sin(pi * 2 * q)) * q, 0)
				if self.traf < self.kopy then
					self.traf, self.uderz = self.kopy, t
					trafil = C * siatka
				end
			end
			obr = od * 14
		end
	end
	self.pilka.CFrame = C * CFrame.lookAlong(pil, self.d) * KAT(-obr, 0, 0)
	return w, kopnal, trafil, przod
end
return T
