"""adv.py 결과.png 장수 초 [키=cross]: 키를 누르며 달라진 장면만 3열로 모은다. 같은 화면이 STOP(8)번 이어지면 끝"""
import sys,os,time; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); os.environ.setdefault('V3K_ICD','')
import emu; from PIL import Image,ImageChops
out,n,lim=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]); ks=sys.argv[4:] or ['cross']; stop=int(os.environ.get('STOP','8'))
g=lambda m: m.convert('L').resize((240,136))
def diff(a,b): return sum(1 for v in ImageChops.difference(a,b).crop((0,60,240,136)).tobytes() if v>40)
im=[];last=None;same=0;t=time.time();i=0
prev=None
while len(im)<n and time.time()-t<lim and same<stop:
    m=emu.shot(H+'/../_ad.png')
    if m is None: continue
    q=g(m)
    if last is None or diff(q,last)>25:
        if prev is None or diff(q,prev)<=25: im.append(m); last=q; same=0; emu.key(ks[i%len(ks)],hold=.15,gap=.25); i+=1; prev=None   # 두 번 같은 화면이면 다 그려진 것
        else: prev=q
        if last is not q and prev is None: prev=q
    else:
        same+=1
        if os.environ.get('AUTO') and same%3==0: emu.key('circle',hold=.15,gap=.6); emu.key('circle',hold=.15,gap=.6); emu.key('triangle',hold=.15,gap=1.5)   # 막히면 닫고 진행
        else: emu.key(ks[i%len(ks)],hold=.15,gap=.25); i+=1; prev=None
Z=[];lo=None      # 위쪽이 그대로면 대사 띠만
for m in im:
    t0=g(m).crop((0,0,240,85))
    full=lo is None or sum(ImageChops.difference(t0,lo).point(lambda v:255*(v>40)).histogram()[255:])>150
    if full: Z.append(m.resize((472,267),Image.LANCZOS)); lo=t0
    else: Z.append(m.crop((165,428,795,538)).resize((472,82),Image.LANCZOS))
P=[];x=y=0;rh=0
for z in Z:
    if x==4 or P and x and z.height!=rh: x=0;y+=rh;rh=0
    P.append((z,x*472,y)); rh=max(rh,z.height); x+=1
S=Image.new('RGB',(1888,y+rh or 1))
for z,a,b in P: S.paste(z,(a,b))
S.save(H+'/../'+out); os.path.exists(H+'/../_ad.png') and os.remove(H+'/../_ad.png'); print(len(im),'장',round(time.time()-t),'초 같은화면',same)
