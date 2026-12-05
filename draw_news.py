#!/usr/bin/env python3
"""Draw the 5 December 2026 world-news front page (1024x1024 PNG).

DRAFT edition: drawn in the morning of 5 December 2026 (08:30 CST),
from the news reported so far on 5 December plus the biggest stories
first reported overnight. All facts are sourced in NEWS.md; the final
edition (evening of 6 December) adds the full day's news and the US
market close. Run:
    python3 draw_news.py            # writes entry.png next to this file
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
PAPER = (248, 244, 233)
INK = (24, 22, 18)
RED = (164, 31, 31)
MUTED = (96, 88, 74)
RULE = (24, 22, 18)
LIGHT_RULE = (190, 182, 166)
BLUE = (28, 68, 120)
ORANGE = (214, 106, 24)
SAND = (232, 214, 178)
WHITE = (255, 255, 255)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, text, fnt, max_w, fill=INK, leading=None):
    """Draw wrapped paragraph; returns y after the last line."""
    lh = leading or int(fnt.size * 1.28)
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += lh
    return y


def kicker(draw, x, y, text, size=14):
    f = font(SANS_B, size)
    draw.text((x, y), text.upper(), font=f, fill=RED)
    return y + size + 6


def rule(draw, x0, y, x1, w=2, fill=RULE):
    draw.line([(x0, y), (x1, y)], fill=fill, width=w)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 30  # margin
    R = W - M  # right edge

    # ---------- masthead ----------
    y = 26
    f_kick = font(SANS_B, 15)
    kick = "ONE DAY  ·  ONE IMAGE  ·  THE WORLD'S NEWS"
    d.text(((W - d.textlength(kick, font=f_kick)) / 2, y), kick, font=f_kick, fill=MUTED)
    y += 30
    f_mast = font(SERIF_B, 62)
    mast = "The World in One Image"
    d.text(((W - d.textlength(mast, font=f_mast)) / 2, y), mast, font=f_mast, fill=INK)
    y += 70
    rule(d, M, y, R, 3)
    y += 8
    rule(d, M, y, R, 1)
    y += 12
    f_date = font(SERIF_B, 27)
    date = "SATURDAY  ·  5 DECEMBER 2026"
    d.text(((W - d.textlength(date, font=f_date)) / 2, y), date, font=f_date, fill=RED)
    y += 42
    rule(d, M, y, R, 1, LIGHT_RULE)

    # ---------- lead row ----------
    y += 10
    lead_top = y
    lead_w = 600
    lead_x = M
    # left: Bitcoin lead
    y = kicker(d, lead_x, lead_top, "Markets · Crypto")
    f_head = font(SERIF_B, 40)
    y = para(d, lead_x, y, "Bitcoin slides below $45,000", f_head, lead_w, leading=46)
    y += 4
    f_deck = font(SANS, 17)
    y = para(d, lead_x, y,
             "The coin falls to its lowest since February 2024 in the "
             "first hours of 5 December, as fears that AI could crack "
             "encryption keep investors fleeing crypto.",
             f_deck, lead_w, fill=MUTED)
    y += 10
    # chart panel
    cx0, cy0, cx1, cy1 = lead_x, y, lead_x + lead_w, y + 104
    d.rectangle([cx0, cy0, cx1, cy1], outline=LIGHT_RULE, width=1)
    # scale: $40k bottom, $60k top
    def px(price):
        return cy0 + 10 + (60000 - price) / 20000 * (cy1 - cy0 - 20)
    for price, lab in ((60000, "$60k"), (50000, "$50k"), (40000, "$40k")):
        yy = px(price)
        d.line([(cx0 + 46, yy), (cx1 - 8, yy)], fill=(224, 218, 204), width=1)
        d.text((cx0 + 4, yy - 7), lab, font=font(SANS, 11), fill=MUTED)
    pts = [(58_935, "3 Dec open"), (52_853, "4 Dec close"), (44_829, "5 Dec 00:07 UTC")]
    xs = [cx0 + 90, cx0 + 320, cx1 - 70]
    coords = [(x, px(p)) for x, (p, _) in zip(xs, pts)]
    d.line(coords, fill=RED, width=4)
    for (x, yy), (p, lab) in zip(coords, pts):
        d.ellipse([x - 5, yy - 5, x + 5, yy + 5], fill=RED)
        if yy > cy0 + (cy1 - cy0) * 0.6:  # low point: price above, date below
            d.text((x - 34, yy - 30), f"${p:,}", font=font(SANS_B, 13), fill=INK)
            d.text((x - 34, yy + 10), "5 Dec", font=font(SANS, 11), fill=MUTED)
        else:
            d.text((x - 34, yy + 10), f"${p:,}", font=font(SANS_B, 13), fill=INK)
            d.text((x - 34, yy + 26), lab, font=font(SANS, 11), fill=MUTED)
    y = cy1 + 12
    f_stat = font(SANS_B, 19)
    stats = [("−15%", "since Friday's ~$52,800"), ("Feb 2024", "lowest since"), ("ETH <$1,400", "also falls hard")]
    sx = lead_x
    for big, small in stats:
        d.text((sx, y), big, font=f_stat, fill=RED)
        d.text((sx, y + 24), small, font=font(SANS, 12), fill=MUTED)
        sx += 205
    lead_bottom = y + 44

    # right: Reko Diq
    hx = M + lead_w + 24
    hw = R - hx
    d.line([(hx - 12, lead_top), (hx - 12, lead_bottom)], fill=LIGHT_RULE, width=1)
    y = kicker(d, hx, lead_top, "Pakistan · Mining")
    y = para(d, hx, y, "Hostages seized at Reko Diq mine", font(SERIF_B, 27), hw, leading=31)
    y += 4
    y = para(d, hx, y,
             "Militants attack Barrick's copper-gold camp in Balochistan "
             "and take hostages, including foreign nationals. Pakistan's "
             "security forces launch a rescue operation.",
             font(SANS, 15), hw)
    y += 10
    # small pictogram: desert mine camp with warning triangle
    px0, py0, px1, py1 = hx, y, hx + hw, y + 92
    d.rectangle([px0, py0, px1, py1], fill=SAND)
    d.polygon([(px0 + 40, py1 - 18), (px0 + 110, py1 - 66), (px0 + 180, py1 - 18)],
              fill=(120, 84, 48))
    d.rectangle([px0 + 190, py1 - 44, px0 + 250, py1 - 18], fill=(60, 60, 60))
    d.rectangle([px0 + 196, py1 - 58, px0 + 206, py1 - 44], fill=(60, 60, 60))
    # warning triangle
    tx, ty = px1 - 46, py0 + 26
    d.polygon([(tx, ty - 20), (tx + 22, ty + 16), (tx - 22, ty + 16)], fill=ORANGE)
    d.text((tx - 3, ty - 12), "!", font=font(SANS_B, 20), fill=WHITE)
    d.text((px0 + 6, py0 + 4), "REKO DIQ · BALOCHISTAN", font=font(SANS_B, 11), fill=(96, 66, 30))

    # ---------- divider ----------
    y = max(lead_bottom, py1 + 6) + 4
    rule(d, M, y, R, 2)
    y += 10

    # ---------- card rows ----------
    def card(x, w, top, kick, head, body, head_size=22):
        yy = kicker(d, x, top, kick)
        yy = para(d, x, yy, head, font(SERIF_B, head_size), w, leading=head_size + 5)
        yy += 3
        yy = para(d, x, yy, body, font(SANS, 14), w)
        return yy

    col_w = (R - M - 2 * 24) // 3
    c1, c2, c3 = M, M + col_w + 24, M + 2 * (col_w + 24)
    row1 = y
    b1 = card(c1, col_w, row1, "Cuba · Americas",
              "Leaflet flight over Havana",
              "A small plane drops leaflets calling for free elections "
              "over Havana; Cuba calls it a “flagrant violation” of its "
              "airspace and scrambles a jet. The US denies any role.")
    b2 = card(c2, col_w, row1, "United States · Health",
              "Flu surging across the US",
              "The CDC says 30 states report high or very high flu-like "
              "illness — nearly double the week before. At least 6.4m "
              "illnesses, 85,000 in hospital and 4,800 deaths this season.")
    b3 = card(c3, col_w, row1, "United States · Law",
              "Fort Hood execution to go ahead",
              "The Supreme Court will not stop the execution of Nidal "
              "Hasan, who killed 13 soldiers at Fort Hood in 2009. "
              "It is now set for Saturday.")
    row1_bottom = max(b1, b2, b3)
    d.line([(c2 - 12, row1), (c2 - 12, row1_bottom)], fill=LIGHT_RULE, width=1)
    d.line([(c3 - 12, row1), (c3 - 12, row1_bottom)], fill=LIGHT_RULE, width=1)

    y = row1_bottom + 6
    rule(d, M, y, R, 1, LIGHT_RULE)
    y += 6
    row2 = y
    b1 = card(c1, col_w, row2, "United States · Culture",
              "Kennedy Center can close for two years",
              "A federal judge lifts the block on closing the Kennedy "
              "Center for renovations — but no demolition, no renaming, "
              "and the court keeps oversight.")
    b2 = card(c2, col_w, row2, "Asia · Diplomacy",
              "Kim back home after China state visit",
              "North Korea's Kim Jong Un returns by train after his "
              "first state visit to China in 44 years; talks with Xi "
              "pledged the neighbours would deepen ties.")
    b3 = card(c3, col_w, row2, "Climate",
              "Renewables grow as climate talks collapse",
              "Renewable energy keeps growing worldwide despite the "
              "collapse of the UN climate talks, AP reports — the "
              "world's clean-energy build-out rolls on regardless.")
    row2_bottom = max(b1, b2, b3)
    d.line([(c2 - 12, row2), (c2 - 12, row2_bottom)], fill=LIGHT_RULE, width=1)
    d.line([(c3 - 12, row2), (c3 - 12, row2_bottom)], fill=LIGHT_RULE, width=1)

    # ---------- briefs ----------
    y = row2_bottom + 10
    rule(d, M, y, R, 2)
    y += 8
    y = kicker(d, M, y, "Also in the news", size=14)
    f_brief = font(SANS, 15)
    briefs = ("China 'fires satellite-based weapon at missile' in October test, first reported  ·  "
              "Nepal confirms ~4,000 more deaths from August floods  ·  "
              "UNESCO adds Indian henna to heritage list  ·  "
              "Four Texas deputies wounded in Houston standoff  ·  "
              "Gaza floods damage 22,500 tents; a child drowns  ·  "
              "Cheetah gives birth to four cubs at Kuno")
    y = para(d, M, y, briefs, f_brief, R - M, leading=19)
    y += 6
    rule(d, M, y, R, 1, LIGHT_RULE)
    y += 7
    f_note = font(SANS_B, 12)
    note = ("DRAFT EDITION — drawn 08:30 CST 5 Dec. Final edition (evening of 6 Dec) adds "
            "the full day's news and the US market close.")
    y = para(d, M, y, note, f_note, R - M, leading=16)
    y += 4
    f_foot = font(SANS, 11)
    foot = ("Sources: Finnhub · TradingView · Reuters · AP · CDC · KCNA · UN — as reported on 5 Dec 2026. "
            "Draft edition.")
    d.text((M, y), foot, font=f_foot, fill=MUTED)
    assert y + 14 <= H, f"footer overflows: y={y}"

    img.save(OUT, optimize=True)
    print(f"wrote {OUT}  {os.path.getsize(OUT):,} bytes  {img.size[0]}x{img.size[1]}")


if __name__ == "__main__":
    main()
