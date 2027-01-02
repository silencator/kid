"""01_voice.mp3 -> voice.wav + words.json: faster (same pitch), every pause set, word times moved exactly with it."""
import re, subprocess, json, os
os.chdir(os.path.join(os.path.dirname(__file__),'..'))
SRC,SPEED,GAP,END='audio/src/01_voice.mp3',1.2,.16,82.85
W=json.load(open('audio/words_src.json'))
# the words on screen are the script's words, not what Whisper heard
S=open('SCRIPT.md').read().split('## Words')[1].split('## End')[0].split(); assert len(S)==len(W),(len(S),len(W))
for i,(a,b) in enumerate(zip(S,W)):
    if re.sub(r'\W','',a.lower())!=re.sub(r'\W','',b[0].lower()): print('differs',i,a,b[0])
# pause after word i, in finished seconds
KEEP={6:.22,14:.30,16:.16,18:.18,25:.36,33:.16,35:.16,37:.12,41:.24,42:.70,49:.26,55:.16,60:.18,69:.34,73:.44,86:.20,88:.34,93:.20,100:.34,103:.16,107:.28,114:.30,118:.20,122:.44,124:.18,126:.22,130:.34,135:.14,136:.40,138:.42,142:.52,145:1.80,147:.14,148:.16,149:.34,151:.14,152:.18,153:.40,165:.34,169:.50,179:.36,182:.34,186:.55,187:1.30,192:.46,201:.26,205:.44,211:.28,215:.46,223:.42,225:.42,230:.34,240:.42,243:.50}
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
