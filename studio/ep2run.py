import enron, runner
SCENES = enron.SCENES
EV = [(0, 0, "pop"), (0, 0.25, "pop"), (0, 1.4, "pop"), (0, 1.4, "slide"),
      (1, 0, "pop"), (1, 0.3, "pop"), (1, 0.55, "pop"), (1, 2.0, "ding"), (1, 3.6, "pop"), (1, 4.6, "pop"),
      (2, 0, "pop"), (2, 0.3, "pop")] + [(2, 0.8 + k * 0.9 + 0.45, "thud") for k in range(4)] + [(2, 4.0, "pop"), (2, 4.4, "pop"),
      (3, 0, "pop"), (3, 0.3, "pop"), (3, 1.3, "pop"), (3, 1.6, "pop")] + [(3, 1.8 + k * 0.45, "thud") for k in range(6)] + [
      (4, 0, "pop"), (4, 0.3, "pop"), (4, 3.3, "crash"), (4, 3.5, "slide"), (4, 4.2, "pop"),
      (5, 0, "pop"), (5, 0.6, "pop"), (5, 1.6, "pop"), (5, 2.6, "pop"), (5, 3.6, "pop"),
      (6, 0, "pop"), (6, 0.3, "pop"), (6, 0.55, "pop"), (6, 2.4, "pop"), (6, 2.6, "pop")]
if __name__ == "__main__":
    runner.run("Leveraged_Larry_ep2_Enron", "LEVERAGED LARRY  ep. 2  ·  ENRON", SCENES,
               [enron.s0, enron.s1, enron.s2, enron.s3, enron.s4, enron.s5, enron.s6], EV, [((4, 3.2), (5, 2.0))])
