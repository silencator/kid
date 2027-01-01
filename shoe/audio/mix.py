import sys; sys.path.insert(0, 'tools'); from mixlib import *; setup(75)
T1, GL, T2, T3, HIT = 4.30, 5.95, 24.36, 41.87, 51.12
# the street, from second 0 and back again at the end so the video loops
bed('play', 0, 49.9, 6, -27, -21, .003, .3); bed('play', 55.9, 71.0, 60, -28, -23, .4, .5); bed('birds', 57.9, 71.0, 12, -27, -22, .4, .5); bed('play', 74.2, 75, 5.2, -25, -21, .3, .003)
# quiet music: funny / mysterious when he finds and reads the boot / rising for the last kick / NOTHING just before the belly / warm for the old man / dark at the end
music('m_funny', 0, 28.1, 0, -21, -15, .003, .15); music('m_myst', 28.15, 40.2, 0, -20, -14, .15, .2)
music('m_rise', 40.35, 50.05, 5.3, -20, -14, .2, .03); music('m_funny', 55.9, 58.0, 8, -21, -15, .05, .2); music('m_warm', 58.1, 71.0, 0, -20, -14, .4, .25)
# three kicks
for t in (.12, .62, 1.15, 1.7, 2.2): on('scuff', t, -20, .3)
on('leather', 1.2, -18, .5); on('cloth', 2.7, -20, .5)
on('kick1', T1, -4, .8); place('whoosh', T1 + .35, 0, .6, -16); on('smash', GL, -3, 1.9); place('shards', GL + .25, .1, 1.6, -12, .05, .6); on('bounce', GL + .42, -15, .3)
on('hey', 6.95, -14, 1.0); place('whoosh', 7.0, 0, .4, -20)
on('land', 8.75, -16, .3)
# yesterday
on('kick2', 10.55, -19, .3); on('kick2', 13.0, -18, .3); on('hitbelly', 13.40, -7, .45)
on('rope', 14.05, -14, .9); on('cloth', 15.98, -16, .4); on('gasp', 16.5, -14, .7); place('laugh', 17.0, 4, 1.3, -17, .05, .3); place('cheer', 17.6, .6, .75, -19, .1, .3)
on('bounce', 18.9, -14, .3); on('hitbelly', 19.68, -5, .45); on('bounce', 20.35, -18, .3)
# the boot flies off
for t in (20.75, 21.35, 21.95, 22.55, 23.15, 23.75): on('scuff', t, -18, .3)
on('leather', 21.5, -12, .8); on('leather', 22.3, -14, .6)
on('kick2', T2, -9, .5); place('whoosh', T2 + .12, .0, .6, -9); place('spin', T2 + .25, .1, .85, -13, .05, .1)
on('bootdrop', 25.47, -3, .38); on('land', 25.5, -10, .4); on('bootdrop', 25.72, -15, .3)
place('laughbig', 25.92, 0, 1.55, -11, .03, .5); place('laugh', 26.5, 8, .95, -16, .05, .4)
on('leather', 27.75, -12, .6)
# the shed, the clue
on('scuff', 28.4, -20, .3); place('shimmer', 29.95, 0, 1.6, -18, .05, .7); on('leather', 31.0, -16, .6)
on('leather', 33.4, -13, .8); on('leather', 34.9, -13, .7); place('shimmer', 35.5, .2, 1.2, -19, .05, .5)
on('kick3', 37.85, -19, .3); on('kick3', 39.35, -17, .3)
# the last kick
bed('heart', 40.35, 41.7, 8, -17, -12, .2, .1)
for t in (40.5, 40.95, 41.35): on('scuff', t, -17, .3)
on('kick3', T3, -1, 1.2); place('whoosh', T3 + .2, 0, .8, -11); place('spin', 42.65, 0, 1.6, -18, .1, .4)
place('cheer', 44.55, .5, 1.95, -12, .05, .35)
place('slow', 46.5, 0, 1.6, -13, .1, .2); place('whoosh', 47.2, 0, .8, -13, .05, .2); place('spin', 48.0, .3, 1.0, -16, .05, .2); on('cloth', 49.05, -11, .5); on('thud', 49.55, -9, .24)
# silence, then the belly
on('boom', HIT, -6, 1.1); on('hitbelly', HIT, 0, .45); on('bounce', 52.02, -8, .35); on('bounce', 52.42, -14, .3)
place('cheer', 56.05, 0, 2.3, -7, .03, .8); on('land', 56.5, -17, .25); on('land', 57.25, -14, .3); on('land', 57.85, -16, .3)
# the old man
for t in (59.35, 59.95): on('scuff', t, -15, .35)
on('leather', 64.5, -13, .8); on('cloth', 67.0, -19, .5); place('shimmer', 68.55, 0, 1.3, -19, .05, .5)
# somebody is watching
on('gasp', 71.9, -17, .5); place('omen', 72.24, 0, 1.95, -11, .04, .35); on('bounce', 72.5, -19, .3); on('leather', 73.5, -16, .6)
place('whoosh', 74.15, 0, .8, -9, .02, .2)
finish()
