# -*- coding: utf-8 -*-
"""bot.py <nazwa> <minuty> [co ile s klatka] : bot gra od zera jak nowy gracz (klika prawdziwe przyciski), zrzuty na arkusze po 24 klatki, dziennik zdarzeń"""
import sys, io, time, base64, json, re, os
from wspolne import StudioMCP, SID, WYNIK, maska  # noqa: F401
from PIL import Image, ImageDraw
TU = WYNIK
naz, MIN = sys.argv[1], float(sys.argv[2]); CO = float(sys.argv[3]) if len(sys.argv) > 3 else 3.0
kl, ark_nr = [], 0
KLIK = """local l={}
local function wid(x) while x and not x:IsA('LayerCollector') do if x:IsA('GuiObject') and not x.Visible then return false end x=x.Parent end return x and x.Enabled end
for _,t in game.Players.LocalPlayer.PlayerGui:GetDescendants() do if t:IsA('TextLabel') and t.Text:match(%s) then local x=t:FindFirstAncestorWhichIsA('TextButton') if x and x.AbsoluteSize.X>4 and wid(x) then table.insert(l,(x.AbsolutePosition.X+x.AbsoluteSize.X/2)..','..(x.AbsolutePosition.Y+x.AbsoluteSize.Y/2)) end end end
return #l..'|'..(l[#l] or '')"""
with StudioMCP(timeout=60) as s:
    t0 = time.time()
    def lu(kod, dm='Client'): return s.call('execute_luau', dict(studio_id=SID, code=kod, datamodel_type=dm))['text']
    def hak(kod): return lu("local P=game.Players.LocalPlayer.PlayerGui:FindFirstChild('ArmiaProba') if not P then return '{}' end\n" + kod)
    def stan():
        r = hak("return game:GetService('HttpService'):JSONEncode(P:Invoke('stan'))")
        try: return json.loads(r[r.index('{'):r.rindex('}') + 1])
        except Exception: return {}
    def klik(wzor):
        r = lu(KLIK % json.dumps(wzor)); poz = r.split('|')[-1].strip().strip('"')
        if ',' not in poz: return False
        x, y = [float(q) for q in poz.split(',')]; x += float(os.environ.get('PRZES', 0))
        s.call('user_mouse_input', dict(studio_id=SID, datamodel_type='Client', actions=[dict(action='moveTo', x=x, y=y), dict(action='mouseButtonClick', mouse_button='left')]))
        return True
    def zapisz_ark():
        global kl, ark_nr
        if not kl: return
        kol = 6; rz = (len(kl) + kol - 1) // kol
        a = Image.new('RGB', (kol * 480, rz * 264))
        for i, im in enumerate(kl): a.paste(im, ((i % kol) * 480, (i // kol) * 264))
        a.save(os.path.join(TU, 'zrzuty', '%s_%d.jpg' % (naz, ark_nr)), quality=84); ark_nr += 1; kl = []
    def zdj(op=''):
        r = s.call('screen_capture', dict(studio_id=SID, capture_id='gr_%d' % (len(kl) % 4), datamodel_type='Client'))
        if not r['images']: return
        b = r['images'][0]; b = b['data'] if isinstance(b, dict) else b
        if isinstance(b, str): b = base64.b64decode(b)
        im = Image.open(io.BytesIO(b)).convert('RGB').resize((480, 264)); d = ImageDraw.Draw(im); d.rectangle((0, 250, 150, 264), fill=(0, 0, 0)); d.text((4, 251), '%.0f s %s' % (time.time() - t0, op), fill=(255, 255, 255)); kl.append(im)
        if len(kl) >= 24: zapisz_ark()
    def log(*a): print('%6.0f' % (time.time() - t0), *a, flush=True)
    ost = 0; bot = False; otw = 0; los_od = 0; stary = ''; koniec_od = 0; dom_od = 0; etap = None; pop = 0
    while time.time() - t0 < MIN * 60:
        if time.time() - ost >= CO: ost = time.time(); zdj(stary)
        st = stan()
        if not st: time.sleep(0.4); continue
        if not bot:
            bot = True
            lu("""local A = game.ReplicatedStorage.ArmiaSiec.Akcja
_G.walT = (_G.walT or 0) + 1
local moj = _G.walT
task.spawn(function() while _G.walT == moj do for i = 5, 1, -1 do A:FireServer("wyslij", i) task.wait(0.15) end A:FireServer("szal") task.wait(0.8) end end)
return 1"""); log('hak jest')
        nowy = '%s/%s%s b%s' % (st.get('tryb'), st.get('faza'), ' LOS' if st.get('losuje') else '', st.get('etap'))
        if nowy != stary: log(nowy, 'rybki', st.get('rybki'), 'fps', st.get('klatki'), 'post', st.get('postep')); stary = nowy
        if st.get('losuje'):
            dom_od = 0
            if not los_od: los_od = time.time()
            if time.time() - los_od > 5: hak("P:Invoke('dotknij') return 1"); los_od = time.time() - 3.4
            time.sleep(0.3); continue
        los_od = 0
        if st.get('faza') == 'trwa': dom_od = 0; koniec_od = 0; otw = 0; time.sleep(0.5); continue
        if st.get('faza') == 'koniec':
            if not koniec_od: koniec_od = time.time()
            if time.time() - koniec_od > 4:
                w = 'nic'
                if klik('^HOME$'): w = 'HOME'
                elif klik('^NEXT BASE$'): w = 'NEXT BASE'
                log('klik', w); koniec_od = time.time() - 2
            time.sleep(0.4); continue
        koniec_od = 0
        if st.get('tryb') == 'dom':
            if not dom_od: dom_od = time.time(); pop = 0
            u = time.time() - dom_od
            if u < 1.6: time.sleep(0.3); continue
            if pop == 0:
                pop = 1
                r = lu("""local Pr=game.ReplicatedStorage.ArmiaSiec.Prosba local k={}
for _=1,3 do for _,id in {'sila','pazury','armia'} do local r=Pr:InvokeServer('ulepsz',id,1) if r then table.insert(k,id) end task.wait(.06) end end return table.concat(k,' ')"""); log('ulepszenia', r[:80])
                if klik('^CLAIM YOUR REWARD!$'): log('misja odebrana'); time.sleep(1.2); continue
                continue
            if pop == 1 and otw < 3:
                otw += 1
                hak("P:Invoke('okno','pudla') return 1"); time.sleep(0.9); zdj('okno pudel')
                if klik('^OPEN$'): log('OPEN', st.get('rybki'))
                time.sleep(1.4)
                s2 = stan()
                if s2.get('losuje'): dom_od = 0; continue
                hak("P:Invoke('okno') return 1"); time.sleep(0.5); pop = 2; continue
            zdj('przed CHARGE'); k = klik('^CHARGE!$'); log('CHARGE', k); time.sleep(1.5); dom_od = 0
        time.sleep(0.3)
    zapisz_ark(); lu('_G.walT += 1 return 1'); log('koniec', json.dumps(stan()))
