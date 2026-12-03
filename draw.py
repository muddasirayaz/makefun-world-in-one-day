#!/usr/bin/env python3
"""Compose the 3 December 2026 world-news front page (1024x1024).

Layout: broadsheet masthead, illustrated lead story, 8-panel grid,
sport + word-of-the-year strip. All text is drawn here so it stays
crisp; the only raster art is the generated Kyiv hero banner.
Run: python3 draw.py  ->  entry.png
"""
from PIL import Image, ImageDraw, ImageFont
import os

HERE = os.path.dirname(os.path.abspath(__file__))
W = H = 1024
PAPER = (246, 241, 231)
INK = (20, 33, 61)
RED = (179, 64, 42)
AMBER = (217, 138, 43)
TEAL = (31, 111, 107)
GREY = (84, 90, 104)
RULE = (20, 33, 61)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def F(path, size):
    return ImageFont.truetype(path, size)

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)
MX = 36                      # side margin
CW = W - 2 * MX              # content width

def text_w(s, font):
    return d.textbbox((0, 0), s, font=font)[2]

def wrap(s, font, max_w):
    words, lines, cur = s.split(), [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if text_w(t, font) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines

# ---------------- masthead ----------------
y = 24
d.rectangle([MX, y, MX + CW, y + 5], fill=INK)
y += 12
f_title = F(SERIF_B, 52)
title = "THE WORLD IN ONE DAY"
d.text((MX + (CW - text_w(title, f_title)) / 2, y), title, font=f_title, fill=INK)
y += 62
f_date = F(SERIF_B, 30)
date = "Thursday · 3 December 2026"
d.text((MX + (CW - text_w(date, f_date)) / 2, y), date, font=f_date, fill=RED)
y += 40
f_strap = F(SANS, 17)
strap = "11 stories · 6 regions · what happened, as reported"
d.text((MX + (CW - text_w(strap, f_strap)) / 2, y), strap, font=f_strap, fill=GREY)
y += 28
d.rectangle([MX, y, MX + CW, y + 3], fill=INK)
d.rectangle([MX, y + 6, MX + CW, y + 7], fill=INK)
y += 18

# ---------------- lead story ----------------
hero = Image.open(os.path.join(HERE, "assets", "hero.jpg")).convert("RGB")
hero_h = 158
# centre-crop hero to the banner box
scale = max(CW / hero.width, hero_h / hero.height)
hw, hh = int(hero.width * scale), int(hero.height * scale)
hero_r = hero.resize((hw, hh), Image.LANCZOS)
ox, oy = (hw - CW) // 2, (hh - hero_h) // 3
img.paste(hero_r.crop((ox, oy, ox + CW, oy + hero_h)), (MX, y))
d.rectangle([MX, y, MX + CW - 1, y + hero_h - 1], outline=INK, width=2)
# tag chip over hero
f_tag = F(SANS_B, 16)
tag = "EUROPE · WAR"
tw = text_w(tag, f_tag) + 20
d.rectangle([MX, y + hero_h - 30, MX + tw, y + hero_h], fill=RED)
d.text((MX + 10, y + hero_h - 26), tag, font=f_tag, fill=(255, 255, 255))
y += hero_h + 10
f_lead_h = F(SERIF_B, 34)
d.text((MX, y), "Drones over Kyiv", font=f_lead_h, fill=INK)
y += 42
f_lead_s = F(SANS, 20)
lead = ("Russian drone strikes hit Kyiv and Kharkiv in a day of attacks; "
        "the German embassy was damaged and 17+ people were killed across Ukraine.")
for ln in wrap(lead, f_lead_s, CW):
    d.text((MX, y), ln, font=f_lead_s, fill=(40, 48, 66))
    y += 25
y += 6
d.rectangle([MX, y, MX + CW, y + 2], fill=RULE)
y += 12

# ---------------- story grid ----------------
stories = [
    ("ASIA · DIPLOMACY", TEAL, "Kim Jong Un in Beijing",
     "First China state visit in 15 years; talks with Xi Jinping."),
    ("MIDDLE EAST · UN", RED, "UN: war crimes in Lebanon",
     "Report faults Israel and Hezbollah; Israel rejects findings."),
    ("MIDDLE EAST", RED, "Israel razes six settler outposts",
     "Rare West Bank crackdown after settler attacks."),
    ("SOUTH ASIA · INDIA", AMBER, "Lok Sabha to grow to 850 seats",
     "Delimitation bills pass 363–166; 33% of seats for women."),
    ("AFRICA · SUDAN", TEAL, "UAE quits Sudan peace group",
     "Mediation falters as the war grinds on."),
    ("UNITED STATES · TECH", INK, "Nvidia chief faces Capitol Hill",
     "Lawmakers probe how AI chips reached China."),
    ("EUROPE · DEFENCE", INK, "Germany's €6.7bn space shield",
     "Berlin plans a space-defence package for parliament."),
    ("ENERGY · MARKETS", AMBER, "Brent crude tops $96",
     "Hormuz mine claims rattle tanker shipping."),
]
col_w = (CW - 16) // 2
row_h = 100
f_h = F(SANS_B, 23)
f_s = F(SANS, 18)
f_t = F(SANS_B, 14)
for i, (tag, colour, head, sub) in enumerate(stories):
    cx = MX + (i % 2) * (col_w + 16)
    cy = y + (i // 2) * (row_h + 6)
    # number disc
    d.ellipse([cx, cy + 2, cx + 30, cy + 32], fill=colour)
    n = str(i + 1)
    d.text((cx + (30 - text_w(n, f_tag)) / 2, cy + 6), n, font=f_tag, fill=(255, 255, 255))
    tx = cx + 42
    d.text((tx, cy), tag, font=f_t, fill=colour)
    yy = cy + 20
    for ln in wrap(head, f_h, col_w - 42)[:2]:
        d.text((tx, yy), ln, font=f_h, fill=INK)
        yy += 27
    for ln in wrap(sub, f_s, col_w - 42)[:2]:
        d.text((tx, yy), ln, font=f_s, fill=(52, 60, 78))
        yy += 22
    if i % 2 == 0:
        d.line([cx + col_w + 8, cy, cx + col_w + 8, cy + row_h - 6], fill=(200, 192, 172), width=1)
y += 4 * (row_h + 6) + 2
d.rectangle([MX, y, MX + CW, y + 2], fill=RULE)
y += 12

# ---------------- bottom strip ----------------
half = (CW - 16) // 2
d.rectangle([MX, y, MX + half, y + 78], fill=INK)
d.text((MX + 14, y + 8), "SPORT · CRICKET", font=f_t, fill=(255, 214, 140))
d.text((MX + 14, y + 26), "India–NZ Test drawn, series 0–0", font=F(SANS_B, 20), fill=(255, 255, 255))
d.text((MX + 14, y + 52), "KL Rahul named player of the series.", font=F(SANS, 16), fill=(220, 226, 238))
x2 = MX + half + 16
d.rectangle([x2, y, x2 + half, y + 78], fill=RED)
d.text((x2 + 14, y + 8), "WORD OF THE YEAR 2026", font=f_t, fill=(255, 224, 200))
d.text((x2 + 14, y + 26), "“Slopaganda”", font=F(SANS_B, 20), fill=(255, 255, 255))
d.text((x2 + 14, y + 52), "Oxford's pick: AI-made propaganda.", font=F(SANS, 16), fill=(255, 235, 220))
y += 90
f_foot = F(SANS, 14)
foot = "As reported on 3 December 2026 · Sources: Reuters · AP · UN OHCHR · Oxford University Press"
d.text((MX + (CW - text_w(foot, f_foot)) / 2, y), foot, font=f_foot, fill=GREY)

out = os.path.join(HERE, "entry.png")
img.save(out, optimize=True)
print("wrote", out, os.path.getsize(out), "bytes", img.size)
img.resize((300, 300), Image.LANCZOS).save(os.path.join(HERE, "preview300.png"))
print("wrote preview300.png")
