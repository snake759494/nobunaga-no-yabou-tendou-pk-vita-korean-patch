"""게스트 메모리(0x81000000~) 덤프/검색"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import mem,emu
G=0x400000000
def h(): return mem.open_proc(int(open(emu.PIDFILE).read()))
def regs(H):
    for b,s in mem.regions(H):
        if G<=b<G+0x100000000: yield b-G,s
def rd(H,a,n): return mem.read(H,G+a,n)
def wr(H,a,d): return mem.write(H,G+a,d)
def snap(H): return [(a,rd(H,a,s) or b'') for a,s in regs(H)]
def find(S,pat):
    r=[]
    for a,d in S:
        i=d.find(pat)
        while i>=0 and len(r)<200: r.append(a+i); i=d.find(pat,i+1)
    return r
if __name__=='__main__':
    S=snap(h())
    for w in sys.argv[1:]:
        for enc in ('cp932','utf-16le','utf-8'):
            r=find(S,w.encode(enc)); 
            if r: print(w,enc,len(r),[hex(x) for x in r[:10]])
