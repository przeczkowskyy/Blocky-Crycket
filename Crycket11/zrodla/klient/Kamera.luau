-- Kamera: wszędzie ta sama, krąży wokół kotka tak, jak obróci ją gracz (zwykła kamera Robloxa patrzy na niewidoczny punkt przy głowie).
-- Skill, kapsuła i notatnik przejmują ją na chwilę: `scena()`, potem `wroc(p, kat)` albo od razu `postaw(p, kat)`.
-- Miejsca są w świecie, a kąty jak u kotka: 0 = wzdłuż pasów, do bramki. Cały układ boiska stoi w świecie obrócony o OBR.
local gracz = game:GetService("Players").LocalPlayer
local V3, CF = Vector3.new, CFrame.new
local sin, cos, min = math.sin, math.cos, math.min
local Y = Vector3.yAxis
local K = { FOV = 50 }
local b = require(game:GetService("ReplicatedStorage"):WaitForChild("Crycket"):WaitForChild("BoiskoDane")).CF.LookVector
local OBR = math.atan2(-b.X, -b.Z)
local GLOWA, DAL, WYS = 4.2, 24, 7.8 -- punkt przy głowie; kamera za kotkiem i nad tym punktem
local ZWYKLA = math.sqrt(DAL * DAL + WYS * WYS)
local BLISKO, DALEKO, WRACA = 12, 44, 0.5
local kamera = workspace.CurrentCamera

local oko = Instance.new("Part")
oko.Name, oko.Anchored, oko.CanCollide, oko.CanQuery, oko.CanTouch, oko.Transparency, oko.Size = "Oko", true, false, false, false, 1, V3(1, 1, 1)
oko.Parent = workspace
local zoom, powrot, nr = ZWYKLA, nil, 0

function K.za(p, kat) -- skąd patrzy kamera stojąca za kotkiem, w odległości, którą wybrał gracz
	local s = zoom / ZWYKLA
	kat += OBR
	return CFrame.lookAt(p + V3(sin(kat) * DAL * s, GLOWA + WYS * s, cos(kat) * DAL * s), p + Y * GLOWA)
end
function K.scena() -- od teraz kamerę ustawia ktoś inny
	if kamera.CameraType == Enum.CameraType.Custom then zoom = math.clamp((kamera.CFrame.Position - oko.Position).Magnitude, BLISKO, DALEKO) end
	powrot = nil
	kamera.CameraType = Enum.CameraType.Scriptable
end
function K.postaw(p, kat) -- od razu za kotkiem i pod sterowanie gracza
	powrot = nil
	nr += 1
	local moj = nr
	oko.CFrame = CF(p + Y * GLOWA)
	kamera.CameraType = Enum.CameraType.Scriptable
	kamera.CFrame, kamera.FieldOfView = K.za(p, kat), K.FOV
	gracz.CameraMinZoomDistance, gracz.CameraMaxZoomDistance = zoom, zoom -- kamera Robloxa ma przejąć tę samą odległość
	kamera.CameraSubject, kamera.CameraType = oko, Enum.CameraType.Custom
	task.delay(0.4, function()
		if nr == moj then gracz.CameraMinZoomDistance, gracz.CameraMaxZoomDistance = BLISKO, DALEKO end
	end)
end
function K.wroc(p, kat) -- płynnie ze sceny za kotka: łukiem dookoła niego, żeby nie zniknął z kadru
	K.scena()
	local od, s = kamera.CFrame, zoom / ZWYKLA
	local r = od.Position - (p + Y * GLOWA)
	local a = math.atan2(r.X, r.Z)
	local obrot = (kat + OBR - a + math.pi) % (2 * math.pi) - math.pi -- krótszą drogą
	powrot = {
		x = 0, fov = kamera.FieldOfView, kat = kat, czas = WRACA + 0.15 * math.abs(obrot),
		a = a, obrot = obrot, dal = V3(r.X, 0, r.Z).Magnitude, wys = r.Y, naDal = DAL * s, naWys = WYS * s,
		cel = r + od.LookVector * r.Magnitude, -- punkt, na który patrzyła scena, względem głowy kotka
	}
end
function K.swobodna() return kamera.CameraType == Enum.CameraType.Custom end
function K.kat() -- dokąd teraz patrzy
	local w = kamera.CFrame.LookVector
	return math.atan2(-w.X, -w.Z) - OBR
end
function K.klatka(p, dt) -- p: kotek w świecie
	oko.CFrame = CF(p + Y * GLOWA)
	if not powrot then return end
	local w = powrot
	w.x = min(1, w.x + dt / w.czas)
	local u = w.x * w.x * (3 - 2 * w.x)
	local a, d = w.a + w.obrot * u, w.dal + (w.naDal - w.dal) * u
	kamera.CFrame = CFrame.lookAt(oko.Position + V3(sin(a) * d, w.wys + (w.naWys - w.wys) * u, cos(a) * d), oko.Position + w.cel * (1 - u) ^ 2)
	kamera.FieldOfView = w.fov + (K.FOV - w.fov) * u
	if w.x >= 1 then K.postaw(p, w.kat) end
end
function K.przesun(v) -- świat przesunął się o v
	kamera.CFrame += v
	oko.CFrame += v
end
return K
