"""찢어진 엽서 속에 실제 사진을 넣습니다.

크리스마스 엽서 원본(tools/postcard-source.png)의 크림색 테두리와 찢어진 종이
가장자리는 그대로 두고, 사진 자리에만 새 사진을 채웁니다. 사진은 두 조각을
가로질러 한 장으로 이어지고, 찢어진 틈만큼 어긋납니다.

사진: Philipp Düsel, Unterwasser (스위스) — Unsplash 라이선스
      https://unsplash.com/photos/zMxhdWSnSiY

  python3 tools/photo_postcard.py tools/photo-source.jpg assets/img/postcard.png
"""
import os, sys
import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from postcard_mask import photo_mask

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOCUS_Y = 0.42     # 사진을 위아래로 자를 때 남길 중심 (산봉우리와 오두막이 함께 보이게)

photo_src, out = sys.argv[1], sys.argv[2]
src = os.path.join(ROOT, 'tools/postcard-source.png')
mask, _ = photo_mask(src)
base = Image.open(src).convert('RGBA')
ys, xs = np.nonzero(mask)
x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
bw, bh = x1 - x0, y1 - y0

ph = Image.open(photo_src).convert('RGB')
pw, phh = ph.size
if pw / phh > bw / bh:           # 사진이 더 넓으면 좌우를 자름
    cw = int(phh * bw / bh); cx = (pw - cw) // 2
    ph = ph.crop((cx, 0, cx + cw, phh))
else:                            # 더 높으면 위아래를 자름
    ch = int(pw * bh / bw); cy = int(min(max(phh * FOCUS_Y - ch / 2, 0), phh - ch))
    ph = ph.crop((0, cy, pw, cy + ch))
ph = ph.resize((bw, bh), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 40, 2))

layer = Image.new('RGBA', base.size, (0, 0, 0, 0))
layer.paste(ph, (x0, y0))
m = Image.fromarray((mask * 255).astype('uint8')).filter(ImageFilter.MaxFilter(3))
m = Image.fromarray((np.array(m) > 0) & (np.array(base)[..., 3] > 200)).convert('L')
base.paste(layer, (0, 0), m)
a = np.array(base); a[a[..., 3] < 6] = 0; base = Image.fromarray(a, 'RGBA')
base.quantize(256, method=Image.Quantize.FASTOCTREE).save(out, optimize=True)
base.save(os.path.splitext(out)[0] + '.webp', quality=86, method=6)
print('saved', out, (x0, y0, bw, bh))
