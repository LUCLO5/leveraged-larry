import math
import cairocffi as cairo
from larry import (W, H, WHITE, YEL, GRN, RED, SKIN, BLK, GREY, clamp, ease_out, pop, shake, font,
                   caption, rrect, larry, bg, sparkle, bill)
import runner

SCENES = [4.5, 5.5, 6.0, 6.0, 6.5, 6.0, 4.0]
BALL_END = 12 + 5.5 * 2 * math.pi / 37 - 2 * math.pi * 5
DRED = (0.85, 0.15, 0.2); DBLK = (0.12, 0.12, 0.14); FELT = (0.1, 0.45, 0.25)

def wheel(ctx, x, y, R, ang, ball_ang=None):
    ctx.save(); ctx.translate(x, y)
    ctx.arc(0, 0, R + 26, 0, 2 * math.pi); ctx.set_source_rgb(0.45, 0.28, 0.12); ctx.fill()
    n = 37
    for i in range(n):
        a0 = ang + i * 2 * math.pi / n; a1 = a0 + 2 * math.pi / n
        ctx.move_to(0, 0); ctx.arc(0, 0, R, a0, a1); ctx.close_path()
        ctx.set_source_rgb(*((0.1, 0.6, 0.3) if i == 0 else (DRED if i % 2 else DBLK))); ctx.fill()
    ctx.arc(0, 0, R * 0.55, 0, 2 * math.pi); ctx.set_source_rgb(0.55, 0.36, 0.16); ctx.fill()
    ctx.set_source_rgb(0.85, 0.7, 0.3)
    for k in range(4):
        a = ang * 1.0 + k * math.pi / 2
        ctx.set_line_width(14); ctx.move_to(0, 0); ctx.line_to(math.cos(a) * R * 0.45, math.sin(a) * R * 0.45); ctx.stroke()
    ctx.arc(0, 0, 26, 0, 2 * math.pi); ctx.fill()
    if ball_ang is not None:
        ctx.set_source_rgb(*WHITE); ctx.arc(math.cos(ball_ang) * R * 0.8, math.sin(ball_ang) * R * 0.8, 16, 0, 2 * math.pi); ctx.fill()
    ctx.restore()

def history(ctx, y, cols, k=1.0):
    n = len(cols); gap = 100; x0 = W / 2 - (n - 1) * gap / 2
    for i, c in enumerate(cols):
        kk = clamp(k * n - i)
        if kk <= 0: continue
        ctx.arc(x0 + i * gap, y, 38 * kk, 0, 2 * math.pi); ctx.set_source_rgb(*c); ctx.fill_preserve()
        ctx.set_source_rgb(*WHITE); ctx.set_line_width(4); ctx.stroke()

def s0(ctx, t):
    bg(ctx); shake(ctx, t, 1.6, 26)
    caption(ctx, [("RED", RED), (" HIT 8 TIMES IN A ROW.", WHITE)], 400, 70, pop(t, 0.0))
    caption(ctx, [("LARRY BET EVERYTHING", WHITE)], 530, 76, pop(t, 1.6))
    caption(ctx, [("ON BLACK.", YEL)], 640, 96, pop(t, 1.9), rot=-0.03)
    wheel(ctx, 740, 1180, 230, t * 3, t * -5)
    larry(ctx, 280, 1560, 1.0, t, mouth="grin", arm_l=(-0.8, 0.5), arm_r=(1.1, -0.6))

def s1(ctx, t):
    bg(ctx, (0.06, 0.2, 0.12))
    caption(ctx, [("LARRY'S LOGIC:", WHITE)], 390, 80, pop(t, 0.0))
    history(ctx, 620, [DRED] * 8, ease_out((t - 0.4) / 1.4))
    caption(ctx, [("\"BLACK IS ", WHITE), ("DUE", YEL), (".\"", WHITE)], 830, 104, pop(t, 2.2), rot=-0.03)
    shake(ctx, t, 2.2, 20)
    # chips pushed
    for k in range(5):
        p = clamp((t - 3.0 - k * 0.12) / 0.5)
        cx = 300 + 300 * p; cy = 1300 - k * 26
        ctx.save(); ctx.translate(cx, cy); ctx.scale(1, 0.4); ctx.arc(0, 0, 70, 0, 2 * math.pi); ctx.restore()
        ctx.set_source_rgb(*YEL); ctx.fill()
    larry(ctx, 260, 1560, 0.95, t, mouth="grin", arm_l=(-0.8, 0.5), arm_r=(1.4, 0.3))
    if t > 3.6: caption(ctx, [("(all $500 of it)", WHITE)], 1700, 46, pop(t, 3.6))

def s2(ctx, t):
    bg(ctx)
    caption(ctx, [("SPIN...", WHITE)], 390, 90, pop(t, 0.0))
    stop = 3.0
    if t < stop:
        sp = (1 - t / stop) ** 2
        ang = 12 * (1 - (1 - t / stop) ** 3); ball = BALL_END * (1 - (1 - t / stop) ** 3)
    else:
        ang = 12; ball = BALL_END
    wheel(ctx, W / 2, 1000, 300, ang, ball)
    shake(ctx, t, stop, 34)
    if t > stop:
        caption(ctx, [("RED.", RED)], 560, 140, pop(t, stop, 0.22), rot=-0.06)
        caption(ctx, [("again.", WHITE)], 680, 60, pop(t, stop + 0.3))
    larry(ctx, W / 2, 1720, 0.5, t, mouth="O" if t > stop else "smile", eyes=1.5 if t > stop else 1.0,
          arm_l=(-1.1, -1.0), arm_r=(1.1, -1.0))
    if t > stop + 1.0: caption(ctx, [("the wheel has no memory.", YEL)], 1790, 50, pop(t, stop + 1.0))

def s3(ctx, t):
    bg(ctx)
    caption(ctx, [("EVERY SINGLE SPIN:", WHITE)], 390, 80, pop(t, 0.0))
    caption(ctx, [("black = ", WHITE), ("18 / 37", YEL)], 540, 80, pop(t, 0.6))
    caption(ctx, [("~ 48.6%", YEL)], 660, 110, pop(t, 1.0))
    history(ctx, 900, [DRED] * 8, 1.0)
    caption(ctx, [("after 8 reds?", WHITE)], 1060, 60, pop(t, 2.2))
    caption(ctx, [("STILL 48.6%.", GRN)], 1180, 96, pop(t, 3.0), rot=-0.03)
    shake(ctx, t, 3.0, 20)
    larry(ctx, W / 2, 1640, 0.55, t, mouth="sad", arm_l=(-0.6, 0.7), arm_r=(0.6, 0.7))
    if t > 4.0: caption(ctx, [("(European wheel: 18 red, 18 black, 1 green)", GREY)], 1760, 38, pop(t, 4.0), outline=False)

def s4(ctx, t):
    bg(ctx, (0.2, 0.16, 0.06))
    caption(ctx, [("1913, MONTE CARLO:", YEL)], 390, 80, pop(t, 0.0))
    caption(ctx, [("BLACK HIT ", WHITE), ("26", RED), (" TIMES", WHITE)], 510, 96, pop(t, 0.4))
    caption(ctx, [("IN A ROW.", WHITE)], 620, 96, pop(t, 0.7))
    rrect(ctx, 90, 735, 900, 330, 30); ctx.set_source_rgb(*FELT); ctx.fill()
    n = int(clamp((t - 1.0) / 2.0) * 26)
    for i in range(n):
        r, c = divmod(i, 9)
        ctx.arc(160 + c * 95, 800 + r * 95, 36, 0, 2 * math.pi); ctx.set_source_rgb(*DBLK); ctx.fill_preserve()
        ctx.set_source_rgb(*WHITE); ctx.set_line_width(4); ctx.stroke()
    if t > 3.4:
        caption(ctx, [("gamblers kept betting red", WHITE)], 1160, 54, pop(t, 3.4))
        caption(ctx, [("and lost MILLIONS.", RED)], 1250, 70, pop(t, 3.9))
    larry(ctx, W / 2, 1640, 0.5, t, mouth="O", eyes=1.4, arm_l=(-1.1, -1.0), arm_r=(1.1, -1.0))
    if t > 4.6: caption(ctx, [("(it's literally called the Monte Carlo fallacy)", WHITE)], 1760, 38, pop(t, 4.6))

def s5(ctx, t):
    bg(ctx)
    caption(ctx, [("THE GAMBLER'S FALLACY:", YEL)], 390, 76, pop(t, 0.0))
    caption(ctx, [("believing past random results", WHITE)], 500, 50, pop(t, 0.4), outline=False)
    caption(ctx, [("change the next one.", WHITE)], 570, 50, pop(t, 0.6), outline=False)
    caption(ctx, [("TRADERS DO IT TOO:", WHITE)], 740, 70, pop(t, 1.8))
    k = pop(t, 2.4)
    ctx.save(); ctx.translate(540, 950); ctx.scale(k, k)
    rrect(ctx, -420, -100, 840, 200, 40); ctx.set_source_rgb(*WHITE); ctx.fill()
    ctx.move_to(-200, 95); ctx.line_to(-260, 170); ctx.line_to(-120, 100); ctx.fill(); ctx.restore()
    caption(ctx, [("\"it fell 5 days straight,", BLK)], 920, 46, k, outline=False)
    caption(ctx, [("it HAS to bounce\"", BLK)], 985, 46, k, outline=False)
    if t > 3.8: caption(ctx, [("...it doesn't have to.", RED)], 1110, 70, pop(t, 3.8), rot=-0.03)
    larry(ctx, 360, 1560, 0.62, t, mouth="grin", arm_l=(-0.8, 0.5), arm_r=(1.0, -0.8))

def s6(ctx, t):
    bg(ctx, (0.2, 0.16, 0.06))
    caption(ctx, [("NOTHING IS ", WHITE), ("DUE.", YEL)], 450, 110, pop(t, 0.0), rot=-0.03)
    shake(ctx, t, 0.0, 18)
    caption(ctx, [("FOLLOW SO YOU DON'T", WHITE)], 1690, 54, pop(t, 1.4))
    caption(ctx, [("BECOME ", WHITE), ("LARRY", YEL)], 1765, 64, pop(t, 1.6))
    wv = math.sin(t * 12) * 0.5
    larry(ctx, W / 2, 1560, 0.9, t, mouth="smile", arm_l=(-0.8, 0.5), arm_r=(0.9 + wv * 0.3, -1.1 + wv))

EV = [(0, 0, "pop"), (0, 1.6, "pop"), (0, 1.9, "bonk"),
      (1, 0, "pop")] + [(1, 0.4 + i * 0.175, "pop") for i in range(8)] + [(1, 2.2, "bonk"), (1, 3.0, "coin"), (1, 3.6, "pop"),
      (2, 0, "pop"), (2, 0.2, "slide"), (2, 3.0, "crash"), (2, 3.3, "pop"), (2, 4.0, "trombone"),
      (3, 0, "pop"), (3, 0.6, "pop"), (3, 1.0, "ding"), (3, 2.2, "pop"), (3, 3.0, "bonk"),
      (4, 0, "pop"), (4, 0.4, "pop"), (4, 0.7, "pop"), (4, 1.0, "up"), (4, 3.4, "pop"), (4, 3.9, "crash"), (4, 4.6, "pop"),
      (5, 0, "pop"), (5, 0.4, "pop"), (5, 1.8, "pop"), (5, 2.4, "pop"), (5, 3.8, "bonk"),
      (6, 0, "bonk"), (6, 1.4, "pop"), (6, 1.6, "pop")]

if __name__ == "__main__":
    runner.run("Leveraged_Larry_ep7_Gamblers_Fallacy", "LEVERAGED LARRY  ep. 7  ·  GAMBLER'S FALLACY", SCENES,
               [s0, s1, s2, s3, s4, s5, s6], EV, [((2, 2.9), (2, 6.0))])
