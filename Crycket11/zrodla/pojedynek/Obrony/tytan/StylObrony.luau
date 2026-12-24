-- Cardboard Titan: wygląd planszy bramkarza, miejsce styku z piłką i dane obrony.
local AssetService = game:GetService("AssetService")
local L = require(script.Parent.Klocki)
local S = require(script.Parent.Siatki)
local los, E = L.los, S.E
local V3, RGB = Vector3.new, Color3.fromRGB
local function troj(em, a, b, c, ka, kb, kc) em:SetFaceColors(em:AddTriangle(em:AddVertex(a), em:AddVertex(b), em:AddVertex(c)), { ka, kb, kc }) end
local function czworo(em, a, b, c, d, ka, kb, kc, kd)
	troj(em, a, b, c, ka, kb, kc)
	troj(em, a, c, d, ka, kc, kd)
end
local function skrawek(ziarno) -- skrawek tektury: wygięta płytka z ciemnym rantem, widoczna z obu stron
	local em = AssetService:CreateEditableMesh()
	L.naroza(em, 1)
	local jas, sre, rant = em:AddColor(E(RGB(222, 172, 114)), 1), em:AddColor(E(RGB(186, 134, 82)), 1), em:AddColor(E(RGB(112, 70, 40)), 1)
	local function p(x, y, z) return V3(x * (0.8 + 0.1 * los(ziarno, y > 0 and 5 or 6)), y * 0.55, 0.22 * (1 - x * x) + z) end
	for _, z in { 0.04, -0.04 } do
		for q = 0, 3 do
			local x0, x1 = -1 + q / 2, -0.5 + q / 2
			local a, b, c, d = p(x0, -1, z), p(x1, -1, z), p(x1, 1, z), p(x0, 1, z)
			if z > 0 then czworo(em, a, b, c, d, jas, sre, jas, jas) else czworo(em, d, c, b, a, sre, sre, sre, sre) end
		end
	end
	for q = 0, 3 do
		local x0, x1 = -1 + q / 2, -0.5 + q / 2
		czworo(em, p(x0, -1, -0.04), p(x1, -1, -0.04), p(x1, -1, 0.04), p(x0, -1, 0.04), rant, rant, rant, rant)
		czworo(em, p(x0, 1, 0.04), p(x1, 1, 0.04), p(x1, 1, -0.04), p(x0, 1, -0.04), rant, rant, rant, rant)
	end
	local m = L.czesc(em, Enum.Material.Neon, 0.02)
	m.DoubleSided = true
	return m
end
return {
	NAZWA = "Cardboard Titan", moc = 98700, godlo = 2,
	PK = V3(-1.2, 3.55, 7.2), -- środek piłki w siłowaniu, w układzie bramki (U.BRAMA)
	odjazd = 1, -- o ile kamera cofa się i podnosi, żeby zmieścić obronę (1 = tytan za bramką)
	pasy = { { 0, RGB(255, 236, 190) }, { 0.08, RGB(226, 146, 66) }, { 0.9, RGB(176, 98, 40) }, { 2.0, RGB(112, 58, 30) }, { 4.3, RGB(164, 94, 44) } },
	linie = { RGB(236, 176, 104), RGB(255, 232, 186), RGB(202, 126, 62), RGB(74, 38, 22) },
	slonce = { RGB(255, 246, 214), RGB(250, 214, 150) }, krag = { RGB(255, 250, 232), RGB(120, 255, 208) },
	pismo = { RGB(255, 255, 250), RGB(255, 222, 158), RGB(214, 122, 44), RGB(128, 66, 26), RGB(48, 24, 16) },
	sw = RGB(255, 206, 130),
	krawedz = { RGB(255, 214, 150), RGB(255, 236, 196) }, luk = RGB(255, 196, 110),
	krople = { RGB(214, 160, 100), RGB(255, 232, 190), RGB(240, 218, 176), RGB(255, 255, 246) },
	blysk = { RGB(255, 250, 232), RGB(250, 206, 136) },
	drobina = skrawek,
}
