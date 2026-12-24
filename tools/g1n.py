import struct,numpy as np
T=[0xb2c,0x3852c,0x5912c]; AT=495940
def load(p='font.g1n'):
    return bytearray(open(p,'rb').read())
def cmap(b,k): return np.frombuffer(bytes(b[T[k]:T[k]+0x20000]),'<u2').astype(int)
def info(b,k,g):
    q=T[k]+0x20000+12*g; return list(b[q:q+8])+[struct.unpack_from('<I',b,q+8)[0]]
def glyph(b,k,g):
    w,h,*_,o=info(b,k,g); rb=(w+1)//2
    a=np.frombuffer(bytes(b[AT+o:AT+o+rb*h]),'u1').reshape(h,rb)
    return np.stack([a>>4,a&15],2).reshape(h,-1)[:,:w]
def put(b,k,g,a):
    w,h,*_,o=info(b,k,g); rb=(w+1)//2; x=np.zeros((h,rb*2),'u1'); x[:a.shape[0],:a.shape[1]]=a
    b[AT+o:AT+o+rb*h]=((x[:,::2]<<4)|x[:,1::2]).astype('u1').tobytes()
