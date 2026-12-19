import sys, os, math, random, subprocess, wave
import numpy as np
import cairocffi as cairo
import larry as L
from larry import (W, H, FPS, WHITE, YEL, GRN, RED, SKIN, BLK, GREY, clamp, ease_out, ease_in, back, pop,
                   shake, font, caption, rrect, larry, bg, sparkle, tone, noise, SR)

L.TAG = "LEVERAGED LARRY  ep. 2  ·  ENRON"
SCENES = [4.0, 6.0, 6.0, 5.0, 6.0, 5.5, 4.5]
STARTS = [sum(SCENES[:i]) for i in range(len(SCENES))]
AUD_SUIT = (0.42, 0.44, 0.48); AUD_HAIR = (0.55, 0.55, 0.58)

def badge(ctx, hx, hy):
    pass

def stamp_item(ctx, hx, hy):
    ctx.save(); ctx.translate(hx, hy)
    ctx.set_source_rgb(0.45, 0.25, 0.12); rrect(ctx, -12, -60, 24, 55, 8); ctx.fill()
    ctx.set_source_rgb(*RED); rrect(ctx, -40, -8, 80, 26, 6); ctx.fill()
    ctx.restore()

def box(ctx, x, y, s=1.0, label="DEBT", rot=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    ctx.rectangle(-80, -60, 160, 120); ctx.set_source_rgb(0.72, 0.52, 0.3); ctx.fill_preserve()
    ctx.set_source_rgb(0.35, 0.22, 0.1); ctx.set_line_width(5); ctx.stroke()
    ctx.move_to(-80, -30); ctx.line_to(80, -30); ctx.stroke()
    font(ctx, 36); ctx.set_source_rgb(*RED); w = ctx.text_extents(label)[4]
    ctx.move_to(-w / 2, 30); ctx.show_text(label); ctx.restore()

def doc(ctx, x, y, title, lines, s=1.0, rot=0.0):
    if s < 0.01: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    rrect(ctx, -170, -210, 340, 420, 14); ctx.set_source_rgb(0.97, 0.96, 0.92); ctx.fill_preserve()
    ctx.set_source_rgb(*BLK); ctx.set_line_width(5); ctx.stroke()
    font(ctx, 36); w = ctx.text_extents(title)[4]; ctx.move_to(-w / 2, -150); ctx.show_text(title)
    font(ctx, 28)
    for i, (txt, col) in enumerate(lines):
        ctx.set_source_rgb(*col); ctx.move_to(-140, -80 + i * 58); ctx.show_text(txt)
    ctx.restore()

def s0(ctx, t):  # hook
    bg(ctx); shake(ctx, t, 0.0, 26); shake(ctx, t, 1.4, 36)
    caption(ctx, [("LARRY'S COMPANY WAS", WHITE)], 400, 76, pop(t, 0.0))
    caption(ctx, [("WORTH ", WHITE), ("$70 BILLION", GRN)], 510, 100, pop(t, 0.25))
    caption(ctx, [("ONE YEAR LATER: ", WHITE), ("$0", RED)], 640, 92, pop(t, 1.4), rot=-0.03)
    # building with ENRON sign
    ctx.save(); ctx.translate(820, 1560)
    ctx.set_source_rgb(0.22, 0.26, 0.36); ctx.rectangle(-110, -620, 220, 620); ctx.fill()
    for r in range(9):
        for c in range(3):
            on = (r * 3 + c + int(t * 3)) % 5 != 0
            ctx.set_source_rgba(1, 0.85, 0.4, 0.8 if on else 0.15); ctx.rectangle(-85 + c * 62, -590 + r * 64, 46, 40); ctx.fill()
    ctx.restore()
    caption(ctx, [("ENRON", YEL)], 900, 54, 1.0, x=820)
    larry(ctx, 360, 1560, 1.15, t, mouth="grin" if t < 1.4 else "O", eyes=1.0 if t < 1.4 else 1.4,
          arm_l=(-0.9, -0.9), arm_r=(0.9, -0.9) if t < 1.4 else (0.8, 0.5), sweat=t > 1.4)
    if t > 2.3:
        caption(ctx, [("(Houston, 2001. A true story.)", WHITE)], 1700, 46, pop(t, 2.3))

def s1(ctx, t):  # mark-to-market
    bg(ctx)
    caption(ctx, [("TRICK #1:", YEL)], 380, 80, pop(t, 0.0))
    caption(ctx, [("COUNT FUTURE PROFITS", WHITE)], 490, 76, pop(t, 0.3))
    caption(ctx, [("TODAY", GRN)], 600, 100, pop(t, 0.55), rot=-0.04)
    doc(ctx, 300, 1000, "20-YEAR DEAL", [("Expected profit:", BLK), ("$$$$$$$", GRN), ("Actual profit:", BLK), ("??? (later)", GREY)],
        0.85 * pop(t, 0.9), -0.06)
    # bar chart: 2000 profit bar jumps
    bx, base = 760, 1250
    h = 480 * ease_out((t - 2.0) / 0.6) if t > 2.0 else 30
    shake(ctx, t, 2.0, 18)
    ctx.set_source_rgb(*GRN); rrect(ctx, bx - 70, base - h, 140, h, 10); ctx.fill()
    font(ctx, 34); ctx.set_source_rgb(*WHITE); w = ctx.text_extents("PROFIT")[4]; ctx.move_to(bx - w / 2, base + 50); ctx.show_text("PROFIT")
    w = ctx.text_extents("THIS YEAR")[4]; ctx.move_to(bx - w / 2, base + 92); ctx.show_text("THIS YEAR")
    if t > 2.6:
        for i in range(3): sparkle(ctx, bx - 80 + i * 80, base - h - 40 + 10 * math.sin(t * 9 + i), 22)
    larry(ctx, 300, 1560, 0.75, t, mouth="grin", arm_l=(-0.8, -0.8), arm_r=(0.8, -0.8))
    if t > 3.6:
        caption(ctx, [("(it's called \"mark-to-market\")", WHITE)], 1690, 46, pop(t, 3.6))
    if t > 4.6:
        caption(ctx, [("deal flops? profit already booked.", YEL)], 1770, 44, pop(t, 4.6))

def s2(ctx, t):  # hide debt
    bg(ctx)
    caption(ctx, [("TRICK #2:", YEL)], 380, 80, pop(t, 0.0))
    caption(ctx, [("HIDE THE ", WHITE), ("DEBT", RED)], 500, 100, pop(t, 0.3))
    # closet
    cx, cy = 790, 1560
    ctx.set_source_rgb(0.32, 0.22, 0.16); ctx.rectangle(cx - 170, cy - 560, 340, 560); ctx.fill()
    ctx.set_source_rgb(0.1, 0.08, 0.07); ctx.rectangle(cx - 145, cy - 530, 290, 530); ctx.fill()
    font(ctx, 30); ctx.set_source_rgb(*WHITE)
    for j, ln in enumerate(["TOTALLY SEPARATE", "COMPANY (trust us)"]):
        w = ctx.text_extents(ln)[4]; ctx.move_to(cx - w / 2, cy - 600 + j * 38); ctx.show_text(ln)
    # boxes get shoved in one by one
    for k in range(4):
        t0 = 0.8 + k * 0.9
        p = ease_out((t - t0) / 0.5)
        x = 380 + (cx - 380) * p; y = cy - 60 - k * 120 * p - (0 if p >= 1 else 80 * math.sin(p * math.pi))
        if t < t0: x, y = 380 + k * 10, cy - 60 - k * 125
        box(ctx, x, y, 0.85)
    larry(ctx, 220, 1560, 0.8, t, mouth="grin", arm_l=(-0.5, 0.4), arm_r=(1.3, 0.1 + 0.2 * math.sin(t * 8)))
    # balance sheet card
    if t > 4.0:
        k = pop(t, 4.0)
        ctx.save(); ctx.translate(540, 790); ctx.scale(k, k); ctx.rotate(0.03)
        rrect(ctx, -300, -80, 600, 160, 20); ctx.set_source_rgb(0.97, 0.96, 0.92); ctx.fill()
        font(ctx, 40); ctx.set_source_rgb(*BLK); ctx.move_to(-260, -18); ctx.show_text("BALANCE SHEET")
        ctx.move_to(-260, 48); ctx.show_text("DEBT:"); ctx.set_source_rgb(*GRN); ctx.move_to(-110, 48); ctx.show_text("$0  (lol)")
        ctx.restore()
        caption(ctx, [("(\"off-balance-sheet\" entities)", WHITE)], 1700, 46, pop(t, 4.4))

def s3(ctx, t):  # auditor
    bg(ctx)
    caption(ctx, [("THE AUDITOR'S JOB:", WHITE)], 380, 76, pop(t, 0.0))
    caption(ctx, [("CATCH THIS.", YEL)], 490, 96, pop(t, 0.3))
    caption(ctx, [("THE AUDITOR:", WHITE)], 640, 70, pop(t, 1.3))
    # stamping
    pile = []
    for k in range(6):
        t0 = 1.8 + k * 0.45
        if t >= t0: pile.append(k)
    for k in pile:
        ctx.save(); ctx.translate(700 + (k % 2) * 20 - 10, 1240 - k * 8); ctx.rotate((k % 3 - 1) * 0.06)
        rrect(ctx, -150, -100, 300, 200, 10); ctx.set_source_rgb(0.97, 0.96, 0.92); ctx.fill()
        ctx.restore()
        caption(ctx, [("APPROVED", RED)], 1240 - k * 8, 46, 1.0, rot=-0.2, x=700, outline=False)
    stamp_phase = ((t - 1.8) % 0.45) / 0.45 if t > 1.8 else 0
    arm = (1.0, -0.6 + 1.1 * (1 - abs(math.cos(stamp_phase * math.pi)))) if t > 1.8 else (0.8, 0.3)
    larry(ctx, 360, 1560, 1.0, t, mouth="smile", glasses=True, suit=AUD_SUIT, hair=AUD_HAIR, tie=(0.3, 0.5, 0.9),
          arm_l=(-0.8, 0.5), arm_r=arm, item=stamp_item, eyes=0.85)
    if t > 1.6:
        caption(ctx, [("\"Looks great!\"", YEL)], 760, 64, pop(t, 1.6), rot=0.03)

def price_e(i, n):
    x = i / n
    if x < 0.55: return 0.35 + 0.65 * (x / 0.55) ** 1.4 + 0.03 * math.sin(i * 0.9)
    return max(0.01, 1.0 - ((x - 0.55) / 0.45) ** 0.6 + 0.02 * math.sin(i * 1.3))

def s4(ctx, t):  # collapse
    bg(ctx)
    burst = 3.3
    shake(ctx, t, burst, 50, 0.8)
    caption(ctx, [("2001: THE BOXES", WHITE)], 380, 80, pop(t, 0.0))
    caption(ctx, [("FELL OUT.", RED)], 490, 100, pop(t, 0.3))
    # stock chart
    x0, x1, yb, yt = 110, 970, 1180, 680
    rrect(ctx, 70, 620, 940, 620, 24); ctx.set_source_rgba(1, 1, 1, 0.05); ctx.fill()
    n = 100; shown = int(n * clamp((t - 0.5) / 2.6))
    ctx.set_line_width(9); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    pts = [(x0 + (x1 - x0) * i / n, yb - (yb - yt) * price_e(i, n)) for i in range(shown + 1)]
    if len(pts) > 1:
        peak = 55
        a = pts[:min(len(pts), peak + 1)]
        ctx.move_to(*a[0]); [ctx.line_to(*p) for p in a[1:]]; ctx.set_source_rgb(*GRN); ctx.stroke()
        if len(pts) > peak + 1:
            ctx.move_to(*pts[peak]); [ctx.line_to(*p) for p in pts[peak + 1:]]; ctx.set_source_rgb(*RED); ctx.stroke()
        ctx.set_source_rgb(*WHITE); ctx.arc(*pts[-1], 12, 0, 2 * math.pi); ctx.fill()
    if shown >= 55:
        caption(ctx, [("~$90", GRN)], 640, 50, pop(t, 0.5 + 2.6 * 0.55), x=x0 + (x1 - x0) * 0.55)
    if shown >= n:
        caption(ctx, [("under $1", RED)], 1130, 50, pop(t, 3.1), x=870)
    # boxes burst everywhere
    if t > burst:
        u = t - burst; r = random.Random(3)
        for k in range(7):
            vx = r.uniform(-700, 700); vy = r.uniform(-1500, -900)
            box(ctx, 540 + vx * u, 1350 + vy * u + 1700 * u * u, 0.8, rot=u * r.uniform(-6, 6))
        k = pop(t, burst + 0.2, 0.22)
        caption(ctx, [("BANKRUPT", RED)], 900, 140, k, rot=-0.15)
    larry(ctx, 540, 1560 + (0 if t < burst else 900 * (t - burst) ** 2), 0.8, t, mouth="O" if t > 2.0 else "smile",
          eyes=1.4 if t > 2.0 else 1.0, sweat=t > 2.0, arm_l=(-1.1, -1.0), arm_r=(1.1, -1.0), rot=0 if t < burst else (t - burst) * 5)
    if t > 4.2:
        caption(ctx, [("biggest U.S. bankruptcy (at the time)", WHITE)], 1700, 44, pop(t, 4.2))

def s5(ctx, t):  # fallout + shredder
    bg(ctx)
    caption(ctx, [("~20,000 ", RED), ("JOBS GONE.", WHITE)], 380, 84, pop(t, 0.0))
    caption(ctx, [("RETIREMENT SAVINGS: ", WHITE), ("GONE.", RED)], 490, 66, pop(t, 0.6))
    caption(ctx, [("AND THE AUDITOR?", YEL)], 640, 80, pop(t, 1.6))
    # shredder
    sx, sy = 730, 1300
    ctx.set_source_rgb(0.3, 0.32, 0.38); rrect(ctx, sx - 150, sy - 60, 300, 260, 18); ctx.fill()
    ctx.set_source_rgb(0.12, 0.12, 0.15); ctx.rectangle(sx - 120, sy - 64, 240, 14); ctx.fill()
    for k in range(5):
        ph = ((t * 1.3 + k * 0.2) % 1.0)
        if t > 2.0:
            ctx.save(); ctx.translate(sx, sy - 64 - 220 * (1 - ph))
            rrect(ctx, -100, -60, 200, 120, 6); ctx.set_source_rgb(0.97, 0.96, 0.92); ctx.fill()
            ctx.restore()
    ctx.set_source_rgb(0.97, 0.96, 0.92)
    for k in range(14):
        if t > 2.2:
            ln = ((t * 300 + k * 37) % 140)
            ctx.rectangle(sx - 110 + k * 16, sy + 200, 8, ln); ctx.fill()
    shake(ctx, t, 2.0, 8, 3.5)
    larry(ctx, 330, 1560, 0.9, t, mouth="O", glasses=True, suit=AUD_SUIT, hair=AUD_HAIR, tie=(0.3, 0.5, 0.9),
          arm_l=(-0.8, 0.5), arm_r=(1.2, -0.3), sweat=True, eyes=0.85)
    if t > 2.6:
        caption(ctx, [("shredded the documents.", WHITE)], 1690, 50, pop(t, 2.6))
    if t > 3.6:
        caption(ctx, [("the whole firm collapsed.", RED)], 1770, 50, pop(t, 3.6))

def s6(ctx, t):  # lesson
    bg(ctx, (0.2, 0.16, 0.06))
    caption(ctx, [("THIS IS WHY", WHITE)], 400, 90, pop(t, 0.0))
    caption(ctx, [("SARBANES-OXLEY", YEL)], 520, 96, pop(t, 0.3), rot=-0.03)
    caption(ctx, [("EXISTS.", WHITE)], 630, 90, pop(t, 0.55))
    shake(ctx, t, 0.3, 20)
    caption(ctx, [("CEOs sign off on the numbers.", WHITE)], 780, 48, pop(t, 1.3), outline=False)
    caption(ctx, [("Auditors get checked too.", WHITE)], 845, 48, pop(t, 1.6), outline=False)
    caption(ctx, [("FOLLOW SO YOU DON'T", WHITE)], 1690, 54, pop(t, 2.4))
    caption(ctx, [("BECOME ", WHITE), ("LARRY", YEL)], 1765, 64, pop(t, 2.6))
    wave_ = math.sin(t * 12) * 0.5
    larry(ctx, W / 2, 1560, 0.85, t, mouth="smile", arm_l=(-0.8, 0.5), arm_r=(0.9 + wave_ * 0.3, -1.1 + wave_))

SCN = [s0, s1, s2, s3, s4, s5, s6]

def draw(i, t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    ctx.save(); SCN[i](ctx, t); ctx.restore(); L.tag(ctx, t); return surf

def render_scene(i, out):
    n = int(round(SCENES[i] * FPS)); tmp = out.replace(".mp4", ".part.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                          "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for f in range(n):
        s = draw(i, f / FPS); s.flush(); p.stdin.write(bytes(s.get_data()))
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)

def build_audio(path):
    total = sum(SCENES); mix = np.zeros(int(SR * (total + 1)))
    def add(t, y):
        a = int(t * SR); mix[a:a + len(y)] += y[:len(mix) - a]
    pop_s = tone(500, 1100, 0.12, vol=0.35, decay=25)
    thud = tone(160, 60, 0.2, vol=0.7, decay=18); thud[:int(SR * 0.04)] += noise(0.04, 0.4, 60)
    ding = tone(1568, 1568, 0.6, vol=0.3, decay=5)
    crash = noise(0.7, 0.6, 5); crash[:int(SR * 0.4)] += tone(80, 40, 0.4, vol=0.9, decay=6)
    slide = tone(1400, 200, 0.9, vol=0.35, decay=1.5)
    S = STARTS
    for sc, times in enumerate([[0, 0.25, 1.4], [0, 0.3, 0.55, 3.6, 4.6], [0, 0.3, 4.0, 4.4], [0, 0.3, 1.3, 1.6],
                                [0, 0.3, 4.2], [0, 0.6, 1.6, 2.6, 3.6], [0, 0.3, 0.55, 2.4, 2.6]]):
        for tt in times: add(S[sc] + tt, pop_s)
    add(S[0] + 1.4, slide * 0.7); add(S[1] + 2.0, ding)
    for k in range(4): add(S[2] + 0.8 + k * 0.9 + 0.45, thud * 0.7)
    for k in range(6): add(S[3] + 1.8 + k * 0.45, thud)
    add(S[4] + 3.3, crash); add(S[4] + 3.5, slide)
    sh = noise(3.3, 0.18, 0.2) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 18 * np.arange(int(SR * 3.3)) / SR)))
    add(S[5] + 2.2, sh)
    beat = 0.5; kick = tone(150, 45, 0.18, vol=0.45, decay=18); notes = [110, 110, 165, 147]
    t = 0.0; k = 0
    while t < total - 0.3:
        if not (S[4] + 3.2 <= t < S[5] + 2.0):
            add(t, kick); add(t + beat / 2, tone(notes[k % 4], notes[k % 4], 0.2, "square", vol=0.07, decay=10))
        t += beat; k += 1
    mix = np.tanh(mix[:int(SR * total)] * 1.2) * 0.85
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())

def profile_pic(path):
    S = 1080
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S); ctx = cairo.Context(surf)
    g = cairo.RadialGradient(S / 2, S / 2, 50, S / 2, S / 2, S * 0.7)
    g.add_color_stop_rgb(0, 1, 0.86, 0.35); g.add_color_stop_rgb(1, 0.95, 0.6, 0.1)
    ctx.set_source(g); ctx.paint()
    r = random.Random(5)
    for _ in range(9):
        L.bill(ctx, r.uniform(80, S - 80), r.uniform(80, S - 80), r.uniform(-1, 1), 1.1)
    ctx.set_source_rgba(1, 0.8, 0.2, 0.55); ctx.paint()
    larry(ctx, S / 2, 1520, 2.4, 0.35, mouth="grin", arm_l=(-0.6, 0.6), arm_r=(0.6, 0.6), wobble=False)
    surf.write_to_png(path)

if __name__ == "__main__":
    os.makedirs("ep2", exist_ok=True)
    if sys.argv[1] == "stills":
        for spec in sys.argv[2:]:
            i, t = spec.split(":"); draw(int(i), float(t)).write_to_png(f"ep2/still_{i}_{t}.png")
    elif sys.argv[1] == "pfp":
        profile_pic("ep2/Leverage_Larry_profile.png")
    elif sys.argv[1] == "render":
        for i in range(len(SCENES)): render_scene(i, f"ep2/scene{i}.mp4")
        with open("ep2/list.txt", "w") as f:
            for i in range(len(SCENES)): f.write(f"file 'scene{i}.mp4'\n")
        build_audio("ep2/audio.wav")
