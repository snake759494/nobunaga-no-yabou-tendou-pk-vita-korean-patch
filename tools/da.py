"""dis.py 주소 [길이] : Thumb-2 역어셈블(문자열·movw/movt 주석). dis.py x 주소.. : 참조·호출자 찾기"""
import sys,os,struct,pickle; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from capstone import *; import exe,numpy as np
D=exe.D; md=Cs(CS_ARCH_ARM,CS_MODE_THUMB); md.skipdata=True
def calls():
    if os.path.exists('calls.pkl'): return pickle.load(open('calls.pkl','rb'))
    s=np.frombuffer(D,'<u2',0x744000//2,0x1000).astype(np.int64); a,b=s[:-1],s[1:]
    R={}
    for nm,m in(('bl',0xD000),('blx',0xC000),('b.w',0x9000)):
        t=np.nonzero(((a&0xF800)==0xF000)&((b&0xD000)==m))[0]; h,l=a[t],b[t]
        S=h>>10&1; J1=l>>13&1; J2=l>>11&1; I1=1-(J1^S); I2=1-(J2^S)
        o=(S*-(1<<24))+(I1<<23)+(I2<<22)+((h&0x3ff)<<12)+((l&0x7ff)<<1)
        pc=0x81000000+t*2; tg=(pc+4+o) if nm!='blx' else ((pc+4)&~3)+(o&~3)
        for p,q in zip(pc.tolist(),tg.tolist()):
            if 0x81000000<=q<0x81750000: R.setdefault(q,[]).append((p,nm))
    pickle.dump(R,open('calls.pkl','wb')); return R
def dis(a,n=0x100):
    o=exe.off(a); hi={}
    for i in md.disasm(D[o:o+n],a):
        c=''
        if i.mnemonic=='movw':
            r,v=i.op_str.split(', #'); hi[r]=int(v,0)
        elif i.mnemonic=='movt':
            r,v=i.op_str.split(', #'); 
            if r in hi:
                x=int(v,0)<<16|hi[r]; c=hex(x); q=exe.off(x)
                if q:
                    s=D[q:q+40].split(b'\0')[0]
                    try: 
                        t=s.decode('cp932'); c+=' "'+t+'"' if len(s)>2 else ' ['+' '.join('%x'%w for w in struct.unpack_from('<4I',D,q))+']'
                    except Exception: c+=' ['+' '.join('%x'%w for w in struct.unpack_from('<4I',D,q))+']'
        print(f'{i.address:08x} {i.mnemonic:8s}{i.op_str}'+(' ; '+c if c else ''))
if __name__=='__main__':
    if sys.argv[1]=='x':
        R=pickle.load(open('movs.pkl','rb')); C=calls()
        for t in sys.argv[2:]:
            t=int(t,16); print(hex(t),'mov',[hex(a) for a,v,r in R if v==t],'call',[hex(p)+(':'+n if n!='bl' else '') for p,n in C.get(t,[])][:60],'word',[hex(x) for x in exe.ptrs().get(t|1,[])] if 0 else '')
    else: dis(int(sys.argv[1],16),int(sys.argv[2],16) if len(sys.argv)>2 else 0x100)
