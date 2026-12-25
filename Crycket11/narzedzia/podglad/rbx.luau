-- namiastka API Roblox do podglądu szkicu poza Studio
local mfloor, msqrt = math.floor, math.sqrt
local shared = {}
local _typeof = typeof
local V = {}
local Vector3 = {}
local function v3(x, y, z) return setmetatable({ X = x or 0, Y = y or 0, Z = z or 0 }, V) end
local VM = {}
function VM.Dot(a, b) return a.X * b.X + a.Y * b.Y + a.Z * b.Z end
function VM.Cross(a, b) return v3(a.Y * b.Z - a.Z * b.Y, a.Z * b.X - a.X * b.Z, a.X * b.Y - a.Y * b.X) end
function VM.Lerp(a, b, t) return v3(a.X + (b.X - a.X) * t, a.Y + (b.Y - a.Y) * t, a.Z + (b.Z - a.Z) * t) end
function VM.Max(a, b) return v3(math.max(a.X, b.X), math.max(a.Y, b.Y), math.max(a.Z, b.Z)) end
function VM.Min(a, b) return v3(math.min(a.X, b.X), math.min(a.Y, b.Y), math.min(a.Z, b.Z)) end
function VM.Abs(a) return v3(math.abs(a.X), math.abs(a.Y), math.abs(a.Z)) end
V.__index = function(s, k)
	if k == "Magnitude" then return msqrt(s.X * s.X + s.Y * s.Y + s.Z * s.Z) end
	if k == "Unit" then local m = msqrt(s.X * s.X + s.Y * s.Y + s.Z * s.Z) return v3(s.X / m, s.Y / m, s.Z / m) end
	local f = VM[k]
	if f then return f end
	error("Vector3 nie ma pola " .. tostring(k), 2)
end
V.__add = function(a, b) return v3(a.X + b.X, a.Y + b.Y, a.Z + b.Z) end
V.__sub = function(a, b) return v3(a.X - b.X, a.Y - b.Y, a.Z - b.Z) end
V.__unm = function(a) return v3(-a.X, -a.Y, -a.Z) end
V.__mul = function(a, b)
	if type(a) == "number" then return v3(a * b.X, a * b.Y, a * b.Z) end
	if type(b) == "number" then return v3(a.X * b, a.Y * b, a.Z * b) end
	return v3(a.X * b.X, a.Y * b.Y, a.Z * b.Z)
end
V.__div = function(a, b)
	if type(b) == "number" then return v3(a.X / b, a.Y / b, a.Z / b) end
	return v3(a.X / b.X, a.Y / b.Y, a.Z / b.Z)
end
V.__eq = function(a, b) return a.X == b.X and a.Y == b.Y and a.Z == b.Z end
V.__tostring = function(a) return ("%.3f, %.3f, %.3f"):format(a.X, a.Y, a.Z) end
Vector3.new, Vector3.zero, Vector3.one, Vector3.xAxis, Vector3.yAxis, Vector3.zAxis = v3, v3(), v3(1, 1, 1), v3(1), v3(0, 1), v3(0, 0, 1)

local V2 = {}
V2.__index = function(s, k)
	if k == "Magnitude" then return msqrt(s.X * s.X + s.Y * s.Y) end
	if k == "Unit" then local m = msqrt(s.X * s.X + s.Y * s.Y) return setmetatable({ X = s.X / m, Y = s.Y / m }, V2) end
	if k == "Dot" then return function(a, b) return a.X * b.X + a.Y * b.Y end end
	if k == "Lerp" then return function(a, b, t) return setmetatable({ X = a.X + (b.X - a.X) * t, Y = a.Y + (b.Y - a.Y) * t }, V2) end end
	error("Vector2 nie ma pola " .. tostring(k), 2)
end
V2.__add = function(a, b) return setmetatable({ X = a.X + b.X, Y = a.Y + b.Y }, V2) end
V2.__sub = function(a, b) return setmetatable({ X = a.X - b.X, Y = a.Y - b.Y }, V2) end
V2.__unm = function(a) return setmetatable({ X = -a.X, Y = -a.Y }, V2) end
V2.__mul = function(a, b)
	if type(a) == "number" then a, b = b, a end
	if type(b) == "number" then return setmetatable({ X = a.X * b, Y = a.Y * b }, V2) end
	return setmetatable({ X = a.X * b.X, Y = a.Y * b.Y }, V2)
end
V2.__div = function(a, b) return setmetatable({ X = a.X / b, Y = a.Y / b }, V2) end
local Vector2 = { new = function(x, y) return setmetatable({ X = x or 0, Y = y or 0 }, V2) end }
Vector2.zero = Vector2.new()
local C, CM, CFrame = {}, {}, {}
local function cf(x, y, z, a, b, c, d, e, f, g, h, i) return setmetatable({ x, y, z, a, b, c, d, e, f, g, h, i }, C) end
function CFrame.new(x, y, z, a, b, c, d, e, f, g, h, i)
	if x == nil then return cf(0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1) end
	if type(x) == "table" then
		if y then return CFrame.lookAt(x, y) end
		return cf(x.X, x.Y, x.Z, 1, 0, 0, 0, 1, 0, 0, 0, 1)
	end
	if a == nil then return cf(x, y, z, 1, 0, 0, 0, 1, 0, 0, 0, 1) end
	assert(i ~= nil, "CFrame z 7 liczb nieobsługiwany")
	return cf(x, y, z, a, b, c, d, e, f, g, h, i)
end
CFrame.identity = CFrame.new()
function CFrame.fromMatrix(p, x, y, z)
	z = z or x:Cross(y).Unit
	return cf(p.X, p.Y, p.Z, x.X, y.X, z.X, x.Y, y.Y, z.Y, x.Z, y.Z, z.Z)
end
function CFrame.lookAlong(p, d, up)
	local z = -d.Unit
	up = up or Vector3.yAxis
	local x = up:Cross(z)
	if x.Magnitude < 1e-5 then x = v3(0, 0, 1):Cross(z) end
	if x.Magnitude < 1e-5 then x = v3(1, 0, 0) end
	x = x.Unit
	return CFrame.fromMatrix(p, x, z:Cross(x), z)
end
function CFrame.lookAt(p, q, up) return CFrame.lookAlong(p, q - p, up) end
function CFrame.fromAxisAngle(k, q)
	k = k.Unit
	local c, s = math.cos(q), math.sin(q)
	local t = 1 - c
	local x, y, z = k.X, k.Y, k.Z
	return cf(0, 0, 0, t * x * x + c, t * x * y - s * z, t * x * z + s * y, t * x * y + s * z, t * y * y + c, t * y * z - s * x, t * x * z - s * y, t * y * z + s * x, t * z * z + c)
end
function CFrame.Angles(a, b, c)
	local ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
	return cf(0, 0, 0, cb * cc, -cb * sc, sb, ca * sc + sa * sb * cc, ca * cc - sa * sb * sc, -sa * cb, sa * sc - ca * sb * cc, sa * cc + ca * sb * sc, ca * cb)
end
CFrame.fromEulerAnglesXYZ = CFrame.Angles
function CFrame.fromRotationBetweenVectors(a, b)
	a, b = a.Unit, b.Unit
	local k, d = a:Cross(b), a:Dot(b)
	if k.Magnitude < 1e-6 then return if d > 0 then CFrame.new() else CFrame.fromAxisAngle(if math.abs(a.X) < 0.9 then a:Cross(v3(1)) else a:Cross(v3(0, 1)), math.pi) end
	return CFrame.fromAxisAngle(k, math.atan2(k.Magnitude, d))
end
C.__mul = function(a, b)
	if getmetatable(b) == V then
		return v3(a[1] + a[4] * b.X + a[5] * b.Y + a[6] * b.Z, a[2] + a[7] * b.X + a[8] * b.Y + a[9] * b.Z, a[3] + a[10] * b.X + a[11] * b.Y + a[12] * b.Z)
	end
	local x, y, z, q1, q2, q3, q4, q5, q6, q7, q8, q9 = b[1], b[2], b[3], b[4], b[5], b[6], b[7], b[8], b[9], b[10], b[11], b[12]
	return cf(a[1] + a[4] * x + a[5] * y + a[6] * z, a[2] + a[7] * x + a[8] * y + a[9] * z, a[3] + a[10] * x + a[11] * y + a[12] * z,
		a[4] * q1 + a[5] * q4 + a[6] * q7, a[4] * q2 + a[5] * q5 + a[6] * q8, a[4] * q3 + a[5] * q6 + a[6] * q9,
		a[7] * q1 + a[8] * q4 + a[9] * q7, a[7] * q2 + a[8] * q5 + a[9] * q8, a[7] * q3 + a[8] * q6 + a[9] * q9,
		a[10] * q1 + a[11] * q4 + a[12] * q7, a[10] * q2 + a[11] * q5 + a[12] * q8, a[10] * q3 + a[11] * q6 + a[12] * q9)
end
C.__add = function(a, b) return cf(a[1] + b.X, a[2] + b.Y, a[3] + b.Z, a[4], a[5], a[6], a[7], a[8], a[9], a[10], a[11], a[12]) end
C.__sub = function(a, b) return cf(a[1] - b.X, a[2] - b.Y, a[3] - b.Z, a[4], a[5], a[6], a[7], a[8], a[9], a[10], a[11], a[12]) end
C.__index = function(s, k)
	if k == "Position" or k == "p" then return v3(s[1], s[2], s[3]) end
	if k == "X" then return s[1] elseif k == "Y" then return s[2] elseif k == "Z" then return s[3] end
	if k == "Rotation" then return cf(0, 0, 0, s[4], s[5], s[6], s[7], s[8], s[9], s[10], s[11], s[12]) end
	if k == "XVector" or k == "RightVector" then return v3(s[4], s[7], s[10]) end
	if k == "YVector" or k == "UpVector" then return v3(s[5], s[8], s[11]) end
	if k == "ZVector" then return v3(s[6], s[9], s[12]) end
	if k == "LookVector" then return v3(-s[6], -s[9], -s[12]) end
	local f = CM[k]
	if f then return f end
	error("CFrame nie ma pola " .. tostring(k), 2)
end
function CM.Inverse(s)
	local x, y, z = s[1], s[2], s[3]
	return cf(-(s[4] * x + s[7] * y + s[10] * z), -(s[5] * x + s[8] * y + s[11] * z), -(s[6] * x + s[9] * y + s[12] * z), s[4], s[7], s[10], s[5], s[8], s[11], s[6], s[9], s[12])
end
function CM.PointToWorldSpace(s, v) return s * v end
function CM.PointToObjectSpace(s, v) return s:Inverse() * v end
function CM.VectorToWorldSpace(s, v) return s.Rotation * v end
function CM.VectorToObjectSpace(s, v) return s.Rotation:Inverse() * v end
function CM.ToWorldSpace(s, o) return s * o end
function CM.ToObjectSpace(s, o) return s:Inverse() * o end
function CM.GetComponents(s) return s[1], s[2], s[3], s[4], s[5], s[6], s[7], s[8], s[9], s[10], s[11], s[12] end
function CM.ToAxisAngle(r)
	local tr = r[4] + r[8] + r[12]
	local ang = math.acos(math.clamp((tr - 1) / 2, -1, 1))
	if ang < 1e-6 then return v3(1), 0 end
	if math.pi - ang < 1e-3 then
		local x, y, z = msqrt(math.max(0, (r[4] + 1) / 2)), msqrt(math.max(0, (r[8] + 1) / 2)), msqrt(math.max(0, (r[12] + 1) / 2))
		if x >= y and x >= z then
			if r[5] + r[7] < 0 then y = -y end
			if r[6] + r[10] < 0 then z = -z end
		elseif y >= z then
			if r[5] + r[7] < 0 then x = -x end
			if r[9] + r[11] < 0 then z = -z end
		else
			if r[6] + r[10] < 0 then x = -x end
			if r[9] + r[11] < 0 then y = -y end
		end
		return v3(x, y, z), ang
	end
	return v3(r[11] - r[9], r[6] - r[10], r[7] - r[5]).Unit, ang
end
function CM.Lerp(a, b, t)
	local ax, an = (a.Rotation:Inverse() * b.Rotation):ToAxisAngle()
	local r = a.Rotation * CFrame.fromAxisAngle(ax, an * t)
	return r + a.Position:Lerp(b.Position, t)
end
function CM.Orthonormalize(a) return a end

local K, KM, Color3 = {}, {}, {}
local function kol(r, g, b) return setmetatable({ R = r or 0, G = g or 0, B = b or 0 }, K) end
K.__index = function(_, k) return KM[k] or error("Color3 nie ma pola " .. tostring(k), 2) end
K.__eq = function(a, b) return a.R == b.R and a.G == b.G and a.B == b.B end
function KM.Lerp(a, b, t) return kol(a.R + (b.R - a.R) * t, a.G + (b.G - a.G) * t, a.B + (b.B - a.B) * t) end
Color3.new = kol
function Color3.fromRGB(r, g, b) return kol(r / 255, g / 255, b / 255) end
function Color3.fromHex(s) s = s:gsub("#", "") return kol(tonumber(s:sub(1, 2), 16) / 255, tonumber(s:sub(3, 4), 16) / 255, tonumber(s:sub(5, 6), 16) / 255) end

local function typeof(x)
	local m = if type(x) == "table" then getmetatable(x) else nil
	if m == V then return "Vector3" elseif m == C then return "CFrame" elseif m == K then return "Color3" end
	if type(x) == "table" and rawget(x, "_klasa") then return "Instance" end
	return _typeof(x)
end
local UDim2 = { fromScale = function() return 0 end, new = function() return 0 end } -- napisów na szyldach podgląd nie rysuje
local Enum = setmetatable({}, { __index = function(_, a) return setmetatable({}, { __index = function(_, b) return a .. "." .. b end }) end })
local ColorSequence = { new = function(a, b) return { a, b or a } end }
local NumberSequence = { new = function(a, b) return { a, b or a } end }
local NumberRange = { new = function(a, b) return { a, b or a } end }

---------------------------------------------------------------- siatki
local EM = {}
EM.__index = EM
local NR = 0
local function nowaSiatka() NR += 1 return setmetatable({ _nr = NR, w = {}, k = {}, t = {}, f = {} }, EM) end
function EM:AddVertex(p) assert(p.X == p.X and p.Y == p.Y and p.Z == p.Z, "NaN w wierzchołku") table.insert(self.w, p) return #self.w end
function EM:AddColor(c, a) assert(c.R == c.R, "NaN w barwie") table.insert(self.k, { c, a }) return #self.k end
function EM:AddTriangle(a, b, c) assert(self.w[a] and self.w[b] and self.w[c], "zły wierzchołek") table.insert(self.t, { a, b, c }) return #self.t end
function EM:SetFaceColors(f, k) assert(self.k[k[1]] and self.k[k[2]] and self.k[k[3]], "zła barwa") self.f[f] = { k[1], k[2], k[3] } end
function EM:SetPosition(i, p) self.w[i] = p end
function EM:SetColor(i, c) self.k[i][1] = c end
function EM:SetColorAlpha(i, a) self.k[i][2] = a end
-- wersje hurtowe; normalnych podgląd nie używa, więc dostają numery ujemne i są pomijane
function EM:BatchAdd(co, x, y)
	local w = table.create(#x)
	for i, v in x do
		w[i] = if co == "MeshAttribute.Vertex" then self:AddVertex(v)
			elseif co == "MeshAttribute.Color" then self:AddColor(v, if type(y) == "table" then y[i] else y or 1)
			elseif co == "MeshAttribute.Face" then self:AddTriangle(v[1], v[2], v[3])
			else -i
	end
	return w
end
function EM:BatchSetFaceAttributes(f, k)
	if #k == 0 or k[1][1] < 0 then return end
	for i, nr in f do self:SetFaceColors(nr, k[i]) end
end
function EM:Destroy() end
local LICZ = { siatki = 0, trojkaty = 0 }
---------------------------------------------------------------- instancje
local Obiekt = {}
local I = {}
local function nowy(klasa)
	return setmetatable({ _klasa = klasa, _p = { Name = klasa, Transparency = 0, Size = v3(1, 1, 1), CFrame = CFrame.new(), Color = kol(0.64, 0.64, 0.64), Material = "Material.Plastic" }, _dz = {}, _at = {} }, I)
end
I.__index = function(s, k)
	local f = Obiekt[k]
	if f then return f end
	if k == "Position" and s._klasa ~= "Attachment" then return s._p.CFrame.Position end
	return s._p[k]
end
local function odepnij(s)
	local r = s._p.Parent
	if r then
		local i = table.find(r._dz, s)
		if i then table.remove(r._dz, i) end
	end
end
I.__newindex = function(s, k, v)
	if k == "Parent" then
		odepnij(s)
		s._p.Parent = v
		if v then table.insert(v._dz, s) end
	elseif k == "Position" and getmetatable(v) == V then
		s._p.CFrame = s._p.CFrame.Rotation + v
	else
		if k == "CFrame" then
			assert(getmetatable(v) == C, "CFrame oczekiwany")
			for i = 1, 12 do assert(v[i] == v[i], "NaN w CFrame " .. tostring(s._p.Name)) end
		end
		if k == "Size" and v ~= 0 and s._klasa ~= "BloomEffect" then assert(getmetatable(v) == V and v.X == v.X and v.X >= 0 and v.Y >= 0 and v.Z >= 0, "zły Size " .. tostring(v)) end
		if k == "Transparency" and type(v) == "number" then assert(v == v, "NaN w Transparency") end
		s._p[k] = v
	end
end
function Obiekt.FindFirstChild(s, n) for _, d in s._dz do if d.Name == n then return d end end return nil end
Obiekt.WaitForChild = Obiekt.FindFirstChild
function Obiekt.GetChildren(s) return table.clone(s._dz) end
function Obiekt.GetDescendants(s)
	local w = {}
	local function id(x) for _, d in x._dz do table.insert(w, d) id(d) end end
	id(s)
	return w
end
function Obiekt.IsA(s, k) return s._klasa == k or (k == "BasePart" and (s._klasa == "Part" or s._klasa == "MeshPart")) end
function Obiekt.Destroy(s) s.Parent = nil end
function Obiekt.IsDescendantOf(s, d) local p = s.Parent while p do if p == d then return true end p = p.Parent end return false end
function Obiekt.BulkMoveTo(_, cz, cfy) for i, c in cz do c.CFrame = cfy[i] end end
function Obiekt.SetAttribute(s, k, v) s._at[k] = v end
function Obiekt.GetAttribute(s, k) return s._at[k] end
function Obiekt.SetTextureOffset() end
function Obiekt.IsRunning() return true end
function Obiekt.Clone(s)
	local n = nowy(s._klasa)
	for k, v in s._p do if k ~= "Parent" then n._p[k] = v end end
	rawset(n, "_em", rawget(s, "_em"))
	for _, d in s._dz do
		local c = d:Clone()
		c.Parent = n
	end
	return n
end
function Obiekt.CreateEditableMesh() return nowaSiatka() end
function Obiekt.CreateEditableMeshAsync(_, c)
	local n = nowaSiatka()
	n.w, n.k, n.t, n.f = table.clone(c.em.w), {}, c.em.t, table.clone(c.em.f)
	for i, k in c.em.k do n.k[i] = { k[1], k[2] } end
	n.zywa = true
	return n
end
function Obiekt.CreateDataModelContentAsync(_, c) return "CreateContentResult.Success", c end
function Obiekt.CreateMeshPartAsync(_, c)
	local m = nowy("MeshPart")
	local em = c.em
	assert(#em.t > 0, "pusta siatka")
	assert(#em.t < 20000, "za dużo trójkątów " .. #em.t)
	local a, b = v3(1e9, 1e9, 1e9), v3(-1e9, -1e9, -1e9)
	for _, p in em.w do a, b = a:Min(p), b:Max(p) end
	m.Size = b - a
	LICZ.siatki += 1
	LICZ.trojkaty += #em.t
	rawset(m, "_em", { em = em, sr = (a + b) / 2, roz = b - a })
	return m
end
local Instance = { new = function(k, r)
	local o = nowy(k)
	if r then o.Parent = r end
	return o
end }
local Content = { fromObject = function(em) return { em = em } end }
local uslugi = { AssetService = nowy("AssetService"), Lighting = nowy("Lighting"), RunService = nowy("RunService") }
local game = { GetService = function(_, n) return uslugi[n] or error("brak usługi " .. n) end }
local workspace = nowy("Workspace")
local CurrentCamera = nowy("Camera")
CurrentCamera.ViewportSize = { X = 1280, Y = 592 }
workspace.CurrentCamera = CurrentCamera
local function warn(...) print("UWAGA", ...) end
local task = { wait = function() end, spawn = function(f, ...) f(...) end, defer = function(f, ...) f(...) end }

---------------------------------------------------------------- zrzut sceny do tekstu
local wypisane = {}
local function siatkaId(e)
	local em = e.em
	if wypisane[em] and not em.zywa then return em._nr end
	wypisane[em] = true
	local id = em._nr
	if em.zywa then
		NR += 1
		id = NR
	end
	local w = table.create(#em.w)
	for i, p in em.w do
		local q = p - e.sr
		w[i] = ("%.4f %.4f %.4f"):format(q.X, q.Y, q.Z)
	end
	local t = {}
	for i, f in em.t do
		local k = em.f[i]
		if k and (em.k[k[1]][2] > 0.003 or em.k[k[2]][2] > 0.003 or em.k[k[3]][2] > 0.003) then
			table.insert(t, ("%d %d %d %d %d %d"):format(f[1] - 1, f[2] - 1, f[3] - 1, k[1] - 1, k[2] - 1, k[3] - 1))
		end
	end
	local k = {}
	for i, c in em.k do k[i] = ("%.4f %.4f %.4f %.3f"):format(c[1].R, c[1].G, c[1].B, c[2]) end
	print(("M|%d|%.4f %.4f %.4f|%s|%s|%s"):format(id, e.roz.X, e.roz.Y, e.roz.Z, table.concat(w, " "), table.concat(t, " "), table.concat(k, " ")))
	return id
end
local function cfs(c)
	local t = {}
	for i = 1, 12 do t[i] = ("%.5f"):format(c[i]) end
	return table.concat(t, " ")
end
local function zrzut(korzenie, t, kam, fov)
	local wiersze = {}
	local ile = 0
	for _, r in korzenie do
		for _, d in r:GetDescendants() do
			if d._klasa == "MeshPart" or d._klasa == "Part" then
				if d.Transparency < 0.985 then
					ile += 1
					local id
					local roz = d.Size
					if d._klasa == "MeshPart" then
						id = siatkaId(rawget(d, "_em"))
					else
						local sm = d._dz[1]
						id = if (sm and sm._klasa == "SpecialMesh") or d.Shape == "PartType.Ball" then "kula" elseif d.Shape == "PartType.Cylinder" then "walec" else "blok"
						if id == "kula" and sm and sm._klasa == "SpecialMesh" then roz = roz * (sm.Scale or v3(1, 1, 1)) end
					end
					table.insert(wiersze, ("P|%s|%.4f %.4f %.4f|%s|%.4f %.4f %.4f %.3f|%s|%s"):format(tostring(id), roz.X, roz.Y, roz.Z, cfs(d.CFrame), d.Color.R, d.Color.G, d.Color.B, d.Transparency, if d.Material == "Material.Neon" then "1" else "0", if d.DoubleSided then "1" else "0"))
				end
			elseif d._klasa == "Beam" and d.Enabled then
				local a, b = d.Attachment0.CFrame, d.Attachment1.CFrame
				local p0, p3 = a.Position, b.Position
				local p1, p2 = p0 + a.XVector * (d.CurveSize0 or 0), p3 - b.XVector * (d.CurveSize1 or 0)
				table.insert(wiersze, ("B|%.4f %.4f %.4f %.4f %.4f %.4f %.4f %.4f %.4f %.4f %.4f %.4f|%.4f %.4f|%s|%.4f %.4f %.4f %.4f %.4f %.4f|%.3f %.3f|%.2f %.2f %.2f|%s"):format(p0.X, p0.Y, p0.Z, p1.X, p1.Y, p1.Z, p2.X, p2.Y, p2.Z, p3.X, p3.Y, p3.Z, d.Width0, d.Width1, if d.FaceCamera then "1" else "0", d.Color[1].R, d.Color[1].G, d.Color[1].B, d.Color[2].R, d.Color[2].G, d.Color[2].B, d.Transparency[1], d.Transparency[2], d.Brightness or 1, d.LightEmission or 0, d.ZOffset or 0, if d.TextureMode == "TextureMode.Stretch" then "1" else "0"))
			end
		end
	end
	print(("F|%.3f|%s|%.3f"):format(t, cfs(kam), fov))
	for _, w in wiersze do print(w) end
	print("E|" .. ile)
end
