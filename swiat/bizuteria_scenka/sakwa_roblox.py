#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sakwa biżuterii (D-271) → Roblox: modele 3 krain (GLB z sakwa.py --gra) jako zasoby Model, kontener
ReplicatedStorage/SakwyBizuterii i moduł ruchu dla gry. Zgoda Pawła na wgranie: 11.12.2026 („tak, wgraj”).

    python -B swiat/bizuteria_scenka/sakwa_roblox.py wgraj   [--tylko Las,Bagno]   # GLB → zasób Model (przez Studio)
    python -B swiat/bizuteria_scenka/sakwa_roblox.py wstaw                         # insert_asset + ułożenie w osiach gry
    python -B swiat/bizuteria_scenka/sakwa_roblox.py ruch                          # src/client/SakwaRuch.luau z JSON

Ochrona przed podwójnym wgraniem jak w swiat/postacie/bronie_klas_roblox.py: stan w sakwa_zasoby.json zapisywany
PRZED wysłaniem i zaraz po numerze operacji. Gra należy do innego konta — zasób dostaje prawo „Use” dla gry.
"""
import argparse
import json
import os
import sys
import time

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(TU, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "tools"))
sys.path.insert(0, os.path.join(REPO, "swiat", "postacie"))
GRA = os.path.join(REPO, "swiat", "postacie", "wynik", "sakwa_gra")
STAN = os.path.join(TU, "sakwa_zasoby.json")
KRAINY = {"Las": "las", "Bagno": "bagno", "Dzungla": "dzungla"}
MIEJSCE = 129485428021967
KONTENER = "SakwyBizuterii"
OPERACJA_MAX, MODERACJA_MAX = 180, 300
NAGLOWEK = ('if game.PlaceId ~= %d then return "STOP: inne miejsce" end\n'
            'if game:GetService("RunService"):IsRunning() then return "STOP: Studio jest w trybie Play — tylko Edit" end\n'
            % MIEJSCE)


def sha256(p):
    import hashlib
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def stan():
    return json.load(open(STAN, encoding="utf-8")) if os.path.isfile(STAN) else {}


def zapisz_stan(s):
    with open(STAN, "w", encoding="utf-8", newline="\n") as f:
        json.dump(s, f, ensure_ascii=False, indent=1)


def glb(k):
    return os.path.join(GRA, "sakwa_%s.glb" % k)


def ruch(k):
    return json.load(open(os.path.join(GRA, "sakwa_ruch_%s.json" % k), encoding="utf-8"))


# ------------------------------------------------------------------------------------------------ Luau: ułożenie
# Importer wstawia każdą siatkę jako MeshPart (środek skrzynki, bez obrotu) i może obrócić całość. Szukamy obrotu Q
# (wielokrotność 90° wokół osi) i skali k, przy których środki części pasują do środków z Blendera (osie gry), potem
# ustawiamy części tak, żeby model leżał w osiach sceny: początek = dno sakwy, przód (+Z) do kamery.
UKLADANIE = r'''
local HS = game:GetService("HttpService")
local RS = game:GetService("ReplicatedStorage")
local k = RS:FindFirstChild("__K__")
local imp = k and k:FindFirstChild("__IMP__")
if not imp then return HS:JSONEncode({ blad = "brak importu" }) end
local OCZ = HS:JSONDecode([==[__OCZ__]==])
local czesci = {}
for _, d in imp:GetDescendants() do
	if d:IsA("MeshPart") then
		local n = d.Name:gsub("%.%d+$", "")
		if not n:match("^Gra") then n = "Gra" .. n end
		czesci[n] = d
	end
end
local brak = {}
for n in OCZ do if not czesci[n] then table.insert(brak, n) end end
if #brak > 0 then
	local jest = {}
	for n in czesci do table.insert(jest, n) end
	return HS:JSONEncode({ blad = "brak części", brak = brak, jest = jest })
end
-- kandydaci obrotu: 24 obroty o 90°
local kandydaci = {}
for _, a in { 0, 90, 180, 270 } do
	for _, b in { 0, 90, 180, 270 } do
		for _, c in { 0, 90, 180, 270 } do
			table.insert(kandydaci, CFrame.Angles(math.rad(a), math.rad(b), math.rad(c)))
		end
	end
end
local cialo = czesci.GraSakwaCialo
local ocz = OCZ.GraSakwaCialo
local kSkala = cialo.Size.Magnitude / Vector3.new(ocz.rozmiar[1], ocz.rozmiar[2], ocz.rozmiar[3]).Magnitude
local najl, najlQ, najlO = math.huge, nil, nil
for _, Q in kandydaci do
	local o = cialo.Position - Q:VectorToWorldSpace(Vector3.new(ocz.srodek[1], ocz.srodek[2], ocz.srodek[3]) * kSkala)
	local blad = 0
	for n, p in czesci do
		local e = OCZ[n].srodek
		local oczek = o + Q:VectorToWorldSpace(Vector3.new(e[1], e[2], e[3]) * kSkala)
		blad += (p.Position - oczek).Magnitude
		local r = OCZ[n].rozmiar
		local rw = Q:VectorToWorldSpace(Vector3.new(r[1], r[2], r[3]) * kSkala)
		local rz = p.CFrame:VectorToWorldSpace(p.Size)
		blad += (Vector3.new(math.abs(rw.X), math.abs(rw.Y), math.abs(rw.Z)) - Vector3.new(math.abs(rz.X), math.abs(rz.Y), math.abs(rz.Z))).Magnitude * 0.5
	end
	if blad < najl then najl, najlQ, najlO = blad, Q, o end
end
-- przełożenie do osi sceny: świat_nowy = (O·Q)⁻¹ · świat_stary
local T = (CFrame.new(najlO) * najlQ):Inverse()
local m = Instance.new("Model")
m.Name = "__NAZWA__"
-- RootPart z kośćmi (Cialo → Szyja → Falbana): skórowane ciało idzie za kośćmi, więc korzeń też przekładamy
for _, d in imp:GetDescendants() do
	if d:IsA("Motor6D") or d:IsA("PackageLink") or d:IsA("AnimationController") or (d:IsA("Folder") and d.Name == "InitialPoses") then
		d:Destroy()
	end
end
local korzen = imp:FindFirstChild("RootPart")
if korzen then
	korzen.Name = "Korzen"
	korzen.CFrame = T * korzen.CFrame
	korzen.Anchored, korzen.CanCollide, korzen.CanQuery, korzen.CanTouch = true, false, false, false
	korzen.Transparency = 1
	korzen:SetAttribute("Spoczynek", korzen.CFrame)
	korzen.Parent = m
end
for n, p in czesci do
	p.Name = n:gsub("^Gra", "")
	p.CFrame = T * p.CFrame
	p.Anchored = true
	p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = false, false, false, true
	p.Massless = true
	p:SetAttribute("Spoczynek", p.CFrame)
	p:SetAttribute("RozmiarSpoczynku", p.Size)
	local sa = p:FindFirstChildWhichIsA("SurfaceAppearance")
	if sa then
		pcall(function()
			if sa.EmissiveMaskContent.Uri == "rbxassetid://5" then sa.EmissiveMaskContent = Content.none end
		end)
	end
	p.Parent = m
end
for _, b in m:GetDescendants() do
	if b:IsA("Bone") then
		b:SetAttribute("Spoczynek", b.CFrame)
	end
end
m.WorldPivot = CFrame.identity
m:SetAttribute("Skala", kSkala)
m:SetAttribute("BladDopasowania", najl)
m:SetAttribute("Wygenerowane", true)
m:SetAttribute("Zrodlo", "swiat/bizuteria_scenka/sakwa_roblox.py (D-271, Paweł 11.12.2026)")
local stary = k:FindFirstChild("__NAZWA__")
if stary then stary:Destroy() end
m.Parent = k
imp:Destroy()
local kosci = {}
for _, b in m:GetDescendants() do
	if b:IsA("Bone") then table.insert(kosci, b:GetFullName():gsub("^.-__NAZWA__%.", "") .. " " .. tostring(b.WorldPosition)) end
end
local tekst = cialo:FindFirstChildWhichIsA("SurfaceAppearance") and "SurfaceAppearance" or (cialo.TextureID ~= "" and "TextureID" or "brak")
local x, y, z = najlQ:ToEulerAnglesXYZ()
return HS:JSONEncode({ ok = true, skala = kSkala, blad = najl, obrot = { math.deg(x), math.deg(y), math.deg(z) },
	kosci = kosci, tekstura = tekst, czesci = #m:GetChildren(), rozmiarCiala = { cialo.Size.X, cialo.Size.Y, cialo.Size.Z } })
'''

KONTENER_KOD = r'''
local RS = game:GetService("ReplicatedStorage")
local k = RS:FindFirstChild("__K__")
if not k then
	k = Instance.new("Folder")
	k.Name = "__K__"
	k:SetAttribute("Wygenerowane", true)
	k:SetAttribute("Zrodlo", "swiat/bizuteria_scenka/sakwa_roblox.py — modele sakiew biżuterii (D-271)")
	k.Parent = RS
end
local stary = k:FindFirstChild("__IMP__")
if stary then stary:Destroy() end
return "ok"
'''


def kod(s, **zm):
    for a, b in zm.items():
        s = s.replace("__%s__" % a, b)
    return NAGLOWEK + s


def main():
    for st_ in (sys.stdout, sys.stderr):
        if hasattr(st_, "reconfigure"):
            st_.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("co", choices=["wgraj", "wstaw", "ruch"])
    ap.add_argument("--tylko", default="")
    ap.add_argument("--studio", default=None)
    a = ap.parse_args()
    krainy = [x for x in (a.tylko.split(",") if a.tylko else KRAINY) if x]
    if a.co == "ruch":
        return generuj_ruch()
    for k in krainy:
        if not os.path.isfile(glb(k)):
            sys.exit("brak %s — najpierw: python swiat/bizuteria_scenka/sakwa.py --kraina %s --gra" % (glb(k), k))
    import roblox_import as RI
    from studio_mcp import StudioError, StudioMCP, first_studio_id
    with StudioMCP(timeout=300) as s:
        sid = a.studio or first_studio_id(s)
        if "Current Studio Mode: Edit" not in s.call("get_studio_state", {"studio_id": sid})["text"]:
            sys.exit("Studio nie jest w trybie Edit — nic nie robię.")

        def luau(k_):
            r = s.call("execute_luau", {"code": k_, "datamodel_type": "Edit", "studio_id": sid}, timeout=240)
            if r["is_error"]:
                raise StudioError(r["text"][:2000])
            w = (r["text"] or "").strip().strip('"')
            if w.startswith("STOP"):
                sys.exit(w)
            return w

        def chmura(metoda, endpoint, body=None, files=None, scopes=("asset:read",)):
            arg = {"method": metoda, "endpoint": endpoint, "scopes": list(scopes), "studio_id": sid}
            if body is not None:
                arg["body"] = json.dumps(body)
            if files:
                arg["files"] = files
            r = s.call("open_cloud_invoke", arg, timeout=300)
            kod_http, dane = RI.rozbierz_odpowiedz(r["text"] or "")
            return kod_http, dane, r["text"] or "", bool(r["is_error"])

        if a.co == "wgraj":
            wgraj(krainy, luau, chmura, RI, StudioError)
        else:
            st = stan()
            for k in krainy:
                z = st.get(k) or {}
                if not z.get("asset"):
                    print("  %s: brak zasobu — najpierw wgraj" % k)
                    continue
                imp = "%s_import" % KRAINY[k]
                luau(kod(KONTENER_KOD, K=KONTENER, IMP=imp))
                r = s.call("insert_asset", {"assetId": str(z["asset"]), "assetName": imp, "assetType": "Model",
                                            "parentPath": "game.ReplicatedStorage.%s" % KONTENER, "studio_id": sid},
                           timeout=300)
                if r["is_error"]:
                    sys.exit("%s: insert_asset: %s" % (k, (r["text"] or "")[:400]))
                ocz = ruch(k)["srodki"]
                w = luau(kod(UKLADANIE, K=KONTENER, IMP=imp, NAZWA=KRAINY[k], OCZ=json.dumps(ocz)))
                print("  %s: %s" % (k, w))


def wgraj(krainy, luau, chmura, RI, StudioError):
    st = stan()
    uzytkownik = luau(NAGLOWEK + 'return tostring(game:GetService("StudioService"):GetUserId())')
    universe = luau(NAGLOWEK + "return tostring(game.GameId)")
    if not uzytkownik.isdigit() or uzytkownik == "0":
        sys.exit("Studio nie podało konta zalogowanej osoby — nic nie wysłano.")
    for k in krainy:
        z = st.get(k) or {}
        plik = glb(k)
        if z.get("asset"):
            print("  %s: zasób %s już jest%s" % (k, z["asset"], "" if z.get("sha256") == sha256(plik)
                                                  else " (UWAGA: GLB zmienił się od wgrania — nowy zasób tylko świadomie)"))
            continue
        if z.get("etap") in ("wysylanie", "nieznane") and not z.get("operacja"):
            sys.exit("%s: poprzednia wysyłka ma nieznany wynik — NIE wgrywam drugi raz, sprawdź Creator Hub." % k)
        if not z.get("operacja"):
            z = {"etap": "wysylanie", "plik": os.path.relpath(plik, REPO).replace(os.sep, "/"), "sha256": sha256(plik),
                 "czas": time.strftime("%Y-%m-%d %H:%M")}
            st[k] = z
            zapisz_stan(st)
            try:
                kod_http, dane, tekst, blad = chmura("POST", "/assets/v1/assets", {"request": {
                    "assetType": "Model", "displayName": "BC Sakwa %s" % k,
                    "description": "Blocky&Crycket: sakwa biżuterii (%s), model z Blendera — swiat/bizuteria_scenka" % k,
                    "creationContext": {"creator": {"userId": uzytkownik}}}},
                    files=[{"name": "fileContent", "path": plik}], scopes=("asset:read", "asset:write"))
                etap, op, opis = RI.ocen_wyslanie(kod_http, dane, tekst, None, blad)
            except StudioError as e:
                etap, op, opis = RI.ocen_wyslanie(0, None, "", e, True)
                tekst = str(e)
            if etap == "nie_wyslano":
                del st[k]
                zapisz_stan(st)
                sys.exit("STUDIO ODRZUCIŁO PLIK (nic nie wysłano): folder %s nie jest zatwierdzony do wgrywania."
                         % os.path.relpath(os.path.dirname(plik), REPO))
            if etap == "odrzucone_zadanie":
                del st[k]
                zapisz_stan(st)
                sys.exit("%s: Open Cloud odrzucił żądanie (%s): %s" % (k, opis, tekst[:300]))
            if etap != "operacja":
                z.update(etap="nieznane", odpowiedz=tekst[:600])
                zapisz_stan(st)
                sys.exit("%s: NIE WIADOMO, czy zasób powstał (%s) — sprawdź Creator Hub." % (k, opis))
            z.update(etap="operacja", operacja=op)
            zapisz_stan(st)
        koniec = time.time() + OPERACJA_MAX
        wo = {"gotowe": False, "asset": ""}
        while time.time() < koniec:
            _k, dane, tekst, _b = chmura("GET", "/assets/v1/operations/%s" % z["operacja"])
            wo = RI.wynik_operacji(dane)
            if wo["gotowe"] or wo["blad"]:
                break
            time.sleep(4)
        if not wo.get("asset"):
            if wo.get("gotowe") and wo.get("blad"):
                z.setdefault("nieudane", []).append({"operacja": z.pop("operacja"), "blad": wo["blad"]})
                z["etap"] = "operacja_blad"
                zapisz_stan(st)
                print("  %s: operacja zakończona błędem %s — ponów: wgraj" % (k, wo["blad"]))
                continue
            sys.exit("%s: operacja %s bez numeru zasobu — uruchom wgraj ponownie później" % (k, z["operacja"]))
        z.update(etap="zasob", asset=wo["asset"], moderacja=wo.get("moderacja") or "")
        zapisz_stan(st)
        print("  %s: zasób Model %s (moderacja: %s)" % (k, wo["asset"], wo.get("moderacja") or "?"))
    for k in krainy:
        z = st.get(k) or {}
        if not z.get("asset"):
            continue
        koniec = time.time() + MODERACJA_MAX
        while RI.klasa_moderacji(z.get("moderacja")) in ("oczekuje", "nieznany") and time.time() < koniec:
            time.sleep(10)
            _k, dane, _t, _b = chmura("GET", "/assets/v1/assets/%s?readMask=moderationResult" % z["asset"])
            z["moderacja"] = RI.moderacja_z_zasobu(dane) or z.get("moderacja")
        zapisz_stan(st)
        print("  %-8s zasób %-16s moderacja: %s" % (k, z["asset"], z.get("moderacja")))
    ids = [int(st[k]["asset"]) for k in krainy if (st.get(k) or {}).get("asset") and not st[k].get("use")]
    if ids:
        _k, dane, tekst, _b = chmura("PATCH", "/asset-permissions-api/v1/assets/permissions", {
            "subjectType": "Universe", "subjectId": str(universe), "action": "Use",
            "requests": [{"assetId": i} for i in ids]}, scopes=("asset-permissions:write",))
        ok = [str(i) for i in (dane or {}).get("successAssetIds") or []]
        print("  prawo Use dla gry: %d z %d%s" % (len(ok), len(ids), "" if len(ok) == len(ids) else " — " + tekst[:300]))
        for k in krainy:
            if (st.get(k) or {}).get("asset") in ok:
                st[k]["use"] = True
        zapisz_stan(st)


# ------------------------------------------------------------------------------------------------ moduł ruchu
def lua_lista(v):
    return "{" + ",".join(lua_lista(x) if isinstance(x, list) else ("%g" % x) for x in v) + "}"


def generuj_ruch():
    d = ruch("Las")  # ruch jest ten sam we wszystkich krainach (inny tylko emblemat i kolory)
    # kości pomijamy: w Roblox skórowane ciało importu nie reaguje na Bone.Transform (próba w Play 11.12) — ciało
    # gra jako bryła (CFrame + Size), szyjkę przy wybuchu zasłania błysk
    sciezki = [n for n in d["klatki"][0].keys() if not n.startswith("Kosc_")]
    w = ["-- WYGENEROWANE przez swiat/bizuteria_scenka/sakwa_roblox.py ruch z sakwa_ruch_Las.json — nie edytuj ręcznie",
         "-- Ruch sakwy biżuterii (D-271): %d klatek po 1/%d s, osie gry (x, z, -y Blendera), jednostki Blendera." % (
             d["koniec"], d["fps"]),
         "-- Obiekt: { pozycja, kwaternion (w, x, y, z), skala w osiach obiektu }. Spoczynek: położenie obiektów przed",
         "-- animacją (w nim leżą części modelu w ReplicatedStorage/SakwyBizuterii). Klatka 9 lądowanie, 47 węzeł puszcza,",
         "-- 53–79 drżenie, wybuch = otwarcie.",
         "return {", "\tfps = %d," % d["fps"], "\tkoniec = %d," % d["koniec"], "\twybuch = %d," % d["wybuch"],
         "\trozwiazanie = %d," % d["rozwiazanie"], "\tspoczynek = {"]
    for n, v in d["spoczynek"].items():
        if n not in sciezki:
            continue
        w.append("\t\t%s = %s," % (n, lua_lista(v)))
    w.append("\t},")
    w.append("\tsciezki = {")
    for n in sciezki:
        w.append("\t\t%s = {" % n)
        for kl in d["klatki"]:
            w.append("\t\t\t%s," % lua_lista(kl[n]))
        w.append("\t\t},")
    w += ["\t},", "}", ""]
    t = "\n".join(w)
    p = os.path.join(REPO, "src", "client", "SakwaRuch.luau")
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(t)
    print("SakwaRuch.luau: %d ścieżek, %d klatek, %d znaków" % (len(sciezki), d["koniec"], len(t)))


if __name__ == "__main__":
    sys.exit(main())
