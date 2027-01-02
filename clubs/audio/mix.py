import sys; sys.path.insert(0, 'tools'); from mixlib import *; setup(77.0)
# the stadium, from second 0 and the same at the end, so the video loops. It grows with him, and it is GONE in the quiet second
bed('crowd', 0, 16.55, 22, -27, -19, .003, .1); bed('crowd', 16.5, 23.7, 41, -21, -8, .1, .25); bed('crowd', 23.5, 42.3, 24, -27, -19, .2, .1)
bed('crowd', 42.2, 48.15, 47, -20, -8, .1, .2); bed('crowd', 48.0, 54.25, 28, -27, -19, .1, .03); bed('crowd', 59.55, 77.0, 65, -28, -20, .3, .003)
# quiet music
music('m_adv', 0, 8.4, 0, -21, -15, .003, .2); music('m_funny', 8.5, 16.1, 0, -21, -15, .1, .25); music('m_adv', 16.75, 23.5, 0, -18, -13, .05, .3); music('m_funny', 23.6, 31.0, 16, -21, -15, .1, .15)
music('m_myst', 31.1, 41.5, 0, -19, -13, .1, .1); music('m_adv', 42.3, 48.0, 0, -18, -13, .03, .2); music('m_rise', 48.1, 54.0, 3.6, -19, -13, .1, .03); music('m_warm', 61.2, 77.0, 2, -20, -14, .4, .25)
# 1. five against one
place('group', 0, 1, 1.18, -11, .003, .08); on('kick2', .30, -13, .25); on('kick2', .85, -14, .25)
for t in (4.75, 5.47, 6.32, 6.88): on('cloth', t + .1, -19, .35)
on('cloth', 7.7, -20, .4); on('boom', 9.2, -17, .8); place('group', 9.78, 2, 1.1, -12, .03, .1); on('cloth', 11.75, -15, .4); on('bare', 12.2, -17, .25)
on('whistle', 12.45, -20, .5); on('kick2', 13.56, -7, .3); on('cloth', 13.95, -19, .4); on('bare', 14.9, -7, .3); on('kick2', 14.91, -13, .25); on('boom', 16.22, -13, .8)
# TV moment 1: a touch on the ball every time his foot is there, and the people get louder with every player he beats
for t in (16.82,17.11,17.4,17.68,17.96,18.24,18.52,18.8,19.07,19.35,19.64,19.96,20.48,21.11,21.43,21.99,22.79,23.06,23.33): on('kick2', t, -10, .25)
place('group', 16.6, 4, 6.8, -17, .05, .2)
for t in (17.55, 19.0, 20.85, 22.2): place('whoosh', t, 0, .6, -13, .03, .2)
place('group', 17.5, 9, .6, -13, .03, .2); place('group', 20.7, 9, .7, -13, .03, .2)
place('good', 17.4, 1.5, 1.9, -15, .2, .8); place('good', 18.9, 1.8, 2.0, -12, .2, .9); place('good', 21.95, 2.0, 3.2, -7, .15, 1.6)
# 2. the managers
on('gasp', 24.5, -15, .5); on('cloth', 25.25, -14, .5)
on('cloth', 27.0, -18, .3); on('spill', 27.63, -4, .7); on('cloth', 28.4, -19, .4)
for t in (29.85, 30.0): on('cloth', t, -17, .4)
# 3. the three biggest
for t in (31.2, 31.9, 32.6, 33.3, 34.0, 34.7): on('fall', t, -13, .35); on('boom', t, -17, .4)
bed('heart', 34.8, 40.3, 8, -19, -12, .3, .05); place('shimmer', 35.7, 0, 1.0, -18, .05, .5); on('kick2', 37.6, -17, .3)
place('whoosh', 39.95, 0, .6, -11, .03, .3); place('group', 40.62, 1, .55, -7, .02, .1); on('cloth', 40.65, -12, .4)
on('bare', 41.75, -10, .25); place('whoosh', 41.85, 0, .9, -5, .03, .4)
# TV moment 2
for t in (41.75,42.13,42.53,42.91,43.29,43.67,44.05,44.43,44.82,45.22,45.63,46.08,46.55,47.06,47.6): on('kick2', t, -10, .25)
place('group', 42.35, 4, 5.6, -17, .05, .2); place('good', 42.3, 1.6, 3.0, -9, .1, 1.3); place('good', 45.9, 1.8, 2.4, -8, .2, 1.0)
for t in (45.55, 46.65): place('whoosh', t, 0, .6, -13, .03, .2)
# he walks it in
for t in (48.27,49.06,50.05,51.14,51.96,52.65,53.32): on('kick2', t, -12, .3)
for t in (48.65, 49.55, 50.6, 51.75, 52.3, 53.0, 53.6): on('bare', t, -17, .25)
bed('heart', 49.4, 51.0, 8, -18, -11, .2, .05); place('whoosh', 51.1, 0, .9, -8, .03, .3); on('fall', 51.52, -5, .7)
on('boom', 54.36, -5, 1.6)
# the quiet second: nothing but one cough-sized sound of cloth and his feet
on('bare', 57.9, -22, .25); bed('heart', 58.0, 59.35, 8, -20, -13, .1, .05)
# four men run, and the stadium explodes
place('goal', 59.42, 0, 5.6, -7, .04, 2.6); place('wild', 62.2, 1, 7.0, -18, .5, 2.0); place('group', 59.5, 2, 1.65, -7, .05, .1); place('group', 61.2, 12, .85, -13, .05, .2)
for i in range(4): on('flap', 62.42 + i * .09, -9 - i, .35)
on('cloth', 64.0, -19, .4)
for i in range(4): on('flap', 64.85 + i * .10, -11 - i, .35)
for t in (66.85, 67.6, 68.3, 68.85): on('flap', t, -10, .4)
on('cloth', 69.95, -20, .4); on('cloth', 72.5, -19, .5); on('boom', 73.45, -15, .8); place('riser', 74.6, 2.9, 1.45, -16, .2, .03)
place('shimmer', 74.4, 0, 1.2, -19, .05, .5); place('whoosh', 76.0, 0, .98, -7, .03, .05)
finish()
