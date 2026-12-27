# -*- coding: utf-8 -*-
# zrzuty kolejnych ekranów na jeden arkusz: python kroki.py <nazwa> krok krok ...   krok = "s:<luau serwera>" | "k:<luau klienta>" | "cz:<s>" | "z[:podpis]" | "o[:podpis]" (zdjęcie okna, z paskami życia) | "kl:x,y"
import sys, io, time, base64, json
from wspolne import StudioMCP, SID, WYNIK, maska  # noqa: F401
from PIL import Image, ImageDraw
import os, okno; PRZES = float(os.environ.get('PRZES', '0')); kl = []; t0 = time.time()  # PRZES=59 na symulowanym iPhonie
SZ = int(os.environ.get('SZ', '800')); WY = int(SZ / float(os.environ.get('PROP', '1.818'))); KOL = int(os.environ.get('KOL', '3'))  # SZ=1200 KOL=2: większe kadry; PROP=1.34: proporcje ekranu (tablet)
with StudioMCP() as s:
    def lu(kod, dm): return s.call('execute_luau', dict(studio_id=SID, code=kod, datamodel_type=dm))['text']
    for k in sys.argv[2:]:
        co, _, a = k.partition(':')
        if co == 's': r = lu('local P=game.ServerScriptService.Armia.ArmiaProba\n' + a, 'Server'); print('s', r[:160])
        elif co == 'k': r = lu('local P=game.Players.LocalPlayer.PlayerGui.ArmiaProba\n' + a, 'Client'); print('k', r[:900])
        elif co == 'cz': time.sleep(float(a))
        elif co == 'kl':
            x, y = [float(q) for q in a.split(',')]; y -= 58  # narzędzie liczy od dołu paska Robloksa
            s.call('user_mouse_input', dict(studio_id=SID, datamodel_type='Client', actions=[dict(action='moveTo', x=x, y=y), dict(action='mouseButtonClick', mouse_button='left')]))
        elif co == 'kt':
            # klik w przycisk po napisie: kt:NAPIS  albo kt:NAPIS#2 (drugi z kolei)
            nap, _, nr = a.partition('#')
            r = lu("""local G=game:GetService('GuiService'):GetGuiInset() local l={}
local function wid(x) while x and not x:IsA('LayerCollector') do if x:IsA('GuiObject') and not x.Visible then return false end x=x.Parent end return x and x.Enabled end
for _,t in game.Players.LocalPlayer.PlayerGui:GetDescendants() do if t:IsA('TextLabel') and t.Text:find(%s,1,true) then local x=t:FindFirstAncestorWhichIsA('GuiButton') if x and x.AbsoluteSize.X>4 and wid(x) then table.insert(l,(x.AbsolutePosition.X+x.AbsoluteSize.X/2)..','..(x.AbsolutePosition.Y+x.AbsoluteSize.Y/2)) end end end
return #l..'|'..(l[%d] or '')""" % (json.dumps(nap), int(nr or 1)), 'Client')
            poz = r.split('|')[-1].strip().strip('"')
            print('kt', a, r[:60])
            if ',' in poz:
                x, y = [float(q) for q in poz.split(',')]; x += PRZES
                s.call('user_mouse_input', dict(studio_id=SID, datamodel_type='Client', actions=[dict(action='moveTo', x=x, y=y), dict(action='mouseButtonClick', mouse_button='left')]))
        elif co == 'o':
            # zdjęcie prawdziwego okna: tylko ono pokazuje napisy AlwaysOnTop (paski życia, liczby) i przyciski Robloksa
            lu("""local p=game.Players.LocalPlayer local a,b=string.lower(p.Name),string.lower(p.DisplayName)
for _,k in {p.PlayerGui,workspace} do for _,x in k:GetDescendants() do if x:IsA('TextLabel') then local s=string.lower(x.Text) if string.find(s,a,1,true) or string.find(s,b,1,true) then x.Text='CAT BOSS' end end end end return 1""", 'Client')
            im = okno.telefon().resize((SZ, WY), Image.LANCZOS); ImageDraw.Draw(im).text((6, WY - 14), '%s %.1fs' % (a, time.time() - t0), fill=(255, 0, 90)); kl.append(im)
        elif co == 'z':
            lu("""local p=game.Players.LocalPlayer local a,b=string.lower(p.Name),string.lower(p.DisplayName)
for _,k in {p.PlayerGui,workspace} do for _,x in k:GetDescendants() do if x:IsA('TextLabel') then local s=string.lower(x.Text) if string.find(s,a,1,true) or string.find(s,b,1,true) then x.Text='CAT BOSS' end end end end return 1""", 'Client')
            r = s.call('screen_capture', dict(studio_id=SID, capture_id='pp_%d' % len(kl), datamodel_type='Client')); b = r['images'][0]; b = b['data'] if isinstance(b, dict) else b
            if isinstance(b, str): b = base64.b64decode(b)
            im = Image.open(io.BytesIO(b)).convert('RGB').resize((SZ, WY)); ImageDraw.Draw(im).text((6, WY - 14), '%s %.1fs' % (a, time.time() - t0), fill=(255, 0, 90)); kl.append(im)
kol = KOL; rz = (len(kl) + kol - 1) // kol
if kl:
    ark = Image.new('RGB', (kol * SZ, rz * WY))
    for i, im in enumerate(kl): ark.paste(im, ((i % kol) * SZ, (i // kol) * WY))
    ark.save(os.path.join(WYNIK, 'zrzuty', '%s.jpg' % sys.argv[1]), quality=86)
print(sys.argv[1], len(kl), '%.0f s' % (time.time() - t0))
