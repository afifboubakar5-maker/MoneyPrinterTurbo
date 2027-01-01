import math
import os
import subprocess

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont


W, H = 720, 1280
FPS = 24
DURATION = 60

NAVY = (10, 14, 24)
CREAM = (238, 232, 215)
RED = (196, 48, 43)
BLUE = (54, 103, 166)
GOLD = (223, 177, 82)
GRAY = (145, 151, 158)

font_paths = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]


def font(size, bold=True):
    path = font_paths[0] if bold else font_paths[1]
    return ImageFont.truetype(path, size)


def ease(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def wrap(draw, text, fnt, width):
    words = text.split()
    lines, line = [], ""
    for word in words:
        candidate = word if not line else f"{line} {word}"
        if draw.textbbox((0, 0), candidate, font=fnt)[2] <= width:
            line = candidate
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def title(draw, kicker, heading, subheading=None, light=False):
    fg = NAVY if light else CREAM
    accent = RED if light else GOLD
    draw.text((48, 58), kicker.upper(), font=font(20), fill=accent)
    lines = wrap(draw, heading, font(52), 624)
    y = 118
    for line in lines:
        draw.text((48, y), line, font=font(52), fill=fg)
        y += 62
    if subheading:
        y += 18
        for line in wrap(draw, subheading, font(28, False), 620):
            draw.text((48, y), line, font=font(28, False), fill=fg)
            y += 38


def base_frame():
    return Image.new("RGB", (W, H), NAVY)


def scene_open(t):
    im = base_frame()
    d = ImageDraw.Draw(im)
    fade = ease(min(t / 2, 1))
    d.rectangle((0, 0, W, H), fill=(10, 14, 24))
    d.ellipse((112, 410, 608, 906), fill=(20, 25, 38), outline=GOLD, width=3)
    d.arc((112, 410, 608, 906), 90, 270, fill=BLUE, width=18)
    d.arc((112, 410, 608, 906), 270, 450, fill=RED, width=18)
    d.rectangle((360, 410, 365, 906), fill=GOLD)
    title(d, "1947 - 1991", "THE COLD WAR", "A 44-year rivalry without direct superpower war")
    d.text((48, 1120), "EYES: USA", font=font(24), fill=BLUE)
    d.text((565, 1120), "USSR", font=font(24), fill=RED)
    return im


def scene_world(t):
    im = base_frame()
    d = ImageDraw.Draw(im)
    title(d, "1  /  Origins", "Two visions, one planet")
    d.polygon([(40, 420), (340, 420), (360, 930), (40, 930)], fill=BLUE)
    d.polygon([(380, 420), (680, 420), (680, 930), (400, 930)], fill=RED)
    d.text((88, 470), "UNITED STATES", font=font(27), fill=CREAM)
    d.text((430, 470), "SOVIET UNION", font=font(27), fill=CREAM)
    d.text((88, 535), "Capitalism", font=font(36), fill=CREAM)
    d.text((88, 590), "Democracy", font=font(36), fill=CREAM)
    d.text((430, 535), "Communism", font=font(36), fill=CREAM)
    d.text((430, 590), "One-party rule", font=font(36), fill=CREAM)
    d.ellipse((330, 910, 390, 970), fill=GOLD)
    d.line((360, 930, 360, 1050), fill=GOLD, width=5)
    d.text((150, 1070), "The world divided", font=font(34), fill=CREAM)
    return im


def scene_berlin(t):
    im = base_frame()
    d = ImageDraw.Draw(im)
    title(d, "2  /  1961", "The Berlin Wall")
    horizon = 760
    d.rectangle((48, horizon, 672, 980), fill=(18, 20, 28), outline=GRAY, width=3)
    wall_y = 620
    d.rectangle((48, wall_y, 672, horizon), fill=(72, 74, 78))
    progress = ease(t / 5)
    gate_x = int(48 + 624 * progress)
    d.rectangle((gate_x - 8, wall_y - 20, gate_x + 8, horizon), fill=RED)
    for x in range(80, 680, 80):
        d.line((x, wall_y, x, horizon), fill=(96, 98, 102), width=3)
    d.text((48, 1020), "A symbol of the Iron Curtain", font=font(30), fill=CREAM)
    d.text((48, 1080), "Walls replaced trust", font=font(24, False), fill=GRAY)
    return im


def scene_arms(t):
    im = base_frame()
    d = ImageDraw.Draw(im)
    title(d, "3  /  1962", "The arms race")
    d.text((48, 420), "NUCLEAR ARSENALS", font=font(24), fill=GOLD)
    p = ease(t / 6)
    d.rounded_rectangle((48, 500, 672, 560), radius=12, fill=(35, 38, 48))
    d.rounded_rectangle((48, 500, int(48 + 624 * p), 560), radius=12, fill=BLUE)
    d.text((48, 580), "USA", font=font(26), fill=BLUE)
    d.rounded_rectangle((48, 660, 672, 720), radius=12, fill=(35, 38, 48))
    d.rounded_rectangle((48, 660, int(48 + 624 * (0.9 + 0.1 * p)), 720), radius=12, fill=RED)
    d.text((48, 740), "USSR", font=font(26), fill=RED)
    d.ellipse((292, 930, 428, 1066), fill=GOLD)
    d.text((330, 960), "MAD", font=font(34), fill=NAVY)
    d.text((48, 1110), "Mutual destruction deterred attack", font=font(27), fill=CREAM)
    return im


def scene_space(t):
    im = base_frame()
    d = ImageDraw.Draw(im)
    title(d, "4  /  1957-1969", "The space race")
    d.ellipse((210, 430, 510, 730), fill=(32, 44, 76), outline=GOLD, width=5)
    d.ellipse((285, 505, 435, 655), fill=BLUE)
    orbit = (t * 70) % 360
    sx = int(360 + 230 * math.cos(math.radians(orbit)))
    sy = int(580 + 230 * math.sin(math.radians(orbit)))
    d.ellipse((sx - 12, sy - 12, sx + 12, sy + 12), fill=CREAM)
    d.polygon([(360, 760), (330, 840), (390, 840)], fill=RED)
    d.rectangle((330, 840, 390, 980), fill=CREAM)
    d.polygon([(330, 980), (300, 1040), (420, 1040), (390, 980)], fill=GOLD)
    d.text((48, 1080), "Sputnik -> Apollo 11", font=font(34), fill=CREAM)
    d.text((48, 1135), "Technology became a weapon of prestige", font=font(24, False), fill=GRAY)
    return im


def scene_crises(t):
    im = base_frame()
    d = ImageDraw.Draw(im)
    title(d, "5  /  1947-1989", "A world of proxy wars")
    rows = [
        ("Korea", 1950),
        ("Vietnam", 1955),
        ("Afghanistan", 1979),
        ("Latin America", 1960),
    ]
    y = 430
    for i, (name, year) in enumerate(rows):
        d.rounded_rectangle((48, y, 672, y + 115), radius=16, fill=(22, 28, 43))
        d.text((78, y + 25), name, font=font(32), fill=CREAM)
        d.text((520, y + 32), str(year), font=font(25), fill=GOLD)
        y += 145
    d.text((48, 1060), "Superpowers fought through allies", font=font(28), fill=CREAM)
    d.text((48, 1110), "Millions paid the cost", font=font(24, False), fill=RED)
    return im


def scene_reform(t):
    im = base_frame()
    d = ImageDraw.Draw(im)
    title(d, "6  /  1985-1991", "Reform and retreat")
    d.text((48, 430), "GLASNOST", font=font(42), fill=BLUE)
    d.text((48, 510), "Openness", font=font(30), fill=CREAM)
    d.text((48, 650), "PERESTROIKA", font=font(42), fill=RED)
    d.text((48, 730), "Economic reform", font=font(30), fill=CREAM)
    d.line((80, 920, 640, 920), fill=GOLD, width=8)
    d.line((80, 920, 180, 870), fill=GOLD, width=8)
    d.line((180, 870, 300, 890), fill=GOLD, width=8)
    d.line((300, 890, 420, 820), fill=GOLD, width=8)
    d.line((420, 820, 560, 850), fill=GOLD, width=8)
    d.line((560, 850, 640, 780), fill=GOLD, width=8)
    d.text((48, 1010), "The USSR lost control of its orbit", font=font(28), fill=CREAM)
    d.text((48, 1060), "Berlin Wall falls - 1989", font=font(32), fill=GOLD)
    d.text((48, 1110), "Soviet Union dissolves - 1991", font=font(28), fill=CREAM)
    return im


def scene_end(t):
    im = base_frame()
    d = ImageDraw.Draw(im)
    title(d, "After 1991", "A new world order")
    d.ellipse((120, 430, 600, 910), fill=(20, 25, 38), outline=GOLD, width=4)
    d.polygon([(360, 500), (430, 670), (360, 840), (290, 670)], fill=GOLD)
    d.text((48, 970), "No victory", font=font(40), fill=CREAM)
    d.text((48, 1030), "No final peace", font=font(40), fill=CREAM)
    d.text((48, 1105), "But a Cold War ended.", font=font(30), fill=GOLD)
    d.text((48, 1170), "Legacy: NATO, nuclear fear, proxy conflicts", font=font(20, False), fill=GRAY)
    return im


def render_frame(frame_index):
    t = frame_index / FPS
    if t < 8:
        return scene_open(t)
    if t < 17:
        return scene_world(t - 8)
    if t < 25:
        return scene_berlin(t - 17)
    if t < 34:
        return scene_arms(t - 25)
    if t < 43:
        return scene_space(t - 34)
    if t < 51:
        return scene_crises(t - 43)
    if t < 56:
        return scene_reform(t - 51)
    return scene_end(t - 56)


def main():
    out_dir = os.path.join(os.getcwd(), "output")
    os.makedirs(out_dir, exist_ok=True)
    video_path = os.path.join(out_dir, "cold-war-animation.mp4")
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    command = [
        ffmpeg, "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS),
        "-i", "-",
        "-f", "lavfi", "-i",
        "anoisesrc=color=white:amplitude=0.012:sample_rate=44100",
        "-t", str(DURATION),
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-preset", "medium", "-crf", "18",
        "-c:a", "aac", "-b:a", "128k",
        "-shortest",
        video_path,
    ]
    proc = subprocess.Popen(command, stdin=subprocess.PIPE)
    for i in range(DURATION * FPS):
        frame = render_frame(i)
        proc.stdin.write(np.asarray(frame, dtype=np.uint8).tobytes())
    proc.stdin.close()
    proc.wait()
    if proc.returncode:
        raise RuntimeError(f"ffmpeg exited with code {proc.returncode}")
    print(video_path)


if __name__ == "__main__":
    main()
