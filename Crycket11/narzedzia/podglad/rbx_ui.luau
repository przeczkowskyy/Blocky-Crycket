-- dalszy ciąg namiastki (po rbx.luau): interfejs (ramki, napisy, obrazy, gradienty) i foldery modułów. Używa jej podglad_notatnik.py.
local UD, UD2 = {}, {}
local UDim = { new = function(s, o) return setmetatable({ Scale = s or 0, Offset = o or 0 }, UD) end }
local UDim2 = {}
function UDim2.new(a, b, c, d) return setmetatable({ X = UDim.new(a, b), Y = UDim.new(c, d) }, UD2) end
function UDim2.fromScale(x, y) return UDim2.new(x, 0, y, 0) end
function UDim2.fromOffset(x, y) return UDim2.new(0, x, 0, y) end
UD2.__add = function(a, b) return UDim2.new(a.X.Scale + b.X.Scale, a.X.Offset + b.X.Offset, a.Y.Scale + b.Y.Scale, a.Y.Offset + b.Y.Offset) end
local Rect = { new = function(a, b, c, d) return { a, b, c, d } end }
local ColorSequenceKeypoint = { new = function(t, c) return { t = t, c = c } end }
local NumberSequenceKeypoint = { new = function(t, c) return { t = t, c = c } end }
local function ciag(a, b)
	if type(a) == "table" and not getmetatable(a) then
		assert(a[1].t == 0 and a[#a].t == 1, "klucze muszą iść od 0 do 1")
		for i = 2, #a do assert(a[i].t >= a[i - 1].t, "klucze nie po kolei") end
		assert(#a <= 20, "za dużo kluczy")
		return { a[1].c, a[#a].c, kp = a }
	end
	b = b or a
	return { a, b, kp = { { t = 0, c = a }, { t = 1, c = b } } }
end
local ColorSequence, NumberSequence = { new = ciag }, { new = ciag }
local TweenInfo = { new = function() return {} end }
uslugi.TweenService = { Create = function(_, o, _, cel) return { Play = function() for k, v in cel do o[k] = v end end } end }
local SYGNAL = { Connect = function() return {} end }
for _, n in { "MouseEnter", "MouseLeave", "InputBegan", "InputEnded", "SelectionGained", "SelectionLost", "Pressed", "Activated" } do Obiekt[n] = SYGNAL end
function Obiekt.FindFirstChildOfClass(s, k) for _, d in s._dz do if d._klasa == k then return d end end return nil end
function Obiekt.WorldToScreenPoint(s, p) -- współrzędne ekranu bez paska u góry, tak jak w grze
	local q = s.CFrame:Inverse() * p
	local f = s.ViewportSize.Y / 2 / math.tan(math.rad(s.FieldOfView) / 2)
	return v3(s.ViewportSize.X / 2 + q.X / -q.Z * f, s.ViewportSize.Y / 2 - q.Y / -q.Z * f - (shared.pasek or 0), -q.Z), q.Z < 0
end
local stare = I.__newindex
I.__newindex = function(s, k, v) -- rozmiar i miejsce elementu ekranu to UDim2, nie Vector3
	if (k == "Size" or k == "Position") and getmetatable(v) == UD2 then s._p[k] = v else stare(s, k, v) end
end
local starePole = I.__index
I.__index = function(s, k)
	if k == "Position" and s._klasa ~= "Part" and s._klasa ~= "MeshPart" then return s._p.Position end
	local x = starePole(s, k)
	if x == nil then for _, d in s._dz do if d._p.Name == k then return d end end end -- dziecko po nazwie
	return x
end
local stareNew = Instance.new
Instance.new = function(k, r)
	local o = stareNew(k, r)
	if k == "Frame" or k:sub(1, 4) == "Text" or k:sub(1, 5) == "Image" then
		local p = o._p
		p.Size, p.Position, p.AnchorPoint, p.ZIndex, p.Visible, p.Rotation, p.BackgroundTransparency, p.BackgroundColor3 = UDim2.new(), UDim2.new(), Vector2.new(), 1, true, 0, 0, Color3.new(0.64, 0.64, 0.64)
	elseif k == "UIStroke" then
		o._p.Transparency, o._p.Thickness, o._p.Color = 0, 1, Color3.new()
	elseif k == "UIGradient" then
		o._p.Color, o._p.Transparency = ColorSequence.new(Color3.new(1, 1, 1)), NumberSequence.new(0)
	elseif k == "UIScale" then
		o._p.Scale = 1
	end
	return o
end
-- foldery i skrypty: każdy krok w głąb zwraca znacznik modułu
local MOD, WCZ = {}, {}
local function folder(n)
	return setmetatable({ _mod = n, Name = n }, { __index = function(s, k)
		if k == "WaitForChild" or k == "FindFirstChild" then return function(_, x) return folder(x) end end
		return folder(if k == "Parent" then n else k)
	end })
end
uslugi.ReplicatedStorage = folder("ReplicatedStorage")
local function require(m)
	local n = m._mod
	if WCZ[n] == nil then
		assert(MOD[n], "brak modułu " .. tostring(n))
		WCZ[n] = MOD[n](folder(n))
	end
	return WCZ[n]
end

---------------------------------------------------------------- zrzut interfejsu: jeden wiersz na rysowany element, w kolejności rysowania
local function js(x)
	local k = type(x)
	if k == "table" and getmetatable(x) == K then return ("[%.4f,%.4f,%.4f]"):format(x.R, x.G, x.B) end
	if k == "number" then return ("%.5g"):format(x) elseif k == "boolean" then return tostring(x) elseif k == "nil" then return "null" end
	if k == "string" then return '"' .. x:gsub('[\\"]', "\\%0"):gsub("\n", " ") .. '"' end
	if x[1] ~= nil or next(x) == nil then
		local w = {}
		for i, v in ipairs(x) do w[i] = js(v) end
		return "[" .. table.concat(w, ",") .. "]"
	end
	local w = {}
	for a, v in x do table.insert(w, '"' .. a .. '":' .. js(v)) end
	return "{" .. table.concat(w, ",") .. "}"
end
local function mno(a, b) return { a[1] * b[1] + a[2] * b[3], a[1] * b[2] + a[2] * b[4], a[3] * b[1] + a[4] * b[3], a[3] * b[2] + a[4] * b[4], a[1] * b[5] + a[2] * b[6] + a[5], a[3] * b[5] + a[4] * b[6] + a[6] } end
local function zrzutUI(t, dom, W, H, skala, dy)
	local function idz(o, M, pw, ph)
		if o.Visible == false then return end
		local s, r = o.Size, math.rad(o.Rotation or 0)
		local w, h = s.X.Scale * pw + s.X.Offset, s.Y.Scale * ph + s.Y.Offset
		assert(w == w and h == h, "NaN w rozmiarze " .. o.Name)
		local us = o:FindFirstChildOfClass("UIScale")
		local sk = if us then us.Scale or 1 else 1
		local p, a = o.Position or UDim2.new(), o.AnchorPoint or Vector2.new()
		local x, y = p.X.Scale * pw + p.X.Offset - a.X * w * sk + w * sk / 2, p.Y.Scale * ph + p.Y.Offset - a.Y * h * sk + h * sk / 2
		local c, z = math.cos(r) * sk, math.sin(r) * sk
		local N = mno(M, { c, -z, z, c, x - c * w / 2 + z * h / 2, y - z * w / 2 - c * h / 2 })
		local g, st, ro = o:FindFirstChildOfClass("UIGradient"), nil, o:FindFirstChildOfClass("UICorner")
		local obrysy = {}
		for _, d in o._dz do if d._klasa == "UIStroke" and d.Enabled ~= false then table.insert(obrysy, { k = d.Color or Color3.new(), g = d.Thickness or 1, t = d.Transparency or 0, ramka = o.Text == nil or d.ApplyStrokeMode == "ApplyStrokeMode.Border" }) end end
		local gr
		if g and g.Enabled ~= false then
			local k, q = {}, {}
			for i, e in g.Color.kp do k[i] = { e.t, e.c } end
			for i, e in g.Transparency.kp do q[i] = { e.t, e.c } end
			local of = g.Offset or Vector2.new()
			gr = { k = k, q = q, rot = g.Rotation or 0, ox = of.X, oy = of.Y, typ = g.Type or "GradientType.Linear", sk = g.Scale or 1 }
		end
		local rog = if ro then ro.CornerRadius.Scale * math.min(w, h) + ro.CornerRadius.Offset else 0
		local e = { M = N, w = w, h = h, rog = rog, ob = obrysy, tlo = o.BackgroundColor3, tt = o.BackgroundTransparency or 0 }
		if gr then e.gr = gr end
		if o.Text ~= nil and o.Text ~= "" and (o.TextTransparency or 0) < 0.99 then
			e.tekst, e.tk, e.ttr, e.wyr, e.stala = o.Text, o.TextColor3, o.TextTransparency or 0, o.TextXAlignment or "", if o.TextScaled then 0 else o.TextSize or 14
		end
		if o.Image and o.Image ~= "" then
			e.obraz, e.ik, e.it, e.st, e.ss = o.Image, o.ImageColor3 or Color3.new(1, 1, 1), o.ImageTransparency or 0, o.ScaleType or "", o.SliceScale or 1
			if o.ImageRectSize and o.ImageRectSize.X > 0 then e.wyc = { o.ImageRectOffset.X, o.ImageRectOffset.Y, o.ImageRectSize.X, o.ImageRectSize.Y } end
			if o.SliceCenter then e.sc = o.SliceCenter end
		end
		print("U|" .. ("%.3f"):format(t) .. "|" .. js(e))
		local dz = {}
		for i, d in o._dz do if d._klasa == "Frame" or d._klasa:sub(1, 4) == "Text" or d._klasa:sub(1, 5) == "Image" then table.insert(dz, { d, d.ZIndex or 1, i }) end end
		table.sort(dz, function(q1, q2) return if q1[2] ~= q2[2] then q1[2] < q2[2] else q1[3] < q2[3] end)
		for _, d in dz do idz(d[1], N, w, h) end
	end
	idz(dom, { skala, 0, 0, skala, 0, dy }, W / skala, (H - dy) / skala)
end
