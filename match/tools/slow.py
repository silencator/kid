# slow motion: python3 tools/slow.py out.jpg from to step [cols] [w]
import subprocess, sys, os, shutil; from PIL import Image, ImageDraw
a, b, st = map(float, sys.argv[2:5]); cols = int(sys.argv[5]) if len(sys.argv) > 5 else 10; W = int(sys.argv[6]) if len(sys.argv) > 6 else 260; T = [round(a + i * st, 3) for i in range(int(round((b - a) / st)) + 1)]; d = f'out/slow_{os.getpid()}'
[p.wait() for p in [subprocess.Popen(['node', 'render.mjs', '--stills=' + ','.join(map(str, T[k::3])), '--out=' + d], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for k in range(3) if T[k::3]]]
H = W * 16 // 9; S = Image.new('RGB', (cols * W, -(-len(T) // cols) * H))
for n, t in enumerate(T): im = Image.open(f'{d}/t{t:07.3f}.png').convert('RGB').resize((W, H), Image.LANCZOS); ImageDraw.Draw(im).text((6, 4), str(t), fill=(255, 0, 120), font_size=20, stroke_width=3, stroke_fill='white'); S.paste(im, (n % cols * W, n // cols * H))
S.save(sys.argv[1], quality=86); shutil.rmtree(d)
