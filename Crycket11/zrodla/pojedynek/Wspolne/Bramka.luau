--!native
-- Bramka: słupki i siatka, która naprawdę ugina się od piłki. Układ bramki: +Z wychodzi z bramki w stronę boiska.
local AssetService = game:GetService("AssetService")
local L = require(script.Parent.Klocki)
local V3, CF, RGB = Vector3.new, CFrame.new, Color3.fromRGB
local exp, max = math.exp, math.max
local B = {}
B.__index = B
local SZER, WYS, GL_D, GL_G = 6.2, 7.4, 3.6, 1.5 -- pół szerokości, wysokość, głębokość na dole i na górze
function B.tyl(y) return -(GL_D + (GL_G - GL_D) * y / WYS) end

function B.nowa(dom, cf)
	local s = setmetatable({ cf = cf, slupki = {}, spokoj = false, zar = -1 }, B)
	local function rura(a, b, r, kolor)
		local p = Instance.new("Part")
		p.Name, p.Shape, p.Material, p.Color = "Bramka", Enum.PartType.Cylinder, Enum.Material.SmoothPlastic, kolor
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
		a, b = cf * a, cf * b
		p.Size = V3((b - a).Magnitude + r, 2 * r, 2 * r)
		p.CFrame = CFrame.lookAt((a + b) / 2, b) * CFrame.Angles(0, math.pi / 2, 0)
		p.Parent = dom
		table.insert(s.slupki, { p = p, k = kolor })
	end
	local BI, SZ = RGB(236, 242, 255), RGB(176, 192, 228)
	for _, x in { -SZER, SZER } do
		rura(V3(x, 0, 0), V3(x, WYS, 0), 0.22, BI)
		rura(V3(x, WYS, 0), V3(x, WYS, -GL_G), 0.11, SZ)
		rura(V3(x, WYS, -GL_G), V3(x, 0, -GL_D), 0.11, SZ)
		rura(V3(x, 0, 0), V3(x, 0, -GL_D), 0.11, SZ)
	end
	rura(V3(-SZER, WYS, 0), V3(SZER, WYS, 0), 0.22, BI)
	rura(V3(-SZER, 0, -GL_D), V3(SZER, 0, -GL_D), 0.11, SZ)

	-- siatka: każda nitka to łamana, której punkty odsuwa uderzenie
	local em = AssetService:CreateEditableMesh()
	L.naroza(em, 9)
	local kol = em:AddColor(RGB(214, 226, 255), 0.80)
	s.nitki = {}
	local function nitka(n, f, bok)
		local t = { bok = bok * 0.028, p = {}, a = {}, b = {} }
		for i = 0, n do
			local p = f(i / n)
			t.p[i], t.a[i], t.b[i] = p, em:AddVertex(p - t.bok), em:AddVertex(p + t.bok)
			if i > 0 then
				em:SetFaceColors(em:AddTriangle(t.a[i - 1], t.a[i], t.b[i - 1]), { kol, kol, kol })
				em:SetFaceColors(em:AddTriangle(t.b[i - 1], t.a[i], t.b[i]), { kol, kol, kol })
			end
		end
		table.insert(s.nitki, t)
	end
	local X, Y, Z = Vector3.xAxis, Vector3.yAxis, Vector3.zAxis
	for i = 0, 22 do
		local x = -SZER + 2 * SZER * i / 22
		nitka(18, function(q) return V3(x, WYS * q, B.tyl(WYS * q)) end, X)
		nitka(4, function(q) return V3(x, WYS, -GL_G * q) end, X)
	end
	for i = 0, 13 do
		local y = WYS * i / 13
		nitka(30, function(q) return V3(-SZER + 2 * SZER * q, y, B.tyl(y)) end, Y)
		for _, x in { -SZER, SZER } do nitka(4, function(q) return V3(x, y, B.tyl(y) * q) end, Y) end
	end
	for i = 1, 2 do nitka(22, function(q) return V3(-SZER + 2 * SZER * q, WYS, -GL_G * i / 3) end, Z) end
	for i = 1, 5 do
		for _, x in { -SZER, SZER } do nitka(8, function(q) return V3(x, WYS * q, B.tyl(WYS * q) * i / 6) end, Z) end
	end
	s.em = L.zywa(em)
	local m = L.czesc(s.em, Enum.Material.SmoothPlastic, 0.02, true)
	m.Name, m.DoubleSided, m.CFrame, m.Parent = "Siatka", true, cf, dom
	s.siatka = m
	return s
end

-- łuna ognia na słupkach i siatce, 0–1
function B:swiec(x, kolor) -- kolor: barwa, w którą przechodzą słupki i siatka
	x = math.floor(x * 50 + 0.5) / 50
	if x == self.zar then return end
	self.zar = x
	for _, r in self.slupki do r.p.Color = r.k:Lerp(kolor, x) end
	self.siatka.Color = Color3.new(1, 1, 1):Lerp(kolor, x)
end
-- punkt: miejsce trafienia w układzie bramki, moc: ugięcie w studach (ujemne = odbicie), fala: drobne drżenie po trafieniu
function B:ustaw(punkt, moc, fala, faza)
	local cicho = math.abs(moc) < 0.002 and fala < 0.002
	if cicho and self.spokoj then return end
	self.spokoj = cicho
	local em = self.em
	for _, n in self.nitki do
		for i, p in n.p do
			local od = p - punkt
			local r2 = od:Dot(od)
			-- brzegi trzymają się słupków
			local luz = max(0, 1 - (math.abs(p.X) / SZER) ^ 4) * max(0, 1 - (p.Y / WYS) ^ 6) * math.min(1, -p.Z / 1.2)
			local d = moc * exp(-r2 / 5.5) + fala * math.sin(math.sqrt(r2) * 1.7 - faza) * exp(-r2 / 30)
			local q = p + V3(0, 0, -d * luz) - (if r2 > 0.01 then od * (0.10 * moc * exp(-r2 / 7) * luz) else Vector3.zero)
			em:SetPosition(n.a[i], q - n.bok)
			em:SetPosition(n.b[i], q + n.bok)
		end
	end
end
return B
