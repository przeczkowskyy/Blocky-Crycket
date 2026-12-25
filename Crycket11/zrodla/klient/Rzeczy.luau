-- Rzeczy, które ma na sobie kotek: buty na obu łapach i notatnik trzymany przed sobą.
local Crycket = game:GetService("ReplicatedStorage"):WaitForChild("Crycket")
local Modele = require(Crycket:WaitForChild("Modele"))
local Dane = Crycket:WaitForChild("Modele")
local CF, KAT = CFrame.new, CFrame.Angles
local pi, sin, max, min = math.pi, math.sin, math.max, math.min
local Rz = {}

local function dane(grupa, id)
	local f = Dane:FindFirstChild(grupa)
	local m = f and f:FindFirstChild(id)
	return m and require(m)
end
Rz.dane = dane

---------------------------------------------------------------- buty
local Buty = {}
Buty.__index = Buty
local lewe = {} -- odbite dane, liczone raz
function Rz.buty() return setmetatable({ cz = {}, wys = 0 }, Buty) end -- wys: o ile kotek stoi wyżej na korkach
function Buty:zaloz(id) -- buduje w tle, zmiana wskakuje, gdy but jest gotowy; nil zdejmuje
	if self.id == id then return end
	self.id = id
	task.spawn(function()
		local nowe = {}
		local d = id and dane("Buty", id)
		if d then
			lewe[id] = lewe[id] or require(Dane.Buty.Lustro)(d)
			for kosc, x in { RightFoot = d, LeftFoot = lewe[id] } do
				local p = d.przesun or { 0, -0.288, 0 }
				nowe[kosc] = { m = Modele.nowy(x, 1), przes = CF(p[1], p[2], p[3]) }
			end
		end
		if self.id ~= id then
			for _, x in nowe do x.m.dom:Destroy() end
			return
		end
		for _, x in self.cz do x.m.dom:Destroy() end
		self.cz = nowe
		self.wys = if d then 0.11 else 0
		if self.rodzic then self:pokaz(self.rodzic) end
	end)
end
function Buty:pokaz(rodzic) -- nil chowa
	self.rodzic = rodzic
	for _, x in self.cz do if x.m.dom.Parent ~= rodzic then x.m.dom.Parent = rodzic end end
end
function Buty:ustaw(R) -- R: kości kotka z tej klatki
	if not self.rodzic then return end
	for kosc, x in self.cz do
		local cf = R[kosc] * x.przes
		for _, c in x.m.cz do c.m.CFrame = cf end
	end
end
function Buty:usun()
	self.id = nil
	for _, x in self.cz do x.m.dom:Destroy() end
	self.cz = {}
end

---------------------------------------------------------------- notatnik: zamknięty pokazuje okładkę, otwarty strony
local Notes = {}
Notes.__index = Notes
function Rz.notatnik(id, rodzic)
	local d = dane("Notatniki", id)
	if not d then return nil end
	local s = setmetatable({ m = Modele.nowy(d, 1.15), id = id }, Notes)
	s.m.dom.Parent = rodzic
	return s
end
-- cf: środek książki, −Z do widza; otw 0–1 otwarcie, str 0–1 przewracana strona (nil = leży)
function Notes:ustaw(cf, otw, str)
	local a = otw * pi * 0.94
	local zawias = cf * CF(0.89 * (1 - otw), 0, 0)
	self.srodek = cf * CF(0, 0, -0.3)
	for _, c in self.m.cz do
		local k = if c.kosc == "Lewa" then a elseif c.kosc == "Kartka" then (if str then max(0.06, min(0.90, str)) * pi else a * 0.96) else 0
		c.m.CFrame = zawias * KAT(0, -k, 0)
	end
end
function Notes:usun() self.m.dom:Destroy() end
return Rz
