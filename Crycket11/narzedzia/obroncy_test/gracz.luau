-- Udawany gracz: biega po boisku z piłką, aż uzbiera pełne szczęście (droga ze strefy), i ucieka obrońcom. Ruch i piłka liczą się jak w pętli gry.
-- Trzy rodzaje: „omija” (widzi z opóźnieniem 0,22 s i skręca), „wolny” (opóźnienie 0,38 s, co trzeci znak przegapia), „prosto” (kręci kółka i na nic nie patrzy).
local SZER, PRZOD, TYL, RP = 26, -22, 58, 0.9
local sin, cos, max, min, exp, abs, sqrt, pi = math.sin, math.cos, math.max, math.min, math.exp, math.abs, math.sqrt, math.pi
local function dal(x, z) return sqrt(x * x + z * z) end

local function proba(strefa, szyb, kto, ziarno)
	local S = K.wg.STREFY[strefa]
	local rng = ziarno * 7919 + 17
	local function los() rng = (rng * 1103515245 + 12345) % 2147483648 return rng / 2147483648 end
	local u = O.logika(strefa, S.obroncy, los)
	local DT = 1 / 60
	local px, pz, vx, vz, kat, faza = (los() - 0.5) * 6, 44, 0, 0, 0, 0
	local bx, by, bz, bvx, bvy, bvz = px, RP, pz - 2, 0, 0, 0
	local ma, wolna, droga, t = true, 0, 0, 0
	local strat, dotk, pierwsza, trafien, wslizgow = 0, 0, nil, 0, 0
	local historia, kier = {}, los() * 2 * pi
	local opoz = if kto == "omija" then 13 else 23
	local przegapia, bylZnak, decyzja = false, false, 0
	local kolo = if los() < 0.5 then 1 else -1
	while t < 150 do
		t += DT
		-- co widzi gracz: obraz sprzed `opoz` klatek
		local obraz = {}
		for i, k in u.koty do obraz[i] = { x = k.x, z = k.z, vx = k.vx, vz = k.vz, sx = k.sx, sz = k.sz, s = k.stan } end
		table.insert(historia, obraz)
		if #historia > opoz then table.remove(historia, 1) end
		local W = historia[1]
		local chx, chz = 0, 0
		if not ma then
			chx, chz = bx - px, bz - pz
			local m = max(0.1, dal(chx, chz))
			chx, chz = chx / m, chz / m
		elseif kto == "prosto" then
			kier += kolo * szyb / 13 * DT -- kółko o promieniu 13
			local sx, sz = -px * 0.03, (30 - pz) * 0.03
			chx, chz = cos(kier) + sx, sin(kier) + sz
			local m = max(1, dal(chx, chz))
			chx, chz = chx / m, chz / m
		else
			if t >= decyzja then
				decyzja = t + 0.10
				local znak = false
				for _, k in W do if k.s == "znak" or k.s == "wslizg" then znak = true end end
				if znak and not bylZnak then przegapia = kto == "wolny" and los() < 0.34 end
				bylZnak = znak
				local naj, nk = -1e9, kier
				for i = 0, 19 do
					local a = i / 20 * 2 * pi
					local cx, cz = cos(a), sin(a)
					local w = 1.6 * cos(a - kier) + 0.15 * los()
					for _, tt in { 0.30, 0.65 } do
						local x, z = px + cx * szyb * tt, pz + cz * szyb * tt
						if abs(x) > SZER - 5 then w -= 1.6 * (abs(x) - SZER + 5) end
						if z > TYL - 6 then w -= 1.6 * (z - TYL + 6) elseif z < PRZOD + 5 then w -= 1.6 * (PRZOD + 5 - z) end
						for _, k in W do
							if k.s == "znak" or k.s == "wslizg" then
								if not przegapia then -- schodzi z toru wślizgu
									local ax, az = x - k.x, z - k.z
									local wzd = ax * k.sx + az * k.sz
									local bok = abs(ax * k.sz - az * k.sx)
									if wzd > -1 and wzd < 17 and bok < 5 then w -= 2.6 * (5 - bok) end
								end
							elseif k.s ~= "lezy" and k.s ~= "wstaje" then
								local d = dal(x - k.x - k.vx * tt * 0.7, z - k.z - k.vz * tt * 0.7)
								if d < 11 then w -= 0.75 * (11 - d) end
								if d < 4 then w -= 5 * (4 - d) end
							end
						end
					end
					if w > naj then naj, nk = w, a end
				end
				kier = nk
			end
			chx, chz = cos(kier), sin(kier)
		end
		local x = 1 - exp(-DT * 9)
		vx, vz = vx + (chx * szyb - vx) * x, vz + (chz * szyb - vz) * x
		px, pz = math.clamp(px + vx * DT, -SZER + 1.4, SZER - 1.4), math.clamp(pz + vz * DT, PRZOD, TYL - 2)
		local pred = dal(vx, vz)
		-- piłka jak w pętli gry
		if not ma and t > wolna and dal(bx - px, bz - pz) < 3.1 and by < 3 then ma = true end
		if pred > 1.2 then
			local r = (math.atan2(-vx, -vz) - kat + pi) % (2 * pi) - pi
			kat += r * (1 - exp(-DT * 11))
		end
		local fx, fz = -sin(kat), -cos(kat)
		faza += pred / (4.4 * max(1, pred / 24)) * 2 * pi * DT
		if ma then
			local bieg = min(1, pred / 17)
			local d = 2.0 + 0.95 * bieg * sin(pi * ((faza / pi) % 1) ^ 0.8)
			local q = 1 - exp(-DT * 24)
			bx, by, bz = bx + (px + fx * d - bx) * q, RP, bz + (pz + fz * d - bz) * q
			droga += pred * max(1, pred / K.GRACZ.szybkosc) ^ (K.PED - 1) * DT -- jak Wzory.ladowanie
		else
			bvy -= 60 * DT
			bx, by, bz = bx + bvx * DT, by + bvy * DT, bz + bvz * DT
			if by < RP then by, bvy = RP, if bvy < -3 then -0.55 * bvy else 0 end
			if by < RP + 0.02 then bvx, bvz = bvx * exp(-1.5 * DT), bvz * exp(-1.5 * DT) end
			if abs(bx) > SZER - 0.9 then bx, bvx = math.clamp(bx, -SZER + 0.9, SZER - 0.9), -0.6 * bvx end
			if bz > TYL - 0.9 or bz < -29 then bz, bvz = math.clamp(bz, -29, TYL - 0.9), -0.6 * bvz end
		end
		local bylo = u.kto and u.kto.stan
		local co, wx, wy, wz = u:krok(DT, px, pz, vx, vz, bx, by, bz, ma and t > 1.5)
		if u.kto and u.kto.stan == "wslizg" and bylo == "znak" then wslizgow += 1 end
		if co == "wybita" then
			ma, bvx, bvy, bvz, wolna = false, wx, wy, wz, t + 0.45
			dotk += 1
		elseif co == "wykopana" then
			strat += 1
			ma, wolna, droga = false, t + 0.6, 0
			local cx, cz = (los() - 0.5) * 8, 45
			local T = 0.75 + dal(cx - bx, cz - bz) / 60
			bvx, bvy, bvz = (cx - bx) / T, (RP - by) / T + 30 * T, (cz - bz) / T
			if not pierwsza then pierwsza = t end
		end
		if droga >= S.droga then return true, strat, dotk, t, wslizgow end
	end
	return false, strat, dotk, t, wslizgow
end

print(("Prób w wierszu: %d. „bez straty”: pełne szczęście bez ani jednej utraty piłki. „straty”: ile razy średnio przepada, zanim się uda."):format(ILE))
for _, S in K.STREFY do
	print(("\n%s — obrońców %d, droga %d"):format(S.nazwa, S.obroncy, S.droga))
	print("  buty   szybkość | omija: bez straty, straty, kontakty, czas s | wolny: bez straty, straty, kontakty, czas s | prosto: bez straty, straty")
	for _, b in { 0, 15, 33, 54, 80 } do
		local w = ("  +%2d%%   %4.1f    "):format(b, 17 * (1 + b / 100))
		for _, kto in { "omija", "wolny", "prosto" } do
			local czyste, straty, dotk, czas, udane = 0, 0, 0, 0, 0
			local ile = if kto == "prosto" then ILE // 2 else ILE
			for z = 1, ile do
				local ok, s, d, t = proba(S.id, 17 * (1 + b / 100), kto, z)
				if s == 0 and ok then czyste += 1 end
				straty += s
				dotk += d
				czas += t
				if ok then udane += 1 end
			end
			w ..= if kto == "prosto" then ("| %3.0f%%  %4.1f"):format(100 * czyste / ile, straty / ile) else ("| %3.0f%%  %4.1f  %4.1f  %4.0f s%s    "):format(100 * czyste / ile, straty / ile, dotk / ile, czas / ile, if udane < ile then (" (udało się %d%%)"):format(100 * udane / ile) else "")
		end
		print(w)
	end
end
