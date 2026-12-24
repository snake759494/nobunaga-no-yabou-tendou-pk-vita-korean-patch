"""한글 글리프를 2수준 한자 자리에 그려 넣고 유니코드 색인을 추가"""
import sys,os,struct,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import g1n,kr
from PIL import Image,ImageFont,ImageDraw
def build(src='font.g1n',ttf='../SeoulHangangB.ttf',size=28,base=23):
    b=g1n.load(src); c=g1n.cmap(b,0); F=ImageFont.truetype(ttf,size); pool=[]
    for l in [*range(0x98,0xA0),*range(0xE0,0xEB)]:
        for t in [*range(0x40,0x7F),*range(0x80,0xFD)]:
            if l==0x98 and t<0x9F: continue
            try: u=ord(bytes([l,t]).decode('cp932'))
            except UnicodeDecodeError: continue
            if c[u]: pool.append(int(c[u]))
    pool=list(dict.fromkeys(pool)); assert len(pool)>=len(kr.SYL)+7,(len(pool),len(kr.SYL))
    for i,ch in enumerate(kr.SYL):
        im=Image.new('L',(28,28)); ImageDraw.Draw(im).text((14,base),ch,font=F,fill=255,anchor='ms')
        g1n.put(b,0,pool[i],(np.array(im).astype(int)*15+127)//255); struct.pack_into('<H',b,g1n.T[0]+2*ord(ch),pool[i])
    for g,xs in ((39,(7,)),(34,(4,9))):   # 반각 따옴표: 원래는 점·빈칸이라 새로 그림
        im=Image.new('L',(14*8,28*8)); D=ImageDraw.Draw(im)
        for x in xs: D.polygon([(x*8-9,5*8),(x*8+9,5*8),(x*8+4,11*8+4),(x*8-4,11*8+4)],fill=255)
        g1n.put(b,1,g,(np.array(im.resize((14,28),Image.BOX)).astype(int)*15+127)//255)
    return bytes(b)
