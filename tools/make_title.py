"""제목 그림(assets/img/title.png)을 Julius Sans One 으로 그립니다. 크리스마스 제목과 같은 크기·색.
  python3 tools/make_title.py <julius.ttf>"""
import sys
from PIL import Image, ImageDraw, ImageFont
W, H, SS = 799, 190, 4
COLOR = (230, 210, 184, 247)
lines = ['Mysterious', 'New Year Party']
im = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
# 두 줄 모두 크리스마스 제목의 대문자 높이(약 86px)에 맞춥니다
size = 10
while True:
    f = ImageFont.truetype(sys.argv[1], size * SS)
    bb = d.textbbox((0, 0), 'M', font=f)
    if bb[3] - bb[1] >= 86 * SS: break
    size += 1
w2 = d.textlength(lines[1], font=f)
if w2 > (W - 6) * SS:
    f = ImageFont.truetype(sys.argv[1], int(size * SS * (W - 6) * SS / w2)); 
for i, t in enumerate(lines):
    bb = d.textbbox((0, 0), t, font=f)
    x = (W * SS - (bb[2] - bb[0])) / 2 - bb[0]
    y = (2 + i * 96) * SS - bb[1]
    d.text((x, y), t, font=f, fill=COLOR, stroke_width=int(1.3 * SS), stroke_fill=COLOR)
im = im.resize((W, H), Image.LANCZOS)
im.save('assets/img/title.png', optimize=True)
print('size', size)
