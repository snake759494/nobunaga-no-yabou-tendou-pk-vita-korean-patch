"""코에이 LWC(LS11 계열) 압축: 'LWC\\x1a',원크기,압축크기,사전256,감마부호 비트열"""
import struct
def dec(b,limit=None):
    assert b[:4]==b'LWC\x1a'; u,c=struct.unpack_from('<2I',b,4); tb=b[12:268]; src=b[268:268+c]
    bits=bin(int.from_bytes(b'\1'+src,'big'))[3:]; p=0; out=bytearray(); lim=min(u,limit or u); find=bits.find
    def code():
        nonlocal p
        z=find('0',p); l=z-p+1; v=int(bits[p:z+1],2)+int(bits[z+1:z+1+l],2); p=z+1+l; return v
    while len(out)<lim:
        c=code()
        if c<256: out.append(tb[c])
        else:
            o=c-256; n=code()+3
            if o==0: raise ValueError('off0',len(out))
            s=len(out)-o
            if o>=n: out+=out[s:s+n]
            else:
                for i in range(n): out.append(out[s+i])
    return bytes(out)
