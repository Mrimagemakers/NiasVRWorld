"""Meta Horizon Store key art for Nia's Number Garden World.
Nia (cut from the book's Deluxe cover) rising out of the game's garden, with the exact app title."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
OUT = '/home/claude/niasvrworld/store/art'; os.makedirs(OUT, exist_ok=True)
FONT = '/home/claude/fonts/FredokaOne.ttf'
BG = Image.open('/home/claude/niasvrworld/assets/title-bg.png').convert('RGB')
TITLE = "Nia's Number Garden World"

# ── Nia, waist up, with the bottom edge faded so flowers can cover it ──
nia = Image.open('/home/claude/keyart/nia_cut.png').convert('RGBA').crop((0, 0, 1420, 1600))
import scipy.ndimage as ndi
_m = np.array(nia.split()[3]) > 12                      # anything the cut-out kept counts as Nia (the pale sleeve was half-transparent)
_m = ndi.binary_fill_holes(ndi.binary_opening(_m, iterations=2))
_lab, _n = ndi.label(_m); _sz = ndi.sum(_m, _lab, range(1, _n + 1))
_m = np.isin(_lab, 1 + np.where(_sz > 2000)[0])         # keep Nia and the butterfly, drop specks
a = np.array(Image.fromarray((_m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)
fade = np.ones(a.shape[0], np.float32)   # hard edge: Nia is cut by the bottom of the frame, like a portrait
nia.putalpha(Image.fromarray((a * fade[:, None]).astype(np.uint8)))
nia = nia.crop(nia.getbbox())

def title_layer(lines, size, gap=0.06):
    f = ImageFont.truetype(FONT, size); stroke = max(4, size // 10)
    boxes = [f.getbbox(t, stroke_width=stroke) for t in lines]
    w = max(b[2] - b[0] for b in boxes) + stroke * 6
    hs = [b[3] - b[1] for b in boxes]; H = int(sum(hs) + gap * size * (len(lines) - 1) + stroke * 6)
    txt = Image.new('L', (w, H)); out = Image.new('L', (w, H)); dt, do = ImageDraw.Draw(txt), ImageDraw.Draw(out)
    y = stroke * 3
    for t, b, h in zip(lines, boxes, hs):
        x = (w - (b[2] - b[0])) // 2 - b[0]
        do.text((x, y - b[1]), t, font=f, fill=255, stroke_width=stroke, stroke_fill=255)
        dt.text((x, y - b[1]), t, font=f, fill=255); y += h + gap * size
    grad = Image.new('RGB', (w, H)); gd = ImageDraw.Draw(grad)
    for yy in range(H):
        k = (yy % (H / len(lines))) / (H / len(lines))      # gradient restarts on every line
        gd.line([(0, yy), (w, yy)], fill=(255, int(244 - 70 * k), int(160 - 160 * k)))
    L = Image.new('RGBA', (w, H))
    sh = Image.new('RGBA', (w, H), (25, 0, 50, 0)); sh.putalpha(out.filter(ImageFilter.GaussianBlur(size // 9)).point(lambda v: int(v * .8)))
    L.alpha_composite(sh, (0, size // 30))
    ol = Image.new('RGBA', (w, H), (74, 16, 120, 0)); ol.putalpha(out); L.alpha_composite(ol)
    hl = Image.new('RGBA', (w, H), (255, 255, 255, 0)); hl.putalpha(out.filter(ImageFilter.MaxFilter(3)).point(lambda v: 0)); L.alpha_composite(hl)
    g = grad.convert('RGBA'); g.putalpha(txt); L.alpha_composite(g)
    return L

def bg_crop(w, h, fx=.5, fy=.5, zoom=1.):
    W, H = BG.size; r = w / h
    cw, ch = (W, W / r) if W / H < r else (H * r, H); cw, ch = cw / zoom, ch / zoom
    x0 = max(0, min(W - cw, fx * W - cw / 2)); y0 = max(0, min(H - ch, fy * H - ch / 2))
    return BG.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((w, h), Image.LANCZOS).convert('RGBA')

FLOWERS = BG.crop((0, int(BG.height * .80), BG.width, BG.height)).convert('RGBA')   # the garden's own front flower bed
def flowers_front(img, height_frac):
    w, h = img.size; fh = int(h * height_frac)
    strip = FLOWERS.resize((w, max(fh, int(w * FLOWERS.height / FLOWERS.width))), Image.LANCZOS)
    strip = strip.crop((0, strip.height - fh, w, strip.height))
    m = np.ones((fh,), np.float32); m[:fh // 3] = np.linspace(0, 1, fh // 3) ** 1.2
    strip.putalpha(Image.fromarray((np.array(strip.split()[3]) * m[:, None]).astype(np.uint8)))
    img.alpha_composite(strip, (0, h - fh))

def glow(img, cx, cy, rx, ry, color=(255, 230, 140), alpha=120):
    w, h = img.size; m = Image.new('L', (w, h)); ImageDraw.Draw(m).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=alpha)
    m = m.filter(ImageFilter.GaussianBlur(max(rx, ry) // 2)); t = Image.new('RGBA', (w, h), color + (0,)); t.putalpha(m); img.alpha_composite(t)

def shade(img, cx, cy, rx, ry, alpha=120):
    glow(img, cx, cy, rx, ry, (45, 10, 85), alpha)

def place_nia(img, height, cx):
    n = nia.resize((int(nia.width * height / nia.height), int(height)), Image.LANCZOS)
    w, h = img.size; x = int(cx - n.width / 2); y = h - n.height
    glow(img, cx, y + n.height * .45, n.width * .55, n.height * .5, alpha=90)
    img.alpha_composite(n, (x, y)); return (x, y, x + n.width, h)

def put_title(img, lines, size, cx, cy, max_w):
    t = title_layer(lines, size)
    if t.width > max_w: t = title_layer(lines, int(size * max_w / t.width))
    shade(img, cx, cy, t.width * .62, t.height * .7, 110)
    img.alpha_composite(t, (int(cx - t.width / 2), int(cy - t.height / 2)))
    return t.height / img.height, (cy - t.height / 2) / img.height, (cy + t.height / 2) / img.height

def save(img, name):
    p = f'{OUT}/{name}.png'; img.convert('RGB').save(p); return p

report = []
def check(name, w, h, top, bot, safe_top=.2, safe_bot=.7):
    ok = top >= safe_top - 1e-3 and bot <= safe_bot + 1e-3
    report.append(f'{name:28s} {w}x{h}  title {top:.2f}–{bot:.2f}  {"OK" if ok else "CHECK"}')

L2 = ["Nia's Number", "Garden World"]

# Cover landscape 2560x1440 — Nia left, title right
im = bg_crop(2560, 1440, fy=.5); place_nia(im, 1380, 700)
_, t, b = put_title(im, L2, 220, 1700, 1440 * .44, 1450); save(im, 'cover-landscape-2560x1440'); check('cover-landscape', 2560, 1440, t, b)

# SideQuest banner 1920x1080 — same design
im = bg_crop(1920, 1080); place_nia(im, 1040, 520)
_, t, b = put_title(im, L2, 165, 1280, 1080 * .44, 1080); save(im, 'sidequest-banner-1920x1080'); check('sidequest-banner', 1920, 1080, t, b)

# Cover square 1440x1440 — title in the upper band, Nia below
im = bg_crop(1440, 1440, fx=.5); place_nia(im, 800, 720)
_, t, b = put_title(im, L2, 160, 720, 1440 * .36, 1240); save(im, 'cover-square-1440x1440'); check('cover-square', 1440, 1440, t, b)

# Cover portrait 1008x1440
im = bg_crop(1008, 1440, fx=.5); place_nia(im, 730, 504)
_, t, b = put_title(im, ["Nia's", "Number Garden", "World"], 140, 504, 1440 * .35, 880); save(im, 'cover-portrait-1008x1440'); check('cover-portrait', 1008, 1440, t, b)

# Hero 3000x900 — title centered, Nia at the left edge (bleed area)
im = bg_crop(3000, 900, fy=.45); place_nia(im, 880, 330)
_, t, b = put_title(im, [TITLE], 160, 1500, 900 * .45, 3000 * .56); save(im, 'hero-3000x900'); check('hero', 3000, 900, t, b)

# Mini landscape 1080x360
im = bg_crop(1080, 360, fy=.45); place_nia(im, 350, 150)
_, t, b = put_title(im, L2, 56, 640, 360 * .45, 640); save(im, 'mini-landscape-1080x360'); check('mini-landscape', 1080, 360, t, b)

# Logo (transparent, max 9000x1440)
lg = title_layer(L2, 420); lg = lg.crop(lg.getbbox()); lg.save(f'{OUT}/logo-transparent.png'); report.append(f'logo-transparent {lg.size}')

# Icons: the app's launcher icon (pink "8"), plus a transparent spatialized icon
ic = Image.open('/home/claude/niasvrworld/assets/app/icon-512.png').convert('RGB')
ic.save(f'{OUT}/icon-512x512.png'); ic.resize((256, 256), Image.LANCZOS).save(f'{OUT}/icon-256x256.png')
# Spatialized icon 180x180, transparent: the app icon as a round badge with a gold ring
S = 720; badge = Image.new('RGBA', (S, S))
ring = Image.new('L', (S, S)); ImageDraw.Draw(ring).ellipse([4, 4, S - 4, S - 4], fill=255)
gold = Image.new('RGBA', (S, S), (255, 200, 40, 0)); gold.putalpha(ring); badge.alpha_composite(gold)
inner = Image.new('L', (S, S)); ImageDraw.Draw(inner).ellipse([34, 34, S - 34, S - 34], fill=255)
pic = ic.resize((S, S), Image.LANCZOS).convert('RGBA'); pic.putalpha(inner); badge.alpha_composite(pic)
badge.resize((180, 180), Image.LANCZOS).save(f'{OUT}/spatialized-icon-180x180.png')
print('\n'.join(report))
