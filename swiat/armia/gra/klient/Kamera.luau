--!nonstrict
-- Kocia armia: kamera walki, scen i domu. Wstrząsy i kopnięcia obrazu dodawane na końcu.
local RunService = game:GetService("RunService")
local K = {}
local sin, exp, clamp, max = math.sin, math.exp, math.clamp, math.max
K.tryb = "dom" -- dom | walka | scena
K.scena = nil :: ((number) -> (CFrame, number?))? -- tryb „scena”: funkcja zwraca CFrame i pole widzenia
local cel, patrz = Vector3.new(0, 20, 50), Vector3.zero
local trz, trzT, fovK, t = 0, 0, 0, 0
local POLE = 62
K.boss = 0 -- 0..1: kamera dalej i wyżej przy Królu
K.rzad = 999 -- odległość najbliższego żywego rzędu: kamera staje przed nim, choćby kot wybiegł dalej
K.wyzej = 0 -- o ile wyżej patrzy: przy samym Królu podnosi wzrok, żeby jego twarz nie chowała się za paskiem życia
local NAJBLIZEJ = 184 -- przy Królu kamera nie podjeżdża bliżej, żeby koty pod zderzakiem nie znikały za kartami

function K.wstrzasnij(sila: number, czas: number?)
	trz = max(trz, sila)
	trzT = max(trzT, czas or 0.35)
end
function K.kop(ile: number) fovK = clamp(fovK + ile, -14, 18) end
function K.ustaw(tryb: string, scena)
	local c = workspace.CurrentCamera
	K.tryb, K.scena = tryb, scena
	if tryb == "dom" then
		-- kamera domu bierze kierunek z ostatniego kadru, a po tańcu zwycięzców patrzyła tyłem do toru
		if c.CameraType ~= Enum.CameraType.Custom then
			local q = c.CFrame.Position
			c.CFrame = CFrame.lookAt(q, q + Vector3.new(0, -0.28, -1))
		end
		c.CameraType = Enum.CameraType.Custom
		local p = game:GetService("Players").LocalPlayer
		local h = p.Character and p.Character:FindFirstChildOfClass("Humanoid")
		if h then c.CameraSubject = h end
	else
		c.CameraType = Enum.CameraType.Scriptable
	end
	K.odNowa = true
end
-- p = kot gracza na torze, x0 = środek toru
function K.krok(dt: number, p: Vector3?, x0: number)
	t += dt
	local c = workspace.CurrentCamera
	trzT -= dt
	if trzT <= 0 then trz *= exp(-14 * dt) end
	fovK *= exp(-7 * dt)
	local cf, pole = nil, POLE
	if K.tryb == "walka" and p then
		-- na wąskim ekranie patrzymy z trochę większej wysokości
		local b = K.boss
		local dx = (p.X - x0) * 0.55
		local z = max(p.Z, -(K.rzad - 3))
		if b > 0.3 then z = max(z, -NAJBLIZEJ) end
		local ce = Vector3.new(x0 + dx, 19 + b * 16, z + 25 + b * 24)
		local pa = Vector3.new(x0 + dx * 0.75, 3 - b * 3 + K.wyzej, z - 13 - b * 5)
		if K.odNowa then cel, patrz, K.odNowa = ce, pa, false end
		local a = 1 - exp(-9 * dt)
		cel, patrz = cel:Lerp(ce, a), patrz:Lerp(pa, a)
		cf, pole = CFrame.lookAt(cel, patrz), POLE + b * 5
	elseif K.tryb == "scena" and K.scena then
		local f, q = K.scena(dt)
		cf, pole = f, q or POLE
	end
	if cf then
		if trz > 0.01 then
			cf *= CFrame.new(sin(t * 71) * trz * 0.5, sin(t * 83 + 1) * trz * 0.5, 0) * CFrame.Angles(sin(t * 67) * trz * 0.012, sin(t * 59 + 2) * trz * 0.012, sin(t * 77) * trz * 0.014)
		end
		c.CFrame = cf
		c.FieldOfView = pole + fovK
	else
		if c.CameraType ~= Enum.CameraType.Custom then c.CameraType = Enum.CameraType.Custom end
		c.FieldOfView = 68 + fovK
	end
end
K.RunService = RunService
return K
