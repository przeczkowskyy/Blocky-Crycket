# -*- coding: utf-8 -*-
"""Próba w czasie rzeczywistym, bez trybu testowego: prawdziwe kliknięcia w przycisk, kolejność ekranów, płynność i przestoje.
python naczas.py <szer> <wys> <plik> <start: gra|pudla> <ile_otwarc> <reduced 0/1> <potem: nic|od_poczatku>
Zmienna DLAWIK=6 zwalnia procesor sześć razy (przybliżenie słabszego telefonu; karty graficznej nie zwalnia).
"""
import io, os, sys, time
from PIL import Image
from playwright.sync_api import sync_playwright
from strona import EDGE, KADRY, serwer

A = sys.argv[1:]
w, h, plik, start, ile, red, potem = int(A[0]), int(A[1]), A[2], A[3], int(A[4]), A[5] == "1", A[6]
srv, adres = serwer()
STAN = """()=>{const g=document.getElementById('go'),v=!g.classList.contains('off'),r=g.getBoundingClientRect(),x=r.x+r.width/2,y=r.y+r.height/2,t=v?document.elementFromPoint(x,y):null;
return {go:v?g.textContent:'',x,y,ok:!!(t&&(t===g||g.contains(t))),odds:document.querySelector('#res:not([hidden]) .odds')?.textContent||'',name:document.querySelector('#res:not([hidden]) .name')?.textContent||'',big:document.getElementById('big').hidden?'':document.getElementById('big').textContent,pull:document.getElementById('pull').hidden?'':document.getElementById('pull').textContent,
in:r.x>=0&&r.y>=0&&r.right<=innerWidth&&r.bottom<=innerHeight}}"""
out = []; zdj = []; t0 = time.time()
def pisz(*a): out.append("%6.1f s  %s" % (time.time() - t0, " ".join(map(str, a))))
with sync_playwright() as p:
    b = p.chromium.launch(**EDGE)
    try:
        c = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, reduced_motion="reduce" if red else "no-preference")
        s = c.new_page()
        s.on("console", lambda m: m.type in ("error", "warning") and pisz("[%s] %s" % (m.type, m.text[:300])))
        s.on("pageerror", lambda e: pisz("[BLAD] %s" % str(e)[:600]))
        s.on("response", lambda r: r.status >= 400 and pisz("[%d] %s" % (r.status, r.url[-60:])))
        if os.environ.get('DLAWIK'): s.context.new_cdp_session(s).send('Emulation.setCPUThrottlingRate', {'rate': float(os.environ['DLAWIK'])}); pisz('procesor zwolniony razy', os.environ['DLAWIK'])
        s.goto(adres)
        s.wait_for_function("window.ready===true", timeout=20000); pisz("gotowe")
        s.evaluate("()=>{window.__d=[];let l=performance.now();const f=t=>{const n=performance.now();window.__d.push([n,n-l]);l=n;requestAnimationFrame(f)};requestAnimationFrame(f)}")
        if start == "pudla":
            s.wait_for_timeout(700); s.click("#info"); s.wait_for_timeout(250); s.get_by_role("button", name="Prosto do pudeł").click(); pisz("menu -> prosto do pudel")
        def zrob(ile, limit):
            pop = {}; n = 0; koniec = time.time() + limit; ost = 0; widz = None
            while time.time() < koniec:
                q = s.evaluate(STAN)
                for k in ("go", "odds", "big", "pull"):
                    if q[k] != pop.get(k, ""):
                        if q[k] or k == "go": pisz(k, "=", repr(q[k]), q["name"] if k == "odds" else "", "" if not q["go"] or q["in"] else "PRZYCISK POZA EKRANEM")
                        pop[k] = q[k]
                        if k == "odds" and q[k]: ost = time.time() + 1.6
                        if k == "go": widz = time.time()
                if ost and time.time() > ost: zdj.append(s.screenshot(type="jpeg", quality=80)); ost = 0
                if q["go"]:
                    if not q["ok"]: pisz("PRZYCISK ZASLONIETY", q["go"]); s.wait_for_timeout(200); continue
                    if q["go"] == "AGAIN!":
                        if time.time() - widz < .9: s.wait_for_timeout(60); continue
                        if n >= ile: return
                    if q["go"] in ("OPEN!", "AGAIN!", "PUSH!") and time.time() - widz < .3: s.wait_for_timeout(50); continue
                    s.mouse.click(q["x"], q["y"])
                    if q["go"] in ("OPEN!", "AGAIN!"): n += 1
                s.wait_for_timeout(110)
            pisz("KONIEC CZASU po", n, "otwarciach")
        zrob(ile, 150)
        if potem == "od_poczatku":
            s.click("#info"); s.wait_for_timeout(300); s.get_by_role("button", name="Od początku").click(); pisz("menu -> od poczatku")
            t1 = time.time()
            while time.time() - t1 < 20:
                q = s.evaluate(STAN)
                if q["go"] == "OPEN!": pisz("znowu OPEN!"); break
                if q["go"] and q["ok"]: s.mouse.click(q["x"], q["y"])
                s.wait_for_timeout(140)
                if 5 < time.time() - t1 < 5.16 or 12 < time.time() - t1 < 12.16: zdj.append(s.screenshot(type="jpeg", quality=80))
        d = s.evaluate("()=>{const a=window.__d.slice(5),g=a.map(q=>q[1]).sort((x,y)=>x-y);return {n:g.length,med:g[g.length>>1],p95:g[Math.floor(g.length*.95)],p99:g[Math.floor(g.length*.99)],hitch:a.filter(q=>q[1]>90).map(q=>[Math.round(q[0]/100)/10,Math.round(q[1])]),px:document.getElementById('c').width}}")
        pisz("klatki", d["n"], "mediana %.1f ms, 95%% %.1f, 99%% %.1f, szer. plotna %d" % (d["med"], d["p95"], d["p99"], d["px"])); pisz("przestoje >90 ms [s strony, ms]:", d["hitch"])
        if zdj:
            im = [Image.open(io.BytesIO(x)) for x in zdj]; k = .5 * (0.62 if w > h else .55); im = [i.resize((int(i.width * k), int(i.height * k)), Image.LANCZOS) for i in im]
            W, H = im[0].size; kol = 3 if w > h else 6; a = Image.new("RGB", (W * min(kol, len(im)), H * -(-len(im) // kol)))
            for i, x in enumerate(im): a.paste(x, ((i % kol) * W, (i // kol) * H))
            a.save(os.path.join(KADRY, plik + ".jpg"), quality=86)
    finally:
        b.close(); srv.shutdown()
        open(os.path.join(KADRY, plik + ".txt"), "w", encoding="utf-8").write("\n".join(out)); print("\n".join(out))
