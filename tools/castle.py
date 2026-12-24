import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from gm import *
import numpy as np
def base():
    b=0x83000000; d=r(b,0x600000) 
    if not d:
        d=b''.join(r(b+o,0x10000) or bytes(0x10000) for o in range(0,0x600000,0x10000))
    a=np.frombuffer(d,'<u4'); p=np.flatnonzero(a==0x81856838)*4+b
    q=[int(x) for x in p]; k=[x for i,x in enumerate(q) if i+1<len(q) and q[i+1]-x==344]
    return k+[k[-1]+344] if k else []
if __name__=='__main__':
    C=base(); print(len(C),hex(C[0]) if C else '')
    for i,c in enumerate(C):
        v=struct.unpack('<86I',r(c,344))
        if v[8]: print(i,hex(c),'병력',v[8],'말/철포',v[11:14],'사기',v[16],'끝',[hex(x) for x in v[60:70]])
