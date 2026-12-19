import math, random
import cairocffi as cairo
from larry import (W, H, WHITE, YEL, GRN, RED, SKIN, BLK, GREY, clamp, ease_out, ease_in, pop, shake, font,
                   caption, rrect, larry, bg, sparkle)
import runner

SCENES = [4.0, 5.0, 8.0, 5.5, 6.5, 5.5, 4.5]
ORG = (1, 0.6, 0.2); BLU = (0.4, 0.7, 1)
r = random.Random(49); FLIPS = [r.random() < 0.6 for _ in range(100)]
STRATS = [(1.0, "BET 100%", RED), (0.5, "BET 50%", ORG), (0.2, "BET 20%", GRN), (0.05, "BET 5%", BLU)]
PATHS = {}
for f, _, _ in STRATS:
    w = 100.0; p = [w]
    for x in FLIPS: w = w * (1 + f) if x else w * (1 - f); p.append(w)
    PATHS[f] = p

def coin(ctx, x, y, rad, t, spin=True):
    sx = abs(math.cos(t * 14)) if spin else 1.0
    ctx.save(); ctx.translate(x, y); ctx.scale(max(sx, 0.08), 1)
    ctx.arc(0, 0, rad, 0, 2 * math.pi); ctx.set_source_rgb(0.95, 0.72, 0.15); ctx.fill_preserve()
    ctx.set_source_rgb(0.6, 0.4, 0.05); ctx.set_line_width(8); ctx.stroke()
    ctx.arc(0, 0, rad * 0.75, 0, 2 * math.pi); ctx.set_line_width(4); ctx.stroke()
    font(ctx, rad * 0.7); ctx.set_source_rgb(0.6, 0.4, 0.05)
    w = ctx.text_extents("60")[4]; ctx.move_to(-w / 2, rad * 0.25); ctx.show_text("60")
    ctx.restore()

def s0(ctx, t):
    bg(ctx); shake(ctx, t, 1.6, 34)
    caption(ctx, [("LARRY FOUND A COIN", WHITE)], 390, 80, pop(t, 0.0))
    caption(ctx, [("THAT WINS ", WHITE), ("60%", GRN), (" OF THE TIME", WHITE)], 500, 66, pop(t, 0.3))
    caption(ctx, [("HE STILL WENT ", WHITE), ("BROKE.", RED)], 640, 86, pop(t, 1.6), rot=-0.03)
    up = math.sin(clamp(t / 1.5) * math.pi) * 300
    coin(ctx, 720, 1250 - up, 90, t, spin=t < 1.5)
    larry(ctx, 330, 1560, 1.05, t, mouth="grin" if t < 1.6 else "O", eyes=1.0 if t < 1.6 else 1.4,
          arm_l=(-0.8, 0.5), arm_r=(1.1, -0.6), sweat=t > 1.6)

def s1(ctx, t):
    bg(ctx)
    caption(ctx, [("THE GAME:", YEL)], 380, 80, pop(t, 0.0))
    caption(ctx, [("WIN: ", GRN), ("you gain what you bet", WHITE)], 500, 54, pop(t, 0.5))
    caption(ctx, [("LOSE: ", RED), ("you lose what you bet", WHITE)], 580, 54, pop(t, 0.9))
    caption(ctx, [("60% WIN RATE = FREE MONEY?", WHITE)], 720, 58, pop(t, 1.6))
    coin(ctx, 760, 1200, 110, t)
    larry(ctx, 330, 1560, 1.05, t, mouth="grin", arm_l=(-1.1, -1.0), arm_r=(1.1, -1.0))
    if t > 2.8:
        k = pop(t, 2.8)
        ctx.save(); ctx.translate(560, 1000); ctx.scale(k, k)
        rrect(ctx, -150, -60, 300, 120, 30); ctx.set_source_rgb(*WHITE); ctx.fill()
        ctx.move_to(-100, 50); ctx.line_to(-160, 110); ctx.line_to(-40, 56); ctx.fill(); ctx.restore()
        caption(ctx, [("ALL IN!!", RED)], 1000, 64, k, x=560, outline=False)

def ylog(v, y0, y1):
    lo, hi = math.log10(1), math.log10(3000)
    v = max(v, 1.0)
    return y0 - (y0 - y1) * (math.log10(v) - lo) / (hi - lo)

def s2(ctx, t):
    bg(ctx)
    caption(ctx, [("4 LARRYS. SAME 100 FLIPS.", WHITE)], 380, 66, pop(t, 0.0))
    caption(ctx, [("START: $100 EACH", YEL)], 470, 54, pop(t, 0.3))
    x0, x1, yb, yt = 130, 960, 1420, 640
    rrect(ctx, 80, 590, 930, 880, 24); ctx.set_source_rgba(1, 1, 1, 0.05); ctx.fill()
    font(ctx, 28); ctx.set_source_rgba(1, 1, 1, 0.5)
    for v in (1, 10, 100, 1000):
        y = ylog(v, yb, yt); ctx.rectangle(x0, y, x1 - x0, 2); ctx.fill()
        ctx.move_to(x0 - 10, y - 8); ctx.show_text(f"${v:,}")
    prog = clamp((t - 0.8) / 6.0); n = int(100 * prog)
    ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for f, lab, col in STRATS:
        p = PATHS[f]
        pts = []
        for i in range(n + 1):
            pts.append((x0 + (x1 - x0) * i / 100, ylog(p[i], yb, yt) if p[i] >= 1 else yb + 60))
            if p[i] < 1: break
        if len(pts) > 1:
            ctx.move_to(*pts[0]); [ctx.line_to(*q) for q in pts[1:]]; ctx.set_source_rgb(*col); ctx.stroke()
            ctx.arc(*pts[-1], 11, 0, 2 * math.pi); ctx.fill()
            if p[min(n, len(pts) - 1)] < 1:
                caption(ctx, [("BROKE", RED)], pts[-1][1] - 50, 40, 1.0, x=pts[-1][0] + 60)
    # legend
    for k, (f, lab, col) in enumerate(STRATS):
        x = 150 + (k % 2) * 420; y = 1540 + (k // 2) * 70
        ctx.set_source_rgb(*col); rrect(ctx, x, y - 26, 40, 30, 6); ctx.fill()
        font(ctx, 40); ctx.move_to(x + 56, y); ctx.show_text(lab)
    caption(ctx, [("flip ", GREY), (f"{n}", WHITE), (" / 100", GREY)], 1720, 44, 1.0, outline=False)

def s3(ctx, t):
    bg(ctx)
    caption(ctx, [("AFTER 100 FLIPS:", WHITE)], 390, 80, pop(t, 0.0))
    for k, (f, lab, col) in enumerate(STRATS):
        y = 620 + k * 230; v = PATHS[f][-1]
        kk = pop(t, 0.5 + k * 0.6)
        if kk <= 0: continue
        caption(ctx, [(lab, col)], y, 56, kk, x=260)
        val = "$0" if v < 1 else f"${v:,.0f}"
        caption(ctx, [(val, col)], y, 84, kk, x=760)
    if t > 3.2:
        ctx.save(); ctx.set_source_rgb(*YEL); ctx.set_line_width(10)
        rrect(ctx, 70, 620 + 2 * 230 - 95, 940, 190, 30); ctx.stroke(); ctx.restore()
        caption(ctx, [("WINNER", YEL)], 620 + 2 * 230 - 120, 44, pop(t, 3.2), x=880, rot=0.08)
    if t > 3.8: caption(ctx, [("50% Larry won 60 of 100 flips", WHITE)], 1640, 46, pop(t, 3.8))
    if t > 4.3: caption(ctx, [("...and still lost 97%.", RED)], 1720, 54, pop(t, 4.3))

def s4(ctx, t):
    bg(ctx, (0.08, 0.2, 0.14))
    caption(ctx, [("THE ", WHITE), ("KELLY CRITERION", YEL)], 390, 80, pop(t, 0.0))
    caption(ctx, [("how much should you bet?", WHITE)], 490, 52, pop(t, 0.4), outline=False)
    # formula card
    k = pop(t, 1.0)
    ctx.save(); ctx.translate(540, 820); ctx.scale(k, k)
    rrect(ctx, -440, -170, 880, 340, 30); ctx.set_source_rgb(0.97, 0.96, 0.92); ctx.fill(); ctx.restore()
    caption(ctx, [("bet = ", BLK), ("win%", (0.1, 0.55, 0.25)), (" - ", BLK), ("lose%", (0.8, 0.15, 0.2))], 760, 70, k, outline=False)
    caption(ctx, [("(for even-money bets)", GREY)], 860, 38, k, outline=False)
    if t > 2.4:
        caption(ctx, [("60%", GRN), (" - ", WHITE), ("40%", RED), (" = ", WHITE), ("20%", YEL)], 1130, 110, pop(t, 2.4))
    if t > 3.6:
        caption(ctx, [("bet 20% of your money each flip", WHITE)], 1260, 46, pop(t, 3.6), outline=False)
    larry(ctx, 540, 1640, 0.55, t, mouth="O", glasses=True, arm_l=(-0.8, 0.5), arm_r=(0.9, -0.6))
    if t > 4.6: caption(ctx, [("(Larry is taking notes)", WHITE)], 1760, 40, pop(t, 4.6), outline=False)

def s5(ctx, t):
    bg(ctx)
    caption(ctx, [("BET TOO BIG AND", WHITE)], 400, 82, pop(t, 0.0))
    caption(ctx, [("YOU LOSE", RED)], 510, 110, pop(t, 0.3), rot=-0.03)
    caption(ctx, [("EVEN WITH AN EDGE.", YEL)], 630, 80, pop(t, 0.6))
    shake(ctx, t, 0.3, 22)
    caption(ctx, [("having an edge is step 1.", WHITE)], 800, 48, pop(t, 1.6), outline=False)
    caption(ctx, [("bet sizing is step 2.", WHITE)], 870, 48, pop(t, 2.0), outline=False)
    caption(ctx, [("many pros bet ", WHITE), ("half-Kelly", GRN), (" or less.", WHITE)], 980, 48, pop(t, 2.8), outline=False)
    larry(ctx, W / 2, 1560, 0.9, t, mouth="sad", arm_l=(-0.6, 0.7), arm_r=(0.6, 0.7))
    if t > 3.4: caption(ctx, [("Larry: \"so... not all in?\"", YEL)], 1700, 48, pop(t, 3.4))

def s6(ctx, t):
    bg(ctx, (0.2, 0.16, 0.06))
    caption(ctx, [("SIZE YOUR BETS.", YEL)], 450, 100, pop(t, 0.0), rot=-0.03)
    caption(ctx, [("OR BECOME LARRY.", WHITE)], 580, 80, pop(t, 0.4))
    shake(ctx, t, 0.0, 18)
    caption(ctx, [("FOLLOW FOR MORE", WHITE)], 1690, 54, pop(t, 1.6))
    caption(ctx, [("LARRY MATH", YEL)], 1765, 64, pop(t, 1.8))
    wv = math.sin(t * 12) * 0.5
    larry(ctx, W / 2, 1560, 0.9, t, mouth="smile", arm_l=(-0.8, 0.5), arm_r=(0.9 + wv * 0.3, -1.1 + wv))

EV = [(0, 0, "pop"), (0, 0.3, "pop"), (0, 1.6, "bonk"),
      (1, 0, "pop"), (1, 0.5, "pop"), (1, 0.9, "pop"), (1, 1.6, "pop"), (1, 2.8, "up"),
      (2, 0, "pop"), (2, 0.3, "pop"), (2, 0.8 + 6.0 * 0.04, "crash"),
      (3, 0, "pop"), (3, 0.5, "thud"), (3, 1.1, "thud"), (3, 1.7, "coin"), (3, 2.3, "thud"), (3, 3.2, "ding"), (3, 4.3, "trombone"),
      (4, 0, "pop"), (4, 1.0, "pop"), (4, 2.4, "ding"), (4, 3.6, "pop"),
      (5, 0, "pop"), (5, 0.3, "bonk"), (5, 0.6, "pop"), (5, 1.6, "pop"), (5, 2.0, "pop"), (5, 2.8, "coin"), (5, 3.4, "pop"),
      (6, 0, "bonk"), (6, 0.4, "pop"), (6, 1.6, "pop"), (6, 1.8, "pop")]

if __name__ == "__main__":
    runner.run("Leveraged_Larry_ep4_Kelly", "LEVERAGED LARRY  ep. 4  ·  KELLY CRITERION", SCENES,
               [s0, s1, s2, s3, s4, s5, s6], EV)
