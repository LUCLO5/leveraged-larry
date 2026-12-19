import math, random
import cairocffi as cairo
from larry import (W, H, WHITE, YEL, GRN, RED, SKIN, BLK, GREY, clamp, ease_out, ease_in, pop, shake, font,
                   caption, rrect, larry, bg, sparkle, bill)
from enron import box
import runner

SCENES = [4.5, 5.5, 6.5, 5.0, 6.0, 7.0, 5.5, 4.0]
BANK = dict(suit=(0.1, 0.1, 0.12), hair=(0.15, 0.12, 0.1), tie=YEL)

def house(ctx, x, y, s=1.0, rot=0.0, col=(0.85, 0.75, 0.6), big=False):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    w = 220 if big else 120; h = 160 if big else 90
    ctx.rectangle(-w / 2, -h, w, h); ctx.set_source_rgb(*col); ctx.fill_preserve()
    ctx.set_source_rgb(*BLK); ctx.set_line_width(5); ctx.stroke()
    ctx.move_to(-w / 2 - 20, -h); ctx.line_to(0, -h - w * 0.55); ctx.line_to(w / 2 + 20, -h); ctx.close_path()
    ctx.set_source_rgb(0.75, 0.25, 0.25); ctx.fill_preserve(); ctx.set_source_rgb(*BLK); ctx.stroke()
    ctx.rectangle(-w * 0.12, -h * 0.55, w * 0.24, h * 0.55); ctx.set_source_rgb(0.4, 0.25, 0.15); ctx.fill()
    if big:
        for sx in (-1, 1):
            ctx.rectangle(sx * w * 0.32 - 22, -h * 0.75, 44, 40); ctx.set_source_rgb(0.6, 0.85, 1); ctx.fill()
    ctx.restore()

def keys(ctx, hx, hy):
    ctx.save(); ctx.translate(hx, hy - 10); ctx.set_source_rgb(0.95, 0.75, 0.2); ctx.set_line_width(7)
    ctx.arc(0, -30, 18, 0, 2 * math.pi); ctx.stroke(); ctx.move_to(0, -12); ctx.line_to(0, 40); ctx.stroke()
    ctx.move_to(0, 25); ctx.line_to(14, 25); ctx.move_to(0, 38); ctx.line_to(12, 38); ctx.stroke(); ctx.restore()

def s0(ctx, t):
    bg(ctx); shake(ctx, t, 1.4, 26)
    caption(ctx, [("LARRY MAKES ", WHITE), ("$30K", YEL), (" A YEAR.", WHITE)], 400, 74, pop(t, 0.0))
    caption(ctx, [("THE BANK GAVE HIM A", WHITE)], 530, 70, pop(t, 1.4))
    caption(ctx, [("$700K MORTGAGE.", RED)], 650, 104, pop(t, 1.7), rot=-0.03)
    house(ctx, 760, 1560, 1.4 * pop(t, 1.7, 0.4), big=True)
    larry(ctx, 300, 1560, 1.05, t, mouth="grin", arm_l=(-0.8, 0.5), arm_r=(1.0, -0.9), item=keys if t > 1.7 else None)
    if t > 2.8: caption(ctx, [("(2006. This really happened. A lot.)", WHITE)], 1700, 44, pop(t, 2.8))

def s1(ctx, t):
    bg(ctx)
    caption(ctx, [("NO INCOME?", WHITE)], 390, 86, pop(t, 0.0))
    caption(ctx, [("NO JOB?", WHITE)], 500, 86, pop(t, 0.6))
    caption(ctx, [("NO PROBLEM.", GRN)], 630, 110, pop(t, 1.2), rot=-0.04)
    shake(ctx, t, 1.2, 20)
    # bank desk
    ctx.set_source_rgb(0.35, 0.25, 0.18); ctx.rectangle(560, 1300, 440, 260); ctx.fill()
    font(ctx, 40); ctx.set_source_rgb(*WHITE); ctx.move_to(640, 1420); ctx.show_text("BANK")
    larry(ctx, 800, 1310, 0.75, t, mouth="grin", arm_l=(-1.2, 0.2), arm_r=(0.8, 0.5), **BANK)
    for k in range(6):
        p = clamp((t - 1.5 - k * 0.3) / 0.6)
        if p > 0: bill(ctx, 640 - 300 * p, 1200 + 40 * math.sin(p * math.pi) - 120 * p + k * 20, p * 3, 0.8)
    larry(ctx, 260, 1560, 1.0, t, mouth="grin", arm_l=(-0.8, 0.5), arm_r=(1.0, -0.3))
    if t > 2.8: caption(ctx, [("(called \"NINJA loans\". real name.)", YEL)], 1700, 46, pop(t, 2.8))

def s2(ctx, t):
    bg(ctx)
    caption(ctx, [("THE BANK BUNDLED LARRY'S", WHITE)], 380, 66, pop(t, 0.0))
    caption(ctx, [("LOAN WITH ", WHITE), ("1,000 OTHERS", YEL)], 470, 72, pop(t, 0.3))
    r = random.Random(1)
    for k in range(18):
        t0 = 0.8 + k * 0.17
        sx, sy = r.uniform(100, 980), r.uniform(700, 900)
        p = ease_in((t - t0) / 0.7) if t > t0 else 0
        if p >= 1: continue
        house(ctx, sx + (540 - sx) * p, sy + (1280 - sy) * p, 0.6 * (1 - 0.6 * p), rot=p * 3)
    # funnel + bond box
    ctx.set_source_rgba(1, 1, 1, 0.15); ctx.move_to(300, 1100); ctx.line_to(780, 1100); ctx.line_to(600, 1260); ctx.line_to(480, 1260); ctx.close_path(); ctx.fill()
    box(ctx, 540, 1400, 1.5, label="BOND")
    if t > 4.2: caption(ctx, [("\"MORTGAGE-BACKED SECURITY\"", GRN)], 1640, 48, pop(t, 4.2))
    if t > 5.0: caption(ctx, [("...then sold to investors worldwide", WHITE)], 1720, 42, pop(t, 5.0), outline=False)

def s3(ctx, t):
    bg(ctx)
    caption(ctx, [("THE RATING AGENCY", WHITE)], 390, 80, pop(t, 0.0))
    caption(ctx, [("LOOKED AT THE BOX:", WHITE)], 490, 70, pop(t, 0.3))
    box(ctx, 540, 1150, 2.0, label="BOND")
    st = 1.6
    shake(ctx, t, st, 28)
    if t > st:
        caption(ctx, [("AAA", YEL)], 1130, 200, pop(t, st, 0.22), rot=-0.15)
        for i in range(5): sparkle(ctx, 300 + i * 120, 900 + 20 * math.sin(t * 8 + i), 30)
        caption(ctx, [("the SAFEST rating there is", WHITE)], 1520, 50, pop(t, st + 0.5))
    if t > 3.2: caption(ctx, [("(on loans to people with no income)", RED)], 1700, 46, pop(t, 3.2))

def s4(ctx, t):
    bg(ctx)
    caption(ctx, [("BANKS BORROWED", WHITE)], 380, 84, pop(t, 0.0))
    caption(ctx, [("~30x", RED), (" TO BUY MORE", WHITE)], 500, 92, pop(t, 0.3))
    n = int(clamp((t - 0.6) / 2.6) * 9)
    for k in range(n):
        wob = math.sin(t * 6 + k * 0.5) * k * 1.6
        box(ctx, 720 + wob, 1500 - k * 100, 0.85, label="BOND", rot=wob * 0.003)
    larry(ctx, 280, 1560, 0.9, t, mouth="grin", arm_l=(-0.8, 0.5), arm_r=(1.1, -0.6), **BANK)
    if t > 3.4: caption(ctx, [("at 30x, a ", WHITE), ("~3% drop", YEL), (" =", WHITE)], 1660, 52, pop(t, 3.4))
    if t > 4.0: caption(ctx, [("WIPED OUT", RED)], 1750, 70, pop(t, 4.0))

def s5(ctx, t):
    bg(ctx)
    fall = 2.0
    caption(ctx, [("THEN HOUSE PRICES FELL", WHITE)], 380, 72, pop(t, 0.0))
    caption(ctx, [("EVERYWHERE AT ONCE.", RED)], 480, 80, pop(t, 0.5))
    # domino houses
    for k in range(7):
        x = 120 + k * 140; t0 = fall + k * 0.15
        a = ease_in((t - t0) / 0.35) * 1.4 if t > t0 else 0
        ctx.save(); ctx.translate(x + 60, 980); ctx.rotate(a); ctx.translate(-60, 0)
        house(ctx, 0, 0, 0.85); ctx.restore()
    crash = 3.4
    shake(ctx, t, crash, 46, 0.8)
    if t > crash:
        u = t - crash; r = random.Random(9)
        for k in range(9):
            box(ctx, 540 + r.uniform(-600, 600) * u, 1400 + r.uniform(-1400, -800) * u + 1700 * u * u, 0.8, "BOND", rot=u * r.uniform(-6, 6))
        caption(ctx, [("SEPT 2008: LEHMAN BROTHERS", WHITE)], 1180, 56, pop(t, crash + 0.3))
        caption(ctx, [("BANKRUPT", RED)], 1320, 140, pop(t, crash + 0.5, 0.22), rot=-0.12)
        caption(ctx, [("biggest bankruptcy in U.S. history", WHITE)], 1700, 44, pop(t, crash + 1.4))
    else:
        larry(ctx, 540, 1560, 0.8, t, mouth="O" if t > fall else "smile", eyes=1.4 if t > fall else 1.0,
              sweat=t > fall, arm_l=(-0.8, 0.5), arm_r=(0.8, 0.5))

def s6(ctx, t):
    bg(ctx)
    caption(ctx, [("EVERYONE ASSUMED:", WHITE)], 390, 78, pop(t, 0.0))
    caption(ctx, [("\"houses don't all fall", YEL)], 500, 66, pop(t, 0.4), outline=False)
    caption(ctx, [("at the same time\"", YEL)], 580, 66, pop(t, 0.4), outline=False)
    caption(ctx, [("THEY DID.", RED)], 720, 110, pop(t, 1.6), rot=-0.04)
    shake(ctx, t, 1.6, 22)
    caption(ctx, [("CORRELATION + LEVERAGE", WHITE)], 900, 60, pop(t, 2.6))
    caption(ctx, [("= DISASTER", RED)], 990, 70, pop(t, 2.9))
    larry(ctx, W / 2, 1560, 0.8, t, mouth="sad", arm_l=(-0.6, 0.7), arm_r=(0.6, 0.7))

def s7(ctx, t):
    bg(ctx, (0.2, 0.16, 0.06))
    caption(ctx, [("AAA DOESN'T MEAN", WHITE)], 420, 86, pop(t, 0.0))
    caption(ctx, [("SAFE.", YEL)], 540, 120, pop(t, 0.35), rot=-0.03)
    shake(ctx, t, 0.35, 18)
    caption(ctx, [("FOLLOW SO YOU DON'T", WHITE)], 1690, 54, pop(t, 1.4))
    caption(ctx, [("BECOME ", WHITE), ("LARRY", YEL)], 1765, 64, pop(t, 1.6))
    wv = math.sin(t * 12) * 0.5
    larry(ctx, W / 2, 1560, 0.9, t, mouth="smile", arm_l=(-0.8, 0.5), arm_r=(0.9 + wv * 0.3, -1.1 + wv))

EV = [(0, 0, "pop"), (0, 1.4, "pop"), (0, 1.7, "ding"), (0, 2.8, "pop"),
      (1, 0, "pop"), (1, 0.6, "pop"), (1, 1.2, "bonk"), (1, 1.5, "coin"), (1, 2.1, "coin"), (1, 2.8, "pop"),
      (2, 0, "pop"), (2, 0.3, "pop"), (2, 1.5, "slide"), (2, 4.2, "ding"), (2, 5.0, "pop"),
      (3, 0, "pop"), (3, 0.3, "pop"), (3, 1.6, "thud"), (3, 1.7, "magic"), (3, 3.2, "pop"),
      (4, 0, "pop"), (4, 0.3, "pop"), (4, 1.0, "up"), (4, 3.4, "pop"), (4, 4.0, "bonk"),
      (5, 0, "pop"), (5, 0.5, "pop"), (5, 2.0, "slide"), (5, 3.4, "crash"), (5, 3.9, "bonk"), (5, 4.8, "trombone"),
      (6, 0, "pop"), (6, 0.4, "pop"), (6, 1.6, "bonk"), (6, 2.6, "pop"), (6, 2.9, "thud"),
      (7, 0, "pop"), (7, 0.35, "bonk"), (7, 1.4, "pop"), (7, 1.6, "pop")]

if __name__ == "__main__":
    runner.run("Leveraged_Larry_ep5_2008", "LEVERAGED LARRY  ep. 5  ·  2008", SCENES,
               [s0, s1, s2, s3, s4, s5, s6, s7], EV, [((5, 3.3), (6, 2.5))])
