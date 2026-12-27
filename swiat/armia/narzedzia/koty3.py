# -*- coding: utf-8 -*-
"""Siedem kotów z trzeciej partii (modele/koty3.js) → pliki do Robloxa, bez ruszania starych modeli. Uruchomić: python -B koty3.py [siatki] [ikony]

siatki: wynik/armia/armia_koty4.glb  (k_<id>_<część> do pokazu, a_<id>_<część> do walki)
ikony : wynik/armia/ikony8.png (kot_<id>, arkusz 8)
Po każdym kroku powstaje gra/klient/DaneKotow3.luau (krok pominięty zostawia swoją część pliku). Kolory TYLKO z palety gry (paleta.json);
obcy kolor zamieniamy na najbliższy z tej samej klasy i wypisujemy, na jaki.
"""
import base64, hashlib, io, json, os, sys, time
import numpy as np
from PIL import Image, ImageFilter
from eksport import Glb, KOM, SZER, WYNIK, KLIENT, luau, rgb, Przegladarka

Q = {"koty": .8, "armia": .4}
LIMIT = {"koty": 14000, "armia": 4000}
IKONA = {"ry": -.42, "pelnia": .84, "klip": "wiwat", "t": .4}
KLATKI = {"nurse": {"klip": "trzyma"}, "splash": {"klip": "trzyma"}, "queen": {"klip": "trzyma"}, "alien": {"klip": "trzyma"}}   # id → inna klatka albo obrót ikony
P = {k: i for i, k in enumerate(json.load(open(os.path.join(WYNIK, "paleta.json"), encoding="utf-8")))}
PLIK = os.path.join(KLIENT, "DaneKotow3.luau")
GLOWA = "--!nocheck\n-- Wygenerowane: narzedzia/koty3.py. Nie edytować ręcznie. Układ jak w DaneModeli i DaneIkon (ikony = arkusz 8).\nreturn {\n"
zamiany = {}
# jednoklatkowy klip do ikon: wiwat z prawą łapą taką jak w grze u kota z rzeczą (Szkielet.luau, RZECZ)
TRZYMA = """()=>{const {THREE,T,KLIPY}=PK,M4=THREE.Matrix4,V=THREE.Vector3,b=[],P=[],R=[],s=new M4().makeScale(-1,1,-1),q=m=>new THREE.Quaternion().setFromRotationMatrix(s.clone().multiply(m).multiply(s));
const z=new V(.46,.86,-.22).normalize().negate(),x=new V(-.62,.34,-.7).cross(z).normalize(),g=new M4().makeBasis(x,z.clone().cross(x),z),r=new M4().makeRotationZ(.9),N={RightUpperArm:q(r),RightLowerArm:q(r.clone().invert().multiply(g)),RightHand:new THREE.Quaternion()};
T.sample(KLIPY.wiwat,.4,(n,a,c,d,w)=>{const u=N[n]||w;b.push(n);P.push(a,n==='RightUpperArm'?.2:c,d);R.push(u.x,u.y,u.z,u.w)});KLIPY.trzyma={bones:b,nb:b.length,nf:1,loop:false,len:0,P:new Float32Array(P),R:new Float32Array(R)}}"""


def numer(k):
    """numer koloru w palecie; obcy → najbliższy z tej samej klasy (matt i fur liczymy razem)"""
    if k in P: return P[k]
    kl = {"matt": ("matt", "fur"), "fur": ("fur", "matt")}.get(k[6:], (k[6:],)); c = rgb(k[:6])
    naj = min((q for q in P if q[6:] in kl), key=lambda q: float(((rgb(q[:6]) - c) * np.array([.55, .75, .4])) @ (rgb(q[:6]) - c)))
    zamiany["#" + k] = "#" + naj; return P[naj]


def siatki():
    t0 = time.time(); surowe = {}
    with Przegladarka(400, 300) as s:
        ids = s.evaluate("listy()")["koty3"]
        for zb in ("koty", "armia"):
            for id in ids: surowe[(zb, id)] = s.evaluate("([i,q])=>eksportKota(i,q)", [id, Q[zb]])
    glb, juz, DANE, tr = Glb(), {}, {"koty": {}, "armia": {}}, {}
    for (zb, id), o in surowe.items():
        W = {}
        for cz, c in o["cz"].items():
            p, nn, I, F = np.array(c["P"], "f8").reshape(-1, 3), np.array(c["N"], "f8").reshape(-1, 3), np.array(c["I"], "u4"), np.array(c["F"], "f8"); uv = np.zeros((len(p), 2))
            assert np.isfinite(p).all() and np.isfinite(nn).all() and len(I) and I.max() < len(p) and "szklo" not in cz, (zb, id, cz)
            for a, b, k in c["K"]: i = numer(k); uv[a:b, 0] = ((i % SZER) + .5) / SZER; uv[a:b, 1] = ((i // SZER) * KOM + 1.5 + (1 - np.clip(F[a:b], .4, 1)) / .6 * (KOM - 3)) / (SZER * KOM)
            klucz = hashlib.md5(np.round(p, 3).tobytes() + np.round(uv, 4).tobytes() + I.tobytes()).hexdigest()
            if klucz not in juz: n = juz[klucz] = "%s_%s_%s" % ({"koty": "k", "armia": "a"}[zb], id, cz); glb.dodaj(n, p, nn, uv, I)
            W[cz] = [juz[klucz], *c["o"], *c["r"]]; tr[(zb, id)] = tr.get((zb, id), 0) + len(I) // 3
        d = {"cz": W}
        if o.get("kosci"):
            q = {n: v for n, v in o["kosci"].items() if n not in W or any(v[1:]) or v[0]}
            if q: d["kosci"] = q
        if o.get("rest"): d["rest"] = o["rest"]
        if o.get("okoZ"): d["okoZ"] = o["okoZ"]
        DANE[zb][id] = d
    print("  armia_koty4.glb: %d siatek, %.1f MB" % (len(glb.ms), glb.zapisz(os.path.join(WYNIK, "armia_koty4.glb")) / 1e6))
    for zb in DANE:
        print("  %s:" % zb, " ".join("%s %d%s" % (id, tr[(zb, id)], " ZA DUŻO" if tr[(zb, id)] > LIMIT[zb] else "") for id in DANE[zb]))
    if zamiany: print("  obce kolory -> z palety (%d):" % len(zamiany), ", ".join("%s->%s" % x for x in sorted(zamiany.items())))
    print("  %.1f s" % (time.time() - t0)); t = ""
    for zb, d in DANE.items(): t += "\t%s = {\n%s\t},\n" % (zb, "".join("\t\t%s = {\n%s\t\t},\n" % (id, "".join("\t\t\t%s = %s,\n" % (n, luau(x)) for n, x in v.items())) for id, v in d.items()))
    return t


def ikony():
    t0 = time.time(); kom, na = 256, 4; ark, spis = Image.new("RGBA", (kom * na, kom * na)), {}
    with Przegladarka(400, 300) as s:
        s.evaluate(TRZYMA)
        for nr, id in enumerate(s.evaluate("listy()")["koty3"]):
            o = {**IKONA, **KLATKI.get(id, {})}
            im = Image.open(io.BytesIO(base64.b64decode(s.evaluate("([t,i,p,o])=>ikona(t,i,p,o)", ["kot", id, 640, o]).split(",")[1]))).convert("RGBA").resize((kom - 8, kom - 8), Image.LANCZOS)
            pl = Image.new("RGBA", (kom, kom)); pl.alpha_composite(im, (4, 4)); a = pl.getchannel("A"); obr = a.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(1.1))
            w = Image.new("RGBA", (kom, kom), (38, 22, 34, 0)); w.putalpha(obr); w.alpha_composite(pl); x, y = nr % na * kom, nr // na * kom; ark.paste(w, (x, y)); spis["kot_" + id] = [8, x, y]
    ark.save(os.path.join(WYNIK, "ikony8.png")); print("  ikon: %d, %.1f s" % (len(spis), time.time() - t0)); return "\tikony = %s,\n" % luau(spis)


if __name__ == "__main__":
    co = [c for c in sys.argv[1:] if c in ("siatki", "ikony")] or ["siatki", "ikony"]; s, _, i = (open(PLIK, encoding="utf-8").read()[len(GLOWA):-2] if os.path.isfile(PLIK) else "").partition("\tikony = "); cz = {"siatki": s, "ikony": _ + i}
    for c in co: print(c); cz[c] = {"siatki": siatki, "ikony": ikony}[c]()
    open(PLIK, "w", encoding="utf-8", newline="\n").write(GLOWA + cz["siatki"] + cz["ikony"] + "}\n")
