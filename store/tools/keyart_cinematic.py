"""Meta store covers from the new cinematic key art (Meshy · GPT Image 2, upscaled)."""
import sys; sys.argv = ['x']
exec(open('/home/claude/keyart/keyart.py').read().split('# Cover landscape 2560x1440')[0])   # reuse title_layer, shade, etc.
from PIL import Image
K = '/home/claude/keyart2/'
def fit(src, w, h, fx=.5, fy=.5):
    im = Image.open(K + src).convert('RGB'); W, H = im.size; r = w / h
    cw, ch = (W, W / r) if W / H < r else (H * r, H)
    x0 = max(0, min(W - cw, fx * W - cw / 2)); y0 = max(0, min(H - ch, fy * H - ch / 2))
    return im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((w, h), Image.LANCZOS).convert('RGBA')
def title(img, lines, size, cx, cy, maxw):
    t = title_layer(lines, size)
    if t.width > maxw: t = title_layer(lines, int(size * maxw / t.width))
    img.alpha_composite(t, (int(cx - t.width / 2), int(cy - t.height / 2)))
    return (cy - t.height / 2) / img.height, (cy + t.height / 2) / img.height
rep = []
def out(img, name, tb):
    img.convert('RGB').save(f'{OUT}/{name}.png'); rep.append(f'{name:28s} title {tb[0]:.2f}-{tb[1]:.2f} ' + ('OK' if tb[0] >= .2 and tb[1] <= .7 else 'CHECK'))
L2 = ["Nia's Number", "Garden World"]
im = fit('wide.png', 2560, 1440); out(im, 'cover-landscape-2560x1440', title(im, L2, 200, 1790, 1440 * .36, 1250))
im = fit('wide.png', 1920, 1080); out(im, 'sidequest-banner-1920x1080', title(im, L2, 150, 1340, 1080 * .36, 940))
im = fit('square.png', 1440, 1440); out(im, 'cover-square-1440x1440', title(im, L2, 124, 720, 1440 * .325, 1100))
im = fit('poster.png', 1008, 1440, fy=.5); out(im, 'cover-portrait-1008x1440', title(im, L2, 112, 504, 1440 * .315, 880))
im = fit('wide.png', 3000, 900, fy=.42); out(im, 'hero-3000x900', title(im, ["Nia's Number", "Garden World"], 150, 2110, 900 * .45, 1150))
im = fit('wide.png', 1080, 360, fy=.42); out(im, 'mini-landscape-1080x360', title(im, L2, 60, 690, 360 * .45, 560))
im = fit('wide.png', 2560, 1440); out(im, 'trailer-cover-2560x1440', title(im, L2, 200, 1790, 1440 * .36, 1250))
print('\n'.join(rep))
