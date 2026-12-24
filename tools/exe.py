"""eboot.elf 문자열·포인터 추출"""
import struct,re,collections,numpy as np
SEG=[(0x81000000,0x1000,0x8C6720),(0x818C7000,0x8c8000,0x43e7c)]
D=open('eboot.elf','rb').read()
def off(a):
    for v,o,s in SEG:
        if v<=a<v+s: return a-v+o
def cstr(a):
    o=off(a); e=D.index(b'\0',o); return D[o:e]
def ptrs():
    R=collections.defaultdict(list)
    for v,o,s in SEG:
        w=np.frombuffer(D,'<u4',s//4,o); h=np.nonzero((w>=0x81800000)&(w<0x818C6720))[0]
        for i in h: R[int(w[i])].append(v+int(i)*4)
    return R
