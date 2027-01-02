import sys; sys.path.insert(0, 'tools'); from mixlib import *; setup(73.5)
# the pitch, from second 0 and back at the end so the video loops; night in the flashback; NOTHING in the big moment
bed('play', 0, 12.5, 6, -28, -22, .003, .1); bed('birds', 0, 12.5, 4, -32, -26, .003, .1); bed('crickets', 12.55, 19.45, 5, -25, -19, .05, .05)
bed('play', 19.48, 26.15, 30, -28, -22, .05, .05); bed('play', 28.3, 38.35, 42, -28, -22, .05, .05); bed('play', 41.05, 67.3, 60, -29, -23, .25, .1); bed('birds', 57, 67.3, 12, -30, -24, .4, .1); bed('birds', 67.8, 73.5, 22, -30, -23, .05, .003); bed('play', 71.4, 73.5, 3.9, -28, -22, .6, .003)
# quiet music
music('m_adv', 0, 12.5, 0, -21, -15, .003, .15); music('m_myst', 12.55, 23.0, 0, -20, -14, .1, .2); music('m_funny', 23.05, 32.3, 0, -21, -15, .1, .1); music('m_rise', 32.45, 38.35, 2.2, -19, -13, .1, .03)
music('m_funny', 41.05, 47.6, 9, -20, -14, .03, .2); music('m_rise', 47.7, 52.4, 0, -20, -13, .1, .03); music('m_adv', 53.95, 57.0, 0, -18, -12, .01, .3); music('m_warm', 57.1, 66.4, 0, -20, -14, .3, .2)
# 1. the boots
on('leather', 1.1, -17, .6); on('bare', 5.6, -22, .4); on('leather', 2.0, -20, .5); on('cloth', 3.1, -22, .5); place('whoosh', 3.6, 0, .9, -17, .05, .3); on('leather', 5.0, -18, .4)
for t in (6.45, 6.85): on('cloth', t, -22, .3)
# he runs past everybody
place('run', 7.55, .5, 3.1, -13, .05, .1)
for t in (7.75, 8.3, 8.85, 9.4, 9.95, 10.5): on('kick2', t, -20, .25)
for t in (8.35, 9.0, 9.62): place('whoosh', t, 0, .6, -15, .03, .2)
on('kick1', 11.07, -3, .26); place('whoosh', 11.1, .1, .45, -12); on('net', 11.45, -4, 1.2); on('bounce', 11.99, -13, .4); on('fall', 11.5, -13, .6); place('cheer2', 11.6, .5, 1.0, -15, .05, .3)
# last night
for t in (12.75, 13.05): on('leather', t, -19, .25)
for i, d in enumerate((.0, .20, .40)): on('knock', 13.36 + d, -7, .17)
place('creak', 14.3, .2, 1.2, -13, .03, .3); on('leather', 15.0, -17, .4); on('cloth', 16.45, -17, .5); on('coins', 16.75, -15, .9); on('leather', 18.35, -14, .5)
for t in (18.75, 19.15): on('leather', t, -19, .25)
# the man with the notebook
on('kick2', 19.9, -20, .3); on('pencil', 21.15, -16, .4); place('shimmer', 24.35, 0, 1.3, -19, .05, .5)
on('leather', 25.3, -13, .5); on('leather', 25.8, -14, .4); on('kick1', 26.58, -11, .26); on('cloth', 27.4, -18, .5); on('leather', 28.6, -12, .5); on('leather', 29.2, -12, .5)
place('run', 29.78, 2, 1.25, -12, .03, .1); place('cloth', 31.06, 0, 1.0, -9, .01, .4); place('fall', 31.1, 0, .6, -17, .05, .3)
on('boom', 32.45, -15, .8); on('whistle', 32.98, -19, .5); on('kick2', 33.34, -16, .3); on('bare', 33.97, -14, .3)
place('run', 34.5, 1, 1.75, -11, .1, .05); bed('heart', 35.3, 38.3, 8, -17, -12, .2, .05); on('kick2', 36.46, -8, .3); on('bare', 36.46, -12, .25)
# THE SHOES DON'T
place('cloth', 37.5, 0, 1.0, -9, .01, .5); place('whoosh', 38.45, 0, 1.0, -15, .15, .4); on('leather', 38.6, -7, .6); on('boom', 39.87, -4, 1.1); on('fall', 39.87, -1, 1.0); on('gasp', 40.35, -15, .6)
# stop. gone.
for a, g in ((41.1, 41.72), (42.9, 43.46)):
    place('run', a, 3, .7, -14, .03, .1); on('kick2', g, -8, .3); on('bare', g, -12, .25); place('whoosh', g + .22, 0, .6, -11, .02, .2); place('cloth', g + .35, 0, .8, -12, .01, .4)
for t in (42.3, 44.1, 44.9, 45.6, 46.3): on('kick2', t, -19, .25); on('bare', t, -20, .3)
place('run', 44.7, 4, 2.1, -18, .05, .1); on('gasp', 47.1, -17, .5)
for t in (48.45, 48.75): on('cloth', t, -17, .25)
# the kick
for t in (49.35, 49.62, 49.85): on('bare', t, -15, .25)
on('kick1', 50.15, -1, .26); on('boom', 50.15, -10, .8); place('whoosh', 50.25, 0, 1.0, -12, .05, .4); place('spin', 51.25, 0, .85, -17, .1, .2)
place('spin', 52.45, .2, .85, -12, .05, .1); place('riser', 52.2, 2.9, 1.5, -13, .1, .02); place('whoosh', 53.3, 0, .6, -13)
on('net', 53.95, -3, 1.2); on('fall', 54.05, -11, .6); on('bounce', 54.43, -12, .4); place('cheer', 54.0, .4, 2.9, -8, .03, 1.2)
# one name
on('cloth', 57.3, -18, .4); place('pencil', 57.95, .1, 1.0, -6, .02, .1); place('shimmer', 59.5, 0, 1.0, -20, .05, .5)
for t in (60.4, 60.85, 61.25): on('bare', t, -19, .25)
on('cloth', 61.8, -21, .5); on('leather', 62.65, -15, .5); on('cloth', 65.6, -18, .5)
# the brother
place('drone', 66.5, 2, 7.0, -17, .8, .25); on('boom', 67.9, -10, 1.4); on('gasp', 68.1, -19, .5); on('boom', 69.3, -8, 1.6); bed('heart', 69.3, 72.4, 8, -18, -11, .2, .1); on('boom', 71.34, -7, 1.3)
place('whoosh', 72.5, 0, .95, -8, .03, .2)
finish()
