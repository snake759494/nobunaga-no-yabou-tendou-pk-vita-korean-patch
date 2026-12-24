"""한글 ↔ SJIS 배정: KS X 1001 순서 + 추가 음절. 2수준 한자 코드(둘째 바이트 ≥0x80)를 사용"""
import re,os,json
H=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
KS=[bytes([a,b]).decode('euc-kr') for a in range(0xB0,0xC9) for b in range(0xA1,0xFF)]
EXTRA=list('뤠쭤쥰튬됬뜀췹퀭슌믐홧훠윈괜겋믄뷀쌘뺌샥슝펫쯧톈뮌쉔'); EXTRA=[c for c in dict.fromkeys(EXTRA) if c not in KS]
_x=H+'/tr/extra.json'
if os.path.exists(_x): EXTRA+=[c for c in json.load(open(_x,encoding='utf-8')) if c not in EXTRA and c not in KS]
CODES=[l<<8|t for l in [*range(0x99,0xA0),*range(0xE0,0xEA)] for t in range(0x80,0xFD)]+[0x9800|t for t in range(0x9F,0xFD)]+[0xEA00|t for t in range(0x80,0xA5)]+[l<<8|t for l in(0x97,0x96,0x95) for t in range(0x80,0xFD)]
SYL=KS+EXTRA; ENC={c:CODES[i] for i,c in enumerate(SYL)}; DEC={v:k for k,v in ENC.items()}
# 조사 표식: (받침 있음, 받침 없음)
JOSA=[('은(는)','은','는'),('이(가)','이','가'),('을(를)','을','를'),('과(와)','과','와'),('(으)','으',None),('(이)','이',None),('(아)','아','')]
JC={j[0]:0x8881+i for i,j in enumerate(JOSA)}
def norm(s):
    s=s.replace('(아)야','아(야)'); 
    return s
def enc(s,bad=None):
    s=s.replace('은(는)','\ue000').replace('이(가)','\ue001').replace('을(를)','\ue002').replace('과(와)','\ue003').replace('와(과)','\ue003').replace('는(은)','\ue000').replace('가(이)','\ue001').replace('를(을)','\ue002')
    s=re.sub(r'\(으\)(?=[가-힣])','\ue004',s); s=re.sub(r'\(이\)(?=[가-힣])','\ue005',s); s=re.sub(r'\(아\)야','\ue006',s); s=re.sub(r'아\(야\)','\ue006',s)
    o=bytearray()
    for c in s:
        if c in ENC: o+=ENC[c].to_bytes(2,'big')
        elif '\ue000'<=c<='\ue006': o+=(0x8881+ord(c)-0xe000).to_bytes(2,'big')
        else:
            try: o+={'—':'―','–':'-','~':'~','·':'・','’':"'",'‘':"'",'∼':'~','～':'～'}.get(c,c).encode('cp932')
            except UnicodeEncodeError:
                if bad is not None: bad.append(c)
                o+=b'?'
    return bytes(o)
def uni(code):
    """게임 변환표에서의 원래 위치 인덱스"""
    l,t=code>>8,code&255; return (l-(0x81 if l<=0x9f else 0xc1))*0xbc+t-(0x40 if t<=0x7e else 0x41)
