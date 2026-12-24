import struct,zlib,sys
def elf(p):
    d=open(p,'rb').read()
    h=struct.unpack_from('<4sIHHIQQQQQQQQQ',d)
    self_off,appinfo,elfoff,phoff,shoff,segoff=struct.unpack_from('<QQQQQQ',d,0x30)[0:6]
    return d
if __name__=='__main__':
    d=open(sys.argv[1],'rb').read()
    print(struct.unpack_from('<4sIBBHI',d)); q=struct.unpack_from('<15Q',d,0x10); print([hex(x) for x in q])
    eo=q[6] if len(q)>6 else 0
    for i in range(0x30,0xA0,8): print(hex(i),hex(struct.unpack_from('<Q',d,i)[0]))
