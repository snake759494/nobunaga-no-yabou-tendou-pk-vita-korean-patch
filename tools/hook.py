"""조사 선택 훅(Thumb-2): r0=문자열 → 표식 코드를 앞 글자 받침에 맞게 제자리 치환, r0=길이"""
from keystone import *
import struct,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import kr
def code(at,tab,uni):
    src=f"""
    push {{r4-r7,lr}}
    push {{r8,r9,r10}}
    mov r3,r0
    mov r4,r0
    mov r5,r0
    movs r6,#0
    movw r8,#{uni&0xffff}
    movt r8,#{uni>>16}
    movw r9,#{tab&0xffff}
    movt r9,#{tab>>16}
loop:
    ldrb r1,[r4]
    cmp r1,#0
    beq fin
    cmp r1,#0x81
    blt.w ascii
    cmp r1,#0x9f
    ble two
    cmp r1,#0xe0
    blt.w ascii
    cmp r1,#0xfc
    bgt.w ascii
two:
    ldrb r2,[r4,#1]
    cmp r2,#0
    beq fin
    adds r4,#2
    orr r7,r2,r1,lsl #8
    subw r0,r7,#0x881
    sub r0,r0,#0x8000
    cmp r0,#7
    bhs emit
    add r0,r9,r0,lsl #2
    cmp r6,#0
    beq nojong
    cmp r6,#2
    bne jong
    ldrh r7,[r0]
    movw r2,#{kr.ENC['으']}
    cmp r7,r2
    beq loop
jong:
    ldrh r7,[r0]
    b chk
nojong:
    ldrh r7,[r0,#2]
chk:
    cmp r7,#0
    beq loop
emit:
    lsrs r1,r7,#8
    strb r1,[r5]
    strb r7,[r5,#1]
    adds r5,#2
    uxtb r2,r7
    cmp r1,#0x9f
    ite gt
    subgt r1,#0xc1
    suble r1,#0x81
    cmp r2,#0x7e
    ite gt
    subgt r2,#0x41
    suble r2,#0x40
    movs r0,#0xbc
    mla r1,r1,r0,r2
    ldrh r0,[r8,r1,lsl #1]
    sub r1,r0,#0xac00
    movw r2,#11172
    cmp r1,r2
    bhs sym
    movs r2,#28
    movw r0,#37450
    mul r0,r1,r0
    lsrs r0,r0,#20
    mls r1,r0,r2,r1
    movs r6,#0
    cmp r1,#0
    beq loop
    movs r6,#1
    cmp r1,#8
    bne loop
    movs r6,#2
    b loop
sym:
    movw r1,#0x3008
    subs r0,r0,r1
    cmp r0,#10
    blo loop
    movs r6,#0
    b loop
ascii:
    adds r4,#1
    strb r1,[r5]
    adds r5,#1
    cmp r1,#0x5c
    bne notesc
    ldrb r2,[r4]
    cmp r2,#0x63
    bne notesc
    ldrb r7,[r4,#1]
    cmp r7,#0
    beq loop
    strb r2,[r5]
    strb r7,[r5,#1]
    adds r4,#2
    adds r5,#2
    b loop
notesc:
    cmp r1,#0x30
    blt punct
    cmp r1,#0x39
    bgt punct
    subs r1,#0x30
    add r2,r9,#28
    ldrb r6,[r2,r1]
    b loop
punct:
    cmp r1,#0x29
    beq loop
    cmp r1,#0x22
    beq loop
    cmp r1,#0x27
    beq loop
    movs r6,#0
    b loop
fin:
    movs r0,#0
    strb r0,[r5]
    subs r0,r5,r3
    pop {{r8,r9,r10}}
    pop {{r4-r7,pc}}
"""
    ks=Ks(KS_ARCH_ARM,KS_MODE_THUMB); e,_=ks.asm(src,at); return bytes(e)
def table():
    e=lambda c:kr.ENC[c] if c else 0
    t=b''.join(struct.pack('<2H',e(a),e('야') if n=='(아)' else e(b)) for n,a,b in kr.JOSA)
    # (아)야: 받침 있으면 '아'(+야 자리), 없으면 '야' → 표식이 '야'까지 포함
    return t+bytes([1,2,0,1,0,0,1,2,2,0])+b'\0\0'
def pre(at,hook):
    """글자가 하나씩 나타나는 글(0x810c8d40)의 앞처리: 글자 조각을 만들기 전에 r5=글의 조사 표식을 바꿈. 원래 명령 ldrsb r0,[r5]를 대신함"""
    ks=Ks(KS_ARCH_ARM,KS_MODE_THUMB); e,_=ks.asm(f"push {{r1,r2,r3,lr}}; mov r0,r5; bl #{hook}; ldrsb.w r0,[r5]; pop {{r1,r2,r3,pc}}",at); return bytes(e)
def bl(at,to):
    ks=Ks(KS_ARCH_ARM,KS_MODE_THUMB); e,_=ks.asm(f'bl #{to}',at); return bytes(e)
def wrap(at,orig=0x813e82b8):
    """자동 줄바꿈 앞처리: r0=글 r1=결과 r2=폭 r3=링크. 글을 스택에 베껴 폭을 넘는 줄의 마지막 띄어쓰기를 줄바꿈으로 바꾼 뒤 원래 함수를 부름"""
    src=f"""
    push {{r4-r11,lr}}
    mov r11,sp
    mov r4,r0
    mov r5,r1
    mov r6,r2
    mov r7,r3
    cmp r0,#0
    beq call
    movs r1,#0
len:
    ldrb r2,[r4,r1]
    adds r1,#1
    cmp r2,#0
    bne len
    add r2,r1,#15
    bic r2,r2,#7
    sub sp,sp,r2
    bic r3,r11,#7
    subs r3,r3,r2
    mov sp,r3
    mov r8,sp
    movs r2,#0
cpy:
    ldrb r3,[r4,r2]
    strb r3,[r8,r2]
    adds r2,#1
    cmp r2,r1
    blt cpy
    mov r0,r8
    mov r1,r8
    movs r2,#0
    movs r9,#0
    movs r10,#0
loop:
    ldrb r3,[r1]
    cmp r3,#0
    beq call
    cmp r3,#0x0a
    beq nl
    cmp r3,#0x0d
    beq nl
    cmp r3,#0x5c
    bne notc
    ldrb r12,[r1,#1]
    cmp r12,#0x63
    bne notc
    ldrb r12,[r1,#2]
    cmp r12,#0
    beq notc
    adds r1,#3
    b loop
nl:
    adds r1,#1
    movs r2,#0
    movs r9,#0
    b loop
notc:
    movs r4,#1
    cmp r3,#0x81
    blt meas
    cmp r3,#0x9f
    ble dbl
    cmp r3,#0xe0
    blt meas
    cmp r3,#0xfc
    bgt meas
dbl:
    ldrb r12,[r1,#1]
    cmp r12,#0
    beq call
    movs r4,#2
meas:
    cmp r3,#0x20
    bne nsp
    cmp r2,r6
    blt sp1
    movs r3,#0x0a
    strb r3,[r1]
    b nl
sp1:
    mov r9,r1
    add r2,r2,#1
    mov r10,r2
    adds r1,#1
    b loop
nsp:
    add r3,r2,r4
    cmp r3,r6
    ble ok
    cmp r9,#0
    beq ok
    movs r12,#0x0a
    strb r12,[r9]
    sub r3,r3,r10
    movs r9,#0
ok:
    mov r2,r3
    add r1,r1,r4
    b loop
call:
    mov r1,r5
    mov r2,r6
    mov r3,r7
    bl #{orig}
    mov sp,r11
    pop {{r4-r11,pc}}
"""
    k=Ks(KS_ARCH_ARM,KS_MODE_THUMB); c,_=k.asm(src,at); return bytes(c)
def fit(at,keep=(0x81518ae8,0x813d7f6c),head=0x814efa3e):
    """성명 얻기(0x812a14b0) 대체: 초상화 이름표(keep)는 성·이름을 띄우고, 상단바(head)는 12바이트를 넘으면 붙임.
    그 밖의 14바이트 초과는 만드는 곳(squeeze)에서 이미 붙여 둠"""
    cmp=''.join(f"movw r2,#{(k|1)&0xffff}\nmovt r2,#{k>>16}\ncmp r1,r2\nbeq keep\n" for k in keep)
    src=f"""
    push {{r4,r5,r6,lr}}
    mov r5,r0
    ldr r1,[r0]
    ldr r1,[r1,#0x1c]
    blx r1
    cmp r0,#0
    beq out
    ldr r1,[sp,#12]
{cmp}
    movw r2,#{(head|1)&0xffff}
    movt r2,#{head>>16}
    cmp r1,r2
    bne out
    movs r4,#12
{SQ}
    b out
keep:
    adds r5,#4
    movs r1,#0
k1:
    ldrb r2,[r5,r1]
    cmp r2,#0
    beq k2
    ldrb r3,[r0,r1]
    cmp r2,r3
    bne out
    adds r1,#1
    b k1
k2:
    cmp r1,#0
    beq out
    ldrb r2,[r0,r1]
    cmp r2,#0x20
    beq out
    cmp r2,#0
    beq out
    adds r1,r0,r1
    movs r3,#0x20
k3:
    ldrb r2,[r1]
    strb r3,[r1]
    adds r1,#1
    mov r3,r2
    cmp r2,#0
    bne k3
    strb r3,[r1]
out:
    pop {{r4,r5,r6,pc}}
"""
    k=Ks(KS_ARCH_ARM,KS_MODE_THUMB); c,_=k.asm(src,at); return bytes(c)
SQ="""
    movs r1,#0
    movs r3,#0
l:
    ldrb r2,[r0,r1]
    adds r1,#1
    cmp r2,#0
    beq e
    cmp r2,#0x20
    bne l
    cmp r3,#0
    bne l
    mov r3,r1
    b l
e:
    subs r1,#1
    cmp r1,r4
    ble done
    cmp r3,#0
    beq done
    adds r3,r0,r3
m:
    ldrb r2,[r3]
    strb r2,[r3,#-1]
    adds r3,#1
    cmp r2,#0
    bne m
done:
"""
def squeeze(at):
    """성명을 만드는 함수의 끝(r5=글): 14바이트를 넘으면 띄어쓰기를 뺌. 부대 이름 등 15바이트 칸에 복사될 때 통째로 비는 것을 막음.
    성과 이름이 같은 엑스트라(농민·가신 등, r4=인물)는 하나만 남김"""
    k=Ks(KS_ARCH_ARM,KS_MODE_THUMB); c,_=k.asm("adds r0,r4,#4\nadd.w r1,r4,#15\nmov r2,r5\nqq: ldrb r3,[r0],#1\nldrb r6,[r1],#1\ncmp r3,r6\nbne qn\ncmp r3,#0\nbeq qy\nadds r2,#1\nb qq\nqy: strb r3,[r2]\nqn: mov r0,r5\nmovs r4,#14\n"+SQ+"\npop {r4,r5,r6,pc}",at); return bytes(c)
def rev(at,tab=0x8182a224):
    """libc 유니코드→SJIS 보조 검색(0x8159d2e4) 대체: 원래 표를 보고, 없으면 한글을 변환표에서 찾아 구점 값(0x4000|행<<7|열)으로. r0=글자"""
    src=f"""
    push {{r4,r5,lr}}
    cmp r0,#0xac00
    blo old
    movw r1,#0xd7a3
    cmp r0,r1
    bhi old
    movw r3,#{tab&0xffff}
    movt r3,#{tab>>16}
    movw r1,#4575
    movw r5,#7583
row:
    cmp r1,r5
    bhs scan
    addw r2,r1,#188
    ldrh.w r4,[r3,r2,lsl #1]
    cmp r4,r0
    bhi scan
    mov r1,r2
    b row
scan:
    addw r5,r1,#125
    bl find
    movw r1,#4199
    movw r5,#4512
    bl find
    movw r1,#7771
    movw r5,#7808
    bl find
    movs r0,#0
    pop {{r4,r5,pc}}
find:
    ldrh.w r4,[r3,r1,lsl #1]
    cmp r4,r0
    beq hit
    adds r1,#1
    cmp r1,r5
    blo find
    bx lr
hit:
    movs r2,#94
    movw r3,#11156
    mul r3,r1,r3
    lsrs r3,r3,#20
    mls r1,r3,r2,r1
    adds r3,#1
    adds r1,#1
    orr r0,r1,r3,lsl #7
    orr r0,r0,#0x4000
    pop {{r4,r5,pc}}
old:
    movw r3,#0x38b8
    movt r3,#0x8184
    movw r2,#0x49a0
    movt r2,#0x8184
o1:
    ldrh r1,[r3]
    cmp r1,r0
    beq o2
    cmp r3,r2
    beq o3
    adds r3,#4
    b o1
o2:
    ldrh r0,[r3,#2]
    pop {{r4,r5,pc}}
o3:
    movs r0,#0
    pop {{r4,r5,pc}}
"""
    k=Ks(KS_ARCH_ARM,KS_MODE_THUMB); c,_=k.asm(src,at); return bytes(c)
def bw(at,to):
    k=Ks(KS_ARCH_ARM,KS_MODE_THUMB); e,_=k.asm(f'b.w #{to}',at); return bytes(e)

def shrink(at):
    """글 그리기(0x810c9910)에서 글자 폭을 정하는 곳: 글이 오려내기 칸(왼쪽 x=+4, 오른쪽=+0x2c)을 넘거나, 가운데 맞춤 글이 제 칸(+0x54)을 12 넘게, 이름 칸(폭 100~140)의 글이 제 칸을 벗어나면 글자 폭([sp+0x70])을 줄임.
    0x810c99ec의 mov r0,r8; blx r4 를 대신하므로 끝에서 r4로 건너뜀"""
    src="""
    push {r4,r5,r6,r7,lr}
    ldr r5,[sp,#0x84]
    mov r0,r10
    movs r1,#0
    movs r2,#0
lp:
    ldrb r3,[r0]
    cmp r3,#0
    beq dn
    cmp r3,#0x0a
    beq nl
    cmp r3,#0x5c
    bne nc
    ldrb r7,[r0,#1]
    cmp r7,#0x63
    bne nc
    ldrb r7,[r0,#2]
    cmp r7,#0
    beq nc
    adds r0,#3
    b lp
nl:
    cmp r1,r2
    it gt
    movgt r2,r1
    movs r1,#0
    adds r0,#1
    b lp
nc:
    cmp r3,#0x20
    blt sk
    cmp r3,#0x81
    blt on
    cmp r3,#0x9f
    ble tw
    cmp r3,#0xe0
    blt on
    cmp r3,#0xfc
    bgt on
tw:
    ldrb r7,[r0,#1]
    cmp r7,#0
    beq dn
    adds r0,#2
    adds r1,#2
    b lp
on:
    adds r1,#1
sk:
    adds r0,#1
    b lp
dn:
    cmp r1,r2
    it gt
    movgt r2,r1
    vldr s0,[r8,#4]
    vcvt.s32.f32 s0,s0
    vmov r3,s0
    ldr r6,[r8,#0x2c]
    ldr r7,[r8,#0x24]
    cmp r3,r7
    blt out
    subs r6,r6,r3
    ble out
    vldr s1,[r8,#0x54]
    vcvt.s32.f32 s0,s1
    vmov r3,s0
    cmp r3,#40
    blt cl
    ldr r7,[r8,#0x5c]
    lsls r7,r7,#28
    bmi cw
    cmp r3,#100
    blt cl
    cmp r3,#140
    bgt cl
    b cz
cw:
    adds r3,#12
cz:
    cmp r3,r6
    bge cl
    mov r6,r3
cl:
    lsls r6,r6,#1
    mul r3,r2,r5
    cmp r3,r6
    ble out
dv:
    cmp r5,#13
    ble st
    subs r5,#1
    mul r3,r2,r5
    cmp r3,r6
    bgt dv
st:
    str r5,[sp,#0x84]
    vcmp.f32 s16,#0
    vmrs APSR_nzcv,fpscr
    bge out
    movs r3,#0
    vmov s16,r3
    vmov.f32 s18,s16
out:
    pop.w {r4,r5,r6,r7,lr}
    mov r0,r8
    bx r4
"""
    k=Ks(KS_ARCH_ARM,KS_MODE_THUMB); c,_=k.asm(src,at); return bytes(c)
def scalex(at):
    """0x810c9a5e의 vstr s0,[r0,#0x1c](글꼴 가로 배율)을 대신함: 줄인 글자 폭에 맞춤"""
    k=Ks(KS_ARCH_ARM,KS_MODE_THUMB); c,_=k.asm("vldr s2,[sp,#0x70]\nvcvt.f32.s32 s2,s2\nmovw r1,#0x4925\nmovt r1,#0x3d12\nvmov s3,r1\nvmul.f32 s2,s2,s3\nvstr s2,[r0,#0x1c]\nbx lr",at); return bytes(c)

def pool(at):
    """연표 기록의 이름 칸은 13바이트씩 세 개(원작은 한자 여섯 자까지)라 한글 이름이 넘침 → 39바이트를 이어 써서 문자열1\0문자열2\0문자열3\0 으로 저장.
    r0=첫 칸, r1·r8·r7=문자열. 합쳐서 36바이트가 넘으면 띄어쓰기를 빼고, 그래도 넘으면 뒤를 자름"""
    src="""
    push {r4,r5,r6,r9,lr}
    sub sp,#12
    str r1,[sp]
    str.w r8,[sp,#4]
    str r7,[sp,#8]
    movs r1,#0
    movs r2,#0
z:
    strb r1,[r0,r2]
    adds r2,#1
    cmp r2,#39
    blt z
    movs r2,#0
    movs r3,#0
xs1:
    ldr.w r5,[sp,r3,lsl #2]
    cbz r5,xs3
xs2:
    ldrb r6,[r5],#1
    cbz r6,xs3
    adds r2,#1
    b xs2
xs3:
    adds r3,#1
    cmp r3,#3
    blt xs1
    mov r9,r2
    movs r4,#36
    movs r3,#0
xc1:
    ldr.w r5,[sp,r3,lsl #2]
    cbz r5,ce
xc2:
    ldrb r6,[r5],#1
    cbz r6,ce
    cmp r6,#0x20
    bne xc3
    cmp.w r9,#36
    bgt xc2
xc3:
    cmp r6,#0x81
    blt xc5
    subs r4,#2
    bmi xc6
    ldrb r1,[r5],#1
    strb r6,[r0],#1
    strb r1,[r0],#1
    b xc2
xc5:
    subs r4,#1
    bmi xc6
    strb r6,[r0],#1
    b xc2
xc6:
    movs r4,#0
ce:
    adds r0,#1
    adds r3,#1
    cmp r3,#3
    blt xc1
    add sp,#12
    pop {r4,r5,r6,r9,pc}
"""
    return bytes(Ks(KS_ARCH_ARM,KS_MODE_THUMB).asm(src,at)[0])
def nth(at):
    """r0=이어 쓴 문자열, r2=건너뛸 개수 → r0=그 문자열"""
    src="""
a:
    ldrb r3,[r0],#1
    cmp r3,#0
    bne a
    subs r2,#1
    bne a
    bx lr
"""
    return bytes(Ks(KS_ARCH_ARM,KS_MODE_THUMB).asm(src,at)[0])
def clan(at):
    """r5=받을 곳(0으로 지워져 있음), r6=가문 이름 → 끝의 '가문' 또는 '가'와 띄어쓰기를 뗀 이름을 복사"""
    ga,mun=kr.ENC['가'],kr.ENC['문']; ga,mun=[((x&255)<<8)|(x>>8) for x in (ga,mun)]
    src=f"""
    mov r0,r5
a:
    ldrb r1,[r6],#1
    strb r1,[r0],#1
    cmp r1,#0
    bne a
    subs r0,#1
    subs r2,r0,r5
    cmp r2,#6
    blt e
    movs r3,#0
    ldrh r1,[r0,#-2]
    movw r2,#{mun}
    cmp r1,r2
    bne g
    strb r3,[r0,#-2]!
g:
    ldrh r1,[r0,#-2]
    movw r2,#{ga}
    cmp r1,r2
    bne e
    strb r3,[r0,#-2]!
    ldrb r1,[r0,#-1]
    cmp r1,#0x20
    bne e
    strb r3,[r0,#-1]
e:
    bx lr
"""
    return bytes(Ks(KS_ARCH_ARM,KS_MODE_THUMB).asm(src,at)[0])
