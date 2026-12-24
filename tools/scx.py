"""시나리오(LWC 해제본) 문자열 칸 추출: 읽기(가나) 칸을 기준으로 이름칸·읽기칸·설명칸"""
import re,glob,collections
KANA=re.compile(rb'(?<=\0)(?:\x82[\x9f-\xf1]|\x83[\x40-\x96]|\x81[\x5b\x40]|[\x20\x2d])+(?=\0)')
def z(o,a,n=None):
    e=o.find(b'\0',a); return o[a:e]
def ok(b):
    try: t=b.decode('cp932')
    except: return None
    return t if t and all('\u2000'<=c<'\ue000' or c>'\uf900' or c in ' 0123456789+-%/().' or 'A'<=c<='z' for c in t) else None
def fld(o,a,n):
    b=o[a:a+n]; e=b.find(0)
    if e<=0 or any(b[e:]): return None
    return ok(b[:e])
def parse(o):
    """[(위치,칸크기,종류,원문,읽기)] 종류: S성 G이름 s성읽기 g이름읽기 N이름 R읽기 D설명"""
    R=[]; Y={m.start():m.group().decode('cp932') for m in KANA.finditer(o,0x1000,0x130000)}
    Y.update({m.start():m.group().decode('cp932') for m in KANA.finditer(o,0x2d0000,len(o))}); used=set()
    for q in sorted(Y):
        if q+19 in Y and q not in used:
            s=fld(o,q-22,11); g=fld(o,q-11,11)
            if s and g:
                R+=[(q-22,11,'S',s,Y[q]),(q-11,11,'G',g,Y[q+19]),(q,19,'s',Y[q],''),(q+19,19,'g',Y[q+19],'')]; used|={q,q+19}
    prev=0
    for q in sorted(Y):
        if q in used: continue
        c=[(len(t),d,t) for d in (15,13,11,9) if (t:=fld(o,q-d,d)) and not re.search('[A-Za-z0-9 ]',t)]
        if not c: c=[(len(t),d,t) for d in (15,13,11,9) if (t:=fld(o,q-d,d))]
        if not c: continue
        _,d,t=max(c); 
        R.append((q-d,d,'N',t,Y[q]))
        # 읽기칸 뒤 설명칸
        e=q+len(Y[q].encode('cp932')); k=e
        while o[k]==0 and k-q<40: k+=1
        rs=None
        if k-q in(19,21,23,25,27,18,20,22,24,26) and o[k]>=0x80:
            t=ok(z(o,k)); 
            if t and len(t)>=3: R.append((k,0,'D',t,'')); rs=k-q
        R.append((q,rs or 0,'R',Y[q],t if 0 else R[-1][3] if 0 else ''))
    return [r for r in R if r[2] not in "NR" or re.search("[\u3400-\u9fff々ァ-ヶ]",r[3]) or r[2]=="R"]
