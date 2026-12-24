"""역변환 훅 모의 실행: 한글 전부와 한자 몇 개가 원래 코드로 돌아오는지"""
import sys;sys.path.insert(0,'tools')
from unicorn import *; from unicorn.arm_const import *
import ebuild as e,kr
d=bytearray(open('eboot.elf','rb').read()); e.patch(d)
u=Uc(UC_ARCH_ARM,UC_MODE_THUMB); u.ctl_set_cpu_model(UC_CPU_ARM_CORTEX_A9) if hasattr(u,'ctl_set_cpu_model') else 0
u.mem_map(0x81000000,0x900000); u.mem_write(0x81000000,bytes(d[0x1000:0x8c8000])); u.mem_map(0x10000000,0x10000)
def f(c):
    u.reg_write(UC_ARM_REG_R0,c); u.reg_write(UC_ARM_REG_SP,0x10008000); u.reg_write(UC_ARM_REG_LR,0x10000001); u.emu_start(0x8159d2e5,0x10000000,0,20000); assert u.reg_read(UC_ARM_REG_SP)==0x10008000; return u.reg_read(UC_ARM_REG_R0)
bad=0
for c,k in kr.ENC.items():
    i=kr.uni(k); bad+=f(ord(c))!=(0x4000|(i//94+1)<<7|(i%94+1))
print('한글',len(kr.ENC),'어긋남',bad,'없는 글자',hex(f(0xac02)),'옛 표',hex(f(0xa1)),hex(f(0xb0)),hex(f(0xb1)))
