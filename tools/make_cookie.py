"""tools/cookie-source.webp (배경이 투명한 포춘쿠키 사진)를 잘라 assets/img/cookie.png·webp 로 만듭니다.
잘라낸 뒤 tools/paint_cookie.py 로 손그림처럼 칠하고, 쿠키 몸통이 가운데 오도록 왼쪽을 비웁니다.
  python3 tools/make_cookie.py"""
import os
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
W, PAD = 760, 24

a = np.array(Image.open('tools/cookie-source.webp').convert('RGBA'))
a[..., 3] = np.where(a[..., 3] >= 248, 255, a[..., 3])      # 거의 불투명한 곳은 완전히 불투명하게
a[a[..., 3] < 6] = 0
ys, xs = np.where(a[..., 3] > 8)
im = Image.fromarray(a[ys.min():ys.max() + 1, xs.min():xs.max() + 1], 'RGBA')
inner = W - 2 * PAD
im = im.resize((inner, round(inner * im.height / im.width)), Image.LANCZOS)
out = Image.new('RGBA', (W, im.height + 2 * PAD), (0, 0, 0, 0))
out.alpha_composite(im, (PAD, PAD))
out.save('assets/img/cookie.png', optimize=True)
# 손그림 느낌으로 칠하기
import subprocess, sys
subprocess.run([sys.executable, 'tools/paint_cookie.py', 'assets/img/cookie.png', 'assets/img/cookie.png'], check=True)
out = Image.open('assets/img/cookie.png')
# 쿠키 몸통(원본 x 155~1165, 쪽지 제외)의 가운데가 그림 가운데 오도록 왼쪽에 빈 자리를 둡니다
scale = inner / (xs.max() + 1 - xs.min())
body_c = PAD + ((155 + 1165) / 2 - xs.min()) * scale
padl = round((out.width - body_c) - body_c)
wide = Image.new('RGBA', (out.width + padl, out.height), (0, 0, 0, 0))
wide.alpha_composite(out, (padl, 0))
out = wide
out.save('assets/img/cookie.png', optimize=True)
out.save('assets/img/cookie.webp', quality=88, method=6)
print('saved', out.size)
