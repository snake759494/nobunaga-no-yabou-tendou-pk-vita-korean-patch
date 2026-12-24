"""시나리오 문자열 칸: 읽기(가나) 칸 위치에서 역추적. fields(o)-> [(오프셋,칸바이트,종류,원문,읽기)]"""
import re
KS=re.compile(rb'(?<=\0)(?:(?:\x82[\x9f-\xf1])|(?:\x83[\x40-\x96])|(?:\x81[\x5b\x40]))+(?=\0)')
def sj(b):
    try: t=b.decode('cp932')
    except: return None
    return t if t and all(ord(c)>=0x3000 or c in '0123456789' for c in t) else None
def fld(o,a,n):
    b=o[a:a+n]; e=b.find(b'\0')
    if e<=0 or any(b[e:]): return None
    return sj(b[:e])
def persons(o,lim=0x130000):
    R=[]; Y={m.start():m.group().decode('cp932') for m in KS.finditer(o,0,lim)}
    for q in Y:
        if q+19 in Y:
            s=fld(o,q-22,11); g=fld(o,q-11,11)
            if s and g: R.append((q-22,s,g,Y[q],Y[q+19]))
    return R
def named(o,used,lim=len(b'')or 0x3100000):
    """(이름칸 d바이트)(읽기칸) 쌍"""
    R=[]
    for m in KS.finditer(o,0,lim):
        q=m.start()
        if q in used: continue
        for d in (15,13,11,9,22):
            t=fld(o,q-d,d)
            if t: R.append((q-d,d,t,m.group().decode('cp932'))); break
    return R
