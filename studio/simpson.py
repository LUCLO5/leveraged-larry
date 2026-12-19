import math
import cairocffi as cairo
from larry import (W, H, WHITE, YEL, GRN, RED, SKIN, BLK, GREY, clamp, ease_out, pop, shake, font,
                   caption, rrect, larry, bg, sparkle)
import runner

SCENES = [4.5, 5.5, 5.5, 6.0, 7.0, 6.0, 4.0]
LINDA = dict(suit=(0.45, 0.12, 0.2), hair=(0.95, 0.78, 0.35), tie=YEL, long_hair=True)
PURPLE = (0.75, 0.55, 1)

def card(ctx, x, y, who, frac, pct, col, k, win=False):
    if k <= 0.01: return
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k)
    rrect(ctx, -220, -150, 440, 300, 28); ctx.set_source_rgba(1, 1, 1, 0.08); ctx.fill_preserve()
    ctx.set_source_rgb(*(YEL if win else (0.35, 0.38, 0.48))); ctx.set_line_width(8 if win else 4); ctx.stroke()
    ctx.restore()
    caption(ctx, [(who, col)], y - 95 * k, 50, k, x=x, outline=False)
    caption(ctx, [(frac, WHITE)], y - 20 * k, 46, k, x=x, outline=False)
    caption(ctx, [(pct, col)], y + 75 * k, 96, k, x=x)
    if win: caption(ctx, [("WINS", YEL)], y - 175 * k, 44, k, x=x, rot=0.06)

def matchup(ctx, t, title, sub, l, n, lwin, tint=None):
    bg(ctx, tint)
    caption(ctx, [title], 380, 92, pop(t, 0.0))
    caption(ctx, [(sub, WHITE)], 480, 46, pop(t, 0.3), outline=False)
    card(ctx, 280, 780, "LARRY", l[0], l[1], WHITE, pop(t, 0.8), win=lwin and t > 2.4)
    card(ctx, 800, 780, "LINDA", n[0], n[1], PURPLE, pop(t, 1.3), win=(not lwin) and t > 2.4)
    if t > 2.4: shake(ctx, t, 2.4, 18)
    larry(ctx, 280, 1560, 0.85, t, mouth="grin" if lwin and t > 2.4 else ("O" if t > 2.4 else "smile"),
          arm_l=(-1.1, -1.0) if lwin and t > 2.4 else (-0.8, 0.5), arm_r=(1.1, -1.0) if lwin and t > 2.4 else (0.8, 0.5),
          eyes=1.4 if (not lwin and t > 2.4) else 1.0)
    larry(ctx, 800, 1560, 0.85, t + 1, mouth="grin" if (not lwin and t > 2.4) else "smile",
          arm_l=(-1.1, -1.0) if (not lwin and t > 2.4) else (-0.8, 0.5), arm_r=(1.1, -1.0) if (not lwin and t > 2.4) else (0.8, 0.5), **LINDA)

def s0(ctx, t):
    bg(ctx); shake(ctx, t, 1.7, 30)
    caption(ctx, [("LARRY BEAT LINDA", WHITE)], 400, 86, pop(t, 0.0))
    caption(ctx, [("IN EVERY MARKET.", WHITE)], 510, 86, pop(t, 0.4))
    caption(ctx, [("LINDA STILL WON.", RED)], 650, 100, pop(t, 1.7), rot=-0.03)
    larry(ctx, 300, 1560, 1.0, t, mouth="O" if t > 1.7 else "grin", eyes=1.4 if t > 1.7 else 1.0,
          arm_l=(-0.8, 0.5), arm_r=(0.8, 0.5), sweat=t > 1.7)
    larry(ctx, 780, 1560, 1.0, t + 1, mouth="grin", arm_l=(-1.1, -1.0), arm_r=(1.1, -1.0), **LINDA)
    if t > 2.8: caption(ctx, [("(this is real math. it's called a paradox.)", WHITE)], 1700, 42, pop(t, 2.8))

def s1(ctx, t):
    matchup(ctx, t, ("BULL MARKETS", GRN), "(the easy part)", ("9 / 10 wins", "90%"), ("72 / 90 wins", "80%"), True, (0.08, 0.2, 0.14))

def s2(ctx, t):
    matchup(ctx, t, ("BEAR MARKETS", RED), "(the hard part)", ("20 / 90 wins", "22%"), ("1 / 10 wins", "10%"), True, (0.22, 0.08, 0.1))

def s3(ctx, t):
    matchup(ctx, t, ("OVERALL", YEL), "(add it all up)", ("29 / 100 wins", "29%"), ("73 / 100 wins", "73%"), False)
    if t > 3.2:
        for i in range(3):
            caption(ctx, [("?", YEL)], 1020 - 40 * math.sin(t * 6 + i), 90, pop(t, 3.2 + i * 0.15), x=200 + i * 80, rot=0.2 * (i - 1))

def bars(ctx, x, y, bull, bear, k):
    for j, (n, col, lab) in enumerate([(bull, GRN, "bull"), (bear, RED, "bear")]):
        h = 5.0 * n * k
        ctx.set_source_rgb(*col); rrect(ctx, x - 130 + j * 140, y - h, 110, max(h, 2), 10); ctx.fill()
        font(ctx, 34); ctx.set_source_rgb(*WHITE)
        s = f"{n}"; w = ctx.text_extents(s)[4]; ctx.move_to(x - 75 + j * 140 - w / 2, y - h - 16); ctx.show_text(s)
        font(ctx, 30); w = ctx.text_extents(lab)[4]; ctx.move_to(x - 75 + j * 140 - w / 2, y + 42); ctx.show_text(lab)

def s4(ctx, t):
    bg(ctx)
    caption(ctx, [("THE CATCH:", YEL)], 380, 92, pop(t, 0.0))
    caption(ctx, [("WHEN", WHITE), (" they traded", WHITE)], 490, 66, pop(t, 0.4))
    k = ease_out((t - 1.0) / 1.0)
    caption(ctx, [("LARRY'S TRADES", WHITE)], 620, 48, pop(t, 0.9), x=280, outline=False)
    caption(ctx, [("LINDA'S TRADES", PURPLE)], 620, 48, pop(t, 0.9), x=800, outline=False)
    bars(ctx, 280, 1180, 10, 90, k); bars(ctx, 800, 1180, 90, 10, k)
    if t > 2.8: caption(ctx, [("Larry traded mostly in ", WHITE), ("hard", RED), (" markets.", WHITE)], 1360, 46, pop(t, 2.8), outline=False)
    if t > 3.8: caption(ctx, [("Linda traded mostly in ", WHITE), ("easy", GRN), (" ones.", WHITE)], 1430, 46, pop(t, 3.8), outline=False)
    if t > 5.0: caption(ctx, [("the totals compare the MIX, not the skill", YEL)], 1620, 44, pop(t, 5.0))

def s5(ctx, t):
    bg(ctx, (0.08, 0.2, 0.14))
    caption(ctx, [("THIS IS", WHITE)], 390, 80, pop(t, 0.0))
    caption(ctx, [("SIMPSON'S PARADOX", YEL)], 500, 96, pop(t, 0.3), rot=-0.03)
    shake(ctx, t, 0.3, 18)
    caption(ctx, [("a trend inside every group", WHITE)], 660, 50, pop(t, 1.3), outline=False)
    caption(ctx, [("can FLIP when you combine them.", WHITE)], 730, 50, pop(t, 1.6), outline=False)
    caption(ctx, [("shows up in trading stats,", GREY)], 860, 44, pop(t, 2.6), outline=False)
    caption(ctx, [("medical studies, hiring data...", GREY)], 920, 44, pop(t, 2.9), outline=False)
    larry(ctx, W / 2, 1560, 0.85, t, mouth="O", glasses=True, arm_l=(-0.8, 0.5), arm_r=(0.9, -0.6))
    if t > 3.8: caption(ctx, [("Larry: \"so I'm... good?\"", YEL)], 1700, 48, pop(t, 3.8))

def s6(ctx, t):
    bg(ctx, (0.2, 0.16, 0.06))
    caption(ctx, [("SPLIT THE DATA", YEL)], 430, 100, pop(t, 0.0), rot=-0.03)
    caption(ctx, [("BEFORE YOU TRUST", WHITE)], 550, 74, pop(t, 0.35))
    caption(ctx, [("THE TOTAL.", WHITE)], 640, 74, pop(t, 0.55))
    shake(ctx, t, 0.0, 18)
    caption(ctx, [("FOLLOW FOR MORE", WHITE)], 1690, 54, pop(t, 1.6))
    caption(ctx, [("LARRY MATH", YEL)], 1765, 64, pop(t, 1.8))
    wv = math.sin(t * 12) * 0.5
    larry(ctx, W / 2, 1560, 0.9, t, mouth="smile", arm_l=(-0.8, 0.5), arm_r=(0.9 + wv * 0.3, -1.1 + wv))

EV = [(0, 0, "pop"), (0, 0.4, "pop"), (0, 1.7, "bonk"), (0, 2.8, "pop"),
      (1, 0, "pop"), (1, 0.8, "thud"), (1, 1.3, "thud"), (1, 2.4, "ding"),
      (2, 0, "pop"), (2, 0.8, "thud"), (2, 1.3, "thud"), (2, 2.4, "ding"),
      (3, 0, "pop"), (3, 0.8, "thud"), (3, 1.3, "thud"), (3, 2.4, "slide"), (3, 3.2, "bonk"),
      (4, 0, "pop"), (4, 0.4, "pop"), (4, 1.0, "up"), (4, 2.8, "pop"), (4, 3.8, "pop"), (4, 5.0, "ding"),
      (5, 0, "pop"), (5, 0.3, "magic"), (5, 1.3, "pop"), (5, 1.6, "pop"), (5, 2.6, "pop"), (5, 3.8, "pop"),
      (6, 0, "bonk"), (6, 0.35, "pop"), (6, 0.55, "pop"), (6, 1.6, "pop"), (6, 1.8, "pop")]

if __name__ == "__main__":
    runner.run("Leveraged_Larry_ep6_Simpsons_Paradox", "LEVERAGED LARRY  ep. 6  ·  SIMPSON'S PARADOX", SCENES,
               [s0, s1, s2, s3, s4, s5, s6], EV)
