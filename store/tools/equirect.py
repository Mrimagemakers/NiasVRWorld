import json, base64, io, numpy as np, cv2
d = json.load(open('cube-hi.json'))
names = ['front','back','left','right','up','down']
faces = []; basis = []
for k in names:
    buf = np.frombuffer(base64.b64decode(d[k]['img'].split(',')[1]), np.uint8)
    faces.append(cv2.imdecode(buf, cv2.IMREAD_COLOR))
    r, u, b = (np.array(d[k][x], np.float64) for x in ('right','up','back'))
    basis.append((r, u, -b))
S = faces[0].shape[0]; atlas = np.concatenate(faces, axis=1)
F, R, U = basis[0][2], basis[0][0], basis[0][1]      # the front view defines the panorama centre
def equirect(W, H):
    out = np.zeros((H, W, 3), np.uint8); step = 256
    lon = ((np.arange(W) + 0.5) / W - 0.5) * 2 * np.pi
    for y0 in range(0, H, step):
        ys = np.arange(y0, min(H, y0 + step)); lat = (0.5 - (ys + 0.5) / H) * np.pi
        LO, LA = np.meshgrid(lon, lat)
        dirs = (np.sin(LO) * np.cos(LA))[..., None] * R + np.sin(LA)[..., None] * U + (np.cos(LO) * np.cos(LA))[..., None] * F
        zs = np.stack([dirs @ f for (_, _, f) in basis], -1); fi = np.argmax(zs, -1)
        mx = np.zeros(LO.shape, np.float32); my = np.zeros(LO.shape, np.float32)
        for i, (r, u, f) in enumerate(basis):
            sel = fi == i
            if not sel.any(): continue
            dd = dirs[sel]; z = dd @ f
            px = np.clip(((dd @ r) / z + 1) / 2 * S - 0.5, 0, S - 1.001); py = np.clip((1 - (dd @ u) / z) / 2 * S - 0.5, 0, S - 1.001)
            mx[sel] = px + i * S; my[sel] = py
        out[y0:y0 + len(ys)] = cv2.remap(atlas, mx, my, cv2.INTER_LINEAR)
    return out
eq = equirect(7680, 3840)
import os
for q in (88, 84, 80):
    cv2.imwrite('/home/claude/niasvrworld/store/art/360-preview-equirect-7680x3840.jpg', eq, [cv2.IMWRITE_JPEG_QUALITY, q, cv2.IMWRITE_JPEG_OPTIMIZE, 1])
    sz = os.path.getsize('/home/claude/niasvrworld/store/art/360-preview-equirect-7680x3840.jpg'); print('q', q, round(sz / 1e6, 2), 'MB')
    if sz <= 2.3e6: break
cv2.imwrite('/tmp/eq_prev.jpg', cv2.resize(eq, (1600, 800)))
