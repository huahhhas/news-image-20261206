#!/usr/bin/env python3
"""Draw the world news of Sunday 6 December 2026 as a newspaper front page.

Stdlib only, no network, deterministic: the same bytes on every run.
Writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).
"""
import os
import struct
import zlib

W, H = 1024, 1024

# --- palette ---
PAPER = (247, 243, 234)
INK = (22, 22, 28)
NAVY = (18, 38, 66)
RED = (178, 34, 34)
WHITE = (255, 255, 255)
GREY = (90, 90, 96)
LIGHT = (232, 226, 212)

# --- 5x7 bitmap font (uppercase only; text is normalised to upper case) ---
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * w * h)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def border(self, x, y, w, h, c, t=2):
        self.rect(x, y, w, t, c)
        self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c)
        self.rect(x + w - t, y, t, h, c)

    def hline(self, x, y, w, c, t=2):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=2):
        self.rect(x, y, t, h, c)

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill and d <= r * r:
                    self.set(xx, yy, c)
                elif not fill and r * r - 2 * r <= d <= r * r:
                    self.set(xx, yy, c)

    def triangle(self, pts, c):
        # Filled triangle via the standard sign test: a point is inside when
        # it lies on the same side of all three edges.
        (x0, y0), (x1, y1), (x2, y2) = pts

        def sign(px, py, ax, ay, bx, by):
            return (px - bx) * (ay - by) - (ax - bx) * (py - by)

        minx, maxx = min(x0, x1, x2), max(x0, x1, x2)
        miny, maxy = min(y0, y1, y2), max(y0, y1, y2)
        for yy in range(miny, maxy + 1):
            for xx in range(minx, maxx + 1):
                d0 = sign(xx, yy, x0, y0, x1, y1)
                d1 = sign(xx, yy, x1, y1, x2, y2)
                d2 = sign(xx, yy, x2, y2, x0, y0)
                if (d0 >= 0 and d1 >= 0 and d2 >= 0) or (d0 <= 0 and d1 <= 0 and d2 <= 0):
                    self.set(xx, yy, c)

    def text(self, x, y, s, scale, c):
        s = s.upper()
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT[' '])
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.rect(cx + col * scale, y + row * scale, scale, scale, c)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale):
        return len(s) * 6 * scale - scale

    def wrap(self, s, scale, max_w):
        words, lines, cur = s.upper().split(), [], ""
        for wd in words:
            trial = (cur + " " + wd).strip()
            if self.text_w(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines


# --- the day's stories: reported on Sunday 6 December 2026 ---
STORIES = [
    dict(kicker="USA - JUSTICE", color=NAVY, icon="court",
         head="FORT HOOD GUNMAN EXECUTED BY FIRING SQUAD",
         body="Nidal Hasan, who killed 13 people in 2009, is put to death at Fort Hood, Texas - the US military's first execution in 65 years."),
    dict(kicker="PAKISTAN - ATTACK", color=RED, icon="mine",
         head="8 KILLED IN ATTACK ON GOLD MINE",
         body="Gunmen storm the Barrick mine camp in Balochistan. Australian and South African nationals are among the dead."),
    dict(kicker="CHINA - SPACE", color=(0, 90, 110), icon="satellite",
         head="CHINA TESTED SATELLITE MISSILE SHIELD",
         body="Reuters reports China used a satellite in orbit to try to intercept a missile fired from the ground in October."),
    dict(kicker="GAZA - STORM", color=(40, 80, 140), icon="storm",
         head="GAZA BRACES FOR NEW STORM",
         body="Earlier storms hit 220,000 people and damaged 103,000 tents across the ruined territory."),
    dict(kicker="UKRAINE - WAR", color=(110, 60, 20), icon="shield",
         head="600,000 RUSSIAN TROOPS KILLED, UK SPY CHIEF SAYS",
         body="MI6 puts Russia's dead in Ukraine above 600,000 as strikes pound Kyiv and Ukraine hits a fuel plant in Tver."),
    dict(kicker="MARKETS - MONEY", color=(0, 110, 60), icon="coin",
         head="BITCOIN FALLS BELOW $42,000",
         body="First time under $42,000 in three years. Nvidia delays its quarterly filing over weak controls."),
]


def draw_icon(cv, kind, x, y, s, c):
    """Simple flat illustration, s = icon box size in px."""
    if kind == "court":  # courthouse: roof, columns, base
        cv.triangle([(x, y + s // 4), (x + s, y + s // 4), (x + s // 2, y)], c)
        cv.rect(x + s // 8, y + s // 4 + 6, s // 8, s // 2, c)
        cv.rect(x + 3 * s // 8, y + s // 4 + 6, s // 8, s // 2, c)
        cv.rect(x + 5 * s // 8, y + s // 4 + 6, s // 8, s // 2, c)
        cv.rect(x, y + s // 4 + 6 + s // 2 + 6, s, s // 10, c)
    elif kind == "mine":  # mountain + pickaxe + sun
        cv.circle(x + s * 3 // 4, y + s // 5, s // 8, (220, 160, 40))
        cv.triangle([(x, y + s), (x + s // 2, y + s // 4), (x + s, y + s)], c)
        cv.rect(x + s // 2 - 3, y + s // 2, 6, s // 2, (60, 60, 66))
        cv.rect(x + s // 4, y + s // 2 - 4, s // 2, 8, (60, 60, 66))
    elif kind == "satellite":  # satellite body + solar panels + orbit arc
        cv.rect(x + s // 4, y + s // 3, s // 6, s // 3, c)
        cv.rect(x, y + s // 3 + 4, s // 5, s // 4, (40, 80, 140))
        cv.rect(x + s * 4 // 5, y + s // 3 + 4, s // 5, s // 4, (40, 80, 140))
        cv.circle(x + s // 2, y + s // 2, s // 2, c, fill=False)
        cv.circle(x + s * 3 // 4, y + s // 4, s // 14, (220, 160, 40))
    elif kind == "storm":  # cloud + rain + tent
        cv.circle(x + s // 4, y + s // 3, s // 6, c)
        cv.circle(x + s // 2, y + s // 4, s // 5, c)
        cv.circle(x + s * 3 // 4, y + s // 3, s // 6, c)
        cv.rect(x + s // 6, y + s // 3, s * 2 // 3, s // 6, c)
        for i, dx in enumerate((s // 4, s // 2, s * 3 // 4)):
            cv.rect(x + dx, y + s // 2 + 8 + (i % 2) * 6, 5, s // 6, (40, 80, 140))
        cv.triangle([(x + s // 4, y + s * 3 // 4), (x + s * 3 // 4, y + s * 3 // 4),
                     (x + s // 2, y + s // 2)], (200, 120, 40))
    elif kind == "shield":  # shield with star
        cv.triangle([(x, y), (x + s, y), (x + s // 2, y + s)], c)
        cv.rect(x + s // 6, y, s * 2 // 3, s // 2, c)
        cv.circle(x + s // 2, y + s // 3, s // 8, (220, 160, 40))
    elif kind == "coin":  # coin with $ and falling arrow
        cv.circle(x + s // 2, y + s // 2, s // 3, (200, 160, 40))
        cv.circle(x + s // 2, y + s // 2, s // 3, c, fill=False)
        cv.text(x + s // 2 - 9, y + s // 2 - 11, "$", 3, c)
        cv.rect(x + s * 3 // 4, y + s // 8, 6, s // 2, RED)
        cv.triangle([(x + s * 3 // 4 - 8, y + s // 8 + s // 2),
                     (x + s * 3 // 4 + 14, y + s // 8 + s // 2),
                     (x + s * 3 // 4 + 3, y + s // 8 + s // 2 + 16)], RED)


def build():
    cv = Canvas(W, H, PAPER)
    # masthead
    cv.rect(0, 0, W, 132, NAVY)
    cv.text(16, 14, "THE WORLD IN ONE DAY", 2, (200, 210, 225))
    cv.text(16, 44, "SUNDAY 6 DECEMBER 2026", 6, WHITE)
    cv.text(16, 100, "SIX STORIES THAT DEFINED THE DAY", 2, (200, 210, 225))
    cv.rect(0, 132, W, 6, RED)

    # story grid: 2 columns x 3 rows
    mx, my, gap = 16, 152, 14
    pw = (W - 2 * mx - gap) // 2
    ph = 268
    for i, st in enumerate(STORIES):
        px = mx + (i % 2) * (pw + gap)
        py = my + (i // 2) * (ph + gap)
        cv.rect(px, py, pw, ph, WHITE)
        cv.border(px, py, pw, ph, INK, 2)
        # kicker strip
        cv.rect(px + 2, py + 2, pw - 4, 34, st["color"])
        cv.text(px + 14, py + 11, st["kicker"], 2, WHITE)
        # headline + body on the left, icon on the right
        tx, tw = px + 14, pw - 150
        y = py + 48
        for line in cv.wrap(st["head"], 3, tw):
            cv.text(tx, y, line, 3, INK)
            y += 26
        y += 6
        for line in cv.wrap(st["body"], 2, tw):
            cv.text(tx, y, line, 2, GREY)
            y += 17
        draw_icon(cv, st["icon"], px + pw - 128, py + 62, 112, st["color"])

    # footer
    fy = my + 3 * ph + 2 * gap + 8
    cv.hline(16, fy, W - 32, INK, 3)
    cv.text(16, fy + 12, "THE DAY IN SIX STORIES - SUNDAY 6 DECEMBER 2026 - WORLD NEWS IN ONE IMAGE", 2, INK)
    return cv


def png_bytes(cv):
    raw = b"".join(b"\x00" + bytes(cv.px[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        return out + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    # Gate limits from the kit's RULES.txt: at most 1 MiB and 1024x1024 px.
    # The canvas is fixed at 1024x1024, so dimensions can never drift; the
    # byte check below only ever prints a warning, it never changes output.
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(build())
    if len(data) > 1048576:
        print(f"warning: entry.png is {len(data)} bytes, over the 1 MiB gate")
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)
    print(f"wrote entry.png: {len(data)} bytes, {W}x{H} px")


if __name__ == "__main__":
    main()
