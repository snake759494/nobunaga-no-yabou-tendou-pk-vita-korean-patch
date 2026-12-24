"""목록 칸 기록 뽑기: {주소: (정렬,폭,제목)} — 실행 중 메모리에서"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from gm import *
import numpy as np, kr
UN={v.to_bytes(2,"big"):k for k,v in kr.ENC.items()}
def S(p):
    d=r(p,40); d=d[:d.index(0)] if 0 in d else d; o='';i=0
    while i<len(d):
        if d[i]>=0x81: c=d[i:i+2]; o+=UN.get(c) or c.decode('cp932','replace'); i+=2
        else: o+=chr(d[i]); i+=1
    return o
def load():
    b=0x818C7000; d=b''.join(r(b+o,0x10000) or bytes(0x10000) for o in range(0,0x960000,0x10000)); a=np.frombuffer(d,'<u4')
    m=(a[2:-18]>=0x81800000)&(a[2:-18]<0x818c7000)&(a[1:-19]>=20)&(a[1:-19]<=400)&(a[:-20]<=16)&(a[3:-17]>=0x81900000)&(a[3:-17]<0x81920000)&(a[4:-16]>=0x81000000)&(a[4:-16]<0x81800000)
    return a,b,{b+4*int(i):(int(a[i]),int(a[i+1]),S(int(a[i+2]))) for i in np.flatnonzero(m)}
