"""tools/cookie.svg (팩맨처럼 둥근 포춘쿠키)를 그려 assets/img/cookie.png·webp 를 만듭니다.
  python3 tools/make_cookie.py <CormorantGaramond-Italic[wght].ttf>

1. 크롬(headless)으로 SVG 를 1500px 폭으로 그립니다. 쪽지 글씨는 제목과 같은 Cormorant Garamond Italic.
2. 1000px 로 줄입니다. (손그림 느낌은 SVG 안의 흔들림·결 필터로 냅니다)
SVG 의 viewBox 는 쿠키 몸통이 그림 가운데 오도록 잡혀 있습니다.
"""
import os, subprocess, sys, tempfile
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
TTF = os.path.abspath(sys.argv[1])
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
SVG_W, SVG_H, SCALE, OUT_W = 1100, 450, 1.5, 1000

tmp = tempfile.mkdtemp()
with open(os.path.join(tmp, 'w.html'), 'w') as f:
    f.write("<!doctype html><html><head><style>"
            f"@font-face{{font-family:'Cormorant Garamond';src:url('file://{TTF}');font-style:italic;font-weight:300 700}}"
            f"html,body{{margin:0;background:transparent}}svg{{display:block;width:{SVG_W}px;height:{SVG_H}px}}"
            "</style></head><body>" + open('tools/cookie.svg').read() + "</body></html>")
shot = os.path.join(tmp, 'c.png')
subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--default-background-color=00000000',
                f'--force-device-scale-factor={SCALE}', f'--window-size={SVG_W},{SVG_H}', '--allow-file-access-from-files',
                '--virtual-time-budget=2000', f'--screenshot={shot}', 'file://' + os.path.join(tmp, 'w.html')],
               check=True, capture_output=True)
out = Image.open(shot).convert('RGBA')
out = out.resize((OUT_W, round(OUT_W * out.height / out.width)), Image.LANCZOS)
out.save('assets/img/cookie.png', optimize=True)
out.save('assets/img/cookie.webp', quality=88, method=6)
print('saved', out.size)
