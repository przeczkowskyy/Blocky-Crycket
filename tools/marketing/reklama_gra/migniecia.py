#!/usr/bin/env python3
"""migniecia.py <film> <szer> <wys>: klatki inne niż obie sąsiednie (mignięcie, zła klatka na cięciu) i zamrożony obraz.

Drżenie kamery tuż po ciosie też tu wychodzi; szukamy chwil poza ciosami."""
import subprocess,sys,numpy as np
f,W,H=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
b=subprocess.run(["ffmpeg","-v","error","-i",f,"-vf","scale=%d:%d:flags=area,format=gray"%(W,H),"-f","rawvideo","-"],capture_output=True).stdout
a=np.frombuffer(b,np.uint8).reshape(-1,H,W).astype(np.int16)
d1=abs(np.diff(a,axis=0)).mean((1,2)); d2=abs(a[2:]-a[:-2]).mean((1,2))
q=np.minimum(d1[:-1],d1[1:])-d2
s=np.argsort(-q)[:8]
print(f,"klatek",len(a),"| mignięcia (s, nadwyżka):",sorted([(round((i+1)/60,3),round(float(q[i]),2)) for i in s if q[i]>0.8]))
r=0; mx=0; gdzie=0
for i,x in enumerate(d1):
    r=r+1 if x<0.02 else 0
    if r>mx: mx,gdzie=r,i
print("   najdłuższe zamrożenie:",mx,"kl. przy",round(gdzie/60,2),"s; udział powtórzonych klatek:",round(float((d1<0.05).mean()),3))
