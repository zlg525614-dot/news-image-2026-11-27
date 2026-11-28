#!/usr/bin/env python3
"""Render the front page of 'The World in One Page' for 27 November 2026.

A 1024x1024 newspaper front page drawn with PIL only. No photos are
downloaded: every illustration is a hand-drawn vector shape.
Run: python3 render.py  -> writes entry.png next to this file.

The day's stories (Friday 27 November 2026, dated as reported):
  lead   - drone strike on a Kuwaiti military site kills two Italian
           technicians; Italy and Kuwait blame Iran, Tehran denies it
  grid   - EU leaders end Brussels summit with no 2028-34 budget deal
           Russia fires 155 drones at Ukraine overnight; Kyiv claims a
           first laser shoot-down of a jet-powered drone
           New Zealand's ruling coalition ends one seat short of a
           majority in the final election count
           Congo's Ebola outbreak passes 12,000 confirmed cases
  ticker - Thanksgiving storms cut power to 800,000+ US homes, Brent
           crude near $98, Spain's snap election on Sunday, markets rally
"""

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
INK = (18, 18, 18)
PAPER = (250, 247, 238)
GOLD = (176, 141, 44)
RED = (178, 34, 34)
BLUE = (31, 68, 120)
GREY = (90, 88, 82)
ORANGE = (230, 126, 34)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap: the lines of text that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, text, fnt, max_w, leading, color=INK):
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=color)
        y += leading
    return y


def rule(draw, x0, y, x1, width=2, color=INK):
    draw.line([(x0, y), (x1, y)], fill=color, width=width)


# ---------------------------------------------------------------- icons
def icon_drone(draw, x, y, s):
    """Quadcopter drone over a radar dome."""
    cx, cy = x + s * 0.5, y + s * 0.34
    draw.line([(x + s * 0.18, y + s * 0.14), (x + s * 0.82, y + s * 0.54)],
              fill=INK, width=4)
    draw.line([(x + s * 0.82, y + s * 0.14), (x + s * 0.18, y + s * 0.54)],
              fill=INK, width=4)
    draw.rectangle([cx - 13, cy - 9, cx + 13, cy + 9], fill=RED,
                   outline=INK, width=2)
    for px, py in [(x + s * 0.18, y + s * 0.14), (x + s * 0.82, y + s * 0.14),
                   (x + s * 0.18, y + s * 0.54), (x + s * 0.82, y + s * 0.54)]:
        draw.ellipse([px - 11, py - 5, px + 11, py + 5], outline=INK, width=3)
    # dome on the ground
    draw.arc([x + s * 0.28, y + s * 0.62, x + s * 0.72, y + s * 1.02],
             180, 360, fill=BLUE, width=4)
    draw.line([(x + s * 0.28, y + s * 0.82), (x + s * 0.72, y + s * 0.82)],
              fill=BLUE, width=4)


def icon_stars(draw, x, y, s):
    """Ring of stars above a broken line (a budget that would not join)."""
    import math
    cx, cy, r = x + s * 0.5, y + s * 0.44, s * 0.34
    for i in range(12):
        a = 2 * math.pi * i / 12
        sx, sy = cx + r * math.cos(a), cy + r * math.sin(a)
        draw.ellipse([sx - 4, sy - 4, sx + 4, sy + 4], fill=GOLD)
    draw.line([(x + s * 0.08, y + s * 0.9), (x + s * 0.4, y + s * 0.9)],
              fill=RED, width=5)
    draw.line([(x + s * 0.6, y + s * 0.9), (x + s * 0.92, y + s * 0.9)],
              fill=RED, width=5)


def icon_laser(draw, x, y, s):
    """Laser beam striking a jet drone."""
    draw.polygon([(x + s * 0.55, y + s * 0.1), (x + s * 0.95, y + s * 0.3),
                  (x + s * 0.62, y + s * 0.38), (x + s * 0.5, y + s * 0.3)],
                 fill=(70, 80, 95), outline=INK, width=2)
    draw.line([(x + s * 0.08, y + s * 0.92), (x + s * 0.58, y + s * 0.3)],
              fill=RED, width=5)
    for a in range(0, 360, 45):
        import math
        ex = x + s * 0.6 + 13 * math.cos(a * 3.14159 / 180)
        ey = y + s * 0.3 + 13 * math.sin(a * 3.14159 / 180)
        draw.line([(x + s * 0.6, y + s * 0.3), (ex, ey)], fill=ORANGE,
                  width=3)
    draw.rectangle([x + s * 0.02, y + s * 0.88, x + s * 0.16, y + s],
                   fill=INK)


def icon_ballot(draw, x, y, s):
    """Ballot box with a paper going in, one seat left empty."""
    draw.rectangle([x + s * 0.15, y + s * 0.45, x + s * 0.85, y + s * 0.95],
                   fill=BLUE, outline=INK, width=3)
    draw.rectangle([x + s * 0.38, y + s * 0.52, x + s * 0.62, y + s * 0.58],
                   fill=PAPER)
    draw.polygon([(x + s * 0.35, y + s * 0.05), (x + s * 0.62, y + s * 0.05),
                  (x + s * 0.58, y + s * 0.5), (x + s * 0.4, y + s * 0.5)],
                 fill=(255, 255, 255), outline=INK, width=2)
    draw.line([(x + s * 0.42, y + s * 0.2), (x + s * 0.55, y + s * 0.2)],
              fill=GREY, width=3)


def icon_virus(draw, x, y, s):
    """Virus particle with spikes."""
    import math
    cx, cy = x + s * 0.5, y + s * 0.5
    for i in range(10):
        a = 2 * math.pi * i / 10
        ex = cx + s * 0.42 * math.cos(a)
        ey = cy + s * 0.42 * math.sin(a)
        draw.line([(cx, cy), (ex, ey)], fill=RED, width=4)
        draw.ellipse([ex - 6, ey - 6, ex + 6, ey + 6], fill=RED)
    draw.ellipse([cx - s * 0.26, cy - s * 0.26, cx + s * 0.26,
                  cy + s * 0.26], fill=(205, 92, 92), outline=INK, width=3)


def icon_storm(draw, x, y, s):
    """Storm cloud, rain and a lightning bolt."""
    for ox, oy, r in [(0, 10, 18), (22, 0, 24), (50, 8, 20), (26, 14, 22)]:
        draw.ellipse([x + ox, y + oy, x + ox + r, y + oy + r],
                     fill=(70, 80, 95))
    draw.rectangle([x, y + 22, x + 76, y + 36], fill=(70, 80, 95))
    draw.polygon([(x + 40, y + 40), (x + 26, y + 66), (x + 38, y + 66),
                  (x + 30, y + 92), (x + 52, y + 58), (x + 40, y + 58)],
                 fill=(241, 196, 15), outline=INK, width=2)


# ---------------------------------------------------------------- page
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ----
    d.rectangle([0, 0, W, 116], fill=INK)
    d.text((512, 12), "THE WORLD IN ONE PAGE", font=font(SERIF, 54),
           fill=(250, 247, 238), anchor="ma")
    d.text((512, 76), "FRIDAY, 27 NOVEMBER 2026", font=font(SANS_BOLD, 26),
           fill=GOLD, anchor="ma")

    # ---- lead story: Kuwait drone strike ----
    d.text((32, 132), "DRONE STRIKE IN KUWAIT", font=font(SERIF, 50),
           fill=INK)
    d.text((32, 188), "KILLS TWO ITALIANS", font=font(SERIF, 50), fill=INK)
    rule(d, 32, 248, 992, 3)
    lead = ("A drone hit a Kuwaiti military site on Thursday, killing two "
            "Italian technicians who worked on an air-defence system. "
            "Italy and Kuwait blamed Iran. Tehran denied any role and "
            "offered a joint investigation into the attack.")
    para(d, 32, 264, lead, font(SANS, 25), 610, 33)
    icon_drone(d, 726, 258, 190)

    rule(d, 32, 428, 992, 2)

    # ---- storm strip ----
    icon_storm(d, 40, 442, 92)
    d.text((150, 444), "US STORMS", font=font(SANS_BOLD, 21), fill=RED)
    storm = ("Thanksgiving storms battered both US coasts and left more "
             "than 800,000 homes without power at the peak, as floods hit "
             "the East and snow swept the West.")
    para(d, 150, 470, storm, font(SANS, 21), 842, 27)

    rule(d, 32, 548, 992, 2)

    # ---- secondary stories, 2 x 2 grid ----
    stories = [
        ("EUROPE", "EU budget talks collapse",
         "EU leaders ended a Brussels summit with no deal on the "
         "2028-34 budget after 12 hours of talks. A row over Ukraine "
         "funding blocked it; decision pushed to December.",
         icon_stars),
        ("UKRAINE", "155 drones in one night",
         "Russia launched 155 drones overnight, 83 of them jet-powered "
         "Shaheds. Kyiv said 110 were downed, strikes hit 27 sites and "
         "one man died in Zaporizhzhia. Its laser downed a jet drone - "
         "a first.",
         icon_laser),
        ("NEW ZEALAND", "Coalition one seat short",
         "Final count left PM Luxon's coalition on 65 of 130 seats, "
         "one short. The centrist Opportunity Party (7 seats) holds "
         "the balance.",
         icon_ballot),
        ("HEALTH", "Ebola passes 12,000 cases",
         "Congo's outbreak reached 12,021 confirmed cases and 5,904 "
         "deaths, official data showed. Fighting in Ituri forces "
         "response teams out.",
         icon_virus),
    ]
    cells = [(32, 560), (524, 560), (32, 752), (524, 752)]
    for (tag, head, body, icon), (cx, cy) in zip(stories, cells):
        d.text((cx, cy), tag, font=font(SANS_BOLD, 20), fill=RED)
        d.text((cx, cy + 25), head, font=font(SERIF, 26), fill=INK)
        rule(d, cx, cy + 58, cx + 468, 1, GREY)
        icon(d, cx, cy + 68, 92)
        para(d, cx + 110, cy + 64, body, font(SANS, 19), 358, 23)

    # ---- ticker ----
    d.rectangle([0, 918, W, 986], fill=INK)
    d.text((32, 922), "ALSO TODAY", font=font(SANS_BOLD, 19), fill=GOLD)
    ticker = ("Brent crude $97.71 on Hormuz tanker attacks  |  Spain "
              "votes Sunday in a snap election  |  Markets rally, "
              "Shanghai +3.7%  |  Norse Atlantic files for bankruptcy "
              "as fuel costs soar")
    para(d, 32, 946, ticker, font(SANS, 15), 960, 19,
         color=(250, 247, 238))

    # ---- footer ----
    d.text((512, 992), "Sources: One Turn News, 10 Things, AJP, CNA, "
           "Kyiv Post reports  |  Events dated as reported; Thursday "
           "events marked in text.", font=font(SANS, 14), fill=GREY,
           anchor="ma")

    img.save("entry.png", optimize=True)
    print("wrote entry.png", img.size)


if __name__ == "__main__":
    main()
