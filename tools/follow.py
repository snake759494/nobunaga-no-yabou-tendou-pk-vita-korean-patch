"""follow.py 결과.png 초 [간격]: 진행 중 부대 목록으로 바꿔 R로 부대 위치를 따라가며 촬영"""
import sys,os,time;H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import emu; from PIL import Image; import numpy as np
T=float(sys.argv[2]); G=float(sys.argv[3]) if len(sys.argv)>3 else 10; t0=time.time(); L=[]; last=0
while time.time()-t0<T:
    im=emu.shot(H+'/../_w.png')
    if im is None: continue
    im=im.convert('RGB'); a=np.asarray(im).astype(int); t=a[8:32,10:94]
    hud=((t[...,0]>170)&(t[...,1]>140)&(t[...,2]<110)).sum()>60; t=a[44:60,108:166]
    st=hud and ((t[...,0]>170)&(t[...,1]<130)&(t[...,2]<120)).sum()>40
    if st: emu.key('triangle',hold=.15,gap=.5)
    elif not hud: L.append(im); emu.key('cross',hold=.12,gap=.4)
    elif time.time()-last>G: last or emu.key('right',hold=.12,gap=.4); last=time.time(); (os.environ.get('LR') and emu.combo(['l','r'],hold=.1,gap=.8)); emu.key('r',hold=.12,gap=1.2); m=emu.shot(H+'/../_w.png'); m and L.append(m.convert('RGB'))
    else: time.sleep(.5)
N=int(os.environ.get('N','30')); L=L[-N:]; V=os.environ.get('SAVE'); V and (os.makedirs(V,exist_ok=True),[m.save(f'{V}/{i:02d}.png') for i,m in enumerate(L)]); w,h=800,453; S=Image.new('RGB',(w*2,h*-(-len(L)//2)))
for i,m in enumerate(L): S.paste(m.resize((w,h),Image.LANCZOS),(i%2*w,i//2*h))
S.save(H+'/../'+sys.argv[1]); print(len(L))
