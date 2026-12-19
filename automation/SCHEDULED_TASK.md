# Scheduled task: make the next Leveraged Larry episode

This is the prompt for a scheduled Claude task (for example every Monday, Wednesday and Friday). Each run starts in a fresh workspace, so it clones this repo first. Paste everything under the line into the scheduled task.

---

You make the next episode of Leveraged Larry, a goofy animated YouTube Shorts / Reels channel that teaches trading, accounting and statistics ("finance for dummies"). Work through these steps without stopping to ask, then report what you made.

1. Clone `https://github.com/LUCLO5/leveraged-larry` and run `./setup.sh`. If the shell can't download the voice model, stop and report that.
2. Refresh ideas:
   - `python3 tools/news_screener.py`. If the shell can't reach the feeds, use web search for today's biggest finance headlines instead, and add any that fit a concept (bankruptcy, fraud, squeeze, rates, inflation, bubbles) to `data/backlog.json` by hand with the article link as `source`.
   - `python3 tools/history_screener.py --days 21`
   - `python3 tools/idea_generator.py --add 3`
3. `python3 tools/idea_generator.py --next` picks the episode. A history item whose `post_on` date is within 3 days wins over everything else.
4. Research it. Open at least one reliable source for every number or date that will appear on screen. Note the links.
5. Write the episode by following `automation/EPISODE_GUIDE.md` exactly: a new `studio/<name>.py` and its entry in `studio/scripts.py`, using the next episode number.
6. Render 3–4 stills at the busiest moments and look at them. Fix overlapping text, text running off-screen or a misplaced Larry. Then `cd studio && python3 make.py <key>`.
7. Mark the backlog item `"status": "done"` with its `episode` key, then commit the episode code and the backlog (not the video) and push to `main`.
8. Write the post: a title under 60 characters with the hook, a 2–3 line description ending with "Education and entertainment only. Not financial advice.", the source links, and 3–5 hashtags (#shorts #finance plus the topic).
9. Host the video: clone the `videos` branch (`git clone --depth 1 -b videos https://github.com/LUCLO5/leveraged-larry vids`), copy the `_VO.mp4` in, commit and push. Its public link is `https://raw.githubusercontent.com/LUCLO5/leveraged-larry/videos/<file name>`.
10. Post as a draft with the Metricool connector (brand id `9073266`, timezone America/Phoenix): `createScheduledPost` with `draft: true`, provider `youtube`, `youtubeData` = {title, type "short", privacy "public", category "EDUCATION", madeForKids false, isAiGeneratedContent false, tags}, the raw link in `media`, and the date = the run's day at 17:00. If `getBrandSettings` shows an X account (`twitterData`), add provider `twitter` with a short post text. Never publish directly; the owner approves drafts. If Metricool isn't available, send the `_VO.mp4` with the title and description instead.
11. Report in 3 lines: the episode made, where it's queued, and anything you couldn't verify.
