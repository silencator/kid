"""Sound for the test: wind and birds are made here, the hits come from ../clubs/audio/sfx (not in the repository)."""
import numpy as np, subprocess, wave
SR = 48000; N = SR * 10; out = np.zeros(N); rng = np.random.default_rng(4); t = np.arange(N) / SR
def load(n, a=0, d=None):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'../clubs/audio/sfx/{n}.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    x = np.frombuffer(r, np.float32)[int(a * SR):].astype(float); x = x[:int(d * SR)] if d else x; return x / (np.abs(x).max() + 1e-9)
def on(x, at, db, fade=.02):
    x = x.copy(); f = int(fade * SR); x[-f:] *= np.linspace(1, 0, f); i = int(at * SR); m = min(len(x), N - i); out[i:i + m] += x[:m] * 10 ** (db / 20)
first = lambda x: max(0, np.argmax(np.abs(x) > .35) / SR - .01)
w = np.convolve(rng.standard_normal(N), np.ones(160) / 160, 'same'); w /= np.abs(w).max(); out += w * .05 * (1 + .5 * np.sin(t * .9))
for k in range(17):
    a, f0 = rng.uniform(0, 9.5), rng.uniform(2600, 4300); d = rng.uniform(.06, .13); s = np.arange(int(d * SR)) / SR
    for j in range(rng.integers(1, 4)): on(np.sin(2 * np.pi * (f0 * s + 2600 * s * s * rng.choice([-1, 1]))) * np.sin(np.pi * s / d) ** 2, min(9.7, a + j * .15), -33)
K = load('kick2'); on(K[int(first(K) * SR):], 6.63, -2, .2)
for s in [5.88, 6.11, 6.40]: on(load('bare', 0, .25) if s else 0, s, -17)
W = load('whoosh'); on(W[:int(.8 * SR)], 6.68, -13, .3); on(load('cloth', 0, .6), 7.06, -13, .2)
F = load('flap'); on(F[int(first(F) * SR):][:int(.9 * SR)], 8.18, -5, .4); L = load('fall'); on(L[int(first(L) * SR):], 8.37, -9, .3)
M = load('m_rise', 0, 10); on(M, 0, -17, 1.2); on(load('cloth', 0, .4), 1.95, -15, .2)
out = np.tanh(out * .95); wave_ = (np.clip(out, -1, 1) * 32767).astype('<i2'); f = wave.open('out/mix2.wav', 'wb'); f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes(wave_.tobytes()); print('ok')
