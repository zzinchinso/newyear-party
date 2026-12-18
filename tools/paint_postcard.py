"""찢어진 엽서 속 그림을 '눈 쌓인 겨울 새벽'으로 바꿔 그립니다.

크리스마스 엽서(원본)의 크림색 테두리와 찢어진 종이 가장자리는 그대로 두고,
사진 자리에만 새로 그린 풍경을 넣습니다. 왼쪽 조각에는 눈 덮인 오두막 마을,
오른쪽 조각에는 해가 막 떠오르는 언덕과 눈 쌓인 큰 전나무가 담깁니다.

  python3 tools/paint_postcard.py tools/postcard-source.png assets/img/postcard.png
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from postcard_mask import photo_mask

S = 3                      # 크게 그린 뒤 줄여서 가장자리를 부드럽게
W, H = 720, 424
rng = np.random.default_rng(7)

def px(v): return int(round(v * S))

def lerp(a, b, t): return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(len(a)))

def hexc(h, a=255):
    h = h.lstrip('#'); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

def layer(): return Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0))

HORIZON = 262            # 먼 산 아래, 눈밭이 시작되는 높이
SUN = (520, HORIZON - 88)

# ── 하늘 ──────────────────────────────────────────────────────
def sky():
    stops = [(0.00, hexc('#1E2350')), (0.30, hexc('#3B3C74')), (0.52, hexc('#7A6597')),
             (0.68, hexc('#D3908F')), (0.80, hexc('#F2B98A')), (1.00, hexc('#FBD9A4'))]
    h = HORIZON * S
    arr = np.zeros((H * S, W * S, 4), np.uint8)
    for y in range(H * S):
        t = min(y / h, 1.0)
        for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
            if t <= t1:
                arr[y, :] = lerp(c0, c1, (t - t0) / (t1 - t0)); break
    im = Image.fromarray(arr, 'RGBA')
    # 해 둘레의 번짐
    glow = layer(); d = ImageDraw.Draw(glow)
    for r, a in ((300, 40), (190, 70), (110, 110), (60, 170)):
        d.ellipse([px(SUN[0] - r), px(SUN[1] - r * .8), px(SUN[0] + r), px(SUN[1] + r * .8)], fill=(255, 214, 160, a))
    glow = glow.filter(ImageFilter.GaussianBlur(px(30)))
    im = Image.alpha_composite(im, glow)
    # 해
    sun = layer(); d = ImageDraw.Draw(sun)
    r = 19
    d.ellipse([px(SUN[0] - r), px(SUN[1] - r), px(SUN[0] + r), px(SUN[1] + r)], fill=(255, 238, 205, 255))
    sun = sun.filter(ImageFilter.GaussianBlur(px(1.4)))
    im = Image.alpha_composite(im, sun)
    # 아직 남은 새벽별 (위쪽에만, 해에서 먼 쪽일수록 조금 더)
    st = layer(); d = ImageDraw.Draw(st)
    for _ in range(70):
        x, y = rng.uniform(0, W), rng.uniform(0, HORIZON * .42)
        a = int(rng.uniform(70, 200) * (1 - y / (HORIZON * .42)) * (0.4 + 0.6 * (1 - x / W)))
        rr = rng.uniform(.35, .9)
        d.ellipse([px(x - rr), px(y - rr), px(x + rr), px(y + rr)], fill=(255, 246, 232, a))
    im = Image.alpha_composite(im, st)
    # 엷은 새벽 구름 띠
    cl = layer(); d = ImageDraw.Draw(cl)
    for _ in range(14):
        cx, cy = rng.uniform(-40, W + 40), rng.uniform(HORIZON * .45, HORIZON * .78)
        w, hh = rng.uniform(70, 170), rng.uniform(4, 9)
        warm = 1 - abs(cx - SUN[0]) / W
        col = lerp(hexc('#C88BA0', 0), hexc('#FFC9A8', 0), warm)[:3] + (int(60 + 70 * warm),)
        d.ellipse([px(cx - w), px(cy - hh), px(cx + w), px(cy + hh)], fill=col)
    cl = cl.filter(ImageFilter.GaussianBlur(px(5)))
    return Image.alpha_composite(im, cl)

# ── 산 ────────────────────────────────────────────────────────
def ridge(n, base, amp, rough, seed):
    r = np.random.default_rng(seed)
    pts = np.zeros(n); step = n - 1; scale = amp
    pts[0], pts[-1] = r.uniform(-amp, amp), r.uniform(-amp, amp)
    while step > 1:
        half = step // 2
        for i in range(half, n - 1, step):
            pts[i] = (pts[i - half] + pts[i + half]) / 2 + r.uniform(-scale, scale)
        scale *= rough; step = half
    return base + pts

def mountains(im, base, amp, rough, seed, shadow, lit, snowline, cap_lit, cap_shadow):
    n = 1025
    ys = ridge(n, base, amp, rough, seed)
    xs = np.linspace(-10, W + 10, n)
    arr = np.zeros((H * S, W * S, 4), np.uint8)
    yy = np.arange(H * S)[:, None] / S
    top = np.interp(np.arange(W * S) / S, xs, ys)[None, :]
    prof = np.interp(np.arange(W * S) / S, xs, ys)
    k = np.ones(px(28)) / px(28)
    slope = np.gradient(np.convolve(prof, k, 'same')) * S       # 화면 1px 당 높이 변화
    # 해는 오른쪽 위에 있으니, 해 쪽을 보는 비탈(오른쪽으로 올라가는 면)이 빛을 받습니다
    litness = np.clip(.5 + slope * 1.1, .12, .88)[None, :]
    inside = yy >= top
    depth = np.clip((yy - top) / 26, 0, 1)
    capw = np.clip(1 - (yy - top) / snowline, 0, 1) ** .7
    sh, li, cs, cl = (np.array(c[:3], float) for c in (shadow, lit, cap_shadow, cap_lit))
    body = sh * (1 - litness[..., None]) + li * litness[..., None]
    cap = cs * (1 - litness[..., None]) + cl * litness[..., None]
    col = body * (1 - capw[..., None]) + cap * capw[..., None]
    col = col * (1 - depth[..., None] * .12)
    arr[..., :3] = np.clip(np.broadcast_to(col, (H * S, W * S, 3)), 0, 255)
    arr[..., 3] = inside * 255
    return Image.alpha_composite(im, Image.fromarray(arr, 'RGBA'))

# ── 전나무 ────────────────────────────────────────────────────
def pine(d, x, base, h, w, dark, snow, snow_lit, tiers=5):
    trunk_h = h * .09
    d.rectangle([px(x - w * .05), px(base - trunk_h), px(x + w * .05), px(base)], fill=(60, 40, 40, 255))
    top = base - h
    for i in range(tiers):
        t0 = i / tiers
        ty = top + h * .9 * t0 * .92
        by = top + h * .9 * (t0 + 1.35 / tiers)
        tw = w * (0.32 + 0.68 * (i + 1) / tiers) / 2
        d.polygon([(px(x), px(ty)), (px(x - tw), px(by)), (px(x + tw), px(by))], fill=dark)
        # 가지 끝에 얹힌 눈: 층의 아래쪽 가장자리를 따라 처진 띠
        band = (by - ty) * .30
        k = 8
        upper, lower = [], []
        for j in range(k + 1):
            u = j / k
            xx = x - tw * .98 + tw * 1.96 * u
            edge = by - (by - ty) * (1 - abs(u - .5) * 2) * .12
            wav = math.sin(j * 2.1 + i * 1.7) * band * .25
            upper.append((xx, edge - band * (0.55 + 0.45 * (1 - abs(u - .5) * 2)) + wav))
            lower.append((xx, edge + (band * .18 if j % 2 else -band * .05)))
        poly = upper + lower[::-1]
        d.polygon([(px(a), px(b)) for a, b in poly], fill=snow)
        litp = [p for p in upper if p[0] >= x] + [p for p in lower[::-1] if p[0] >= x]
        if len(litp) > 3:
            d.polygon([(px(a), px(b)) for a, b in litp], fill=snow_lit)
    # 꼭대기에 쌓인 눈
    d.polygon([(px(x), px(top - .8)), (px(x - w * .09), px(top + h * .14)), (px(x + w * .09), px(top + h * .14))], fill=snow_lit)

# ── 오두막 ────────────────────────────────────────────────────
def cabin(im, x, base, w, h):
    lay = layer(); d = ImageDraw.Draw(lay)
    wall_top = base - h
    d.rectangle([px(x), px(wall_top), px(x + w), px(base)], fill=hexc('#5B3F44'))
    d.rectangle([px(x + w * .55), px(wall_top), px(x + w), px(base)], fill=hexc('#6E4C4D'))  # 해 쪽 벽
    # 굴뚝
    d.rectangle([px(x + w * .68), px(wall_top - h * .78), px(x + w * .8), px(wall_top - h * .2)], fill=hexc('#4E3438'))
    d.rounded_rectangle([px(x + w * .66), px(wall_top - h * .86), px(x + w * .82), px(wall_top - h * .74)], px(2), fill=hexc('#F4ECF2'))
    # 지붕과 두툼한 눈
    peak = wall_top - h * .62
    d.polygon([(px(x - w * .12), px(wall_top + 1)), (px(x + w / 2), px(peak)), (px(x + w * 1.12), px(wall_top + 1))], fill=hexc('#3B2C36'))
    d.polygon([(px(x - w * .16), px(wall_top + 2.5)), (px(x + w / 2), px(peak - 3.2)), (px(x + w * 1.16), px(wall_top + 2.5)),
               (px(x + w * 1.12), px(wall_top - 1.5)), (px(x + w / 2), px(peak + 1.4)), (px(x - w * .12), px(wall_top - 1.5))],
              fill=hexc('#EDE7F3'))
    d.polygon([(px(x + w / 2), px(peak - 3.2)), (px(x + w * 1.16), px(wall_top + 2.5)), (px(x + w * 1.12), px(wall_top - 1.5)),
               (px(x + w / 2), px(peak + 1.4))], fill=hexc('#FBE3DA'))
    # 처마 아래 고드름 같은 눈 덩이
    for i in range(6):
        cx = x - w * .1 + w * 1.2 * i / 5
        d.ellipse([px(cx - 2.6), px(wall_top - .4), px(cx + 2.6), px(wall_top + 2.6)], fill=hexc('#EDE7F3'))
    # 따뜻한 창
    win = [px(x + w * .2), px(wall_top + h * .3), px(x + w * .44), px(wall_top + h * .64)]
    d.rectangle(win, fill=hexc('#FFC877'))
    d.line([((win[0] + win[2]) // 2, win[1]), ((win[0] + win[2]) // 2, win[3])], fill=hexc('#7A4B3A'), width=px(.8))
    d.line([(win[0], (win[1] + win[3]) // 2), (win[2], (win[1] + win[3]) // 2)], fill=hexc('#7A4B3A'), width=px(.8))
    d.rectangle([px(x + w * .62), px(wall_top + h * .42), px(x + w * .82), px(base)], fill=hexc('#3E2A2E'))
    # 창 불빛 번짐
    g = layer(); gd = ImageDraw.Draw(g)
    cx, cy = (win[0] + win[2]) / 2, (win[1] + win[3]) / 2
    gd.ellipse([cx - px(16), cy - px(13), cx + px(16), cy + px(13)], fill=(255, 190, 110, 90))
    g = g.filter(ImageFilter.GaussianBlur(px(7)))
    # 굴뚝 연기
    sm = layer(); sd = ImageDraw.Draw(sm)
    sx, sy = x + w * .74, wall_top - h * .9
    for i in range(9):
        r = 3 + i * 1.4
        sd.ellipse([px(sx + i * 3.2 + math.sin(i) * 2 - r), px(sy - i * 6 - r), px(sx + i * 3.2 + math.sin(i) * 2 + r),
                    px(sy - i * 6 + r)], fill=(236, 214, 226, max(0, 70 - i * 7)))
    sm = sm.filter(ImageFilter.GaussianBlur(px(3)))
    im = Image.alpha_composite(im, sm)
    im = Image.alpha_composite(im, lay)
    return Image.alpha_composite(im, g)

# ── 눈밭 ──────────────────────────────────────────────────────
def snowfield(im, top_fn, near, far, seed):
    arr = np.zeros((H * S, W * S, 4), np.uint8)
    xs = np.arange(W * S) / S
    top = top_fn(xs)[None, :]
    yy = np.arange(H * S)[:, None] / S
    t = np.clip((yy - top) / (H - top + 1e-6), 0, 1)
    sunpull = np.exp(-((xs[None, :] - SUN[0]) / 260) ** 2) * (1 - t) ** 2
    c = np.array(far[:3], float) * (1 - t[..., None]) + np.array(near[:3], float) * t[..., None]
    c = c * (1 - sunpull[..., None] * .35) + np.array([255, 222, 196.]) * sunpull[..., None] * .35
    arr[..., :3] = np.clip(c, 0, 255)
    arr[..., 3] = (yy >= top) * 255
    return Image.alpha_composite(im, Image.fromarray(arr, 'RGBA'))

def paint():
    im = sky()
    im = mountains(im, HORIZON - 58, 46, .5, 3, hexc('#5F5A8E'), hexc('#9C86AE'), 36, hexc('#FFE1D2'), hexc('#B9B2DA'))
    # 산등성이 위로 번지는 아침 햇살
    hz = layer(); d = ImageDraw.Draw(hz)
    d.ellipse([px(SUN[0] - 150), px(SUN[1] - 50), px(SUN[0] + 150), px(SUN[1] + 70)], fill=(255, 205, 150, 95))
    d.ellipse([px(SUN[0] - 50), px(SUN[1] - 28), px(SUN[0] + 50), px(SUN[1] + 30)], fill=(255, 232, 190, 150))
    im = Image.alpha_composite(im, hz.filter(ImageFilter.GaussianBlur(px(22))))
    im = mountains(im, HORIZON - 26, 20, .48, 11, hexc('#6F6A9C'), hexc('#B497B4'), 60, hexc('#FCE0D8'), hexc('#C7C1E3'))

    # 먼 숲 띠 (안개에 잠긴 짙은 보라)
    far = layer(); d = ImageDraw.Draw(far)
    for i in range(150):
        x = rng.uniform(-10, W + 10)
        h = rng.uniform(10, 22)
        pine(d, x, HORIZON + 6 + rng.uniform(-2, 3), h, h * .46, hexc('#4C4A78'), hexc('#B9B4D8'), hexc('#E5C9D3'), tiers=3)
    im = Image.alpha_composite(im, far.filter(ImageFilter.GaussianBlur(px(.4))))

    # 가운데 눈 언덕
    im = snowfield(im, lambda x: HORIZON + 4 + 7 * np.sin(x / 70) + 4 * np.sin(x / 23 + 1),
                   hexc('#B9B6DB'), hexc('#F3DCE0'), 1)

    # 왼쪽 조각: 눈 덮인 마을
    mid = layer(); d = ImageDraw.Draw(mid)
    for x, h in ((44, 52), (70, 66), (300, 58), (330, 44), (352, 70)):
        pine(d, x, HORIZON + 30, h, h * .48, hexc('#283C4E'), hexc('#E2DEF0'), hexc('#FBE0DA'))
    im = Image.alpha_composite(im, mid)
    im = cabin(im, 128, HORIZON + 36, 62, 34)
    im = cabin(im, 222, HORIZON + 30, 46, 26)

    # 앞쪽 눈밭과 길게 누운 푸른 그림자
    im = snowfield(im, lambda x: HORIZON + 38 + 6 * np.sin(x / 95 + 2) + 3 * np.sin(x / 31),
                   hexc('#A9AAD6'), hexc('#F6E4E6'), 2)
    sh = layer(); d = ImageDraw.Draw(sh)
    for x0, y0, length in ((610, 352, 200), (440, 330, 90), (100, 330, 80), (330, 318, 70)):
        d.polygon([(px(x0 - 8), px(y0)), (px(x0 + 8), px(y0)), (px(x0 - length), px(y0 + 30)), (px(x0 - length - 30), px(y0 + 28))],
                  fill=(110, 112, 170, 70))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(px(5))))

    # 발자국 길: 마을에서 언덕 위 전나무 쪽으로
    fp = layer(); d = ImageDraw.Draw(fp)
    for i in range(26):
        u = i / 25
        x = 180 + (590 - 180) * u + math.sin(u * 6) * 18
        y = 395 - (395 - 312) * u ** .8
        s = 2.4 - 1.5 * u
        off = (2.5 - 1.6 * u) * (1 if i % 2 else -1)
        d.ellipse([px(x - s), px(y + off - s * .5), px(x + s), px(y + off + s * .5)], fill=(128, 126, 182, 120))
    im = Image.alpha_composite(im, fp.filter(ImageFilter.GaussianBlur(px(.4))))

    # 오른쪽 조각: 해를 등진 큰 전나무 한 그루와 작은 나무들
    big = layer(); d = ImageDraw.Draw(big)
    pine(d, 612, 356, 236, 128, hexc('#203546'), hexc('#E6E2F2'), hexc('#FFDCCF'), tiers=7)
    pine(d, 672, 360, 120, 60, hexc('#25394B'), hexc('#E6E2F2'), hexc('#FFDCCF'), tiers=5)
    pine(d, 418, 316, 62, 30, hexc('#2C4053'), hexc('#E2DEF0'), hexc('#FBE0DA'), tiers=4)
    pine(d, 440, 322, 44, 22, hexc('#2C4053'), hexc('#E2DEF0'), hexc('#FBE0DA'), tiers=3)
    im = Image.alpha_composite(im, big)

    # 아주 얇게 흩날리는 눈
    fl = layer(); d = ImageDraw.Draw(fl)
    for _ in range(160):
        x, y, r = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(.4, 1.2)
        d.ellipse([px(x - r), px(y - r), px(x + r), px(y + r)], fill=(255, 248, 244, int(rng.uniform(60, 170))))
    im = Image.alpha_composite(im, fl)

    im = im.resize((W, H), Image.LANCZOS)
    # 사진 느낌의 고운 입자와 가장자리 어둡게
    a = np.array(im).astype(float)
    a[..., :3] += rng.normal(0, 2.6, a[..., :3].shape)
    yy, xx = np.mgrid[0:H, 0:W]
    vig = 1 - .16 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    a[..., :3] *= vig[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype('uint8'), 'RGBA')

if __name__ == '__main__':
    src, out = sys.argv[1], sys.argv[2]
    mask, _ = photo_mask(src)
    # 테두리 쪽으로 한 칸 넓혀 원본 사진 찌꺼기가 남지 않게
    m = Image.fromarray((mask * 255).astype('uint8')).filter(ImageFilter.MaxFilter(3))
    base = Image.open(src).convert('RGBA')
    m = Image.fromarray((np.array(m) > 0) & (np.array(base)[..., 3] > 200)).convert('L')
    scene = paint()
    base.paste(scene, (0, 0), m)
    a = np.array(base); a[a[..., 3] < 6] = 0; base = Image.fromarray(a, 'RGBA')
    base.quantize(256, method=Image.Quantize.FASTOCTREE).save(out, optimize=True)   # 원본처럼 팔레트 PNG 로 가볍게
    base.save(os.path.splitext(out)[0] + '.webp', quality=88, method=6)
    print('saved', out)
