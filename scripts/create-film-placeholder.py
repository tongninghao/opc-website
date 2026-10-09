"""Render an original motion title card; requires Pillow, numpy and FFmpeg.

No photography is generated or retouched. This is a typographic video placeholder.
Pass --ffmpeg and --font-dir, or use the optional imageio-ffmpeg Python package.
"""
from pathlib import Path
import argparse
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
WIDTH, HEIGHT, FPS, SECONDS = 1920, 1080, 24, 8


def encoder(explicit):
    if explicit:
        return explicit
    if os.environ.get('FFMPEG_BINARY'):
        return os.environ['FFMPEG_BINARY']
    if shutil.which('ffmpeg'):
        return shutil.which('ffmpeg')
    optional = ROOT.parent / 'PROJECT_STUDY/private/video_tools'
    if optional.is_dir():
        sys.path.insert(0, str(optional))
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        raise SystemExit('Install imageio-ffmpeg or pass --ffmpeg; no system changes are made.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ffmpeg')
    parser.add_argument('--font-dir', type=Path, default=Path('C:/Windows/Fonts'))
    args = parser.parse_args()
    ffmpeg = encoder(args.ffmpeg)
    fonts = args.font_dir
    regular = fonts / 'msyh.ttc'
    bold = fonts / 'msyhbd.ttc'
    if not regular.is_file() or not bold.is_file():
        raise SystemExit('Pass --font-dir containing msyh.ttc and msyhbd.ttc for this title design.')
    font = lambda size, heavy=False: ImageFont.truetype(str(bold if heavy else regular), size)

    # A quiet, seamless eight-second light movement under static, readable titles.
    y, x = np.mgrid[0:HEIGHT, 0:WIDTH]
    halo = np.exp(-(((x-WIDTH*.52)/(WIDTH*.45))**2 + ((y-HEIGHT*.49)/(HEIGHT*.49))**2)*2)
    base = np.stack([11+halo*17, 11+halo*16, 14+halo*19], axis=-1).astype(np.uint8)
    canvas = Image.fromarray(base)
    draw = ImageDraw.Draw(canvas)

    def centered(text, top, size, color, heavy=False):
        selected = font(size, heavy)
        bounds = draw.textbbox((0, 0), text, font=selected)
        draw.text(((WIDTH-(bounds[2]-bounds[0]))/2, top-bounds[1]), text, font=selected, fill=color)

    gold = (228, 199, 134)
    centered('童寧號  TONGNINGHAO', 245, 34, gold, True)
    centered('品牌纪录片', 391, 108, (247, 247, 250), True)
    centered('设计中', 562, 64, (183, 183, 191))
    centered('THE TONGNINGHAO FILM', 760, 24, (132, 132, 144))
    # Framing marks hint at a film in development without imitating real footage.
    for left, top, sx, sy in [(100, 100, 1, 1), (1820, 100, -1, 1), (100, 980, 1, -1), (1820, 980, -1, -1)]:
        draw.line([(left, top+sy*26), (left, top), (left+sx*26, top)], fill=(69, 69, 77), width=2)
    draw.line([(710, 697), (1210, 697)], fill=(57, 55, 50), width=2)

    destination = ROOT / 'assets/video'
    destination.mkdir(parents=True, exist_ok=True)
    video = destination / 'brand-film-placeholder-v1.mp4'
    poster = destination / 'brand-film-poster-v1.webp'
    canvas.save(poster, 'WEBP', quality=94, method=6)
    command = [ffmpeg, '-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo',
               '-vcodec', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{WIDTH}x{HEIGHT}',
               '-r', str(FPS), '-i', '-', '-an', '-c:v', 'libx264', '-profile:v', 'main',
               '-level:v', '4.0', '-pix_fmt', 'yuv420p', '-crf', '20', '-preset', 'medium',
               '-movflags', '+faststart', '-threads', '2', str(video)]
    process = subprocess.Popen(command, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        for frame_number in range(FPS*SECONDS):
            phase = 2*math.pi*frame_number/(FPS*SECONDS)
            frame = canvas.copy()
            painter = ImageDraw.Draw(frame)
            center = 960 + 180*math.sin(phase)
            brightness = .68+.32*(.5+.5*math.cos(phase))
            ink = tuple(round(channel*brightness) for channel in gold)
            painter.rounded_rectangle((center-52, 695, center+52, 699), radius=2, fill=ink)
            process.stdin.write(frame.tobytes())
    finally:
        process.stdin.close()
    errors = process.stderr.read().decode('utf-8', errors='replace')
    if process.wait():
        raise SystemExit(errors)
    # Decode every frame. A successful encode alone is not delivery verification.
    subprocess.run([ffmpeg, '-hide_banner', '-loglevel', 'error', '-i', str(video),
                    '-f', 'null', '-'], check=True)
    metadata = {
        'description': 'Original typographic motion card: 童寧號 / 品牌纪录片 / 设计中',
        'width': WIDTH, 'height': HEIGHT, 'fps': FPS, 'seconds': SECONDS,
        'codec': 'H.264 Main level 4.0', 'pixelFormat': 'yuv420p', 'audio': False,
        'faststart': True, 'fullDecodePassed': True,
        'files': {p.name: {'bytes': p.stat().st_size, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}
                  for p in (video, poster)},
    }
    (destination/'manifest.json').write_text(json.dumps(metadata, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(metadata, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
