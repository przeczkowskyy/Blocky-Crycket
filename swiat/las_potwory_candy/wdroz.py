#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Wdrożenie nowych potworów Lasu (D-294) do gry: gładkie siatki na rigu walki zamiast brył.

    python -B swiat/las_potwory_candy/wdroz.py plan lesny_slime            # bez Studio: pliki, stan, plan
    python -B swiat/las_potwory_candy/wdroz.py kawalki lesny_slime         # eksport.py + GLB siatek na kość (Blender)
    python -B swiat/las_potwory_candy/wdroz.py wgraj lesny_slime --studio <id>   # GLB → zasób Model (Open Cloud)
    python -B swiat/las_potwory_candy/wdroz.py wstaw lesny_slime --studio <id>   # biblioteka ReplicatedStorage/SiatkiPotworow
    python -B swiat/las_potwory_candy/wdroz.py szablon lesny_slime --studio <id> # szablon walki od nowa (test_walki2)
    python -B swiat/las_potwory_candy/wdroz.py cofnij lesny_slime --studio <id>  # usuń z biblioteki i odbuduj szablon z brył

Jak to działa: walka i pasy grają klipy na szablonach `Workspace/TestWalki2/Aktorzy/<klucz>` (część na kość, Motor6D,
moduł Klipy). Kości, zaczepy i klipy nowego modelu są te same co obecnego (eksport.py to sprawdza), więc wystarczy
podmienić bryły: `budowa/szablon.luau` bierze siatki z `ReplicatedStorage/SiatkiPotworow/<klucz>`, gdy tam są
(atrybuty Kosc, Rel = położenie w układzie rigu, Skora/SkoraY dla galarety), a bez biblioteki buduje bryły jak dotąd.
Galareta Slime'a (siatka na dwóch kościach) idzie jako Part + SpecialMesh(FileMesh), bo moduł Klipy rozciąga ją
przez SpecialMesh.Scale i Offset; reszta to MeshPart z importu.

Położenie siatek nie zakłada osi importera: dwa dopasowania (24 obroty osiowe + skala + przesunięcie) — Blender → rig
(głowy kości / stawy z dane/<klucz>.json) i Blender → import (środki skrzynek siatek / MeshPart.Position).
Zasoby: konto osoby zalogowanej w Studio, prawo Use dla gry; stan w zasoby.json zapisywany PRZED wysłaniem.
Zasady wspólnego miejsca: PlaceId, tylko Edit, własny kontener z atrybutem Wygenerowane, punkty historii, bez publikacji.
"""
import argparse
import hashlib
import itertools
import json
import os
import subprocess
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
for _s in (REPO, os.path.join(REPO, "tools"), os.path.join(REPO, "swiat", "postacie")):
    if _s not in sys.path:
        sys.path.insert(0, _s)

MIEJSCE = 129485428021967
KONTENER = "SiatkiPotworow"
STAN = os.path.join(TU, "zasoby.json")
WYNIK = os.path.join(REPO, "swiat", "postacie", "wynik")
KLUCZ = {"lesny_slime": "lesny_slime", "muchomornik": "muchomornik", "cierniowy_wilk": "cierniowy_wilk",
         "lesny_troll": "lesny_troll", "straznik_gaju": "straznik_lasu"}
OPERACJA_MAX, MODERACJA_MAX = 180, 300
NAGLOWEK = ('if game.PlaceId ~= %d then return "STOP: inne miejsce (PlaceId " .. tostring(game.PlaceId) .. ")" end\n'
            'if game:GetService("RunService"):IsRunning() then return "STOP: Studio jest w trybie Play — tylko Edit" end\n'
            'local RS = game:GetService("ReplicatedStorage")\n'
            'local HS = game:GetService("HttpService")\n'
            'local K = RS:FindFirstChild("%s")\n'
            'if K and K:GetAttribute("Wygenerowane") ~= true then return "STOP: ReplicatedStorage/%s bez atrybutu '
            'Wygenerowane — nie ruszam" end\n' % (MIEJSCE, KONTENER, KONTENER))


def pliki(n):
    w = os.path.join(WYNIK, "candy_" + n)
    return {"folder": w, "blend": os.path.join(w, n + "_candy.blend"), "glb": os.path.join(w, n + "_candy_kawalki.glb"),
            "json": os.path.join(w, n + "_candy_kawalki.json"), "dane": os.path.join(REPO, "swiat", "test_walki2", "dane",
                                                                                    KLUCZ[n] + ".json")}


def sha256(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def stan():
    if os.path.isfile(STAN):
        with open(STAN, encoding="utf-8") as f:
            return json.load(f)
    return {}


def zapisz_stan(s):
    s = dict(s)
    s["opis"] = ("Zasoby Model z siatkami nowych potworów Lasu (D-294; GLB z swiat/postacie/wynik/candy_<id>/) wgrane "
                 "przez Studio. Pisze swiat/las_potwory_candy/wdroz.py — nie edytować ręcznie.")
    s["zgoda"] = "Karol 2026-11-14: modele i materiały do gry B&C bez pytania, póki gra jest w testach"
    with open(STAN + ".tmp", "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(s, ensure_ascii=False, indent=2) + "\n")
    os.replace(STAN + ".tmp", STAN)


# --------------------------------------------------------------------------- dopasowanie osi (bez założeń o importerze)
def _rotacje():
    for perm in itertools.permutations(range(3)):
        for zn in itertools.product((1, -1), repeat=3):
            M = [[0] * 3 for _ in range(3)]
            for i in range(3):
                M[i][perm[i]] = zn[i]
            det = (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1]) - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
                   + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]))
            if det == 1:
                yield M


def _mv(M, v):
    return [sum(M[i][j] * v[j] for j in range(3)) for i in range(3)]


def dopasuj(A, B):
    """B ≈ s·R·A + t, dowolny obrót właściwy (Kabsch–Umeyama; Studio wstawia model obrócony o dowolny kąt).
    Zwraca (R, s, t, rms)."""
    import numpy as np
    a, b = np.array(A, float), np.array(B, float)
    ca, cb = a.mean(0), b.mean(0)
    a0, b0 = a - ca, b - cb
    U, S, Vt = np.linalg.svd(b0.T @ a0)
    D = np.diag([1.0, 1.0, np.sign(np.linalg.det(U @ Vt)) or 1.0])
    R = U @ D @ Vt
    mian = (a0 ** 2).sum()
    s = float((S * np.diag(D)).sum() / mian) if mian else 1.0
    t = cb - s * R @ ca
    rms = float(np.sqrt(((s * (R @ a0.T).T - b0) ** 2).sum() / len(a)))
    return R.tolist(), s, t.tolist(), rms


def _mm(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def _t(A):
    return [[A[j][i] for j in range(3)] for i in range(3)]


# --------------------------------------------------------------------------- kroki
def kawalki(n):
    from swiat.biblioteka.podglad import blender_exe, zajmij_blender, zwolnij_blender
    p = pliki(n)
    r = subprocess.run([sys.executable, "-B", os.path.join(TU, "eksport.py"), n], cwd=REPO)
    if r.returncode:
        sys.exit("eksport.py %s: kod %d" % (n, r.returncode))
    with open(os.path.join(p["folder"], "porownanie.json"), encoding="utf-8") as f:
        por = json.load(f)
    if not (por["kosci_zgodne"] and por["zaczepy_zgodne"] and por["klipy_zgodne"]):
        sys.exit("%s: kości/zaczepy/klipy inne niż w obecnym modelu — szablon walki by się rozjechał: %s" % (n, por))
    blok = zajmij_blender()
    try:
        r = subprocess.run([blender_exe(), "-b", p["blend"], "--factory-startup", "--python-exit-code", "1", "--python",
                            os.path.join(TU, "kawalki_blender.py"), "--", p["glb"], p["json"]],
                           capture_output=True, timeout=600)
    finally:
        zwolnij_blender(blok)
    tekst = (r.stdout + r.stderr).decode("utf-8", "replace")
    print("\n".join(l for l in tekst.splitlines() if l.startswith("KAWALKI")))
    if r.returncode:
        sys.exit(tekst[-2000:])


def plan_polozen(n, pomiar):
    """Położenie każdej siatki w układzie rigu z dwóch dopasowań; pomiar = {nazwa: {pos, rot(9), size}} z importu."""
    p = pliki(n)
    with open(p["json"], encoding="utf-8") as f:
        kj = json.load(f)
    with open(p["dane"], encoding="utf-8") as f:
        dane = json.load(f)
    wspolne = [k for k in dane["kosci"] if k[0] in kj["kosci"]]
    R1, s1, t1, e1 = dopasuj([kj["kosci"][k[0]] for k in wspolne], [k[2:5] for k in wspolne])
    kaw = [k for k in kj["kawalki"] if k["n"] in pomiar]
    brak = sorted({k["n"] for k in kj["kawalki"]} - set(pomiar))

    rowne = kaw
    R2, s2, t2, e2 = dopasuj([k["srodek"] for k in rowne], [pomiar[k["n"]]["pos"] for k in rowne])
    Rx = _mm(R1, _t(R2))                                      # obrót z układu importu do układu rigu
    nr_kosci = {k[0]: i + 1 for i, k in enumerate(dane["kosci"])}
    skory = {s["kosc"]: nr + 1 for nr, s in enumerate(dane.get("skora") or [])}
    wyn = []
    for k in kaw:
        m = pomiar[k["n"]]
        x = _mv(_t(R2), [(m["pos"][i] - t2[i]) / s2 for i in range(3)])     # import -> Blender
        c = [s1 * v + t1[i] for i, v in enumerate(_mv(R1, x))]              # Blender -> rig
        rot = _mm(Rx, [m["rot"][0:3], m["rot"][3:6], m["rot"][6:9]])
        w = {"n": k["n"], "kosc": k["kosc"], "rel": [round(v, 4) for v in c] + [round(v, 6) for r in rot for v in r],
             "skala": s1 / s2}
        if k["skora"]:
            w["skora"] = skory.get(nr_kosci[k["kosc"]], 0)
            w["skoraY"] = round(c[1], 4)
        wyn.append(w)
    blad_wym = 0.0
    for k in rowne:
        m = pomiar[k["n"]]
        M = _mm(_t(R2), [m["rot"][0:3], m["rot"][3:6], m["rot"][6:9]])     # osie części w układzie Blendera
        oczek = k["wymiar"]
        swiat = [sum(abs(M[i][j]) * m["size"][j] for j in range(3)) for i in range(3)]
        bl = max(abs(oczek[i] - swiat[i]) for i in range(3))
        if bl > 0.02:
            print("    wymiar %s: Blender %s, import %s" % (k["n"], [round(v, 3) for v in oczek], [round(v, 3) for v in swiat]))
        blad_wym = max(blad_wym, bl)
    return wyn, {"blender_rig_rms": round(e1, 4), "blender_import_rms": round(e2, 4), "skala_rig": round(s1, 4),
                 "skala_import": round(s2, 4), "blad_wymiarow": round(blad_wym, 4), "brak_w_imporcie": brak}


def main():
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("co", choices=["plan", "kawalki", "wgraj", "wstaw", "szablon", "cofnij"])
    ap.add_argument("modul", choices=sorted(KLUCZ))
    ap.add_argument("--studio", default=None)
    a = ap.parse_args()
    n, p, st = a.modul, pliki(a.modul), stan()
    if a.co == "kawalki":
        return kawalki(n)
    z = st.get(n) or {}
    print("%s (aktor %s): GLB %s, zasób %s%s" % (n, KLUCZ[n], "jest" if os.path.isfile(p["glb"]) else "BRAK",
                                                 z.get("asset") or z.get("etap") or "brak",
                                                 " (GLB zmienił się od wgrania)" if z.get("sha256") and os.path.isfile(
                                                     p["glb"]) and z["sha256"] != sha256(p["glb"]) else ""))
    if a.co == "plan":
        return
    if a.co in ("szablon", "cofnij"):
        if a.co == "cofnij":
            _studio(a, lambda luau, s, sid: print(luau(
                'local m = K and K:FindFirstChild("%s")\nif m then m:Destroy() end\nreturn "usunięte"' % KLUCZ[n])))
        r = subprocess.run([sys.executable, "-B", os.path.join(REPO, "swiat", "test_walki2", "zbuduj.py"),
                            "--tylko-aktorzy", KLUCZ[n]] + (["--studio", a.studio] if a.studio else []), cwd=REPO)
        sys.exit(r.returncode)
    import roblox_import as RI

    def wgraj(luau, s, sid):
        if z.get("asset"):
            print("  zasób %s już jest — nie wgrywam ponownie (nowy tylko po usunięciu wpisu ze stanu)" % z["asset"])
        else:
            if z.get("etap") in ("wysylanie", "nieznane") and not z.get("operacja"):
                sys.exit("poprzednia wysyłka ma nieznany wynik — NIE wgrywam drugi raz; sprawdź Creator Hub (BC %s)" % n)
            uz = luau('return tostring(game:GetService("StudioService"):GetUserId())')
            if not uz.isdigit() or uz == "0":
                sys.exit("Studio nie podało konta — nic nie wysłano")
            if not z.get("operacja"):
                z.clear()
                z.update(etap="wysylanie", plik=os.path.relpath(p["glb"], REPO).replace(os.sep, "/"),
                         sha256=sha256(p["glb"]), czas=time.strftime("%Y-%m-%d %H:%M"))
                st[n] = z
                zapisz_stan(st)
                kod, dane, tekst, blad = chmura(s, sid, "POST", "/assets/v1/assets", {"request": {
                    "assetType": "Model", "displayName": ("BC potwor " + n)[:50],
                    "description": "Blocky&Crycket: potwór Lasu %s w nowym stylu (D-294), siatki na kość" % n,
                    "creationContext": {"creator": {"userId": uz}}}},
                    files=[{"name": "fileContent", "path": p["glb"]}], scopes=("asset:read", "asset:write"))
                etap, op, opis = RI.ocen_wyslanie(kod, dane, tekst, None, blad)
                if etap in ("nie_wyslano", "odrzucone_zadanie"):
                    del st[n]
                    zapisz_stan(st)
                    sys.exit("nie wysłano (%s): %s" % (opis, tekst[:300]))
                if etap != "operacja":
                    z.update(etap="nieznane", odpowiedz=tekst[:600])
                    zapisz_stan(st)
                    sys.exit("NIE WIADOMO, czy zasób powstał (%s) — sprawdź Creator Hub" % opis)
                z.update(etap="operacja", operacja=op)
                zapisz_stan(st)
            koniec, wo = time.time() + OPERACJA_MAX, {}
            while time.time() < koniec:
                _k, dane, _t, _b = chmura(s, sid, "GET", "/assets/v1/operations/%s" % z["operacja"])
                wo = RI.wynik_operacji(dane)
                if wo["gotowe"] or wo["blad"]:
                    break
                time.sleep(4)
            if not wo.get("asset"):
                sys.exit("operacja %s bez numeru zasobu (%s) — uruchom wgraj później" % (z["operacja"], wo.get("blad")))
            z.update(etap="zasob", asset=wo["asset"], moderacja=wo.get("moderacja") or "")
            zapisz_stan(st)
        koniec = time.time() + MODERACJA_MAX
        while RI.klasa_moderacji(z.get("moderacja")) in ("oczekuje", "nieznany") and time.time() < koniec:
            time.sleep(10)
            _k, dane, _t, _b = chmura(s, sid, "GET", "/assets/v1/assets/%s?readMask=moderationResult" % z["asset"])
            z["moderacja"] = RI.moderacja_z_zasobu(dane) or z.get("moderacja")
        if not z.get("use"):
            gra = luau("return tostring(game.GameId)")
            _k, dane, tekst, _b = chmura(s, sid, "PATCH", "/asset-permissions-api/v1/assets/permissions", {
                "subjectType": "Universe", "subjectId": gra, "action": "Use",
                "requests": [{"assetId": int(z["asset"])}]}, scopes=("asset-permissions:write",))
            z["use"] = str(z["asset"]) in [str(i) for i in (dane or {}).get("successAssetIds") or []]
        zapisz_stan(st)
        print("  zasób %s, moderacja %s, prawo Use dla gry: %s" % (z["asset"], z.get("moderacja"), z.get("use")))

    def wstaw(luau, s, sid):
        if not z.get("asset"):
            sys.exit("brak zasobu — najpierw: wgraj")
        imp, klucz = "_import_" + KLUCZ[n], KLUCZ[n]
        print(luau(KOD_KONTENER.replace("__IMP__", imp)))
        r = s.call("insert_asset", {"assetId": str(z["asset"]), "assetName": imp, "assetType": "Model",
                                    "parentPath": "game.ReplicatedStorage.%s" % KONTENER, "studio_id": sid}, timeout=300)
        if r["is_error"]:
            sys.exit("insert_asset: %s" % (r["text"] or "")[:400])
        pomiar = json.loads(luau(KOD_POMIAR.replace("__IMP__", imp)))
        plan, jak = plan_polozen(n, pomiar)
        print("  dopasowanie:", json.dumps(jak, ensure_ascii=False))
        if jak["blender_rig_rms"] > 0.02 or jak["blender_import_rms"] > 0.02 or jak["blad_wymiarow"] > 0.02 \
                or jak["brak_w_imporcie"]:
            luau('local i = K:FindFirstChild("%s")\nif i then i:Destroy() end\nreturn "ok"' % imp)
            sys.exit("dopasowanie niepewne — nic nie zostało w bibliotece")
        print("  " + luau(KOD_BUDUJ.replace("__IMP__", imp).replace("__KLUCZ__", klucz)
                          .replace("__PLAN__", json.dumps(plan)).replace("__ZASOB__", str(z["asset"]))))

    _studio(a, wgraj if a.co == "wgraj" else wstaw)


def chmura(s, sid, metoda, endpoint, body=None, files=None, scopes=("asset:read",)):
    import roblox_import as RI
    arg = {"method": metoda, "endpoint": endpoint, "scopes": list(scopes), "studio_id": sid}
    if body is not None:
        arg["body"] = json.dumps(body)
    if files:
        arg["files"] = files
    r = s.call("open_cloud_invoke", arg, timeout=300)
    kod, dane = RI.rozbierz_odpowiedz(r["text"] or "")
    return kod, dane, r["text"] or "", bool(r["is_error"])


def _studio(a, fn):
    from studio_mcp import StudioError, StudioMCP, first_studio_id
    with StudioMCP(timeout=300) as s:
        sid = a.studio or first_studio_id(s)
        if "Current Studio Mode: Edit" not in s.call("get_studio_state", {"studio_id": sid})["text"]:
            sys.exit("Studio nie jest w trybie Edit")

        def luau(k):
            r = s.call("execute_luau", {"code": NAGLOWEK + k, "datamodel_type": "Edit", "studio_id": sid}, timeout=240)
            if r["is_error"]:
                raise StudioError(r["text"][:2000])
            w = (r["text"] or "").strip().strip('"')
            if w.startswith("STOP"):
                sys.exit(w)
            return w
        fn(luau, s, sid)


KOD_KONTENER = r'''
game:GetService("ChangeHistoryService"):SetWaypoint("SiatkiPotworow: przed")
if not K then
	K = Instance.new("Folder")
	K.Name = "SiatkiPotworow"
	K:SetAttribute("Wygenerowane", true)
	K:SetAttribute("Zrodlo", "swiat/las_potwory_candy/wdroz.py")
	K.Parent = RS
end
local stary = K:FindFirstChild("__IMP__")
if stary then stary:Destroy() end
return "kontener gotowy"
'''

KOD_POMIAR = r'''
local imp = K:FindFirstChild("__IMP__")
if not imp then return "STOP: import nie dotarł" end
local w = {}
for _, d in imp:GetDescendants() do
	if d:IsA("MeshPart") then
		local cf = d.CFrame
		local r = { cf:GetComponents() }
		w[d.Name] = { pos = { cf.X, cf.Y, cf.Z }, rot = { r[4], r[5], r[6], r[7], r[8], r[9], r[10], r[11], r[12] },
			size = { d.Size.X, d.Size.Y, d.Size.Z } }
	end
end
return HS:JSONEncode(w)
'''

KOD_BUDUJ = r'''
local imp = K:FindFirstChild("__IMP__")
local plan = HS:JSONDecode([==[__PLAN__]==])
local stary = K:FindFirstChild("__KLUCZ__")
if stary then stary:Destroy() end
local m = Instance.new("Model")
m.Name = "__KLUCZ__"
m:SetAttribute("Wygenerowane", true)
m:SetAttribute("ZasobModelu", "__ZASOB__")
m:SetAttribute("Zbudowano", os.date("!%Y-%m-%d %H:%M"))
local czesci = {}
for _, d in imp:GetDescendants() do
	if d:IsA("MeshPart") then czesci[d.Name] = d end
end
local n, skory, tekstury = 0, 0, 0
for _, w in plan do
	local mp = czesci[w.n]
	local r = w.rel
	local rel = CFrame.new(r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8], r[9], r[10], r[11], r[12])
	local size = mp.Size * w.skala
	local p
	if w.skora then
		p = Instance.new("Part")
		p.Size = size
		local sm = Instance.new("SpecialMesh")
		sm.MeshType = Enum.MeshType.FileMesh
		sm.MeshId = mp.MeshId
		local sa = mp:FindFirstChildWhichIsA("SurfaceAppearance")
		local ok, mapa = pcall(function() return sa and sa.ColorMap end)
		sm.TextureId = if mp.TextureID ~= "" then mp.TextureID elseif ok and mapa then mapa else ""
		sm.Scale = size / mp.MeshSize
		sm.Parent = p
		p:SetAttribute("Skora", w.skora)
		p:SetAttribute("SkoraY", w.skoraY)
		skory += 1
	else
		p = mp:Clone()
		p.Size = size
		-- sama mapa koloru jako TextureID: bez PBR (szorstkość, metal) — lżej na telefonie, bez paczki tekstur w Play
		local sa2 = p:FindFirstChildWhichIsA("SurfaceAppearance")
		if sa2 then
			local ok2, mapa2 = pcall(function() return sa2.ColorMap end)
			if p.TextureID == "" and ok2 and mapa2 and mapa2 ~= "" then
				p.TextureID = mapa2
			end
			sa2:Destroy()
		end
	end
	if (p:IsA("MeshPart") and p.TextureID ~= "") or
		(p:FindFirstChildOfClass("SpecialMesh") and p:FindFirstChildOfClass("SpecialMesh").TextureId ~= "") then
		tekstury += 1
	end
	p.Name = w.n
	p.Anchored = true
	p.CanCollide = false
	p.CanTouch = false
	p.CanQuery = false
	p.Massless = true
	p.CastShadow = true
	p.CFrame = rel
	p:SetAttribute("Kosc", w.kosc)
	p:SetAttribute("Rel", rel)
	p.Parent = m
	n += 1
end
m.Parent = K
imp:Destroy()
game:GetService("ChangeHistoryService"):SetWaypoint("SiatkiPotworow: po")
return string.format("biblioteka __KLUCZ__: %d siatek (w tym %d skóry), z teksturą %d", n, skory, tekstury)
'''

if __name__ == "__main__":
    main()
