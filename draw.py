#!/usr/bin/env python3
"""Render the Sunday 6 December 2026 front page as entry.png (1024x1024).

Layout, written fresh for this entry:
  masthead -> lead headline -> lead illustration + lead text -> 2x2 small
  stories -> dark bottom band. Everything is drawn with PIL; no network.
"""
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 36
INK = (18, 18, 18)
PAPER = (252, 250, 244)
RULE = (18, 18, 18)
GREY = (90, 90, 90)
BAND = (24, 24, 28)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF = "DejaVuSerif.ttf"
SERIF_B = "DejaVuSerif-Bold.ttf"
SANS = "DejaVuSans.ttf"
SANS_B = "DejaVuSans-Bold.ttf"


def wrap(draw, text, fnt, width):
    """Greedy word wrap returning a list of lines that fit `width`."""
    lines, cur = [], ""
    for word in text.split():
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


def para(draw, xy, text, fnt, width, leading, color=INK):
    """Draw wrapped paragraph, return y after the last line."""
    x, y = xy
    for line in wrap(draw, text, fnt, width):
        draw.text((x, y), line, font=fnt, fill=color)
        y += leading
    return y


def headline(draw, xy, text, fnt, width, leading):
    return para(draw, xy, text, fnt, width, leading)


def draw_lead_scene(draw, box):
    """Simple flat illustration: dusk sky, courthouse block, flagpole."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(214, 226, 232), outline=INK, width=2)
    # sky band and sun
    draw.rectangle([x0, y0, x1, y0 + 70], fill=(178, 196, 208))
    draw.ellipse([x1 - 110, y0 + 18, x1 - 46, y0 + 82], fill=(240, 214, 120))
    # ground
    draw.rectangle([x0, y1 - 46, x1, y1], fill=(120, 116, 104))
    # courthouse block with columns
    bx0, bx1 = x0 + 60, x1 - 150
    by0, by1 = y0 + 96, y1 - 46
    draw.rectangle([bx0, by0, bx1, by1], fill=(238, 234, 222), outline=INK, width=2)
    draw.polygon([(bx0 - 12, by0), (bx1 + 12, by0), ((bx0 + bx1) // 2, by0 - 34)],
                 fill=(200, 192, 172), outline=INK)
    for cx in range(bx0 + 22, bx1 - 10, 46):
        draw.rectangle([cx, by0 + 18, cx + 14, by1], fill=(250, 247, 238),
                       outline=INK, width=1)
    # flagpole and flag
    fx = x1 - 96
    draw.rectangle([fx, y0 + 60, fx + 5, y1 - 46], fill=INK)
    draw.polygon([(fx + 5, y0 + 60), (fx + 78, y0 + 74), (fx + 5, y0 + 90)],
                 fill=(178, 34, 34))
    draw.text((x0 + 10, y1 - 30), "FORT HOOD, TEXAS", font=font(SANS_B, 15),
              fill=(255, 255, 255))


def small_story(draw, box, head, body, source):
    x0, y0, x1, y1 = box
    y = headline(draw, (x0, y0), head, font(SERIF_B, 21), x1 - x0, 26)
    y = para(draw, (x0, y + 6), body, font(SERIF, 16), x1 - x0, 21)
    draw.text((x0, y1 - 20), source, font=font(SANS, 13), fill=GREY)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    x0, x1 = MARGIN, W - MARGIN

    # Masthead
    title = "THE SUNDAY CHRONICLE"
    tf = font(SERIF_B, 62)
    d.text(((W - d.textlength(title, font=tf)) / 2, 26), title, font=tf, fill=INK)
    d.line([(x0, 108), (x1, 108)], fill=RULE, width=3)
    d.line([(x0, 114), (x1, 114)], fill=RULE, width=1)
    df = font(SANS, 16)
    d.text((x0, 122), "SUNDAY, 6 DECEMBER 2026", font=df, fill=INK)
    right = "WORLD NEWS  •  ONE PAGE"
    d.text((x1 - d.textlength(right, font=df), 122), right, font=df, fill=INK)
    d.line([(x0, 148), (x1, 148)], fill=RULE, width=1)

    # Lead headline
    y = headline(d, (x0, 160),
                 "U.S. MILITARY EXECUTES FORT HOOD GUNMAN BY FIRING SQUAD",
                 font(SERIF_B, 38), x1 - x0, 46)
    sub = ("First military execution in 65 years  •  Nidal Hasan, convicted of "
           "killing 13 people in the 2009 attack, was put to death on Saturday.")
    y = para(d, (x0, y + 4), sub, font(SERIF, 19), x1 - x0, 25, color=(60, 60, 60))

    # Lead illustration + lead text
    pic = (x0, 312, 560, 528)
    draw_lead_scene(d, pic)
    lx = 584
    y = para(d, (lx, 316),
             "The United States military has executed former Army Major Nidal "
             "Hasan by firing squad at Fort Hood, Texas, the first military "
             "execution in 65 years.",
             font(SERIF, 19), x1 - lx, 25)
    y = para(d, (lx, y + 10),
             "Hasan was convicted of killing 13 people in the 2009 shooting. "
             "The sentence was carried out on Saturday, 6 December 2026.",
             font(SERIF, 19), x1 - lx, 25)
    d.text((lx, y + 8), "Source: NBC News, 6 December 2026",
           font=font(SANS, 14), fill=GREY)

    d.line([(x0, 556), (x1, 556)], fill=RULE, width=2)

    # Four small stories, 2 x 2
    col_w = (x1 - x0 - 28) // 2
    row_h = 168
    stories = [
        ("FIVE TANKERS ABLAZE IN STRAIT OF HORMUZ",
         "Five oil tankers caught fire and exploded off the Strait of Hormuz "
         "while transferring crude between vessels, Iran's navy said. A U.S. "
         "F-16 also went down over the strait; its pilot was rescued by a "
         "drone boat.",
         "Source: Reuters / Associated Press, 6 December 2026"),
        ("AUSTRALIA BRACES AS HEAT TOPS 40°C",
         "Much of Australia faced a severe heatwave on Sunday, with inland "
         "temperatures forecast above 40°C and authorities warning of a "
         "serious bushfire risk across several states.",
         "Source: Reuters, 6 December 2026"),
        ("ZAPORIZHZHIA PLANT BACK ON THE GRID",
         "Ukraine's Zaporizhzhia nuclear power plant was reconnected to the "
         "grid after repairs to the Ferosplavna-1 transmission line, the "
         "International Atomic Energy Agency confirmed.",
         "Source: IAEA, 6 December 2026"),
        ("GAZA BRACES FOR NEW STORM",
         "Gaza prepared for another storm after earlier storms affected "
         "220,000 Palestinians and damaged 103,000 tents, with much of the "
         "territory in ruins and its population displaced.",
         "Source: TRT World, 6 December 2026"),
    ]
    for i, (head, body, source) in enumerate(stories):
        cx = x0 + (i % 2) * (col_w + 28)
        cy = 578 + (i // 2) * (row_h + 12)
        if i % 2 == 1:
            d.line([(x0 + col_w + 14, cy), (x0 + col_w + 14, cy + row_h)],
                   fill=(200, 200, 200), width=1)
        small_story(d, (cx, cy, cx + col_w, cy + row_h), head, body, source)

    # Bottom band
    d.rectangle([(0, 936), (W, H)], fill=BAND)
    band = ("MARKETS  —  Bitcoin fell below $42,000 for the first time in three "
            "years. TSMC broke ground on its fifth Arizona fab, with President "
            "Trump attending.")
    para(d, (x0, 952), band, font(SANS, 16), x1 - x0, 22, color=(240, 240, 240))
    d.text((x0, 996), "THE SUNDAY CHRONICLE  •  6 DECEMBER 2026",
           font=font(SANS, 12), fill=(180, 180, 180))

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG", optimize=True)
    print(f"wrote {out} {os.path.getsize(out)} bytes")


if __name__ == "__main__":
    main()
