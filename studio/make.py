"""One command per episode: python3 make.py ep3 [ep4 ...] | all
Synthesizes the voiceover, stretches any scene the voice needs more time for,
renders the animation + sound effects at those lengths, and mixes the voice in.
Outputs <dir>/<final>.mp4 (no voice) and <dir>/<final>_VO.mp4 (voiced)."""
import sys, os, runpy
import runner, voiceover
from scripts import EPISODES

def make(key):
    ep = EPISODES[key]
    pre = voiceover.synth(key)
    captured = {}
    orig = runner.run
    def patched(name, tag, scenes, fns, ev, duck=()):
        new = [round(max(s, d + 0.45), 2) for s, (_, d) in zip(scenes, pre)]
        captured["scenes"] = new
        return orig(name, tag, new, fns, ev, duck)
    runner.run = patched
    sys.argv = [ep["module"] + ".py", "render"]
    try:
        runpy.run_module(ep["module"], run_name="__main__")
    finally:
        runner.run = orig
    voiceover.run(key, captured["scenes"], pre)

if __name__ == "__main__":
    keys = list(EPISODES) if sys.argv[1] == "all" else sys.argv[1:]
    for k in keys: make(k)
