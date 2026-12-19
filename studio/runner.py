"""Shared render/audio runner for Leverage Larry episodes."""
import sys, os, subprocess, wave
import numpy as np
import cairocffi as cairo
import larry as L
from larry import W, H, FPS, tone, noise, SR

def sfx_bank():
    pop_s = tone(500, 1100, 0.12, vol=0.35, decay=25)
    thud = tone(160, 60, 0.2, vol=0.7, decay=18); thud[:int(SR * 0.04)] += noise(0.04, 0.4, 60)
    bonk = tone(220, 90, 0.35, vol=0.8, decay=9); bonk[:int(SR * 0.08)] += noise(0.08, 0.3, 40)
    ding = tone(1568, 1568, 0.6, vol=0.3, decay=5)
    d2 = tone(2093, 2093, 0.55, vol=0.3, decay=5); ding[int(0.05 * SR):int(0.05 * SR) + len(d2)] += d2[:len(ding) - int(0.05 * SR)]
    crash = noise(0.7, 0.6, 5); crash[:int(SR * 0.4)] += tone(80, 40, 0.4, vol=0.9, decay=6)
    slide = tone(1400, 200, 0.9, vol=0.35, decay=1.5)
    up = tone(300, 1400, 0.6, vol=0.3, decay=1.0)
    magic = np.zeros(int(0.9 * SR))
    for i, f in enumerate([1320, 1568, 1760, 2093, 2637]):
        y = tone(f, f, 0.5, vol=0.12, decay=6); o = int(i * 0.06 * SR); magic[o:o + len(y)] += y
    alarm = np.concatenate([tone(880, 880, 0.18, "square", 0.18, 1), tone(660, 660, 0.18, "square", 0.18, 1)] * 3)
    coin = tone(988, 988, 0.08, "square", 0.15, 5); coin = np.concatenate([coin, tone(1319, 1319, 0.3, "square", 0.15, 8)])
    def trombone():
        out = []
        for f, d in [(392, 0.35), (370, 0.35), (349, 0.35), (330, 1.0)]:
            n = int(SR * d); tt = np.arange(n) / SR
            vib = 1 + (0.02 * np.sin(2 * np.pi * 6 * tt) if d > 0.5 else 0)
            ph = 2 * np.pi * np.cumsum(f * vib * np.ones(n)) / SR
            out.append((2 * ((ph / (2 * np.pi)) % 1) - 1) * 0.22 * np.minimum(1, tt * 40) * np.minimum(1, (d - tt) * 10))
        return np.concatenate(out)
    return dict(pop=pop_s, thud=thud, bonk=bonk, ding=ding, crash=crash, slide=slide, up=up, magic=magic,
                alarm=alarm, coin=coin, trombone=trombone())

def build_audio(path, total, events, duck=()):
    mix = np.zeros(int(SR * (total + 2))); B = sfx_bank()
    def add(t, y):
        a = int(t * SR); mix[a:a + len(y)] += y[:len(mix) - a]
    for t, kind in events: add(t, B[kind])
    beat = 0.5; kick = tone(150, 45, 0.18, vol=0.45, decay=18); notes = [110, 110, 165, 147]
    t = 0.0; k = 0
    while t < total - 0.3:
        if not any(a <= t < b for a, b in duck):
            add(t, kick); add(t + beat / 2, tone(notes[k % 4], notes[k % 4], 0.2, "square", vol=0.07, decay=10))
        t += beat; k += 1
    mix = np.tanh(mix[:int(SR * total)] * 1.2) * 0.85
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())

def run(name, tag, scenes, fns, events_rel, duck_rel=()):
    """events_rel: list of (scene_index, t, kind). duck_rel: list of ((si,t),(si,t))."""
    L.TAG = tag
    starts = [sum(scenes[:i]) for i in range(len(scenes))]
    outdir = name; os.makedirs(outdir, exist_ok=True)
    def draw(i, t):
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
        ctx.save(); fns[i](ctx, t); ctx.restore(); L.tag(ctx, t); return surf
    mode = sys.argv[1] if len(sys.argv) > 1 else "render"
    if mode == "stills":
        for spec in sys.argv[2:]:
            i, t = spec.split(":"); draw(int(i), float(t)).write_to_png(f"{outdir}/still_{i}_{t}.png")
        return
    files = []
    for i in range(len(scenes)):
        out = f"{outdir}/scene{i}.mp4"; tmp = out.replace(".mp4", ".part.mp4")
        n = int(round(scenes[i] * FPS))
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                              "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                              "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        for f in range(n):
            s = draw(i, f / FPS); s.flush(); p.stdin.write(bytes(s.get_data()))
        p.stdin.close()
        if p.wait() == 0: os.replace(tmp, out)
        files.append(f"scene{i}.mp4")
    with open(f"{outdir}/list.txt", "w") as f:
        for fn in files: f.write(f"file '{fn}'\n")
    total = sum(scenes)
    import json; json.dump(scenes, open(f"{outdir}/scenes.json", "w"))
    build_audio(f"{outdir}/audio.wav", total, [(starts[s] + t, k) for s, t, k in events_rel],
                [(starts[a[0]] + a[1], starts[b[0]] + b[1]) for a, b in duck_rel])
    final = f"{outdir}/{name}.mp4"
    subprocess.run(f"cd {outdir} && ffmpeg -loglevel error -y -f concat -safe 0 -i list.txt -c copy v.mp4 && "
                   f"ffmpeg -loglevel error -y -i v.mp4 -i audio.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest {name}.mp4",
                   shell=True, check=True)
    print(final, total)
