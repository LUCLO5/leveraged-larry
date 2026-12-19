"""Add an AI voiceover (Kokoro) to a rendered episode. Usage: python3 voiceover.py ep1 [ep2 ...] | all"""
import sys, os, importlib, subprocess, wave, tempfile
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro
from scripts import EPISODES

SR = 44100
# (voice, speed, lang, pitch in semitones). Narrator = energetic; Larry = pitched-up cartoon.
VOICES = {"N": ("am_puck", 1.2, "en-us", 1.0), "L": ("am_fenrir", 1.2, "en-us", 3.0),
          "A": ("bm_george", 1.15, "en-gb", 0.0), "D": ("af_bella", 1.15, "en-us", 1.0)}
MODEL_DIR = os.environ.get("LARRY_MODELS", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "models"))
TTS = Kokoro(os.path.join(MODEL_DIR, "kokoro-v1.0.onnx"), os.path.join(MODEL_DIR, "voices-v1.0.bin"))

def pitch(y, sr, semis):
    """Shift pitch, keep duration."""
    if not semis: return y
    with tempfile.TemporaryDirectory() as d:
        a, b = f"{d}/a.wav", f"{d}/b.wav"; sf.write(a, y, sr); r = 2 ** (semis / 12)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", a, "-af",
                        f"asetrate={int(sr * r)},aresample={sr},atempo={1 / r:.5f}", b], check=True)
        out, _ = sf.read(b); return out

def fx(y, sr, tempo):
    """Time-stretch (pitch kept) and resample to SR through ffmpeg."""
    with tempfile.TemporaryDirectory() as d:
        a, b = f"{d}/a.wav", f"{d}/b.wav"; sf.write(a, y, sr)
        chain = []
        t = tempo
        while t > 2.0: chain.append("atempo=2.0"); t /= 2.0
        chain.append(f"atempo={t:.4f}"); chain.append(f"aresample={SR}")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", a, "-af", ",".join(chain), "-ac", "1", b], check=True)
        out, _ = sf.read(b); return out.astype(np.float64)

def scene_audio(segs):
    parts = []
    for who, text in segs:
        v, sp, lang, semis = VOICES[who]
        y, sr = TTS.create(text, voice=v, speed=sp, lang=lang)
        y = pitch(y, sr, semis)
        parts.append((y, sr))
    gap = np.zeros(int(0.12 * parts[0][1]))
    joined = np.concatenate([np.concatenate([y, gap]) for y, _ in parts])
    return joined, parts[0][1]

def synth(key):
    """Natural-speed audio for every scene of an episode: list of (array@SR, seconds)."""
    out = []
    for segs in EPISODES[key]["scenes"]:
        y, sr = scene_audio(segs); y = fx(y, sr, 1.0); out.append((y, len(y) / SR))
    return out

def run(key, scenes=None, pre=None):
    ep = EPISODES[key]; mod = importlib.import_module(ep["module"])
    scenes = scenes or mod.SCENES; starts = [sum(scenes[:i]) for i in range(len(scenes))]
    assert len(scenes) == len(ep["scenes"]), f"{key}: {len(scenes)} scenes vs {len(ep['scenes'])} lines"
    d = ep["dir"]; total = sum(scenes)
    with wave.open(f"{d}/audio.wav") as w:
        bed = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32767
    voice = np.zeros(len(bed) + SR * 2)
    report = []
    for i, segs in enumerate(ep["scenes"]):
        if pre: y, sr = pre[i][0], SR
        else: y, sr = scene_audio(segs)
        dur = len(y) / sr; avail = scenes[i] - 0.25
        tempo = max(1.0, dur / avail)
        if tempo > 1.35:
            report.append(f"scene {i}: line runs {dur:.1f}s for a {scenes[i]:.1f}s scene (sped up {tempo:.2f}x)")
        y = fx(y, sr, tempo)
        a = int((starts[i] + 0.1) * SR); voice[a:a + len(y)] += y[:len(voice) - a]
    voice = voice[:len(bed)]
    peak = np.max(np.abs(voice)) or 1; voice = voice / peak * 0.9
    env = np.convolve(np.abs(voice), np.ones(4410) / 4410, mode="same")
    gain = 1 - 0.6 * np.clip(env * 12, 0, 1)
    mix = np.tanh((bed * gain * 0.8 + voice) * 1.1) * 0.9
    out = f"{d}/audio_vo.wav"
    with wave.open(out, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
    final = f"{d}/{ep['final']}_VO.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{d}/v.mp4", "-i", out, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "44100", "-c:a", "aac", "-b:a", "192k", "-shortest", final], check=True)
    print(final, *report, sep="\n  ")

if __name__ == "__main__":
    keys = list(EPISODES) if sys.argv[1] == "all" else sys.argv[1:]
    for k in keys: run(k)
