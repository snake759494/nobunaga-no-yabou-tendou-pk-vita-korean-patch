"""nav.py 항목번호 : 타이틀/메뉴 상태를 보며 시작 메뉴의 n번째 항목(0 이어하기,1 전국,2 군웅,3 튜토리얼,4 사실무장,5 등록,6 near,7 100만인,8 MobileJOY,9 환경)을 고른다"""
import sys,os,time; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import emu,numpy as np
Y=(75,125,163,201,268,306,342,392,432,473)
def shot():
    for _ in range(6):
        m=emu.shot(H+'/../_n.png')
        if m is not None: return np.asarray(m).astype(int)
    raise SystemExit('촬영 실패')
def menu(a):   # 위아래 검은 띠 + 단추 글자
    if a[5:15,400:900].mean()>12 or a[440:480,20:320].mean()<60: return None
    s=[]
    for y in Y:
        b=a[y-14:y+15,345:610]; s.append((np.minimum(b[...,0],b[...,1])-b[...,2]*.75).clip(0).mean() + (b.min(2)>205).mean()*60)
    return s
def cursor(a):
    s=menu(a)
    if s is None: return None
    b=np.array([12,12,20,14,20,14,20.5,32,26.5,21.5]); r=np.abs(np.array(s)/b-1); r[8:]*=.5; return int(r.argmax()) if r.max()>.14 else None
if __name__=='__main__':
    t=int(sys.argv[1]); T=time.time(); LIM=float(os.environ.get('LIM','100')); n=0
    while time.time()-T<LIM:
        a=shot()
        lum=a.mean()
        if lum>140 and (a.min(2)>200).mean()>.6: time.sleep(1); continue
        c=cursor(a); print(round(time.time()-T),c,round(lum),[round(x) for x in (menu(a) or [])],flush=True)
        if c is None and menu(a): continue
        if c is None:
            n+=1
            if lum<2: n>2 and emu.key('circle',hold=.3)
            elif menu(a) is None: emu.key('start' if n%2 else 'circle',hold=.3)
            time.sleep(1.5); continue
        if c==t: emu.key('cross',hold=.3); print('선택'); sys.exit()
        emu.key('down' if c<t else 'up',hold=.25); time.sleep(.8)
    print('시간')
