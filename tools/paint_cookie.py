"""포춘쿠키 사진을 손으로 칠한 그림처럼 바꿉니다 (사진 결 지우기 → 몇 가지 물감 색 → 경계 번짐 → 종이 결 → 연필 외곽선).
쪽지의 글씨와 클로버는 원본에서 살립니다. tools/make_cookie.py 가 부릅니다.
  python3 tools/paint_cookie.py <입력 png> <출력 png>"""
import sys, numpy as np
from PIL import Image, ImageFilter, ImageChops
src = Image.open(sys.argv[1]).convert('RGBA'); W, H = src.size
A = np.array(src).astype(float); alpha = src.split()[3]
rgb = Image.new('RGB', src.size, (225, 180, 120)); rgb.paste(src, mask=alpha)
# 1) 사진 결 지우기: 강하게 매끈하게
s = rgb.resize((W // 2, H // 2), Image.LANCZOS)
s = s.filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(1.0))
# 2) 몇 가지 물감 색으로
q = s.quantize(16, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
lab = np.array(q.resize((W, H), Image.NEAREST))
wash = q.convert('RGB').resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.4))
a = np.array(wash).astype(float)
# 3) 물감이 고이는 경계: 색 경계를 살짝 어둡게
b = np.zeros((H, W)); b[:, 1:] += lab[:, 1:] != lab[:, :-1]; b[1:, :] += lab[1:, :] != lab[:-1, :]
b = np.array(Image.fromarray((np.clip(b, 0, 1) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.6))).astype(float) / 255
a = a * (1 - .12 * b[..., None])
m = a.mean(); a = m + (a - m) * 1.06
# 4) 새벽빛 톤
g = a.mean(axis=2, keepdims=True); a = g + (a - g) * 1.0
a = a * .94 + np.array([252, 200, 168]) * .06
# 5) 종이 결(낮은 주파수 얼룩 + 고운 결)
rng = np.random.default_rng(5)
lo = np.array(Image.fromarray((rng.random((H // 24 + 1, W // 24 + 1)) * 255).astype('uint8')).resize((W, H), Image.BICUBIC)).astype(float) / 255
a = a * (0.96 + 0.07 * lo[..., None]) + rng.normal(0, 2.2, (H, W, 1))
# 6) 쪽지 글씨·클로버는 원본에서 살려 손글씨처럼 살짝 번지게
orig = np.array(rgb.filter(ImageFilter.GaussianBlur(.5))).astype(float)
lum = orig.mean(axis=2); paper = np.array(wash).astype(float).mean(axis=2)
ink = np.clip((paper - lum - 18) / 50, 0, 1)
ink = np.maximum(ink, np.clip((14 - (orig[..., 0] - orig[..., 1])) / 10, 0, 1) * np.clip((orig[..., 0] - orig[..., 2] - 45) / 20, 0, 1))
ink[:, :int(W * .55)] = 0; ink[: int(H * .35)] = 0
ink = np.array(Image.fromarray((ink * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(.4))).astype(float)[..., None] / 255
a = a * (1 - ink) + orig * ink
# 7) 연필 외곽선(흔들리는 굵기) + 부드러운 가장자리
al = alpha.filter(ImageFilter.GaussianBlur(1.0))
ring = np.array(ImageChops.subtract(al.filter(ImageFilter.MaxFilter(3)), al.filter(ImageFilter.MinFilter(5)))).astype(float) / 255
wob = 0.45 + 0.35 * lo
ring = (ring * wob)[..., None]
a = a * (1 - ring) + np.array([128, 78, 48]) * ring
out = np.dstack([np.clip(a, 0, 255), np.array(al)]).astype('uint8')
Image.fromarray(out, 'RGBA').save(sys.argv[2])
