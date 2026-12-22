------------------------------------------------------------------ MOTYW: banka (epicki, Narwhal Calf)
-- „mały narwal nurkuje w przerębel, woda zamyka się wokół niego w wielką bańkę, bańka drży… i pęka od rogu”
-- (Lodowiec, 22.12.2026, propozycja). Fragment do wklejenia przed `local MOTYWY` w EfektyPetow.luau (robi to zloz.py).
local ILE_KRY = 8
local ILE_KROPEL = 12

local function banka(e)
	local u, H = e.u, e.H
	local WODA, GLEBIA, PIANA, LODEK = hex("6FD3F2"), hex("1F6FB8"), hex("E4FAFF"), hex("BFE6F7")
	podstawa(e, WODA, hex("2F8FE0"))
	e.lunaSred, e.lunaPrzezr = 1.6, 0.45
	-- stale: bąbelki idą w górę wokół ciała (ok. 3 na s)
	emiter(e, e.klatka, { Shape = Enum.ParticleEmitterShape.Sphere, ShapePartial = 0.6, Rate = 3, Speed = NumberRange.new(0), Acceleration = Vector3.new(0, 0.3 * H, 0),
		Lifetime = NumberRange.new(1, 1.6), Size = ciag({ 0, 0, 0.3, 0.09 * H, 0.9, 0.12 * H, 1, 0 }), Transparency = ciag({ 0, 1, 0.2, 0.15, 0.9, 0.3, 1, 1 }),
		Color = barwy({ 0, PIANA, 1, WODA }) })
	-- popis: przerębel z ośmioma krami na brzegu, bańka z dwoma odblaskami, krople po pęknięciu
	e.przerebel = czesc(e, "Przerebel", Enum.PartType.Cylinder, Vector3.one * 0.1, GLEBIA, Enum.Material.SmoothPlastic)
	e.kry = {}
	for i = 1, ILE_KRY do
		e.kry[i] = { kat = (i - 1) * 2 * math.pi / ILE_KRY, sk = 0.8 + 0.4 * ((i * 3) % 5) / 4,
			p = czesc(e, "Kra", Enum.PartType.Block, Vector3.one * 0.1, if i % 2 == 0 then LODEK else PIANA, Enum.Material.SmoothPlastic) }
	end
	e.banka = czesc(e, "Banka", Enum.PartType.Ball, Vector3.one * 0.1, WODA, Enum.Material.SmoothPlastic)
	e.banka.Transparency = 0.72
	e.odblask = { kropla(e, "Odblask", Vector3.one * 0.1, PIANA), kropla(e, "Odblask", Vector3.one * 0.1, PIANA) }
	e.krople = {}
	for i = 1, ILE_KROPEL do
		e.krople[i] = { kat = (i - 1) * 2 * math.pi / ILE_KROPEL + 0.26 * (i % 2), sila = 0.8 + 0.4 * ((i * 5) % 7) / 6, widac = false,
			p = kropla(e, "Kropla", Vector3.one * 0.1, if i % 3 == 0 then PIANA else WODA) }
	end
	e.iskry = emiter(e, e.klatka, { Shape = Enum.ParticleEmitterShape.Sphere, ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface, ShapePartial = 0.5,
		Speed = NumberRange.new(1.8 * H, 3 * H), Drag = 4.5, Acceleration = Vector3.new(0, -0.6 * H, 0), Lifetime = NumberRange.new(0.6, 1.1),
		Size = ciag({ 0, 0.16 * H, 0.2, 0.12 * H, 1, 0 }), Transparency = ciag({ 0, 0, 0.7, 0.1, 1, 1 }), Color = barwy({ 0, PIANA, 0.4, WODA, 1, hex("2F8FE0") }) })
	e.zbiorTempo = 24
	local otwarty, schowane, krag = 0, true, CFrame.identity
	e.naUderzenie = function(s)
		krag = s.ziemia
		pusc(e, 1, s, 0, 3.2, 0.6)
		e.iskry:Emit(16)
	end
	e.ruch = function(s)
		local t, od, przed = s.t, s.od, s.przed
		-- przerębel otwiera się 1,3 s przed wyskokiem i zamyka 1,1 s po nim
		if przed and przed < 1.3 then
			otwarty = sprezyscie((1.3 - przed) / 0.35)
			krag = s.ziemia
		elseif od >= 0 and od < 1.6 then
			otwarty = 1 - wejscie((od - 1.1) / 0.5)
		else
			otwarty = 0
		end
		if otwarty > 0.02 then
			schowane = false
			local R = 0.78 * H * otwarty
			e.przerebel.Size = Vector3.new(0.05, 2 * R, 2 * R)
			e.przerebel.CFrame = krag * CFrame.new(0, 0.03, 0) * CFrame.Angles(0, 0, math.pi / 2)
			local w = math.clamp(od, 0, 9) -- przed popisem od = math.huge, a sin(inf) dałby NaN
			local fala = if od >= 0 then math.exp(-w * 3) else 0
			for i, k in e.kry do
				local g = 0.34 * H * k.sk * math.clamp(otwarty, 0.05, 1)
				k.p.Size = Vector3.new(g * 1.35, 0.1 * H, g)
				k.p.CFrame = krag * CFrame.Angles(0, k.kat, 0) * CFrame.new(0, 0.03 * H + 0.03 * H * math.sin(t * 3 + i) + 0.22 * H * fala * math.abs(math.sin(w * 9 + i)), -R - 0.1 * H)
					* CFrame.Angles(0.14 * math.sin(t * 2.6 + i * 1.7) + 0.35 * fala, 0.3 * (i % 3 - 1), 0.1 * math.sin(t * 2.1 + i))
			end
		elseif not schowane then
			schowane = true
			e.przerebel.CFrame = UKRYTE
			for _, k in e.kry do
				k.p.CFrame = UKRYTE
			end
		end
		-- bańka: rośnie wokół narwala, drży coraz mocniej, zamiera i pęka
		local d, przezr = 0, 1
		if przed and przed < 1.1 then
			local x = (1.1 - przed) / 1.1
			local drga = if przed > 0.13 then 0.035 * x * math.sin(t * 26) else 0
			d, przezr = H * (0.3 + 1.35 * wyjscie(x * 0.8)) * (1 + drga), 0.86 - 0.16 * x
		elseif od >= 0 and od < 0.13 then
			d, przezr = H * (1.66 + 0.7 * wyjscie(od / 0.13)), 0.7 + 0.3 * od / 0.13
		end
		if d > 0 then
			local sr = krag * CFrame.new(0, 0.5 * H, 0)
			local sc = 1 + 0.05 * math.sin(t * 13)
			e.banka.Size, e.banka.CFrame, e.banka.Transparency = Vector3.new(d, d, d), sr, przezr
			for j, o in e.odblask do
				o.Transparency = przezr - 0.35
				o.Size = Vector3.new((if j == 1 then 0.2 else 0.09) * d, (if j == 1 then 0.12 else 0.09) * d, 0.03 * d) * sc
				o.CFrame = sr * CFrame.Angles(math.rad(if j == 1 then 38 else 20), math.rad(if j == 1 then 42 else 62), 0) * CFrame.new(0, 0, -0.485 * d) * CFrame.Angles(0, 0, 0.5)
			end
		elseif e.banka.Transparency < 1 then
			e.banka.Transparency, e.banka.CFrame = 1, UKRYTE
			for _, o in e.odblask do
				o.Transparency, o.CFrame = 1, UKRYTE
			end
		end
		-- krople: łukiem na boki, na ziemi rozlewają się w płaskie plamki
		for i, k in e.krople do
			local w = od - 0.012 * (i % 4)
			if w > 0 and w < 1.05 then
				k.widac = true
				local lot = 0.62 * k.sila
				local x = math.min(w / lot, 1)
				local r = H * (0.5 + 1.15 * k.sila * x)
				local gr = 0.15 * H * k.sila
				local cf = krag * CFrame.Angles(0, k.kat, 0)
				if x < 1 then
					k.p.Size = Vector3.new(gr, gr * 1.35, gr)
					k.p.CFrame = cf * CFrame.new(0, H * (0.6 * (1 - x) + 2.1 * k.sila * x * (1 - x)) + 0.04, -r) * CFrame.Angles(-2.4 * x + 0.8, 0, 0)
				else
					local y = (w - lot) / (1.05 - lot)
					local pl = gr * (1.4 + 1.6 * wyjscie(y)) * (1 - wejscie(y))
					k.p.Size = Vector3.new(math.max(pl, 0.02), 0.04, math.max(pl, 0.02))
					k.p.CFrame = cf * CFrame.new(0, 0.05, -r)
				end
			elseif k.widac then
				k.widac = false
				k.p.CFrame = UKRYTE
			end
		end
	end
end

------------------------------------------------------------------ MOTYW: zorza (legendarny, Little Mammoth)
-- „mamucik tupie, nabiera powietrza i trąbi, a niebo mu odpowiada: za nim wstaje zorza polarna, z ziemi wychodzą kry”
-- (Lodowiec, 22.12.2026, propozycja)
local ILE_WSTEG = 2
local ILE_PASOW = 11
local ILE_TAFLI = 7
local ILE_STOP = 5
local TUP_MAMUTA = { 1.57, 0.97 } -- s przed trąbieniem (klatka 62 klipu popis): tupnięcie lewą w klatce 15 i prawą w 33

local function zorza(e)
	local MIETA, ROZ, FIOLET, ZLOTO, SNIEG, LODEK = hex("45E0AE"), hex("FF7FC0"), hex("7A6BF0"), hex("FFC94A"), hex("F2FBFF"), hex("9FDDF5")
	local H = e.H
	podstawa(e, MIETA, FIOLET)
	e.lunaSred, e.lunaPrzezr = 2.3, 0.3
	e.obrecz = plytka(e, FALA, MIETA)
	-- stale: iskierki zorzy wolno unoszą się wokół mamucika (ok. 4 na s)
	emiter(e, e.klatka, { Shape = Enum.ParticleEmitterShape.Sphere, Rate = 4, Speed = NumberRange.new(0), Acceleration = Vector3.new(0, 0.18 * H, 0), Lifetime = NumberRange.new(1.4, 2.1),
		Size = ciag({ 0, 0, 0.25, 0.08 * H, 0.8, 0.05 * H, 1, 0 }), Transparency = ciag({ 0, 1, 0.2, 0.05, 1, 1 }), Color = barwy({ 0, MIETA, 0.6, FIOLET, 1, ROZ }) })
	orbity(e, {
		{ kropla(e, "Strzep zorzy", Vector3.new(0.12, 0.2, 0.12) * H, MIETA), MIETA, FIOLET },
		{ kropla(e, "Strzep zorzy", Vector3.new(0.1, 0.17, 0.1) * H, ROZ), ROZ, FIOLET },
		{ kropla(e, "Strzep zorzy", Vector3.new(0.09, 0.15, 0.09) * H, ZLOTO), ZLOTO, ROZ },
	})
	-- popis: dwie kurtyny zorzy ZA mamucikiem (twarz zostaje odsłonięta); barwa płynie wzdłuż kurtyny, u góry cieńszy czub
	e.pasy = {}
	for j = 1, ILE_WSTEG do
		for i = 1, ILE_PASOW do
			local x = (i - (ILE_PASOW + 1) / 2) / ((ILE_PASOW - 1) / 2)
			local m = if j == 1 then (x + 1) / 2 else (1 - x) / 2
			local dol = if m < 0.5 then MIETA:Lerp(FIOLET, m * 2) else FIOLET:Lerp(ROZ, m * 2 - 1)
			table.insert(e.pasy, { j = j, x = x, widac = false,
				a = czesc(e, "Zorza", Enum.PartType.Block, Vector3.one * 0.1, dol, Enum.Material.SmoothPlastic),
				b = czesc(e, "Zorza", Enum.PartType.Block, Vector3.one * 0.1, dol:Lerp(if j == 1 then ROZ else MIETA, 0.55), Enum.Material.SmoothPlastic) })
		end
	end
	e.tafle = {}
	for i = 1, ILE_TAFLI do
		e.tafle[i] = { kat = (i - 0.5) * 2 * math.pi / ILE_TAFLI, sk = 0.75 + 0.5 * ((i * 3) % 5) / 4, widac = false,
			a = czesc(e, "Kra ziemi", Enum.PartType.Block, Vector3.one * 0.1, LODEK, Enum.Material.SmoothPlastic),
			b = czesc(e, "Kra snieg", Enum.PartType.Block, Vector3.one * 0.1, SNIEG, Enum.Material.SmoothPlastic) }
	end
	slupSwiatla(e, MIETA, hex("E6FFF5"), FIOLET)
	e.iskry = emiter(e, e.klatka, { Shape = Enum.ParticleEmitterShape.Sphere, ShapePartial = 0.3, Speed = NumberRange.new(3 * H, 5 * H), Drag = 5,
		Acceleration = Vector3.new(0, -0.4 * H, 0), Lifetime = NumberRange.new(0.7, 1.3), Size = ciag({ 0, 0.2 * H, 0.2, 0.15 * H, 1, 0 }),
		Transparency = ciag({ 0, 0, 0.7, 0.1, 1, 1 }), Color = barwy({ 0, MIETA, 0.45, ZLOTO, 1, ROZ }) })
	e.chmura = czesc(e, "Chmura konfetti", Enum.PartType.Block, Vector3.new(3.4 * H, 0.2, 3.4 * H), SNIEG, Enum.Material.SmoothPlastic)
	e.chmura.Transparency = 1
	e.konfetti = {}
	for j, k in { MIETA, ROZ } do
		e.konfetti[j] = emiter(e, e.chmura, { Speed = NumberRange.new(0.2 * H, 0.6 * H), EmissionDirection = Enum.NormalId.Bottom, Acceleration = Vector3.new(0, -0.6 * H, 0),
			Drag = 1, Lifetime = NumberRange.new(1.6, 2.2), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-160, 160),
			Size = ciag({ 0, 0.04 * H, 0.1, 0.1 * H, 0.85, 0.08 * H, 1, 0 }), Transparency = ciag({ 0, 0, 0.85, 0.1, 1, 1 }), Color = barwy({ 0, SNIEG, 0.3, k, 1, k }) })
	end
	e.kurz = emiter(e, e.baza, { EmissionDirection = Enum.NormalId.Top, SpreadAngle = Vector2.new(82, 82), Speed = NumberRange.new(1.6 * H, 2.6 * H), Drag = 4.5,
		LightEmission = 0, LightInfluence = 0.5, Lifetime = NumberRange.new(0.5, 0.9), Size = ciag({ 0, 0.15 * H, 0.4, 0.28 * H, 1, 0.34 * H }),
		Transparency = ciag({ 0, 0.2, 0.5, 0.5, 1, 1 }), Color = barwy({ 0, hex("FFFFFF"), 1, hex("CFE8FA") }) })
	-- marsz: okrągłe ślady stóp świecą zorzą
	e.slady, e.sladNr, e.sladCzas, e.sladBok = {}, 0, 0, 1
	for i = 1, ILE_STOP do
		local l = { start = -math.huge, cf = UKRYTE, widac = false, p = kropla(e, "Slad stopy", Vector3.one * 0.1, if i % 3 == 0 then ROZ elseif i % 3 == 1 then MIETA else FIOLET) }
		l.p.Material = Enum.Material.Neon
		e.slady[i] = l
	end
	e.zbiorTempo = 54
	e.tupniete = 0
	local krag = CFrame.identity
	e.naUderzenie = function(s)
		krag = s.ziemia
		e.blysk:Emit(1)
		pusc(e, 1, s, 0, 3.9, 0.65)
		pusc(e, 2, s, 0.12, 3.1, 0.6)
		e.iskry:Emit(20)
		e.kurz:Emit(8)
		e.chmura.CFrame = krag * CFrame.new(0, 2.6 * H, 0)
		for _, k in e.konfetti do
			k:Emit(13)
		end
		e.tupniete = 0
	end
	e.ruch = function(s)
		local t, od = s.t, s.od
		poloz(e.obrecz, s.ziemia.Position, 0.04, H * (1.5 + 0.08 * math.sin(t * 1.9)), 0.3 + 0.12 * math.sin(t * 1.9 + 1))
		krokOrbit(e, s)
		if s.przed then
			local n = e.tupniete + 1
			if TUP_MAMUTA[n] and s.przed <= TUP_MAMUTA[n] then
				e.tupniete = n
				e.kurz:Emit(4)
			end
		end
		krokSlupa(e, od, krag)
		-- zorza: kurtyny rozwijają się od środka na boki, falują i gasną od brzegów
		for _, p in e.pasy do
			local ax = math.abs(p.x)
			local w = od - 0.03 - 0.09 * (p.j - 1) - 0.13 * ax
			local kon = 1.75 - 0.3 * ax
			if w > 0 and w < kon then
				p.widac = true
				local x = math.max(sprezyscie(w / 0.3), 0) * (1 - wejscie((w - kon + 0.6) / 0.6))
				local R = H * (0.9 + 0.35 * p.j)
				local kat = p.x * 1.15 + 0.07 * math.sin(t * 1.7 + p.j * 2)
				local wys = math.max(H * (0.95 + 0.4 * p.j) * (1 - 0.72 * ax * ax) * (1 + 0.12 * math.sin(t * 3 + p.x * 5 + p.j)) * x, 0.03)
				local szer = R * 0.225
				local cf = krag * CFrame.Angles(0, kat, 0) * CFrame.new(0, 0, R + 0.1 * H * math.sin(t * 2.4 + p.x * 6 + p.j * 2)) * CFrame.Angles(0, 0.35 * math.cos(t * 2.4 + p.x * 6 + p.j * 2), 0)
				p.a.Size = Vector3.new(szer, wys * 0.6, 0.05)
				p.a.CFrame = cf * CFrame.new(0, wys * 0.3, 0)
				p.b.Size = Vector3.new(szer, wys * 0.4, 0.05)
				p.b.CFrame = cf * CFrame.new(0, wys * 0.8, 0)
				local gasnie = wejscie((w - kon + 0.7) / 0.7)
				p.a.Transparency = 0.14 + 0.16 * ax + 0.55 * gasnie
				p.b.Transparency = 0.42 + 0.16 * ax + 0.32 * gasnie
			elseif p.widac then
				p.widac = false
				p.a.CFrame, p.b.CFrame = UKRYTE, UKRYTE
			end
		end
		-- kry: tafle lodu ze śniegiem wypychane z ziemi na zewnątrz, potem wsuwają się z powrotem
		for i, k in e.tafle do
			local w = od - 0.04 - 0.02 * ((i * 3) % ILE_TAFLI)
			if w > 0 and w < 1.7 then
				k.widac = true
				local x = math.max(sprezyscie(w / 0.24) * (1 - wejscie((w - 1.3) / 0.4)), 0.02)
				local g = 0.5 * H * k.sk
				local cf = krag * CFrame.Angles(0, k.kat, 0) * CFrame.new(0, (0.26 * x - 0.2) * H, -1.2 * H) * CFrame.Angles(0.5 * x, 0.4 * (i % 3 - 1), 0.12 * (i % 2))
				k.a.Size = Vector3.new(g, 0.2 * H, g * 0.8)
				k.a.CFrame = cf
				k.b.Size = Vector3.new(g * 0.92, 0.07 * H, g * 0.72)
				k.b.CFrame = cf * CFrame.new(0, 0.12 * H, 0)
			elseif k.widac then
				k.widac = false
				k.a.CFrame, k.b.CFrame = UKRYTE, UKRYTE
			end
		end
		if s.chod and s.teraz >= e.sladCzas then
			e.sladCzas = s.teraz + 0.28
			e.sladBok = -e.sladBok
			e.sladNr = e.sladNr % ILE_STOP + 1
			local l = e.slady[e.sladNr]
			l.start, l.cf = s.teraz, s.ziemia * CFrame.new(e.sladBok * 0.2 * H, 0.02, 0.15 * H)
		end
		for _, l in e.slady do
			local w = s.teraz - l.start
			if w < 1 then
				l.widac = true
				local sk = math.max(sprezyscie(w / 0.2) * (1 - wejscie((w - 0.55) / 0.45)), 0.02) * H
				l.p.Size = Vector3.new(0.26 * sk, 0.03, 0.26 * sk)
				l.p.CFrame = l.cf
			elseif l.widac then
				l.widac = false
				l.p.CFrame = UKRYTE
			end
		end
	end
end
