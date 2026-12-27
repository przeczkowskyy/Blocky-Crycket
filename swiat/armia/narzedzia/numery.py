"""Odbiera numery wgranych plików (operacje.json → zasoby.json). Uruchamiać przy otwartym Studio z miejscem gry."""
import json, os, re, sys, time
K = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(K, '..', '..', '..', 'tools'))
from studio_mcp import StudioMCP
op = json.load(open(os.path.join(K, 'operacje.json'), encoding='utf-8'))
plik = os.path.join(K, 'zasoby.json')
z = json.load(open(plik, encoding='utf-8')) if os.path.isfile(plik) else {}
with StudioMCP() as s:
    sid = sys.argv[1]
    for proba in range(6):
        brak = [k for k in op if k not in z]
        for k in brak:
            r = s.call('open_cloud_invoke', {'studio_id': sid, 'method': 'GET', 'endpoint': '/assets/v1/operations/' + op[k], 'scopes': ['asset:read']})
            t = json.dumps(r, ensure_ascii=False).replace('\\"', '"')
            m = re.search(r'"assetId":\s*"?(\d+)', t)
            if m:
                z[k] = int(m.group(1))
                st = re.search(r'"moderationState":\s*"(\w+)"', t)
                if not st or st.group(1) != 'Approved': print('UWAGA', k, t[:400])
            elif '"done":true' in t.replace(' ', ''): print('BŁĄD', k, t[:500])
        json.dump(z, open(plik, 'w', encoding='utf-8'), indent=1, sort_keys=True)
        if all(k in z for k in op): break
        time.sleep(3)
print(len(z), 'z', len(op), [k for k in op if k not in z])
