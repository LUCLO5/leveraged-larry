import math, random
import cairocffi as cairo
from larry import WHITE, YEL, GRN, RED, BLK, GREY, font, larry, bill, sparkle, rrect

def chart_bg(ctx, Wd, Hd, seed=3):
    ctx.set_source_rgb(0.06, 0.075, 0.11); ctx.paint()
    g = cairo.RadialGradient(Wd / 2, Hd / 2, 50, Wd / 2, Hd / 2, Wd * 0.6)
    g.add_color_stop_rgba(0, 0.14, 0.17, 0.28, 1); g.add_color_stop_rgba(1, 0.14, 0.17, 0.28, 0)
    ctx.set_source(g); ctx.paint()
    ctx.set_source_rgba(1, 1, 1, 0.05); ctx.set_line_width(2)
    step = Hd / 9
    for i in range(1, 9):
        ctx.move_to(0, i * step); ctx.line_to(Wd, i * step); ctx.stroke()
    for i in range(1, int(Wd / step) + 1):
        ctx.move_to(i * step, 0); ctx.line_to(i * step, Hd); ctx.stroke()
    r = random.Random(seed)
    # candlesticks drifting up, then a crash, then recovery
    n = 46; cw = Wd / n; price = Hd * 0.72
    for i in range(n):
        x = i * cw + cw / 2
        if i < 26: d = -r.uniform(-0.01, 0.035) * Hd
        elif i < 32: d = r.uniform(0.03, 0.07) * Hd
        else: d = -r.uniform(-0.015, 0.03) * Hd
        o, c = price, price + d
        hi = min(o, c) - r.uniform(0.005, 0.03) * Hd; lo = max(o, c) + r.uniform(0.005, 0.03) * Hd
        col = GRN if c < o else RED
        ctx.set_source_rgba(*col, 0.28); ctx.set_line_width(max(2, cw * 0.08))
        ctx.move_to(x, hi); ctx.line_to(x, lo); ctx.stroke()
        ctx.rectangle(x - cw * 0.3, min(o, c), cw * 0.6, max(abs(c - o), 3)); ctx.fill()
        price = c
    # bold trend lines
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    pts = []
    for i in range(121):
        x = Wd * i / 120
        y = Hd * (0.8 - 0.45 * (i / 120) ** 1.3 + 0.04 * math.sin(i * 0.5) + 0.02 * math.sin(i * 1.7))
        pts.append((x, y))
    ctx.set_source_rgba(*GRN, 0.55); ctx.set_line_width(Hd * 0.012)
    ctx.move_to(*pts[0]); [ctx.line_to(*p) for p in pts[1:]]; ctx.stroke()
    pts2 = []
    for i in range(121):
        x = Wd * i / 120
        y = Hd * (0.25 + 0.5 * (i / 120) ** 2 + 0.035 * math.sin(i * 0.7))
        pts2.append((x, y))
    ctx.set_source_rgba(*RED, 0.45)
    ctx.move_to(*pts2[0]); [ctx.line_to(*p) for p in pts2[1:]]; ctx.stroke()
    # vignette
    v = cairo.LinearGradient(0, 0, 0, Hd)
    v.add_color_stop_rgba(0, 0, 0, 0, 0.35); v.add_color_stop_rgba(0.5, 0, 0, 0, 0); v.add_color_stop_rgba(1, 0, 0, 0, 0.35)
    ctx.set_source(v); ctx.paint()

def title(ctx, x, y, size, handle_size, tagline=True):
    """Left-aligned title block starting at x, baseline-ish centered at y."""
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    font(ctx, size)
    segs = [("LEVERAGED ", WHITE), ("LARRY", YEL)]
    cx = x
    for txt, col in segs:
        ctx.move_to(cx, y); ctx.text_path(txt); cx += ctx.text_extents(txt)[4]
    ctx.set_source_rgb(*BLK); ctx.set_line_width(size * 0.16); ctx.stroke()
    cx = x
    for txt, col in segs:
        ctx.move_to(cx, y); ctx.text_path(txt); ctx.set_source_rgb(*col); ctx.fill(); cx += ctx.text_extents(txt)[4]
    tw = cx - x
    if tagline:
        font(ctx, size * 0.27); ctx.set_source_rgb(*WHITE)
        ctx.move_to(x + 4, y + size * 0.55); ctx.show_text("Bad money decisions, so you don't have to.")
    # handle pill
    font(ctx, handle_size)
    h = "@leveragedlarry"; hw = ctx.text_extents(h)[4]
    py = y + size * (1.0 if tagline else 0.55)
    rrect(ctx, x, py - handle_size * 1.05, hw + handle_size * 1.2, handle_size * 1.55, handle_size * 0.75)
    ctx.set_source_rgb(*RED); ctx.fill()
    ctx.set_source_rgb(*WHITE); ctx.move_to(x + handle_size * 0.6, py); ctx.show_text(h)
    return tw

def arrow_up(ctx, x, y, s, col):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.set_source_rgb(*col)
    ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.move_to(-90, 50); ctx.line_to(-30, -10); ctx.line_to(10, 20); ctx.line_to(80, -55); ctx.stroke()
    ctx.move_to(80, -55); ctx.line_to(40, -55); ctx.move_to(80, -55); ctx.line_to(80, -15); ctx.stroke(); ctx.restore()

def arrow_down(ctx, x, y, s, col):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.set_source_rgb(*col)
    ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.move_to(-90, -50); ctx.line_to(-30, 10); ctx.line_to(10, -20); ctx.line_to(80, 55); ctx.stroke()
    ctx.move_to(80, 55); ctx.line_to(40, 55); ctx.move_to(80, 55); ctx.line_to(80, 15); ctx.stroke(); ctx.restore()

def youtube(path):
    Wd, Hd = 2560, 1440
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, Wd, Hd); ctx = cairo.Context(s)
    chart_bg(ctx, Wd, Hd)
    # safe area: 1546 x 423 centered -> x 507..2053, y 508..931
    larry(ctx, 760, 1010, 0.98, 0.35, mouth="grin", arm_l=(-1.0, -0.9), arm_r=(1.0, -0.9), wobble=False)
    tw = title(ctx, 950, 710, 122, 46)
    s.write_to_png(path)

def x_header(path):
    Wd, Hd = 1500, 500
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, Wd, Hd); ctx = cairo.Context(s)
    chart_bg(ctx, Wd, Hd, seed=8)
    # profile photo overlaps bottom-left ~ x<400, y>300 on desktop; keep content right
    title(ctx, 450, 230, 84, 30)
    larry(ctx, 1370, 455, 0.62, 0.35, mouth="grin", arm_l=(-1.0, -0.9), arm_r=(1.0, -0.9), wobble=False)
    s.write_to_png(path)

if __name__ == "__main__":
    import os; os.makedirs("../brand", exist_ok=True)
    youtube("../brand/Leveraged_Larry_YouTube_banner.png")
    x_header("../brand/Leveraged_Larry_X_header.png")
