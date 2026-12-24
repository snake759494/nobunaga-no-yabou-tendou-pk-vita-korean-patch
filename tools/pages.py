"""스크립트를 화면 단위 문장으로 재구성: [(스크립트,화자,[토큰])], 토큰=int(MSG) 또는 '{spk1.003}'"""
import sys,os,re,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from scr import *
def pages():
    S=allscr(); P=[]
    for k in sorted(S):
        o=S[k][1]; cur=[]; who=''; prev=b''
        for i,x in enumerate(o):
            if x[:2]==b'&,':
                a=x[2:].decode()
                cur.append(int(a[3:]) if a.startswith('MSG') else '{'+a.replace('Fnc','')+'}')
            elif x==b'(,Fnc004' and prev[:2]==b'*,': cur.append('{@%s}'%prev[2:].decode())
            elif x==b'(,Fnc013' and prev[:2]==b',,': 
                if cur: P.append((k,who,cur)); cur=[]
                who=prev[2:].decode()
            elif x==b'(,Fnc016': who='N'
            elif x==b'(,Fnc000':
                if cur: P.append((k,who,cur)); cur=[]
            elif x==b'(,Fnc012': who='?'
            elif x[:2] in(b'\x19,',b'\x16,') and cur: cur.append('<분기>')
            prev=x
        if cur: P.append((k,who,cur))
    return [p for p in P if any(isinstance(t,int) or t[:2] not in('{@','<분') for t in p[2])]
if __name__=='__main__':
    P=pages(); M=strings(); T=lambda p:''.join(M[t].decode('cp932','replace') if isinstance(t,int) else t for t in p[2])
    u=collections.OrderedDict(); 
    for p in P: u.setdefault(T(p),[]).append(p)
    print('화면',len(P),'고유',len(u),'고유글자',sum(len(re.sub(r'\{.*?\}|\\n','',t)) for t in u))
    seen={t for p in P for t in p[2] if isinstance(t,int)}; print('안쓰인 MSG',len(set(M)-seen)); 
    print('분기 섞인 화면',sum('<분기>' in t for t in u))
    print('최대 토큰',max(len(p[2]) for p in P))
    import itertools; ks=list(u); 
    for lo in range(0,len(ks),len(ks)//45): print(u[ks[lo]][0][:2],len(u[ks[lo]]),ks[lo][:170])
    for k in ks: 
        if '<분기>' in k: print(k[:200]); break
