"""Original, cheerful music bed for the trailer: marimba-style melody, plucked bass, soft chords, shaker.
I–V–vi–IV in C major at 120 bpm, builds up, ends on a ringing C chord."""
import numpy as np
from scipy.io import wavfile
SR, BPM, DUR = 48000, 120, 44.5
beat = 60 / BPM; N = int(SR * DUR); mix = np.zeros((N, 2))
rng = np.random.default_rng(8)
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def add(sig, t, pan=0.0, gain=1.0):
    i = int(t * SR); j = min(N, i + len(sig))
    if i >= N: return
    s = sig[:j - i] * gain
    mix[i:j, 0] += s * np.sqrt(0.5 * (1 - pan)); mix[i:j, 1] += s * np.sqrt(0.5 * (1 + pan))
def marimba(m, length=0.9):
    t = np.arange(int(SR * length)) / SR; f = hz(m)
    return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 30) + 0.12 * np.sin(2 * np.pi * 10 * f * t) * np.exp(-t * 60)) * np.exp(-t * 6) * np.minimum(1, t * 400)
def bass(m, length=0.45):
    t = np.arange(int(SR * length)) / SR; f = hz(m)
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t)) * np.exp(-t * 5) * np.minimum(1, t * 300)
def pad(ms, length):
    t = np.arange(int(SR * length)) / SR; env = np.minimum(1, t / 0.3) * np.minimum(1, (length - t) / 0.4)
    s = sum(np.sin(2 * np.pi * hz(m) * t + 0.3 * np.sin(2 * np.pi * 0.5 * t)) + 0.2 * np.sin(2 * np.pi * 2 * hz(m) * t) for m in ms)
    return s * env / len(ms)
def shaker(length=0.08):
    n = int(SR * length); x = rng.standard_normal(n); x = np.diff(np.concatenate([[0], x]))   # brighter noise
    return x * np.exp(-np.arange(n) / SR * 45)
def bell(m, length=2.5):
    t = np.arange(int(SR * length)) / SR; f = hz(m)
    return (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t * 3)) * np.exp(-t * 1.6) * np.minimum(1, t * 600)

CH = [(48, [60, 64, 67]), (43, [59, 62, 67]), (45, [60, 64, 69]), (41, [60, 65, 69])]   # C  G  Am  F
# melody motifs (MIDI, in eighth notes; None = rest), one per chord, pentatonic so it always sounds bright
MOT = [[72, 76, 79, 76, 77, 76, 74, None], [74, 79, 74, 71, 74, None, 79, 77], [76, 72, 76, 81, 79, 76, 72, None], [77, 81, 77, 72, 74, 76, 77, 79]]
bars = int(DUR // (4 * beat))
for b in range(bars):
    t0 = b * 4 * beat; root, tri = CH[b % 4]
    if t0 > 41.5: break
    lvl = min(1.0, 0.45 + b * 0.06)
    add(pad(tri, 4 * beat), t0, 0, 0.10 * lvl)
    if b >= 1:
        for k, off in enumerate([0, 1.5, 2, 3]): add(bass(root + (12 if k == 2 else 0)), t0 + off * beat, 0, 0.32 * lvl)
    if b >= 2:
        for e in range(8): add(shaker(), t0 + (e + 0.5) * beat / 2 if e % 2 == 0 else t0 + e * beat / 2, 0.3 if e % 2 else -0.3, 0.035 if e % 2 else 0.05)
    mot = MOT[b % 4]
    for e, m in enumerate(mot):
        if m is None: continue
        if b < 1 and e % 2: continue
        add(marimba(m), t0 + e * beat / 2, 0.2 * np.sin(e), 0.22)
    if b % 4 == 3: add(marimba(84, 1.2), t0 + 3.5 * beat, 0.4, 0.12)     # little sparkle at the end of each phrase
# ending: ringing C chord with a bell, then a fade
end = 42.0
for m in (60, 64, 67, 72): add(bell(m, 2.5), end, (m - 66) / 12, 0.16)
add(bass(36, 2.0), end, 0, 0.35)
fade = np.ones(N); i0 = int(43.2 * SR); fade[i0:] = np.linspace(1, 0, N - i0) ** 1.5
mix *= fade[:, None]
mix[: int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))[:, None]
mix /= np.max(np.abs(mix)) / 0.85
wavfile.write('/home/claude/trailer/out/music.wav', SR, (mix * 32767).astype(np.int16))
print('music', DUR, 's')
