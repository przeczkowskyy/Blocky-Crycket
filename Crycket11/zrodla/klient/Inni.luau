-- Inni gracze na placu i na pasach: ich kotki w strojach i butach (z piłką, gdy ją prowadzą), tabliczki z nazwami oraz sześć zagród ze zwierzakami (także nasza).
-- Obrońców i skilli innych graczy nie widać: na boisku każdy ma swoją piłkę.
local Players = game:GetService("Players")
local Crycket = game:GetService("ReplicatedStorage"):WaitForChild("Crycket")
local LobbyDane = require(Crycket:WaitForChild("LobbyDane"))
local Swiat = require(Crycket:WaitForChild("Swiat"))
local Postac = require(Crycket:WaitForChild("Postac"))
local Skille = require(Crycket:WaitForChild("Skille"))
local Skladanka = require(Crycket:WaitForChild("Skladanka"))
local Katalog = require(Crycket:WaitForChild("Katalog"))
local Siatki = require(game:GetService("ReplicatedStorage"):WaitForChild("Pojedynek"):WaitForChild("Wspolne"):WaitForChild("Siatki"))
local RP = require(Crycket:WaitForChild("BoiskoDane")).RP
local Rzeczy = require(script.Parent:WaitForChild("Rzeczy"))
local Stan = require(script.Parent:WaitForChild("Stan"))
local V3, CF, KAT = Vector3.new, CFrame.new, CFrame.Angles
local exp, pi, min, sin = math.exp, math.pi, math.min, math.sin
local DALEKO = 170 -- dalszych kotków nie rysujemy
local N = {}
N.__index = N

function N.nowi(rodzic, lobby)
	local zw = Crycket:FindFirstChild("Zwierzaki")
	local Zagroda = zw and zw:FindFirstChild("Zagroda") and require(zw.Zagroda)
	local s = setmetatable({ rodzic = rodzic, lobby = lobby, koty = {}, zagrody = {}, wpisy = {}, Zagroda = Zagroda, ja = tostring(Players.LocalPlayer.UserId) }, N)
	Stan.publiczna(function(id, w) s:wpis(id, w) end)
	return s
end
local function podpis(p) -- { pet, … } → tekst do porównania, żeby nie przebudowywać zagrody bez powodu
	local w = {}
	for i, x in p do w[i] = tostring(x.uid) end
	return table.concat(w, " ")
end
function N:wpis(id, w)
	local stary = self.wpisy[id]
	self.wpisy[id] = w
	local nr = if w then w.zagroda else (stary and stary.zagroda)
	if nr and nr > 0 and LobbyDane.ZAGRODY[nr] then
		self.lobby:tabliczka(nr, w and w.nazwa)
		if w and self.Zagroda then
			local z = self.zagrody[nr]
			if not z then
				z = { m = self.Zagroda.nowa(self.rodzic, LobbyDane.ZAGRODY[nr]) }
				self.zagrody[nr] = z
			end
			local p = podpis(w.pety)
			if z.p ~= p then
				z.p = p
				z.m:pety(w.pety)
			end
		elseif self.zagrody[nr] then
			self.zagrody[nr].m:usun()
			self.zagrody[nr] = nil
		end
	end
	if id == self.ja then return end
	local k = self.koty[id]
	if not w then
		if k then
			if k.post then k.post:usun() end
			k.buty:usun()
			if k.napis then k.napis:Destroy() end
			if k.pilka then k.pilka:Destroy() end
			self.koty[id] = nil
		end
		return
	end
	if not k then
		k = { buty = Rzeczy.buty(), faza = 0, kat = 0 }
		self.koty[id] = k
	end
	k.buty:zaloz(w.but or nil)
	local skill = if w.skill and Skladanka.jest("Ataki", w.skill) then w.skill else "zwykly"
	if k.skill ~= skill then
		k.skill = skill
		task.spawn(function()
			local ok, post = pcall(function() return Postac.nowa(Skladanka.dane("Ataki", skill), nil, Skille.A[skill].szalik) end)
			if not ok then return end
			if self.koty[id] ~= k or k.skill ~= skill then return post:usun() end
			if k.post then k.post:usun() end
			k.post = post
			if not k.napis then
				local kot = Instance.new("Part")
				kot.Name, kot.Anchored, kot.CanCollide, kot.CanQuery, kot.CanTouch, kot.Transparency, kot.Size = "Nazwa", true, false, false, false, 1, V3(1, 1, 1)
				local b = Instance.new("BillboardGui")
				b.Size, b.MaxDistance, b.Parent = UDim2.fromScale(7, 1.1), 90, kot
				local n = Instance.new("TextLabel")
				n.BackgroundTransparency, n.Size, n.Font, n.TextScaled, n.TextColor3, n.Text, n.Parent = 1, UDim2.fromScale(1, 1), Enum.Font.FredokaOne, true, Color3.new(1, 1, 1), w.nazwa, b
				local o = Instance.new("UIStroke")
				o.Color, o.Thickness, o.Parent = Color3.fromRGB(42, 20, 80), 2, n
				k.napis = kot
			end
		end)
	end
end
function N:ustaw(t, dt, ja) -- ja: nasz kotek w układzie lobby; nil w czasie skilla
	local C = Swiat.lobby()
	if ja then for _, z in self.zagrody do z.m:ustaw(t, dt) end end
	for id, k in self.koty do
		local m = Stan.poz[id]
		local jest = ja ~= nil and m ~= nil and k.post ~= nil and (m[1] - ja).Magnitude < DALEKO
		local dom = if jest then self.rodzic else nil
		if k.post and k.post.dom.Parent ~= dom then
			k.post.dom.Parent = dom
			k.buty:pokaz(dom)
		end
		if k.napis and k.napis.Parent ~= dom then k.napis.Parent = dom end
		if not jest then
			if k.pilka then k.pilka.Parent = nil end
			k.p = nil
			continue
		end
		local x = 1 - exp(-dt * 10)
		local stara = k.p or m[1]
		k.p = stara:Lerp(m[1], x)
		k.kat += ((m[2] - k.kat + pi) % (2 * pi) - pi) * x
		k.bieg = (k.bieg or 0) + (m[3] - (k.bieg or 0)) * x
		k.faza += k.bieg * 19 * dt
		local kop = if m[4] == 1 then (t % Katalog.TRENING.odstep) / Katalog.TRENING.odstep else -1 -- trenuje: kopie w swoim rytmie
		k.post:ustaw(C * CF(k.p) * KAT(0, k.kat, 0), {
			t = t + #id, dt = dt, bieg = k.bieg, faza = k.faza, ped = (k.p - stara) / math.max(dt, 1e-3),
			zamach = if kop >= 0 and kop < 0.4 then sin(kop / 0.4 * pi / 2) else 0, kop = if kop >= 0.4 then math.max(0, 1 - (kop - 0.4) / 0.4) else 0,
		})
		k.buty:ustaw(k.post.R)
		k.napis.CFrame = C * CF(k.p + V3(0, 6.6, 0))
		if m[4] == 3 or m[4] == 4 then -- prowadzi piłkę
			if not k.pilka then
				k.pilka = Siatki.pilka()
				k.pilka.Size *= 2 * RP
				k.pilka.Name = "PilkaGracza"
			end
			k.pilka.Parent = dom
			k.pilka.CFrame = C * CF(k.p + V3(-sin(k.kat) * 2.4, RP, -math.cos(k.kat) * 2.4)) * KAT(0, k.kat, 0) * KAT(-k.faza, 0, 0)
		elseif k.pilka then
			k.pilka.Parent = nil
		end
	end
end
return N
