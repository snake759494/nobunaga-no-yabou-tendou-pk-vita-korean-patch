"""watch.py 결과.png 장수 간격 [키…] : 간격마다(화면이 멈춰 있으면 키를 번갈아 누르고) 찍어 달라진 장면만 모음"""
import sys,os,time;H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
os.environ.setdefault('V3K_ICD','')
import emu
from PIL import Image,ImageChops
out,n,dt=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]); ks=sys.argv[4:]; L=[]; still=0; P=None; box=False; T=time.time(); lim=float(os.environ.get('LIM','105'))
while len(L)<n and time.time()-T<lim:
    if ks and P is not None and box: emu.key(ks[still%len(ks)],hold=.15,gap=.15)
    time.sleep(dt); im=emu.shot(H+'/../_w.png')
    if im is None: continue
    q=im.resize((120,68)); still=still+1 if P is not None and max(ImageChops.difference(q,P).convert('L').getextrema())<40 else 0; P=q; box=max(im.crop((400,0,940,9)).convert('L').getextrema())<24
    if L and sum(ImageChops.difference(im.resize((240,136)),L[-1].resize((240,136))).convert('L').point(lambda v:255*(v>30)).histogram()[255:])<int(os.environ.get('DIFF','500')): continue
    L.append(im)
c=3; w=640; h=363; S=Image.new('RGB',(w*c,h*-(-len(L)//c)))
for i,m in enumerate(L): S.paste(m.resize((w,h),Image.LANCZOS),(i%c*w,i//c*h))
S.save(H+'/../'+out); print(len(L))
