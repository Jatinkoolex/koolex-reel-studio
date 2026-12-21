import cv2, numpy as np, subprocess, sys, os
name, secs, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
R=os.environ.get('KOOLEX_ASSETS', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'assets'))
im=cv2.imread(f'{R}/hd/{name}.png',cv2.IMREAD_UNCHANGED); dp=cv2.imread(f'{R}/depth/{name}.png',cv2.IMREAD_GRAYSCALE)
W=900; h,w=im.shape[:2]; s=W/w; im=cv2.resize(im,(W,int(h*s)),interpolation=cv2.INTER_AREA); dp=cv2.resize(dp,(W,int(h*s)),interpolation=cv2.INTER_AREA)
H=im.shape[0]; pad=60; im=cv2.copyMakeBorder(im,pad,pad,pad,pad,cv2.BORDER_CONSTANT,value=(0,0,0,0)); dp=cv2.copyMakeBorder(dp,pad,pad,pad,pad,cv2.BORDER_CONSTANT,value=0)
d=cv2.GaussianBlur(dp.astype(np.float32)/255,(0,0),6); d=d-d[im[:,:,3]>10].mean()
# dilate depth outward so edges move with the object
a=im[:,:,3]>10; d[~a]=cv2.dilate(np.where(a,d,-9).astype(np.float32),np.ones((25,25)))[~a]; d=np.clip(d,-0.6,0.6)
Hh,Ww=im.shape[:2]; yy,xx=np.mgrid[0:Hh,0:Ww].astype(np.float32); cx,cy=Ww/2,Hh/2
n=int(secs*30); os.makedirs('/tmp/px',exist_ok=True)
for i in range(n):
    t=i/(n-1); e=0.5-0.5*np.cos(np.pi*t)
    ang=-1+2*e; ax=34*ang; ay=-10*np.sin(np.pi*t); z=1+0.06*e
    mx=(xx-cx)/z+cx - d*ax; my=(yy-cy)/z+cy - d*ay
    f=cv2.remap(im,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
    cv2.imwrite(f'/tmp/px/{i:04d}.png',f)
subprocess.run(['ffmpeg','-v','error','-y','-framerate','30','-i','/tmp/px/%04d.png','-c:v','libvpx-vp9','-pix_fmt','yuva420p','-b:v','4M','-auto-alt-ref','0',out],check=True)
subprocess.run('rm -rf /tmp/px',shell=True); print(out, Ww, Hh)
