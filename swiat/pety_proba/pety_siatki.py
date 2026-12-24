# -*- coding: utf-8 -*-
"""Pety z siatek Blendera → Roblox i rig gry: jajko premium (D-332; zgoda Pawła na wgranie 24.12.2026: „tak”) i gładkie
pety krain (D-341; Paweł 24.12.2026: „Nie pytaj mnie o wgrywanie, tylko od razu sobie wgraj”).

    python -B swiat/pety_proba/pety_siatki.py wgraj  [<id>…]   # GLB → jeden zasób Model na peta (raz; stan niżej)
    python -B swiat/pety_proba/pety_siatki.py wstaw  [<id>…]   # ReplicatedStorage/PetySiatki/<id>: jedna siatka na kość

Źródło: swiat/postacie/wynik/<id>/ (<id>.glb i <id>_rig.json — tworzy je swiat/jajka_candy/plansza_premium.py eksport <id>).
Pety krain: pliki i wymiary robi pety_v3_gra.py; kości i klipy zostają z rigu z klocków (dane_petow.py, "siatki": "v3").
Epickie i legendarne mają SurfaceAppearance z maską świecenia, światełka (świetliki, iskry) to siatki Neon bez tekstury.
Wzory siatek stoją w układzie rigu gry (przód −Z, początek = ziemia pod petem, skala 1). RigPetow.zbuduj klonuje je i spawa
do kości, gdy dane rigu mają pole `siatki`. Rig (kości, klipy) liczy rig_siatek() dla dane_petow.py (pety z polem
`"siatki": true` w ustawienia.json). Tylko Edit, bez publikacji.
"""
import json
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.dont_write_bytecode = True
for _p in (os.path.join(REPO, "swiat", "bizuteria_scenka"), os.path.join(REPO, "swiat", "postacie"), os.path.join(REPO, "tools"), REPO):
    if _p not in sys.path:
        sys.path.insert(0, _p)

WYNIK = os.path.join(REPO, "swiat", "postacie", "wynik")
STAN = os.path.join(TU, "pety_siatki_zasoby.json")
KONTENER = "PetySiatki"
PREMIUM = ["gummy_cub", "sprinkle_hedgehog", "lolli_chameleon", "cupcake_crab", "cosmic_axolotl", "prism_pegasus"]
from pety_v3_gra import GRA as GRA_V3, PETY as PETY_V3, SIATKI as SIATKI_V3  # noqa: E402
PETY = PREMIUM + PETY_V3
MOC_SWIECENIA = 1.0


def plik(pid, koncowka):
    if pid in PETY_V3:
        return os.path.join(GRA_V3, pid + koncowka)
    return os.path.join(WYNIK, pid, pid + koncowka)


def _rig_json(pid):
    with open(plik(pid, "_rig.json"), encoding="utf-8") as f:
        return json.load(f)


def rig_siatek(pid, skala=1.0):
    """<id>_rig.json → rig w formacie RigPetow (jak rig_modelu w dane_petow.py), bez brył, z polem siatki = id."""
    from swiat.postacie.biblioteka.postac import Klip
    from swiat.postacie.biblioteka.roblox_klocki import _katy_pozy, _poz
    d = _rig_json(pid)
    r = lambda v, n=3: round(float(v), n) + 0.0  # noqa: E731  (+0.0: bez −0)
    indeks, kosci = {"Root": 0}, []
    wys = 0.0
    for k in d["kosci"]:
        s = d["siatki"][k["n"]]
        srodek = [k["staw"][i] + s["srodek"][i] for i in range(3)]
        wys = max(wys, srodek[1] + s["rozmiar"][1] / 2)
        indeks[k["n"]] = len(kosci) + 1
        kosci.append([k["n"], indeks[k["rodzic"]]] + [r(v * skala) for v in _poz(k["staw"])] + [r(v * skala) for v in _poz(srodek)]
                     + [r(v * skala) for v in s["rozmiar"]])
    klipy = {}
    for kl in d["klipy"]:
        K = Klip(None, kl["n"], kl["dlugosc"], kl["fps"], kl["petla"])
        for kan in kl["kanaly"]:
            if kan["typ"] not in ("obrot", "przes"):
                raise ValueError("%s, klip %s: kanał %s — Motor6D go nie odtworzy" % (pid, kl["n"], kan["typ"]))
            K.kanaly[(kan["kosc"], kan["typ"])] = {k[0]: [k[1], k[2], k[3], k[4]] for k in kan["klucze"]}
        animowane = [k["n"] for k in d["kosci"] if (k["n"], "obrot") in K.kanaly or (k["n"], "przes") in K.kanaly]
        krok = 2 if kl["dlugosc"] % 2 == 0 else 1
        klatki = []
        for f in range(0, kl["dlugosc"] + 1, krok):
            w = []
            for n in animowane:
                t = K.wartosc(n, "przes", f) if (n, "przes") in K.kanaly else (0.0, 0.0, 0.0)
                o = K.wartosc(n, "obrot", f) if (n, "obrot") in K.kanaly else (0.0, 0.0, 0.0)
                w += [r(v * skala) for v in _poz(t)] + [r(v) for v in _katy_pozy(o)]
            klatki.append(w)
        klipy[kl["n"]] = {"fps": kl["fps"] / krok, "petla": bool(kl["petla"]), "kosci": [indeks[n] for n in animowane], "klatki": klatki}
    return {"id": pid, "nazwa": d["nazwa"], "skala": skala, "siatki": pid, "hrp": kosci[0][2:5], "kosci": kosci, "czesci": [],
            "materialy": [], "klipy": klipy, "wysokosc": r(wys * skala)}


def dane_wstawienia(pid):
    """Środek i wymiary każdej siatki w układzie pliku (przód +Z) — do rozpoznania obrotu i skali importu."""
    if pid in PETY_V3:                                    # rig z klocków ma już skalę peta, więc siatka też ją dostaje
        with open(SIATKI_V3, encoding="utf-8") as f:
            d = json.load(f)[pid]
        with open(os.path.join(TU, "ustawienia.json"), encoding="utf-8") as f:
            sk = next(p.get("skala", 1.0) for p in json.load(f)["pety"] if p["id"] == pid)
        return {"moc": MOC_SWIECENIA if d["swieci"] else 0,
                "czesci": {n + "_Geo": {"kosc": n, "srodek": [v * sk for v in s["srodek"]], "rozmiar": [v * sk for v in s["rozmiar"]],
                                        "neon": s.get("neon", "")} for n, s in d["kosci"].items()}}
    d = _rig_json(pid)
    staw = {k["n"]: k["staw"] for k in d["kosci"]}
    return {"czesci": {s["obiekt"]: {"kosc": n, "srodek": [staw[n][i] + s["srodek"][i] for i in range(3)], "rozmiar": s["rozmiar"]}
                       for n, s in d["siatki"].items()}}


# importer może obrócić i przeskalować całość: obrót Q i skala po środkach siatek (jak koty_ras_v3_roblox.WSTAW), potem układ rigu
WSTAW = r'''
local HS, RS = game:GetService("HttpService"), game:GetService("ReplicatedStorage")
local D = HS:JSONDecode([==[__DANE__]==])
local k = RS:FindFirstChild("__K__")
local imp = k and k:FindFirstChild("import___ID__")
if not imp then return "STOP: brak importu" end
local function V(t) return Vector3.new(t[1], t[2], t[3]) end
local czesci, ile = {}, 0
for _, d in imp:GetDescendants() do
	if d:IsA("MeshPart") and d.Name:sub(1, 13) ~= "_znacznik_att" then -- znaczniki zaczepów z eksportu pomijamy
		local n = D.czesci[d.Name] and d.Name or d.Name:gsub("%.%d+$", "")
		if not D.czesci[n] and D.czesci[n .. "_Geo"] then n = n .. "_Geo" end
		if not D.czesci[n] then return "STOP: nieznana siatka " .. d.Name end
		if czesci[n] then return "STOP: podwójna siatka " .. n end
		czesci[n] = d
		ile += 1
	end
end
for n in D.czesci do if not czesci[n] then return "STOP: brak siatki " .. n end end
local sK, sR = Vector3.zero, Vector3.zero
for n, p in czesci do sK += V(D.czesci[n].srodek) / ile; sR += p.Position / ile end
local a, b = 0, 0
for n, p in czesci do a += (p.Position - sR).Magnitude; b += (V(D.czesci[n].srodek) - sK).Magnitude end
local skala = a / b
local naj, Q = math.huge, nil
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
if naj > 0.03 then return ("STOP: środki nie pasują, błąd %.3f, skala %.4f"):format(naj, skala) end
local stary = k:FindFirstChild("__ID__")
if stary then stary:Destroy() end
local m = Instance.new("Folder")
m.Name = "__ID__"
local rozm, tekstura, trojkaty = 0, nil, 0
local wyglad = nil -- SurfaceAppearance z maską świecenia (tylko pety, które świecą)
local Y180 = CFrame.Angles(0, math.pi, 0) -- plik: przód +Z, rig gry: przód −Z
for n, p in czesci do
	local c = D.czesci[n]
	local q = p:Clone()
	local sa = q:FindFirstChildWhichIsA("SurfaceAppearance")
	local t = if sa and sa.ColorMap ~= "" then sa.ColorMap else q.TextureID
	if t ~= "" and (c.neon or "") == "" then
		tekstura = t
		if sa and (D.moc or 0) > 0 and not wyglad then wyglad = sa:Clone() end
	end
	q:ClearAllChildren()
	local lok = Q:Inverse() * p.CFrame.Rotation
	local wym = p.Size / skala
	local w = lok:VectorToWorldSpace(wym)
	local o = V(c.rozmiar)
	rozm = math.max(rozm, math.abs(math.abs(w.X) - o.X), math.abs(math.abs(w.Y) - o.Y), math.abs(math.abs(w.Z) - o.Z))
	q.Size = wym
	q.CFrame = Y180 * CFrame.new(V(c.srodek)) * lok
	q.Name = c.kosc
	q.Anchored, q.CanCollide, q.CanQuery, q.CanTouch, q.CastShadow, q.Massless = true, false, false, false, false, true
	q.Material, q.Color, q.Transparency, q.DoubleSided = Enum.Material.SmoothPlastic, Color3.new(1, 1, 1), 0, false
	pcall(function() q.CollisionFidelity = Enum.CollisionFidelity.Box end)
	q.Parent = m
end
if not tekstura then m:Destroy() return "STOP: import nie ma tekstury" end
if (D.moc or 0) > 0 then
	-- maska jedzie w kanale metaliczności (importer pomija emissive): pety_v3_gra.z_maska
	local maska = wyglad and wyglad.MetalnessMap or ""
	if maska == "" or maska == "rbxassetid://5" then m:Destroy() return "STOP: import nie ma maski świecenia" end
	wyglad.EmissiveMaskContent = Content.fromUri(maska)
	wyglad.MetalnessMap = ""
	wyglad.EmissiveStrength, wyglad.EmissiveTint = D.moc, Color3.new(1, 1, 1)
	m:SetAttribute("Swieci", maska)
end
for _, q in m:GetChildren() do
	local neon = ""
	for _, c in D.czesci do if c.kosc == q.Name then neon = c.neon or "" end end
	if neon ~= "" then
		q.TextureID, q.Material, q.Color = "", Enum.Material.Neon, Color3.fromHex(neon)
	else
		q.TextureID = tekstura
		if (D.moc or 0) > 0 then wyglad:Clone().Parent = q end
	end
end
m:SetAttribute("Zrodlo", "swiat/pety_proba/pety_siatki.py (D-332, D-341, 24.12.2026)")
m.Parent = k
imp:Destroy()
return ("ok: siatek %d, skala importu %.4f, błąd środków %.4f, błąd wymiarów %.4f, tekstura %s"):format(ile, skala, naj, rozm, tekstura)
'''


def main(argv):
    import roblox_import as RI
    import sakwa_roblox as SA
    from studio_mcp import StudioError, StudioMCP
    for st_ in (sys.stdout, sys.stderr):
        if hasattr(st_, "reconfigure"):
            st_.reconfigure(encoding="utf-8")
    if not argv or argv[0] not in ("wgraj", "wstaw") or any(p not in PETY for p in argv[1:]):
        sys.exit(__doc__)
    co, pety = argv[0], argv[1:] or PETY
    SA.STAN, SA.KONTENER, SA.KRAINY = STAN, KONTENER, {p: p for p in PETY}
    SA.glb = lambda p: plik(p, ".glb")
    with StudioMCP(timeout=300) as s:
        gry = json.loads(s.call("list_roblox_studios", {})["text"])["studios"]
        sid = next((g["id"] for g in gry if str(SA.MIEJSCE) in g.get("name", "")), None)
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
            if body and "request" in body:                 # opis zasobu: pet, nie sakwa
                pid = os.path.splitext(os.path.basename(files[0]["path"]))[0]
                body["request"].update(displayName="BC Pet " + pid,
                                       description="Blocky&Crycket: pet %s, siatki z Blendera (%s)" % (
                                           pid, "swiat/postacie/pety_v3.py" if pid in PETY_V3 else "swiat/jajka_candy/pety_premium.py"))
            arg = {"method": metoda, "endpoint": endpoint, "scopes": list(scopes), "studio_id": sid}
            if body is not None:
                arg["body"] = json.dumps(body)
            if files:
                arg["files"] = files
            r = s.call("open_cloud_invoke", arg, timeout=300)
            kod, d = RI.rozbierz_odpowiedz(r["text"] or "")
            return kod, d, r["text"] or "", bool(r["is_error"])

        if co == "wgraj":
            SA.wgraj(pety, luau, chmura, RI, StudioError)
            return
        luau(SA.kod(SA.NAGLOWEK + SA.KONTENER_KOD.replace("swiat/bizuteria_scenka/sakwa_roblox.py — modele sakiew biżuterii (D-271)",
                                                          "swiat/pety_proba/pety_siatki.py — siatki petów, po jednej na kość"),
                    K=KONTENER, IMP="import_"))
        for p in pety:
            z = SA.stan().get(p) or {}
            if not z.get("asset"):
                sys.exit("%s: brak zasobu — najpierw wgraj" % p)
            r = s.call("insert_asset", {"assetId": str(z["asset"]), "assetName": "import_" + p, "assetType": "Model",
                                        "datamodel_type": "Edit", "parentPath": "game.ReplicatedStorage." + KONTENER, "studio_id": sid}, timeout=300)
            if r["is_error"]:
                sys.exit("insert_asset %s: %s" % (p, (r["text"] or "")[:400]))
            print(" ", p, luau(SA.NAGLOWEK + WSTAW.replace("__ID__", p).replace("__K__", KONTENER).replace(
                "__DANE__", json.dumps(dane_wstawienia(p)))))
            st = SA.stan()
            st[p]["wstawione"] = True
            SA.zapisz_stan(st)


if __name__ == "__main__":
    main(sys.argv[1:])
