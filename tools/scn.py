"""빌드된 msg의 스크립트·본문 읽기. python scn.py 번호.. | 검색 낱말"""
import sys,re,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import msg,scr,kr
G=H+'/../v3kpref/ux0/app/PCSG00112/msg'; msg.D=G
S=scr.allscr(); K={}
UN={v.to_bytes(2,'big'):k for k,v in kr.ENC.items()}; J={}
try: J={v.to_bytes(2,'big') if isinstance(v,int) else v:k for k,v in kr.JOSA.items()}
except Exception: pass
def dec(d):
    o='';i=0
    while i<len(d):
        if d[i]>=0x81 and not 0xa0<=d[i]<=0xdf: c=d[i:i+2]; o+=UN.get(c) or J.get(c) or (c.decode('cp932') if _ok(c) else '<%s>'%c.hex()); i+=2
        else: o+=chr(d[i]); i+=1
    return o
def _ok(c):
    try: c.decode('cp932'); return 1
    except UnicodeError: return 0
for f in msg.FILES:
    _,b,s,_,_=msg.load(f,G)
    for i,x in enumerate(s): K[b+i]=dec(x)
def text(n):
    o=[]
    for x in S[n][1]:
        m=re.search(rb'MSG(\d+)',x)
        if m: o.append(K.get(int(m[1]),'?'))
        elif x[:2]==b'&,': o.append('{'+x[2:].decode()+'}')
        elif x[:1]==b'(' and x[2:]!=b'Fnc000': o.append('['+x[2:].decode()+']')
    return ''.join(o)
if __name__=='__main__':
    for a in sys.argv[1:]:
        if a.isdigit(): print('==',a,S[int(a)][0],len(S[int(a)][1]),'\n  ',text(int(a))[:1500])
        else:
            z=[n for n in S if a in text(n)]; print(a,len(z),z[:40])
