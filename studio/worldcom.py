import math, random
import cairocffi as cairo
from larry import (W, H, WHITE, YEL, GRN, RED, SKIN, BLK, GREY, clamp, ease_out, ease_in, pop, shake, font,
                   caption, rrect, larry, bg, sparkle, bill)
from enron import box, AUD_SUIT, AUD_HAIR
import runner

SCENES = [4.0, 6.5, 6.0, 5.0, 6.0, 5.5, 5.0]
AUD = dict(glasses=True, suit=AUD_SUIT, hair=AUD_HAIR, tie=(0.3, 0.5, 0.9), eyes=0.85)

def wand(ctx, hx, hy):
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(-0.6)
    ctx.set_source_rgb(*BLK); rrect(ctx, -7, -150, 14, 150, 5); ctx.fill()
    ctx.set_source_rgb(*WHITE); rrect(ctx, -7, -150, 14, 30, 5); ctx.fill()
    ctx.restore()

def glass(ctx, hx, hy):
    ctx.save(); ctx.translate(hx, hy)
    ctx.set_source_rgb(0.4, 0.25, 0.12); ctx.set_line_width(16); ctx.move_to(0, 0); ctx.line_to(40, -60); ctx.stroke()
    ctx.set_source_rgba(0.7, 0.9, 1, 0.35); ctx.arc(70, -110, 60, 0, 2 * math.pi); ctx.fill_preserve()
    ctx.set_source_rgb(*BLK); ctx.set_line_width(10); ctx.stroke(); ctx.restore()

def hat(ctx, x, y, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.set_source_rgb(0.08, 0.08, 0.1)
    rrect(ctx, -110, -8, 220, 24, 10); ctx.fill(); ctx.rectangle(-70, -150, 140, 150); ctx.fill()
    ctx.set_source_rgb(*RED); ctx.rectangle(-70, -40, 140, 26); ctx.fill(); ctx.restore()

def bucket(ctx, x, y, title, sub, col, fill_amt):
    ctx.save(); ctx.translate(x, y)
    ctx.move_to(-150, -200); ctx.line_to(150, -200); ctx.line_to(120, 120); ctx.line_to(-120, 120); ctx.close_path()
    ctx.set_source_rgba(1, 1, 1, 0.08); ctx.fill_preserve(); ctx.set_source_rgb(*col); ctx.set_line_width(8); ctx.stroke()
    if fill_amt > 0:
        h = 300 * fill_amt
        ctx.save(); ctx.rectangle(-160, 120 - h, 320, h); ctx.clip()
        ctx.move_to(-150, -200); ctx.line_to(150, -200); ctx.line_to(120, 120); ctx.line_to(-120, 120); ctx.close_path()
        ctx.set_source_rgba(*col, 0.5); ctx.fill(); ctx.restore()
    ctx.restore()
    caption(ctx, [(title, col)], y - 260, 62, 1.0, x=x)
    for j, ln in enumerate(sub):
        caption(ctx, [(ln, WHITE)], y + 180 + j * 50, 38, 1.0, x=x, outline=False)

def s0(ctx, t):  # hook
    bg(ctx); shake(ctx, t, 0.0, 26)
    caption(ctx, [("HOW TO MAKE", WHITE)], 390, 84, pop(t, 0.0))
    caption(ctx, [("$3.8 BILLION", RED)], 510, 120, pop(t, 0.3), rot=-0.03)
    caption(ctx, [("OF EXPENSES ", WHITE), ("DISAPPEAR", YEL)], 640, 78, pop(t, 0.6))
    poof = 1.6
    if t < poof:
        r = random.Random(2)
        for k in range(6): bill(ctx, 720 + r.uniform(-120, 120), 1200 + r.uniform(-140, 140), r.uniform(-1, 1), 1.0)
    else:
        u = t - poof
        for k in range(10):
            a = k * 0.63; d = 300 * ease_out(u / 0.6)
            sparkle(ctx, 720 + math.cos(a) * d, 1200 + math.sin(a) * d, 40 * (1 - clamp(u / 1.0)) + 2)
        if u > 0.3: caption(ctx, [("*poof*", YEL)], 1200, 80, pop(t, poof + 0.3), x=720, rot=0.1)
    hat(ctx, 300, 1560 - 430 * 1.05 - 80, 0.9)
    larry(ctx, 300, 1560, 1.05, t, mouth="grin", arm_l=(-0.8, 0.5), arm_r=(1.2, -0.5 if t < poof else -0.9), item=wand)
    if t > 2.6: caption(ctx, [("(WorldCom, 2002. Also true.)", WHITE)], 1700, 46, pop(t, 2.6))

def s1(ctx, t):  # expense vs asset
    bg(ctx)
    caption(ctx, [("QUICK ACCOUNTING LESSON", YEL)], 380, 66, pop(t, 0.0))
    bucket(ctx, 290, 1050, "EXPENSE", ["used up NOW", "so profit drops", "this year"], RED, ease_out((t - 1.6) / 1.0) * 0.8 if t > 1.6 else 0)
    if t > 0.4: pass
    if t > 2.6:
        bucket(ctx, 790, 1050, "ASSET", ["lasts for years", "so cost is spread", "out slowly"], GRN, ease_out((t - 3.2) / 1.0) * 0.15 if t > 3.2 else 0)
    if t > 4.4:
        caption(ctx, [("ASSETS MAKE PROFIT LOOK ", WHITE), ("BIGGER", GRN)], 560, 52, pop(t, 4.4))

def label_box(ctx, x, y, s, t, t_swap, from_txt, to_txt):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.rectangle(-170, -120, 340, 240); ctx.set_source_rgb(0.72, 0.52, 0.3); ctx.fill_preserve()
    ctx.set_source_rgb(0.35, 0.22, 0.1); ctx.set_line_width(6); ctx.stroke()
    ctx.move_to(-170, -60); ctx.line_to(170, -60); ctx.stroke()
    font(ctx, 26); ctx.set_source_rgb(0.2, 0.12, 0.05)
    w = ctx.text_extents("PHONE LINE RENT")[4]; ctx.move_to(-w / 2, -80); ctx.show_text("PHONE LINE RENT")
    ctx.restore()
    swapped = t >= t_swap
    caption(ctx, [(from_txt, RED)], y + 40 * s, 64 * s, 1.0, x=x, outline=False)
    if swapped:
        k = pop(t, t_swap, 0.25)
        ctx.save(); ctx.translate(x, y + 30 * s); ctx.rotate(-0.08); ctx.scale(k, k)
        rrect(ctx, -170, -60, 340, 110, 10); ctx.set_source_rgb(1, 0.95, 0.55); ctx.fill()
        ctx.restore()
        caption(ctx, [(to_txt, GRN)], y + 30 * s, 72 * s, k, x=x, rot=-0.08, outline=False)

def s2(ctx, t):  # relabel
    bg(ctx)
    caption(ctx, [("WORLDCOM PAID BILLIONS", WHITE)], 380, 72, pop(t, 0.0))
    caption(ctx, [("TO RENT PHONE LINES.", WHITE)], 470, 72, pop(t, 0.3))
    caption(ctx, [("THAT'S AN ", WHITE), ("EXPENSE.", RED)], 590, 90, pop(t, 1.0))
    swap = 3.2
    shake(ctx, t, swap, 22)
    label_box(ctx, 720, 1180, 1.0, t, swap, "EXPENSE", "ASSET :)")
    reach = clamp((t - 2.4) / 0.6)
    larry(ctx, 300, 1560, 1.0, t, mouth="grin" if t > swap else "smile", arm_l=(-0.8, 0.5),
          arm_r=(0.6 + 1.2 * reach, 0.2 - 0.9 * reach) if t < swap + 0.4 else (0.9, -0.9))
    if t > 4.0: caption(ctx, [("Larry: \"it's an investment\"", YEL)], 1700, 48, pop(t, 4.0))

def s3(ctx, t):  # profit flips
    bg(ctx, (0.08, 0.2, 0.14))
    caption(ctx, [("THE PROFIT REPORT:", WHITE)], 390, 76, pop(t, 0.0))
    flip = 1.6
    v = -1.0 + 2.0 * ease_out((t - flip) / 0.8) if t > flip else -1.0
    shake(ctx, t, flip, 20)
    base = 1000; bx = 540
    h = 330 * abs(v)
    ctx.set_source_rgb(*(GRN if v >= 0 else RED))
    if v >= 0: rrect(ctx, bx - 120, base - h, 240, max(h, 2), 12)
    else: rrect(ctx, bx - 120, base, 240, max(h, 2), 12)
    ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.5); ctx.rectangle(200, base - 3, 680, 6); ctx.fill()
    caption(ctx, [("LOSS", RED) if v < 0 else ("\"PROFIT\"", GRN)], 560 if v >= 0 else 600, 90, 1.0)
    if t > flip:
        for i in range(4): sparkle(ctx, 380 + i * 110, base - h - 50 + 12 * math.sin(t * 9 + i), 24)
    larry(ctx, 540, 1560, 0.85, t, mouth="grin" if t > flip else "sad", arm_l=(-1.1, -1.0) if t > flip else (-0.6, 0.6),
          arm_r=(1.1, -1.0) if t > flip else (0.6, 0.6))
    if t > 2.8: caption(ctx, [("Wall Street: \"wow, so profitable\"", WHITE)], 1700, 46, pop(t, 2.8))

def s4(ctx, t):  # internal audit
    bg(ctx)
    caption(ctx, [("THEN THE ", WHITE), ("INTERNAL AUDITORS", YEL)], 380, 64, pop(t, 0.0))
    caption(ctx, [("CHECKED THE RECEIPTS.", WHITE)], 470, 70, pop(t, 0.3))
    reveal = 3.0
    label_box(ctx, 720, 1180, 1.0, t if t < reveal else 0, 0.0 if t < reveal else 99, "EXPENSE", "ASSET :)")
    if t >= reveal:
        u = t - reveal
        ctx.save(); ctx.translate(720 + 300 * u, 1210 + 900 * u * u); ctx.rotate(-0.08 + u * 4)
        rrect(ctx, -170, -60, 340, 110, 10); ctx.set_source_rgb(1, 0.95, 0.55); ctx.fill(); ctx.restore()
        if t < reveal + 1.5 and int(t * 6) % 2 == 0:
            ctx.set_source_rgba(1, 0.2, 0.2, 0.18); ctx.paint()
        caption(ctx, [("NOPE.", RED)], 860, 130, pop(t, reveal + 0.15), rot=-0.12)
    shake(ctx, t, reveal, 30)
    larry(ctx, 300, 1560, 1.0, t, mouth="O" if t > reveal else "smile", arm_l=(-0.8, 0.5), arm_r=(1.3, -0.4), item=glass, **AUD)
    if t > 4.0: caption(ctx, [("an expense is an expense.", WHITE)], 1700, 48, pop(t, 4.0))

def s5(ctx, t):  # collapse
    bg(ctx); crash = 1.4
    shake(ctx, t, crash, 46, 0.7)
    caption(ctx, [("THE FINAL TOTAL:", WHITE)], 390, 76, pop(t, 0.0))
    caption(ctx, [("~$11 BILLION", RED)], 520, 120, pop(t, 0.5), rot=-0.03)
    caption(ctx, [("OF FAKE NUMBERS", WHITE)], 640, 70, pop(t, 0.8))
    if t > crash:
        caption(ctx, [("BANKRUPT", RED)], 950, 150, pop(t, crash, 0.22), rot=-0.15)
        r = random.Random(4); u = t - crash
        for k in range(8):
            vx = r.uniform(-700, 700); vy = r.uniform(-1500, -900)
            box(ctx, 540 + vx * u, 1350 + vy * u + 1700 * u * u, 0.7, label="ASSET?", rot=u * r.uniform(-6, 6))
    u = max(0, t - crash)
    larry(ctx, 540 + 200 * u, 1560 + 900 * u * u - 400 * u, 0.9, t, mouth="O" if t > crash else "smile", eyes=1.4 if t > crash else 1,
          arm_l=(-1.1, -1.0), arm_r=(1.1, -1.0), rot=u * 6)
    if t > 2.6: caption(ctx, [("bigger than Enron (at the time)", WHITE)], 1700, 46, pop(t, 2.6))

def s6(ctx, t):  # lesson
    bg(ctx, (0.2, 0.16, 0.06))
    caption(ctx, [("THE RULE:", YEL)], 400, 90, pop(t, 0.0))
    caption(ctx, [("USED UP NOW", WHITE), (" = ", WHITE), ("EXPENSE.", RED)], 530, 74, pop(t, 0.35))
    caption(ctx, [("A LABEL DOESN'T", WHITE)], 650, 70, pop(t, 1.0))
    caption(ctx, [("CHANGE REALITY.", YEL)], 740, 80, pop(t, 1.25), rot=-0.03)
    shake(ctx, t, 1.25, 18)
    caption(ctx, [("FOLLOW SO YOU DON'T", WHITE)], 1690, 54, pop(t, 2.4))
    caption(ctx, [("BECOME ", WHITE), ("LARRY", YEL)], 1765, 64, pop(t, 2.6))
    wv = math.sin(t * 12) * 0.5
    larry(ctx, W / 2, 1560, 0.85, t, mouth="smile", arm_l=(-0.8, 0.5), arm_r=(0.9 + wv * 0.3, -1.1 + wv))

EV = [(0, 0, "pop"), (0, 0.3, "pop"), (0, 0.6, "pop"), (0, 1.6, "magic"), (0, 2.6, "pop"),
      (1, 0, "pop"), (1, 1.6, "thud"), (1, 2.6, "pop"), (1, 3.2, "thud"), (1, 4.4, "ding"),
      (2, 0, "pop"), (2, 0.3, "pop"), (2, 1.0, "bonk"), (2, 3.2, "magic"), (2, 4.0, "pop"),
      (3, 0, "pop"), (3, 1.6, "up"), (3, 2.4, "ding"), (3, 2.8, "pop"),
      (4, 0, "pop"), (4, 0.3, "pop"), (4, 3.0, "alarm"), (4, 3.15, "bonk"), (4, 4.0, "pop"),
      (5, 0, "pop"), (5, 0.5, "pop"), (5, 0.8, "pop"), (5, 1.4, "crash"), (5, 1.5, "slide"), (5, 2.6, "trombone"),
      (6, 0, "pop"), (6, 0.35, "pop"), (6, 1.0, "pop"), (6, 1.25, "bonk"), (6, 2.4, "pop"), (6, 2.6, "pop")]

if __name__ == "__main__":
    runner.run("Leveraged_Larry_ep3_WorldCom", "LEVERAGED LARRY  ep. 3  ·  WORLDCOM", SCENES,
               [s0, s1, s2, s3, s4, s5, s6], EV, [((5, 1.3), (6, 0.0))])
