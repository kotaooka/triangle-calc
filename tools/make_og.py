import math
from qcw_og import EN, K, SOFT, render

OUT = "og.png"
NAME = ["三角形計算機"]
SUBTITLE = ["辺と角度から三角形を解き、", "勾配・テーパー・座標も求める"]
CHIPS = [["正弦・余弦定理", "度分秒"], ["勾配 / テーパー", "座標"]]
FIG_W = 420
if EN:
    OUT = "og-en.png"
    NAME = ["Triangle", "Calculator"]
    SUBTITLE = ["Solve triangles from sides and angles,", "plus slope, taper and coordinates"]
    CHIPS = [["Law of sines / cosines", "DMS"], ["Slope / Taper", "Coordinates"]]


def figure(d, font):
    A, B, C = (150, 40), (20, 340), (400, 340)
    d.polygon([(x * K, y * K) for x, y in (A, B, C)], fill=(255, 255, 255, 30))
    d.line([(x * K, y * K) for x, y in (A, B, C, A)], fill=(225, 235, 246), width=4 * K, joint="curve")
    r = 62
    a0 = math.degrees(math.atan2(A[1] - B[1], A[0] - B[0]))
    d.arc([(B[0] - r) * K, (B[1] - r) * K, (B[0] + r) * K, (B[1] + r) * K], a0, 0, fill=(255, 255, 255, 170), width=3 * K)
    lf = font("Regular", 22)
    cx, cy = (A[0] + B[0] + C[0]) / 3, (A[1] + B[1] + C[1]) / 3
    for (p, q), lab in (((B, C), "a"), ((C, A), "b"), ((A, B), "c")):
        mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        nx, ny = mx - cx, my - cy
        n = math.hypot(nx, ny)
        d.text(((mx + nx / n * 24) * K, (my + ny / n * 24) * K), lab, font=lf, fill=SOFT, anchor="mm")
    for x, y in (A, B, C):
        d.ellipse([(x - 9) * K, (y - 9) * K, (x + 9) * K, (y + 9) * K], fill=(255, 255, 255, 0), outline=(255, 255, 255), width=3 * K)


render(OUT, NAME, SUBTITLE, CHIPS, figure)
