import cairocffi as cairo, math, random, subprocess, sys, os
import numpy as np

W, H, FPS = 1080, 1920, 30
BG = (0.06, 0.075, 0.11)
WHITE = (1, 1, 1); YEL = (1, 0.82, 0.25); GRN = (0.23, 0.88, 0.48)
RED = (1, 0.3, 0.37); SKIN = (0.96, 0.85, 0.71); BLK = (0, 0, 0)
GREY = (0.55, 0.6, 0.7)
TAG = "LEVERAGED LARRY  ep. 1"

SCENES = [3.5, 4.5, 5.0, 6.5, 4.5, 3.5]
STARTS = [sum(SCENES[:i]) for i in range(len(SCENES))]

def clamp(x, a=0, b=1): return max(a, min(b, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_in(x): x = clamp(x); return x ** 3
def back(x):
    x = clamp(x); c1 = 1.9; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def pop(t, t0, d=0.28): return max(1e-3, back((t - t0) / d)) if t >= t0 else 1e-3

def shake(ctx, t, t0, amp=28, dur=0.45):
    if t0 <= t < t0 + dur:
        k = 1 - (t - t0) / dur
        r = random.Random(int(t * 1000))
        ctx.translate(r.uniform(-1, 1) * amp * k, r.uniform(-1, 1) * amp * k)

def font(ctx, size, bold=True):
    ctx.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)

def caption(ctx, segs, y, size, s=1.0, rot=0.0, x=W / 2, outline=True):
    """segs: list of (text, color). Centered, outlined, scale s about center."""
    if s <= 0.01: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    font(ctx, size)
    widths = [ctx.text_extents(tx)[4] for tx, _ in segs]
    total = sum(widths); xs = -total / 2
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    if outline:
        cx = xs
        for (tx, _), w in zip(segs, widths):
            ctx.move_to(cx, size * 0.35); ctx.text_path(tx); cx += w
        ctx.set_source_rgb(*BLK); ctx.set_line_width(size * 0.18); ctx.stroke()
    cx = xs
    for (tx, col), w in zip(segs, widths):
        ctx.move_to(cx, size * 0.35); ctx.text_path(tx); ctx.set_source_rgb(*col); ctx.fill(); cx += w
    ctx.restore()

def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()

def larry(ctx, x, y, s=1.0, t=0.0, mouth="smile", arm_l=(-1.0, 0.4), arm_r=(1.0, 0.4),
          eyes=1.0, rot=0.0, calc=None, sweat=False, wobble=True,
          suit=(0.16, 0.2, 0.32), hair=(0.3, 0.2, 0.1), tie=RED, glasses=False, item=None, long_hair=False):
    """Feet at (x,y). arm_*: (dx, dy) hand offset in head-radii from shoulder."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    bob = math.sin(t * 7) * 6 if wobble else 0
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    # legs
    ctx.set_source_rgb(*WHITE); ctx.set_line_width(16)
    ctx.move_to(-45, 0); ctx.line_to(0, -160 + bob); ctx.line_to(45, 0); ctx.stroke()
    # shoes
    ctx.set_source_rgb(0.35, 0.22, 0.12)
    for sx in (-1, 1):
        ctx.save(); ctx.translate(sx * 55, -4); ctx.scale(1.6, 1); ctx.arc(0, 0, 16, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    # suit body
    ctx.set_source_rgb(*suit)
    ctx.move_to(-62, -150 + bob); ctx.line_to(62, -150 + bob); ctx.line_to(48, -330 + bob); ctx.line_to(-48, -330 + bob)
    ctx.close_path(); ctx.fill_preserve(); ctx.set_source_rgb(*BLK); ctx.set_line_width(5); ctx.stroke()
    # shirt + tie
    ctx.set_source_rgb(*WHITE); ctx.move_to(-22, -330 + bob); ctx.line_to(22, -330 + bob); ctx.line_to(0, -270 + bob); ctx.close_path(); ctx.fill()
    ctx.set_source_rgb(*tie); ctx.move_to(-9, -322 + bob); ctx.line_to(9, -322 + bob); ctx.line_to(14, -215 + bob)
    ctx.line_to(0, -195 + bob); ctx.line_to(-14, -215 + bob); ctx.close_path(); ctx.fill()
    # arms
    shx, shy = 0, -310 + bob
    hands = []
    for (dx, dy), side in ((arm_l, -1), (arm_r, 1)):
        hx, hy = shx + side * 40 + dx * 120, shy + dy * 120
        ex = shx + side * 40 + dx * 60 + side * 20; ey = shy + dy * 60 + 30
        ctx.set_source_rgb(*suit); ctx.set_line_width(26)
        ctx.move_to(shx + side * 40, shy); ctx.line_to(ex, ey); ctx.line_to(hx, hy); ctx.stroke()
        ctx.set_source_rgb(*SKIN); ctx.arc(hx, hy, 17, 0, 2 * math.pi); ctx.fill()
        hands.append((hx, hy))
    # head
    hy0 = -430 + bob
    if long_hair:
        ctx.set_source_rgb(*hair); rrect(ctx, -110, hy0 - 60, 220, 200, 60); ctx.fill()
    ctx.set_source_rgb(*SKIN); ctx.arc(0, hy0, 92, 0, 2 * math.pi); ctx.fill_preserve()
    ctx.set_source_rgb(*BLK); ctx.set_line_width(6); ctx.stroke()
    # hair swoop
    ctx.set_source_rgb(*hair)
    ctx.move_to(-85, hy0 - 30); ctx.curve_to(-60, hy0 - 120, 70, hy0 - 125, 88, hy0 - 25)
    ctx.curve_to(40, hy0 - 75, -20, hy0 - 70, -85, hy0 - 30); ctx.fill()
    ctx.move_to(10, hy0 - 95); ctx.curve_to(40, hy0 - 150, 75, hy0 - 120, 60, hy0 - 140); ctx.set_line_width(8); ctx.stroke()
    # googly eyes
    er = 30 * eyes
    for i, ex in enumerate((-36, 36)):
        ctx.set_source_rgb(*WHITE); ctx.arc(ex, hy0 - 12, er, 0, 2 * math.pi); ctx.fill_preserve()
        ctx.set_source_rgb(*BLK); ctx.set_line_width(4); ctx.stroke()
        a = t * 9 + i * 2.1
        px = ex + math.cos(a) * er * 0.35; py = hy0 - 12 + math.sin(a * 1.3) * er * 0.35
        ctx.arc(px, py, er * 0.42, 0, 2 * math.pi); ctx.fill()
    if glasses:
        ctx.set_source_rgb(*BLK); ctx.set_line_width(7)
        for ex in (-36, 36):
            ctx.arc(ex, hy0 - 12, er + 6, 0, 2 * math.pi); ctx.stroke()
        ctx.move_to(-36 + er + 6, hy0 - 14); ctx.line_to(36 - er - 6, hy0 - 14); ctx.stroke()
    # mouth
    ctx.set_source_rgb(*BLK); ctx.set_line_width(7)
    if mouth == "smile":
        ctx.arc(0, hy0 + 25, 38, 0.15 * math.pi, 0.85 * math.pi); ctx.stroke()
    elif mouth == "grin":
        ctx.move_to(-42, hy0 + 30); ctx.curve_to(-30, hy0 + 75, 30, hy0 + 75, 42, hy0 + 30); ctx.close_path()
        ctx.fill_preserve(); ctx.set_source_rgb(*WHITE); ctx.move_to(-36, hy0 + 36); ctx.line_to(36, hy0 + 36); ctx.set_line_width(8); ctx.stroke()
    elif mouth == "O":
        ctx.save(); ctx.translate(0, hy0 + 50); ctx.scale(0.8, 1); ctx.arc(0, 0, 22, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    elif mouth == "sad":
        ctx.arc(0, hy0 + 75, 32, 1.2 * math.pi, 1.8 * math.pi); ctx.stroke()
    if sweat:
        ctx.set_source_rgb(0.5, 0.8, 1)
        dy = (t * 120) % 60
        ctx.move_to(95, hy0 - 40 + dy); ctx.curve_to(80, hy0 - 10 + dy, 110, hy0 - 10 + dy, 95, hy0 - 40 + dy); ctx.fill()
        ctx.arc(95, hy0 - 18 + dy, 11, 0, 2 * math.pi); ctx.fill()
    # calculator in right hand
    if calc is not None:
        hx, hy = hands[1]
        ctx.save(); ctx.translate(hx + 40, hy - 30); ctx.rotate(0.12)
        rrect(ctx, -70, -20, 140, 190, 16); ctx.set_source_rgb(0.85, 0.85, 0.82); ctx.fill_preserve()
        ctx.set_source_rgb(*BLK); ctx.set_line_width(5); ctx.stroke()
        rrect(ctx, -56, -6, 112, 50, 6); ctx.set_source_rgb(0.62, 0.76, 0.55); ctx.fill()
        font(ctx, 34); ctx.set_source_rgb(0.1, 0.15, 0.1)
        w = ctx.text_extents(calc)[4]; ctx.move_to(48 - w, 32); ctx.show_text(calc)
        for r_ in range(3):
            for c_ in range(3):
                rrect(ctx, -52 + c_ * 38, 58 + r_ * 34, 28, 24, 5); ctx.set_source_rgb(0.3, 0.3, 0.33); ctx.fill()
        ctx.restore()
        ctx.set_source_rgb(*SKIN); ctx.arc(hx, hy, 17, 0, 2 * math.pi); ctx.fill()
    if item is not None:
        item(ctx, *hands[1])
    ctx.restore()

def sparkle(ctx, x, y, r, col=YEL):
    ctx.save(); ctx.translate(x, y); ctx.set_source_rgb(*col)
    ctx.move_to(0, -r)
    for k in range(4):
        a = k * math.pi / 2
        ctx.curve_to(0, 0, 0, 0, r * math.sin(a + math.pi / 2), -r * math.cos(a + math.pi / 2))
    ctx.close_path(); ctx.fill(); ctx.restore()

def bill(ctx, x, y, rot, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    rrect(ctx, -70, -35, 140, 70, 8); ctx.set_source_rgb(0.3, 0.68, 0.38); ctx.fill_preserve()
    ctx.set_source_rgb(0.12, 0.35, 0.18); ctx.set_line_width(4); ctx.stroke()
    ctx.arc(0, 0, 22, 0, 2 * math.pi); ctx.stroke()
    font(ctx, 30); ctx.move_to(-9, 11); ctx.show_text("$"); ctx.restore()

def bg(ctx, tint=None):
    ctx.set_source_rgb(*BG); ctx.paint()
    g = cairo.RadialGradient(W / 2, 1100, 50, W / 2, 1100, 1100)
    c = tint or (0.12, 0.15, 0.24)
    g.add_color_stop_rgba(0, c[0], c[1], c[2], 1); g.add_color_stop_rgba(1, c[0], c[1], c[2], 0)
    ctx.set_source(g); ctx.paint()
    # floor
    ctx.set_source_rgba(1, 1, 1, 0.07); ctx.rectangle(0, 1560, W, 6); ctx.fill()

def tag(ctx, t):
    font(ctx, 30); ctx.set_source_rgba(1, 1, 1, 0.45)
    s = TAG; w = ctx.text_extents(s)[4]
    ctx.move_to(W / 2 - w / 2, 190); ctx.show_text(s)

# ---------------- scenes ----------------
def s1(ctx, t):  # hook
    bg(ctx); shake(ctx, t, 0.05, 30); shake(ctx, t, 1.0, 22)
    caption(ctx, [("THIS MAN TURNED", WHITE)], 420, 92, pop(t, 0.0))
    caption(ctx, [("$10,000", GRN), (" INTO ", WHITE), ("$11", YEL)], 560, 118, pop(t, 1.0), rot=-0.03)
    for i, (sx, sy) in enumerate([(300, 980), (800, 900), (250, 1300), (860, 1250)]):
        sparkle(ctx, sx, sy, 26 + 10 * math.sin(t * 8 + i), YEL)
    larry(ctx, W / 2, 1560, 1.25, t, mouth="grin", arm_l=(-0.9, -0.9), arm_r=(0.8, 0.35), calc="$11")
    if t > 1.6:
        caption(ctx, [("(he is very proud)", GREY)], 1700, 46, pop(t, 1.6), outline=False)

def s2(ctx, t):  # 100x button
    bg(ctx)
    slam = 2.6
    shake(ctx, t, slam, 40, 0.6)
    caption(ctx, [("MEET ", WHITE), ("LARRY.", YEL)], 400, 104, pop(t, 0.0))
    caption(ctx, [("LARRY FOUND THE", WHITE)], 540, 76, pop(t, 0.9))
    caption(ctx, [("100x", RED), (" BUTTON", WHITE)], 650, 110, pop(t, 1.2), rot=0.03)
    # button on pedestal
    bx, by = 760, 1330
    press = 1.0 if t >= slam else 0.0
    if slam <= t < slam + 0.15: press = 1.0
    elif t >= slam + 0.15: press = 0.6
    ctx.set_source_rgb(0.25, 0.27, 0.33); ctx.rectangle(bx - 90, by, 180, 230); ctx.fill()
    ctx.set_source_rgb(0.18, 0.19, 0.24); ctx.save(); ctx.translate(bx, by); ctx.scale(1, 0.35); ctx.arc(0, 0, 130, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    top = by - 50 + press * 30
    ctx.set_source_rgb(0.7, 0.1, 0.15); ctx.rectangle(bx - 100, top, 200, by - top); ctx.fill()
    ctx.save(); ctx.translate(bx, top); ctx.scale(1, 0.35); ctx.arc(0, 0, 100, 0, 2 * math.pi); ctx.restore()
    ctx.set_source_rgb(*RED); ctx.fill()
    font(ctx, 52); ctx.set_source_rgb(*WHITE); w = ctx.text_extents("100x")[4]
    ctx.move_to(bx - w / 2, top + 14); ctx.show_text("100x")
    # larry winds up then slams
    wind = clamp((t - 1.8) / 0.8)
    if t < slam:
        arm_r = (0.3 + 0.2 * wind, -1.0 - 0.3 * wind); mouth = "grin" if t > 1.8 else "smile"
    else:
        arm_r = (1.55, 0.55); mouth = "O"
    larry(ctx, 380, 1560, 1.1, t, mouth=mouth, arm_l=(-0.8, 0.5), arm_r=arm_r, rot=0.08 if t >= slam else 0)
    if t >= slam:
        k = pop(t, slam, 0.2)
        caption(ctx, [("BONK", YEL)], 1150, 120, k * 1.1, rot=-0.2, x=820)
        if t < slam + 0.12:
            ctx.set_source_rgba(1, 1, 1, 0.7 * (1 - (t - slam) / 0.12)); ctx.paint()

def s3(ctx, t):  # $1M position
    bg(ctx, (0.08, 0.2, 0.14))
    caption(ctx, [("$10,000", GRN), (" × ", WHITE), ("100", RED), (" =", WHITE)], 400, 96, pop(t, 0.0))
    cnt = ease_out((t - 0.6) / 1.6)
    val = int(10000 + (1000000 - 10000) * cnt) if t > 0.6 else 10000
    shake(ctx, t, 2.2, 26)
    big = 1.0 + (0.12 * pop(t, 2.2) if t > 2.2 else 0)
    caption(ctx, [(f"${val:,}", YEL)], 560, 140, big)
    caption(ctx, [("IN TRADING POSITION", WHITE)], 690, 60, pop(t, 2.3))
    r = random.Random(7)
    for i in range(16):
        x0 = r.uniform(60, W - 60); sp = r.uniform(300, 520); ph = r.uniform(0, 2000)
        y = ((t - 0.5) * sp + ph) % 1900 - 100 if t > 0.5 else -200
        bill(ctx, x0 + 30 * math.sin(t * 3 + i), y, math.sin(t * 4 + i) * 0.6, 0.9)
    lev = math.sin(t * 2.5) * 20 - 60 * ease_out(t / 1.0)
    larry(ctx, W / 2, 1560 + lev, 1.15, t, mouth="grin", arm_l=(-1.1, -0.9), arm_r=(1.1, -0.9))
    if t > 3.0:
        caption(ctx, [("(he is now a genius)", WHITE)], 1700, 50, pop(t, 3.0))

def price(i):
    r = math.sin(i * 0.31) * 9 + math.sin(i * 0.11) * 14 + math.sin(i * 1.7) * 4
    return r

def s4(ctx, t):  # -1% liquidation
    bg(ctx)
    liq = 4.1
    shake(ctx, t, liq, 50, 0.7)
    caption(ctx, [("THEN THE MARKET MOVED...", WHITE)], 400, 72, pop(t, 0.0))
    # chart
    cx0, cx1, cy = 90, 990, 920
    fall = ease_in((t - liq - 0.3) / 1.0) * 1400 if t > liq + 0.3 else 0
    ctx.save(); ctx.translate(0, fall); ctx.rotate(0.15 * fall / 1400)
    rrect(ctx, 60, 600, 960, 480, 24); ctx.set_source_rgba(1, 1, 1, 0.05); ctx.fill()
    n = 120; prog = clamp((t - 0.3) / 2.6)
    shown = int(n * prog)
    ctx.set_line_width(9); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    pts = []
    for i in range(shown + 1):
        x = cx0 + (cx1 - cx0) * i / n
        y = cy + price(i)
        if i > 95: y += (i - 95) * 0.9   # the tiny -1% dip
        pts.append((x, y))
    if len(pts) > 1:
        g = pts[:96]
        ctx.move_to(*g[0])
        for p in g[1:]: ctx.line_to(*p)
        ctx.set_source_rgb(*GRN); ctx.stroke()
        if len(pts) > 96:
            ctx.move_to(*pts[95])
            for p in pts[96:]: ctx.line_to(*p)
            ctx.set_source_rgb(*RED); ctx.stroke()
        ctx.set_source_rgb(*WHITE); ctx.arc(*pts[-1], 12, 0, 2 * math.pi); ctx.fill()
    if t > 2.9:
        k = pop(t, 2.9)
        caption(ctx, [("-1%", RED)], 1160, 70, k, x=900)
        ctx.set_source_rgb(*RED); ctx.set_line_width(5)
        ctx.move_to(900, 1110); ctx.line_to(cx1 - 10, pts[-1][1] + 30); ctx.stroke()
    ctx.restore()
    if t > 3.2 and t < liq:
        caption(ctx, [("JUST ", WHITE), ("ONE ", YEL), ("PERCENT.", WHITE)], 520, 84, pop(t, 3.2))
    # larry
    if t < liq:
        larry(ctx, W / 2, 1560, 1.0, t, mouth="smile" if t < 3.0 else "O", eyes=1.0 + 0.4 * clamp((t - 3.0) / 0.3),
              arm_l=(-0.8, 0.5), arm_r=(0.8, 0.5), sweat=t > 3.0)
    else:
        u = t - liq
        larry(ctx, W / 2 + u * 260, 1560 + 600 * u * u - 500 * u, 1.0, t, mouth="O", eyes=1.5,
              arm_l=(-1.2, -1.0), arm_r=(1.2, -1.0), rot=u * 7)
    if t >= liq:
        k = pop(t, liq, 0.22)
        s_ = 1 + 2.0 * (1 - k) if k < 1 else 1
        ctx.save(); ctx.translate(W / 2, 760); ctx.rotate(-0.18); ctx.scale(s_ * k if k > 0 else 0.01, s_ * k if k > 0 else 0.01)
        rrect(ctx, -430, -110, 860, 220, 20); ctx.set_source_rgb(*RED); ctx.set_line_width(16); ctx.stroke()
        ctx.restore()
        caption(ctx, [("LIQUIDATED", RED)], 760, 130, k * s_, rot=-0.18, outline=True)
        if t < liq + 0.12:
            ctx.set_source_rgba(1, 0.2, 0.2, 0.55 * (1 - (t - liq) / 0.12)); ctx.paint()

def s5(ctx, t):  # lesson
    bg(ctx)
    caption(ctx, [("AT ", WHITE), ("100x", RED), (" LEVERAGE:", WHITE)], 400, 88, pop(t, 0.0))
    caption(ctx, [("1% MOVE", YEL), (" = ", WHITE), ("100% GONE", RED)], 560, 96, pop(t, 0.7), rot=-0.02)
    shake(ctx, t, 0.7, 20)
    caption(ctx, [("$1,000,000 × 1% = $10,000", WHITE)], 700, 54, pop(t, 1.3), outline=False)
    caption(ctx, [("= all of Larry's money", GREY)], 775, 46, pop(t, 1.6), outline=False)
    larry(ctx, W / 2, 1560, 0.95, t, mouth="sad", arm_l=(-0.7, 0.7), arm_r=(0.8, 0.35), calc="$11", wobble=False)
    if t > 2.3:
        ctx.save(); ctx.translate(760, 1000)
        k = pop(t, 2.3); ctx.scale(k, k)
        rrect(ctx, -190, -70, 380, 140, 34); ctx.set_source_rgb(*WHITE); ctx.fill()
        ctx.move_to(-80, 60); ctx.line_to(-130, 120); ctx.line_to(-20, 66); ctx.fill()
        font(ctx, 40); ctx.set_source_rgb(*BLK)
        for j, ln in enumerate(["at least I", "still have $11"]):
            w = ctx.text_extents(ln)[4]; ctx.move_to(-w / 2, -12 + j * 50); ctx.show_text(ln)
        ctx.restore()

def s6(ctx, t):  # outro
    bg(ctx, (0.2, 0.16, 0.06))
    caption(ctx, [("LEVERAGE CUTS", WHITE)], 420, 104, pop(t, 0.0))
    caption(ctx, [("BOTH WAYS.", YEL)], 550, 118, pop(t, 0.35), rot=-0.03)
    shake(ctx, t, 0.35, 22)
    caption(ctx, [("FOLLOW SO YOU", WHITE)], 760, 70, pop(t, 1.1))
    caption(ctx, [("DON'T BECOME ", WHITE), ("LARRY", YEL)], 850, 70, pop(t, 1.3))
    wave = math.sin(t * 12) * 0.5
    larry(ctx, W / 2, 1560, 1.0, t, mouth="smile", arm_l=(-0.8, 0.5), arm_r=(0.9 + wave * 0.3, -1.1 + wave))

SCN = [s1, s2, s3, s4, s5, s6]

def draw(i, t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.save(); SCN[i](ctx, t); ctx.restore()
    tag(ctx, t)
    return surf

def render_scene(i, out):
    n = int(round(SCENES[i] * FPS))
    tmp = out.replace(".mp4", ".part.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                          "-crf", "18", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for f in range(n):
        surf = draw(i, f / FPS); surf.flush()
        p.stdin.write(bytes(surf.get_data()))
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)

# ---------------- audio ----------------
SR = 44100
def tone(f0, f1, dur, wave="sine", vol=0.5, decay=6):
    n = int(SR * dur); tt = np.arange(n) / SR
    f = np.linspace(f0, f1, n); ph = 2 * np.pi * np.cumsum(f) / SR
    if wave == "sine": y = np.sin(ph)
    elif wave == "square": y = np.sign(np.sin(ph)) * 0.6
    elif wave == "saw": y = 2 * ((ph / (2 * np.pi)) % 1) - 1
    env = np.exp(-tt * decay) * np.minimum(1, tt * 200)
    return y * env * vol

def noise(dur, vol=0.5, decay=10):
    n = int(SR * dur); tt = np.arange(n) / SR
    return np.random.default_rng(1).uniform(-1, 1, n) * np.exp(-tt * decay) * vol

def build_audio(path):
    total = sum(SCENES); mix = np.zeros(int(SR * (total + 0.5)))
    def add(t, y):
        a = int(t * SR); mix[a:a + len(y)] += y[:len(mix) - a]
    pop_s = tone(500, 1100, 0.12, vol=0.35, decay=25)
    bonk = tone(220, 90, 0.35, vol=0.8, decay=9); bonk[:len(noise(0.08))] += noise(0.08, 0.3, 40)
    ding = tone(1568, 1568, 0.6, vol=0.3, decay=5) + np.pad(tone(2093, 2093, 0.55, vol=0.3, decay=5), (int(0.05 * SR), 0))[:int(0.6 * SR)]
    slide = tone(1400, 200, 0.9, vol=0.35, decay=1.5)
    crash = noise(0.6, 0.6, 6); crash[:int(SR * 0.4)] += tone(80, 40, 0.4, vol=0.9, decay=6)
    def trombone():
        out = []
        for f, d in [(392, 0.35), (370, 0.35), (349, 0.35), (330, 1.0)]:
            n = int(SR * d); tt = np.arange(n) / SR
            vib = 1 + (0.02 * np.sin(2 * np.pi * 6 * tt) if d > 0.5 else 0)
            ph = 2 * np.pi * np.cumsum(f * vib * np.ones(n)) / SR
            y = (2 * ((ph / (2 * np.pi)) % 1) - 1) * 0.22 * np.minimum(1, tt * 40) * np.minimum(1, (d - tt) * 10)
            out.append(y)
        return np.concatenate(out)
    S = STARTS
    for tt_ in [S[0] + 0.0, S[0] + 1.0]: add(tt_, pop_s)
    add(S[0] + 1.0, ding)
    for tt_ in [S[1] + 0.0, S[1] + 0.9, S[1] + 1.2]: add(tt_, pop_s)
    add(S[1] + 2.6, bonk)
    add(S[2] + 0.0, pop_s); add(S[2] + 2.2, ding); add(S[2] + 2.3, pop_s)
    add(S[3] + 0.0, pop_s); add(S[3] + 2.9, pop_s); add(S[3] + 3.2, pop_s)
    add(S[3] + 4.1, crash); add(S[3] + 4.3, slide)
    add(S[4] + 0.0, pop_s); add(S[4] + 0.7, pop_s); add(S[4] + 1.0, trombone())
    add(S[5] + 0.0, pop_s); add(S[5] + 0.35, pop_s); add(S[5] + 1.1, pop_s); add(S[5] + 1.3, pop_s)
    # goofy bouncy bed: kick + bass, 120 bpm, ducked during liquidation
    beat = 0.5; kick = tone(150, 45, 0.18, vol=0.45, decay=18)
    notes = [110, 110, 165, 147]
    t = 0.0; k = 0
    while t < total - 0.3:
        if not (S[3] + 4.0 <= t < S[4] + 2.5):
            add(t, kick); add(t + beat / 2, tone(notes[k % 4], notes[k % 4], 0.2, "square", vol=0.07, decay=10))
        t += beat; k += 1
    mix = mix[:int(SR * total)]
    mix = np.tanh(mix * 1.2) * 0.85
    import wave
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    os.makedirs("out", exist_ok=True)
    if sys.argv[1] == "stills":
        for spec in sys.argv[2:]:
            i, t = spec.split(":"); draw(int(i), float(t)).write_to_png(f"out/still_{i}_{t}.png")
    elif sys.argv[1] == "render":
        for i in range(len(SCENES)): render_scene(i, f"out/scene{i}.mp4")
        with open("out/list.txt", "w") as f:
            for i in range(len(SCENES)): f.write(f"file 'scene{i}.mp4'\n")
        build_audio("out/audio.wav")
