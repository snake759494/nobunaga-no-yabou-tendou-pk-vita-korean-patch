"""line.py 결과.png 초: 진행하며 왼쪽 아래 알림줄만 모음(전략 중이면 △, 대화면 결정)"""
import sys,os,time;H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import emu; from PIL import Image; import numpy as np
T=float(sys.argv[2]); t0=time.time(); B=[]; pb=None; TK=[]
while time.time()-t0<T:
    im=emu.shot(H+'/../_w.png')
    if im is None: continue
    im=im.convert('RGB'); a=np.asarray(im).astype(int); t=a[8:32,10:94]
    hud=((t[...,0]>170)&(t[...,1]>140)&(t[...,2]<110)).sum()>60; t=a[44:60,108:166]
    strat=hud and ((t[...,0]>170)&(t[...,1]<130)&(t[...,2]<120)).sum()>40
    if hud:
        c=im.crop((0,488,700,514)); m=np.asarray(c).astype(int); m=((m[...,0]>150)&(m[...,2]<140))
        if m.sum()>80 and (pb is None or (m!=pb).sum()>120): B.append(c); pb=m
    else: TK.append(im); emu.key('cross',hold=.12,gap=.3)
    if strat: emu.key('triangle',hold=.15,gap=.5)
w=1400;TK=[x for i,x in enumerate(TK) if i%2==0][-8:]; S=Image.new('RGB',(w,30*-(-len(B)//2)+400*-(-len(TK)//2)))
for i,c in enumerate(B): S.paste(c,(i%2*700,i//2*30))
for i,c in enumerate(TK): S.paste(c.resize((700,397)),(i%2*700,30*-(-len(B)//2)+i//2*400))
S.save(H+'/../'+sys.argv[1]); print(len(B),len(TK))
