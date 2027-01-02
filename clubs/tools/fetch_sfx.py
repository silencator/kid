# Fetches the sounds whose signed links are in the session log (links are never saved in the repo). python3 tools/fetch_sfx.py <log.jsonl>
import re, sys, os, subprocess
N = dict(x.split(':') for x in '247aeac6:crowd a30d7f4c:goal eaf6d0e2:good c76a6846:wild 8c326b2e:group df508fdf:spill 63afcf34:flap e2cec711:play 2ad27bcf:cheer 328f82a4:cheer2 d66e6890:kick1 bf0c5403:kick2 08e3ed23:bounce 3bca3665:net c6085e31:bare e22fc3ec:run 3791b3df:fall 689b1489:whoosh e705e6f7:riser c805d6d8:heart 513a6e21:knock ae43fea0:creak 0c9cd85c:coins 70bb6d68:gasp 5a560bf0:whistle 3f8a2aea:pencil 2f0a40ab:boom 4792581a:drone d4aa93e7:leather 5e151bb2:birds afcf4a24:crickets 38bd5c71:spin 59869c0c:shimmer 4f75839e:cloth 30c47083:m_adv a08861a7:m_myst 96915358:m_rise 36c83161:m_warm 7f3c8db5:m_funny'.split())
s = open(sys.argv[1]).read().replace('\\"', '"'); got = 0; os.makedirs('audio/sfx', exist_ok=True)
for i, u in re.findall(r'epidemic_sound:([0-9a-f]{8})[0-9a-f-]*","provider":"epidemic_sound","url":"(https://pdn\.epidemicsound\.com/[^"\\]+)', s):
    f = f'audio/sfx/{N.get(i, i)}.mp3'
    if not os.path.exists(f): got += subprocess.run(['curl', '-sf', '-o', f, u.replace('\\u0026', '&')]).returncode == 0
print(got, 'new;', 'missing', [n for n in N.values() if not os.path.exists(f'audio/sfx/{n}.mp3')])
