"""이 페이지에 쓰인 글자만 담은 나눔명조(보통·굵게) woff2 를 만들고 style.css 를 고칩니다.

문구를 바꾼 뒤 한 번 돌려주세요. 빠진 글자가 있으면 그 글자만 다른 글꼴로
떨어져 굵기가 섞여 보입니다. 파일 이름에 내용 해시를 붙이므로 폰에 남은 예전
글꼴을 쓰지 않습니다.

  python3 -m pip install fonttools brotli
  python3 tools/build-fonts.py

macOS 에 들어 있는 나눔명조(NanumMyeongjo.ttc)를 원본으로 씁니다.
나눔명조 (c) NAVER Corporation, SIL Open Font License 1.1
"""
import glob, hashlib, io, os, re
from fontTools.ttLib import TTCollection
from fontTools import subset

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

TTC = (glob.glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/NanumMyeongjo.ttc')
       + glob.glob(os.path.expanduser('~/Library/Fonts/NanumMyeongjo.ttc')))[0]
FACES = {'400': 'Regular', '700': 'Bold'}

text = ''.join(open(p, encoding='utf-8').read() for p in ['index.html', 'assets/js/app.js'])
need = {ord(c) for c in text if ord(c) >= 0x20} | set(range(0x21, 0x7F))

css = open('assets/css/style.css', encoding='utf-8').read()

# 방문자가 적는 글자는 nanum-myeongjo-kr-400 이 맡는데, 그 파일은 일부 한글을
# 일부러 비워 두었습니다. 그 글자들은 여기서 꼭 담아야 빈칸이 생기지 않습니다.
kr = re.search(r'nanum-myeongjo-kr-400\.woff2.*?unicode-range: ([^;]+);', css, re.S).group(1)
covered = set()
for r in kr.split(','):
    a, _, b = r.strip()[2:].partition('-')
    covered.update(range(int(a, 16), int(b or a, 16) + 1))
need |= set(range(0xAC00, 0xD7A4)) - covered

html = open('index.html', encoding='utf-8').read()
col = TTCollection(TTC)
for weight, style in FACES.items():
    font = next(f for f in col.fonts if f['name'].getDebugName(2) == style)
    cps = sorted(c for c in need if c in font.getBestCmap())
    opts = subset.Options(); opts.flavor = 'woff2'; opts.layout_features = ['*']; opts.name_IDs = ['*']
    opts.drop_tables += ['hdmx', 'meta']   # 원래 쓰던 파일과 같은 구성으로
    s = subset.Subsetter(opts); s.populate(unicodes=cps); s.subset(font)
    font.flavor = 'woff2'; buf = io.BytesIO(); font.save(buf); data = buf.getvalue()
    name = 'nanum-myeongjo-page-%s-%s.woff2' % (weight, hashlib.sha1(data).hexdigest()[:8])
    for old in glob.glob('assets/font/nanum-myeongjo-page-%s*.woff2' % weight):
        os.remove(old)
    open('assets/font/' + name, 'wb').write(data)

    ranges, a = [], None
    for c in cps:
        if a is not None and c == b + 1: b = c; continue
        if a is not None: ranges.append((a, b))
        a = b = c
    ranges.append((a, b))
    ur = ','.join('U+%04X' % a if a == b else 'U+%04X-%04X' % (a, b) for a, b in ranges)
    css, n = re.subn(
        r'url\("\.\./font/nanum-myeongjo-page-%s[^"]*\.woff2"\)(.*?unicode-range: )[^;]+;' % weight,
        lambda m: 'url("../font/%s")%s%s;' % (name, m.group(1), ur), css, flags=re.S)
    assert n == 1, weight
    # 첫 화면부터 쓰는 글꼴이라 HTML 이 읽히자마자 받기 시작합니다
    html, n = re.subn(r'assets/font/nanum-myeongjo-page-%s[^"]*\.woff2' % weight, 'assets/font/' + name, html)
    assert n <= 1, 'preload ' + weight
    print(weight, name, len(cps), 'glyphs')

open('assets/css/style.css', 'w', encoding='utf-8').write(css)
open('index.html', 'w', encoding='utf-8').write(html)
