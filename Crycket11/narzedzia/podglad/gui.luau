-- namiastka GUI Robloxa do podglądu ekranu poza Studio; dokleja się po rbx.luau (Vector2, Color3, Vector3, CFrame). Rysuje podglad_ekranu.py.
local T = 0
local os = { clock = function() return T end, time = function() return math.floor(T) end }
local czekaja = {}
local task = {}
function task.spawn(f, ...)
	local c = coroutine.create(f)
	local ok, w = coroutine.resume(c, ...)
	if not ok then error(w, 0) end
	if coroutine.status(c) ~= "dead" then table.insert(czekaja, { c = c, od = T + (tonumber(w) or 0) }) end
end
task.defer = task.spawn
function task.wait(n) return coroutine.yield(n or 1 / 60) end
function task.delay(n, f, ...)
	local a = { ... }
	table.insert(czekaja, { f = function() f(table.unpack(a)) end, od = T + n })
end
local function czas(dt) -- przesuwa zegar i budzi, co czekało
	T += dt
	local l = czekaja
	czekaja = {}
	for _, x in l do
		if x.od > T then
			table.insert(czekaja, x)
		elseif x.f then
			x.f()
		else
			local ok, w = coroutine.resume(x.c)
			if not ok then error(w, 0) end
			if coroutine.status(x.c) ~= "dead" then table.insert(czekaja, { c = x.c, od = T + (tonumber(w) or 0) }) end
		end
	end
end
V2.__eq = function(a, b) return a.X == b.X and a.Y == b.Y end
local UDim = { new = function(s, o) return { Scale = s or 0, Offset = o or 0 } end }
local U2M = {}
U2M.__index = U2M
local function u2(a, b, c, d) return setmetatable({ X = { Scale = a, Offset = b }, Y = { Scale = c, Offset = d } }, U2M) end
U2M.__add = function(a, b) return u2(a.X.Scale + b.X.Scale, a.X.Offset + b.X.Offset, a.Y.Scale + b.Y.Scale, a.Y.Offset + b.Y.Offset) end
U2M.__sub = function(a, b) return u2(a.X.Scale - b.X.Scale, a.X.Offset - b.X.Offset, a.Y.Scale - b.Y.Scale, a.Y.Offset - b.Y.Offset) end
local UDim2 = { new = u2, fromOffset = function(x, y) return u2(0, x, 0, y) end, fromScale = function(x, y) return u2(x, 0, y, 0) end }
local Rect = { new = function(a, b, c, d) return { a, b, c, d } end }
local TweenInfo = { new = function(...) return { ... } end }
local NumberSequenceKeypoint = { new = function(t, v) return { t, v } end }
local NumberSequence = { new = function(a, b) return if type(a) == "table" then a else { { 0, a }, { 1, b or a } } end }

local function sygnal()
	local s = { l = {} }
	function s:Connect(f)
		table.insert(self.l, f)
		return { Disconnect = function() local i = table.find(s.l, f) if i then table.remove(s.l, i) end end }
	end
	function s:Fire(...) for _, f in table.clone(self.l) do f(...) end end
	return s
end
local ZDARZENIA = { Activated = 1, MouseEnter = 1, MouseLeave = 1, InputBegan = 1, InputEnded = 1, SelectionGained = 1, SelectionLost = 1, Pressed = 1 }
local GUI = { Frame = 1, TextLabel = 1, TextButton = 1, ImageLabel = 1, ImageButton = 1, ScrollingFrame = 1 }
local G, GM = {}, {}
local function wzor(klasa)
	local p = { Name = klasa, Visible = true, ZIndex = 1, Rotation = 0, AnchorPoint = Vector2.new(), Position = u2(0, 0, 0, 0), Size = u2(0, 0, 0, 0), BackgroundTransparency = 0, BackgroundColor3 = Color3.fromRGB(163, 162, 165) }
	if klasa == "UIScale" then return { Name = klasa, Scale = 1 } end
	if klasa == "UIStroke" then return { Name = klasa, Thickness = 1, Transparency = 0, Color = Color3.new(), Enabled = true } end
	if klasa == "ScreenGui" then return { Name = klasa, Enabled = true } end
	if not GUI[klasa] then return { Name = klasa } end
	if klasa:find("Text") then p.Text, p.TextColor3, p.TextTransparency, p.TextXAlignment, p.TextScaled, p.TextSize = "", Color3.new(), 0, "TextXAlignment.Center", false, 14 end
	if klasa:find("Image") then p.Image, p.ImageColor3, p.ImageTransparency, p.ScaleType, p.SliceScale, p.ImageRectOffset, p.ImageRectSize = "", Color3.new(1, 1, 1), 0, "ScaleType.Stretch", 1, Vector2.new(), Vector2.new() end
	if klasa == "ScrollingFrame" then p.CanvasPosition, p.CanvasSize, p.ScrollBarThickness, p.ClipsDescendants = Vector2.new(), u2(0, 0, 2, 0), 12, true end
	return p
end
local function nowyG(klasa) return setmetatable({ _klasa = klasa, _p = wzor(klasa), _dz = {}, _at = {}, _sy = {}, _zm = {} }, G) end
local EKRAN = { x = 0, y = 0, w = 1280, h = 720, gora = 58 }
-- prostokąt na ekranie: x, y, szerokość, wysokość, skala; tak jak w Robloxie: UIScale mnoży rozmiar obiektu i wszystko w środku, ale nie jego pozycję
local function skalaW(o) for _, d in o._dz do if d._klasa == "UIScale" then return d._p.Scale end end return 1 end
local function prost(o)
	if o._klasa == "ScreenGui" then
		local g = if o._p.ScreenInsets == "ScreenInsets.CoreUISafeInsets" then EKRAN.gora else 0
		return 0, g, EKRAN.w, EKRAN.h - g, skalaW(o)
	end
	local r = o._p.Parent
	if not r or not (GUI[r._klasa] or r._klasa == "ScreenGui") then return 0, 0, 0, 0, 1 end
	local x, y, w, h, s = prost(r)
	local p, sz, me = o._p.Position, o._p.Size, skalaW(o)
	local W, H = (w * sz.X.Scale + sz.X.Offset * s) * me, (h * sz.Y.Scale + sz.Y.Offset * s) * me
	if r._klasa == "ScrollingFrame" then x, y = x - r._p.CanvasPosition.X, y - r._p.CanvasPosition.Y end
	return x + w * p.X.Scale + p.X.Offset * s - o._p.AnchorPoint.X * W, y + h * p.Y.Scale + p.Y.Offset * s - o._p.AnchorPoint.Y * H, W, H, s * me
end
G.__index = function(s, k)
	if GM[k] then return GM[k] end
	if ZDARZENIA[k] then
		s._sy[k] = s._sy[k] or sygnal()
		return s._sy[k]
	end
	if k == "AbsoluteSize" then local _, _, w, h = prost(s) return Vector2.new(w, h) end
	if k == "AbsolutePosition" then local x, y = prost(s) return Vector2.new(x, y - EKRAN.gora) end
	local v = s._p[k]
	if v ~= nil then return v end
	for _, d in s._dz do if d._p.Name == k then return d end end
	return nil
end
G.__newindex = function(s, k, v)
	if v == s._p[k] and k ~= "Parent" then return end
	if type(v) == "number" then assert(v == v, "NaN: " .. s._p.Name .. "." .. k) end
	if k == "Parent" then
		local r = s._p.Parent
		if r then table.remove(r._dz, table.find(r._dz, s)) end
		s._p.Parent = v
		if v then table.insert(v._dz, s) end
	else
		if (k == "Size" or k == "Position") and GUI[s._klasa] then assert(getmetatable(v) == U2M and v.X.Offset == v.X.Offset and v.Y.Offset == v.Y.Offset, "zły " .. k .. " w " .. s._p.Name) end
		s._p[k] = v
	end
	if s._zm[k] then s._zm[k]:Fire() end
end
function GM.FindFirstChild(s, n) for _, d in s._dz do if d._p.Name == n then return d end end return nil end
GM.WaitForChild = GM.FindFirstChild
function GM.FindFirstChildOfClass(s, n) for _, d in s._dz do if d._klasa == n then return d end end return nil end
function GM.GetChildren(s) return table.clone(s._dz) end
function GM.IsA(s, k) return s._klasa == k or (k == "GuiObject" and GUI[s._klasa] ~= nil) end
function GM.IsDescendantOf(s, r) local p = s._p.Parent while p do if p == r then return true end p = p._p.Parent end return false end
function GM.Destroy(s) s.Parent = nil end
function GM.SetAttribute(s, k, v) s._at[k] = v end
function GM.GetAttribute(s, k) return s._at[k] end
function GM.GetPropertyChangedSignal(s, k)
	s._zm[k] = s._zm[k] or sygnal()
	return s._zm[k]
end
local Instance = { new = function(k, r)
	local o = nowyG(k)
	if r then o.Parent = r end
	return o
end }
local kamera = nowyG("Camera")
kamera.CFrame, kamera.FieldOfView, kamera.ViewportSize = CFrame.new(), 50, Vector2.new(1280, 720)
local function kamera_ekran(_, p)
	local q = kamera.CFrame:Inverse() * p
	local v = kamera.ViewportSize
	local k = v.Y / 2 / math.tan(math.rad(kamera.FieldOfView) / 2)
	local g = -q.Z
	local x, y = v.X / 2 + q.X / math.max(1e-3, g) * k, v.Y / 2 - q.Y / math.max(1e-3, g) * k
	return v3(x, y, g), g > 0 and x >= 0 and y >= 0 and x <= v.X and y <= v.Y
end
GM.WorldToViewportPoint = kamera_ekran
local workspace = nowyG("Workspace")
workspace.CurrentCamera = kamera
local UIS, GS, GRACZ = nowyG("UserInputService"), nowyG("GuiService"), nowyG("Player")
UIS.PreferredInput, GS.TouchControlsEnabled = "PreferredInput.KeyboardAndMouse", true
local PG = Instance.new("PlayerGui", GRACZ)
PG.Name = "PlayerGui"
local TS = { Create = function(_, o, _, cel) return { Play = function() for k, v in cel do o[k] = v end end, Cancel = function() end } end }
local RS = nowyG("ReplicatedStorage")
local GRACZE = nowyG("Players")
GRACZE.LocalPlayer = GRACZ
local uslugi = { TweenService = TS, ReplicatedStorage = RS, UserInputService = UIS, GuiService = GS, Players = GRACZE }
local game = { GetService = function(_, n) return uslugi[n] or error("brak usługi " .. n) end }
local MOD = {} -- [moduł] = funkcja
local WCZ = {}
local function require(m)
	assert(MOD[m], "brak modułu " .. tostring(m and m._p and m._p.Name))
	if WCZ[m] == nil then WCZ[m] = MOD[m](m) end
	return WCZ[m]
end
local function modul(rodzic, nazwa, f)
	local m = Instance.new("ModuleScript", rodzic)
	m.Name = nazwa
	MOD[m] = f
	return m
end

---------------------------------------------------------------- zrzut drzewa jako JSON
local function js(x)
	if type(x) == "string" then return '"' .. x:gsub("\\", "\\\\"):gsub('"', '\\"') .. '"' end
	if type(x) == "number" then return ("%.4f"):format(x) end
	if type(x) == "boolean" then return tostring(x) end
	if type(x) == "table" then
		if x[1] ~= nil or next(x) == nil then
			local w = {}
			for i, v in x do w[i] = js(v) end
			return "[" .. table.concat(w, ",") .. "]"
		end
		local w = {}
		for k, v in x do table.insert(w, js(k) .. ":" .. js(v)) end
		return "{" .. table.concat(w, ",") .. "}"
	end
	return "null"
end
local function barwa(c) return { c.R, c.G, c.B } end
local function wezel(o)
	local p = o._p
	if o._klasa == "ScreenGui" then if not p.Enabled then return nil end elseif not GUI[o._klasa] or not p.Visible then return nil end
	local x, y, w, h, s = prost(o)
	local n = { k = o._klasa, n = p.Name, r = { x, y, w, h }, s = s, d = {} }
	if GUI[o._klasa] then
		n.z, n.rot, n.clip, n.bt, n.bc = p.ZIndex, p.Rotation, p.ClipsDescendants == true, p.BackgroundTransparency, barwa(p.BackgroundColor3)
		if p.Text and p.Text ~= "" and p.TextTransparency < 1 then n.t = { t = p.Text, c = barwa(p.TextColor3), a = p.TextTransparency, x = p.TextXAlignment:sub(16), sk = p.TextScaled, ts = p.TextSize } end
		if p.Image and p.Image ~= "" and p.ImageTransparency < 1 then
			n.i = { o = p.Image, c = barwa(p.ImageColor3), a = p.ImageTransparency, typ = p.ScaleType:sub(11), ss = p.SliceScale, r = { p.ImageRectOffset.X, p.ImageRectOffset.Y, p.ImageRectSize.X, p.ImageRectSize.Y }, sc = p.SliceCenter }
		end
		if o._klasa == "ScrollingFrame" then n.bar = { p.CanvasPosition.Y, p.CanvasSize.Y.Offset * s, p.ScrollBarThickness } end
	end
	for _, d in o._dz do
		local q = d._p
		if d._klasa == "UICorner" then n.rog = { q.CornerRadius.Scale, q.CornerRadius.Offset }
		elseif d._klasa == "UIStroke" then n.ob = { g = q.Thickness, c = barwa(q.Color), a = q.Transparency, ramka = q.ApplyStrokeMode == "ApplyStrokeMode.Border" }
		elseif d._klasa == "UIGradient" and q.Transparency then n.gr = q.Transparency
		else
			local w2 = wezel(d)
			if w2 then table.insert(n.d, w2) end
		end
	end
	return n
end
local function zrzut(nazwa, korzenie)
	local w = {}
	for _, k in korzenie do table.insert(w, wezel(k)) end
	print("Z|" .. nazwa .. "|" .. EKRAN.w .. "|" .. EKRAN.h .. "|" .. js(w))
end
