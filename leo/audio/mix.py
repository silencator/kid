import sys; sys.path.insert(0, 'tools'); from mixlib import *; setup(82.5)
# the pitch: children playing far away from second 0, and back at the very end so the video loops
bed('play', 0, 68.2, 6, -28, -22, .003, .3); bed('birds', 0, 68.2, 3, -34, -28, .003, .3); bed('play', 74.95, 77.55, 80, -30, -25, .3, .3); bed('birds', 73.8, 77.55, 20, -32, -27, .3, .3); bed('play', 81.5, 82.5, 5.0, -26, -22, .3, .003)
# quiet music: funny / nothing before "Put. Him. In." / pizzicato / silence for the ball / rising for the dribble / warm for the old coach / soft for the end
music('m_funny', 0, 22.1, 0, -21, -15, .003, .15); music('m_pizz', 22.4, 27.9, 0, -21, -15, .1, .1)
music('m_funny', 31.8, 46.35, 2, -21, -15, .1, .15); music('m_epic', 50.2, 68.2, 24, -20, -14, .35, .4)
music('m_warm', 68.25, 77.4, 8, -20, -14, .3, .4); music('m_soft', 77.55, 81.6, 0, -19, -14, .2, .3); music('m_funny', 81.6, 82.5, 23.1, -23, -17, .3, .003)
# HOOK
place('cloth', .1, 1, .8, -16, .05, .3); place('whoosh', 1.2, 0, .4, -25); on('step', 3.67, -6, .4); place('cloth', 5.5, 3, .6, -18, .05, .2); place('cloth', 6.2, 5, .6, -19, .05, .2)
on('step', 8.95, -15, .3); place('run', 9.98, 1, .8, -10, .02, .15); place('whoosh', 10.25, 0, .5, -16); place('cloth', 10.9, 8, .7, -16, .05, .2); on('step', 12.05, -14, .2); on('step', 12.36, -14, .2)
# FIVE MINUTES AGO
place('whoosh', 12.8, 0, .5, -20); on('pass', 13.4, -24, .4); on('pass', 14.3, -25, .4); place('cloth', 15.3, 2, .4, -20, .05, .2)
place('cloth', 17.75, 6, .5, -18, .05, .2); place('slow', 18.75, .3, .6, -26, .1, .2); place('cloth', 19.45, 9, .5, -18, .05, .2); place('shimmer', 20.25, 0, .9, -23, .02, .5)
# PUT HIM IN
place('cloth', 26.3, 4, .6, -16, .05, .3); bed('heart', 28.0, 31.75, 8, -18, -12, .2, .2)
for t, g, d in ((29.93, -13, .45), (30.45, -11, .45), (30.96, -6, 1.1)): on('boom', t, g, d)
place('cloth', 32.0, 7, .6, -17, .05, .3); place('whoosh', 33.45, 0, .4, -20)
# THE FIRST BALL
T1, PAST, T2, HIT = 36.815, 39.98, 46.937, 48.282
place('run', T1 - .9, 2, .85, -15, .1, .05); on('kick', T1, -3, .6); place('roll', T1 + .12, 2, 3.9, -17, .1, .5)
place('laugh', 40.85, 0, 2.0, -11, .05, .6); place('cloth', 42.45, 3, .5, -18, .05, .2)
# THE SECOND BALL: the music stops, only the ball
place('run', T2 - .55, 5, .5, -15, .1, .05); on('kick', T2, -2, .6); place('roll', T2 + .1, 6, HIT - T2 - .1, -11, .1, .03); on('pass', HIT, -1, .5); on('step', HIT, -9, .3)
place('slow', 49.0, 0, 1.0, -22, .05, .5); on('pass', 50.55, -20, .25); on('pass', 51.2, -21, .25)
# GONE: one tap for every touch of his left foot
def taps(at, end, s0, v, g, st=.524):
    n = 0
    while True:
        t = at + ((n + .5) * st - s0) / v; n += 1
        if t >= end: break
        if t > at + .03: on('pass', t, g, .22)
taps(51.767, 52.98, .10, 1.0, -11); place('run', 51.8, 1, 1.15, -15, .1, .05); place('whoosh', 53.0, 0, .55, -10); taps(52.983, 53.61, 1.45, 2.1, -10); on('slide', 53.02, -13, .5)
place('run', 53.65, 6, .65, -13, .05, .05); taps(53.617, 54.33, .1, 1.7, -12); place('whoosh', 54.36, 0, .55, -9); taps(54.333, 55.05, 2.25, 2.1, -10); on('slide', 54.4, -14, .5)
for t in (55.2, 55.58): on('boom', t, -15, .35); on('step', t, -8, .3)
taps(55.65, 56.6, .55, .75, -13); taps(56.6, 57.45, 1.55, 2.35, -10); place('whoosh', 56.75, 0, .6, -13); taps(57.45, 58.68, 4.05, 2.35, -10); place('whoosh', 57.6, 0, .6, -15)
# KICK IT
place('run', 58.7, 3, 2.8, -12, .05, .2); bed('crowd', 58.7, 62.2, 10, -25, -18, .5, .4); taps(62.317, 63.4, .5, 1.35, -11); taps(63.4, 64.33, 0, 1.35, -13); taps(64.333, 64.98, .3, 1.35, -8)
place('cloth', 65.0, 2, .6, -14, .03, .2); on('pass', 65.05, -17, .25); place('cheer', 67.2, 0, 1.6, -19, .3, .7)
# YEARS LATER
place('shimmer', 70.65, 0, 1.0, -20, .05, .5); place('whoosh', 72.35, 0, .9, -14, .1, .3); on('boom', 72.7, -7, 1.5); place('cheer', 72.95, 0, 1.6, -13, .3, .8); place('shimmer', 73.0, 0, 1.8, -17, .05, .8)
for i in range(5): on('step', 75.05 + i * .5, -21, .25)
place('slide', 78.6, 0, .55, -14, .05, .1); on('pass', 79.12, -13, .3); on('boom', 80.25, -13, 1.2)
place('whoosh', 81.5, 0, .95, -11, .05, .2)
finish()
