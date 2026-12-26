#!/usr/bin/env python3
"""arkusz_filmu.py <wyj.jpg> <film> <szer> <kolumn> <od:do:krok> …: stykówka gotowego filmu (sekundy)."""
import cv2,numpy as np,subprocess,sys
cel,film,W,K=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); r=[]
w0,h0=[int(x) for x in subprocess.run(["ffprobe","-v","error","-select_streams","v","-show_entries","stream=width,height","-of","csv=p=0",film],capture_output=True,text=True).stdout.strip().split(",")[:2]]
H=int(round(W*h0/w0/2)*2)
for x in sys.argv[5:]:
    od,do,kr=[float(v) for v in x.split(":")]
    b=subprocess.run(["ffmpeg","-v","error","-ss","%.3f"%od,"-t","%.3f"%(do-od),"-i",film,"-vf","fps=%f:start_time=0:round=down,scale=%d:%d:flags=area"%(1/kr,W,H),"-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
    a=np.frombuffer(b,np.uint8).reshape(-1,H,W,3).copy()
    for i,k in enumerate(a):
        cv2.rectangle(k,(0,0),(58,16),(0,0,0),-1); cv2.putText(k,"%.2f"%(od+i*kr),(3,12),cv2.FONT_HERSHEY_SIMPLEX,.42,(0,255,255),1,cv2.LINE_AA); r.append(k)
while len(r)%K: r.append(np.zeros((H,W,3),np.uint8))
cv2.imwrite(cel,np.vstack([np.hstack(r[i:i+K]) for i in range(0,len(r),K)]),[cv2.IMWRITE_JPEG_QUALITY,86]); print(cel,len(r))
