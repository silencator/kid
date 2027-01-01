"""Mixing helpers, from Smart. In <video>/audio/mix.py:
  import sys; sys.path.insert(0, '../tools'); from mixlib import *; setup(TOTAL_seconds)      # run inside the video folder
  bed('wind', 0, 80, 0, -26, -20)                 # name, from, to, start in file, dB under voice, dB in gaps
  music('theme', 0, 41.2, 0)                      # quiet; steps back for the voice AND for every effect by itself
  on('crunch', wt('steps') + .2, -8, .5)          # loudest moment of the sound lands on that time
  finish()                                        # audio/mix_pre.wav; then bash ../tools/master.sh -> audio/mix.wav"""
import json, os, re, subprocess, wave, numpy as np
SR = 48000; D = 'audio'
def load(f):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
def db(x): return 10 ** (x / 20)
def setup(total):
    global N, voice, vref, speakS, bus, mus, SFX, _W
    N = int(total * SR); voice = load(f'{D}/voice.wav')[:N]; n0 = len(voice); voice = np.pad(voice, ((0, N - n0), (0, 0)))
    # level ride: ElevenLabs takes get quieter towards the end
    w = np.sqrt((voice[:N // 960 * 960].reshape(-1, 960, 2) ** 2).mean((1, 2))); t = (np.arange(len(w)) + .5) * .02
    def lev(c): s = w[np.abs(t - c) < 4]; s = s[s > s.max() * .05]; return np.sqrt((s ** 2).mean()) if len(s) else np.nan
    c = np.arange(0, total, 2.); l = np.array([lev(min(x, n0 / SR - 1)) for x in c]); ref = np.sqrt(np.nanmean(l ** 2)); l = np.where(np.isfinite(l), l, ref)
    voice = voice * np.interp(np.arange(N) / SR, c, np.clip(ref / l, db(-6), db(6)))[:, None].astype(np.float32)
    env = np.sqrt((np.abs(voice).mean(1)[:N // 960 * 960].reshape(-1, 960) ** 2).mean(1)); act = env > env.max() * db(-30); vref = np.sqrt((env[act] ** 2).mean())
    s = np.repeat(act.astype(np.float32), 20); out = np.zeros_like(s); g = 0.
    for i, v in enumerate(s): g += (v - g) * (1 - np.exp(-1 / (40 if v > g else 350))); out[i] = g
    speakS = np.interp(np.arange(N), np.arange(len(out)) * 48, out); bus = np.zeros((N, 2), np.float32); mus = np.zeros((N, 2), np.float32)
    SFX = {f[:-4]: load(f'{D}/sfx/{f}') for f in sorted(os.listdir(f'{D}/sfx')) if f.endswith('.mp3')}
    _W = json.load(open(f'{D}/words.json'))['audio/voice.wav'] if os.path.exists(f'{D}/words.json') else []
def _n(s): return re.sub(r"[^a-z0-9']", '', s.lower())
def wt(word, n=1, end=False): return [w for w in _W if _n(w[0]) == word][n - 1][2 if end else 1]
def _a(x): return SFX[x] if isinstance(x, str) else x
def place(x, at, src_from=0., dur=None, gain_db=0., fade_in=.01, fade_out=.05):
    x = _a(x)[int(src_from * SR):]; x = (x[:int(dur * SR)] if dur else x).copy(); m = np.abs(x).mean(1); k = len(m) // 2400 * 2400
    if k: x *= vref / (np.sqrt((m[:k].reshape(-1, 2400) ** 2).mean(1)).max() + 1e-9)
    fi, fo = min(len(x), int(fade_in * SR)), min(len(x), int(fade_out * SR))
    if fi: x[:fi] *= np.linspace(0, 1, fi)[:, None]
    if fo: x[-fo:] *= np.linspace(1, 0, fo)[:, None]
    i = max(0, int(at * SR)); j = min(N, i + len(x))
    if j > i: bus[i:j] += x[:j - i] * db(gain_db)
def bed(x, at, end, src_from, under_db, gap_db, fade_in=.3, fade_out=.15, to=None):
    x = _a(x); seg = x[int(src_from * SR):]; i = int(at * SR); need = min(N, int(end * SR)) - i
    while len(seg) < need: seg = np.concatenate([seg, x])
    seg = seg[:need].copy(); seg *= vref / np.sqrt((seg ** 2).mean() + 1e-12); fi, fo = int(fade_in * SR), int(fade_out * SR)
    if fi: seg[:fi] *= np.linspace(0, 1, fi)[:, None]
    if fo: seg[-fo:] *= np.linspace(1, 0, fo)[:, None]
    (bus if to is None else to)[i:i + need] += seg * (db(gap_db) + (db(under_db) - db(gap_db)) * speakS[i:i + need])[:, None]
def music(x, at, end, src_from=0., under_db=-20, gap_db=-14, fade_in=.4, fade_out=.25): bed(x, at, end, src_from, under_db, gap_db, fade_in, fade_out, mus)
def onset(x): m = np.abs(_a(x)).mean(1); k = len(m) // 480 * 480; return float(np.argmax((m[:k].reshape(-1, 480) ** 2).mean(1))) * .01
def on(x, t, g, d, lead=.06): o = onset(x); l = min(lead, o, t); place(x, t - l, o - l, d + l, g, min(.02, l / 2 + .001), d * .5)
def finish():
    # effects push the music down by up to 8 dB: fast down (15 ms), slowly back (400 ms)
    k = N // 480; e = np.sqrt((bus[:k * 480].reshape(k, 960) ** 2).mean(1)) / vref; want = np.clip((e - .12) / .5, 0, 1); g = np.zeros(k); s = 0.
    for i, v in enumerate(want): s += (v - s) * (1 - np.exp(-10 / (15 if v > s else 400))); g[i] = s
    duck = db(-8 * np.interp(np.arange(N), np.arange(k) * 480, g))[:, None]
    y = np.clip(voice + bus + mus * duck, -4, 4); y = y / max(1, np.abs(y).max() / .98)
    with wave.open(f'{D}/mix_pre.wav', 'wb') as o: o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((y * 32767).astype('<i2').tobytes())
