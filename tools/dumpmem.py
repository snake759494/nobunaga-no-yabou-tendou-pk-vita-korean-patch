import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import mem,emu
def base(h):
    for b,s in mem.regions(h):
        d=mem.read(h,b,s)
        if not d: continue
        i=d.find(b'NOBU13PK_NGP_Release\0')
        if i>=0:
            g=b+i-4-0x744408-0x81000000
            t=mem.read(h,g+0x81000000,16)
            if t: return g
if __name__=='__main__':
    h=mem.open_proc(int(open(emu.PIDFILE).read())); g=base(h); print(hex(g))
    open('../gbase.txt','w').write(hex(g)) if 0 else None
    for n,a,s in (('seg0',0x81000000,0x8C6720),('seg1',0x818C7000,0x9539B4)):
        o=bytearray()
        for p in range(0,s,0x1000): o+=mem.read(h,g+a+p,min(0x1000,s-p)) or b'\0'*min(0x1000,s-p)
        open(n+'.bin','wb').write(o); print(n,len(o),o[:16].hex())
