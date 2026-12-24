# -*- coding: utf-8 -*-
"""Jajka Candy Sky → Roblox przez otwarte Studio (zgoda Pawła 15.12.2026: „tak, wgraj modele jajek i buduj scenke w studio”).

    python -B swiat/jajka_candy/wdroz.py plan                 # co poszłoby do Roblox, bez Studio
    python -B swiat/jajka_candy/wdroz.py wgraj                # 3 modele GLB + 3 maski blasku (raz; stan w studio/zasoby.json)
    python -B swiat/jajka_candy/wdroz.py wstaw [--biom las]   # modele obok starych jajek: Workspace/JajkaCandyPodglad

Ta sama droga co swiat/jajka_biomow/wdroz.py (Open Cloud przez Studio MCP): stan zapisany przed wysyłką, bez powtórnego
wgrywania, moderacja, prawo „Use” dla gry. Pliki muszą leżeć w folderze zatwierdzonym w Studio (Assistant → Settings →
MCP Permissions); inaczej skrypt kończy się kodem 3 i nic nie wysyła.
"""
import argparse
import json
import os
import sys
import time

from PIL import Image

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path.insert(0, REPO)
from swiat.jajka_biomow import wdroz as W  # noqa: E402

MODELE = os.path.join(TU, "modele")
STAN = os.path.join(TU, "studio", "zasoby.json")
KONTENER = "JajkaCandyPodglad"
NAZWY = {"las": "Las", "bagno": "Bagno", "dzungla": "Dzungla", "pustynia": "Pustynia", "gory": "Gory", "premium": "Premium"}
STARE = ["las", "bagno", "dzungla"]       # tryb „wstaw” bez --biom dotyczy tylko jajek, które zastępują stare modele; Pustynia i Góry: --biom pustynia / gory
PLIKI = {}
for _b, _n in NAZWY.items():
    PLIKI[_b + "_model"] = dict(typ="Model", plik="jajko_candy_%s.glb" % _b, manifest="JajkoCandy%sModel" % _n)
    PLIKI[_b + "_blask"] = dict(typ="Image", plik="jajko_candy_%s_blask.png" % _b, manifest="JajkoCandy%sBlask" % _n)


def maski():
    for b in NAZWY:                        # Roblox i tak zmniejsza do 1024 px — zmniejszam sam, ostrzej
        rozmiar = (1024, 1024) if b == "premium" else (1024, 512)     # STARCANDY EGG (D-332) ma kwadratowy atlas
        Image.open(os.path.join(TU, "tekstury", b + "_blask.png")).convert("RGB").resize(rozmiar, Image.LANCZOS).save(
            os.path.join(MODELE, "jajko_candy_%s_blask.png" % b))


def stan():
    return json.load(open(STAN, encoding="utf-8")) if os.path.isfile(STAN) else {}


def zapisz(s):
    os.makedirs(os.path.dirname(STAN), exist_ok=True)
    with open(STAN + ".tmp", "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(s, ensure_ascii=False, indent=2) + "\n")
    os.replace(STAN + ".tmp", STAN)


def wgraj(chmura, luau, st):
    kto = luau('return tostring(game:GetService("StudioService"):GetUserId())')
    if not kto.isdigit() or kto == "0":
        sys.exit("Studio nie podało konta — nic nie wysłano.")
    for k, d in PLIKI.items():
        z = st.get(k) or {}
        plik = os.path.join(MODELE, d["plik"])
        if z.get("asset"):
            print("  %s: już jest (%s)%s" % (k, z["asset"], "" if z["sha256"] == W.sha256(plik) else " — UWAGA: plik zmieniony od wgrania"))
            continue
        if z and not z.get("operacja"):
            sys.exit("%s: poprzednia wysyłka ma nieznany wynik — sprawdź Creator Dashboard, nie wgrywam drugi raz." % k)
        if not z:
            z = st[k] = {"etap": "wysylanie", "plik": d["plik"], "sha256": W.sha256(plik), "czas": time.strftime("%Y-%m-%dT%H:%M:%S")}
            zapisz(st)
            _kod, dane, tekst, blad = chmura("POST", "/assets/v1/assets", {"request": {
                "assetType": d["typ"], "displayName": d["manifest"], "description": "Egg model, Candy Sky style",
                "creationContext": {"creator": {"userId": kto}}}}, files=[{"name": "fileContent", "path": plik}],
                scopes=("asset:read", "asset:write"))
            if blad and W.folder_niezatwierdzony(tekst):
                del st[k]
                zapisz(st)
                print("STUDIO ODRZUCIŁO PLIK (nic nie wysłano): folder niezatwierdzony:", MODELE)
                sys.exit(3)
            op = ((dane or {}).get("path") or "").split("/")[-1] or (dane or {}).get("operationId") or ""
            if not op:
                z.update(etap="nieznane", odpowiedz=tekst[:800])
                zapisz(st)
                sys.exit("%s: brak numeru operacji: %s" % (k, tekst[:400]))
            z.update(etap="operacja", operacja=op)
            zapisz(st)
            W.manifest("upsert", d["manifest"], "category=%s" % ("model" if d["typ"] == "Model" else "texture"), "status=processed",
                       "processed=swiat/jajka_candy/modele/" + d["plik"], "usage=Jajko Candy Sky (%s) — swiat/jajka_candy" % k)
            W.manifest("approve", d["manifest"])
        for _ in range(45):
            _k, dane, tekst, _b = chmura("GET", "/assets/v1/operations/%s" % z["operacja"])
            if (dane or {}).get("done"):
                break
            time.sleep(4)
        wyn = (dane or {}).get("response") or {}
        if not wyn.get("assetId"):
            sys.exit("%s: operacja bez numeru zasobu: %s" % (k, tekst[:400]))
        z.update(etap="zasob", asset=str(wyn["assetId"]), moderacja=(wyn.get("moderationResult") or {}).get("moderationState") or "?")
        zapisz(st)
        print("  %s: zasób %s (%s)" % (k, z["asset"], z["moderacja"]))
    for k, z in st.items():
        for _ in range(20):
            if "approved" in z["moderacja"].lower() or "reject" in z["moderacja"].lower():
                break
            time.sleep(15)
            _k, dane, _t, _b = chmura("GET", "/assets/v1/assets/%s" % z["asset"])
            z["moderacja"] = ((dane or {}).get("moderationResult") or {}).get("moderationState") or z["moderacja"]
        zapisz(st)
    _k, dane, tekst, _b = chmura("PATCH", "/asset-permissions-api/v1/assets/permissions", {
        "subjectType": "Universe", "subjectId": str(W.UNIVERSE), "action": "Use",
        "requests": [{"assetId": int(z["asset"])} for z in st.values()]}, scopes=("asset-permissions:write",))
    ok = [str(i) for i in (dane or {}).get("successAssetIds") or []]
    for k, z in st.items():
        z["use"] = z["asset"] in ok or z.get("use", False)
        W.manifest("upsert", PLIKI[k]["manifest"], "status=in_roblox", "moderation=%s" % z["moderacja"],
                   "roblox_target=Workspace/%s" % KONTENER, "notes=zasób %s (Open Cloud przez Studio MCP)" % z["asset"])
    zapisz(st)
    print("  prawo Use: %d z %d %s" % (len(ok), len(st), "" if len(ok) == len(st) else tekst[:300]))


def wstaw(s, sid, luau, st, biomy):
    print(" ", luau('''
local k = workspace:FindFirstChild("%s")
if k and k:GetAttribute("Wygenerowane") ~= true then return "STOP: cudzy obiekt o nazwie kontenera" end
game:GetService("ChangeHistoryService"):SetWaypoint("Jajka Candy: przed")
if not k then k = Instance.new("Folder") k.Name = "%s" k:SetAttribute("Wygenerowane", true) k.Parent = workspace end
return "kontener OK"''' % (KONTENER, KONTENER)))
    for b in biomy:
        with open(os.path.join(TU, "studio", {"pustynia": "ustaw_pustynia.luau", "gory": "ustaw_gory.luau", "premium": "ustaw_premium.luau"}.get(b, "ustaw.luau")), encoding="utf-8") as f:
            szablon = f.read()
        imp = "Import_" + b
        luau('local i = workspace.%s:FindFirstChild("%s") if i then i:Destroy() end return "OK"' % (KONTENER, imp))
        r = s.call("insert_asset", {"assetId": st[b + "_model"]["asset"], "assetType": "Model", "assetName": imp,
                                    "parentPath": "game.Workspace." + KONTENER, "studio_id": sid}, timeout=180)
        if r["is_error"]:
            sys.exit("insert_asset %s: %s" % (b, r["text"][:500]))
        print("  %s: %s" % (b, luau(szablon.replace("__BIOM__", b).replace("__BLASK__", "rbxassetid://" + st[b + "_blask"]["asset"]))))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("co", nargs="?", default="plan", choices=["plan", "wgraj", "wstaw"])
    ap.add_argument("--biom", action="append", choices=list(NAZWY))
    ap.add_argument("--studio")
    a = ap.parse_args()
    maski()
    st = stan()
    for k, d in PLIKI.items():
        p = os.path.join(MODELE, d["plik"])
        print("  %-14s %-32s %5d KB  %s" % (k, d["plik"], os.path.getsize(p) // 1024, (st.get(k) or {}).get("asset", "nowy")))
    if a.co == "plan":
        return
    for p in (os.path.join(REPO, "tools"), os.path.join(REPO, "swiat", "test_walki_roblox")):
        sys.path.insert(0, p)
    from cel_studio import wybierz_studio
    from studio_mcp import StudioMCP
    with StudioMCP(timeout=300) as s:
        s.studios(wait=15)
        sid = wybierz_studio(s, a.studio)
        if "Current Studio Mode: Edit" not in s.call("get_studio_state", {"studio_id": sid})["text"]:
            sys.exit("Studio nie jest w trybie Edit.")

        def luau(k):
            r = s.call("execute_luau", {"code": W.NAGLOWEK + k, "datamodel_type": "Edit", "studio_id": sid}, timeout=240)
            w = (r["text"] or "").strip().strip('"')
            if r["is_error"] or w.startswith("STOP"):
                sys.exit("Studio: " + w[:1500])
            return w

        def chmura(metoda, endpoint, body=None, files=None, scopes=("asset:read",)):
            arg = {"method": metoda, "endpoint": endpoint, "scopes": list(scopes), "studio_id": sid}
            if body is not None:
                arg["body"] = json.dumps(body)
            if files:
                arg["files"] = files
            r = s.call("open_cloud_invoke", arg, timeout=300)
            kod, dane = W.rozbierz(r["text"] or "")
            return kod, dane, r["text"] or "", bool(r["is_error"])
        if a.co == "wgraj":
            wgraj(chmura, luau, st)
        else:
            wstaw(s, sid, luau, st, a.biom or STARE)


if __name__ == "__main__":
    main()
