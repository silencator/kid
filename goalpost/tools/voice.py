"""01_voice.mp3 -> voice.wav + words.json: faster (same pitch), every pause set, word times moved exactly with it."""
import re, subprocess, json, os
os.chdir(os.path.join(os.path.dirname(__file__),'..'))
SRC,SPEED,GAP='audio/src/01_voice.mp3',1.2,.18
W=json.load(open('audio/words_src.json'))
FIX={5:'match.',15:'post.',16:'So',21:'one.',22:'Something',23:'wide.',24:'Something',30:'him.',31:'He',46:'down.',47:'"Real',50:'boots,"',59:'them.',60:'And',73:'there.',74:'Arm',75:'up.',76:'Mouth',82:'leg.',83:'His',84:'belly.',85:'His',86:'face.',87:'And',94:'thing.',95:'"Good',96:'post!"',109:'a hundred',124:'corner.',125:'Every',138:'match.',139:'The',143:'pitch.',144:'Forever.',145:'Four',146:'three',149:'street.',150:'Last',151:'second.',152:'Penalty',167:'ball.',168:"He's",171:'foot.',172:'And',180:'shot.',181:'The',186:'way.',187:'The',191:'in.',201:'Boom.',202:'Right',205:'belly.',206:'No',209:'screams.',210:'"The',213:'move!"',221:'a hundred',223:'"Show',226:'rule."',234:'rule.',235:'They',241:'ran.',242:'Over',244:'wall.',245:'Into',259:'boot.',261:'one.',262:'Older'}
KEEP={8:.45,15:.3,27:.42,30:.4,35:.32,46:.5,53:.35,67:.4,77:.4,86:.34,96:.62,106:.32,113:.5,127:.62,144:.6,156:.34,160:.45,178:.5,191:.75,200:.5,201:.34,207:.6,213:.5,222:.5,226:.75,238:.42,250:.6,259:.4,265:.75,269:.35,271:.55}
log=subprocess.run(['ffmpeg','-hide_banner','-i',SRC,'-af','silencedetect=-38dB:d=0.08','-f','null','-'],capture_output=True,text=True).stderr
st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',log)];en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',log)]
END=103.86; parts=[];a=0.;used=set()
for s,e in zip(st,en):
    if s<.1 or s>103.7: continue
    i=min(range(len(W)-1),key=lambda i:abs((W[i][2]+W[i+1][1])/2-(s+e)/2))
    g=KEEP.get(i) if i not in used else None
    if g: used.add(i); g*=.82
    elif e-s>GAP: g=GAP
    else: continue
    pad=min(.045,(e-s)/2-.01); parts.append((a,s+pad,max(0,g-2*pad/SPEED))); a=e-pad
parts.append((a,END,2.6)); print('no pause found after',[(i,W[i][0]) for i in KEEP if i not in used])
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
out[179][1]-=.12; out[272][1]=round(new(102.31),3)
json.dump({'audio/voice.wav':out},open('audio/words.json','w'))
print('ends',out[-1][2]); print(' '.join(f'{i}:{w[0]}@{w[1]:.2f}' for i,w in enumerate(out)))
