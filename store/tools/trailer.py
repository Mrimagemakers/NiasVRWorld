"""Store trailer for Nia's Number Garden World — 1920x1080, 30 fps, ~44 s.
Real in-game screenshots with slow camera moves, captions for muted autoplay, key art at start and end."""
import os, sys, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS, XF = 1920, 1080, 30, 0.6            # crossfade seconds
ROOT = '/home/claude/niasvrworld/store'
SH = f'{ROOT}/screenshots'; ART = f'{ROOT}/art'
OUT = '/home/claude/trailer/out'; os.makedirs(OUT, exist_ok=True)
FONT = '/home/claude/fonts/FredokaOne.ttf'

# (image, seconds, caption, zoom from→to, focus x/y from→to)
SCENES = [
    (f'{ART}/cover-landscape-2560x1440.png', 4.0, None, (1.00, 1.06), (.5, .5, .5, .5)),
    (f'{SH}/02-magic-gate.png', 4.0, 'Step into the Number Garden', (1.04, 1.16), (.5, .55, .5, .45)),
    (f'{SH}/03-nia-brown.png', 4.0, 'Meet Nia and her friends', (1.45, 1.25), (.52, .45, .52, .45)),
    (f'{SH}/04-freddy-the-fraction-fox.png', 3.5, 'Freddy the Fraction Fox', (1.02, 1.12), (.45, .5, .55, .5)),
    (f'{SH}/05-gwenda-the-fairy.png', 3.5, 'Gwenda the Fairy', (1.10, 1.02), (.55, .5, .45, .5)),
    (f'{SH}/09-addie-addition-game.png', 4.5, 'Play fun math games', (1.00, 1.07), (.5, .5, .5, .5), .11),
    (f'{SH}/08-the-addition-bridgech-3.png', 4.0, 'Explore places from the book', (1.04, 1.14), (.5, .5, .5, .5)),
    (f'{SH}/10-world-map.png', 4.0, 'Tap the map to go anywhere', (1.00, 1.10), (.45, .5, .45, .5)),
    (f'{SH}/07-the-pattern-pondch-10.png', 4.0, 'Hunt for the Golden 8s', (1.12, 1.02), (.5, .5, .5, .5)),
    (f'{SH}/06-story-library-bookshopnew.png', 4.0, 'Step inside in VR', (1.02, 1.12), (.5, .5, .5, .5)),
    ('END', 5.0, None, (1.0, 1.0), (.5, .5, .5, .5)),
]

def load(p):
    im = cv2.imread(p, cv2.IMREAD_COLOR)
    return im

def caption_layer(text, ypos=0.80):
    """gold words, purple outline, on a soft dark band — readable with the sound off"""
    f = ImageFont.truetype(FONT, 96); stroke = 9
    L = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(L)
    bb = d.textbbox((0, 0), text, font=f, stroke_width=stroke); tw, th = bb[2] - bb[0], bb[3] - bb[1]
    cy = int(H * ypos)
    band = Image.new('L', (W, H)); ImageDraw.Draw(band).rounded_rectangle([W / 2 - tw / 2 - 70, cy - th / 2 - 40, W / 2 + tw / 2 + 70, cy + th / 2 + 46], 60, fill=150)
    band = band.filter(ImageFilter.GaussianBlur(28)); bl = Image.new('RGBA', (W, H), (30, 6, 60, 0)); bl.putalpha(band); L.alpha_composite(bl)
    x, y = W / 2 - tw / 2 - bb[0], cy - th / 2 - bb[1]
    d = ImageDraw.Draw(L)
    d.text((x, y + 6), text, font=f, fill=(20, 0, 40, 160), stroke_width=stroke, stroke_fill=(20, 0, 40, 160))
    d.text((x, y), text, font=f, fill=(255, 214, 64, 255), stroke_width=stroke, stroke_fill=(74, 16, 120, 255))
    a = np.array(L).astype(np.float32)
    return a[..., [2, 1, 0]], a[..., 3:4] / 255.0          # BGR, alpha

def end_card():
    base = cv2.resize(load(f'{ART}/cover-landscape-2560x1440.png'), (W, H), interpolation=cv2.INTER_AREA)
    L = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(L)
    f = ImageFont.truetype(FONT, 46); t = 'From the book Nia and the Number Garden by Darnell E. Clark'
    bb = d.textbbox((0, 0), t, font=f, stroke_width=5); tw = bb[2] - bb[0]
    d.text(((W - tw) / 2 - bb[0], H * 0.83), t, font=f, fill=(255, 255, 255, 255), stroke_width=5, stroke_fill=(74, 16, 120, 255))
    a = np.array(L).astype(np.float32); al = a[..., 3:4] / 255.0
    return (base * (1 - al) + a[..., [2, 1, 0]] * al).astype(np.uint8)

def ease(u): return u * u * (3 - 2 * u)

def view(img, z, fx, fy):
    h, w = img.shape[:2]; s = max(W / w, H / h) * z
    cx, cy = fx * w, fy * h
    # keep the crop inside the picture
    half_w, half_h = W / (2 * s), H / (2 * s)
    cx = min(max(cx, half_w), w - half_w); cy = min(max(cy, half_h), h - half_h)
    M = np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def scene_frames(i):
    p, dur, cap, (z0, z1), (fx0, fy0, fx1, fy1), *ex = SCENES[i]
    img = end_card() if p == 'END' else load(p)
    capl = caption_layer(cap, ex[0] if ex else 0.80) if cap else None
    n = int(round(dur * FPS))
    for k in range(n):
        u = ease(k / max(1, n - 1)) if p != 'END' else 0
        fr = view(img, z0 + (z1 - z0) * u, fx0 + (fx1 - fx0) * u, fy0 + (fy1 - fy0) * u) if p != 'END' else img.copy()
        if capl is not None:
            t = k / FPS; a = min(1, max(0, (t - 0.35) / 0.35)) * min(1, max(0, (dur - 0.15 - t) / 0.35))
            if a > 0:
                lift = int((1 - a) * 18)
                c, al = capl
                if lift: c = np.roll(c, lift, 0); al = np.roll(al, lift, 0)
                fr = (fr * (1 - al * a) + c * al * a).astype(np.uint8)
        yield fr

def render(i, frames_from_prev=None):
    """one mp4 per scene; scene i starts with a crossfade from the end of scene i-1"""
    tmp = f'{OUT}/s{i:02d}.tmp.mp4'; dst = f'{OUT}/s{i:02d}.mp4'
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-r', str(FPS), tmp], stdin=subprocess.PIPE)
    nx = int(XF * FPS)
    prev = list(frames_from_prev) if frames_from_prev is not None else None
    last = []
    p, dur = SCENES[i][0], SCENES[i][1]
    n = int(round(dur * FPS))
    for k, fr in enumerate(scene_frames(i)):
        if prev is not None and k < nx:
            a = (k + 1) / (nx + 1); fr = cv2.addWeighted(prev[k], 1 - a, fr, a, 0)
        if i == 0 and k < 12: fr = (fr * (k / 12)).astype(np.uint8)                     # fade in from black
        if i == len(SCENES) - 1 and k >= n - 20: fr = (fr * ((n - 1 - k) / 20)).astype(np.uint8)   # fade out
        ff.stdin.write(fr.tobytes())
    ff.stdin.close(); rc = ff.wait()
    if rc == 0: os.replace(tmp, dst)
    return rc

def tail_frames(i):
    """frames that continue scene i past its end, for the crossfade into scene i+1"""
    p, dur, cap, (z0, z1), (fx0, fy0, fx1, fy1), *ex = SCENES[i]
    img = end_card() if p == 'END' else load(p); capl = None
    out = []
    for k in range(int(XF * FPS)):
        fr = view(img, z1, fx1, fy1)
        out.append(fr)
    return out

if __name__ == '__main__':
    if sys.argv[1:] and sys.argv[1] == 'stills':
        for i in map(int, sys.argv[2:]):
            frs = list(scene_frames(i)); cv2.imwrite(f'/tmp/still{i}.jpg', frs[len(frs) // 2])
        sys.exit()
    for i in range(len(SCENES)):
        rc = render(i, tail_frames(i - 1) if i > 0 else None); print('scene', i, 'rc', rc, flush=True)
