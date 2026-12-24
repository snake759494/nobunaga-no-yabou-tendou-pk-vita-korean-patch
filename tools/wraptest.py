"""줄바꿈 훅 모의 실행: 도움말(폭32) 전 문장에서 넘치는 줄 찾기"""
import sys,struct,json; sys.path.insert(0,'tools'); sys.path.insert(0,'tools/pylib'); import kr,hook,mbuild
from hooktest import dec
from unicorn import *; from unicorn.arm_const import *
A=0x818c6000; u=Uc(UC_ARCH_ARM,UC_MODE_THUMB); u.ctl_set_cpu_model(UC_CPU_ARM_CORTEX_A9)
for a,n in((A,0x1000),(0x813e8000,0x1000),(0x90000000,0x20000)): u.mem_map(a,n)
C=hook.wrap(A); u.mem_write(A,C)
# 원래 함수 대신: r0→r1 베끼기
u.mem_write(0x813e82b8,bytes(hook.Ks(hook.KS_ARCH_ARM,hook.KS_MODE_THUMB).asm("l:\nldrb r2,[r0],#1\nstrb r2,[r1],#1\ncmp r2,#0\nbne l\nbx lr",0x813e82b8)[0]))
def run(s,W=32):
    u.mem_write(0x90000000,s+b'\0'); R=[UC_ARM_REG_R4,UC_ARM_REG_R5,UC_ARM_REG_R6,UC_ARM_REG_R7,UC_ARM_REG_R8,UC_ARM_REG_R9,UC_ARM_REG_R10,UC_ARM_REG_R11]
    for i,r in enumerate(R): u.reg_write(r,0x1000+i)
    for r,v in((UC_ARM_REG_SP,0x9001f004),(UC_ARM_REG_R0,0x90000000),(UC_ARM_REG_R1,0x90004000),(UC_ARM_REG_R2,W),(UC_ARM_REG_LR,0x90008001)): u.reg_write(r,v)
    u.emu_start(A|1,0x90008000,count=900000); assert u.reg_read(UC_ARM_REG_SP)==0x9001f004 and [u.reg_read(r) for r in R]==[0x1000+i for i in range(8)]
    assert bytes(u.mem_read(0x90000000,len(s)))==s
    return bytes(u.mem_read(0x90004000,len(s)+1)).split(b'\0')[0]
import re
vis=lambda b:len(re.sub(rb'\\c\d',b'',b))
if __name__=='__main__':
    T=mbuild.trans(); src=json.load(open('tr/src.json',encoding='utf-8')); n=0; bad=[]; ex=[]
    H=set()
    for i in src: 
        i=int(i)
        if 1: H.add(i)
    for i in sorted(H):
        t=T.get(src[str(i)]); 
        if not t: continue
        b=kr.enc(t,[]).replace(b'\\n',b'\n'); r=run(b); assert len(r)==len(b)
        n+=1
        for l in r.split(b'\n'):
            if vis(l)>32: bad.append((i,vis(l),dec(l)))
        if i==12015: ex=dec(r)
    bad=[x for x in bad if max(vis(l.encode('cp932','replace')) for l in src[str(x[0])].split('\\n'))>56]
    print(n,'문장, 넘침',len(bad)); [print(*b) for b in bad[:80]]; print(ex)
