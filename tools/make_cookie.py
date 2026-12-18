"""tools/cookie-source.webp (배경이 투명한 포춘쿠키 사진)로 assets/img/cookie.png·webp 를 만듭니다.
  python3 tools/make_cookie.py

1. 쿠키 왼쪽 반을 뒤집어 오른쪽 반으로 씁니다. 양쪽 끝이 똑같이 좁아집니다.
2. 쪽지는 오른쪽 반 뒤에서 빠져나오게 놓고, 앞쪽 빈 종이를 늘려 글씨가 쿠키 밖으로 보이게 합니다.
3. 쿠키 몸통이 그림 한가운데 오도록 왼쪽에 빈 자리를 둡니다 (쪽지는 오른쪽으로 나옵니다).
4. tools/paint_cookie.py 로 손그림처럼 칠합니다.
"""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
CX = 650          # 가운데 접힌 골 (원본 x)
STRETCH = 150     # 쪽지 앞쪽을 늘리는 길이 (원본 px)
SLIP_DY = 30      # 쪽지를 아래로 내리는 길이
OUT_W, PAD = 1000, 16
PAINT_W = 1500    # 칠하는 해상도 (칠한 뒤 OUT_W 로 줄임)

a = np.array(Image.open('tools/cookie-source.webp').convert('RGBA'))
a[..., 3] = np.where(a[..., 3] >= 248, 255, a[..., 3])
H, W = a.shape[:2]
r, g, b, al = [a[..., i].astype(int) for i in range(4)]
xx = np.arange(W)[None, :].repeat(H, 0)

# 쪽지: 종이 색(+ 그 안의 글씨·클로버)과, 쿠키 오른쪽 끝(1170) 너머 전부
paper = (al > 100) & ((r - b) < 72) & ((r + g + b) / 3 > 165)
pm = Image.fromarray((paper * 255).astype('uint8')).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9))
slip = ((np.array(pm) > 0) & (xx >= 900)) | ((xx >= 1170) & (al > 0))
slip_a = Image.fromarray(np.where(slip, al, 0).astype('uint8')).filter(ImageFilter.MedianFilter(7))
slip_img = a.copy(); slip_img[..., 3] = np.array(slip_a)
idx = np.arange(W + STRETCH)
m = np.where(idx < 900, idx,
             np.where(idx < 1040 + STRETCH, 900 + (idx - 900) * 140 / (140 + STRETCH), idx - STRETCH)).astype(int)
slip_img = np.ascontiguousarray(slip_img[:, np.clip(m, 0, W - 1)])

# 쿠키: 왼쪽 반 + 뒤집은 왼쪽 반
left = a.copy(); left[:, CX:, 3] = 0
right = np.zeros((H, max(W, 2 * CX), 4), 'uint8')
right[:, CX:2 * CX] = left[:, :CX][:, ::-1]

cw = max(2 * CX, W + STRETCH) + 200
canvas = Image.new('RGBA', (cw, H + 200), (0, 0, 0, 0))
canvas.alpha_composite(Image.fromarray(slip_img), (100, 100 + SLIP_DY))
canvas.alpha_composite(Image.fromarray(right), (100, 100))
canvas.alpha_composite(Image.fromarray(left), (100, 100))
c = np.array(canvas)
ys, xs = np.where(c[..., 3] > 8)
c = c[ys.min():ys.max() + 1, xs.min():xs.max() + 1]

# 쿠키 몸통 가운데 = 그림 가운데
body_l, body_r = 100 + 155 - xs.min(), 100 + (2 * CX - 155) - xs.min()
body_c = (body_l + body_r) / 2
right_extent = c.shape[1] - body_c
padl = int(round(right_extent - body_c))
c = np.pad(c, ((0, 0), (max(padl, 0), 0), (0, 0)))
im = Image.fromarray(c, 'RGBA')
inner = PAINT_W - 2 * PAD
im = im.resize((inner, round(inner * im.height / im.width)), Image.LANCZOS)
out = Image.new('RGBA', (PAINT_W, im.height + 2 * PAD), (0, 0, 0, 0))
out.alpha_composite(im, (PAD, PAD))
out.save('assets/img/cookie.png', optimize=True)

subprocess.run([sys.executable, 'tools/paint_cookie.py', 'assets/img/cookie.png', 'assets/img/cookie.png'], check=True)
out = Image.open('assets/img/cookie.png')
out = out.resize((OUT_W, round(OUT_W * out.height / out.width)), Image.LANCZOS)
out.save('assets/img/cookie.png', optimize=True)
out.save('assets/img/cookie.webp', quality=88, method=6)
print('saved', out.size)
