import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from castle import *
C=[c for c in base() if u(c+32)]; me=u(C[-1]+256) if len(sys.argv)<2 else int(sys.argv[1],16)
for c in C:
    if u(c+256)==me: w(c+32,60000)
    else: w(c+32,500); w(c+64,20)
print(len(C),hex(me))
w(me+0x48,900000); w(me+0x4c,900000)
