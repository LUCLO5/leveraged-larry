import larry, runner
SCENES = larry.SCENES
EV = [(0, 0, "pop"), (0, 1.0, "pop"), (0, 1.0, "ding"),
      (1, 0, "pop"), (1, 0.9, "pop"), (1, 1.2, "pop"), (1, 2.6, "bonk"),
      (2, 0, "pop"), (2, 2.2, "ding"), (2, 2.3, "pop"),
      (3, 0, "pop"), (3, 2.9, "pop"), (3, 3.2, "pop"), (3, 4.1, "crash"), (3, 4.3, "slide"),
      (4, 0, "pop"), (4, 0.7, "pop"), (4, 1.0, "trombone"),
      (5, 0, "pop"), (5, 0.35, "pop"), (5, 1.1, "pop"), (5, 1.3, "pop")]
if __name__ == "__main__":
    runner.run("Leveraged_Larry_ep1_100x", "LEVERAGED LARRY  ep. 1", SCENES, larry.SCN, EV, [((3, 4.0), (4, 2.5))])
