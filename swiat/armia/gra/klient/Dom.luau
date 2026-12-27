--!nonstrict
-- Kocia armia: dom gracza. Koty z talii leżą na poduszkach i łowią rybki, brama pokazuje, czyj to tor, tablice stoją na promenadzie.
local W = game:GetService("ReplicatedStorage"):WaitForChild("Armia")
local D, R = require(W:WaitForChild("Dane")), require(W:WaitForChild("Rachunki"))
local M = require(script.Parent.Modele)
local Kot = require(script.Parent.Kot)
local E = require(script.Parent.Efekty)
local U = require(script.Parent.Ui)
local G = require(script.Parent.Gracz)
local Dom = { ukryte = false, cicho = false }
local V3, CF, ANG, pi, rnd = Vector3.new, CFrame.new, CFrame.Angles, math.pi, math.random
local hex = Color3.fromHex
-- miejsca na poduszki: x, z, obrót (przodem do środka dywanu, bokiem do kamery)
local MIEJSCA = { { -13.5, 9, 0.35 }, { 13.5, 9, -0.35 }, { -19, 23, 0.75 }, { 19, 23, -0.75 }, { 0, 5.5, 0 } }
local folder = Instance.new("Folder")
folder.Name = "ArmiaDom"
folder.Parent = workspace
local ekrany = Instance.new("Folder")
ekrany.Name = "ArmiaTablice"
ekrany.Parent = game:GetService("Players").LocalPlayer:WaitForChild("PlayerGui")
local plansze: { [number]: any } = {}
local kuchnia = workspace:WaitForChild("Kuchnia", 20)

-- napis na płaskiej, niewidzialnej płytce
local function tabliczka(cf: CFrame, w: number, h: number, px: number)
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.Transparency, p.CastShadow = true, false, false, false, 1, false
	p.Size, p.CFrame, p.Parent = V3(w, h, 0.1), cf, folder
	local g = Instance.new("SurfaceGui")
	g.Adornee, g.Face, g.SizingMode, g.PixelsPerStud, g.LightInfluence, g.MaxDistance = p, Enum.NormalId.Front, Enum.SurfaceGuiSizingMode.PixelsPerStud, px, 0, 420
	g.ResetOnSpawn = false
	g.Parent = ekrany
	return g, p
end
local function plansza(nr: number)
	local q = plansze[nr]
	if q then return q end
	local x0 = (nr - 4.5) * 64
	q = { x0 = x0, koty = {}, klucz = "", poduszki = {}, akum = rnd() }
	local g = tabliczka(CF(x0, 16.6, 2.65) * ANG(0, pi, 0), 32, 6.8, 22)
	q.t1 = U.tekst(g, "", 92, { size = UDim2.new(1, -20, 0.62, 0), pos = UDim2.fromOffset(10, 2), maks = true })
	q.t2 = U.tekst(g, "", 44, { size = UDim2.new(1, -20, 0.34, 0), pos = UDim2.new(0, 10, 0.62, 0), maks = true, kolor = hex("#FFE46B") })
	q.brama = kuchnia and kuchnia.Bramy:FindFirstChild("Brama" .. nr)
	q.gui = g
	plansze[nr] = q
	return q
end
-- opis z serwera: { tor, nazwa, etap, talia, zycia }; nil = pusty tor
function Dom.ustaw(nr: number, opis)
	local q = plansza(nr)
	if not opis then
		q.t1.Text, q.t2.Text = "FREE HOME", ""
		for _, k in q.koty do k.k:zniszcz() end
		q.koty, q.klucz = {}, ""
		for _, p in q.poduszki do p:Destroy() end
		q.poduszki = {}
		return
	end
	q.opis = opis
	q.t1.Text = string.upper(opis.nazwa)
	q.t2.Text = (if D.pietro(opis.etap) then "DREAM FLOOR " .. D.pietro(opis.etap) else "BASE " .. opis.etap) .. (if opis.zycia > 0 then "   LIFE " .. opis.zycia else "")
	Dom.koty(nr, opis.talia)
end
function Dom.koty(nr: number, talia)
	local q = plansza(nr)
	local kl = {}
	for _, w in talia do table.insert(kl, w.id .. (w.war or 1)) end
	local klucz = table.concat(kl, ",")
	if klucz == q.klucz then return end
	q.klucz = klucz
	for _, k in q.koty do k.k:zniszcz() end
	q.koty = {}
	for i, w in talia do
		local m = MIEJSCA[i]
		if not m then break end
		local s = if (D.koty[w.id].skala or 1) > 1.3 then 0.8 else 1
		local cf = CF(q.x0 + m[1], 2.1, m[2]) * ANG(0, pi + m[3], 0)
		if not q.poduszki[i] then
			local o = M.dane.kuchnia.poduszka.cz.Rzecz
			local p = M.czesc(o, nil, 1, folder)
			p.CFrame = CF(q.x0 + m[1], 0, m[2]) * ANG(0, m[3], 0) * M.przesun(o)
			if q.schowany then p.Parent = nil end
			q.poduszki[i] = p
		end
		local k = Kot.nowy(w.id, { war = w.war, skala = s, rodzic = folder, klip = "idle" })
		if q.schowany then k.folder.Parent = nil end
		table.insert(q.koty, { k = k, cf = cf, id = w.id })
	end
	for i = #talia + 1, #q.poduszki do if q.poduszki[i] then q.poduszki[i]:Destroy(); q.poduszki[i] = nil end end
end
-- w walce koty nie mogą być naraz w domu i na torze
function Dom.widac(nr: number, tak: boolean)
	local q = plansze[nr]
	if not q or q.schowany == not tak then return end
	q.schowany = not tak
	for _, k in q.koty do k.k.folder.Parent = if tak then folder else nil end
	for _, p in q.poduszki do p.Parent = if tak then folder else nil end
end
-- brama własnego toru znika w walce, bo stałaby przed kamerą
function Dom.brama(nr: number, widac: boolean)
	local q = plansza(nr)
	if q.brama then q.brama.LocalTransparencyModifier = if widac then 0 else 1 end
	q.gui.Enabled = widac
end
function Dom.radosc(nr: number)
	local q = plansze[nr]
	if not q then return end
	q.rad = 3
end
function Dom.krok(dt: number, teraz: number, moj: number, lista, cele)
	for nr, q in plansze do
		if q.schowany or #q.koty == 0 then continue end
		-- cudze koty odświeżane rzadziej
		q.akum += dt
		local co = if nr == moj then 0 elseif math.abs(nr - moj) <= 1 then 0.05 else 0.14
		if q.akum < co then continue end
		local d = q.akum
		q.akum = 0
		if q.rad then q.rad -= d; if q.rad <= 0 then q.rad = nil end end
		for i, k in q.koty do
			k.k:klip(if q.rad then "wiwat" else "idle", { pred = if q.rad then 1.1 else 0.8 })
			k.k:krok(d, k.cf, lista, cele)
		end
		if nr == moj and G.p and G.p.dochod > 0 and not Dom.ukryte and not Dom.cicho then
			q.zar = (q.zar or 0) + d
			if q.zar > 2.4 then
				q.zar = 0
				q.kto = (q.kto or 0) % #q.koty + 1
				local k = q.koty[q.kto]
				local ile = G.p.dochod * 2.4
				if ile >= 1 and (workspace.CurrentCamera.CFrame.Position - k.cf.Position).Magnitude < 130 then E.napis(k.cf.Position + V3(0, 6.5, 0), "+" .. R.skrot(ile), { kolor = hex("#9CF58C"), wielkosc = 26, czas = 1.1, wznos = 0.8, gora = 0.4 }) end
			end
		end
	end
end

------------------------------------------------------------------ tablice na promenadzie
local tab = {}
function Dom.tablice()
	for i, x in { -64, 64 } do
		local g = tabliczka(CF(x, 15, 86.2), 21, 17, 26)
		tab[i] = g
	end
	local g = tab[2]
	U.tekst(g, "LIKE THE GAME!", 76, { size = UDim2.new(1, -20, 0, 90), pos = UDim2.fromOffset(10, 24), maks = true, kolor = hex("#FF9ECF") })
	U.tekst(g, "FREE FISH CODE", 44, { size = UDim2.new(1, -20, 0, 60), pos = UDim2.fromOffset(10, 140), maks = true })
	U.tekst(g, "MEOW", 120, { size = UDim2.new(1, -20, 0, 130), pos = UDim2.fromOffset(10, 200), maks = true, kolor = hex("#FFE46B") })
	U.tekst(g, "REWARDS → CODES", 38, { size = UDim2.new(1, -20, 0, 50), pos = UDim2.fromOffset(10, 350), maks = true })
end
function Dom.ranking(l)
	local g = tab[1]
	if not g then return end
	g:ClearAllChildren()
	U.tekst(g, "TOP ARMIES", 66, { size = UDim2.new(1, -20, 0, 74), pos = UDim2.fromOffset(10, 12), maks = true, kolor = hex("#FFE46B") })
	if #l == 0 then U.tekst(g, "SMASH BASE 1\nAND BE FIRST!", 46, { size = UDim2.new(1, -20, 0, 200), pos = UDim2.fromOffset(10, 140), maks = true }) end
	for i, x in l do
		if i > 8 then break end
		U.tekst(g, i .. ". " .. x.nazwa, 34, { size = UDim2.new(0.66, -20, 0, 40), pos = UDim2.fromOffset(18, 56 + i * 42), x = Enum.TextXAlignment.Left, maks = true, kolor = if i == 1 then hex("#FFE46B") else nil })
		U.tekst(g, (if x.zycia > 0 then "L" .. x.zycia .. " · " else "") .. "BASE " .. x.baza, 32, { size = UDim2.new(0.34, -10, 0, 40), pos = UDim2.new(0.66, 0, 0, 56 + i * 42), x = Enum.TextXAlignment.Right, maks = true })
	end
end
return Dom
