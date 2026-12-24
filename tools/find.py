"""find.py: 게스트 메모리에서 값들이 서로 가까이 모인 곳 찾기. 인수: 폭(H/I) 거리 값…"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import mem,emu
import numpy as np
G=0x400000000
def near(h,ty,dist,vals):
    out=[]
    for b,s in mem.regions(h):
        if not(G<=b<G+(1<<32)) : continue
        for o in range(0,s,1<<24):
            d=mem.read(h,b+o,min(s-o,(1<<24)+dist)); 
            if not d: continue
            a=np.frombuffer(d[:len(d)//4*4],dtype=ty); w=dist//a.itemsize
            P=[np.flatnonzero(a==v) for v in vals]
            if any(len(p)==0 for p in P): continue
            for x in P[0][:200000]:
                if all(((p>=x-w)&(p<=x+w)).any() for p in (q[np.searchsorted(q,x-w):np.searchsorted(q,x+w+1)] for q in P[1:])): out.append(b+o+int(x)*a.itemsize-G)
    return sorted(set(out))
if __name__=='__main__':
    h=mem.open_proc(int(open(emu.PIDFILE).read()))
    for x in near(h,'<u2' if sys.argv[1]=='H' else '<u4',int(sys.argv[2]),[int(v) for v in sys.argv[3:]])[:40]:
        d=mem.read(h,G+x-32,96); print(hex(x),np.frombuffer(d,'<u2').tolist())
