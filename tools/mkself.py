"""ELF -> fSELF (원본 SELF의 앱 정보·제어 정보를 유지, 구간은 zlib 압축)"""
import struct,sys,zlib
def make(elf,orig):
    H=struct.unpack_from('<14Q',orig,0x10)
    app,eo,po,sv,ci,cs=H[5],H[6],H[7],H[10],H[11],H[12]
    n=struct.unpack_from('<H',elf,44)[0]; ph0=struct.unpack_from('<I',elf,28)[0]
    ph=[struct.unpack_from('<8I',elf,ph0+32*i) for i in range(n)]
    si=(po+32*n+15)&~15
    out=bytearray(0x1000); out[0x80:0x80+32]=orig[app:app+32]; out[eo:eo+52]=orig[eo:eo+52]
    out[po:po+32*n]=elf[ph0:ph0+32*n]
    sv2=si+32*n; out[sv2:sv2+16]=orig[sv:sv+16]
    c=b'';p=ci
    while p<ci+cs:
        t,s,m=struct.unpack_from('<IIQ',orig,p)
        if t in(5,6): c+=orig[p:p+8]+struct.pack('<Q',0)+orig[p+16:p+s] if t==6 else orig[p:p+8]+struct.pack('<Q',1)+orig[p+16:p+s]
        p+=s
    c2=sv2+16; out[c2:c2+len(c)]=c; assert c2+len(c)<=0x1000
    for i,q in enumerate(ph):
        b=zlib.compress(elf[q[1]:q[1]+q[4]],9); out+=b'\0'*(-len(out)%16)
        struct.pack_into('<4Q',out,si+32*i,len(out),len(b),2,2); out+=b
    struct.pack_into('<4sIHHI',out,0,b'SCE\0',3,0xC0,1,0x600)
    struct.pack_into('<14Q',out,0x10,0x1000,len(elf),len(out),0,4,0x80,eo,po,0,si,sv2,c2,len(c),0)
    return bytes(out)
if __name__=='__main__':
    o=make(open(sys.argv[1],'rb').read(),open('base/eboot.bin','rb').read()); open(sys.argv[2],'wb').write(o); print(len(o))
