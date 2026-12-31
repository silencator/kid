"""Things that pop: finds frames where one part of the picture jumps although there is no cut.  python3 tools/jumps.py [video]
Compares each frame with the average of its neighbours' change, per block; prints time, block and strength."""
import subprocess, sys, re, numpy as np
f = sys.argv[1] if len(sys.argv) > 1 else 'out/painted-door-final.mp4'; W, H, B = 216, 384, 12
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', f'crop=iw:ih,scale={W}:{H}:flags=area,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
x = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
import json; cuts = json.load(open('out/cuts.json'))
d = np.stack([np.abs(x[i + 1] - x[i]).reshape(H // B, B, W // B, B).mean((1, 3)) for i in range(len(x) - 1)])
# the caption band (row 1330-1560 of 1920) changes with the words: leave it out
d[:, int(1330 / 1920 * H) // B: int(1560 / 1920 * H) // B + 1] = 0
hits = []
for i in range(3, len(d) - 3):
    t = (i + 1) / 60
    if min(abs(t - c) for c in cuts) < 0.035: continue
    near = np.max(np.concatenate([d[i - 3:i], d[i + 1:i + 4]]), 0)
    s = d[i] - 2.2 * near - 2.5
    if s.max() > 0: r, c = np.unravel_index(s.argmax(), s.shape); hits.append((t, int((s > 0).sum()), float(s.max()), c * B * 5, r * B * 5))
for h in hits: print('%.3f s  blocks %d  strength %.1f  at x%d y%d' % h)
print(len(x), 'frames,', len(hits), 'jumps')
