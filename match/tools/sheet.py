# pictures of shots side by side: python3 tools/sheet.py out.jpg [pos=.5 | .03,.5,.97] [from-to shot numbers] [--w=360] [--cols=6]
import json, subprocess, sys, os, shutil; from PIL import Image, ImageDraw
a = [x for x in sys.argv[1:] if not x.startswith('--')]; o = dict(x[2:].split('=') for x in sys.argv[1:] if x.startswith('--')); W = int(o.get('w', 360)); cols = int(o.get('cols', 6))
if os.path.getmtime('film.js') > (os.path.getmtime('out/cuts.json') if os.path.exists('out/cuts.json') else 0): subprocess.run(['node', 'render.mjs', '--cuts'], capture_output=True)
c = [0] + json.load(open('out/cuts.json')); TOT = 73.5; e = c[1:] + [TOT]
pos = [float(x) for x in (a[1] if len(a) > 1 else '.5').split(',')]; r = a[2] if len(a) > 2 else f'1-{len(c)}'; ids = sorted({i for q in r.split(',') for i in range(int(q.split('-')[0]), int(q.split('-')[-1]) + 1)})
T = [(i, round(c[i-1] + (e[i-1] - c[i-1]) * p, 3)) for i in ids for p in pos]; d = 'out/sheet_' + str(os.getpid()); N = 4
ps = [subprocess.Popen(['node', 'render.mjs', '--stills=' + ','.join(str(t) for _, t in T[k::N]), '--out=' + d], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for k in range(N) if T[k::N]]
for p in ps:
    out = p.communicate()[0]; [print(l[:200]) for l in out.splitlines() if ('error' in l.lower() and 'GPU' not in l) or '.js:' in l and 'node_modules' not in l]
H = W * 16 // 9; S = Image.new('RGB', (cols * W, -(-len(T) // cols) * H))
for n, (i, t) in enumerate(T):
    im = Image.open(f'{d}/t{t:07.3f}.png').convert('RGB').resize((W, H), Image.LANCZOS); ImageDraw.Draw(im).text((8, 6), f'{i}  {t}', fill=(255, 0, 120), font_size=22, stroke_width=3, stroke_fill='white'); S.paste(im, (n % cols * W, n // cols * H))
S.save(a[0], quality=88); shutil.rmtree(d); print(a[0], len(T))
