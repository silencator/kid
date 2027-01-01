"""01_voice.mp3 -> voice.wav + words.json: faster (same pitch), every pause set, word times moved exactly with it.
Episode 2: the last two lines were joined afterwards, the first 241 words kept their old times (voice_old + new end at 71.07)."""
import re, subprocess, json, os
os.chdir(os.path.join(os.path.dirname(__file__),'..'))
SRC,SPEED,GAP,END='audio/src/01_voice.mp3',1.2,.17,90.75
W=json.load(open('audio/words_src.json')); W=W if isinstance(W,list) else list(W.values())[0]
W[15][1:]=[5.13,5.36]; W[233][1]=84.73                         # two times Whisper got wrong
# the words on screen are the script's words, not what Whisper heard
S=open('SCRIPT.md').read().split('(F) =')[1].split('\n\n',1)[1].split('## The ending')[0].replace('(F)','').split(); assert len(S)==len(W)
# pause after word i, in finished seconds
KEEP={5:.26,14:.42,16:.26,22:.34,24:.34,27:.26,34:.34,36:.16,40:.30,44:.40,46:.20,51:.34,55:.26,59:.14,61:.22,68:.50,70:.30,76:.24,80:.24,87:.46,90:.44,94:.30,99:.12,103:.34,105:.22,109:.38,114:.44,119:.30,126:.44,134:.34,139:.60,141:.36,147:.44,150:.32,152:.40,158:.50,163:.34,166:.24,169:.34,174:.30,176:.64,180:.40,183:.42,185:.62,190:.34,200:.40,205:.44,212:.52,218:.46,221:.44,227:.42,232:.48,240:.38,245:.46}; KEEP={k:v*.84 for k,v in KEEP.items()}
log=subprocess.run(['ffmpeg','-hide_banner','-i',SRC,'-af','silencedetect=-38dB:d=0.08','-f','null','-'],capture_output=True,text=True).stderr
st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',log)];en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',log)]
parts=[];a=0.;used=set()
for s,e in zip(st,en):
    if s<.1 or s>END-.1: continue
    i=min(range(len(W)-1),key=lambda i:abs((W[i][2]+W[i+1][1])/2-(s+e)/2))
    g=KEEP.get(i) if i not in used else None
    if g: used.add(i)
    elif (e-s)/SPEED>GAP: g=GAP; print('pause not in KEEP after',i,S[i])
    else: continue
    pad=min(.045,(e-s)/2-.01); parts.append((a,s+pad,max(0,g-2*pad/SPEED))); a=e-pad
parts.append((a,END,6)); print('no pause found after',[(i,S[i]) for i in KEEP if i not in used])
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
    out.append([S[i],round(new(s+1e-3),3),round(new(e),3)])
json.dump({'audio/voice.wav':out},open('audio/words.json','w'))
print('ends',out[-1][2]); print(' '.join(f'{i}:{w[0]}@{w[1]:.2f}' for i,w in enumerate(out)))
