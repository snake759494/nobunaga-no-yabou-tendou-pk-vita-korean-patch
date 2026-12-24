"""LINK 아카이브와 zlib 블록 압축(0x80 정렬)"""
import struct,os,zlib
M=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','base/media')
def ents(d):
    n=struct.unpack_from('<I',d,4)[0]
    return [struct.unpack_from('<4I',d,16+16*i) for i in range(n)]
def unz(b):
    n,u=struct.unpack_from('<2I',b); cs=struct.unpack_from('<%dI'%n,b,8); p=(8+4*n+127)//128*128; o=bytearray()
    for c in cs:
        if b[p+4:p+6]!=b"\x78\xda": o+=b[p:p+c]; p=(p+c+127)//128*128; continue
        o+=zlib.decompress(b[p+4:p+c]); p=(p+c+127)//128*128
    assert len(o)==u,(len(o),u); return bytes(o)
def get(d,i):
    o,s,u,k=ents(d)[i]; b=d[o:o+s]; return unz(b) if k else b
def arc(name): return open(f'{M}/graphres_{name}.bin','rb').read()
def pack(b,ch=0x10000):
    n=(len(b)+ch-1)//ch; cs=[]; body=bytearray()
    for i in range(n):
        z=zlib.compress(b[i*ch:(i+1)*ch],9); z=struct.pack('<I',len(z))+z; cs.append(len(z)); body+=z.ljust(-(-len(z)//128)*128,b'\0')
    h=struct.pack('<2I%dI'%n,n,len(b),*cs); return h.ljust(-(-len(h)//128)*128,b'\0')+bytes(body)
def put(d,items):
    """items={번호:해제자료} → 새 아카이브(제자리에 들어가면 제자리, 아니면 끝에 덧붙임)"""
    d=bytearray(d)
    for i,b in items.items():
        o,s,u,k=ents(d)[i]; z=pack(b) if k else b
        if len(z)<=s: d[o:o+len(z)]=z
        else: d+=b'\0'*(-len(d)%4); o=len(d); d+=z
        struct.pack_into('<4I',d,16+16*i,o,len(z),len(b),k)
    return bytes(d)
