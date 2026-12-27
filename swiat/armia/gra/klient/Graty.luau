--!nonstrict
-- Kocia armia: kubki, ciastka i kartony mleka stojące na torze. Koty wpadają w nie w biegu, a one lecą przez całą kuchnię.
local W = game:GetService("ReplicatedStorage"):WaitForChild("Armia")
local B = require(W:WaitForChild("Bitwa"))
local M = require(script.Parent.Modele)
local E = require(script.Parent.Efekty)
local K = require(script.Parent.Kamera)
local Dz = require(script.Parent.Dzwiek)
local U = require(script.Parent.Ui)
local G = {}
G.__index = G
local V3, CF, ANG, rnd = Vector3.new, CFrame.new, CFrame.Angles, math.random
local hex = Color3.fromHex
-- skala, wysokość środka po przewróceniu, co z nich pryska
local RODZAJE = {
	kubek = { s = 0.46, pyl = "woda", kolor = hex("#C98B5A"), dzwiek = "lup", tempo = 1.7 },
	ciastka = { s = 0.44, pyl = "pop", kolor = hex("#E0A35A"), dzwiek = "szelest", tempo = 1.2 },
	jablko = { s = 0.44, pyl = "pop", kolor = hex("#FF6B5E"), dzwiek = "plusk", tempo = 1.5 },
	nakretki = { s = 0.55, pyl = "zloto", dzwiek = "moneta", tempo = 0.8 },
	mleko = { s = 0.36, pyl = "woda", kolor = Color3.new(1, 1, 1), dzwiek = "plusk", tempo = 1 },
	miska = { s = 0.34, pyl = "gwiazdki", dzwiek = "stempel", tempo = 1.5 },
	platki = { s = 0.42, pyl = "pop", kolor = hex("#FFD27A"), dzwiek = "szelest", tempo = 0.95 },
	puszka_psia = { s = 0.4, pyl = "trafienie", dzwiek = "puszka", tempo = 1.3 },
	duck = { s = 0.9, pyl = "banka", dzwiek = "boing", tempo = 1.6 },
	-- łazienka
	mydelniczka = { s = 0.46, pyl = "banki", dzwiek = "plusk", tempo = 1.4 },
	rolka_papieru = { s = 0.44, pyl = "pop", kolor = Color3.new(1, 1, 1), dzwiek = "szelest", tempo = 1 },
	szampon = { s = 0.42, pyl = "banki", kolor = hex("#FF9ECF"), dzwiek = "plusk", tempo = 0.9 },
	kula = { s = 0.44, pyl = "banki", kolor = hex("#B58CFF"), dzwiek = "para", tempo = 1.3 },
	krem = { s = 0.42, pyl = "pop", kolor = hex("#FFF3F7"), dzwiek = "plucie", tempo = 1.2 },
	zel = { s = 0.42, pyl = "banki", kolor = hex("#7FE3FF"), dzwiek = "plusk", tempo = 1.2 },
	kubek_szczotek = { s = 0.44, pyl = "gwiazdki", dzwiek = "lup", tempo = 1.6 },
	-- ogród
	mala_doniczka_o = { s = 0.44, pyl = "pop", kolor = hex("#8C5A33"), dzwiek = "lup", tempo = 1.4 },
	zoladz_o = { s = 0.42, pyl = "pop", kolor = hex("#C98A4B"), dzwiek = "lup", tempo = 1.7 },
	plasterek_o = { s = 0.5, pyl = "woda", kolor = hex("#FF6E80"), dzwiek = "plusk", tempo = 1.3 },
	nasiona_o = { s = 0.46, pyl = "pop", kolor = hex("#FFD23A"), dzwiek = "szelest", tempo = 1.1 },
	szyszka_o = { s = 0.44, pyl = "pop", kolor = hex("#B9773F"), dzwiek = "szelest", tempo = 1.4 },
	lopatka_o = { s = 0.42, pyl = "trafienie", dzwiek = "puszka", tempo = 1.3 },
	marchewka_o = { s = 0.42, pyl = "pop", kolor = hex("#FF8A3D"), dzwiek = "plucie", tempo = 1.2 },
	biedronka_o = { s = 0.48, pyl = "gwiazdki", dzwiek = "boing", tempo = 1.6 },
	-- gabinet weterynarza
	kapsulka_w = { s = 0.44, pyl = "pop", kolor = hex("#FF4F93"), dzwiek = "plucie", tempo = 1.5 },
	rybka_w = { s = 0.48, pyl = "pop", kolor = hex("#DDA05E"), dzwiek = "szelest", tempo = 1.3 },
	plaster_w = { s = 0.42, pyl = "pop", kolor = hex("#F1D2A2"), dzwiek = "pop", tempo = 1.2 },
	rolka_w = { s = 0.5, pyl = "pop", kolor = Color3.new(1, 1, 1), dzwiek = "szelest", tempo = 1.6 },
	myszka_w = { s = 0.44, pyl = "gwiazdki", dzwiek = "boing", tempo = 1.7 },
	lizak_w = { s = 0.38, pyl = "pop", kolor = hex("#FF7AC8"), dzwiek = "lup", tempo = 1.3 },
	puszeczka_w = { s = 0.42, pyl = "trafienie", dzwiek = "puszka", tempo = 1.3 },
	syropek_w = { s = 0.44, pyl = "woda", kolor = hex("#8A4FD0"), dzwiek = "plusk", tempo = 1.2 },
}
local ZWYKLY = { s = 0.42, pyl = "pop", dzwiek = "pop", tempo = 1 }
local TEKSTY = { "OOPS!", "NOT ME!", "SORRY!", "NOT SORRY!", "CRASH!", "CLINK!", "IT FELL!", "BONK!", "WHO DID THAT?", "YEET!" }
G.RODZAJE = RODZAJE

-- ukryte: numery gratów, których w tej bitwie nie ma (wstęp ma inny układ wież)
function G.nowe(x0: number, etap: number, rodzic: Instance, wlasny: boolean, zloty, ukryte)
	local g = setmetatable({ x0 = x0, etap = etap, l = {}, wlasny = wlasny, n = 0, zloty = nil }, G)
	for i, o in B.graty(etap) do
		if ukryte and ukryte[i] then g.l[i] = { padl = true }; continue end
		local r = RODZAJE[o.co] or ZWYKLY
		local w = M.rzecz(o.co, r.s, rodzic)
		local cf = CF(x0 + o.b, 0, -o.p) * ANG(0, o.yaw, 0)
		M.ustaw(w, cf)
		for _, c in w.cz do c.p.CastShadow = wlasny end
		g.l[i] = { w = w, cf = cf, r = r, p = o.p, b = o.b }
	end
	if zloty and wlasny then
		local w = M.rzecz("puszka", 0.62, rodzic, 2)
		local poz = V3(x0 + zloty.b, 0, -zloty.p)
		-- słup światła widać z daleka, a z bliska podskakuje nad puszką jej ikona
		local s = Instance.new("Part")
		s.Shape, s.Anchored, s.CanCollide, s.CanQuery, s.CanTouch, s.CastShadow = Enum.PartType.Cylinder, true, false, false, false, false
		s.Material, s.Color, s.Transparency, s.Size = Enum.Material.Neon, hex("#FFE46B"), 0.72, V3(46, 3.2, 3.2)
		s.CFrame = CF(poz + V3(0, 23, 0)) * ANG(0, 0, math.pi / 2)
		s.Parent = rodzic
		local b = Instance.new("BillboardGui")
		b.Size, b.StudsOffsetWorldSpace, b.AlwaysOnTop, b.LightInfluence, b.MaxDistance = UDim2.fromOffset(70, 70), V3(0, 8, 0), true, 0, 105
		local a = Instance.new("Attachment")
		a.WorldPosition, a.Parent = poz, E.baza
		b.Adornee, b.Parent = a, rodzic
		local ik = U.ikona(b, "i_lapa", { size = UDim2.fromScale(0.8, 0.8), pos = UDim2.fromScale(0.5, 0.5), kotw = Vector2.new(0.5, 0.5) })
		ik.Rotation, ik.ImageColor3 = 180, hex("#FFE46B")
		g.zloty = { w = w, poz = poz, t = 0, isk = 0, slup = s, ik = ik, dod = { s, b, a } }
	end
	return g
end
local function wyrzuc(g, x, mocno: number)
	local ku = rnd() < 0.12 -- czasem coś leci prosto w kamerę
	local v = V3((rnd() - 0.5) * 34 + x.b * 1.6, 24 + rnd() * 20, if ku then 34 + rnd() * 14 else -(16 + rnd() * 30)) * mocno
	local av = V3((rnd() - 0.5) * 26, (rnd() - 0.5) * 18, (rnd() - 0.5) * 26)
	for _, c in x.w.cz do
		-- kręci się wokół własnego środka, nie wokół podstawy
		local sr = c.p.CFrame.Position
		E.odlamek({ { p = c.p, off = c.p.CFrame.Rotation } }, CF(sr), { v = v, av = av, czas = 1.15 + rnd() * 0.4, ziemia = math.min(c.p.Size.X, c.p.Size.Y, c.p.Size.Z) * 0.5 })
	end
end
-- numery z serwera; cel i naRybke: rybka leci do kota gracza
function G:pekly(numery, cel, naRybke)
	for k, i in numery do
		local x = self.l[i]
		if x and not x.padl then
			x.padl = true
			self.n += 1
			wyrzuc(self, x, 1)
			local z = x.cf.Position + V3(0, 2, 0)
			if self.wlasny then
				local r = x.r
				E.pyl("pop", z, { skala = 1.1, kolor = r.kolor })
				if r.pyl ~= "pop" and r.pyl ~= "banka" then E.pyl(r.pyl, z, { skala = 1.4, kolor = r.kolor }) end
				Dz.graj(r.dzwiek, { tempo = r.tempo * (0.9 + rnd() * 0.25), glosnosc = 0.7, co = 0.04 })
				if k == 1 then K.wstrzasnij(0.45, 0.12) end
				if rnd() < 0.3 then E.napis(z + V3(0, 3, 0), TEKSTY[rnd(#TEKSTY)], { waga = 1, kolor = hex("#FFF3DC"), wielkosc = 27, czas = 0.85, wznos = 5 }) end
				if cel then E.rybki(z, 1, cel, naRybke) end
			end
		end
	end
end
function G:jackpot(cel, naRybke): Vector3?
	local z = self.zloty
	if not z or z.padl then return nil end
	z.padl = true
	for _, x in z.dod do x:Destroy() end
	for _, c in z.w.cz do E.odlamek({ { p = c.p, off = c.off } }, c.p.CFrame * c.off:Inverse(), { v = V3((rnd() - 0.5) * 20, 44, -14), av = V3(14, 9, 6), czas = 1.4, ziemia = 1.2 }) end
	E.pyl("wybuch", z.poz + V3(0, 3, 0), { skala = 1.3 })
	E.pyl("fala", z.poz + V3(0, 0.4, 0), { skala = 1.6, kolor = hex("#FFE46B") })
	E.pyl("gwiazdozbior", z.poz + V3(0, 4, 0), { kolor = hex("#FFD84A") })
	if cel then E.rybki(z.poz + V3(0, 3, 0), 24, cel, naRybke) end
	return z.poz
end
function G:krok(dt: number, teraz: number, lista, cele)
	local z = self.zloty
	if z and not z.padl then
		z.t += dt
		z.isk -= dt
		if z.isk <= 0 then z.isk = 0.35; E.pyl("zloto", z.poz + V3((rnd() - 0.5) * 5, 1 + rnd() * 3, (rnd() - 0.5) * 4), { ile = 0.6 }) end
		-- z bliska słup znika, bo zasłaniałby pół ekranu
		local d = (workspace.CurrentCamera.CFrame.Position - z.poz) * V3(1, 0, 1)
		z.slup.Transparency = 1 - 0.28 * math.clamp((d.Magnitude - 24) / 45, 0, 1)
		z.ik.Position = UDim2.fromScale(0.5, 0.5 + math.sin(z.t * 6) * 0.12)
		M.ustaw(z.w, CF(z.poz + V3(0, 0.6 + math.abs(math.sin(z.t * 3)) * 1.1, 0)) * ANG(0, z.t * 1.6, 0), lista, cele)
	end
end
-- koniec walki: łapa i słup światła nie wiszą nad oknem wyniku
function G:koniec()
	local z = self.zloty
	if z and not z.padl then for _, x in z.dod do if x:IsA("BillboardGui") then x.Enabled = false elseif x == z.slup then x.Parent = nil end end end
end
-- najbliższy grat w zasięgu pazurów (samo machanie kota gracza)
function G:obok(poz: Vector3, r: number): boolean
	local r2 = r * r
	for _, x in self.l do
		if not x.padl then
			local a, c = x.cf.X - poz.X, x.cf.Z - poz.Z
			if a * a + c * c < r2 then return true end
		end
	end
	return false
end
function G:zniszcz()
	for _, x in self.l do if not x.padl then M.zniszcz(x.w) end end
	if self.zloty and not self.zloty.padl then
		M.zniszcz(self.zloty.w)
		for _, x in self.zloty.dod do x:Destroy() end
	end
	self.l, self.zloty = {}, nil
end
return G
