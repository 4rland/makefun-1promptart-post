#!/usr/bin/env python3
"""Build the 1 Prompt Art promo video for the make.fun bounty entry.

Steps: synthesize the narration lines (edge-tts, done by build_narration.sh), compose one
1080x1920 still per narration line with PIL, then assemble the stills and the narration into
an H.264/AAC mp4 with ffmpeg. Everything is deterministic: same inputs, same bytes.
"""
import pathlib
import subprocess
import wave

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent
REPO = ROOT.parent
AUDIO = ROOT / "audio"
SCENES = ROOT / "scenes"
W, H = 1080, 1920
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
GAP = 0.35          # silence between narration lines
LEAD = 0.5          # silence before the first line
TAIL = 1.0          # hold on the call to action
XF = 0.35           # fade length at each scene edge

LINES = [l.strip() for l in (ROOT / "narration.txt").read_text().splitlines() if l.strip()]


def font(path, size):
    return ImageFont.truetype(path, size)


def cover(img, w, h, blur=0.0):
    """Scale img to cover w x h, centre-cropped."""
    r = max(w / img.width, h / img.height)
    n = img.resize((round(img.width * r), round(img.height * r)), Image.LANCZOS)
    left = (n.width - w) // 2
    top = (n.height - h) // 2
    out = n.crop((left, top, left + w, top + h))
    return out.filter(ImageFilter.GaussianBlur(blur)) if blur else out


def darken(img, factor=0.42):
    shade = Image.new("RGB", img.size, (8, 8, 18))
    return Image.blend(img, shade, factor)


def rounded(img, radius=36):
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, img.size[0] - 1, img.size[1] - 1), radius, fill=255)
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    return out


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def block(draw, text, fnt, y, max_w=920, fill=(255, 255, 255), leading=1.22):
    """Draw centred wrapped text starting at y; returns the y below the block."""
    line_h = round(fnt.size * leading)
    lines = wrap(draw, text, fnt, max_w)
    total = line_h * len(lines)
    x_centre = W // 2
    top = y
    for line in lines:
        w = draw.textlength(line, font=fnt)
        draw.text((x_centre - w / 2, top), line, font=fnt, fill=fill)
        top += line_h
    return top if top else total


def watermark(draw):
    f = font(FONT_R, 34)
    txt = "1prompt.art  #1PromptArt"
    w = draw.textlength(txt, font=f)
    draw.text((W - w - 40, H - 74), txt, font=f, fill=(255, 255, 255, 210))


def pill(draw, text, fnt, y, bg=(255, 255, 255), fg=(16, 16, 28), pad=(44, 22)):
    w = draw.textlength(text, font=fnt)
    tw, th = w + pad[0] * 2, fnt.size + pad[1] * 2
    x0, y0 = (W - tw) / 2, y
    draw.rounded_rectangle((x0, y0, x0 + tw, y0 + th), th / 2, fill=bg)
    draw.text(((W - w) / 2, y0 + pad[1] - 4), text, font=fnt, fill=fg)
    return y0 + th


def scene_base(art, blur=22, factor=0.55):
    base = cover(art, W, H, blur=blur)
    return darken(base, factor).convert("RGBA")


def build_scenes(art_wide, art_poster):
    SCENES.mkdir(exist_ok=True)
    paths = []

    # 1 — title card over the key visual
    im = scene_base(art_wide, blur=18, factor=0.45)
    d = ImageDraw.Draw(im)
    title_font = font(FONT_B, 118)
    d.text(((W - d.textlength("1 PROMPT ART", font=title_font)) / 2, 300), "1 PROMPT ART", font=title_font, fill=(255, 255, 255))
    sub_font = font(FONT_R, 48)
    d.text(((W - d.textlength("one painting. everyone. one prompt.", font=sub_font)) / 2, 470), "one painting. everyone. one prompt.", font=sub_font, fill=(240, 230, 255))
    y = block(d, LINES[0], font(FONT_B, 74), 1180)
    d.rounded_rectangle((80, 1100, 180, 1112), 6, fill=(255, 210, 120))
    watermark(d)
    p = SCENES / "01.png"; im.convert("RGB").save(p); paths.append(p)

    # 2 — the whole shared picture
    im = scene_base(art_wide, blur=26, factor=0.62)
    d = ImageDraw.Draw(im)
    card = rounded(cover(art_poster, 920, 520))
    im.alpha_composite(card, (80, 330))
    y = block(d, "Anyone can add one prompt.", font(FONT_B, 82), 980)
    block(d, "One per person, every day.", font(FONT_R, 58), y + 30, fill=(238, 230, 250))
    watermark(d)
    p = SCENES / "02.png"; im.convert("RGB").save(p); paths.append(p)

    # 3 — the image AI repaints the whole picture
    im = scene_base(art_wide, blur=30, factor=0.66)
    d = ImageDraw.Draw(im)
    card = rounded(cover(art_wide, 920, 920))
    im.alpha_composite(card, (80, 120))
    d = ImageDraw.Draw(im)
    y = block(d, "An image AI paints your prompt into the whole picture.", font(FONT_B, 78), 1120)
    block(d, "Light, colour and every edge answer to it.", font(FONT_R, 54), y + 30, fill=(236, 228, 248))
    watermark(d)
    p = SCENES / "03.png"; im.convert("RGB").save(p); paths.append(p)

    # 4 — every stage is kept as its own moment
    im = scene_base(art_wide, blur=34, factor=0.72)
    d = ImageDraw.Draw(im)
    # three different crops of the same shared painting: earlier strokes kept beside later ones
    left = art_wide.crop((0, 0, 760, 720))
    right = art_wide.crop((520, 0, 1280, 720))
    thumbs = [art_poster, left, right]
    for i, src in enumerate(thumbs):
        card = rounded(cover(src, 840, 360), radius=28)
        im.alpha_composite(card, (120 + i * 26, 190 + i * 400))
    d = ImageDraw.Draw(im)
    y = block(d, "Every stage stays saved as its own moment.", font(FONT_B, 76), 1420)
    block(d, "Nothing is thrown away.", font(FONT_R, 54), y + 24, fill=(236, 228, 248))
    watermark(d)
    p = SCENES / "04.png"; im.convert("RGB").save(p); paths.append(p)

    # 5 — call to action
    im = cover(art_wide, W, H)
    im = darken(im, 0.34).convert("RGBA")
    d = ImageDraw.Draw(im)
    d.text((82, 380), "Add your prompt.", font=font(FONT_B, 112), fill=(255, 255, 255))
    d.text((86, 540), "Go to 1prompt.art", font=font(FONT_R, 62), fill=(255, 226, 150))
    y = pill(d, "1prompt.art", font(FONT_B, 92), 760)
    d.text((86, y + 90), "#1PromptArt", font=font(FONT_B, 72), fill=(255, 255, 255))
    block(d, "One shared painting. One prompt from you.", font(FONT_R, 50), 1560, fill=(240, 234, 250))
    watermark(d)
    p = SCENES / "05.png"; im.convert("RGB").save(p); paths.append(p)

    return paths


def durations():
    """Per-scene seconds: each narration line plus its trailing gap."""
    out = []
    for i in range(1, len(LINES) + 1):
        wav = AUDIO / f"line{i}.wav"
        decode(AUDIO / f"line{i}.mp3", wav)
        with wave.open(str(wav)) as w:
            seconds = w.getnframes() / w.getframerate()
        out.append(seconds + (GAP if i < len(LINES) else TAIL) + (LEAD if i == 1 else 0.0))
    return out


def decode(src, dst):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-ar", "48000",
                    "-ac", "2", str(dst)], check=True)


def build_audio(total_seconds, path):
    """Concatenate the narration lines with gaps into one WAV of exactly total_seconds."""
    rate = 48000
    frames = bytearray(b"\x00" * int(rate * LEAD) * 4)

    def pad(seconds):
        frames.extend(b"\x00" * int(rate * seconds) * 4)

    for i in range(1, len(LINES) + 1):
        with wave.open(str(AUDIO / f"line{i}.wav")) as w:
            assert w.getframerate() == rate
            frames.extend(w.readframes(w.getnframes()))
        pad(GAP if i < len(LINES) else TAIL)
    want = int(total_seconds * rate) * 4
    if len(frames) < want:
        frames.extend(b"\x00" * (want - len(frames)))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(rate)
        w.writeframes(bytes(frames[:want]))


def main():
    art_wide = Image.open(ROOT / "assets" / "1promptart-keyvisual.jpg").convert("RGB")
    art_poster = Image.open(ROOT / "assets" / "1promptart-poster.jpg").convert("RGB")
    scenes = build_scenes(art_wide, art_poster)
    durs = durations()
    total = sum(durs)
    print("scene durations", [round(d, 2) for d in durs], "total", round(total, 2))

    segs = []
    for i, (png, dur) in enumerate(zip(scenes, durs), 1):
        seg = ROOT / f"seg{i}.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-t", f"{dur:.3f}",
                        "-i", str(png), "-vf",
                        f"fade=t=in:st=0:d={XF},fade=t=out:st={max(dur - XF, 0):.3f}:d={XF},"
                        "scale=1080:1920,format=yuv420p",
                        "-r", "30", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                        "-pix_fmt", "yuv420p", str(seg)], check=True)
        segs.append(seg)
    lst = ROOT / "segments.txt"
    lst.write_text("".join(f"file '{s}'\n" for s in segs))
    silent = ROOT / "video-silent.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
                    "-i", str(lst), "-c", "copy", str(silent)], check=True)

    track = ROOT / "narration.wav"
    build_audio(total, track)
    out = REPO / "one-prompt-art.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(silent), "-i", str(track),
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-shortest",
                    "-movflags", "+faststart", str(out)], check=True)
    print("wrote", out, out.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
