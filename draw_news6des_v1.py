#!/usr/bin/env python3
"""Original broadsheet renderer for Sunday 6 December 2026 (v1, early edition).
Draws a 1024x1024 PNG with PIL only. All layout/text code written for this entry.
Revision: lead illustrations #1/#2 carry labelled, proportional data bars
(Knesset seats 48/53/19 with the 61-seat majority line; Gambia early vote
share Barrow 38.1% vs Darboe 26.6%) instead of unlabelled geometric bars.
No facts changed; DUE items remain DUE.
"""
from PIL import Image, ImageDraw, ImageFont
import math, os, random

W = H = 1024
PAPER = (247, 241, 226); INK = (24, 28, 38); NAVY = (18, 38, 74)
RED = (165, 38, 32); GOLD = (196, 138, 44); TEAL = (22, 102, 104)
GREY = (92, 96, 104); LINE = (176, 166, 146); WHITE = (255, 255, 255)
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def F(path, size): return ImageFont.truetype(path, size)

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img, "RGBA")
# deterministic paper grain, cream areas only (drawn first, panels cover it)
rng = random.Random(20261206)
for _ in range(5200):
    x, y = rng.randrange(W), rng.randrange(H)
    d.point((x, y), fill=(232, 222, 198))

def tw(s, f): return d.textlength(s, font=f)
def fit_font(s, path, size, maxw):
    while size > 7 and tw(s, F(path, size)) > maxw: size -= 1
    return F(path, size)
def wrap(s, f, maxw):
    lines, cur = [], ""
    for word in s.split():
        t = (cur + " " + word).strip()
        if tw(t, f) <= maxw: cur = t
        else:
            if cur: lines.append(cur)
            cur = word
    if cur: lines.append(cur)
    return lines
def text_block(x, y, s, f, fill, maxw, leading, max_lines, bottom):
    lines = wrap(s, f, maxw)[:max_lines]
    for ln in lines:
        assert y + leading <= bottom - 4, f"text overflow: {s[:40]}"
        d.text((x, y), ln, font=f, fill=fill); y += leading
    return y
def centred(cx, y, s, f, fill):
    d.text((cx - tw(s, f) / 2, y), s, font=f, fill=fill)

# ---------- masthead ----------
M = 18; CW = W - 2 * M
centred(W/2, 8, "40 STORIES  ·  11 REGIONS  ·  ALL FROM THIS SUNDAY  ·  EARLY EDITION",
        F(SANSB, 12), RED)
mast = "SUNDAY 6 DECEMBER 2026"
mf = fit_font(mast, SERIF, 58, CW - 10)
centred(W/2, 26, mast, mf, INK)
d.line([(M, 92), (W-M, 92)], fill=INK, width=3)
d.line([(M, 97), (W-M, 97)], fill=INK, width=1)
d.rectangle([M, 102, W-M, 128], fill=NAVY)
centred(W/2, 107, "THE WORLD IN ONE DAY — what is known, and what is due today",
        F(SANSB, 13), WHITE)
# region chips
regions = ["N. AMERICA", "LATIN AM.", "EUROPE", "RUSSIA", "MIDDLE EAST",
           "S. ASIA", "E. ASIA", "SE ASIA", "AFRICA", "OCEANIA", "GLOBAL"]
cx = M; chip_f = F(SANSB, 9)
for r in regions:
    wch = tw(r, chip_f) + 14
    d.rounded_rectangle([cx, 134, cx+wch, 152], 8, outline=NAVY, width=1)
    d.text((cx+7, 138), r, font=chip_f, fill=NAVY); cx += wch + 6
assert cx - 6 <= W - M + 2, f"chips overflow {cx}"
# THE DAY IN UTC strip
d.rectangle([M, 158, W-M, 192], fill=(238, 230, 210), outline=LINE)
d.text((M+8, 162), "THE DAY IN UTC", font=F(SANSB, 10), fill=RED)
utc = "01:00 Gaza braces for storm   ·   11:00 China FA Cup final DUE   ·   14:00 Chess Game 10 DUE   ·   16:30 Spurs v Arsenal DUE   ·   24:00 Israel coalition deadline"
uf = fit_font(utc, SANS, 11, CW - 130)
d.text((M+118, 165), utc, font=uf, fill=INK)
d.text((M+8, 177), "DUE = scheduled for 6 Dec, not yet a result at this early edition.",
       font=F(SANS, 9), fill=GREY)

# ---------- illustration scenes (original, simple editorial shapes) ----------
def scene(box, kind, big, c1, c2):
    x0, y0, x1, y1 = box; w, h = x1-x0, y1-y0
    d.rectangle(box, fill=c1)
    # sun / moon disc + horizon for depth
    d.ellipse([x1-46, y0+8, x1-14, y0+40], fill=(246, 205, 110))
    d.rectangle([x0, y1-14, x1, y1], fill=c2)
    if kind == "parliament":
        # compact parliament building, left half
        for i in range(4):
            bx = x0+16+i*26
            d.rectangle([bx, y0+32, bx+10, y1-14], fill=WHITE)
        d.polygon([(x0+8, y0+32), (x0+122, y0+32), (x0+65, y0+10)], fill=WHITE)
        # labelled seat bar, right half: 48 + 53 + 19 = 120, majority at 61
        px0, py0, px1, py1 = x0+132, y0+6, x1-8, y1-6
        d.rounded_rectangle([px0, py0, px1, py1], 5, fill=PAPER)
        title = "KNESSET SEATS / 120"
        assert tw(title, F(SANSB, 8.5)) <= px1-px0-16, "seat panel title overflow"
        d.text((px0+8, py0+4), title, font=F(SANSB, 8.5), fill=RED)
        bx0, bx1, by = px0+8, px1-8, py0+19
        bw = bx1-bx0
        sx = bx0
        for n, col, tc in [(48, GOLD, WHITE), (53, NAVY, WHITE),
                           (19, (190, 182, 164), INK)]:
            sw = bw*n/120
            d.rectangle([sx, by, sx+sw, by+13], fill=col)
            centred(sx+sw/2, by+1.5, str(n), F(SANSB, 9), tc)
            sx += sw
        mx = bx0 + bw*61/120
        d.line([(mx, by-3), (mx, by+16)], fill=RED, width=2)
        legend = "48 Eisenkot · 53 Netanyahu"
        assert tw(legend, F(SANSB, 8)) <= px1-px0-16, "seat legend overflow"
        d.text((px0+8, by+17), legend, font=F(SANSB, 8), fill=INK)
        d.text((px0+8, by+29), "red line = 61, a majority",
               font=F(SANS, 8), fill=GREY)
    elif kind == "ballot":
        d.rectangle([x0+30, y0+30, x0+110, y1-14], fill=WHITE)
        d.rectangle([x0+42, y0+42, x0+98, y0+50], fill=INK)
        d.polygon([(x0+55, y0+8), (x0+95, y0+8), (x0+85, y0+34), (x0+65, y0+34)], fill=(250,250,246), outline=INK)
        # labelled, proportional early vote-share bars, right half
        px0, py0, px1, py1 = x0+126, y0+6, x1-8, y1-6
        d.rounded_rectangle([px0, py0, px1, py1], 5, fill=PAPER)
        title = "EARLY VOTE SHARE · 4/53 AREAS"
        assert tw(title, F(SANSB, 8.5)) <= px1-px0-16, "vote panel title overflow"
        d.text((px0+8, py0+4), title, font=F(SANSB, 8.5), fill=RED)
        barx = px0+52; maxw = px1-8-barx
        for i, (name, pct, col) in enumerate(
                [("Barrow", 38.1, (232, 184, 64)), ("Darboe", 26.6, WHITE)]):
            ry = py0+19+i*19
            d.text((px0+8, ry), name, font=F(SANSB, 8.5), fill=INK)
            d.rectangle([barx, ry, barx+maxw*pct/50, ry+11],
                        fill=col, outline=GREY)
            d.text((barx+4, ry+1), f"{pct:.1f}%", font=F(SANSB, 8), fill=INK)
        d.text((px0+8, py0+50), "18,409 votes counted so far",
               font=F(SANS, 7.5), fill=GREY)
    elif kind == "plane":
        d.polygon([(x0+20,y1-34),(x0+120,y0+22),(x0+150,y0+22),(x0+95,y1-34)], fill=WHITE)
        d.polygon([(x0+70,y1-30),(x0+35,y1-52),(x0+55,y1-54),(x0+95,y1-34)], fill=RED)
        for i in range(5): d.ellipse([x0+52+i*16, y0+38, x0+60+i*16, y0+46], fill=NAVY)
        for i in range(4):
            px = x0+170+i*26
            d.ellipse([px, y1-42, px+10, y1-32], fill=(250,220,180))
            d.rectangle([px+1, y1-32, px+9, y1-14], fill=TEAL if i%2 else RED)
    elif kind == "factory":
        d.rectangle([x0+24, y0+28, x0+120, y1-14], fill=(210,214,220))
        d.rectangle([x0+36, y0+8, x0+52, y0+32], fill=(160,166,176))
        d.rectangle([x0+70, y0+14, x0+84, y0+32], fill=(160,166,176))
        for i in range(3): d.ellipse([x0+30+i*22, y0+2+i*4, x0+58+i*22, y0+20+i*4], fill=(200,200,200,170))
        d.polygon([(x1-70,y0+10),(x1-58,y0+10),(x1-78,y1-30),(x1-88,y1-30)], fill=(250,190,70))
        d.ellipse([x1-96, y1-42, x1-58, y1-10], fill=(232,110,50))
    elif kind == "storm":
        for i in range(3):
            tx = x0+22+i*72
            d.polygon([(tx,y1-14),(tx+30,y0+30),(tx+60,y1-14)], fill=(236,228,205), outline=INK)
        for i in range(14):
            rx = x0+8+i*((w-16)//14)
            d.line([(rx, y0+6), (rx-7, y0+26)], fill=(170,205,235), width=2)
        d.ellipse([x0+16, y0+2, x0+110, y0+30], fill=(70,82,102))
    elif kind == "flee":
        d.polygon([(x0, y1-14), (x0+90, y0+18), (x0+170, y1-14)], fill=(70,110,74))
        d.polygon([(x0+110, y1-14), (x0+200, y0+26), (x1, y1-14)], fill=(52,88,60))
        for i in range(4):
            px = x0+40+i*52
            d.ellipse([px, y1-44, px+10, y1-34], fill=(90,58,40))
            d.rectangle([px+1, y1-34, px+9, y1-14], fill=(240,180,70) if i%2 else WHITE)
            d.rectangle([px+10, y1-36, px+22, y1-22], fill=RED)
    elif kind == "jet":
        d.polygon([(x0+16,y1-30),(x0+120,y0+20),(x0+170,y0+16),(x0+105,y1-26),(x0+60,y1-18)], fill=(205,212,220))
        d.polygon([(x0+52,y1-24),(x0+24,y1-52),(x0+44,y1-54),(x0+78,y1-28)], fill=RED)
        d.ellipse([x0+118, y0+20, x0+146, y0+32], fill=NAVY)
        for i in range(6): d.arc([x0+10+i*8, y1-24-i*3, x0+90+i*8, y1+8-i*3], 200, 330, fill=(170,205,235), width=2)
    elif kind == "chess":
        for r in range(4):
            for c in range(8):
                if (r+c) % 2 == 0:
                    d.rectangle([x0+16+c*22, y1-46+r*8, x0+38+c*22, y1-38+r*8], fill=(240,232,210))
        d.polygon([(x0+52,y1-46),(x0+66,y0+16),(x0+80,y1-46)], fill=WHITE, outline=INK)
        d.ellipse([x0+58, y0+8, x0+74, y0+24], fill=WHITE, outline=INK)
        d.polygon([(x0+120,y1-46),(x0+134,y0+16),(x0+148,y1-46)], fill=(30,30,36))
        d.ellipse([x0+126, y0+8, x0+142, y0+24], fill=(30,30,36))
    elif kind == "shark":
        for i in range(5): d.arc([x0+6+i*4, y1-40, x0+90+i*4, y1-4], 180, 360, fill=(150,200,230), width=3)
        d.polygon([(x0+70,y1-34),(x0+104,y0+14),(x0+122,y1-34)], fill=(96,110,124))
        d.polygon([(x0+150,y1-30),(x0+196,y1-44),(x0+204,y1-28),(x0+168,y1-20)], fill=(250,214,90))
    elif kind == "candle":
        for i in range(7):
            px = x0+24+i*30
            d.rectangle([px, y1-40-(i%3)*8, px+12, y1-14], fill=(248,242,220))
            d.ellipse([px+2, y1-52-(i%3)*8, px+10, y1-40-(i%3)*8], fill=(250,190,70))
    elif kind == "chart":
        for i, bh in enumerate([44, 30, 52]):
            bx = x0+34+i*58
            d.rectangle([bx, y1-14-bh, bx+34, y1-14], fill=(250,205,90) if i==2 else WHITE)
        d.line([(x0+16,y1-14),(x1-16,y1-14)], fill=WHITE, width=2)
    elif kind == "passport":
        d.rectangle([x0+44, y0+10, x0+124, y1-12], fill=(32,58,110), outline=WHITE, width=2)
        d.ellipse([x0+68, y0+22, x0+100, y0+54], outline=(250,205,90), width=3)
        d.line([(x0+58,y1-26),(x0+110,y1-26)], fill=WHITE, width=3)
        d.line([(x1-70,y0+16),(x1-34,y1-24)], fill=RED, width=6)
        d.line([(x1-34,y0+16),(x1-70,y1-24)], fill=RED, width=6)
    elif kind == "statue":
        d.rectangle([x0+70, y1-30, x0+130, y1-14], fill=(120,110,96))
        d.ellipse([x0+88, y0+8, x0+112, y0+32], fill=(70,62,54))
        d.polygon([(x0+78,y1-30),(x0+88,y0+30),(x0+112,y0+30),(x0+124,y1-30)], fill=(70,62,54))
        d.rectangle([x0+112, y0+40, x0+146, y0+66], fill=WHITE, outline=INK)
        for i in range(4):
            px = x0+24+i*16 if i < 2 else x0+160+(i-2)*16
            d.ellipse([px, y1-40, px+9, y1-31], fill=(250,190,120))
            d.rectangle([px+1, y1-31, px+8, y1-14], fill=(240,140,50))
    # big number, measured, bottom-left on dark pill
    bf = F(SANSB, 17); bw = tw(big, bf) + 14
    d.rounded_rectangle([x0+34, y1-32, x0+34+bw, y1-6], 5, fill=(14,20,36,225))
    d.text((x0+41, y1-29), big, font=bf, fill=(255, 214, 92))

BADGES = {"CONFIRMED": (28,128,62), "OFFICIAL": (176,128,20),
          "REPORTED": (36,92,168), "CLAIM": (205,104,28), "DUE": (120,52,140)}
def card(x, y, w, h, num, kicker, head, deck, kind, big, badge, c1, c2, lead=False):
    d.rectangle([x, y, x+w, y+h], fill=WHITE, outline=LINE, width=1)
    ih = 74 if lead else 50
    scene((x+1, y+1, x+w-1, y+ih), kind, big, c1, c2)
    # number chip
    d.ellipse([x+6, y+6, x+30, y+30], fill=RED)
    nf = F(SANSB, 13); centred(x+18, y+9, str(num), nf, WHITE)
    ty = y + ih + 5
    kf = F(SANSB, 8.5 if not lead else 9.5)
    d.text((x+8, ty), kicker, font=kf, fill=RED)
    # badge right-aligned on kicker row, measured
    bf = F(SANSB, 8); bw = tw(badge, bf) + 10
    assert tw(kicker, kf) + bw + 24 <= w, f"loc+badge overflow #{num}"
    d.rounded_rectangle([x+w-8-bw, ty-1, x+w-8, ty+12], 4, fill=BADGES[badge])
    d.text((x+w-3-bw, ty+1), badge, font=bf, fill=WHITE)
    ty += 15
    hf = F(SERIF, 15 if lead else 11.5)
    ty = text_block(x+8, ty, head, hf, INK, w-16, 17 if lead else 14, 3 if lead else 2, y+h)
    df = F(SANS, 9.5 if lead else 8.5)
    text_block(x+8, ty+1, deck, df, (52,56,66), w-16, 12 if lead else 11, 5 if lead else 4, y+h)

LEADS = [
 (1,"POLITICS · JERUSALEM","Eisenkot races midnight deadline",
  "Gadi Eisenkot must tell President Herzog by midnight Sunday if he has a government. His bloc holds 48 of 120 Knesset seats; 61 make a majority, Netanyahu's bloc 53. — Al Jazeera",
  "parliament","48/120","DUE",(52,74,120),(30,44,78)),
 (2,"ELECTION · BANJUL","Gambia counts: Barrow ahead early",
  "Counting continued into Sunday: after 4 of 53 constituencies, Adama Barrow had 7,023 votes (38.1%) to Ousainou Darboe's 4,889 (26.6%), of 18,409 counted. — Paradise TV / IEC",
  "ballot","38.1%","REPORTED",(28,96,74),(18,64,50)),
 (3,"CRISIS · PAPUA, INDONESIA","1,302 evacuees reach Sentani",
  "Evacuees from Wamena and Oksibil arrived in Sentani on Sunday after unrest that police say killed 62 in Papua and displaced 11,111. West Java's governor flies in to fetch 55 residents. — Tribun / Polri",
  "plane","11,111","CONFIRMED",(36,96,120),(24,64,84)),
]
MED = [
 (4,"TVER, RUSSIA","Ukraine hits chemical plant","Reportedly struck Redkino plant overnight into Sunday; Kyiv says it makes missile fuel. — Kyiv Independent","factory","OVERNIGHT","REPORTED",(70,76,92),(44,48,60)),
 (5,"GAZA","Gaza braces for another storm","New storm nears; earlier storms affected 220,000 people, damaged 103,000 tents. — TRT World","storm","103,000 TENTS","REPORTED",(64,88,110),(42,60,78)),
 (6,"DR CONGO","Fighting nears Uvira","South Kivu clashes near Uvira force families toward Burundi; UN reports displacement. — Al Jazeera","flee","UVIRA","REPORTED",(52,96,66),(34,66,44)),
 (7,"HORMUZ","F-16 loss: friendly fire probed","US officials: downing may be friendly fire; Iranian missile not ruled out. Pilot rescued. — NYT/NBC","jet","F-16","REPORTED",(40,70,110),(26,48,76)),
 (8,"GENEVA · CHESS","Game 10 due: Gukesh must chase","Game 10 starts 14:00 GMT Sunday. Sindarov leads 5.5–3.5; Gukesh has White. — Chess.com","chess","5.5–3.5","DUE",(84,64,44),(56,42,28)),
 (9,"NAROOMA","Surfer killed by shark","Man in his 20s died Sunday surfing off Narooma, 290 km south of Sydney. — Reuters","shark","290 KM","CONFIRMED",(30,110,140),(20,76,100)),
 (10,"SYDNEY","Bondi memorial due Sunday","~15,000 expected at Bondi later Sunday, near a year after shooting killed 15. — Reuters","candle","15,000","DUE",(96,70,90),(64,46,62)),
 (11,"WELLINGTON","NZ Labour wins 2nd recount","Labour won Wairarapa recount; National bloc one seat short. Hamilton E. 16,223–16,034. — Reuters","chart","1 SEAT SHORT","CONFIRMED",(44,84,96),(28,58,68)),
 (12,"PARIS","France halves Russian visas","Half as many tourist visas for Russians in 2027 as in 2025; diplomat checks tightened. — Al Jazeera","passport","½ VISAS","OFFICIAL",(58,66,120),(38,44,84)),
 (13,"NEW DELHI","Ambedkar honoured Sunday","71st Mahaparinirvan Diwas marked Sunday at Prerna Sthal, Parliament lawns. — PIB","statue","71ST","OFFICIAL",(140,96,44),(96,64,28)),
]
y = 198; gap = 8
lw = (CW - 2*gap)//3
for i, s in enumerate(LEADS):
    card(M+i*(lw+gap), y, lw, 202, *s, lead=True)
y += 202 + gap
mw = (CW - 4*gap)//5
for r in range(2):
    for i in range(5):
        card(M+i*(mw+gap), y+r*(146+gap), mw, 146, *MED[r*5+i])
y += 2*146 + 2*gap

# ---------- bottom: map + also-on lists ----------
bot_y, bot_h = y, 240
# map panel
map_w = 302
d.rectangle([M, bot_y, M+map_w, bot_y+168], fill=(226,236,240), outline=LINE)
d.text((M+8, bot_y+5), "WHERE IT HAPPENED", font=F(SANSB, 11), fill=NAVY)
# crude equirectangular continents (original polygons, recognisable silhouettes)
mx, my, mw2, mh = M+8, bot_y+24, map_w-16, 118
def P(lon, lat): return (mx + (lon+180)/360*mw2, my + (75-lat)/140*mh)
continents = [
 [(-168,66),(-140,70),(-125,72),(-110,68),(-95,70),(-85,66),(-80,73),(-75,62),(-65,50),(-70,44),(-76,35),(-81,26),(-84,30),(-90,21),(-97,16),(-105,20),(-114,30),(-122,37),(-124,46),(-132,56),(-152,60),(-166,60)],
 [(-78,7),(-70,11),(-62,10),(-52,5),(-44,-3),(-35,-8),(-39,-15),(-48,-26),(-58,-35),(-65,-41),(-72,-50),(-74,-44),(-73,-30),(-70,-18),(-76,-10),(-80,-4)],
 [(-17,15),(-10,31),(0,36),(10,37),(20,32),(32,31),(35,24),(40,15),(44,11),(51,12),(48,5),(40,-6),(39,-18),(35,-26),(28,-33),(19,-34),(14,-22),(12,-15),(9,-1),(4,6),(-8,5),(-16,12)],
 [(-9,43),(-2,49),(0,51),(8,55),(18,56),(21,60),(25,66),(30,70),(45,68),(60,69),(80,73),(105,77),(130,72),(155,70),(178,66),(170,60),(158,52),(142,50),(135,35),(122,30),(110,20),(100,8),(98,16),(92,16),(88,22),(80,13),(72,20),(66,25),(57,27),(48,30),(43,12),(40,20),(35,36),(27,37),(19,40),(12,44),(3,43),(-9,37)],
 [(113,-22),(114,-34),(124,-33),(132,-32),(138,-35),(145,-38),(150,-37),(153,-27),(146,-19),(142,-11),(136,-12),(130,-13),(122,-17),(114,-22)],
]
for poly in continents:
    d.polygon([P(a,b) for a,b in poly], fill=(196,206,170), outline=(120,132,100))
pins = {1:(35,32),2:(-16,13),3:(138,-3),4:(36,57),5:(34,31),6:(29,-3),7:(56,26),
        8:(6,46),9:(150,-36),10:(151,-34),11:(174,-41),12:(2,49),13:(77,29)}
JITTER={1:(-11,10),3:(0,-2),5:(10,-8),7:(12,8),8:(-12,-8),9:(-13,4),10:(9,-6),12:(0,-13)}
for n,(lon,lat) in pins.items():
    px, py = P(lon,lat); dx,dy2=JITTER.get(n,(0,0)); px+=dx; py+=dy2
    d.ellipse([px-8,py-8,px+8,py+8], fill=RED, outline=WHITE, width=1)
    centred(px, py-6, str(n), F(SANSB, 9), WHITE)
d.text((M+8, bot_y+148), "Pins 1–13 = pictured cards. Early edition: DUE items marked.",
       font=F(SANS, 8.5), fill=GREY)
# by the numbers under map
ny = bot_y + 174
d.rectangle([M, ny, M+map_w, bot_y+bot_h], fill=NAVY)
d.text((M+8, ny+5), "BY THE NUMBERS", font=F(SANSB, 11), fill=(255,214,92))
nums = ["48/120  Eisenkot bloc seats", "38.1%  Barrow, early Gambia count",
        "11,111  displaced in Papua", "103,000  tents damaged in Gaza"]
for i, s in enumerate(nums):
    d.text((M+10, ny+24+i*13), "• " + s, font=F(SANS, 9.5), fill=WHITE)

ALSO = [
 "14 Azores floods: ≥5 hurt, dozens homeless — Al Jazeera",
 "15 UK spy chief warns on Russian AI misinformation — Reuters",
 "16 Hegseth presses $1.5tn Pentagon budget — Reuters",
 "17 CIA: Putin unlikely to weigh Ukraine deal till spring — Reuters",
 "18 New Yorkers march for chef Liang Jiecai — Al Jazeera",
 "19 ICE shooting: man, 48, critical but stable, Texas — AP",
 "20 Canada beat Jamaica 3–1, CONCACAF title Sat — CBC",
 "21 AI + Riemann hypothesis claim; $1m prize open — BBC",
 "22 CNN Hero of Year: cat rescuer, San Bernardino — CNN",
 "23 Albanese vows to contest 2028 election — Guardian",
 "24 Doha Forum ends Sun; Iran open if US serious — Xinhua",
 "25 Hezbollah protests: 100 security hurt since 1 Dec — TASS",
 "26 IRGC says 5 tankers ablaze in Hormuz — Al Jazeera",
 "27 Spurs v Arsenal DUE 16:30 GMT Sunday — Sky Sports",
 "28 Newcastle v Sunderland DUE 14:00 GMT — Sky Sports",
 "29 China FA Cup final DUE: Shanghai Port v Yunnan — Sportradar",
 "30 Juventus v Udinese DUE Sunday, Serie A — Sky Sports",
 "31 Athletic Club v Real Madrid DUE Sunday — Sky Sports",
 "32 NFL Sunday slate DUE across the US — schedules",
 "33 Himalaya snowfall lifts winter tourism — Pioneer",
 "34 Gagan Narang takes IOA president post — Pioneer",
 "35 SpiceJet scheduled flights halted 5–10 Dec — reports",
 "36 Mangione seeks ≤25 years, 'not a hero' — AP",
 "37 Bolsonaro leaves hospital to recover home — Reuters",
 "38 Machado convoy pelted in Venezuela Sat — CNA",
 "39 Lula–Milei clash splits Mercosur summit — AP",
 "40 Six Amerindians reburied in French Guiana — CNN",
]
ax = M + map_w + 10; aw = (W - M - ax - gap)//2
d.text((ax, bot_y+2), "ALSO ON 6 DECEMBER  (14–40)", font=F(SANSB, 11), fill=RED)
for i, s in enumerate(ALSO):
    col = 0 if i < 14 else 1; row = i if i < 14 else i-14
    x = ax + col*(aw+gap); yy = bot_y + 20 + row*15
    f = fit_font(s, SANS, 9, aw)
    assert yy + 12 <= bot_y + bot_h - 4
    d.text((x, yy), s, font=f, fill=INK)
    d.line([(x, yy+13), (x+aw, yy+13)], fill=(222,214,194), width=1)

# ---------- date check + footer ----------
dy = bot_y + bot_h + 6
d.rectangle([M, dy, W-M, dy+44], fill=(255,252,244), outline=RED, width=1)
d.text((M+8, dy+4), "DATE CHECK — not 6 Dec cards:", font=F(SANSB, 10), fill=RED)
dc = ("Fort Hood execution + NROL-132 launch were Sat 5 Dec (US) · OneWeb 21 slipped 6→7 Dec · "
      "Fed/BoC decisions due 9 Dec · Results above marked DUE were not known at this early edition.")
text_block(M+8, dy+19, dc, F(SANS, 9.5), INK, CW-16, 12, 2, dy+44)
d.text((M, dy+48), "40 stories in one picture · make.fun news-image-20261206 · Original drawings, not photographs",
       font=F(SANSB, 10), fill=NAVY)
leg = "CONFIRMED  OFFICIAL  REPORTED  CLAIM  DUE"
d.text((W-M-tw(leg, F(SANSB,9)), dy+48), leg, font=F(SANSB, 9), fill=GREY)

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
img.save(out, optimize=True)
print(out, os.path.getsize(out))
