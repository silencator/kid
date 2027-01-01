# Fetches the sounds whose signed links are in the session log (links are never saved in the repo). python3 tools/fetch_sfx.py <log.jsonl>
import re, sys, os, subprocess
N = dict(x.split(':') for x in 'c24393c1:play 40bc876b:kick3 e155d29b:kick1 bf0c5403:kick2 0c9ff9cb:smash 0d491b2c:shards 497c3ae1:hitbelly 00225ca6:thud 3bd3d9b8:bounce 354e4331:cheer 7b532dbc:laugh 2bf6d556:laughbig f7283ff7:run b1ed1e6f:scuff 40b9e20c:whoosh 17eab5ee:spin a9946ddf:slow 7bfb9248:heart e0ce34c2:leather 4e9f7218:cloth 59869c0c:shimmer d106e784:boom 25ce73e1:hey c2385bf2:rope 0808b9c7:bootdrop ddddaf5e:land 7f3c8db5:m_funny 63101e88:m_myst 8bf6a69f:m_rise 499b79e3:m_warm edb16eed:omen 2c6b5030:gasp eab98db4:birds'.split())
s = open(sys.argv[1]).read().replace('\\"', '"'); got = 0; os.makedirs('audio/sfx', exist_ok=True)
for i, u in re.findall(r'epidemic_sound:([0-9a-f]{8})[0-9a-f-]*","provider":"epidemic_sound","url":"(https://pdn\.epidemicsound\.com/[^"\\]+)', s):
    f = f'audio/sfx/{N.get(i, i)}.mp3'
    if not os.path.exists(f): got += subprocess.run(['curl', '-sf', '-o', f, u.replace('\\u0026', '&')]).returncode == 0
print(got, 'new;', 'missing', [n for n in N.values() if not os.path.exists(f'audio/sfx/{n}.mp3')])
