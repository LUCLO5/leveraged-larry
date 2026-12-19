"""Ep. 8: Prop firms, the tollbooth.
Data: FPFX Tech survey of ~300,000 prop accounts (Finance Magnates): ~14% passed the challenge, ~7% of all
traders got a payout, average payout ~4% of plan size.
https://www.financemagnates.com/forex/exclusive-only-7-of-300000-prop-trading-accounts-achieved-payouts/"""
import math
import cairocffi as cairo
from larry import (W, H, WHITE, YEL, GRN, RED, BLK, GREY, clamp, ease_out, pop, shake, font,
                   caption, rrect, larry, bg, sparkle, bill)
import runner

SCENES = [4.5, 6.0, 6.0, 7.0, 6.0, 6.0, 4.0]

def booth(ctx, x, y, s=1.0, gate=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_source_rgb(0.85, 0.85, 0.8); rrect(ctx, -110, -320, 220, 320, 14); ctx.fill()
    ctx.set_source_rgb(0.6, 0.85, 1); rrect(ctx, -80, -280, 160, 110, 8); ctx.fill()
    ctx.set_source_rgb(*RED); ctx.rectangle(-130, -360, 260, 50); ctx.fill()
    font(ctx, 34); ctx.set_source_rgb(*WHITE); w = ctx.text_extents("PROP FIRM")[4]; ctx.move_to(-w / 2, -323); ctx.show_text("PROP FIRM")
    # gate arm
    ctx.save(); ctx.translate(-110, -150); ctx.rotate(-gate * 1.3)
    for k in range(6):
        ctx.set_source_rgb(*(RED if k % 2 else WHITE)); ctx.rectangle(-60 * (k + 1), -10, 60, 20); ctx.fill()
    ctx.restore()
    ctx.restore()

def cash(ctx, hx, hy):
    ctx.save(); ctx.translate(hx - 10, hy - 20); ctx.rotate(-0.3)
    rrect(ctx, -40, -20, 80, 40, 6); ctx.set_source_rgb(0.3, 0.68, 0.38); ctx.fill(); ctx.restore()

def s0(ctx, t):
    bg(ctx); shake(ctx, t, 1.4, 26)
    caption(ctx, [("PROP FIRMS DON'T", WHITE)], 400, 84, pop(t, 0.0))
    caption(ctx, [("NEED YOU TO ", WHITE), ("WIN.", RED)], 520, 96, pop(t, 0.4), rot=-0.03)
    caption(ctx, [("here's how they get paid", WHITE)], 640, 52, pop(t, 1.4), outline=False)
    booth(ctx, 760, 1560, 1.1)
    larry(ctx, 330, 1560, 1.0, t, mouth="grin", arm_l=(-0.8, 0.5), arm_r=(1.3, -0.4), item=cash)

def s1(ctx, t):
    bg(ctx)
    caption(ctx, [("THE DEAL:", YEL)], 380, 90, pop(t, 0.0))
    steps = [("1. PAY A FEE", RED, "(often hundreds of dollars)"), ("2. PASS A CHALLENGE", WHITE, "(hit a target, follow the rules)"),
             ("3. TRADE THEIR MONEY", GRN, "(and split the profits)")]
    for i, (a, col, b) in enumerate(steps):
        k = pop(t, 0.7 + i * 0.9)
        caption(ctx, [(a, col)], 560 + i * 190, 70, k)
        caption(ctx, [(b, WHITE)], 630 + i * 190, 40, k, outline=False)
    larry(ctx, W / 2, 1560, 0.85, t, mouth="grin", arm_l=(-1.1, -1.0), arm_r=(1.1, -1.0))
    if t > 3.8: caption(ctx, [("Larry: \"free money!\"", YEL)], 1700, 50, pop(t, 3.8))

def gauge(ctx, x, y, label, frac, col, k):
    if k < 0.02: return
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k)
    rrect(ctx, -440, -50, 880, 100, 50); ctx.set_source_rgba(1, 1, 1, 0.1); ctx.fill()
    rrect(ctx, -440, -50, max(100, 880 * frac), 100, 50); ctx.set_source_rgb(*col); ctx.fill()
    ctx.restore()
    caption(ctx, [(label, WHITE)], y, 46, k, outline=True)

def s2(ctx, t):
    bg(ctx)
    caption(ctx, [("THE RULES", WHITE), (" (typical):", GREY)], 380, 80, pop(t, 0.0))
    gauge(ctx, W / 2, 600, "make ~+8-10%", ease_out((t - 0.6) / 1.2), GRN, pop(t, 0.5))
    gauge(ctx, W / 2, 760, "but never lose ~5% in a day", ease_out((t - 1.5) / 1.2) * 0.5, RED, pop(t, 1.4))
    gauge(ctx, W / 2, 920, "or ~10% total", ease_out((t - 2.4) / 1.2) * 0.9, RED, pop(t, 2.3))
    larry(ctx, W / 2, 1560, 0.85, t, mouth="O" if t > 3.4 else "smile", eyes=1.3 if t > 3.4 else 1, sweat=t > 3.4,
          arm_l=(-0.8, 0.5), arm_r=(0.8, 0.5))
    if t > 3.6: caption(ctx, [("one bad day = start over", YEL)], 1700, 50, pop(t, 3.6))

def s3(ctx, t):
    bg(ctx)
    caption(ctx, [("THE DATA: ", YEL), ("~300,000 ACCOUNTS", WHITE)], 380, 62, pop(t, 0.0))
    rows = [("bought a challenge", 1.0, GREY, "100%"), ("passed + got funded", 0.14, YEL, "~14%"), ("ever got a payout", 0.07, GRN, "~7%")]
    for i, (lab, frac, col, pct) in enumerate(rows):
        k = pop(t, 0.8 + i * 1.1)
        if k < 0.02: continue
        y = 620 + i * 260
        wbar = 900 * frac * ease_out((t - 0.8 - i * 1.1) / 0.7)
        ctx.set_source_rgb(*col); rrect(ctx, W / 2 - max(wbar, 30) / 2, y - 60, max(wbar, 30), 120, 20); ctx.fill()
        caption(ctx, [(pct, WHITE)], y, 70, k)
        caption(ctx, [(lab, WHITE)], y + 105, 44, k, outline=False)
    if t > 4.4: caption(ctx, [("avg payout: ~4% of the account", WHITE)], 1340, 46, pop(t, 4.4))
    if t > 5.2: caption(ctx, [("(FPFX data via Finance Magnates)", GREY)], 1730, 36, pop(t, 5.2), outline=False)
    larry(ctx, W / 2, 1640, 0.4, t, mouth="O", eyes=1.4, arm_l=(-1.1, -1.0), arm_r=(1.1, -1.0))

def s4(ctx, t):
    bg(ctx)
    caption(ctx, [("THE TOLLBOOTH:", YEL)], 380, 86, pop(t, 0.0))
    loop = 1.1
    n = int(max(0, t - 0.5) / loop) + 1 if t > 0.5 else 0
    caption(ctx, [("fees paid: ", WHITE), (f"${150 * n:,}", RED)], 500, 76, 1.0 if n else 0.001)
    ph = ((t - 0.5) % loop) / loop if t > 0.5 else 0
    booth(ctx, 780, 1560, 1.1, gate=0.0)
    lx = 260 + 260 * math.sin(ph * math.pi)
    larry(ctx, lx, 1560, 0.9, t, mouth="grin" if ph < 0.5 else "sad", arm_l=(-0.8, 0.5), arm_r=(1.3, -0.4), item=cash if ph < 0.5 else None)
    if t > 0.5 and 0.45 < ph < 0.7:
        caption(ctx, [("FAILED", RED)], 1000, 90, 1.0, x=780, rot=-0.1)
    if t > 3.6: caption(ctx, [("86% of fee payers never get funded", WHITE)], 1700, 44, pop(t, 3.6))

def s5(ctx, t):
    bg(ctx, (0.08, 0.2, 0.14))
    caption(ctx, [("TREAT IT LIKE A ", WHITE), ("COST", YEL)], 400, 86, pop(t, 0.0))
    caption(ctx, [("not a lottery ticket.", WHITE)], 510, 60, pop(t, 0.4), outline=False)
    caption(ctx, [("before you pay, do the math:", WHITE)], 680, 48, pop(t, 1.3), outline=False)
    caption(ctx, [("pass odds × payout odds × payout size", YEL)], 770, 46, pop(t, 1.8))
    caption(ctx, [("vs. the fee", RED)], 850, 56, pop(t, 2.4))
    shake(ctx, t, 2.4, 16)
    larry(ctx, W / 2, 1560, 0.85, t, mouth="O", glasses=True, arm_l=(-0.8, 0.5), arm_r=(0.9, -0.6))
    if t > 3.4: caption(ctx, [("Larry: \"one more try...\"", YEL)], 1700, 48, pop(t, 3.4))

def s6(ctx, t):
    bg(ctx, (0.2, 0.16, 0.06))
    caption(ctx, [("KNOW THE ODDS", YEL)], 440, 104, pop(t, 0.0), rot=-0.03)
    caption(ctx, [("BEFORE YOU PAY.", WHITE)], 560, 80, pop(t, 0.35))
    shake(ctx, t, 0.0, 18)
    caption(ctx, [("FOLLOW SO YOU DON'T", WHITE)], 1690, 54, pop(t, 1.4))
    caption(ctx, [("BECOME ", WHITE), ("LARRY", YEL)], 1765, 64, pop(t, 1.6))
    wv = math.sin(t * 12) * 0.5
    larry(ctx, W / 2, 1560, 0.9, t, mouth="smile", arm_l=(-0.8, 0.5), arm_r=(0.9 + wv * 0.3, -1.1 + wv))

EV = [(0, 0, "pop"), (0, 0.4, "bonk"), (0, 1.4, "pop"),
      (1, 0, "pop"), (1, 0.7, "pop"), (1, 1.6, "pop"), (1, 2.5, "coin"), (1, 3.8, "pop"),
      (2, 0, "pop"), (2, 0.5, "up"), (2, 1.4, "pop"), (2, 2.3, "pop"), (2, 3.6, "alarm"),
      (3, 0, "pop"), (3, 0.8, "thud"), (3, 1.9, "thud"), (3, 3.0, "thud"), (3, 4.4, "trombone"),
      (4, 0, "pop")] + [(4, 0.5 + i * 1.1, "coin") for i in range(5)] + [(4, 3.6, "pop"),
      (5, 0, "pop"), (5, 0.4, "pop"), (5, 1.3, "pop"), (5, 1.8, "pop"), (5, 2.4, "bonk"), (5, 3.4, "pop"),
      (6, 0, "bonk"), (6, 0.35, "pop"), (6, 1.4, "pop"), (6, 1.6, "pop")]

if __name__ == "__main__":
    runner.run("Leveraged_Larry_ep8_Prop_Firms", "LEVERAGED LARRY  ep. 8  ·  PROP FIRMS", SCENES,
               [s0, s1, s2, s3, s4, s5, s6], EV)
