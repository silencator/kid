# Fetches the sounds whose signed links are in the session log (links are never saved in the repo). python3 tools/fetch_sfx.py <log.jsonl>
import re, sys, os, subprocess
N = dict(zip('e3f3558a 71337bc1 e155d29b bf0c5403 150fcc0d 77a787a1 870d7ed2 dd4bcda4 fd04b721 7bfb9248 ef3da4c3 a9946ddf 4ef678da 5e151bb2 5991250f 27351ca0 2f0a40ab 59869c0c 35846e6d 49291767 36c83161 7e5e64d0 4528242f'.split(), 'play laugh kick pass roll run cheer whistle step heart whoosh slow cloth birds crowd slide boom shimmer m_funny m_pizz m_warm m_epic m_soft'.split()))
s = open(sys.argv[1]).read().replace('\\"', '"'); got = 0
for i, u in re.findall(r'epidemic_sound:([0-9a-f]{8})[0-9a-f-]*","provider":"epidemic_sound","url":"(https://pdn\.epidemicsound\.com/[^"\\]+)', s):
    f = f'audio/sfx/{N.get(i, i)}.mp3'
    if not os.path.exists(f): got += subprocess.run(['curl', '-sf', '-o', f, u.replace('\\u0026', '&')]).returncode == 0
print(got, 'new;', 'missing', [n for n in N.values() if not os.path.exists(f'audio/sfx/{n}.mp3')])
