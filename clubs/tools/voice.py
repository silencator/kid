"""01_voice.mp3 -> voice.wav + words.json: faster (same pitch), every pause set, word times moved exactly with it."""
import re, subprocess, json, os
os.chdir(os.path.join(os.path.dirname(__file__),'..'))
SRC,SPEED,GAP,END='audio/src/01_voice.mp3',1.2,.16,75.32
W=json.load(open('audio/words_src.json'))
# the words on screen are the script's words, not what Whisper heard
S=open('SCRIPT.md').read().split('## Words')[1].split('## End')[0].split(); assert len(S)==len(W),(len(S),len(W))
for i,(a,b) in enumerate(zip(S,W)):
    if re.sub(r'\W','',a.lower())!=re.sub(r'\W','',b[0].lower()): print('differs',i,a,b[0])
# pause after word i, in finished seconds
KEEP={4:.24,18:.32,19:.18,20:.18,21:.18,22:.32,25:.38,31:.22,34:.32,40:.40,43:.20,47:.24,53:.32,54:6.9,59:.24,64:.24,70:.32,74:.12,77:.32,79:.40,87:.14,91:.20,96:.40,100:.32,106:.24,111:.40,115:.24,119:.32,123:5.7,127:.32,132:.38,135:.40,142:.50,143:1.5,146:.16,151:.95,158:.40,160:.18,162:.22,166:.32,175:.34,176:.20,177:.20,178:.14,180:.40,185:.30,190:.32,197:.44,201:.34}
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
