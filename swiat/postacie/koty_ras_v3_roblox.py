#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gładkie koty ras v3 → Roblox (zgoda Pawła 24.12.2026: „tak wgraj elfa”, potem „wgraj je” o sześciu rasach).

    python -B swiat/postacie/koty_ras_v3_roblox.py wgraj   <rasa>   # GLB (po `rendery <rasa>`) → jeden zasób Model
    python -B swiat/postacie/koty_ras_v3_roblox.py wstaw   <rasa>   # ReplicatedStorage/KotyRasV3Import/<Id>: siatki w układzie kota
    python -B swiat/postacie/koty_ras_v3_roblox.py podmien <rasa>   # klocki → siatki w obu wzorach (świat i wybór rasy)
    python -B swiat/postacie/koty_ras_v3_roblox.py cofnij  <rasa>   # dzisiejsze klocki z kopii w ServerStorage/KotyRasKopiaPrzedV3

Kości, stawy, zaczepy i klipy wzorów zostają: wymieniane są tylko widoczne części przyspawane do kości. Wzory:
ReplicatedStorage/KotyRasSwiat (świat i walka) oraz WyborKlasyModele (wybór rasy, skala 1,4). Tylko Edit, bez publikacji.
Stan wgrania: koty_ras_v3_zasoby.json, zapisywany przed wysłaniem (ochrona przed podwójnym zasobem).
"""
import json
import os
import shutil
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
for _p in (os.path.join(REPO, "swiat", "bizuteria_scenka"), TU, os.path.join(REPO, "tools"), REPO):
    if _p not in sys.path:
        sys.path.insert(0, _p)
sys.dont_write_bytecode = True

ID = {"elf": "Elf", "czlowiek": "Human", "polbog": "Demigod", "goblin": "Goblin", "mroczny_elf": "DarkElf", "ork": "Orc",
      "demon": "Demon"}
STAN = os.path.join(TU, "koty_ras_v3_zasoby.json")

WSPOLNE = r'''
local HS, RS, SS = game:GetService("HttpService"), game:GetService("ReplicatedStorage"), game:GetService("ServerStorage")
local CHS = game:GetService("ChangeHistoryService")
local ID = "__ID__"
local WZORY = { "KotyRasSwiat", "WyborKlasyModele" }
local function kopia(wz) return "Race_" .. ID .. "__" .. wz end
'''

# importer może obrócić i przeskalować całość: szukamy obrotu Q i skali po środkach części, potem układ kota
WSTAW = WSPOLNE + r'''
local D = HS:JSONDecode([==[__DANE__]==])
local k = RS:FindFirstChild("KotyRasV3Import")
local imp = k and k:FindFirstChild("import_" .. ID)
if not imp then return "STOP: brak importu" end
local czesci, ile = {}, 0
for _, d in imp:GetDescendants() do
	if d:IsA("MeshPart") then
		local n = D.czesci[d.Name] and d.Name or d.Name:gsub("%.%d+$", "")
		if not D.czesci[n] then return "STOP: nieznana siatka " .. d.Name end
		if czesci[n] then return "STOP: podwójna siatka " .. n end
		czesci[n] = d
		ile += 1
	end
end
for n in D.czesci do if not czesci[n] then return "STOP: brak siatki " .. n end end
local function V(t) return Vector3.new(t[1], t[2], t[3]) end
local sK, sR = Vector3.zero, Vector3.zero
for n, p in czesci do sK += V(D.czesci[n].srodek) / ile; sR += p.Position / ile end
local a, b = 0, 0
for n, p in czesci do a += (p.Position - sR).Magnitude; b += (V(D.czesci[n].srodek) - sK).Magnitude end
local skala = a / b
local naj, Q = math.huge, nil
-- obrót całości: dowolny wokół pionu (co 1°, potem dokładnie), do tego 6 ułożeń „góry”
local gory = { CFrame.identity, CFrame.Angles(math.pi / 2, 0, 0), CFrame.Angles(-math.pi / 2, 0, 0), CFrame.Angles(math.pi, 0, 0),
	CFrame.Angles(0, 0, math.pi / 2), CFrame.Angles(0, 0, -math.pi / 2) }
local function blad(q)
	local e = 0
	for n, p in czesci do e = math.max(e, (p.Position - sR - q:VectorToWorldSpace((V(D.czesci[n].srodek) - sK) * skala)).Magnitude) end
	return e / skala
end
for _, g in gory do
	for st = 0, 359 do
		local q = CFrame.Angles(0, math.rad(st), 0) * g
		local e = blad(q)
		if e < naj then naj, Q = e, q end
	end
end
for _, krok in { 0.1, 0.01, 0.001 } do
	local baza = Q
	for i = -10, 10 do
		local q = CFrame.Angles(0, math.rad(i * krok), 0) * baza
		local e = blad(q)
		if e < naj then naj, Q = e, q end
	end
end
if naj > 0.02 then return ("STOP: środki nie pasują, błąd %.3f, skala %.4f"):format(naj, skala) end
local stary = k:FindFirstChild(ID)
if stary then stary:Destroy() end
local m = Instance.new("Folder")
m.Name = ID
local rozm, tekstura = 0, nil
for n, p in czesci do
	local c = D.czesci[n]
	local q = p:Clone()
	local sa = q:FindFirstChildWhichIsA("SurfaceAppearance")
	local t = if sa and sa.ColorMap ~= "" then sa.ColorMap else q.TextureID
	if t ~= "" then tekstura = t end
	q:ClearAllChildren()
	-- układ siatki względem układu kota (po zdjęciu obrotu importu)
	local lok = (Q:Inverse() * p.CFrame.Rotation)
	local wym = p.Size / skala
	local w = lok:VectorToWorldSpace(wym)
	local o = V(c.rozmiar)
	rozm = math.max(rozm, math.abs(math.abs(w.X) - o.X), math.abs(math.abs(w.Y) - o.Y), math.abs(math.abs(w.Z) - o.Z))
	q.Size = wym
	q.CFrame = CFrame.new(V(c.srodek)) * lok
	q.Name = c.nazwa
	q:SetAttribute("Kosc", c.kosc)
	q.Anchored, q.CanCollide, q.CanQuery, q.CanTouch, q.CastShadow, q.Massless = true, false, false, false, false, true
	-- Plastic, nie SmoothPlastic: płaska twarz w odblasku słońca bielała i gubiła oczy (24.12.2026)
	q.Material, q.Color, q.Transparency = Enum.Material.Plastic, Color3.new(1, 1, 1), 0
	q.Parent = m
end
if not tekstura then m:Destroy() return "STOP: import nie ma tekstury" end
for _, q in m:GetChildren() do q.TextureID = tekstura end
m:SetAttribute("Tekstura", tekstura)
m.Parent = k
imp:Destroy()
return ("ok: siatek %d, skala importu %.4f, błąd środków %.4f, błąd wymiarów %.4f, tekstura %s"):format(ile, skala, naj, rozm, tekstura)
'''

PODMIEN = WSPOLNE + r'''
local D = HS:JSONDecode([==[__DANE__]==])
local src = RS:FindFirstChild("KotyRasV3Import") and RS.KotyRasV3Import:FindFirstChild(ID)
if not src then return "STOP: brak siatek — najpierw wstaw" end
local rec = CHS:TryBeginRecording("Kot v3 " .. ID .. ": podmiana klocków na siatki")
local kf = SS:FindFirstChild("KotyRasKopiaPrzedV3")
if not kf then
	kf = Instance.new("Folder")
	kf.Name = "KotyRasKopiaPrzedV3"
	kf:SetAttribute("Wygenerowane", true)
	kf:SetAttribute("Zrodlo", "swiat/postacie/koty_ras_v3_roblox.py — klocki kotów sprzed v3 (polecenie cofnij)")
	kf.Parent = SS
end
local out = {}
for _, wz in WZORY do
	local m = RS[wz]:FindFirstChild("Race_" .. ID)
	if not m then return "STOP: brak wzoru " .. wz end
	local s = m:GetScale()
	-- układ kota w tym wzorze: przód kota (+Z) patrzy w −Z wzoru; położenie z kości, resztę sprawdza błąd
	local obr = CFrame.Angles(0, math.pi, 0)
	local o, ile = Vector3.zero, 0
	for n, v in D.kosci do
		local b = m:FindFirstChild(n)
		if not b then return "STOP: brak kości " .. n .. " w " .. wz end
		o += b.Position - obr:VectorToWorldSpace(Vector3.new(v[1], v[2], v[3]) * s)
		ile += 1
	end
	o /= ile
	local blad = 0
	for n, v in D.kosci do
		blad = math.max(blad, (m[n].Position - o - obr:VectorToWorldSpace(Vector3.new(v[1], v[2], v[3]) * s)).Magnitude)
	end
	if blad > 0.02 then return ("STOP: kości %s nie pasują do danych, błąd %.3f"):format(wz, blad) end
	-- kopia widocznych części (bez klipów); tylko za pierwszym razem, żeby nie nadpisać oryginału siatkami
	if not kf:FindFirstChild(kopia(wz)) then
		local c = m:Clone()
		c.Name = kopia(wz)
		if c:FindFirstChild("AnimSaves") then c.AnimSaves:Destroy() end
		c.Parent = kf
	end
	local usun, dod = 0, 0
	for _, b in m:GetChildren() do
		if b:IsA("BasePart") then
			for _, c in b:GetChildren() do
				if c:IsA("WeldConstraint") then c:Destroy()
				elseif c:IsA("BasePart") then c:Destroy(); usun += 1 end
			end
		end
	end
	for _, q in src:GetChildren() do
		local b = m[q:GetAttribute("Kosc")]
		local p = q:Clone()
		p:SetAttribute("Kosc", nil)
		p.Size = q.Size * s
		p.CFrame = CFrame.new(o) * obr * (CFrame.new(q.Position * s) * q.CFrame.Rotation)
		p.Anchored = false
		local w = Instance.new("WeldConstraint")
		w.Part0, w.Part1 = b, p
		w.Parent = p
		p.Parent = b
		dod += 1
	end
	m:SetAttribute("Postac", "kot_v3___RASA__")
	m:SetAttribute("Zrodlo", "swiat/postacie/koty_ras_v3_roblox.py (Paweł 24.12.2026)")
	table.insert(out, ("%s: skala %.2f, błąd kości %.4f, klocków −%d, siatek +%d"):format(wz, s, blad, usun, dod))
end
-- siatki robocze niepotrzebne graczom (wstaw odtworzy je z zasobu)
src:Destroy()
if #RS.KotyRasV3Import:GetChildren() == 0 then RS.KotyRasV3Import:Destroy() end
if rec then CHS:FinishRecording(rec, Enum.FinishRecordingOperation.Commit) end
return "ok: " .. table.concat(out, " | ")
'''

COFNIJ = WSPOLNE + r'''
local kf = SS:FindFirstChild("KotyRasKopiaPrzedV3")
if not kf then return "STOP: brak kopii" end
for _, wz in WZORY do if not kf:FindFirstChild(kopia(wz)) then return "STOP: brak kopii " .. wz end end
local rec = CHS:TryBeginRecording("Kot v3 " .. ID .. ": powrót do klocków")
for _, wz in WZORY do
	local m, c = RS[wz]["Race_" .. ID], kf[kopia(wz)]:Clone()
	if m:FindFirstChild("AnimSaves") then m.AnimSaves.Parent = c end
	c.Name = m.Name
	m:Destroy()
	c.Parent = RS[wz]
end
if rec then CHS:FinishRecording(rec, Enum.FinishRecordingOperation.Commit) end
return "ok: klocki przywrócone (kopia została)"
'''


def dane(rasa):
    """Środki i wymiary siatek w układzie kota (nazwy jak w GLB) oraz środki kości w spoczynku."""
    import numpy as np
    from swiat.postacie import koty_ras_v3 as K
    if rasa != "elf":
        from swiat.postacie import koty_ras_v3_rasy as R
        R.zaladuj(rasa)
    from swiat.postacie import zbroje_gladkie as Z
    cz = {}
    for kl, s in K.siatki(rasa).items():
        lo, hi = np.asarray(s["V"]).min(0), np.asarray(s["V"]).max(0)
        cz[kl.replace("|", "_")] = {"nazwa": kl.split("|")[0], "kosc": s["kosc"], "srodek": ((lo + hi) / 2).round(5).tolist(),
                                    "rozmiar": (hi - lo).round(5).tolist()}
    return {"czesci": cz, "kosci": {k: [float(x) for x in v] for k, v in Z.srodki().items()}}


def main(argv):
    import roblox_import as RI
    import sakwa_roblox as SA
    from studio_mcp import StudioError, StudioMCP
    for st_ in (sys.stdout, sys.stderr):
        if hasattr(st_, "reconfigure"):
            st_.reconfigure(encoding="utf-8")
    if len(argv) != 2 or argv[0] not in ("wgraj", "wstaw", "podmien", "cofnij") or argv[1] not in ID:
        sys.exit(__doc__)
    co, rasa = argv
    from swiat.postacie import koty_ras_v3 as K
    SA.STAN, SA.KONTENER, SA.KRAINY = STAN, "KotyRasV3Import", {rasa: rasa}
    plik = os.path.join(K.WYNIK, rasa + ".glb")
    SA.glb = lambda _k: plik
    with StudioMCP(timeout=300) as s:
        gry = json.loads(s.call("list_roblox_studios", {})["text"])["studios"]
        sid = next((g["id"] for g in gry if str(SA.MIEJSCE) in g.get("name", "")), None)     # obok bywa plik szkiców VFX
        if not sid:
            sys.exit("Studio z grą nie jest otwarte")
        if "Current Studio Mode: Edit" not in s.call("get_studio_state", {"studio_id": sid})["text"]:
            sys.exit("Studio nie jest w trybie Edit — nic nie robię")

        def luau(k):
            r = s.call("execute_luau", {"code": k, "datamodel_type": "Edit", "studio_id": sid}, timeout=240)
            if r["is_error"]:
                raise StudioError(r["text"][:2000])
            w = (r["text"] or "").strip().strip('"')
            if w.startswith("STOP"):
                sys.exit(w)
            return w

        def chmura(metoda, endpoint, body=None, files=None, scopes=("asset:read",)):
            if body and "request" in body:                 # opis zasobu: kot rasy, nie sakwa
                body["request"].update(displayName="BC Kot v3 " + ID[rasa],
                                       description="Blocky&Crycket: kot rasy (%s), siatki z Blendera — swiat/postacie/koty_ras_v3.py" % rasa)
            arg = {"method": metoda, "endpoint": endpoint, "scopes": list(scopes), "studio_id": sid}
            if body is not None:
                arg["body"] = json.dumps(body)
            if files:
                arg["files"] = files
            r = s.call("open_cloud_invoke", arg, timeout=300)
            kod, d = RI.rozbierz_odpowiedz(r["text"] or "")
            return kod, d, r["text"] or "", bool(r["is_error"])

        def kod(t):
            return SA.NAGLOWEK + t.replace("__ID__", ID[rasa]).replace("__RASA__", rasa).replace(
                "__DANE__", json.dumps(dane(rasa)) if "__DANE__" in t else "")
        if co == "wgraj":
            shutil.copyfile(os.path.join(K.CACHE, rasa + ".glb"), plik)
            SA.wgraj([rasa], luau, chmura, RI, StudioError)
        elif co == "wstaw":
            z = SA.stan().get(rasa) or {}
            if not z.get("asset"):
                sys.exit("brak zasobu — najpierw wgraj")
            imp = "import_" + ID[rasa]
            luau(SA.kod(SA.KONTENER_KOD.replace("swiat/bizuteria_scenka/sakwa_roblox.py — modele sakiew biżuterii (D-271)",
                                                "swiat/postacie/koty_ras_v3_roblox.py — siatki kotów v3 (robocze)"),
                        K=SA.KONTENER, IMP=imp))
            r = s.call("insert_asset", {"assetId": str(z["asset"]), "assetName": imp, "assetType": "Model", "datamodel_type": "Edit",
                                        "parentPath": "game.ReplicatedStorage." + SA.KONTENER, "studio_id": sid}, timeout=300)
            if r["is_error"]:
                sys.exit("insert_asset: " + (r["text"] or "")[:400])
            print(luau(kod(WSTAW)))
        else:
            print(luau(kod(PODMIEN if co == "podmien" else COFNIJ)))


if __name__ == "__main__":
    main(sys.argv[1:])
