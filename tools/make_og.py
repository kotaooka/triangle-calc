import math, pathlib, sys
from PIL import Image, ImageDraw, ImageFont

# ---- ツールごとに変えるところ ----
OUT = "og.png"
NAME = ["三角形計算機"]
SUBTITLE = ["辺と角度から三角形を解き、", "勾配・テーパー・座標も求める"]
CHIPS = [["正弦・余弦定理", "度分秒"], ["勾配 / テーパー", "座標"]]
FIG_W = 420
EN = "--en" in __import__("sys").argv
if EN:
    __import__("sys").argv.remove("--en")
    OUT = "og-en.png"
    NAME = ["Triangle", "Calculator"]
    SUBTITLE = ["Solve triangles from sides and angles,", "plus slope, taper and coordinates"]
    CHIPS = [["Law of sines / cosines", "DMS"], ["Slope / Taper", "Coordinates"]]


def figure(d, font):
    # 頂点 A・B・C の三角形。辺 a・b・c は向かいの頂点の小文字。B の角に弧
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


# ---- ここから下は QC Workbench の og 画像で共通（qc-workbench-new-tool の references/images.md） ----
REPO = pathlib.Path(__file__).resolve().parent.parent
FONT_DIRS = [pathlib.Path(sys.argv[1])] if len(sys.argv) > 1 else [pathlib.Path("C:/Windows/Fonts"), pathlib.Path.home() / ".fonts"]
FONT_FILES = {"Regular": ["BIZUDPGothic-Regular.ttf", "BIZ-UDGothicR.ttc"], "Bold": ["BIZUDPGothic-Bold.ttf", "BIZ-UDGothicB.ttc"]}
TOP, BOTTOM = (29, 92, 150), (26, 83, 136)
SOFT = (222, 232, 244)
K = 2
MARGIN, GAP = 72, 48


def font(weight, size):
    for d in FONT_DIRS:
        for name in FONT_FILES[weight]:
            path = d / name
            if not path.exists():
                continue
            for index in range(4):
                try:
                    f = ImageFont.truetype(str(path), size * K, index=index)
                except OSError:
                    break
                if f.getname()[0] == "BIZ UDPGothic":
                    return f
    sys.exit(f"BIZ UDPGothic（{weight}）が見つからない。フォントのフォルダを引数で指定する")


def main():
    W, H = 1200 * K, 630 * K
    im = Image.new("RGB", (W, H))
    g = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        g.line([(0, y), (W, y)], fill=tuple(round(TOP[i] + (BOTTOM[i] - TOP[i]) * t) for i in range(3)))

    left = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(left)
    d.text((0, 0), "QC Workbench", font=font("Regular", 28), fill=SOFT)
    y = 44
    for line in NAME:
        d.text((-2 * K, y * K), line, font=font("Bold", 66), fill=(255, 255, 255))
        y += 80
    y += 16
    for line in SUBTITLE:
        d.text((0, y * K), line, font=font("Regular", 27), fill=SOFT)
        y += 42
    y += 26
    pf = font("Regular", 22)
    for row in CHIPS:
        x = 0
        for name in row:
            w = d.textlength(name, font=pf) + 40 * K
            d.rounded_rectangle([x, y * K, x + w, (y + 46) * K], radius=23 * K, fill=(255, 255, 255, 28), outline=(255, 255, 255, 110), width=2 * K)
            d.text((x + 20 * K, (y + 9) * K), name, font=pf, fill=(255, 255, 255))
            x += w + 12 * K
        y += 56

    right = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    figure(ImageDraw.Draw(right), font)

    lb, rb = left.getbbox(), right.getbbox()
    M = MARGIN * K
    lx, ly = M - lb[0], (H - (lb[3] - lb[1])) // 2 - lb[1]
    rx, ry = W - M - rb[2], (H - (rb[3] - rb[1])) // 2 - rb[1]
    assert lb[2] + lx + GAP * K <= rb[0] + rx, "左の文字と右の図が近すぎる"
    assert ly + lb[1] >= M // 2, "上下の余白が狭すぎる"
    im.paste(left, (lx, ly), left)
    im.paste(right, (rx, ry), right)
    im.resize((1200, 630), Image.LANCZOS).save(REPO / OUT, optimize=True)
    print(f"{OUT} を書き出した")


if __name__ == "__main__":
    main()
