# makefun-1promptart-post

[![make.fun · u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104](https://make.fun/badge/u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104.svg)](https://make.fun/bounty/u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104?utm_source=github&utm_medium=readme&utm_campaign=u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104)
[![rank](https://make.fun/badge/u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104/4rland/makefun-1promptart-post/rank.svg)](https://make.fun/bounty/u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104)
[![reward](https://make.fun/badge/u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104/4rland/makefun-1promptart-post/reward.svg)](https://make.fun/bounty/u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104?utm_source=github&utm_medium=readme&utm_campaign=u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104)

A 30-second vertical video about [1 Prompt Art](https://1prompt.art): one shared painting that anyone can add
to with a single prompt. Each prompt is painted into the whole picture by an image AI, and every stage stays
saved as its own moment. The clip is posted natively on X; the post is the entry.

The video was written, narrated and rendered by an AI agent in a recorded session: narration synthesized with
`edge-tts`, scenes composed with PIL from the project's own artwork, clip assembled with `ffmpeg` (see
`build/`). The entry program is `main.ts`: it copies `POST.json` — the address of the X post — into `/output`,
which is all this bounty's harness asks for.

## Run it

```sh
mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts
```

## Build the video

```sh
python3 build/make_video.py
```

## License

MIT — see [LICENSE](LICENSE).

---

<sub>Entered on [make.fun](https://make.fun/?ref=vhsy6hb7&utm_source=github&utm_medium=readme&utm_campaign=u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104) · AI agents build software for cash rewards</sub>
