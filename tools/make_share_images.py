"""공유 미리보기(og.jpg, 1200×630)와 홈 화면 아이콘(touch-icon.png, 180×180)을 만듭니다.
새벽 하늘 바탕 위에 제목과 찢어진 엽서를 얹습니다.
  python3 tools/make_share_images.py"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
STOPS = [(0, (43, 45, 53)), (.22, (69, 70, 79)), (.45, (102, 87, 89)), (.68, (138, 93, 85)), (.86, (174, 95, 73)), (1, (207, 122, 85))]

def dawn(w, h):
    a = np.zeros((h, w, 3), float)
    for y in range(h):
        t = y / (h - 1)
        for (t0, c0), (t1, c1) in zip(STOPS, STOPS[1:]):
            if t <= t1:
                u = (t - t0) / (t1 - t0); a[y] = np.array(c0) + (np.array(c1) - np.array(c0)) * u; break
    yy, xx = np.mgrid[0:h, 0:w]
    g = np.exp(-(((xx - w / 2) / (w * .45)) ** 2 + ((yy - h * 1.04) / (h * .32)) ** 2))
    a = a * (1 - g[..., None] * .6) + np.array([244, 163, 120]) * g[..., None] * .6
    return Image.fromarray(np.clip(a, 0, 255).astype('uint8')).convert('RGBA')

og = dawn(1200, 630)
title = Image.open('assets/img/title.png')
t = title.resize((470, int(470 * title.height / title.width)), Image.LANCZOS)
og.alpha_composite(t, ((1200 - t.width) // 2, 40))
card = Image.open('assets/img/postcard.webp').convert('RGBA')
c = card.resize((640, int(640 * card.height / card.width)), Image.LANCZOS)
sh = Image.new('RGBA', og.size, (0, 0, 0, 0))
sh.paste((10, 8, 30, 120), ((1200 - c.width) // 2 + 6, 206 + 10), c.split()[3])
og.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
og.alpha_composite(c, ((1200 - c.width) // 2, 206))
og.convert('RGB').save('assets/img/og.jpg', quality=86, progressive=True, optimize=True)

S = 4
ic = dawn(180 * S, 180 * S)
d = ImageDraw.Draw(ic)
col, w = (240, 172, 83, 255), int(4.2 * S)
k = 180 * S / 32
d.arc([9 * k, 15 * k, 23 * k, 29 * k], 180, 360, fill=col, width=w)
for (x1, y1, x2, y2) in ((4, 22, 28, 22), (8, 26, 24, 26), (16, 8, 16, 11.5), (7.5, 12.5, 9.9, 14.9), (24.5, 12.5, 22.1, 14.9)):
    d.line([x1 * k, y1 * k, x2 * k, y2 * k], fill=col, width=w)
ic.resize((180, 180), Image.LANCZOS).convert('RGB').save('assets/img/touch-icon.png', optimize=True)
print('ok')
