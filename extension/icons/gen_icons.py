#!/usr/bin/env python3
"""Generate Nyquest extension icons at 16, 48, 128px."""
import subprocess, sys, os

ICON_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)))
SVG = os.path.join(ICON_DIR, "icon.svg")

# The nyquest.ai Pulse mark in its 56x56 favicon box, as in icon.svg.
BG = (244, 248, 255, 255)    # #f4f8ff
MARK = (35, 73, 206, 255)    # #2349ce
PULSE = [
    ("M", 0, 36), ("L", 6, 36), ("L", 13, 11),
    ("C", 14, 7, 16, 5, 20, 5), ("C", 23, 5, 25, 7, 26.5, 11),
    ("L", 35, 35), ("L", 42, 10), ("Q", 43, 6, 47, 6), ("L", 55, 6),
    ("L", 44, 45), ("Q", 42.5, 51, 37, 51), ("Q", 32.5, 51, 30.5, 45),
    ("L", 21.6, 21), ("L", 16.4, 39), ("Q", 15, 46, 8, 46), ("L", 0, 46),
]


def pulse_points(steps=16):
    """Flatten PULSE into polygon points."""
    pts = []
    for cmd, *a in PULSE:
        if cmd in ("M", "L"):
            pts.append((a[0], a[1]))
            continue
        x0, y0 = pts[-1]
        for i in range(1, steps + 1):
            t = i / steps
            u = 1 - t
            if cmd == "Q":
                x = u * u * x0 + 2 * u * t * a[0] + t * t * a[2]
                y = u * u * y0 + 2 * u * t * a[1] + t * t * a[3]
            else:
                x = u ** 3 * x0 + 3 * u * u * t * a[0] + 3 * u * t * t * a[2] + t ** 3 * a[4]
                y = u ** 3 * y0 + 3 * u * u * t * a[1] + 3 * u * t * t * a[3] + t ** 3 * a[5]
            pts.append((x, y))
    return pts


for size in [16, 48, 128]:
    out = os.path.join(ICON_DIR, f"icon-{size}.png")
    try:
        subprocess.run([
            "rsvg-convert", "-w", str(size), "-h", str(size),
            SVG, "-o", out
        ], check=True)
        print(f"Created {out}")
    except FileNotFoundError:
        # Fallback: try convert (imagemagick)
        try:
            subprocess.run([
                "convert", "-background", "none",
                "-resize", f"{size}x{size}", SVG, out
            ], check=True)
            print(f"Created {out} (imagemagick)")
        except FileNotFoundError:
            # Last resort: draw the Pulse mark with PIL
            try:
                from PIL import Image, ImageDraw
                big = size * 4  # draw at 4x, then downsample for smooth edges
                unit = big / 56
                img = Image.new('RGBA', (big, big), (0, 0, 0, 0))
                draw = ImageDraw.Draw(img)
                draw.rounded_rectangle([(0, 0), (big - 1, big - 1)], radius=round(11 * unit), fill=BG)
                draw.polygon([((4.2 + x * 0.85) * unit, (4.2 + y * 0.85) * unit) for x, y in pulse_points()], fill=MARK)
                lanczos = getattr(Image, "Resampling", Image).LANCZOS
                img.resize((size, size), lanczos).save(out)
                print(f"Created {out} (PIL)")
            except ImportError:
                print(f"SKIP {out} - no rsvg-convert, convert, or PIL available")

print("Done.")
