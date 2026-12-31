import sys; sys.path.insert(0, 'tools'); from mixlib import *; setup(84)
# the street: boys playing far away, from second 0, and back again at the very end so the video loops
bed('play', 0, 62.0, 6, -27, -21, .003, .3); bed('play', 67.8, 72.9, 70, -27, -22, .2, .25); bed('play', 83.05, 84, 5.05, -25, -21, .35, .003)
# quiet music: funny / mysterious when he sees the foot / rising for the penalty / NOTHING before the step / pizzicato after / shed
music('m_funny', 0, 24.0, 0, -21, -15, .003, .1); music('m_pizz', 24.0, 31.7, 0, -21, -15, .05, .15); music('m_myst', 31.8, 37.5, 0, -20, -14, .1, .15)
music('m_rise', 37.5, 55.85, 14, -20, -14, .4, .03); music('m_pizz', 60.9, 71.3, 0, -21, -15, .02, .1); music('m_myst', 72.95, 82.35, 1, -20, -15, .3, .25)
# HOOK
on('dive', .22, -13, .6); on('hitbelly', .44, -5, .4); on('bounce', 1.02, -12, .4); place('whoosh', 1.36, 0, .5, -24)
on('bounce', 7.62, -17, .3)
place('laugh', 10.62, 0, 3.0, -13, .05, .5); on('sit', 12.72, -9, .35)
on('scuff', 15.55, -11, .5); on('scuff', 16.5, -18, .4)
# HUNDRED DAYS
on('kick2', 19.25, -14, .35); on('scuff', 19.9, -20, .4); on('kick2', 20.3, -17, .3); place('whoosh', 20.68, 0, .4, -21)
hl, hb, hf = wt('leg'), wt('belly', 1), wt('face')
on('hitleg', hl, -5, .4); on('bounce', hl + .42, -16, .3); on('hitbelly', hb, -5, .45); on('hitface', hf, -4, .35); on('bounce', hf + .75, -18, .3)
place('cheer', 24.8, .3, 2.0, -17, .15, .5)
for i in range(4): on('scuff', 28.2 + i * .56, -22, .3)
# THE FOOT
for t in (33.12, 33.45, 33.8): on('scuff', t, -19, .3)
on('land', 34.42, -9, .5); place('whoosh', 34.82, 0, .5, -17); on('land', 35.92, -12, .4); on('land', 36.3, -12, .4)
# BIG BOYS
for i in range(7): on('land', 37.62 + i * .27, -17, .25)
on('hitleg', 40.72, -14, .35)
for t in (43.72, 44.12, 44.52): on('sit', t, -13, .2)
on('bounce', 45.12, -13, .3); on('whistle', 45.95, -18, .7); bed('heart', 46.0, 52.2, 8, -17, -12, .4, .1)
on('land', 50.85, -7, .5); place('slow', 51.3, 0, 1.0, -17, .05, .4)
# THE SHOT
on('kick1', 52.42, -2, .9); on('dive', 53.35, -9, 1.0); place('slow', 54.3, .2, 1.55, -12, .1, .03)
# silence, then one step
on('scuff', wt('step') + .22, -7, .5); on('land', wt('step') + .84, -9, .45)
bm = wt('boom') + .06; on('boom', bm, -4, 1.4); on('hitbelly', bm, 0, .45); on('bounce', 60.02, -9, .35); on('bounce', 60.45, -14, .3)
place('cheer', 60.98, 0, 2.2, -8, .02, .7); on('bounce', 61.4, -20, .2)
place('angry', 67.85, 2, 1.7, -19, .1, .4); place('whoosh', 69.7, 0, .5, -18)
# RUN
place('run', 70.55, 1, 1.35, -7, .02, .1); place('angry', 70.6, 6, 1.6, -15, .05, .4); place('whoosh', 71.66, 0, .5, -11)
on('door', 72.24, -9, .9); place('run', 72.2, 3, .7, -13, .02, .15); on('land', 72.86, -10, .5)
# BOOT
on('blow', 77.72, -10, 1.0); on('dust', 77.85, -17, 1.0); place('shimmer', 75.65, 0, 2.2, -19, .1, .8); place('leather', 78.95, 1, 1.3, -11, .05, .3); place('shimmer', 81.95, 0, 1.5, -13, .02, .6)
place('whoosh', 83.02, 0, .9, -9, .02, .2)
finish()
