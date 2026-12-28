-- Wykrywacz migotania ścianek (szablon dla migotanie.py; uruchamiany w Play, po stronie klienta).
-- Migotanie (z-fighting): dwie widoczne bryły mają ścianki w jednej płaszczyźnie, zwrócone w tę samą stronę
-- i nachodzące na siebie, a różnią się kolorem albo materiałem — karta graficzna rysuje raz jedną, raz drugą.
-- W grze takie miejsca bywają niewidoczne (spód buta stoi na ziemi), a kamera filmu potrafi patrzeć prosto na nie.
-- Sprawdzane są zwykłe bryły-prostopadłościany sceny (aktorzy, rekwizyty) i planu filmu; siatki są pomijane.
local LISTA = __LISTA__
local POLE = __POLE__
local EPS = 0.004
local F = game.ReplicatedStorage.FilmZapowiedz
local U = require(F.__MODUL__)
local A = require(F.Aktorzy)
local RunService = game:GetService("RunService")
__PRZED__
local scena = A.scena()
local film = workspace:FindFirstChild("FilmZapowiedz")
local cam = workspace.CurrentCamera
local function sciezka(p)
	local t, x = {}, p
	while x and x ~= workspace and #t < 3 do table.insert(t, 1, x.Name) x = x.Parent end
	return table.concat(t, "/")
end
local function osie(p)
	local c = p.CFrame
	return { c.XVector, c.YVector, c.ZVector }
end
local function wymiar(p, i)
	return if i == 1 then p.Size.X elseif i == 2 then p.Size.Y else p.Size.Z
end
-- połowa rozpiętości bryły wzdłuż kierunku u
local function pol(p, ox, u)
	return (math.abs(ox[1]:Dot(u)) * p.Size.X + math.abs(ox[2]:Dot(u)) * p.Size.Y + math.abs(ox[3]:Dot(u)) * p.Size.Z) / 2
end
local function aabb(p)
	local cf, s = p.CFrame, p.Size / 2
	local r = Vector3.new(math.abs(cf.RightVector.X) * s.X + math.abs(cf.UpVector.X) * s.Y + math.abs(cf.LookVector.X) * s.Z,
		math.abs(cf.RightVector.Y) * s.X + math.abs(cf.UpVector.Y) * s.Y + math.abs(cf.LookVector.Y) * s.Z,
		math.abs(cf.RightVector.Z) * s.X + math.abs(cf.UpVector.Z) * s.Y + math.abs(cf.LookVector.Z) * s.Z)
	return cf.Position - r, cf.Position + r
end
local function zbierz(korzen, lista)
	for _, a in korzen:GetDescendants() do
		if a:IsA("Part") and a.Shape == Enum.PartType.Block and a.Transparency < 0.5 and a.Size.Magnitude < 60
			and a.Position.Y > -400 and not a:FindFirstChildWhichIsA("SpecialMesh") then
			local lo, hi = aabb(a)
			table.insert(lista, { a = a, lo = lo, hi = hi, ox = osie(a) })
		end
	end
end
-- czy punkt leży wewnątrz bryły `p` (ścianka przykryta bryłą, która wystaje przed nią choćby o włos)
local function wSrodku(p, punkt)
	local o = p.CFrame:PointToObjectSpace(punkt)
	local s = p.Size / 2
	return math.abs(o.X) < s.X - 1e-4 and math.abs(o.Y) < s.Y - 1e-4 and math.abs(o.Z) < s.Z - 1e-4
end
-- czy odcinek kamera → punkt przecina bryłę `p` (test płyt w układzie bryły)
local function przecina(p, skad, dokad)
	local o = p.CFrame:PointToObjectSpace(skad)
	local d = p.CFrame:PointToObjectSpace(dokad) - o
	local t0, t1 = 0, 0.995
	for _, os in { "X", "Y", "Z" } do
		local h = (p.Size :: any)[os] / 2
		local oo, dd = (o :: any)[os], (d :: any)[os]
		if math.abs(dd) < 1e-9 then
			if math.abs(oo) > h then return false end
		else
			local a, b = (-h - oo) / dd, (h - oo) / dd
			if a > b then a, b = b, a end
			t0, t1 = math.max(t0, a), math.min(t1, b)
			if t0 > t1 then return false end
		end
	end
	return true
end
local wyn = {}
for _, para in LISTA do
	local n, t = para[1], para[2]
	U.stopklatka(n, t)
	for _ = 1, 4 do RunService.PreRender:Wait() RunService.Heartbeat:Wait() end
	local lista = {}
	zbierz(scena, lista)
	local plany = film and film:FindFirstChild("Plany")
	if plany then
		-- z planu tylko to, co stoi blisko kamery ujęcia (do 60 studów)
		local tmp = {}
		zbierz(plany, tmp)
		for _, x in tmp do
			if (x.a.Position - cam.CFrame.Position).Magnitude < 60 then
				table.insert(lista, x)
			end
		end
	end
	local znal, ile = {}, 0
	for i = 1, #lista do
		local x = lista[i]
		for j = i + 1, #lista do
			local y = lista[j]
			if x.lo.X <= y.hi.X + EPS and y.lo.X <= x.hi.X + EPS and x.lo.Y <= y.hi.Y + EPS and y.lo.Y <= x.hi.Y + EPS
				and x.lo.Z <= y.hi.Z + EPS and y.lo.Z <= x.hi.Z + EPS then
				local a, b = x.a, y.a
				if a.Color ~= b.Color or a.Material ~= b.Material then
					-- osie równoległe?
					local rowne = true
					for k = 1, 3 do
						local m = math.max(math.abs(x.ox[k]:Dot(y.ox[1])), math.abs(x.ox[k]:Dot(y.ox[2])), math.abs(x.ox[k]:Dot(y.ox[3])))
						if m < 0.9995 then rowne = false break end
					end
					if rowne then
						for k = 1, 3 do
							for _, znak in { 1, -1 } do
								local nrm = x.ox[k] * znak
								local sa = a.Position + nrm * (wymiar(a, k) / 2)
								local sb = b.Position + nrm * pol(b, y.ox, nrm)
								if math.abs((sb - sa):Dot(nrm)) < EPS then
									local pole, srodek = 1, sa
									for m = 1, 3 do
										if m ~= k then
											local u = x.ox[m]
											local ca, cb = a.Position:Dot(u), b.Position:Dot(u)
											local ha, hb = wymiar(a, m) / 2, pol(b, y.ox, u)
											local lo, hi = math.max(ca - ha, cb - hb), math.min(ca + ha, cb + hb)
											pole *= math.max(0, hi - lo)
											srodek += u * ((lo + hi) / 2 - ca)
										end
									end
									if pole >= POLE then
										local doKam = nrm:Dot(cam.CFrame.Position - srodek) > 0
										local _, naEkranie = cam:WorldToViewportPoint(srodek)
										if doKam and naEkranie then
											-- zasłonięte inną bryłą (np. dłoń przed końcem przedramienia) nie miga w kadrze
											local cel = srodek + nrm * 0.02
											for _, z in lista do
												if z.a ~= a and z.a ~= b and (przecina(z.a, cam.CFrame.Position, cel) or wSrodku(z.a, srodek + nrm * 0.001)) then
													naEkranie = false
													break
												end
											end
										end
										ile += 1
										table.insert(znal, { pole, sciezka(a), sciezka(b), doKam and naEkranie,
											string.format("(%.0f %.0f %.0f)", nrm.X * 9, nrm.Y * 9, nrm.Z * 9) })
									end
								end
							end
						end
					end
				end
			end
		end
	end
	table.sort(znal, function(p, q)
		if p[4] ~= q[4] then return p[4] end
		return p[1] > q[1]
	end)
	local w = { string.format("== %s:%.2f (%d nakładek, brył %d, blad=%s)", tostring(n), t, ile, #lista, tostring(require(F.Film).blad)) }
	for i = 1, math.min(#znal, __ILE__) do
		local z = znal[i]
		table.insert(w, string.format("%s %.3f %s <> %s  strona %s", if z[4] then "KAMERA" else "  tyl  ", z[1], z[2], z[3], z[5]))
	end
	table.insert(wyn, table.concat(w, "\n"))
end
return table.concat(wyn, "\n")
