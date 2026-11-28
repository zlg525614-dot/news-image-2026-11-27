#!/usr/bin/env python3
"""Draw the front page for Friday 27 November 2026 as a single PNG.

The picture is a one-page broadsheet called THE MORNING WIRE.  It is
drawn entirely with Pillow primitives: rules, panels, wrapped text and
small hand-coded scenes (a quadcopter over a desert base, a storm
cloud, a ring of stars, two bar charts and a seat strip).  Running the
file writes entry.png next to it; the output is deterministic.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SIDE = 1024
EDGE = 36                      # page margin in pixels
RIGHT = SIDE - EDGE            # right-hand content boundary

PAPER = (247, 242, 231)
PANEL = (255, 253, 246)
INK = (24, 24, 27)
FAINT = (96, 92, 84)
NAVY = (17, 37, 74)
RED = (176, 32, 44)
GOLD = (196, 148, 43)
SKY = (31, 52, 92)
SAND = (222, 190, 128)
WHITE = (255, 255, 255)

SERIF_CANDIDATES = (
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
)
SANS_CANDIDATES = (
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
)
SANS_BOLD_CANDIDATES = (
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
)


def load_font(candidates, size):
    """Return the first candidate font that exists, at the given size."""
    for path in candidates:
        if Path(path).is_file():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


class Type:
    """The handful of type styles the page is set in."""

    def __init__(self):
        self.masthead = load_font(SERIF_CANDIDATES, 57)
        self.lead_head = load_font(SERIF_CANDIDATES, 45)
        self.head = load_font(SERIF_CANDIDATES, 27)
        self.head_small = load_font(SERIF_CANDIDATES, 24)
        self.body = load_font(SANS_CANDIDATES, 20)
        self.body_small = load_font(SANS_CANDIDATES, 17)
        self.kicker = load_font(SANS_BOLD_CANDIDATES, 16)
        self.dateline = load_font(SANS_BOLD_CANDIDATES, 19)
        self.caption = load_font(SANS_CANDIDATES, 15)
        self.ticker = load_font(SANS_CANDIDATES, 16)
        self.big_num = load_font(SANS_BOLD_CANDIDATES, 34)
        self.date_big = load_font(SANS_BOLD_CANDIDATES, 26)
        self.date_small = load_font(SANS_BOLD_CANDIDATES, 17)


def wrap(draw, text, font, width):
    """Split text into lines that each fit inside width pixels."""
    lines = []
    current = ""
    for word in text.split():
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=font) <= width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def flow_text(draw, xy, text, font, fill, width, leading):
    """Draw wrapped text from xy; return the y just below it."""
    x, y = xy
    for line in wrap(draw, text, font, width):
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def rule(draw, y, x0=EDGE, x1=RIGHT, fill=INK, width=2):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


# ---------------------------------------------------------------- scenes

def drone_scene(draw, box):
    """Dusk sky, a quadcopter on a dashed run-in, a burst over tents."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=SKY)
    ground = y1 - 64
    draw.rectangle([x0, ground, x1, y1], fill=SAND)
    # low sun disc, left of centre
    cx, cy, r = x0 + 86, y0 + 66, 30
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(240, 178, 84))
    # dashed approach path from top right down to the burst point
    bx, by = x1 - 92, ground - 58
    steps = 9
    for i in range(steps):
        t0 = i / steps
        t1 = (i + 0.55) / steps
        draw.line(
            [
                (x1 - 58 - (x1 - 58 - bx) * t0, y0 + 52 + (by - y0 - 52) * t0),
                (x1 - 58 - (x1 - 58 - bx) * t1, y0 + 52 + (by - y0 - 52) * t1),
            ],
            fill=(235, 225, 200),
            width=3,
        )
    # quadcopter silhouette near the top right, kept clear of the edges
    qx, qy = x1 - 64, y0 + 44
    draw.line([(qx - 26, qy - 12), (qx + 26, qy + 12)], fill=WHITE, width=5)
    draw.line([(qx - 26, qy + 12), (qx + 26, qy - 12)], fill=WHITE, width=5)
    for dx, dy in ((-26, -12), (26, 12), (-26, 12), (26, -12)):
        draw.ellipse(
            [qx + dx - 10, qy + dy - 4, qx + dx + 10, qy + dy + 4],
            outline=WHITE,
            width=3,
        )
    draw.ellipse([qx - 8, qy - 8, qx + 8, qy + 8], fill=WHITE)
    # starburst where the strike landed
    import math

    for k in range(12):
        ang = 2 * math.pi * k / 12
        rr = 30 if k % 2 == 0 else 16
        draw.line(
            [(bx, by), (bx + rr * math.cos(ang), by + rr * math.sin(ang))],
            fill=(244, 120, 54),
            width=4,
        )
    draw.ellipse([bx - 9, by - 9, bx + 9, by + 9], fill=(250, 205, 92))
    # two low tents on the ground line
    for tx in (x0 + 42, x0 + 128):
        draw.polygon(
            [(tx, ground), (tx + 34, ground - 30), (tx + 68, ground)],
            fill=(96, 84, 60),
        )
        draw.rectangle([tx + 28, ground - 14, tx + 40, ground], fill=(40, 34, 24))
    # a watchtower at the right edge of the ground
    draw.rectangle([x1 - 44, ground - 52, x1 - 36, ground], fill=(70, 60, 44))
    draw.rectangle([x1 - 52, ground - 66, x1 - 28, ground - 52], fill=(70, 60, 44))


def storm_glyph(draw, cx, cy, scale=1.0):
    """A cloud outline with a lightning bolt under it."""
    s = scale
    cloud = (52, 62, 78)
    for dx, dy, r in ((-34, 6, 24), (0, -8, 30), (34, 6, 24)):
        draw.ellipse(
            [cx + (dx - r) * s, cy + (dy - r) * s, cx + (dx + r) * s, cy + (dy + r) * s],
            fill=cloud,
        )
    draw.rectangle([cx - 56 * s, cy, cx + 56 * s, cy + 16 * s], fill=cloud)
    bolt = [
        (cx + 6 * s, cy + 14 * s),
        (cx - 14 * s, cy + 44 * s),
        (cx - 1 * s, cy + 44 * s),
        (cx - 10 * s, cy + 70 * s),
        (cx + 18 * s, cy + 34 * s),
        (cx + 3 * s, cy + 34 * s),
    ]
    draw.polygon(bolt, fill=(244, 178, 43))


def star_ring(draw, cx, cy, radius):
    """Twelve gold dots in a ring on a navy disc: the European flag."""
    import math

    draw.ellipse(
        [cx - radius - 16, cy - radius - 16, cx + radius + 16, cy + radius + 16],
        fill=NAVY,
    )
    for k in range(12):
        ang = 2 * math.pi * k / 12 - math.pi / 2
        px, py = cx + radius * math.cos(ang), cy + radius * math.sin(ang)
        draw.ellipse([px - 6, py - 6, px + 6, py + 6], fill=GOLD)


def pair_bars(draw, x, y, width, rows):
    """Labelled horizontal bars; rows are (label, value, max, colour)."""
    fonts = Type()
    for label, value, top, colour in rows:
        draw.text((x, y), label, font=fonts.caption, fill=FAINT)
        bx = x
        by = y + 20
        draw.rectangle([bx, by, bx + width, by + 13], fill=(228, 221, 203))
        fill_w = int(width * value / top)
        draw.rectangle([bx, by, bx + fill_w, by + 13], fill=colour)
        draw.text(
            (bx + width + 8, by - 3),
            str(value),
            font=fonts.body_small,
            fill=INK,
        )
        y = by + 26
    return y


def seat_strip(draw, x, y, width, taken, total):
    """A parliament strip: taken seats filled, majority line marked."""
    fonts = Type()
    cell = width / total
    for i in range(total):
        cx = x + i * cell
        colour = NAVY if i < taken else (216, 208, 188)
        draw.rectangle([cx + 0.5, y, cx + cell - 0.5, y + 16], fill=colour)
    half = x + width * (total // 2 + 1) / total
    draw.line([(half, y - 6), (half, y + 24)], fill=RED, width=3)
    draw.text(
        (half - 34, y + 28),
        "majority 66",
        font=fonts.caption,
        fill=RED,
    )
    return y + 50


# ---------------------------------------------------------------- content

DATE_LINE = "FRIDAY 27 NOVEMBER 2026"

LEAD_HEAD = "Drone Strike on Kuwait Base Kills Two Italian Technicians"
LEAD_BODY = (
    "A drone struck a military base in Kuwait, killing two Italian "
    "technicians. Italy and Kuwait blamed Iran; Tehran denied the "
    "charge and proposed a joint investigation."
)

STORM_HEAD = "Thanksgiving Storms Cut Power to 800,000 Homes"
STORM_BODY = (
    "Storms hit both US coasts over Thanksgiving, and power cuts "
    "peaked above 800,000 homes before crews began restoring supply."
)

EU_HEAD = "EU Budget Talks Fail After 12 Hours in Brussels"
EU_BODY = (
    "Leaders left Brussels without a deal on the 2028-34 budget after "
    "12 hours of talks. A row over funding for Ukraine pushed the "
    "decision back to December."
)

UA_HEAD = "Russia Fires 155 Drones Overnight"
UA_BODY = (
    "One killed in Zaporizhzhia; a laser downed a jet-powered drone "
    "for the first time."
)

NZ_HEAD = "Coalition One Seat Short of a Majority"
NZ_BODY = (
    "The final count gives Luxon's coalition 65 of 130 seats. The "
    "Opportunity Party's 7 seats make it the kingmaker."
)

CG_HEAD = "Ebola Cases Pass 12,000 in DR Congo"
CG_BODY = "Fighting in Ituri has forced rescue teams to pull back."

TICKER = (
    "Brent $97.71  •  Spain: snap election Sunday  •  Stocks rally, "
    "Shanghai +3.7%  •  Norse Atlantic bankrupt"
)


# ---------------------------------------------------------------- layout

def masthead(draw, t):
    draw.text((EDGE, 28), "THE MORNING WIRE", font=t.masthead, fill=NAVY)
    # red date box at the right of the masthead
    box = [700, 30, RIGHT, 106]
    draw.rectangle(box, fill=RED)
    span = box[2] - box[0]
    label = "FRIDAY"
    w = draw.textlength(label, font=t.date_small)
    draw.text((box[0] + (span - w) / 2, 40), label, font=t.date_small, fill=WHITE)
    label = "27 NOVEMBER 2026"
    w = draw.textlength(label, font=t.date_big)
    draw.text((box[0] + (span - w) / 2, 64), label, font=t.date_big, fill=WHITE)
    rule(draw, 118, fill=NAVY, width=5)
    rule(draw, 126, fill=NAVY, width=1)
    draw.text((EDGE, 136), "THE DAY IN SIX STORIES", font=t.dateline, fill=INK)
    tail = "LATE EDITION"
    w = draw.textlength(tail, font=t.dateline)
    draw.text((RIGHT - w, 136), tail, font=t.dateline, fill=FAINT)
    rule(draw, 164, fill=FAINT, width=1)


def lead(draw, t):
    draw.text((EDGE, 178), "LEAD STORY — KUWAIT", font=t.kicker, fill=RED)
    y = flow_text(draw, (EDGE, 200), LEAD_HEAD, t.lead_head, INK, 584, 50)
    flow_text(draw, (EDGE, y + 10), LEAD_BODY, t.body, INK, 584, 27)
    drone_scene(draw, [640, 178, RIGHT, 452])
    draw.text(
        (640, 458),
        "A drone strike on a military base in Kuwait.",
        font=t.caption,
        fill=FAINT,
    )
    rule(draw, 486, fill=INK, width=2)


def panel(draw, t, box, kick, head, body, art):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=PANEL, outline=(203, 195, 172), width=1)
    draw.text((x0 + 16, y0 + 12), kick, font=t.kicker, fill=RED)
    if art == "storm":
        storm_glyph(draw, x1 - 52, y0 + 44, scale=0.52)
    elif art == "stars":
        star_ring(draw, x1 - 52, y0 + 44, 24)
    y = flow_text(draw, (x0 + 16, y0 + 38), head, t.head, INK, 330, 30)
    flow_text(draw, (x0 + 16, y + 6), body, t.body_small, INK, x1 - x0 - 32, 22)


def middle_row(draw, t):
    panel(
        draw, t, [EDGE, 502, 500, 686],
        "UNITED STATES — WEATHER", STORM_HEAD, STORM_BODY, "storm",
    )
    panel(
        draw, t, [524, 502, RIGHT, 686],
        "EUROPE — BRUSSELS", EU_HEAD, EU_BODY, "stars",
    )


def bottom_row(draw, t):
    y0 = 702
    draw.line([(340, y0 + 6), (340, 940)], fill=(203, 195, 172), width=1)
    draw.line([(656, y0 + 6), (656, 940)], fill=(203, 195, 172), width=1)

    x = EDGE
    draw.text((x, y0), "UKRAINE — WAR", font=t.kicker, fill=RED)
    y = flow_text(draw, (x, y0 + 24), UA_HEAD, t.head_small, INK, 292, 29)
    y = pair_bars(
        draw, x, y + 8, 200,
        [("fired by Russia", 155, 155, RED), ("shot down", 110, 155, NAVY)],
    )
    flow_text(draw, (x, y + 2), UA_BODY, t.body_small, INK, 292, 22)

    x = 368
    draw.text((x, y0), "NEW ZEALAND — POLITICS", font=t.kicker, fill=RED)
    y = flow_text(draw, (x, y0 + 24), NZ_HEAD, t.head_small, INK, 272, 29)
    y = seat_strip(draw, x, y + 12, 272, 65, 130)
    flow_text(draw, (x, y + 2), NZ_BODY, t.body_small, INK, 272, 22)

    x = 684
    draw.text((x, y0), "DR CONGO — HEALTH", font=t.kicker, fill=RED)
    y = flow_text(draw, (x, y0 + 24), CG_HEAD, t.head_small, INK, 292, 29)
    draw.text((x, y + 10), "12,021", font=t.big_num, fill=INK)
    draw.text((x + 128, y + 24), "confirmed cases", font=t.body_small, fill=FAINT)
    draw.text((x, y + 52), "5,904", font=t.big_num, fill=RED)
    draw.text((x + 104, y + 66), "deaths", font=t.body_small, fill=FAINT)
    flow_text(draw, (x, y + 100), CG_BODY, t.body_small, INK, 292, 22)


def ticker(draw, t):
    y0 = 956
    draw.rectangle([EDGE, y0, RIGHT, 998], fill=INK)
    draw.rectangle([EDGE, y0, EDGE + 92, 998], fill=RED)
    label = "TICKER"
    w = draw.textlength(label, font=t.kicker)
    draw.text((EDGE + (92 - w) / 2, y0 + 13), label, font=t.kicker, fill=WHITE)
    draw.text((EDGE + 110, y0 + 13), TICKER, font=t.ticker, fill=WHITE)


def build():
    img = Image.new("RGB", (SIDE, SIDE), PAPER)
    draw = ImageDraw.Draw(img)
    t = Type()
    masthead(draw, t)
    lead(draw, t)
    middle_row(draw, t)
    bottom_row(draw, t)
    ticker(draw, t)
    return img


if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "entry.png"
    build().save(out, format="PNG")
    print(f"wrote {out}")
