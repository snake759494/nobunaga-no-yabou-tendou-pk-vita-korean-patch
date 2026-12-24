"""dis.py 시작 끝 : eboot.elf Thumb 역어셈블"""
import sys; sys.path.insert(0,'tools')
from capstone import *
D=open('eboot.elf','rb').read()
def off(a): return a-0x81000000+0x1000 if a<0x818C7000 else a-0x818C7000+0x8c8000
def dis(a,b):
    M=Cs(CS_ARCH_ARM,CS_MODE_THUMB); M.skipdata=True
    return list(M.disasm(D[off(a):off(b)],a))
if __name__=='__main__':
    for i in dis(int(sys.argv[1],16),int(sys.argv[2],16)): print(f'{i.address:08x} {i.mnemonic} {i.op_str}')
