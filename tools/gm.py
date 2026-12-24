"""게스트 메모리 읽고 쓰기"""
import sys,os,struct; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import mem,emu
G=0x400000000; h=mem.open_proc(int(open(emu.PIDFILE).read()))
r=lambda a,n: mem.read(h,G+a,n) or b''
u=lambda a: struct.unpack('<I',r(a,4))[0]
w=lambda a,v: mem.write(h,G+a,struct.pack('<I',v&0xffffffff))
def dump(a,n):
    d=r(a,n)
    for i in range(0,len(d)//16*16,16): print(hex(a+i),*['%08x'%v for v in struct.unpack_from('<4I',d,i)])
