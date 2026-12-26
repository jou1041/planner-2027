"""畫 13 個時間類別的手繪花紋，輸出到 docs/art/c-*.svg（可以上下左右無縫拼接）。"""
import math, random
from pathlib import Path
OUT = Path(__file__).resolve().parent.parent / 'docs/art'
INK, RED, GREY, PINK = '#1c1a1a', '#8f1620', '#cdc7c6', '#eccfd0'
W, H = 60, 40


def line(r, x0, y0, x1, y1, w, amp=.5):
    """一筆粗細不勻、微微抖動的線"""
    n = max(5, int(math.hypot(x1 - x0, y1 - y0) / 4)); a = math.atan2(y1 - y0, x1 - x0) + math.pi / 2; L, R = [], []
    for i in range(n + 1):
        t = i / n; j = r.uniform(-amp, amp); h = w / 2 * r.uniform(.7, 1.25) * (.55 if i in (0, n) else 1)
        x, y = x0 + (x1 - x0) * t + math.cos(a) * j, y0 + (y1 - y0) * t + math.sin(a) * j
        L.append((x + math.cos(a) * h, y + math.sin(a) * h)); R.append((x - math.cos(a) * h, y - math.sin(a) * h))
    return poly(L + R[::-1])


def poly(p): return 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in p) + 'Z'


def wave(r, y, w, amp, n):
    top, bot = [], []
    for i in range(41):
        t = i / 40; x = W * t; h = w / 2 * (1 + .3 * math.sin(t * math.tau * 3)); c = y + amp * math.sin(t * math.tau * n)
        top.append((x, c - h)); bot.append((x, c + h))
    return poly(top + bot[::-1])


def blob(r, x, y, s):
    return poly([(x + math.cos(k * math.tau / 7) * s * r.uniform(.8, 1.2), y + math.sin(k * math.tau / 7) * s * r.uniform(.8, 1.2)) for k in range(7)])


def tile(name, bg, ds, col, seed_white=None):
    d = ''.join(ds)
    use = ''.join(f'<use href="#a" x="{x}" y="{y}"/>' for x in (-W, 0, W) for y in (-H, 0, H))
    extra = f'<path d="{"".join(seed_white)}" fill="#fff"/>' if seed_white else ''
    (OUT / f'c-{name}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="{bg}"/><defs><path id="a" d="{d}" fill="{col}"/></defs>{use}{extra}</svg>')


def main():
    r = random.Random(27)
    grid = lambda dx, dy: [(x + (dx / 2 if (y // dy) % 2 else 0) + dx / 4, y + dy / 2) for y in range(0, H, dy) for x in range(0, W, dx)]
    flecks = lambda n: [line(r, x, y, x + r.uniform(4, 9), y - r.uniform(1, 3), .7) for x, y in [(r.uniform(4, W - 14), r.uniform(5, H - 4)) for _ in range(n)]]
    tile('w', INK, [], INK, flecks(7))                                                             # 工作：塗滿的墨
    tile('i', RED, [], RED, flecks(7))                                                             # 興趣：塗滿的深紅
    tile('l', '#fff', [wave(r, y, 1.5, 2.4, 4) for y in (5, 15, 25, 35)], INK)                     # 學習：波浪
    tile('s', '#fff', [line(r, x, 40, x + 20, 0, 1.9) for x in range(0, 60, 10)], RED)             # Side project：紅斜線
    tile('p', '#fff', [line(r, x, 0, x + 20, 40, 1.6) for x in range(0, 60, 10)], INK)             # 滑手機：反向黑斜線
    tile('z', '#fff', [blob(r, x, y, 1.2) for x, y in grid(10, 10)], INK)                          # 睡眠：小黑點
    tile('h', PINK, [], PINK, flecks(7))                                                           # 耍廢：淡紅
    tile('d', PINK, [wave(r, y, 1.7, 3.6, 5) for y in (10, 30)], RED)                              # 猶豫：淡紅上的亂線
    tile('r', GREY, [], GREY, flecks(7))                                                           # 準備：灰
    tile('t', '#fff', [line(r, x, y, x + 13, y, 2) for y, o in ((7, 0), (20, 10), (33, 0)) for x in range(o, 60 + o, 20)], INK)  # 通勤：路面虛線
    tile('e', '#fff', [blob(r, x, y, 2.9) for x, y in grid(15, 10)], RED)                          # 吃飯：紅圓點
    tile('b', GREY, [line(r, x + 1, y - 4, x - 1, y + 4, 1.7) for x, y in grid(12, 20)], INK)      # 洗澡：灰底水滴
    book = lambda x, y: [line(r, x, y + 3, x - 8, y, 1.9, .3), line(r, x, y + 3, x + 8, y, 1.9, .3), line(r, x, y - 3, x - 8, y - 6, 1.5, .3), line(r, x, y - 3, x + 8, y - 6, 1.5, .3),
                         line(r, x, y - 3.4, x, y + 3.6, 1.7, .2), line(r, x - 8, y - 6.4, x - 8, y + .5, 1.5, .2), line(r, x + 8, y - 6.4, x + 8, y + .5, 1.5, .2)]
    tile('k', PINK, sum((book(x, y) for x, y in ((12, 12), (42, 12), (27, 32), (57, 32))), []), INK)  # 閱讀：淡紅上翻開的書


main()
