#!/usr/bin/env python3
"""Render the 3 December 2026 front page from stories.json (PIL, no network).

Layout: masthead date, lead story, UTC timeline strip, three-column
section grid, markets ticker, DATE CHECK line, footer. Deterministic:
same stories.json always yields the same bytes.
"""
import json
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024
MARGIN = 24
CONTENT = W - 2 * MARGIN

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

INK = (18, 18, 18)
PAPER = (252, 250, 244)
RED = (178, 34, 34)
NAVY = (16, 32, 64)
GOLD = (214, 178, 94)
GREY = (90, 90, 90)
RULE = (150, 150, 150)


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap using real pixel widths."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, fnt, width, fill, spacing=3, max_lines=None):
    lines = wrap(draw, text, fnt, width)
    if max_lines:
        lines = lines[:max_lines]
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += fnt.size + spacing
    return y


def main():
    with open(os.path.join(HERE, "stories.json"), encoding="utf-8") as fh:
        data = json.load(fh)

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    y = 16
    f_top = font(SANS_B, 15)
    d.text((MARGIN, y), "THE WORLD IN ONE IMAGE", font=f_top, fill=INK)
    right = "EARLY EDITION  ·  00:30 UTC"
    d.text((W - MARGIN - d.textlength(right, font=f_top), y), right,
           font=f_top, fill=GREY)
    y += 22
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=INK, width=3)
    y += 10

    # Masthead: giant date.
    f_date = font(SERIF, 82)
    title = "3 DECEMBER 2026"
    d.text(((W - d.textlength(title, font=f_date)) / 2, y), title,
           font=f_date, fill=INK)
    y += 96
    f_sub = font(SANS_B, 16)
    sub = "THURSDAY  ·  THE DAY'S NEWS, VERIFIED AS IT HAPPENED"
    d.text(((W - d.textlength(sub, font=f_sub)) / 2, y), sub,
           font=f_sub, fill=RED)
    y += 30
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=INK, width=2)
    y += 10

    # Lead story box.
    lead = data["lead"]
    box_top = y
    d.rectangle([MARGIN, box_top, W - MARGIN, box_top + 118],
                outline=INK, width=2)
    d.rectangle([MARGIN, box_top, MARGIN + 10, box_top + 118], fill=RED)
    lx = MARGIN + 22
    f_kick = font(SANS_B, 14)
    d.text((lx, box_top + 8), "LEAD STORY  —  CULTURE", font=f_kick, fill=RED)
    f_head = font(SANS_B, 33)
    d.text((lx, box_top + 28), lead["headline"], font=f_head, fill=INK)
    f_sum = font(SANS, 18)
    draw_wrapped(d, lx, box_top + 66, lead["summary"], f_sum,
                 CONTENT - 34, INK, spacing=2, max_lines=2)
    y = box_top + 118 + 12

    # UTC timeline strip.
    strip_top = y
    d.rectangle([MARGIN, strip_top, W - MARGIN, strip_top + 96], fill=NAVY)
    f_tl = font(SANS_B, 14)
    d.text((MARGIN + 10, strip_top + 6), "THE DAY IN UTC",
           font=f_tl, fill=GOLD)
    items = data["timeline"]
    col_w = CONTENT / len(items)
    f_time = font(SANS_B, 15)
    f_titem = font(SANS, 13)
    for i, item in enumerate(items):
        cx = MARGIN + i * col_w + 8
        d.text((cx, strip_top + 28), item["utc"], font=f_time, fill=GOLD)
        draw_wrapped(d, cx, strip_top + 48, item["text"], f_titem,
                     col_w - 16, (240, 240, 240), spacing=1, max_lines=3)
    y = strip_top + 96 + 12

    # Section grid: three columns.
    sections = data["sections"]
    cols = [[sections[0], sections[3]], [sections[1]], [sections[2]]]
    col_w = (CONTENT - 2 * 12) / 3
    f_sec = font(SANS_B, 17)
    f_sh = font(SANS_B, 17)
    f_ss = font(SANS, 13)
    sec_top = y
    section_end = sec_top
    for ci, col_sections in enumerate(cols):
        cx = MARGIN + ci * (col_w + 12)
        cy = sec_top
        for sec in col_sections:
            d.rectangle([cx, cy, cx + col_w, cy + 30], fill=INK)
            d.text((cx + 8, cy + 6), sec["name"], font=f_sec, fill=(255, 255, 255))
            cy += 30 + 8
            for story in sec["stories"]:
                cy = draw_wrapped(d, cx, cy, story["headline"], f_sh,
                                  col_w, INK, spacing=1, max_lines=2)
                cy = draw_wrapped(d, cx, cy + 1, story["summary"], f_ss,
                                  col_w, (60, 60, 60), spacing=1, max_lines=2)
                cy += 7
            cy += 4
        section_end = max(section_end, cy)
    y = section_end + 6

    # Markets ticker (labelled last closes, Wed 2 Dec).
    tick_top = y
    d.rectangle([MARGIN, tick_top, W - MARGIN, tick_top + 30], fill=(238, 232, 220))
    f_tick = font(SANS_B, 14)
    while d.textlength(data["ticker"], font=f_tick) > CONTENT - 16 and f_tick.size > 10:
        f_tick = font(SANS_B, f_tick.size - 1)
    d.text((MARGIN + 8, tick_top + 7), data["ticker"], font=f_tick, fill=INK)
    y = tick_top + 30 + 8

    # DATE CHECK line.
    f_dc = font(SANS_B, 13)
    y = draw_wrapped(d, MARGIN, y, data["date_check"], f_dc,
                     CONTENT, RED, spacing=2, max_lines=3)
    y += 6
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=RULE, width=1)
    y += 8

    # Footer.
    f_foot = font(SANS, 13)
    n = sum(len(s["stories"]) for s in sections) + 1
    foot = (f"Sources: Reuters, Associated Press, BBC, The West Australian, "
            f"AEMC  ·  {n} verified stories  ·  Rendered 00:30 UTC 3 Dec 2026  ·  "
            f"Full-day rebuild to follow before entries close.")
    draw_wrapped(d, MARGIN, y, foot, f_foot, CONTENT, GREY, spacing=2,
                 max_lines=2)

    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
