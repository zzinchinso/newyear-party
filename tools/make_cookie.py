"""tools/cookie-source.webp (배경이 투명한 포춘쿠키 사진)로 assets/img/cookie.png·webp 를 만듭니다.
  python3 tools/make_cookie.py

1. 쿠키 왼쪽 반을 뒤집어 오른쪽 반으로 씁니다. 양쪽 끝이 똑같이 좁아집니다.
2. 쪽지는 오른쪽 반 뒤에서 빠져나오게 놓고, 앞쪽을 빈 종이로 곧게 이어 붙여 글씨가 쿠키 밖으로 보이게 합니다.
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

# 쪽지: 쿠키 오른쪽 끝(x 1170) 너머는 원본 그대로 쓰고, 그 앞쪽은 위아래 가장자리를
# 곧게 이어 빈 종이로 새로 칠합니다. 그래서 쪽지가 쿠키 안에서 한 장으로 이어져 나옵니다.
# 쪽지 전체를 STRETCH 만큼 오른쪽으로 옮겨 글씨가 쿠키 밖으로 보이게 합니다.
E = 1205
slip_img = np.zeros((H, W + STRETCH, 4), 'uint8')
slip_img[:, E + STRETCH:] = a[:, E:W]
cols = range(E, E + 90)
tops = np.array([np.where(al[:, x] > 128)[0].min() for x in cols])
bots = np.array([np.where(al[:, x] > 128)[0].max() for x in cols])
kt, bt = np.polyfit(np.array(cols), tops, 1); kb, bb = np.polyfit(np.array(cols), bots, 1)
patch = a[int(tops.mean()) + 20:int(bots.mean()) - 20, E + 30:E + 60, :3].reshape(-1, 3)
patch = patch[patch.mean(1) > np.median(patch.mean(1)) - 10]        # 글씨 빼고 종이색만
paper_c = np.median(patch, axis=0)
yy = np.arange(H)[:, None]
for nx in range(E + STRETCH - 1, 1010, -1):
    x = nx - STRETCH                    # 원본 기준 위치 (직선 연장)
    t, bo = kt * x + bt, kb * x + bb
    cov = np.clip(np.minimum(yy[:, 0] - t + .5, bo - yy[:, 0] + .5), 0, 1)
    shade = 1 - .18 * np.clip((E + STRETCH - nx) / 260, 0, 1)   # 쿠키 안쪽으로 갈수록 살짝 그늘
    col = paper_c * shade
    slip_img[:, nx, :3] = col; slip_img[:, nx, 3] = (cov * 255).astype('uint8')
# 1040~1170 사이 원본 글씨(“Luc” 앞부분)는 새 종이 위에 그대로 옮깁니다
for x in range(1040, E):
    nx = x + STRETCH; lum = a[:, x, :3].mean(1)
    t, bo = kt * x + bt, kb * x + bb
    band = (yy[:, 0] > t + 14) & (yy[:, 0] < bo - 14)
    ink = np.clip((paper_c.mean() - lum - 40) / 40, 0, 1) * band * ((a[:, x, 0] - a[:, x, 2]) < 90)
    slip_img[:, nx, :3] = (slip_img[:, nx, :3] * (1 - ink[:, None]) + a[:, x, :3] * ink[:, None]).astype('uint8')
# 이어 붙인 자리가 티 나지 않게: 원본 앞쪽 50px 는 새 종이색과 섞고, 가장자리 밖 원본 픽셀(쿠키 테두리)은 지웁니다
for x in range(E, E + 50):
    nx = x + STRETCH; w = (x - E) / 50
    lum = a[:, x, :3].mean(1); keep = np.clip((paper_c.mean() - lum - 40) / 40, 0, 1)
    w2 = np.maximum(w, keep)[:, None]
    slip_img[:, nx, :3] = (a[:, x, :3] * w2 + paper_c * (1 - w2)).astype('uint8')
    t, bo = kt * x + bt, kb * x + bb
    cov = np.clip(np.minimum(yy[:, 0] - t + .5, bo - yy[:, 0] + .5), 0, 1)
    slip_img[:, nx, 3] = np.minimum(a[:, x, 3], (cov * 255)).astype('uint8')

# 쿠키: 왼쪽 반 + 뒤집은 왼쪽 반
left = a.copy(); left[:, CX:, 3] = 0
right = np.zeros((H, max(W, 2 * CX), 4), 'uint8')
right[:, CX:2 * CX] = left[:, :CX][:, ::-1]

cw = max(2 * CX, W + STRETCH) + 200
canvas = Image.new('RGBA', (cw, H + 200), (0, 0, 0, 0))
canvas.alpha_composite(Image.fromarray(np.ascontiguousarray(slip_img)), (100, 100 + SLIP_DY))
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
