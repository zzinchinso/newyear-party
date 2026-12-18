#!/bin/bash
# tools/cookie.svg 를 크롬(headless)으로 그려 assets/img/cookie.png·webp 를 만듭니다.
# 쪽지 글씨는 Cormorant Garamond Italic(제목과 같은 글꼴)이라 ttf 경로가 필요합니다.
#   tools/make_cookie.sh <CormorantGaramond-Italic[wght].ttf> <venv python>
set -e
cd "$(dirname "$0")/.."
TTF="$1"; PY="${2:-python3}"; TMP="$(mktemp -d)"
{ echo "<!doctype html><html><head><style>@font-face{font-family:'Cormorant Garamond';src:url('file://$TTF');font-style:italic;font-weight:300 700}html,body{margin:0;background:transparent}svg{display:block;width:720px;height:440px}</style></head><body>"; cat tools/cookie.svg; echo "</body></html>"; } > "$TMP/w.html"
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --hide-scrollbars \
  --default-background-color=00000000 --force-device-scale-factor=2 --window-size=720,440 \
  --allow-file-access-from-files --virtual-time-budget=2000 --screenshot="$TMP/c.png" "file://$TMP/w.html" 2>/dev/null
"$PY" - "$TMP/c.png" <<'P'
import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert('RGBA').resize((720, 440), Image.LANCZOS)
im.save('assets/img/cookie.png', optimize=True)
im.save('assets/img/cookie.webp', quality=88, method=6)
print('saved assets/img/cookie.png/.webp', im.size)
P
rm -rf "$TMP"
