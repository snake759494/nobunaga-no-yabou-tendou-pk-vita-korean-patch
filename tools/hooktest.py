import sys,struct; sys.path.insert(0,'tools'); sys.path.insert(0,'tools/pylib'); import kr,hook
from unicorn import *; from unicorn.arm_const import *
def run(s,dbg=0):
    A=0x818c6000; u=Uc(UC_ARCH_ARM,UC_MODE_THUMB); u.ctl_set_cpu_model(UC_CPU_ARM_CORTEX_A9)
    u.mem_map(A,0x1000); u.mem_map(0x8182a000,0x10000); u.mem_map(0x90000000,0x10000)
    u.mem_write(A,hook.code(A,A+0x800,0x8182a224)); u.mem_write(A+0x800,hook.table()); u.mem_write(0x8182a224,TAB)
    u.mem_write(0x90000000,s+b'\0'); u.reg_write(UC_ARM_REG_SP,0x9000f000); u.reg_write(UC_ARM_REG_R0,0x90000000); u.reg_write(UC_ARM_REG_LR,0x90008001)
    u.emu_start(A|1,0x90008000,count=100000); n=u.reg_read(UC_ARM_REG_R0); r=bytes(u.mem_read(0x90000000,200)).split(b'\0')[0]; assert n==len(r),(n,len(r)); return r
def patch_tab(tab):
    t=bytearray(tab)
    for c,k in kr.ENC.items(): struct.pack_into('<H',t,2*kr.uni(k),ord(c))
    for j,k in kr.JC.items(): struct.pack_into('<H',t,2*kr.uni(k),ord({'(으)':'으','(이)':'이','(아)':'아'}.get(j,j[0])))
    return bytes(t)
d=open('eboot.elf','rb').read(); TAB=patch_tab(d[0x82b224:0x82b224+0x5800])
def dec(b):
    o='';i=0
    while i<len(b):
        c=b[i]
        if 0x81<=c<=0x9f or c>=0xe0:
            k=c<<8|b[i+1]; o+=kr.DEC.get(k) or b[i:i+2].decode('cp932'); i+=2
        else: o+=chr(c); i+=1
    return o
if __name__=='__main__':
    for s in ['노부나가은(는) 신겐을(를) \\c5가쓰요리\\c0와(과)','신겐(으)로 겐신(이)다 노부나가(이)다 나루(으)로 서울(으)로','신겐(아)야 노부나가(아)야','「신겐」은(는) 3이(가) 2이(가) 겐신 공(이)여','오다 가문과(와)','은(는)','A은(는) 바']:
        print(s,'→',dec(run(kr.enc(s))))
