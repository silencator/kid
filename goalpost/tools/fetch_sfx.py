# Fetches the sounds whose signed links are in the session log (links are never saved in the repo). python3 tools/fetch_sfx.py <log.jsonl>
import re, sys, os, subprocess
N = dict(zip('35846e6d 64a5fea6 49291767 44795b18 59869c0c ba5f8b45 e155d29b ab322137 497c3ae1 5c0a7239 3bd3d9b8 e3f3558a 7b532dbc 9949f949 dec32b4a 81a72b56 b1ed1e6f 0af144bc 9e38e4c5 9b821f08 2f0a40ab 93505bfe a9946ddf 7bfb9248 c24862c2 37fafa54 9ae58356 0808b9c7 11059aa5'.split(), 'm_funny m_myst m_pizz m_rise shimmer kick1 kick2 hitleg hitbelly hitface bounce play laugh cheer angry run scuff land door dust boom whoosh slow heart whistle leather blow sit dive'.split()))
s = open(sys.argv[1]).read().replace('\\"', '"'); got = 0
for i, u in re.findall(r'epidemic_sound:([0-9a-f]{8})[0-9a-f-]*","provider":"epidemic_sound","url":"(https://pdn\.epidemicsound\.com/[^"\\]+)', s):
    f = f'audio/sfx/{N.get(i, i)}.mp3'
    if not os.path.exists(f): got += subprocess.run(['curl', '-sf', '-o', f, u.replace('\\u0026', '&')]).returncode == 0
print(got, 'new;', 'missing', [n for n in N.values() if not os.path.exists(f'audio/sfx/{n}.mp3')])
