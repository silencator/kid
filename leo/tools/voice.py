"""01_voice.mp3 -> voice.wav + words.json: faster (same pitch), every pause set, word times moved exactly with it."""
import re, subprocess, json, os
os.chdir(os.path.join(os.path.dirname(__file__),'..'))
SRC,SPEED,GAP='audio/src/01_voice.mp3',1.2,.18
W=json.load(open('audio/words_src.json'))
for i,a,b in ((77,26.0,26.43),(78,26.93,27.1),(79,27.1,27.2),(80,27.2,27.36),(86,29.62,30.17),(87,30.63,30.84),(100,36.58,36.95),(101,37.2,37.6),(102,37.88,38.27),(103,38.79,39.0)): W[i][1:]=[a,b]
FIX={20:'line.',21:'So',29:'happens.',30:'Because',39:'bigger.',40:'Faster.',41:'And',61:'team.',62:'One',67:'left.',68:'Nobody.',71:'right.',72:'A',74:'kid,',77:'grandma.',78:'"Put',80:'in,"',83:'"Him?',86:'small."',87:'"Put',89:'in."',90:'"Lady,',93:'him."',96:'shout.',97:'She',100:'"Put.',101:'Him.',102:'In."',108:'"Fine.',109:'But',117:'yourself."',124:'coming.',125:'Straight',131:'it.',132:'And',147:'"I',149:'you."',150:'But',166:'foot.',167:'And',170:'there.',171:'Like',181:'him.',182:'Gone.',184:'boys.',185:'Gone.',210:'"Kick',211:'it!',212:'Kick',213:'it!"',246:'did.',247:'Because',256:'first.',257:'But',266:'coming.',274:'him.',275:'And'}
KEEP={11:.55,20:.3,29:.5,35:.42,39:.28,40:.36,48:.62,55:.5,61:.42,64:.46,67:.42,68:.5,71:.4,77:.45,82:.4,86:.42,89:.46,93:.46,96:.3,99:.6,102:.6,107:.46,117:.62,124:.3,127:.42,131:.3,137:.6,141:.55,146:.42,149:.45,156:.62,161:.46,166:.36,170:.3,176:.6,181:.3,182:.5,184:.35,185:.55,192:.35,200:.62,209:.34,213:.5,218:.46,220:.5,228:.62,235:.55,244:.55,246:.5,252:.85,256:.42,266:.6,270:.3,274:.6}
log=subprocess.run(['ffmpeg','-hide_banner','-i',SRC,'-af','silencedetect=-38dB:d=0.08','-f','null','-'],capture_output=True,text=True).stderr
st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',log)];en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',log)]
END=95.55; parts=[];a=0.;used=set()
for s,e in zip(st,en):
    if s<.1 or s>95.4: continue
    i=min(range(len(W)-1),key=lambda i:abs((W[i][2]+W[i+1][1])/2-(s+e)/2))
    g=KEEP.get(i) if i not in used else None
    if g: used.add(i); g*=.82
    elif e-s>GAP: g=GAP
    else: continue
    pad=min(.045,(e-s)/2-.01); parts.append((a,s+pad,max(0,g-2*pad/SPEED))); a=e-pad
parts.append((a,END,2.4)); print('no pause found after',[(i,W[i][0]) for i in KEEP if i not in used])
f=''.join(f"[0:a]atrim={x:.4f}:{y:.4f},asetpts=PTS-STARTPTS,aresample=48000,atempo={SPEED},afade=t=in:d=0.004,areverse,afade=t=in:d=0.006,areverse,apad=pad_dur={g+.5:.4f},atrim=end={(y-x)/SPEED+g:.5f}[p{i}];" for i,(x,y,g) in enumerate(parts))
f+=''.join(f'[p{i}]' for i in range(len(parts)))+f'concat=n={len(parts)}:v=0:a=1,adelay=40:all=1[o]'
subprocess.run(['ffmpeg','-y','-v','error','-i',SRC,'-filter_complex',f,'-map','[o]','-ar','48000','audio/voice.wav'],check=True)
def new(t):
    o=.04
    for x,y,g in parts:
        if t<=y: return o+max(0,t-x)/SPEED
        o+=(y-x)/SPEED+g
    return o
out=[]
for i,w in enumerate(W):
    p=next((p for p in parts if p[0]-.02<=(w[1]+w[2])/2<=p[1]+.02),None); s,e=w[1],w[2]
    if p: s=max(s,p[0]); e=min(max(e,s+.05),p[1])
    else:
        q=min(parts,key=lambda p:abs(p[0]-w[1])); s=q[0]; e=s+.15
    out.append([FIX.get(i,w[0]),round(new(s+1e-3),3),round(new(e),3)])
json.dump({'audio/voice.wav':out},open('audio/words.json','w'))
print('ends',out[-1][2]); print(' '.join(f'{i}:{w[0]}@{w[1]:.2f}' for i,w in enumerate(out)))
