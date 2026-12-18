"""제목 그림(assets/img/title.png)을 Cormorant Garamond Italic 으로 그립니다.
크리스마스 제목과 같은 높이(600×190)·색. 두 줄: Lucky / New Year Party.

  python3 tools/make_title.py <CormorantGaramond-Italic[wght].ttf>

Cormorant Garamond (c) Christian Thalmann, SIL Open Font License 1.1
https://fonts.google.com/specimen/Cormorant+Garamond
"""
import sys
from PIL import Image, ImageDraw, ImageFont

W, H, SS = 600, 190, 4
COLOR = (230, 210, 184, 250)
WEIGHT = 500
LINES = ['Lucky', 'New Year Party']
LINE_GAP = -20        # 두 줄 사이 (px). Lucky 의 y 꼬리가 아래 줄 위로 살짝 내려옵니다
MARGIN = 6

def font(size):
    f = ImageFont.truetype(sys.argv[1], size)
    try:
        f.set_variation_by_axes([WEIGHT])
    except Exception:
        pass
    return f

im = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0))
d = ImageDraw.Draw(im)

# 두 줄이 그림 높이에, 긴 줄이 그림 너비에 맞도록 가장 큰 크기를 찾습니다
size = 40 * SS
while True:
    f = font(size + SS)
    boxes = [d.textbbox((0, 0), t, font=f) for t in LINES]
    total_h = sum(b[3] - b[1] for b in boxes) + LINE_GAP * SS
    widest = max(b[2] - b[0] for b in boxes)
    if total_h > (H - 2 * MARGIN) * SS or widest > (W - 2 * MARGIN) * SS:
        break
    size += SS
f = font(size)
boxes = [d.textbbox((0, 0), t, font=f) for t in LINES]
total_h = sum(b[3] - b[1] for b in boxes) + LINE_GAP * SS
y = (H * SS - total_h) / 2
for t, b in zip(LINES, boxes):
    x = (W * SS - (b[2] - b[0])) / 2 - b[0]
    d.text((x, y - b[1]), t, font=f, fill=COLOR)
    y += (b[3] - b[1]) + LINE_GAP * SS

im.resize((W, H), Image.LANCZOS).save('assets/img/title.png', optimize=True)
print('size', size / SS)
