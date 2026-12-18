"""tools/cookie-source.webp (배경이 투명한 포춘쿠키 사진)를 잘라 assets/img/cookie.png·webp 로 만듭니다.
잘라낸 뒤 tools/paint_cookie.py 로 손그림처럼 칠합니다.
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
out.save('assets/img/cookie.png', optimize=True)
out.save('assets/img/cookie.webp', quality=88, method=6)
print('saved', out.size)
