"""seq.py 결과.png 단계1 / 단계2 / ... : 각 단계 키를 누른 뒤 화면을 한 장에 모음"""
import sys,os,subprocess; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import time,emu
from PIL import Image
out=sys.argv[1]; st=[[]]
for a in sys.argv[2:]:
    if a=='+': st.append([])
    else: st[-1].append(a)
ims=[]; T0=time.time(); LIM=float(os.environ.get('LIM','50')); os.path.exists(H+'/../'+out) and os.remove(H+'/../'+out)
for si,s in enumerate(st):
    if time.time()-T0>LIM: print('남은 단계:',' + '.join(' '.join(x) for x in st[si:])); break
    for k in s:
        if k[0]=='w' and k[1:].replace('.','').isdigit(): time.sleep(float(k[1:])); continue
        n,c=(k.split('*')+['1'])[:2]
        if '&' in n:
            for _ in range(int(c)): emu.combo(n.split('&'))
            continue
        if n not in emu.VK: print('모르는 키',n); continue
        for _ in range(int(c)): emu.key(n,hold=float(os.environ.get("HOLD","0.15")),gap=0.2)
    time.sleep(.3); ims.append(emu.shot(H+'/../_t.png')); print(si,round(time.time()-T0,1),flush=True)
ims=[m for m in ims if m]; os.path.exists(H+'/../_t.png') and os.remove(H+'/../_t.png')
D=os.environ.get('SAVE'); D and (os.makedirs(D,exist_ok=True),[m.convert('RGB').save(f'{D}/{i:02d}.png') for i,m in enumerate(ims)])
n=len(ims); c=1 if n==1 else 2; w=960 if n==1 else 760; h=w*544//960
S=Image.new('RGB',(w*c,h*((n+c-1)//c)))
for i,m in enumerate(ims): S.paste(m.resize((w,h),Image.LANCZOS),(i%c*w,i//c*h))
S.save(H+'/../'+out)
