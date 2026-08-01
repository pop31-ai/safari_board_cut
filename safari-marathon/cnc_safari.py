"""
САФАРИ-МАРАФОН - генератор G-кода для ЧПУ-фрезеровки настольной игры.

Что режется (фанера/пластик 3 мм):
  1. safari_board_cut.nc  - круглая основа поля (круг 300 мм)
  2. safari_pawns_cut.nc   - 4 фишки-фотографа (круги 25 мм) + 5 маркеров кругов (12 мм)
  3. safari_tokens_cut.nc  - 24 шестигранных жетона клеток (R=12 мм)

Запуск:
  python cnc_safari.py
  python cnc_safari.py --tool 3 --depth 3.2
"""

import argparse
import math

SAFE_Z = 3.0       # безопасная высота, мм
FEED = 700         # подача, мм/мин
PLUNGE_FEED = 250  # погружение, мм/мин
SPINDLE = 12000    # об/мин


class GCodeBuilder:
    def __init__(self):
        self.lines = []

    def header(self, name):
        self.lines += [
            f"( САФАРИ-МАРАФОН: {name} )",
            "( Сгенерировано cnc_safari.py )",
            "",
            "G21 ( единицы: мм )",
            "G90 ( абсолютные координаты )",
            "G17 ( плоскость XY )",
            f"M3 S{SPINDLE} ( шпиндель вкл )",
            "",
        ]

    def footer(self):
        self.lines += ["", "M5 ( шпиндель выкл )", "M30 ( конец )"]

    def comment(self, t):
        self.lines.append(f"( {t} )")

    def rapid(self, x=None, y=None, z=None):
        p = ["G00"]
        if x is not None: p.append(f"X{x:.3f}")
        if y is not None: p.append(f"Y{y:.3f}")
        if z is not None: p.append(f"Z{z:.3f}")
        self.lines.append(" ".join(p))

    def linear(self, x=None, y=None, z=None, f=None):
        p = ["G01"]
        if x is not None: p.append(f"X{x:.3f}")
        if y is not None: p.append(f"Y{y:.3f}")
        if z is not None: p.append(f"Z{z:.3f}")
        if f is not None: p.append(f"F{f}")
        self.lines.append(" ".join(p))

    def arc_cw(self, x, y, i, j, f=None):
        p = ["G02", f"X{x:.3f}", f"Y{y:.3f}", f"I{i:.3f}", f"J{j:.3f}"]
        if f is not None: p.append(f"F{f}")
        self.lines.append(" ".join(p))

    def save(self, path):
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(self.lines))
        print(f"[OK] {len(self.lines)} строк -> {path}")


def cut_profile(gc, name, cx, cy, pts, depth, passes):
    """Обход контура pts (замкнутого списка (x,y)) на глубину за несколько слоёв."""
    gc.comment(f"{name}: центр ({cx:.1f},{cy:.1f})")
    pts = [(cx + x, cy + y) for x, y in pts]
    for layer in range(1, passes + 1):
        dz = depth * layer / passes
        gc.rapid(x=pts[0][0], y=pts[0][1])
        gc.rapid(z=SAFE_Z + 1)
        gc.linear(z=-dz, f=PLUNGE_FEED)
        for px, py in pts[1:]:
            gc.linear(x=px, y=py, f=FEED)
        gc.linear(x=pts[0][0], y=pts[0][1], f=FEED)
        gc.rapid(z=SAFE_Z)


def circle_pts(cx, cy, r, n=64):
    return [(cx + r * math.cos(a), cy + r * math.sin(a))
            for a in [i / n * 2 * math.pi for i in range(n)]]


def hex_pts(cx, cy, r):
    return [(cx + r * math.cos(a), cy + r * math.sin(a))
            for a in [i / 6 * 2 * math.pi + math.pi / 6 for i in range(6)]]


def cut_circle(gc, cx, cy, r, depth, passes, name):
    cut_profile(gc, name, cx, cy, circle_pts(0, 0, r), depth, passes)


def cut_hex(gc, cx, cy, r, depth, passes, name):
    cut_profile(gc, name, cx, cy, hex_pts(0, 0, r), depth, passes)


def grid_positions(cols, rows, x0, y0, dx, dy):
    out = []
    for r in range(rows):
        for c in range(cols):
            out.append((x0 + c * dx, y0 + r * dy))
    return out


def cmd_board(args):
    gc = GCodeBuilder()
    gc.header("основа поля (круг 300 мм)")
    gc.comment(f"материал: {args.material}, глубина {args.depth} мм, фреза {args.tool} мм")
    gc.comment(f"заготовка: {args.stock_w} x {args.stock_h} мм")
    gc.rapid(z=SAFE_Z)
    cut_circle(gc, args.stock_w / 2, args.stock_h / 2, 150 - args.tool / 2,
               args.depth, max(1, round(args.depth / 0.8)), "основа поля")
    gc.footer()
    gc.save("safari_board_cut.nc")


def cmd_pawns(args):
    gc = GCodeBuilder()
    gc.header("фишки-фотографы + маркеры кругов")
    gc.comment(f"материал: {args.material}, глубина {args.depth} мм, фреза {args.tool} мм")
    gc.comment(f"заготовка: {args.stock_w} x {args.stock_h} мм")
    passes = max(1, round(args.depth / 0.8))
    r = args.tool / 2
    gc.rapid(z=SAFE_Z)
    # 4 фишки диаметром 25 мм в ряд
    for i, (px, py) in enumerate(grid_positions(4, 1, 30, 40, 90, 0)):
        cut_circle(gc, px, py, 12.5 - r, args.depth, passes, f"фишка {i + 1}")
    # 5 маркеров кругов диаметром 12 мм
    for i, (px, py) in enumerate(grid_positions(5, 1, 30, 150, 45, 0)):
        cut_circle(gc, px, py, 6 - r, args.depth, passes, f"маркер {i + 1}")
    gc.footer()
    gc.save("safari_pawns_cut.nc")


def cmd_tokens(args):
    gc = GCodeBuilder()
    gc.header("24 шестигранных жетона клеток (R=12 мм)")
    gc.comment(f"материал: {args.material}, глубина {args.depth} мм, фреза {args.tool} мм")
    gc.comment(f"заготовка: {args.stock_w} x {args.stock_h} мм")
    passes = max(1, round(args.depth / 0.8))
    r = args.tool / 2
    gc.rapid(z=SAFE_Z)
    n = 0
    for row in range(6):
        for col in range(4):
            px = 30 + col * 95
            py = 30 + row * 48
            n += 1
            cut_hex(gc, px, py, 12 - r, args.depth, passes, f"жетон {n}")
    gc.footer()
    gc.save("safari_tokens_cut.nc")


def main():
    p = argparse.ArgumentParser(description="ЧПУ-вырезка настольной игры Сафари-марафон")
    p.add_argument("--tool", type=float, default=2.0, help="диаметр фрезы, мм")
    p.add_argument("--depth", type=float, default=3.2, help="глубина реза, мм")
    p.add_argument("--material", default="фанера 3 мм", help="материал")
    p.add_argument("--stock-w", type=float, default=420, help="ширина заготовки, мм")
    p.add_argument("--stock-h", type=float, default=297, help="высота заготовки, мм")
    args = p.parse_args()
    cmd_board(args)
    cmd_pawns(args)
    cmd_tokens(args)


if __name__ == "__main__":
    main()
