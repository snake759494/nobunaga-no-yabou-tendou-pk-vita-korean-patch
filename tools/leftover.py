"""패치된 실행 파일에서 아직 참조되는 일본어 문자열 찾기"""
import sys,re,struct;sys.path.insert(0,'tools')
import ebuild,strs
d=bytearray(open('eboot.elf','rb').read()); ebuild.patch(d); strs.apply(d)
va=lambda o:o-0x1000+0x81000000 if o<0x8c8000 else o-0x8c8000+0x818C7000
ref={}
T=bytes(d[0x1000:0x741000]); mv={}
imm=lambda a,b:(a&0xf)<<12|(a>>10&1)<<11|(b>>12&7)<<8|b&0xff
for i in range(0,len(T)-4,2):
    a,b=struct.unpack_from('<HH',T,i)
    if b&0x8000: continue
    k=a&0xfbf0
    if k==0xf240: mv[b>>8&15]=(i,imm(a,b))
    elif k==0xf2c0:
        r=b>>8&15
        if r in mv and i-mv[r][0]<80: ref.setdefault(imm(a,b)<<16|mv[r][1],[]).append(0x81000000+mv[r][0])
for o in range(0x741000,len(d)-3,4):
    v=struct.unpack_from('<I',d,o)[0]
    if 0x81740000<=v<0x82300000: ref.setdefault(v,[]).append(va(o))
for l in open('_jp.txt',encoding='utf-8'):
    a,t=l.rstrip('\n').split('\t',1); a=int(a,16)
    if 0x809000<=a<0x82a000 and va(a) in ref: print(f'{va(a):x}',t,[hex(x) for x in ref[va(a)][:4]])
