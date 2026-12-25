-- Rzeczy, które ma na sobie kotek: buty na obu łapach i notatnik: zamknięty pod pachą albo otwarty w łapach (scenę otwierania prowadzi Notatnik.luau).
local Crycket = game:GetService("ReplicatedStorage"):WaitForChild("Crycket")
local Modele = require(Crycket:WaitForChild("Modele"))
local Dane = Crycket:WaitForChild("Modele")
local V3, CF, KAT = Vector3.new, CFrame.new, CFrame.Angles
local sin, rad = math.sin, math.rad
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

---------------------------------------------------------------- notatnik
-- Zawias to grzbiet; zamknięty pokazuje okładkę w −Z i sięga w −X, otwarty pokazuje strony w −Z. Luźne kartki składają się z kawałków, więc się wyginają.
local Notes = {}
Notes.__index = Notes
local SKALA, KSZER, KILE, ILE_KARTEK = 1.15, 1.44, 7, 3 -- KSZER i KILE jak w modele/notatniki.py
local LEZY, KONIEC_K = rad(5), rad(175) -- otwarte okładki lekko wznoszą się na boki
local POD_PACHA = CF(-1.44, -0.52, -0.02) * KAT(0, rad(90), 0) * KAT(0, 0, rad(90)) -- środek zamkniętej książki w układzie tułowia
Notes.SKALA, Notes.SZER, Notes.WYS = SKALA, 1.55 * SKALA, 2.10 * SKALA
Notes.NIESIONA = 0.80 -- pod pachą jest trochę mniejsza
Notes.GRUB = { notes1 = { 0.21, 0.21 }, notes2 = { 0.22, 0.20 }, notes3 = { 0.285, 0.20 } } -- jak daleko od środka kartek wystaje spód lewej i prawej okładki tam, gdzie leżą dłonie
function Rz.notatnik(id, rodzic)
	local d = dane("Notatniki", id)
	if not d then return nil end
	local s = setmetatable({ m = Modele.nowy(d, SKALA), id = id, sk = 1, okl = {}, kartki = {} }, Notes)
	local g = Notes.GRUB[id] or Notes.GRUB.notes1
	s.grub, s.grubP = g[1] * SKALA, g[2] * SKALA
	local wzor = {}
	for _, c in s.m.cz do
		c.b = c.m.Size
		local nr = c.kosc and c.kosc:match("^K(%d)$")
		if nr then wzor[tonumber(nr)] = c.m else table.insert(s.okl, c) end
	end
	for i = 1, ILE_KARTEK do
		s.kartki[i] = {}
		for j = 1, KILE do
			local m = if i == 1 then wzor[j] else wzor[j]:Clone()
			m.Parent = nil
			s.kartki[i][j] = m
		end
	end
	s.m.dom.Parent = rodzic
	return s
end
function Notes:skaluj(x)
	if self.sk == x then return end
	self.sk = x
	for _, c in self.m.cz do if not c.kosc:match("^K%d$") then c.m.Size = c.b * x end end
end
function Notes:katy(otw) self.kp, self.kl, self.klO = LEZY * otw, KONIEC_K * otw, KONIEC_K end -- kąty okładek; klO: lewa całkiem otwarta
-- zawias: grzbiet książki; otw 0–1; strony: { u1, u2, u3 } — jak daleko przewrócona jest każda luźna kartka (0 leży po prawej, 1 po lewej), nil chowa kartki
function Notes:poloz(zawias, otw, strony, wyzej)
	self:katy(otw)
	local p, l = self.kp, self.kl
	self.zawias = zawias
	self.srodek = zawias * V3(0, 0, -0.1)
	for _, c in self.okl do
		local k = if c.kosc == "Lewa" then l elseif c.kosc == "Grzbiet" then (p + l) / 2 else p
		c.m.CFrame = zawias * KAT(0, -k, 0)
	end
	local widac = strony ~= nil and otw > 0.5
	for i, kart in self.kartki do
		if widac ~= (kart.widac == true) then
			kart.widac = widac
			for _, m in ipairs(kart) do m.Parent = if widac then self.m.dom else nil end
		end
		if widac then
			local nad = -0.007 * SKALA * (1 + (wyzej and wyzej[i] or i)) -- która leży wyżej
			local q = V3(0, 0, nad)
			for j, m in ipairs(kart) do
				local k = self:katKartki(strony[i], (j - 0.5) / KILE)
				m.CFrame = zawias * CF(q) * KAT(0, -k, 0)
				q += V3(-math.cos(k), 0, -sin(k)) * (KSZER / KILE * SKALA)
			end
		end
	end
end
-- kąt kartki w odległości s (0 grzbiet … 1 brzeg), gdy jest przewrócona w u: brzeg idzie pierwszy, reszta za nim
local OPOZN = 0.60
function Notes:katKartki(u, s)
	local x = math.clamp(u * (1 + OPOZN) - OPOZN * (1 - s), 0, 1)
	return self.kp + (self.kl - self.kp) * x * x * (3 - 2 * x)
end
function Notes:brzeg(u) -- gdzie jest brzeg kartki: punkt w układzie zawiasu i jej kąt
	local q, k = V3(0, 0, 0), 0
	for j = 1, KILE do
		k = self:katKartki(u, (j - 0.5) / KILE)
		q += V3(-math.cos(k), 0, -sin(k)) * (KSZER / KILE * SKALA)
	end
	return q, k
end
function Notes.podPacha(tulow) return tulow * POD_PACHA end -- środek książki, gdy kotek biega z nią przy boku
function Notes:niesiony(R) -- zamknięta, przyciśnięta lewą łapą do boku; R: kości kotka z tej klatki
	self:skaluj(Notes.NIESIONA)
	self:poloz(Notes.podPacha(R.UpperTorso) * CF(Notes.SZER / 2 * self.sk, 0, 0), 0)
end
function Notes:ustaw(cf, otw) self:poloz(cf * CF(Notes.SZER / 2 * self.sk * (1 - otw), 0, 0), otw) end -- cf: środek książki, −Z do widza
function Notes:usun()
	for _, k in self.kartki do for _, m in ipairs(k) do m:Destroy() end end
	self.m.dom:Destroy()
end
return Rz
