"""가나 읽기 → 한글(외래어 표기법). 어두 か·た행은 예사소리, 장음 생략"""
import re
V='아이우에오'
B={}
def row(k,h):
    for a,b in zip(k,h): B[a]=b
row('あいうえお','아이우에오');row('かきくけこ','카키쿠케코');row('がぎぐげご','가기구게고');row('さしすせそ','사시스세소');row('ざじずぜぞ','자지즈제조')
row('たちつてと','타치쓰테토');row('だぢづでど','다지즈데도');row('なにぬねの','나니누네노');row('はひふへほ','하히후헤호');row('ばびぶべぼ','바비부베보')
row('ぱぴぷぺぽ','파피푸페포');row('まみむめも','마미무메모');row('やゆよ','야유요');row('らりるれろ','라리루레로');row('わゐゑを','와이에오');row('ぁぃぅぇぉ','아이우에오'); B['ゔ']='부'
Y={'き':'캬큐쿄','ぎ':'갸규교','し':'샤슈쇼','じ':'자주조','ち':'차추초','ぢ':'자주조','に':'냐뉴뇨','ひ':'햐휴효','び':'뱌뷰뵤','ぴ':'퍄퓨표','み':'먀뮤묘','り':'랴류료'}
I={'카':'가','키':'기','쿠':'구','케':'게','코':'고','타':'다','치':'지','테':'데','토':'도','캬':'갸','큐':'규','쿄':'교','차':'자','추':'주','초':'조'}
def vow(h): return (ord(h)-0xac00)//28%21
def conv(s,split=()):
    s=''.join(chr(ord(c)-0x60) if '\u30a1'<=c<='\u30f4' else c for c in s); o=[]; i=0; brk=False
    while i<len(s):
        c=s[i]
        if c=="'": brk=True; i+=1; continue
        n=s[i+1] if i+1<len(s) else ''
        if c in Y and n and n in 'ゃゅょ': h=Y[c]['ゃゅょ'.index(n)]; i+=2
        elif c=='ん':
            if o and (ord(o[-1])-0xac00)%28==0: o[-1]=chr(ord(o[-1])+4)
            i+=1; continue
        elif c=='っ':
            if o and (ord(o[-1])-0xac00)%28==0: o[-1]=chr(ord(o[-1])+19)
            i+=1; continue
        elif c=='ー': i+=1; continue
        elif c in B: h=B[c]; i+=1
        else: o.append(c); i+=1; continue
        if o and '가'<=o[-1]<='힣' and (ord(o[-1])-0xac00)%28==0 and not brk:
            pv=vow(o[-1])
            if c=='う' and n!='ん' and pv in(8,12,13,17): continue      # おう/うう/ゆう 장음
            if c=='お' and pv in(8,12) : continue           # おお
        brk=False
        if not o and h in I: h=I[h]
        o.append(h)
    return ''.join(o)
SP=[(x.replace("'",''),x) for x in """いの'うえ おの'うえ やまの'うち ほうじょう'うじ がもう'うじ みょう'う にの'うじ えしの'うのはな おお'うら おお'うち はる'うじ みつ'うじ かず'うじ とやの'お きよ'おき とも'おき いの'お そう'おん みぞ'お も'おか かつ'うら とよ'おか ねこ'お ひご'おかもと みみ'おおい あらぶ'うま いと'おどし いろ'おどし うた'のしょ じゅつ'うた しょうどう'おう""".split()]
FIX={'すうでん':'스덴','うえすぎ':'우에스기'}
def name(y):
    if y in FIX: return FIX[y]
    for a,b in SP: y=y.replace(a,b)
    return conv(y)
if __name__=='__main__':
    for w in 'おだ のぶなが とよとみ ひでよし たけだ しんげん うえすぎ けんしん もうり もとなり とくがわ いえやす ちょうそかべ もとちか ほっとり はっとり しまづ よしひろ さいとう どうさん ほうじょう そううん まつながひさひで つつい じゅんけい おおともそうりん きっかわ くろだ かんべえ いのうえ つがる'.split(): print(w,name(w),end=' / ')
