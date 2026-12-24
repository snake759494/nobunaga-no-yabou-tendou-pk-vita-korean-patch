"""배포판: 원본(base)과 달라진 파일을 xdelta와 rePatch 폴더로"""
import os,hashlib,subprocess,shutil,zipfile,sys
from concurrent.futures import ThreadPoolExecutor
W=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); R=os.path.dirname(W); G=W+'/v3kpref/ux0/app/PCSG00112'; B=W+'/base'; V='v1.0'
XD=R+'/xdelta.exe'; P=R+'/Tendou_PK_KR_xdelta'; Q=R+'/Tendou_PK_KR_rePatch/rePatch/PCSG00112'
md=lambda f: hashlib.md5(open(f,'rb').read()).hexdigest()
def main():
    F=[]
    for a,_,c in os.walk(B):
        for n in c:
            r=os.path.relpath(os.path.join(a,n),B).replace('\\','/')
            if md(f'{B}/{r}')!=md(f'{G}/{r}'): F.append(r)
    F.sort(); print(F)
    for m in ('OP','ED','THEME'): assert md(f'{G}/movie/{m}.n13')==md(f'{W}/mov/k/{m}.n13'),m
    for x in (P,R+'/Tendou_PK_KR_rePatch'): shutil.rmtree(x,ignore_errors=True)
    os.makedirs(P); T=[]
    def one(r):
        x=f"{P}/{r.replace('/','_')}.xdelta"; o=f'{Q}/{r}'; os.makedirs(os.path.dirname(o),exist_ok=True)
        subprocess.run([XD,'-e','-f','-0','-S','none','-s',f'{B}/{r}',f'{G}/{r}',x],check=True)
        subprocess.run([XD,'-d','-f','-s',f'{B}/{r}',x,o],check=True); assert md(o)==md(f'{G}/{r}'),r
        return r,md(f'{B}/{r}'),md(o),os.path.getsize(x)
    with ThreadPoolExecutor(4) as ex: T=list(ex.map(one,F))
    L=['@echo off','chcp 65001 >nul','setlocal EnableDelayedExpansion','cd /d "%~dp0"','echo ============================================','echo  노부나가의 야망 천도 with 파워업키트 PS Vita 한글패치 '+V,'echo ============================================','echo.','echo  이 폴더에 다음을 함께 두세요.','echo   - xdelta3.exe ^(또는 xdelta.exe^)','echo   - 원본 폴더: 게임에서 복호화해 꺼낸 eboot.bin, media, movie, msg','echo     ^(eboot.bin은 1.01 업데이트 것: ux0:patch/PCSG00112/eboot.bin^)','echo  결과는 rePatch\\PCSG00112 폴더에 만들어집니다.','echo.','set "XD="','for %%X in (xdelta3.exe xdelta.exe) do if not defined XD if exist "%%X" set "XD=%CD%\\%%X"','if not defined XD (echo [오류] xdelta3.exe 가 없습니다. 이 폴더에 넣어 주세요. & goto :end)','set FAIL=0']
    L+=[f'call :one "원본\\{r.replace("/",chr(92))}" "{r.replace("/","_")}.xdelta" "{r.replace("/",chr(92))}" {a}' for r,a,_,_ in T]
    L+=['echo.','if not "%FAIL%"=="0" goto :bad','echo 완료: rePatch\\PCSG00112 폴더가 만들어졌습니다.','echo.','echo  [실기]   ux0 의 rePatch 폴더 안에 PCSG00112 폴더째 복사 ^(rePatch 플러그인 필요^)','echo.','echo  [Vita3K] ux0/app/PCSG00112 안의 같은 파일에 덮어쓰기','goto :end',':bad','echo [실패] 위 오류를 확인하세요. 원본은 바뀌지 않았습니다.',':end','echo.','pause','exit /b','',':one','if not exist "%~1" (echo [오류] %~1 이 없습니다. & set FAIL=1 & exit /b)','set "H="','for /f "skip=1 delims=" %%h in (\'certutil -hashfile "%~1" MD5\') do if not defined H set "H=%%h"','set "H=!H: =!"','if /i not "!H!"=="%4" (echo [오류] %~1 MD5가 다릅니다: !H! ^(필요: %4^) & set FAIL=1 & exit /b)','for %%d in ("rePatch\\PCSG00112\\%~3") do if not exist "%%~dpd" mkdir "%%~dpd"','"%XD%" -d -f -s "%~1" "%~2" "rePatch\\PCSG00112\\%~3"','if errorlevel 1 (echo [오류] %~3 패치 실패 & set FAIL=1 & exit /b)','echo [완료] %~3','exit /b']
    open(P+'/한글패치_적용.bat','w',encoding='utf-8',newline='\r\n').write('\n'.join(L)+'\n')
    tb='| 파일 | 원본 MD5 | 결과 MD5 |\n| --- | --- | --- |\n'+''.join(f'| `{r}` | `{a}` | `{b}` |\n' for r,a,b,_ in T); open(W+'/md5.md','w',encoding='utf-8',newline='\n').write(tb); print(tb,sum(t[3] for t in T)>>20,'MB')
def pack():
    z=f'{R}/Nobunaga_Tendou_PK_Vita_KO_{V}.zip'
    with zipfile.ZipFile(z,'w',zipfile.ZIP_STORED) as Z:
        for n in sorted(os.listdir(P)): Z.write(f'{P}/{n}',n)
        Z.write(R+'/README.md','README.md'); Z.write(XD,'xdelta3.exe')
    h=hashlib.sha256()
    with open(z,'rb') as f:
        for c in iter(lambda:f.read(1<<24),b''): h.update(c)
    print(z,os.path.getsize(z),h.hexdigest())
if __name__=='__main__': pack() if 'pack' in sys.argv else main()
