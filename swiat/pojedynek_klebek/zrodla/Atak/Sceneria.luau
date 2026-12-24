-- Nocne boisko z arkusza „Nine Lives”: lśniąca posadzka, wielki księżyc, kilka fioletowych chmur, białe linie. Nieruchome.
-- Odbicia w posadzce to lustrzane kopie pod półprzezroczystą podłogą.
local S0 = require(script.Parent.Siatki)
local L = require(script.Parent.Klocki)
local los = L.los
local V3, CF, RGB = Vector3.new, CFrame.new, Color3.fromRGB
local sin, cos, pi = math.sin, math.cos, math.pi
local S = {}
local GLAD, NEON = Enum.Material.SmoothPlastic, Enum.Material.Neon

function S.odbij(cf)
	local x, y, z, a, b, c, d, e, f, g, h, i = cf:GetComponents()
	return CF(x, -y, z, a, -b, c, -d, e, -f, g, -h, i)
end
function S.nowa()
	local dom = Instance.new("Folder")
	local function b(rozm, kolor, cf, mat, kula, sam)
		for q = 1, if sam then 1 else 2 do
			local p = Instance.new("Part")
			p.Size, p.Color, p.Material = rozm, kolor, mat or GLAD
			p.CFrame = if q == 1 then cf else S.odbij(cf)
			p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
			p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
			if kula then
				local m = Instance.new("SpecialMesh")
				m.MeshType, m.Scale, m.Parent = Enum.MeshType.Sphere, kula, p
			end
			p.Parent = dom
		end
	end
	local function lustro(m, cf) -- siatka i jej odbicie
		for q = 1, 2 do
			local x = if q == 1 then m else m:Clone()
			x.CFrame, x.Parent = if q == 1 then cf else S.odbij(cf), dom
		end
	end
	local G, SR, H = RGB(20, 14, 38), RGB(30, 21, 56), RGB(66, 42, 96)
	local niebo = S0.niebo(230, -230, 230, { { 0, G }, { 0.34, SR }, { 0.46, RGB(42, 28, 72) }, { 0.5, H }, { 0.54, RGB(42, 28, 72) }, { 0.66, SR }, { 1, G } })
	niebo.Name, niebo.CFrame, niebo.Parent = "Niebo", CF(), dom

	-- księżyc: tarcza z kraterami i miękką łuną
	local KS = CFrame.lookAt(V3(17, 42, -172), V3(1, 5, 24)) * CFrame.Angles(0, pi, 0)
	lustro(S0.ksiezyc(), KS)
	local ks = dom:GetChildren()
	for q, m in ks do if m.Name == "Ksiezyc" then m.Size *= 17 end end
	for _, m in ks do if m.Name == "Ksiezyc" and m.Position.Y < 0 then m.Transparency = 0.72 end end -- podłoga rysuje się przed odbiciem, więc przygasamy je sami

	-- posadzka: szkło nad odbiciem, ciemne fugi i białe linie. Jej środek leży bardzo daleko: przezroczyste części rysują się
	-- od najdalszej, więc bliższy środek kładł podłogę na dolnej połowie łapy.
	local pod = Instance.new("Part")
	pod.Name, pod.Anchored, pod.CanCollide, pod.CastShadow, pod.Material = "Posadzka", true, false, false, GLAD
	pod.Size, pod.Color, pod.Transparency, pod.CFrame, pod.Parent = V3(900, 0.2, 1240), RGB(38, 27, 74), 0.26, CF(0, -0.1, -580), dom
	for i = -14, 14 do
		b(V3(0.06, 0.02, 190), RGB(24, 16, 62), CF(i * 6 + 2, 0.008, -76), nil, nil, true)
		if i * 6 - 60 < 18 then b(V3(200, 0.02, 0.06), RGB(24, 16, 62), CF(0, 0.008, i * 6 - 60), nil, nil, true) end
	end
	local BR = CFrame.fromMatrix(V3(13.5, 0, -7.5), V3(0.78, 0, 0.626).Unit, Vector3.yAxis)
	local LIN = RGB(214, 204, 244)
	b(V3(80, 0.02, 0.32), LIN, BR * CF(0, 0.014, 0), nil, nil, true)
	for i = 0, 35 do -- pole przed bramką: półkole
		local f = (i + 0.5) / 36 * pi
		b(V3(10.5 * pi / 36 * 1.03, 0.02, 0.32), LIN, BR * CF(cos(f) * 10.5, 0.018, sin(f) * 10.5) * CFrame.Angles(0, pi / 2 - f, 0), nil, nil, true)
	end

	-- chmury: płaskie kępy kul, ciemne od dołu
	local function chmura(c, r, n, ton)
		for j = 1, n do
			local a, d, e = los(j + ton, 111), los(j + ton, 112), los(j + ton, 113)
			local u = (j - 0.5) / n * 2 - 1
			local q = r * (0.34 + 0.30 * a) * (1 - 0.55 * u * u)
			b(V3(q, q, q) * 2, RGB(74, 46, 150):Lerp(RGB(118, 74, 200), d), CF(c + V3(u * r * 2.4, q * 0.35 + r * 0.25 * e * (1 - u * u), (e - 0.5) * r * 0.5)), nil, V3(1.7, 0.62, 1))
		end
	end
	for i, w in { { V3(33, 40, -160), 9 }, { V3(-56, 52, -170), 11 }, { V3(-104, 30, -165), 12 }, { V3(92, 58, -168), 12 }, { V3(-18, 74, -175), 7 }, { V3(66, 20, -165), 9 }, { V3(-60, 14, -168), 8 }, { V3(120, 18, -160), 12 } } do chmura(w[1], w[2], 9, i * 11) end
	for i = 1, 34 do -- gwiazdy
		local a, c, d = los(i, 121), los(i, 122), los(i, 123)
		local g = 0.35 + 0.5 * d * d
		b(V3(g, g, 0.1), RGB(150, 140, 190), CF((a - 0.5) * 300, 22 + 78 * c, -190) * CFrame.Angles(0, 0, pi / 4), NEON, nil, true)
	end
	return dom
end
return S
