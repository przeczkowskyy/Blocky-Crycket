--!nonstrict
-- Kocia armia: stała część miejsca (uruchamia wdroz.py w trybie edycji). Kuchnia, zderzenia, światło, postać, ustawienia.
--[[ZASOBY]]
local RS, L = game:GetService("ReplicatedStorage"), game:GetService("Lighting")
local StarterPlayer, StarterGui = game:GetService("StarterPlayer"), game:GetService("StarterGui")
local SP = StarterPlayer:FindFirstChildOfClass("StarterPlayerScripts")
local function dane(nazwa)
	local m = SP.Armia:FindFirstChild(nazwa)
	if not m then return nil end
	local kopia = m:Clone()
	kopia.Parent = RS
	local ok, w = pcall(require, kopia)
	kopia:Destroy()
	return if ok then w else nil
end
local DM, DL, D3 = dane("DaneModeli"), dane("DaneLazienki"), dane("DaneSwiatow3")
local S = RS.ArmiaModele.Siatki
local V3, CF, ANG, pi = Vector3.new, CFrame.new, CFrame.Angles, math.pi
local hex = Color3.fromHex
local function url(n) return "rbxassetid://" .. string.format("%d", Z[n]) end
local los

local stara = workspace:FindFirstChild("Kuchnia")
if stara then stara:Destroy() end
for _, n in { "Baseplate", "SpawnLocation" } do local x = workspace:FindFirstChild(n); if x then x:Destroy() end end
local K = Instance.new("Folder"); K.Name = "Kuchnia"; K:SetAttribute("Wygenerowane", true)
local function folder(n, rodzic) local f = Instance.new("Folder"); f.Name, f.Parent = n, rodzic; return f end
-- stałe części: takie same w każdym pokoju, więc podmiana wystroju ich nie rusza
local fZderz, fBramy, fTablice = folder("Zderzenia", K), folder("Bramy", K), folder("Tablice", K)
local fMeble, fTory, fRzeczy, fPlansza -- foldery pokoju, który właśnie powstaje

-- jedna rzecz; obrot w radianach (pi = przodem do gracza)
local brak = {}
local function rzecz(id, x, y, z, obrot, s, o)
	o = o or {}
	local op = (D3 and D3.kuchnia[id]) or (DL and DL.kuchnia[id]) or DM.kuchnia[id] or (DL and DL.rzeczy[id]) or DM.rzeczy[id]
	local d = op and op.cz.Rzecz
	if not d or not S:FindFirstChild(d[1]) then brak[id] = true; return nil end
	local p = S[d[1]]:Clone()
	s = s or 1
	p.Name = id
	p.Size = V3(d[5], d[6], d[7]) * s
	p.CFrame = CF(x, y, z) * ANG(0, obrot or 0, 0) * CF(V3(d[2], d[3], d[4]) * s) * ANG(0, pi, 0)
	p.CastShadow = o.cien ~= false
	p.CanCollide = o.twarde == true
	p.Parent = o.rodzic or fRzeczy
	return p
end
local function klocek(n, rozmiar, cf, rodzic, o)
	local p = Instance.new("Part")
	p.Name, p.Size, p.CFrame, p.Anchored, p.CanTouch, p.CanQuery, p.CanCollide = n, rozmiar, cf, true, false, false, false
	p.TopSurface, p.BottomSurface, p.Material = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth, Enum.Material.SmoothPlastic
	p.CastShadow = false
	for k, v in o or {} do (p :: any)[k] = v end
	p.Parent = rodzic
	return p
end
-- gładki krążek jednego koloru
local function krag(srednica: number, gr: number, kolor: Color3, cf: CFrame, rodzic)
	local p = S.krag:Clone()
	p.Name, p.Size, p.Color, p.CFrame, p.Parent = "krag", V3(srednica, gr, srednica), kolor, cf, rodzic
	return p
end
local function tekstura(p, obraz, sciana, plytka, o)
	if not Z[obraz] then brak["obraz " .. obraz] = true; return end
	local t = Instance.new("Texture")
	t.Texture, t.Face, t.StudsPerTileU, t.StudsPerTileV = url(obraz), sciana, plytka, plytka
	for k, v in o or {} do (t :: any)[k] = v end
	t.Parent = p
end
local TOP, FRONT, BACK, LEFT, RIGHT = Enum.NormalId.Top, Enum.NormalId.Front, Enum.NormalId.Back, Enum.NormalId.Left, Enum.NormalId.Right
local X, ZP, ZT, WYS = 356, -268, 176, 250 -- pół szerokości, ściana z szafkami, ściana za stołem, wysokość

------------------------------------------------------------------ pokój: te same wymiary i miejsca, inny wystrój
local function pokoj(o)
	los = Random.new(o.ziarno)
	local W = Instance.new("Folder")
	W.Name = "Wystroj"
	W:SetAttribute("Wygenerowane", true)
	fMeble, fTory, fRzeczy, fPlansza = folder("Meble", W), folder("Tory", W), folder("Rzeczy", W), folder("Pokoj", W)
	-- podłoga i ściany
	local srodek = (ZT + ZP) / 2
	local pod = klocek("Podloga", V3(X * 2, 4, ZT - ZP), CF(0, -2, srodek), fPlansza, { Color = hex(o.podloga), Reflectance = o.polysk or 0 })
	tekstura(pod, o.t_podloga, TOP, 56)
	for _, q in { { "ScianaPrzod", V3(X * 2, WYS, 4), CF(0, WYS / 2, ZP - 2), BACK }, { "ScianaTyl", V3(X * 2, WYS, 4), CF(0, WYS / 2, ZT + 2), FRONT }, { "ScianaL", V3(4, WYS, ZT - ZP), CF(-X - 2, WYS / 2, srodek), RIGHT }, { "ScianaP", V3(4, WYS, ZT - ZP), CF(X + 2, WYS / 2, srodek), LEFT } } do
		tekstura(klocek(q[1], q[2], q[3], fPlansza, { Color = hex(o.sciana) }), o.t_tapeta, q[4], 72)
	end
	klocek("Sufit", V3(X * 2, 4, ZT - ZP), CF(0, WYS + 2, srodek), fPlansza, { Color = hex(o.sufit) })
	-- pas kafelków na ścianach (w łazience dookoła i wyżej)
	local y0, y1 = o.kafelki[1], o.kafelki[2]
	tekstura(klocek("Plytki", V3(if o.dookola then X * 2 else 512, y1 - y0, 1), CF(0, (y0 + y1) / 2, ZP + 0.4), fPlansza, { Color = hex(o.kafelek), Reflectance = o.polysk or 0 }), o.t_sciana, BACK, 46)
	if o.dookola then
		tekstura(klocek("Plytki", V3(X * 2, y1 - y0, 1), CF(0, (y0 + y1) / 2, ZT - 0.4), fPlansza, { Color = hex(o.kafelek) }), o.t_sciana, FRONT, 46)
		tekstura(klocek("Plytki", V3(1, y1 - y0, ZT - ZP), CF(-X + 0.4, (y0 + y1) / 2, srodek), fPlansza, { Color = hex(o.kafelek) }), o.t_sciana, RIGHT, 46)
		tekstura(klocek("Plytki", V3(1, y1 - y0, ZT - ZP), CF(X - 0.4, (y0 + y1) / 2, srodek), fPlansza, { Color = hex(o.kafelek) }), o.t_sciana, LEFT, 46)
		-- kolorowa listwa nad kafelkami
		for _, q in { { V3(X * 2, 5, 2.4), CF(0, y1 + 2, ZP + 1) }, { V3(X * 2, 5, 2.4), CF(0, y1 + 2, ZT - 1) }, { V3(2.4, 5, ZT - ZP), CF(-X + 1, y1 + 2, srodek) }, { V3(2.4, 5, ZT - ZP), CF(X - 1, y1 + 2, srodek) } } do
			klocek("Listwa", q[1], q[2], fPlansza, { Color = hex(o.akcent) })
		end
	end
	-- listwy przy podłodze
	for _, q in { { V3(X * 2, 9, 2), CF(0, 4.5, ZT - 1) }, { V3(2, 9, ZT - ZP), CF(-X + 1, 4.5, srodek) }, { V3(2, 9, ZT - ZP), CF(X - 1, 4.5, srodek) } } do
		klocek("Listwa", q[1], q[2], fPlansza, { Color = hex(o.listwa) })
	end
	-- meble: szafki na końcu torów i reszta z listy { id, x, y, z, obrót, skala }
	for i = 1, 8 do
		local x0 = (i - 4.5) * 64
		rzecz(o.szafka, x0, 0, -224, pi, 1, { rodzic = fMeble })
		-- świecące wnętrze szafki: cel biegu ma być widać od domu, a czarna dziura go chowała
		local zg, sw, sh = o.glab.z or -266.6, o.glab.w or 44, o.glab.h or 61.6
		local neon = { Color = hex(o.glab.bok) } -- zwykły plastik: neon robi z fioletu jaskrawy granat
		local g = klocek("Glab", V3(sw, sh, 0.6), CF(x0, sh / 2 + 5, zg), fMeble, { Color = hex(o.glab.tlo) })
		local d = Instance.new("Decal")
		d.Texture, d.Face, d.Color3, d.Transparency, d.Parent = url("cz_promienie_tlo"), Enum.NormalId.Back, hex(o.glab.promien), 0.2, g
		local gl = -224 - (o.glab.cofnij or 0) - zg
		for bok = -1, 1, 2 do klocek("GlabBok", V3(0.6, sh, gl), CF(x0 + bok * (sw / 2 - 0.4), sh / 2 + 5, zg + gl / 2), fMeble, neon) end
		klocek("GlabGora", V3(sw, 0.6, gl), CF(x0, if o.glab.h then sh + 5.3 else 61.8, zg + gl / 2), fMeble, neon)
	end
	for _, i in { 1, 2, 7, 8 } do rzecz(o.gorna, (i - 4.5) * 64, 132, ZP + 26.6, pi, 1, { rodzic = fMeble }) end
	for _, q in o.meble do rzecz(q[1], q[2], q[3], q[4], q[5], q[6] or 1, { rodzic = fMeble }) end
	-- tory: płytki, ogrodzenie i dywan
	for i = 1, 8 do
		local x0 = (i - 4.5) * 64
		tekstura(klocek("Tor" .. i, V3(30, 0.3, 224), CF(x0, 0.15, -112), fTory, { Color = hex(o.tor), Reflectance = o.polysk or 0 }), o.t_tor, TOP, 30)
		for bok = -1, 1, 2 do
			for k = 0, 4 do
				rzecz(o.plot[(i * 2 + k + (if bok > 0 then 1 else 0)) % #o.plot + 1], x0 + bok * 16.8, 0, -20.6 - 41 * k, if (i + k) % 2 == 0 then 0 else pi, 1, { rodzic = fTory, cien = false })
			end
		end
		rzecz(o.dywan, x0, 0, 26, o.dywanObrot or 0, 1.12, { rodzic = fTory, cien = false })
		for n, q in { { 19.55, 0.49 }, { 17.5, 0.54 }, { 16.35, 0.592 } } do krag(q[1] * 2, q[2], hex(o.krag[n]), CF(x0, q[2] / 2, 26), fTory) end
	end
	-- wielkie rzeczy między torami: każda przerwa inna, zawsze przodem do gracza
	local nr = 0
	for i = 0, 8 do
		local x = -256 + i * 64
		for k = 0, 4 do
			nr += 1
			local d = o.duze[(nr * 5 + i * 3) % #o.duze + 1]
			local s = d[2] * los:NextNumber(0.9, 1.12)
			local wx = x + los:NextNumber(-1.5, 1.5) + (if i == 0 then -4 elseif i == 8 then 4 else 0)
			rzecz(d[1], wx, 0, -26 - k * 40 + los:NextNumber(-5, 5), pi + los:NextNumber(-0.5, 0.5), s, {})
		end
	end
	-- na blacie i w kątach domu
	for i, q in o.blat do rzecz(q[1], q[2], 87, ZP + 16, pi + (i % 3 - 1) * 0.3, q[3], {}) end
	for _, q in o.katy do rzecz(q[1], q[2], 0, q[3], q[4], q[5], {}) end
	return W
end

local kuchnia = pokoj({
	ziarno = 20261227, podloga = "#F6E2C4", sciana = "#FFE2C8", sufit = "#FFF6E8", kafelek = "#FFFAF0", listwa = "#FFFCF4", tor = "#96E0D2", kafelki = { 86, 132 },
	t_podloga = "podloga", t_tapeta = "tapeta", t_sciana = "sciana", t_tor = "tor",
	glab = { tlo = "#9A6BEB", bok = "#7A52C4", promien = "#E2CCFF" },
	szafka = "sciana", gorna = "gorna", dywan = "dywan", dywanObrot = pi, krag = { "#FF6F8E", "#FFE1E8", "#FF8FA8" }, plot = { "linijka", "olowek", "lyzka", "slomka" },
	meble = {
		{ "okno", 0, 122, ZP + 3.4, pi }, { "zegar", 113, 196, ZP + 3, pi }, { "piekarnik", -307, 0, ZP + 62, pi }, { "lodowka", 307, 0, ZP + 71, pi },
		{ "polka", -X + 10.5, 92, -120, pi / 2 + pi }, { "polka", X - 10.5, 92, -90, -pi / 2 + pi }, { "polka", -X + 10.5, 92, 40, pi / 2 + pi },
		{ "stol", 0, 0, 130, 0 }, { "krzeslo", -190, 0, 128, -pi / 2 }, { "krzeslo", 190, 0, 132, pi / 2 },
	},
	duze = { { "platki", 1.75 }, { "mleko", 1.7 }, { "puszka_psia", 1.75 }, { "klebek", 1.5 }, { "kubek", 1.8 }, { "jablko", 1.7 }, { "ciastka", 1.6 }, { "ser", 1.7 }, { "myszka", 1.45 }, { "miska", 1.4 }, { "klebek2", 1.7 }, { "nakretki", 1.7 }, { "osc", 1.5 } },
	blat = { { "mleko", -240, 1.6 }, { "platki", -196, 1.7 }, { "jablko", -150, 1.7 }, { "kubek", -118, 1.7 }, { "ciastka", 116, 1.8 }, { "platki", 158, 1.8 }, { "puszka_psia", 200, 1.7 }, { "mleko", 238, 1.7 } },
	katy = { { "szczotka", -276, 40, 0.4, 1.7 }, { "klebek", 282, 30, 2, 2 }, { "miska", -278, 74, 0, 1.7 }, { "puszka_psia", 284, 76, -0.4, 2 } },
})
kuchnia.Parent = K

-- łazienka czeka w ReplicatedStorage; klient podmienia nią wystrój kuchni, gdy gracz jest w drugim świecie
local ile2, ile3 = 0, 0
if DL and DL.kuchnia and next(DL.kuchnia) then
	local stare = RS:FindFirstChild("ArmiaPokoje")
	if stare then stare:Destroy() end
	local mag = folder("ArmiaPokoje", RS)
	local laz = pokoj({
		ziarno = 77, podloga = "#DDF1F6", sciana = "#BFE9F2", sufit = "#F4FCFF", kafelek = "#F2FBFF", listwa = "#FFFFFF", tor = "#8FD3EA", akcent = "#FF8FB1", kafelki = { 9, 150 }, dookola = true, polysk = 0.04,
		t_podloga = "podloga_l", t_tapeta = "tapeta_l", t_sciana = "sciana_l", t_tor = "tor_l",
		glab = { tlo = "#5CCBFF", bok = "#46A6E8", promien = "#E2FAFF", w = 46, h = 69.8, cofnij = 3.4 },
		szafka = "sciana_l", gorna = "gorna_l", dywan = "dywan_l", krag = { "#4FB8E8", "#E3F6FF", "#7FD2F5" }, plot = { "szczoteczka", "grzebien", "patyczek", "tubka" },
		meble = {
			{ "lustro", 0, 122, ZP + 3.4, pi }, { "umywalka", -307, 0, ZP + 62, pi }, { "kabina", 307, 0, ZP + 71, pi },
			{ "polka_l", -X + 10.5, 92, -120, pi / 2 + pi }, { "polka_l", X - 10.5, 92, -90, -pi / 2 + pi }, { "polka_l", -X + 10.5, 92, 40, pi / 2 + pi },
			{ "wanna", 0, 0, 130, 0 }, { "reczniki", -190, 0, 128, -pi / 2, 2.4 }, { "pufa", 190, 0, 132, pi / 2, 2.4 },
		},
		duze = { { "szampon", 1.75 }, { "zel", 1.7 }, { "rolka_papieru", 1.6 }, { "kubek_szczotek", 1.7 }, { "mydelniczka", 1.6 }, { "kaczka_l", 1.5 }, { "reczniki", 1.5 }, { "perfumy", 1.6 }, { "krem", 1.7 }, { "kula", 1.6 }, { "pufa", 1.4 } },
		blat = { { "szampon", -240, 1.6 }, { "perfumy", -196, 1.7 }, { "krem", -150, 1.7 }, { "kubek_szczotek", -118, 1.7 }, { "mydelniczka", 116, 1.8 }, { "zel", 158, 1.7 }, { "kula", 200, 1.7 }, { "szampon", 238, 1.6 } },
		katy = { { "reczniki", -276, 40, 0.4, 1.8 }, { "kaczka_l", 282, 30, 2.4, 2 }, { "rolka_papieru", -278, 74, 0, 1.8 }, { "pufa", 284, 76, -0.4, 1.8 } },
	})
	local f = folder("Lazienka", mag)
	laz.Parent = f
	for _, x in laz:GetDescendants() do if x:IsA("BasePart") then ile2 += 1 end end
	-- ogród i gabinet weterynarza: to samo miejsce i wymiary, dane siatek z DaneSwiatow3
	if D3 and D3.kuchnia then
		local ogrod = pokoj({
			ziarno = 31, podloga = "#90CA6A", sciana = "#A8DFF8", sufit = "#D9F2FE", kafelek = "#4FB35A", listwa = "#FFFDF6", tor = "#E3CC9C", akcent = "#FFFDF6", kafelki = { 9, 101 }, dookola = true,
			t_podloga = "podloga_o", t_tapeta = "tapeta_o", t_sciana = "sciana_o_kafle", t_tor = "tor_o",
			glab = { tlo = "#FFC94F", bok = "#E8A23A", promien = "#FFF3C4", w = 46, h = 69.8, cofnij = 3.4 },
			szafka = "sciana_o", gorna = "gorna_o", dywan = "dywan_o", krag = { "#FFFDF6", "#F2384C", "#FFFDF6" }, plot = { "sztachety_o", "waz_o", "grabie_o", "bambus_o" },
			meble = {
				{ "wejscie_o", 0, 122, ZP + 3.4, pi }, { "fontanna_o", -307, 0, ZP + 62, pi }, { "altanka_o", 307, 0, ZP + 71, pi },
				{ "polka_o", -X + 10.5, 92, -120, pi / 2 + pi }, { "polka2_o", X - 10.5, 92, -90, -pi / 2 + pi }, { "polka2_o", -X + 10.5, 92, 40, pi / 2 + pi },
				{ "basenik_o", 0, 0, 130, 0 }, { "lezak_o", -190, 0, 130, -0.5 }, { "parasol_o", 190, 0, 132, 0 },
			},
			duze = { { "konewka_o", 1.2 }, { "doniczka_o", 1.7 }, { "pilka_o", 1.3 }, { "muchomor_o", 1.45 }, { "kalosz_o", 1.4 }, { "slonecznik_o", 1.45 }, { "karmnik_o", 1.45 }, { "taczka_o", 1.2 }, { "arbuz_o", 1.12 }, { "krzak_o", 1.4 }, { "zolw_o", 1.25 }, { "krasnal_o", 1.45 } },
			blat = { { "doniczka_o", -240, 1.7 }, { "muchomor_o", -196, 1.5 }, { "konewka_o", -150, 1.4 }, { "slonecznik_o", -118, 1.6 }, { "krzak_o", 116, 1.4 }, { "kalosz_o", 158, 1.5 }, { "krasnal_o", 200, 1.6 }, { "doniczka_o", 238, 1.7 } },
			katy = { { "krasnal_o", -284, 38, pi + 0.8, 1.8 }, { "pilka_o", 286, 30, pi - 0.8, 1.9 }, { "zolw_o", -280, 78, pi + 1, 1.7 }, { "taczka_o", 284, 78, pi - 0.6, 1.7 }, { "krzak_o", -322, -86, pi + 0.7, 2.3 }, { "slonecznik_o", -320, -34, pi + 0.8, 2.3 }, { "doniczka_o", 322, -96, pi - 0.7, 2.6 }, { "krzak_o", 320, -34, pi - 0.8, 2.3 } },
		})
		ogrod.Parent = folder("Ogrod", mag)
		local gabinet = pokoj({
			ziarno = 53, podloga = "#DFF6EF", sciana = "#FEEAED", sufit = "#FFFDF6", kafelek = "#CBE5DD", listwa = "#FFFDF6", tor = "#D9CFFA", akcent = "#FF9CC6", kafelki = { 9, 101 }, dookola = true, polysk = 0.04,
			t_podloga = "podloga_w", t_tapeta = "tapeta_w", t_sciana = "sciana_w_kafle", t_tor = "tor_w",
			glab = { tlo = "#FF9AD6", bok = "#FF7AC8", promien = "#FFE6F1", w = 46, h = 69.8, cofnij = 3.4 },
			szafka = "sciana_w", gorna = "gorna_w", dywan = "dywan_w", krag = { "#FFFDF6", "#FFE1E8", "#FF9CC6" }, plot = { "termometr_w", "bandaz_w", "szczoteczka_w", "patyczki_w" },
			meble = {
				{ "plakat_w", 0, 122, ZP + 3.4, pi }, { "akwarium_w", -307, 0, ZP + 62, pi }, { "regal_w", 307, 0, ZP + 71, pi },
				{ "polka_w", -X + 10.5, 92, -120, pi / 2 + pi }, { "polka2_w", X - 10.5, 92, -90, -pi / 2 + pi }, { "polka2_w", -X + 10.5, 92, 40, pi / 2 + pi },
				{ "stol_w", 0, 0, 130, 0 }, { "waga_w", -205, 0, 132, -0.4 }, { "krzesla_w", 200, 0, 138, 0.25 }, { "lampa_w", -143, 0, 150, -1.35, 1.2 },
			},
			duze = { { "sloik_w", 1.35 }, { "tabletki_w", 1.2 }, { "apteczka_w", 1.35 }, { "kolnierz_w", 1.35 }, { "transporter_w", 1.4 }, { "termofor_w", 1.6 }, { "klepsydra_w", 1.35 }, { "miska_w", 1.5 }, { "pilka_w", 1.45 }, { "kosc_w", 1.1 }, { "drapak_w", 1.4 }, { "szczotka_w", 1.3 } },
			blat = { { "sloik_w", -240, 1.5 }, { "klepsydra_w", -196, 1.4 }, { "miska_w", -152, 1.5 }, { "tabletki_w", -116, 1.4 }, { "termofor_w", 116, 1.7 }, { "apteczka_w", 156, 1.5 }, { "pilka_w", 200, 1.5 }, { "sloik_w", 238, 1.5 } },
			katy = { { "transporter_w", -284, 38, pi + 0.8, 1.9 }, { "pilka_w", 286, 30, pi - 0.8, 1.8 }, { "kosc_w", -286, 80, pi + 1, 1.6 }, { "drapak_w", 290, 78, pi - 0.7, 2.1 }, { "drapak_w", -322, -86, pi + 0.8, 2.6 }, { "kolnierz_w", -320, -34, pi + 0.8, 2.2 }, { "szczotka_w", 320, -100, pi - 0.7, 2.2 }, { "transporter_w", 320, -36, pi - 0.8, 2.2 } },
		})
		gabinet.Parent = folder("Klinika", mag)
		for _, q in { ogrod, gabinet } do for _, x in q:GetDescendants() do if x:IsA("BasePart") then ile3 += 1 end end end
	end
end

------------------------------------------------------------------ części stałe
for i = 1, 8 do
	local b = rzecz("brama", (i - 4.5) * 64, 0, 2, 0, 1, { rodzic = fBramy })
	b:SetAttribute("Tor", i)
	b.Name = "Brama" .. i
end
-- dwie tablice na promenadzie: najlepsi i kod
for n, x in { -64, 64 } do
	local p = rzecz("tablica", x, 0, 88, 0, 1, { rodzic = fTablice })
	p.Name = "Tablica" .. n
end
-- niewidzialna podłoga i ściany: gracz biega po domu, promenadzie i własnym torze, a podmiana pokoju niczego mu nie zabiera spod łap
local function mur(rozmiar, cf, n) klocek(n or "Mur", rozmiar, cf, fZderz, { CanCollide = true, Transparency = 1 }) end
mur(V3(X * 2, 4, ZT - ZP), CF(0, -2, (ZT + ZP) / 2), "Podloga")
mur(V3(560, 60, 2), CF(0, 30, 97))
for bok = -1, 1, 2 do mur(V3(2, 60, 100), CF(bok * 266, 30, 48)) end
for i = 1, 8 do
	local x0 = (i - 4.5) * 64
	mur(V3(30, 0.3, 224), CF(x0, 0.15, -112), "Tor" .. i)
	for bok = -1, 1, 2 do mur(V3(1.5, 60, 224), CF(x0 + bok * 16.4, 30, -112)) end
	mur(V3(32, 60, 1.5), CF(x0, 30, -218))
end
for i = 0, 8 do mur(V3(if i == 0 or i == 8 then 24 else 31.4, 60, 1.5), CF(-256 + i * 64 + (if i == 0 then -4 elseif i == 8 then 4 else 0), 30, -0.8)) end
K.Parent = workspace

------------------------------------------------------------------ światło
for _, x in L:GetChildren() do if not x:IsA("Sky") then x:Destroy() end end
L.ClockTime, L.GeographicLatitude = 13.4, 22
L.Brightness, L.ExposureCompensation = 2.3, 0.05
L.Ambient, L.OutdoorAmbient = Color3.fromRGB(150, 140, 146), Color3.fromRGB(150, 140, 146)
L.EnvironmentDiffuseScale, L.EnvironmentSpecularScale = 0.55, 0.45
L.ShadowSoftness = 0.45
L.ColorShift_Top = Color3.fromRGB(255, 236, 206)
local cc = Instance.new("ColorCorrectionEffect")
cc.Name, cc.Saturation, cc.Contrast, cc.Brightness, cc.TintColor, cc.Parent = "Barwa", 0.14, 0.06, 0.01, Color3.fromRGB(255, 250, 244), L
local bl = Instance.new("BloomEffect")
bl.Name, bl.Intensity, bl.Size, bl.Threshold, bl.Parent = "Poswiata", 0.45, 22, 1.35, L

------------------------------------------------------------------ postać i ustawienia
local stary = StarterPlayer:FindFirstChild("StarterCharacter")
if stary then stary:Destroy() end
local M = Instance.new("Model"); M.Name = "StarterCharacter"
local hrp = Instance.new("Part")
hrp.Name, hrp.Size, hrp.Transparency, hrp.CanCollide, hrp.CanQuery, hrp.CastShadow = "HumanoidRootPart", V3(2, 2, 1), 1, true, false, false
hrp.TopSurface, hrp.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
hrp.CustomPhysicalProperties = PhysicalProperties.new(1, 0, 0, 100, 1)
local PS = game:GetService("PhysicsService")
pcall(function() PS:RegisterCollisionGroup("Koty") end)
PS:CollisionGroupSetCollidable("Koty", "Koty", false)
hrp.CollisionGroup = "Koty"
hrp.Parent = M
local h = Instance.new("Humanoid")
h.RigType, h.HipHeight, h.RequiresNeck, h.BreakJointsOnDeath, h.UseJumpPower, h.JumpHeight, h.WalkSpeed = Enum.HumanoidRigType.R15, 1, false, false, false, 9, 26
h.DisplayDistanceType, h.HealthDisplayType, h.NameOcclusion = Enum.HumanoidDisplayDistanceType.None, Enum.HumanoidHealthDisplayType.AlwaysOff, Enum.NameOcclusion.NoOcclusion
h.Parent = M
M.PrimaryPart = hrp
M.Parent = StarterPlayer
local SCS = StarterPlayer:FindFirstChildOfClass("StarterCharacterScripts")
for _, q in { { SCS, "Animate", "LocalScript" }, { SCS, "Health", "Script" }, { SP, "RbxCharacterSounds", "LocalScript" } } do
	local x = q[1]:FindFirstChild(q[2])
	if not x then x = Instance.new(q[3]); x.Name = q[2]; x.Parent = q[1] end
	x.Source = "-- celowo puste: zastępuje domyślny skrypt Robloxa\n"
end
local w = {}
local function ustaw(o, k, v)
	local ok, b = pcall(function() o[k] = v end)
	if not ok then table.insert(w, k .. ": " .. string.sub(tostring(b), 1, 80)) end
end
ustaw(StarterPlayer, "LoadCharacterAppearance", false)
ustaw(StarterPlayer, "EnableMouseLockOption", false)
ustaw(StarterPlayer, "AutoJumpEnabled", false)
ustaw(StarterPlayer, "CharacterUseJumpPower", false)
ustaw(StarterPlayer, "CameraMaxZoomDistance", 62)
ustaw(StarterPlayer, "CameraMinZoomDistance", 16)
ustaw(StarterPlayer, "NameDisplayDistance", 0)
ustaw(StarterPlayer, "HealthDisplayDistance", 0)
ustaw(StarterGui, "ScreenOrientation", Enum.ScreenOrientation.LandscapeSensor)
ustaw(StarterGui, "ShowDevelopmentGui", true)
ustaw(workspace, "StreamingEnabled", false)
ustaw(game:GetService("Players"), "CharacterAutoLoads", false)
ustaw(game:GetService("Players"), "RespawnTime", 1)
ustaw(game:GetService("SoundService"), "DefaultListenerLocation", Enum.ListenerLocation.Camera)
local n = 0
for _, x in K:GetDescendants() do if x:IsA("BasePart") then n += 1 end end
local lb = {}
for k in brak do table.insert(lb, k) end
return string.format("kuchnia %d części, łazienka %d, ogród i gabinet %d; streaming %s; nieudane: %s; brakuje modeli: %s", n, ile2, ile3, tostring(workspace.StreamingEnabled), table.concat(w, " | "), table.concat(lb, " "))
