"""엽서 원본(크리스마스)에서 사진이 들어간 자리만 골라 낸 가면을 만듭니다.
액자(크림색 테두리)와 찢어진 종이 가장자리는 그대로 두고 사진만 바꾸기 위해 씁니다."""
import numpy as np
from PIL import Image

PAPER = np.array([(229, 196, 154), (244, 214, 172), (233, 202, 162), (248, 240, 228), (255, 255, 255), (219, 184, 142)])

def medfilt(v, k=9):
    p = k // 2
    pad = np.pad(v, p, mode='edge')
    return np.array([np.median(pad[i:i + k]) for i in range(len(v))])

def photo_mask(src):
    a = np.array(Image.open(src).convert('RGBA')).astype(int)
    H, W = a.shape[:2]
    rgb, op = a[..., :3], a[..., 3] > 128
    d = np.min(np.linalg.norm(rgb[:, :, None, :] - PAPER[None, None], axis=3), axis=2)
    paper = (~op) | (d < 34)
    # 가운데 찢어진 틈: 각 줄에서 가장 투명한 칸이 몰린 x
    gap = int(np.argmax((~op)[:, 300:420].sum(0))) + 300
    mask = np.zeros((H, W), bool)
    for lo, hi in ((0, gap), (gap, W)):
        L = np.full(H, -1.0); R = np.full(H, -1.0)
        for y in range(H):
            row = ~paper[y, lo:hi]
            # 테두리에서 안쪽으로 세 칸 연달아 사진이면 거기서 시작
            run = np.convolve(row, np.ones(3), 'valid') == 3
            idx = np.nonzero(run)[0]
            if len(idx): L[y] = lo + idx[0]; R[y] = lo + idx[-1] + 2
        rows = np.nonzero(L >= 0)[0]
        # 위아래 테두리: 사진 칸이 그 줄 폭의 절반 넘게 있는 줄만
        good = [y for y in rows if (~paper[y, lo:hi]).mean() > .45]
        top, bot = min(good), max(good)
        Ls = medfilt(np.where(L >= 0, L, np.nan).copy()[top:bot + 1])
        Rs = medfilt(np.where(R >= 0, R, np.nan).copy()[top:bot + 1])
        for i, y in enumerate(range(top, bot + 1)):
            mask[y, int(Ls[i]):int(Rs[i]) + 1] = True
    return mask, (gap,)

if __name__ == '__main__':
    import sys
    m, info = photo_mask(sys.argv[1])
    print(info, m.sum())
    Image.fromarray((m * 255).astype('uint8')).save(sys.argv[2])
