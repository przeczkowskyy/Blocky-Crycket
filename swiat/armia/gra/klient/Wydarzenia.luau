--!nonstrict
-- Kocia armia: wydarzenia całego serwera. Pasek odlicza do następnego, a potem dzieje się coś u wszystkich naraz:
-- deszcz rybek (serwer rzuca je koło kota i sprawdza, które złapał), najazd Króla (moduł Najazd) albo złota minuta (więcej złotych i tęczowych kotów).
local Lighting = game:GetService("Lighting")
local W = game:GetService("ReplicatedStorage"):WaitForChild("Armia")
local D, R = require(W:WaitForChild("Dane")), require(W:WaitForChild("Rachunki"))
local M = require(script.Parent.Modele)
local E = require(script.Parent.Efekty)
local K = require(script.Parent.Kamera)
local Dz = require(script.Parent.Dzwiek)
local U = require(script.Parent.Ui)
local G = require(script.Parent.Gracz)
local Hud = require(script.Parent.Hud)
local Wy = { jest = nil :: any } -- jest = wydarzenie, które właśnie trwa
local V3, CF, ANG = Vector3.new, CFrame.new, CFrame.Angles
local sin, abs, pi, rnd, max, min, floor, exp = math.sin, math.abs, math.pi, math.random, math.max, math.min, math.floor, math.exp
local hex, n = U.hex, U.n
local TLO = hex("#3A2147")
local DE = D.DESZCZ

------------------------------------------------------------------ pasek: w domu nad misjami, w walce tylko podczas wydarzenia
local p = {}
function Wy.buduj()
	local r = Hud.elementy().korzen
	p.f = U.plytka(r, { size = UDim2.fromOffset(236, 46), pos = UDim2.new(1, -16, 0, 196), kotw = Vector2.new(1, 0), rog = 16, przycisk = true, z = 2 })
	p.pas = n("Frame", { Size = UDim2.fromScale(0, 1), BackgroundColor3 = Color3.new(1, 1, 1), BackgroundTransparency = 0.72, ZIndex = 3 }, p.f)
	U.rog(p.pas, 16)
	p.ik = U.ikona(p.f, "ryba", { size = UDim2.fromOffset(50, 50), pos = UDim2.new(0, -4, 0.5, 0), kotw = Vector2.new(0, 0.5), z = 5 })
	p.t = U.tekst(p.f, "", 19, { size = UDim2.new(1, -56, 0, 23), pos = UDim2.fromOffset(49, 2), z = 5, maks = true, x = Enum.TextXAlignment.Left })
	p.c = U.tekst(p.f, "", 18, { size = UDim2.new(1, -56, 0, 20), pos = UDim2.fromOffset(49, 23), z = 5, maks = true, x = Enum.TextXAlignment.Left, kolor = U.K.zolty })
	p.f.Visible = false
	p.s = U.klik(p.f, function()
		if Wy.jest and Wy.jest.id == "krol" and Hud.tryb == "dom" and Wy.naKrola then Wy.naKrola(); return end
		local w = R.wydarzenie(workspace:GetServerTimeNow(), workspace:GetAttribute("Wydarzenia"))
		Hud.komunikat(w.nazwa .. ": " .. w.pod, hex(w.kolor), 4, w.ikona)
	end)
end

------------------------------------------------------------------ barwa całego obrazu na czas wydarzenia
local barwa = Instance.new("ColorCorrectionEffect")
barwa.Name = "ArmiaWydarzenie"
barwa.Parent = Lighting
local BARWY = { deszcz = { hex("#EAF6FF"), 0.14, 0 }, krol = { hex("#FFE3E6"), 0.12, 0 }, zloto = { hex("#FFE9B8"), 0.16, 0.02 } }
local function ustawBarwe(id: string?)
	local b = id and BARWY[id]
	U.ruch(barwa, 0.8, { TintColor = if b then b[1] else Color3.new(1, 1, 1), Saturation = if b then b[2] else 0, Brightness = if b then b[3] else 0 })
end

------------------------------------------------------------------ rybki w tle: leci ich dużo, ale tych nie da się złapać
local tlo = {}
local KOLORY = { hex("#FFA62B"), hex("#FF8A3D"), hex("#FFD23F"), hex("#FF7FA8"), hex("#5CCBFF"), hex("#FFA62B") }
local function nowaWTle(q, przy: Vector3, start: boolean)
	q.x, q.z = przy.X + (rnd() - 0.5) * 92, przy.Z - 12 - rnd() * 58
	q.y = if start then 20 + rnd() * 60 else 46 + rnd() * 22
	q.v, q.o, q.os = 24 + rnd() * 16, rnd() * 6, V3(rnd() - 0.5, rnd() - 0.5, rnd() - 0.5).Unit
end
local function deszczTla(dt: number, pada: boolean, przy: Vector3, lista, cele)
	local ile = if pada then floor(38 * E.jakosc + 0.5) else 0
	while #tlo < ile do
		local c = M.barwna(M.dane.rzeczy.ryba.cz.Rzecz, KOLORY[rnd(#KOLORY)], 1.3 + rnd() * 1.1, workspace)
		c.CastShadow = false
		local q = { p = c }
		nowaWTle(q, przy, true)
		table.insert(tlo, q)
	end
	for i = #tlo, 1, -1 do
		local q = tlo[i]
		q.y -= q.v * dt
		q.o += dt * 5
		if q.y < 0.8 then
			if rnd() < 0.2 then E.pyl("pop", V3(q.x, 1, q.z), { skala = 0.8, ile = 0.5 }) end
			if i > ile then
				q.p:Destroy()
				table.remove(tlo, i)
				continue
			end
			nowaWTle(q, przy, false)
		end
		table.insert(lista, q.p)
		table.insert(cele, CF(q.x, q.y, q.z) * CFrame.fromAxisAngle(q.os, q.o))
	end
end

------------------------------------------------------------------ rybki do złapania: żółte koło pokazuje, gdzie spadnie
local moje: { [number]: any } = {}
local seria, seriaT, suma = 0, 0, 0
-- 1 zwykła, 2 złota, 3 tęczowa: coraz większe i warte więcej
local RODZAJE = {
	{ skala = 2.2, kolor = hex("#FF9F2E"), krag = hex("#FFE46B"), sr = 5.2 },
	{ skala = 3, kolor = hex("#FFD21F"), krag = hex("#FFF3A6"), sr = 7, napis = "GOLDEN FISH!", nk = hex("#FFE46B") },
	{ skala = 4, krag = hex("#FF9AD0"), sr = 9.5, napis = "RAINBOW FISH!", nk = hex("#FF9AD0") },
}
function Wy.rybka(x)
	local r = RODZAJE[x.r or 1]
	local c = M.barwna(M.dane.rzeczy.ryba.cz.Rzecz, r.kolor, r.skala, workspace)
	c.CastShadow = false
	local k = M.krag(r.sr, 0.14, r.krag, workspace)
	k.Material, k.Transparency = Enum.Material.Neon, 0.45
	k.CFrame = CF(x.x, 0.66, x.z)
	moje[x.nr] = { p = c, k = k, x = x.x, z = x.z, t = 0, o = rnd() * 6, r = r, rodz = x.r or 1, bl = 0 }
	if x.r == 3 and Hud.tryb ~= "nic" then Dz.graj("szczescie"); Hud.komunikat("A RAINBOW FISH IS FALLING! RUN!", hex("#FF9AD0"), 3.5, "ryba") end
end
local function usun(nr: number)
	local q = moje[nr]
	if not q then return end
	moje[nr] = nil
	q.p:Destroy()
	q.k:Destroy()
end
function Wy.zlapana(x)
	local q = moje[x.nr]
	if not q then return end
	local z = V3(q.x, 2.5, q.z)
	usun(x.nr)
	seria = if seriaT > 0 then seria + 1 else 1
	seriaT = 3.2
	suma += x.ile
	E.napis(z + V3(0, 3, 0), "+" .. R.skrot(x.ile), { kolor = q.r.nk or hex("#FFE46B"), wielkosc = 40 + min(20, seria * 2) + (q.rodz - 1) * 14, czas = 0.9, wznos = 2, gora = 0.42 })
	if q.rodz > 1 then
		E.napis(z + V3(0, 8, 0), q.r.napis, { waga = 3, kolor = q.r.nk, wielkosc = 46 + q.rodz * 8, czas = 1.3, wznos = 5 })
		E.pyl("gwiazdozbior", z + V3(0, 3, 0), { kolor = q.r.nk, ile = q.rodz * 0.5 })
		E.pyl("fala", V3(z.X, 0.8, z.Z), { skala = 0.5 * q.rodz, kolor = q.r.nk })
		K.kop(3 * q.rodz)
		Dz.graj(if q.rodz == 3 then "fanfara2" else "ulepsz")
	end
	E.pyl("zloto", z, { skala = 1.6 })
	E.pyl("gwiazdki", z, { skala = 1.6, ile = 2 })
	E.rybki(z, ({ 2, 5, 12 })[q.rodz], Wy.kot)
	Dz.graj("moneta", { tempo = 0.9 + min(1.1, seria * 0.07) })
	if seria % 10 == 0 then
		E.napis(z + V3(0, 8, 0), "x" .. seria .. " FISH FRENZY!", { waga = 3, kolor = hex("#8CE8FF"), wielkosc = 58, czas = 1.3, wznos = 5 })
		Dz.graj("szczescie", { glosnosc = 0.6 })
	end
end
local function rybkiDoZlapania(dt: number, teraz: number, lista, cele)
	for nr, q in moje do
		q.t += dt
		local u = q.t / DE.spada
		local zostalo = DE.spada + DE.lezy - q.t
		if zostalo <= 0 then
			E.pyl("pop", V3(q.x, 1.5, q.z), { ile = 0.6 })
			usun(nr)
			continue
		end
		local y, obr
		if u < 1 then
			y = 1.5 + 44 * (1 - u * u)
			obr = ANG(q.t * 9, q.o, 0)
		else
			if not q.lad then
				q.lad = true
				E.pyl("kurz", V3(q.x, 0.8, q.z), { skala = 1.1 })
				Dz.graj("plusk", { tempo = 1.5 + rnd() * 0.3, glosnosc = 0.28, co = 0.2 })
			end
			-- leży i podskakuje, jak to rybka
			y = 0.4 + q.r.skala * 0.45 + abs(sin(q.t * 7 + q.o)) * 1.5
			obr = ANG(0, q.o + q.t * 1.6, sin(q.t * 14 + q.o) * 0.6)
		end
		if q.rodz > 1 then
			q.bl -= dt
			if q.bl <= 0 then q.bl = 0.16; E.pyl("zloto", V3(q.x, y, q.z), { skala = q.rodz * 0.8, ile = 0.5, kolor = if q.rodz == 3 then Color3.fromHSV(teraz % 1, 0.5, 1) else nil }) end
		end
		q.k.Transparency = if u < 1 then 0.75 - 0.35 * u else 0.5 + 0.2 * sin(teraz * 7)
		local miga = zostalo < 1.8 and floor(zostalo * 9) % 2 == 0
		q.p.LocalTransparencyModifier = if miga then 0.7 else 0
		table.insert(lista, q.p)
		table.insert(cele, CF(q.x, y, q.z) * obr)
	end
end

------------------------------------------------------------------ klatka
-- wolny = gracz patrzy na dom albo walkę (nie na otwieranie pudła ani scenę); start wydarzenia ogłaszamy dopiero wtedy
local tikT, bylo, ogloszone, odlicz, blyskT = 0, nil, nil, nil, 0
Wy.kot = function(): Vector3? return nil end -- podstawia Start: gdzie jest kot gracza
function Wy.krok(dt: number, teraz: number, wolny: boolean, lista, cele)
	local poz = Wy.kot()
	seriaT -= dt
	tikT -= dt
	if tikT <= 0 then
		tikT = 0.25
		local w, trwa, ile = R.wydarzenie(workspace:GetServerTimeNow(), workspace:GetAttribute("Wydarzenia"))
		if workspace:GetAttribute("Wydarzenia") == nil then return end
		if trwa and w.id == "krol" and workspace:GetAttribute("Krol") == 0 then
			-- Król już padł: pasek od razu odlicza do następnego wydarzenia
			local w2, _, ile2 = R.wydarzenie(workspace:GetServerTimeNow() + ile + 0.5, workspace:GetAttribute("Wydarzenia"))
			w, trwa, ile = w2, false, ile + ile2 + 0.5
		end
		local id = if trwa then w.id else nil
		if id ~= bylo then
			if bylo == "deszcz" and suma > 0 and wolny then Hud.komunikat("FISH RAIN IS OVER. YOU CAUGHT " .. R.skrot(suma) .. " FISH!", hex("#8CE8FF"), 5, "ryba") end
			bylo, suma, seria = id, 0, 0
			Wy.jest = if trwa then w else nil
			ustawBarwe(id)
			Hud.wydarzenie(Wy.jest)
			if U.otwarte and U.otwarte.nazwa == "pudla" and Wy.naZmiane then Wy.naZmiane() end
		end
		-- wielki napis czeka, aż gracz zamknie okno albo ekran nagród: nie wyrzuca nikogo ze sklepu i nie kładzie się na wyniku
		if trwa and ogloszone ~= id and wolny and ile > 6 and not U.otwarte and (Hud.tryb == "dom" or Hud.tryb == "walka") then
			ogloszone = id
			Hud.duzy(w.nazwa .. "!", { roz = 108, kolor = hex(w.kolor), pod = if id == "krol" and Hud.tryb ~= "dom" then "FINISH YOUR FIGHT AND JOIN!" else w.pod, czas = if id == "krol" and Hud.tryb == "dom" then 1.6 else 2.6, y = 0.3, od = 3.4 })
			Hud.blysk(hex(w.kolor), 0.6, 0.55)
			K.wstrzasnij(0.9, 0.5)
			Dz.graj("fanfara3")
			Dz.graj("tlum", { glosnosc = 0.7 })
		elseif not trwa then ogloszone = nil end
		-- pasek
		local walka = Hud.tryb == "walka"
		local widac = wolny and G.p ~= nil and G.p.rekord >= 1 and (if walka then trwa else Hud.tryb == "dom") -- przy wyniku zasłaniał nagrody
		p.f.Visible = widac
		if widac then
			-- w walce po lewej, pod życiem kota: po prawej wchodziłby na licznik serii
			p.f.AnchorPoint = Vector2.new(if walka then 0 else 1, 0)
			p.f.Size, p.f.Position = UDim2.fromOffset(if walka then 168 else 236, 46), if walka then UDim2.fromOffset(14, 104) else UDim2.new(1, -16, 0, 196)
			U.zmienIkone(p.ik, w.ikona)
			p.f.BackgroundColor3 = if trwa then hex(w.kolor):Lerp(TLO, 0.25) else U.K.plyta
			p.f.BackgroundTransparency = if trwa then 0 else 0.28
			p.t.Text = if walka then w.krotko else w.nazwa .. (if trwa then "!" else "")
			p.c.Text = if trwa then R.czas(ile) .. (if walka then "" else " LEFT") else "IN " .. R.czas(ile)
			p.c.TextColor3 = if trwa then Color3.new(1, 1, 1) elseif ile <= 15 then hex("#9CF58C") else U.K.zolty
			p.pas.Size = UDim2.fromScale(if trwa then max(0.02, ile / D.WYDARZENIA.trwa) else 0, 1)
			-- ostatnie sekundy tykają
			local s = math.ceil(ile)
			if not trwa and s <= 5 and s ~= odlicz then odlicz = s; Dz.graj("klik2", { tempo = 1 + (5 - s) * 0.08 }); p.s.Scale = 1.16; U.ruch(p.s, 0.3, { Scale = 1 }, Enum.EasingStyle.Back) end
		end
	end
	if Wy.jest and p.f.Visible then p.ik.Rotation = sin(teraz * 6) * 12 elseif p.ik.Rotation ~= 0 then p.ik.Rotation = 0 end
	if not poz then return end
	deszczTla(dt, wolny and Wy.jest ~= nil and Wy.jest.id == "deszcz", poz, lista, cele)
	rybkiDoZlapania(dt, teraz, lista, cele)
	if wolny and Wy.jest and Wy.jest.id == "zloto" then
		blyskT -= dt
		if blyskT <= 0 then
			blyskT = 0.09
			E.pyl("zloto", poz + V3((rnd() - 0.5) * 60, 4 + rnd() * 22, -6 - rnd() * 46), { skala = 1.5 + rnd(), ile = 0.4 })
		end
	end
end
return Wy
