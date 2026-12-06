import math
from io import BytesIO
from pathlib import Path
from urllib.request import Request, urlopen

from PIL import Image, ImageDraw, ImageOps


AVATAR_URL = "https://github.com/Mi1ku.png"
OUTPUT = Path(__file__).resolve().parents[1] / "assets" / "profile-avatar.gif"
SIZE = 240
SCALE = 3
FRAME_COUNT = 24
FRAME_DURATION_MS = 80
TRANSPARENT_INDEX = 255


def fetch_avatar():
    request = Request(AVATAR_URL, headers={"User-Agent": "Mi1ku-profile-avatar-refresh"})
    with urlopen(request, timeout=20) as response:
        image_data = response.read(10 * 1024 * 1024 + 1)

    if len(image_data) > 10 * 1024 * 1024:
        raise ValueError("The GitHub avatar response exceeded the 10 MB limit.")

    with Image.open(BytesIO(image_data)) as image:
        image.seek(0)
        return image.convert("RGB")


def draw_arc(draw, bounds, start, length, color, width):
    end = start + length
    if end <= 360:
        draw.arc(bounds, start=start, end=end, fill=color, width=width)
        return

    draw.arc(bounds, start=start, end=360, fill=color, width=width)
    draw.arc(bounds, start=0, end=end - 360, fill=color, width=width)


def make_frame(avatar, frame_number):
    canvas_size = SIZE * SCALE
    center = canvas_size // 2
    avatar_size = 170 * SCALE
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

    avatar = ImageOps.fit(
        avatar,
        (avatar_size, avatar_size),
        method=Image.Resampling.LANCZOS,
        centering=(0.5, 0.5),
    )
    mask = Image.new("L", (avatar_size, avatar_size), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, avatar_size - 1, avatar_size - 1), fill=255)
    avatar_position = (center - avatar_size // 2, center - avatar_size // 2)
    canvas.paste(avatar, avatar_position, mask)
    draw.ellipse(
        (
            avatar_position[0] - SCALE,
            avatar_position[1] - SCALE,
            avatar_position[0] + avatar_size + SCALE,
            avatar_position[1] + avatar_size + SCALE,
        ),
        outline=(227, 216, 255, 255),
        width=2 * SCALE,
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
    avatar = fetch_avatar()
    rgba_frames = [make_frame(avatar, index) for index in range(FRAME_COUNT)]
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
