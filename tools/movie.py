"""동영상 한글 자막: 자막은 아래 표, 결과는 게임 폴더 movie/"""
import os,sys,subprocess,imageio_ffmpeg
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); OUT=R+'/v3kpref/ux0/app/PCSG00112/movie'
# (시작,끝,모양,문구) 모양 S=아래 가운데, T=로고 옆 작은 글씨, R=오른쪽 아래(제작진 직책)
# 제작진 명단: (시각,그때 세로 위치,원문 오른쪽 끝,문구)를 398픽셀 높이 견본에서 잰 값. 원문 옆에서 같은 속도로 흐름
ROLL=[(30,235,155,'프로듀서'),(34,125,137,'디렉터'),(34,285,176,'CG 디렉터'),(38,120,215,'사운드 디렉터'),(38,231,60,'음악'),(42,140,176,'게임 플래너'),(46,240,187,'슈퍼바이저'),(46,348,136,'프로그래머'),(78,233,139,'무비 제작'),(82,319,96,'사운드'),(86,196,65,'연주'),(114,226,78,'샤쿠하치'),(114,283,80,'시노부에'),(114,342,52,'고토'),(126,228,250,'레코딩 엔지니어'),(126,336,266,'레코딩 디렉터'),(130,173,232,'레코딩 스튜디오'),(130,318,297,'뮤지션 코디네이터'),(134,192,103,'음향 연출'),(134,300,60,'출연'),(142,119,104,'음향 제작'),(142,263,228,'소프트웨어 매뉴얼'),(150,42,65,'홍보'),(158,107,62,'협력')]
def roll(t,y,xe,s):
    v=92.7; Y=y*544/398; a=t-(560-Y)/v; b=t+(Y+16)/v; x=round(20+xe*410/300+14); return a,b,'R','{\\move(%d,560,%d,-16)}%s'%(x,x,s)
SUB={'OP':[(3.6,7.8,'S','사람은 이어짐을 찾아 길을 뻗어 나간다'),(10.2,14.3,'S','길을 제압하면 이곳에 만민이 하나가 된다'),(83,86.6,'T','{\\pos(745,235)}노부나가의 야망\\N천도'),(83,86.6,'T','{\\pos(745,330)}with 파워업키트')],
'THEME':[(7.4,12,'S','역사 시뮬레이션 게임'),(16.4,22.6,'S','노부나가의 야망')],
'ED':[(19,25.6,'S','제너럴 프로듀서\\N시부사와 코우'),(182.6,190.8,'S','제작·저작\\N주식회사 코에이 테크모 게임스')]+[roll(*q) for q in ROLL]}
def ts(t): return '%d:%02d:%05.2f'%(t//3600,t//60%60,t%60)
def make(n):
    a=f'{n}.ass'; st='Style: %s,SeoulHangang EB,%d,&H00F4F8FF,&H00FFFFFF,&H00100C08,&H80000000,0,0,0,0,100,100,0,0,1,%s,1,%d,24,24,%d,1\n'
    open(R+'/mov/'+a,'w',encoding='utf-8-sig').write('[Script Info]\nScriptType: v4.00+\nPlayResX: 960\nPlayResY: 544\nWrapStyle: 2\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n'+st%('S',34,'2.4',2,40)+st%('T',24,'2',5,0)+st%('R',21,'1.6',4,0)+'\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n'+''.join(f'Dialogue: 0,{ts(s)},{ts(e)},{k},,0,0,0,,{chr(123)+chr(92)+'fad(300,300)'+chr(125) if k!='R' else ''}{t}\n' for s,e,k,t in SUB[n]))
    cmd=[imageio_ffmpeg.get_ffmpeg_exe(),'-hide_banner','-loglevel','warning','-y','-threads','4','-i',f'../base/movie/{n}.n13','-map','0:0','-map','0:1','-vf',f'ass={a}:fontsdir=f','-c:a','copy','-c:v','libx264','-threads','4','-preset','medium','-profile:v','high','-level','3.1','-refs','1','-bf','0','-crf','16','-maxrate','4500k','-bufsize','4500k','-g','30','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','60000','-map_metadata','-1','-brand','mp42','-f','mp4',f'{OUT}/{n}.n13']
    return subprocess.Popen(cmd,cwd=R+'/mov')
if __name__=='__main__':
    os.makedirs(R+'/mov/f',exist_ok=True); import shutil; shutil.copy(R+'/../SeoulHangangEB.ttf',R+'/mov/f/'); os.makedirs(OUT,exist_ok=True)
    for p in [make(n) for n in (sys.argv[1:] or SUB)]: assert p.wait()==0
