"""auto.py 결과.png 초 : 직접 진행. 전략 중이면 △, HUD 없는 화면(대화·보고)은 찍고 결정. 달라진 장면만 모음"""
import sys,os,time;H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import emu
from PIL import Image,ImageChops
import numpy as np
out,T=sys.argv[1],float(sys.argv[2]); t0=time.time(); B=[]; pb=None; n=0; NM=int(os.environ.get('N','24')); D=int(os.environ.get('DIFF','250')); ph=0; same=0; dn=0
while time.time()-t0<T:
    im=emu.shot(H+'/../_w.png'); n+=1
    if im is None: continue
    im=im.convert('RGB'); a=np.asarray(im).astype(int)
    t=a[8:32,10:94]; hud=((t[...,0]>170)&(t[...,1]>140)&(t[...,2]<110)).sum()>60
    t=a[44:60,108:166]; strat=hud and ((t[...,0]>170)&(t[...,1]<130)&(t[...,2]<120)).sum()>40
    q=im.convert('L').resize((240,136),Image.BOX); 
    if hud: q.paste(0,(0,0,160,17)); q.paste(0,(110,40,132,60)); q.paste(0,(143,0,240,24))
    d=9e9 if pb is None else sum(ImageChops.difference(q,pb).histogram()[70:])
    if d>D: B.append(im); pb=q; same=0
    else: same+=1
    if strat: emu.key('triangle',hold=.15,gap=.6); ph+=1
    elif not hud:
        # '가보 선택' 등 파란 아래줄(맨 아래 도움줄)이 있는 창이면 아래로 내린 뒤 결정
        dn=dn+1 if (a[519:541,10:120].max(axis=2)>150).sum()>60 and a[510:544].mean()<45 else 0
        if dn>=3: emu.key('down',hold=.12,gap=.4); dn=0
        emu.key('cross',hold=.12,gap=.5)
    else: time.sleep(1.2)
    if same>25 and not strat: emu.key('circle',hold=.15,gap=.6); same=0
tot=len(B); B=B[-NM:]; V=os.environ.get('SAVE'); V and (os.makedirs(V,exist_ok=True),[m.save(f'{V}/{i:02d}.png') for i,m in enumerate(B)]); w=640;h=363;c=3; S=Image.new('RGB',(w*c,h*-(-len(B)//c)))
for i,m in enumerate(B): S.paste(m.resize((w,h),Image.LANCZOS),(i%c*w,i//c*h))
S.save(H+'/../'+out); print(n,len(B),'진행',ph,round(time.time()-t0))
