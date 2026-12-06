import math
from pathlib import Path

from PIL import Image, ImageDraw


OUTPUT = Path(__file__).resolve().parents[1] / "assets" / "profile-avatar.gif"
SIZE = 240
SCALE = 3
FRAME_COUNT = 24
FRAME_DURATION_MS = 80
TRANSPARENT_INDEX = 255


def draw_arc(draw, bounds, start, length, color, width):
    end = start + length
    if end <= 360:
        draw.arc(bounds, start=start, end=end, fill=color, width=width)
        return

    draw.arc(bounds, start=start, end=360, fill=color, width=width)
    draw.arc(bounds, start=0, end=end - 360, fill=color, width=width)


def make_frame(frame_number):
    canvas_size = SIZE * SCALE
    center = canvas_size // 2
    logo_size = 170 * SCALE
    ring_radius = 106 * SCALE
    ring_bounds = (
        center - ring_radius,
        center - ring_radius,
        center + ring_radius,
        center + ring_radius,
    )
    line_width = 5 * SCALE
    canvas = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    draw.ellipse(ring_bounds, outline=(91, 52, 186, 255), width=line_width)

    start = (frame_number * 15) % 360
    draw_arc(draw, ring_bounds, start, 96, (164, 119, 255, 255), 7 * SCALE)
    draw_arc(draw, ring_bounds, start + 24, 30, (89, 217, 255, 255), 7 * SCALE)
    draw_arc(draw, ring_bounds, start + 36, 10, (238, 250, 255, 255), 4 * SCALE)

    angle = (start + 96) % 360
    dot_radius = ring_radius
    dot_x = center + int(dot_radius * math.cos(math.radians(angle)))
    dot_y = center + int(dot_radius * math.sin(math.radians(angle)))
    dot_size = 4 * SCALE
    draw.ellipse(
        (dot_x - dot_size, dot_y - dot_size, dot_x + dot_size, dot_y + dot_size),
        fill=(215, 245, 255, 255),
    )

    draw.ellipse(
        (
            center - logo_size // 2,
            center - logo_size // 2,
            center + logo_size // 2,
            center + logo_size // 2,
        ),
        fill=(13, 18, 37, 255),
        outline=(227, 216, 255, 255),
        width=2 * SCALE,
    )
    draw.line(
        (
            center - 62 * SCALE,
            center + 42 * SCALE,
            center - 62 * SCALE,
            center - 42 * SCALE,
            center,
            center + 8 * SCALE,
            center + 62 * SCALE,
            center - 42 * SCALE,
            center + 62 * SCALE,
            center + 42 * SCALE,
        ),
        fill=(164, 119, 255, 255),
        width=10 * SCALE,
        joint="curve",
    )
    draw.line(
        (
            center - 45 * SCALE,
            center + 55 * SCALE,
            center + 45 * SCALE,
            center + 55 * SCALE,
        ),
        fill=(89, 217, 255, 255),
        width=5 * SCALE,
    )

    return canvas.resize((SIZE, SIZE), Image.Resampling.LANCZOS)


def to_gif_frame(frame, palette=None):
    alpha = frame.getchannel("A")
    rgb = Image.new("RGB", frame.size, (255, 0, 255))
    rgb.paste(frame.convert("RGB"), mask=alpha)
    indexed = (
        rgb.quantize(colors=255, method=Image.Quantize.MEDIANCUT)
        if palette is None
        else rgb.quantize(palette=palette, dither=Image.Dither.FLOYDSTEINBERG)
    )
    transparent = alpha.point(lambda value: 255 if value < 128 else 0)
    indexed.paste(TRANSPARENT_INDEX, mask=transparent)
    indexed.info["transparency"] = TRANSPARENT_INDEX
    return indexed


def main():
    rgba_frames = [make_frame(index) for index in range(FRAME_COUNT)]
    palette = to_gif_frame(rgba_frames[0]).copy()
    frames = [palette]
    frames.extend(to_gif_frame(frame, palette=palette) for frame in rgba_frames[1:])

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(
        OUTPUT,
        save_all=True,
        append_images=frames[1:],
        duration=FRAME_DURATION_MS,
        loop=0,
        disposal=2,
        transparency=TRANSPARENT_INDEX,
        optimize=False,
    )
    print(f"Generated {OUTPUT}")


if __name__ == "__main__":
    main()
