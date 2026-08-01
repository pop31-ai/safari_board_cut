"""
САФАРИ-МАРАФОН - генератор файлов для печати (ПОЛИГРАЙ + ПОЛИАРТ).

Печать:
  - board_a2.pdf  - поле-континент: трек из 24 клеток на фоне саванны, A2
  - pawns_a4.pdf  - 4 фишки-фотографа + 5 маркеров кругов (A4)
  - dice_a4.pdf   - развёртки двух кубиков d6 (A4)
  - rules_a4.pdf  - краткие правила (A4)

Запуск:
  python generate_print.py
"""

import math
import os
import random
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(__file__), "print")
os.makedirs(OUT, exist_ok=True)

MM = 300 / 25.4          # пикселей в миллиметре (300 dpi)
FONT_DIR = "C:\\Windows\\Fonts"

A2_W, A2_H = int(420 * MM), int(594 * MM)
A4_W, A4_H = int(210 * MM), int(297 * MM)

PLAYER_COLORS = [
    (255, 107, 53),   # Оранжевый
    (53, 196, 106),   # Зелёный
    (63, 138, 232),   # Синий
    (232, 194, 47),   # Золотой
]
PLAYER_NAMES = ["ЮЛА", "ТОНТО", "СИМБА", "РИО"]

CELL_TYPES = ['START', 'PHOTO', 'DRONE', 'GOLDEN', 'PHOTO', 'PLANK', 'GUIDE',
              'PHOTO', 'PIT', 'DRONE', 'PHOTO', 'PLANK', 'GUIDE', 'PHOTO',
              'GOLDEN', 'DRONE', 'PHOTO', 'PLANK', 'GUIDE', 'PHOTO', 'DRONE',
              'PLANK', 'PHOTO', 'PIT']
CELL_COLOR = {
    'START': (255, 217, 140),
    'PHOTO': (63, 127, 79),
    'DRONE': (138, 90, 47),
    'GOLDEN': (216, 165, 58),
    'PLANK': (176, 58, 47),
    'GUIDE': (74, 122, 138),
    'PIT': (58, 58, 58),
}
CELL_NAME = {
    'START': 'Старт/Финиш',
    'PHOTO': 'Фотоохота',
    'DRONE': 'Сбить дрона',
    'GOLDEN': 'Золотой час',
    'PLANK': 'Планка',
    'GUIDE': 'Гид сафари',
    'PIT': 'Яма',
}

OCEAN = (47, 127, 174)
SAND = (214, 192, 138)
SAVANNA = (168, 156, 82)
FOREST = (74, 116, 60)
DESERT = (224, 206, 160)
MOUNT = (150, 144, 138)
SNOW = (238, 240, 244)
RIVER = (72, 140, 190)


def mm(v):
    return int(v * MM)


def font(size, bold=False):
    name = "arialbd.ttf" if bold else "arial.ttf"
    return ImageFont.truetype(os.path.join(FONT_DIR, name), mm(size))


def text_w(draw, s, f):
    b = draw.textbbox((0, 0), s, font=f)
    return b[2] - b[0]


def centered(draw, cx, cy, s, f, fill):
    w = text_w(draw, s, f)
    draw.text((cx - w / 2, cy), s, font=f, fill=fill)


def save_pdf(img, path):
    Image.init()
    img.save(path)
    png = os.path.splitext(path)[0] + ".png"
    img.save(png)
    print("[OK]", path, "->", png)


# ---------------------------------------------------------------- континент
def continent_background(draw, cx, cy, R):
    """Рисует фон: океан, большой континент с биомами, реку, горы."""
    # океан (уже залит в board), волны
    for i in range(60):
        a = random.random() * math.pi * 2
        r = R + 10 + random.random() * 30
        x, y = cx + math.cos(a) * r, cy + math.sin(a) * r * 0.85
        draw.ellipse([x - 14, y - 4, x + 14, y + 4], fill=(90, 160, 200))
    # континент: гладкий многоугольник
    rnd = random.Random(42)
    pts = []
    n = 120
    base = R * 0.72
    for k in range(n):
        a = k / n * math.pi * 2
        r = base + rnd.uniform(-40, 40) * mm(1)
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r * 0.92))
    draw.polygon(pts, fill=SAND)
    # биомы
    for _ in range(90):
        a = random.random() * math.pi * 2
        r = random.random() * base
        x, y = cx + math.cos(a) * r, cy + math.sin(a) * r * 0.92
        rr = mm(random.uniform(8, 22))
        c = random.choice([SAVANNA, SAVANNA, SAVANNA, FOREST, FOREST, DESERT])
        draw.ellipse([x - rr, y - rr, x + rr, y + rr], fill=c)
    # река
    rp = []
    for t in range(0, 101):
        x = (t - 50) / 50 * base * 1.4 + math.sin(t / 100 * 6) * 20
        y = cy + (t - 50) / 50 * (A2_H * 0.42) + math.cos(t / 100 * 5) * 24
        rp.append((cx + x, y))
    draw.line(rp, fill=RIVER, width=mm(4))
    # горы с пиками
    for _ in range(26):
        a = random.random() * math.pi * 2
        r = random.random() * base
        x, y = cx + math.cos(a) * r, cy + math.sin(a) * r * 0.92
        hgt = mm(random.uniform(10, 26))
        wd = mm(random.uniform(8, 16))
        draw.polygon([(x - wd, y), (x, y - hgt), (x + wd, y)], fill=MOUNT)
        draw.polygon([(x - wd * 0.25, y - hgt * 0.45), (x, y - hgt),
                      (x + wd * 0.25, y - hgt * 0.45)], fill=SNOW)
    # золотая спираль в центре
    phi = 1.618
    sp = []
    for k in range(240):
        a = k * 0.06
        r = min(cx - 20, 2.2 * (phi ** (k / 16)))
        sp.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    for i in range(1, len(sp), 3):
        x, y = sp[i]
        draw.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(196, 148, 72))


def draw_cell_icon(draw, cx, cy, r, typ):
    """Простой полиарт-значок клетки (без эмодзи)."""
    h = r * 0.62
    w = r * 0.62
    if typ == 'START':
        draw.rectangle([cx - w * 0.4, cy - h * 0.5, cx + w * 0.4, cy + h * 0.5],
                       fill=(20, 20, 20))
        draw.rectangle([cx - w * 0.4, cy - h * 0.5, cx, cy - h * 0.25], fill=(255, 255, 255))
        draw.rectangle([cx, cy - h * 0.25, cx + w * 0.4, cy], fill=(255, 255, 255))
        draw.rectangle([cx - w * 0.4, cy, cx, cy + h * 0.25], fill=(255, 255, 255))
        draw.rectangle([cx, cy, cx + w * 0.4, cy + h * 0.25], fill=(20, 20, 20))
    elif typ == 'PHOTO':
        draw.rounded_rectangle([cx - w, cy - h * 0.6, cx + w, cy + h * 0.6],
                               radius=h * 0.25, fill=(240, 240, 240))
        draw.ellipse([cx - w * 0.45, cy - h * 0.3, cx + w * 0.45, cy + h * 0.3],
                     fill=(80, 120, 160))
        draw.rectangle([cx - w * 0.7, cy - h * 0.75, cx - w * 0.3, cy - h * 0.35],
                       fill=(240, 240, 240))
    elif typ == 'DRONE':
        draw.line([cx - w, cy, cx + w, cy], fill=(40, 40, 40), width=3)
        draw.line([cx, cy - w, cx, cy + w], fill=(40, 40, 40), width=3)
        draw.ellipse([cx - w * 0.35, cy - w * 0.35, cx + w * 0.35, cy + w * 0.35],
                     fill=(200, 40, 30))
    elif typ == 'GOLDEN':
        draw.ellipse([cx - h * 0.5, cy - h * 0.5, cx + h * 0.5, cy + h * 0.5],
                     fill=(255, 190, 60))
        for i in range(8):
            a = i / 8 * math.pi * 2
            draw.line([cx + math.cos(a) * h * 0.6, cy + math.sin(a) * h * 0.6,
                       cx + math.cos(a) * h * 0.95, cy + math.sin(a) * h * 0.95],
                      fill=(255, 190, 60), width=3)
    elif typ == 'PLANK':
        draw.rounded_rectangle([cx - w, cy - h * 0.2, cx + w, cy + h * 0.2],
                               radius=3, fill=(150, 60, 40))
        draw.rectangle([cx - 2, cy - h * 0.5, cx + 2, cy + h * 0.5], fill=(255, 220, 150))
    elif typ == 'GUIDE':
        draw.polygon([(cx - w, cy - h * 0.6), (cx + w, cy), (cx - w, cy + h * 0.6)],
                     fill=(200, 220, 230))
    elif typ == 'PIT':
        draw.ellipse([cx - h * 0.55, cy - h * 0.55, cx + h * 0.55, cy + h * 0.55],
                     fill=(40, 40, 40))


def draw_board():
    img = Image.new("RGB", (A2_W, A2_H), OCEAN)
    draw = ImageDraw.Draw(img)
    CX, CY = mm(210), mm(300)          # центр поля, px
    R = mm(130)                        # радиус трека, px
    continent_background(draw, CX, CY, R)
    # трек: кольцо
    draw.ellipse([CX - (R + mm(30)), CY - (R + mm(30)), CX + (R + mm(30)), CY + (R + mm(30))],
                 outline=(90, 66, 30), width=mm(3))
    for i, typ in enumerate(CELL_TYPES):
        a = math.pi / 2 - i / len(CELL_TYPES) * math.pi * 2
        x, y = CX + math.cos(a) * R, CY + math.sin(a) * R
        cr = mm(14)
        draw.ellipse([x - cr, y - cr, x + cr, y + cr], fill=CELL_COLOR[typ],
                     outline=(255, 255, 255), width=mm(1.2))
        draw_cell_icon(draw, x, y, cr, typ)
        centered(draw, x, y + cr + mm(4), str(i), font(4.5, True), (250, 245, 230))
        if typ == 'START':
            draw.ellipse([x - cr - mm(4), y - cr - mm(4), x + cr + mm(4), y + cr + mm(4)],
                         outline=(255, 220, 150), width=mm(2))
    # заголовок
    centered(draw, CX, mm(16), "САФАРИ-МАРАФОН", font(22, True), (60, 38, 18))
    centered(draw, CX, mm(34), "5 кругов · 10 минут · больше фото = победа",
             font(9), (70, 46, 26))
    # легенда
    ly = A2_H - mm(118)
    draw.rounded_rectangle([mm(30), ly, A2_W - mm(30), A2_H - mm(18)],
                           radius=mm(8), fill=(250, 245, 230), outline=(150, 120, 70))
    draw.text((mm(48), ly + mm(8)), "Клетки поля:", font=font(11, True), fill=(60, 38, 18))
    ly += mm(30)
    col = 0
    for typ in CELL_NAME:
        x = mm(48) + col * mm(90)
        draw.ellipse([x, ly, x + mm(12), ly + mm(12)], fill=CELL_COLOR[typ])
        draw.text((x + mm(16), ly - mm(1)), CELL_NAME[typ], font=font(8), fill=(60, 38, 18))
        col += 1
    ly += mm(20)
    draw.text((mm(48), ly),
              "Победа: первым пройти 5 кругов. При равенстве - больше фото и бонусов.",
              font=font(7), fill=(90, 66, 40))
    draw.text((mm(48), ly + mm(12)),
              "Ход: бросок двух кубиков -> движение -> действие клетки -> лог бонусов.",
              font=font(7), fill=(90, 66, 40))
    draw.text((mm(48), ly + mm(24)),
              "Печать/вырезка фишек и жетонов: python cnc_safari.py",
              font=font(7), fill=(120, 100, 70))
    return img


def draw_pawns():
    img = Image.new("RGB", (A4_W, A4_H), (250, 246, 236))
    draw = ImageDraw.Draw(img)
    centered(draw, A4_W / 2, mm(10), "ФИШКИ-ФОТОГРАФЫ + МАРКЕРЫ КРУГОВ", font(13, True), (40, 26, 12))
    for i, (col, name) in enumerate(zip(PLAYER_COLORS, PLAYER_NAMES)):
        cx = A4_W / 2
        cy = mm(46) + i * mm(42)
        r = mm(14)
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col, outline=(255, 255, 255),
                     width=mm(2))
        # фотограф: голова + тело + камера
        draw.ellipse([cx - mm(3.5), cy - mm(3), cx + mm(3.5), cy + mm(3)], fill=(244, 217, 176))
        draw.polygon([(cx - mm(5), cy + mm(3)), (cx - mm(2), cy + mm(10)),
                      (cx + mm(2), cy + mm(10)), (cx + mm(5), cy + mm(3))], fill=col)
        draw.rectangle([cx + mm(3), cy + mm(1), cx + mm(8), cy + mm(5)], fill=(20, 20, 20))
        centered(draw, cx + mm(18), cy - mm(4), name, font(9, True), (50, 34, 16))
        centered(draw, cx + mm(18), cy + mm(5), "фишка-" + str(i + 1), font(7), (110, 90, 60))
    centered(draw, A4_W / 2, mm(226), "МАРКЕРЫ КРУГОВ (5 шт на игрока):", font(9, True), (50, 34, 16))
    for j in range(5):
        cx = A4_W / 2 - mm(60) + j * mm(28)
        cy = mm(244)
        draw.ellipse([cx - mm(8), cy - mm(8), cx + mm(8), cy + mm(8)],
                     fill=(255, 217, 140), outline=(90, 66, 30), width=mm(1))
        centered(draw, cx, cy - mm(4), str(j + 1), font(8, True), (60, 38, 18))
    return img


def draw_die_net(cx, cy, size, draw):
    s = size
    # верхняя грань (face 1)
    def face(x0, y0, dots):
        draw.rounded_rectangle([x0, y0, x0 + s, y0 + s], radius=mm(3),
                               fill=(250, 244, 230), outline=(120, 90, 50), width=mm(2))
        posmap = {1: [(.5, .5)], 2: [(.3, .3), (.7, .7)], 3: [(.3, .3), (.5, .5), (.7, .7)],
                  4: [(.3, .3), (.7, .3), (.3, .7), (.7, .7)],
                  5: [(.3, .3), (.7, .3), (.5, .5), (.3, .7), (.7, .7)],
                  6: [(.3, .25), (.7, .25), (.3, .5), (.7, .5), (.3, .75), (.7, .75)]}
        for dx, dy in posmap.get(dots, [(.5, .5)]):
            r = mm(1.6)
            draw.ellipse([x0 + dx * s - r, y0 + dy * s - r, x0 + dx * s + r, y0 + dy * s + r],
                         fill=(70, 40, 15))
    face(cx - s / 2, cy - s / 2 - s, 2)   # верх
    face(cx - s - s / 2, cy - s / 2, 1)   # лево
    face(cx - s / 2, cy - s / 2, 6)       # центр
    face(cx + s - s / 2, cy - s / 2, 5)   # право
    face(cx - s / 2, cy - s / 2 + s, 3)   # низ


def draw_dice():
    img = Image.new("RGB", (A4_W, A4_H), (250, 246, 236))
    draw = ImageDraw.Draw(img)
    centered(draw, A4_W / 2, mm(10), "КУБИКИ d6 (склей по контуру)", font(13, True), (40, 26, 12))
    s = mm(26)
    draw_die_net(A4_W / 2 - mm(30), mm(60), s, draw)
    draw_die_net(A4_W / 2 + mm(30), mm(60), s, draw)
    centered(draw, A4_W / 2, mm(150), "Вырежи по сплошной линии, согни по пунктирным,", font(8), (90, 66, 40))
    centered(draw, A4_W / 2, mm(160), "собери грани в кубик и заклей клапаны.", font(8), (90, 66, 40))
    return img


def draw_rules():
    path = os.path.join(os.path.dirname(__file__), "rules.md")
    lines = []
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for ln in f.read().splitlines():
                lines.append(ln.rstrip())
    pages = []
    page = Image.new("RGB", (A4_W, A4_H), (250, 246, 236))
    draw = ImageDraw.Draw(page)
    y = mm(16)
    fsize = 9
    for ln in lines:
        if not ln.strip():
            continue
        bold = ln.lstrip().startswith("#")
        f = font(fsize, bold)
        if bold:
            ln = ln.lstrip("# ").upper()
        # перенос по ширине
        maxw = A4_W - mm(36)
        words = ln.split(" ")
        buf = ""
        for w in words:
            t = (buf + " " + w).strip()
            if text_w(draw, t, f) <= maxw:
                buf = t
            else:
                draw.text((mm(18), y), buf, font=f, fill=(40, 26, 12))
                y += mm(fsize + 3)
                buf = w
        if buf:
            draw.text((mm(18), y), buf, font=f, fill=(40, 26, 12))
            y += mm(fsize + 3)
        if y > A4_H - mm(24):
            pages.append(page)
            page = Image.new("RGB", (A4_W, A4_H), (250, 246, 236))
            draw = ImageDraw.Draw(page)
            y = mm(16)
    if y > mm(16):
        pages.append(page)
    for i, pg in enumerate(pages):
        pd = ImageDraw.Draw(pg)
        centered(pd, A4_W / 2, A4_H - mm(14),
                 f"САФАРИ-МАРАФОН · правила — стр. {i + 1}/{len(pages)}",
                 font(7), (120, 100, 70))
    return pages


def main():
    board = draw_board()
    save_pdf(board, os.path.join(OUT, "board_a2.pdf"))
    save_pdf(draw_pawns(), os.path.join(OUT, "pawns_a4.pdf"))
    save_pdf(draw_dice(), os.path.join(OUT, "dice_a4.pdf"))
    rules_pages = draw_rules()
    rules_pages[0].save(os.path.join(OUT, "rules_a4.pdf"),
                        save_all=True, append_images=rules_pages[1:])
    rules_pages[0].save(os.path.join(OUT, "rules_a4.png"))
    print("[OK]", os.path.join(OUT, "rules_a4.pdf"))


if __name__ == "__main__":
    main()
