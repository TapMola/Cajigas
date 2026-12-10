from io import BytesIO

from fontTools.ttLib import TTFont
from PIL import Image, ImageColor, ImageDraw, ImageFont
from qrcode import QRCode


def load_mulish(path):
    buffer = BytesIO()
    with TTFont(path, recalcTimestamp=False) as font:
        font.flavor = None
        font.save(buffer)
    return buffer.getvalue()


def main_icon(font_data, initials, background, foreground):
    image = Image.new("RGB", (512, 512), background)
    draw = ImageDraw.Draw(image)
    frame = Image.blend(
        Image.new("RGB", (1, 1), background),
        Image.new("RGB", (1, 1), foreground),
        0.48,
    ).getpixel((0, 0))
    draw.rectangle((46, 46, 465, 465), outline=frame, width=3)

    size = 147 if len(initials) <= 3 else 126
    font = ImageFont.truetype(BytesIO(font_data), size)
    font.set_variation_by_axes([700])
    left, top, right, bottom = draw.textbbox((0, 0), initials, font=font)
    draw.text(
        ((512 - (right - left)) / 2 - left, (512 - (bottom - top)) / 2 - top),
        initials, fill=ImageColor.getrgb(foreground), font=font,
    )
    return image


def icon_png(icon, size):
    image = icon if size == icon.width else icon.resize((size, size), Image.Resampling.LANCZOS)
    buffer = BytesIO()
    image.save(buffer, format="PNG", optimize=True)
    return buffer.getvalue()


def qr_png(url):
    qr = QRCode(box_size=8, border=4)
    qr.add_data(url)
    buffer = BytesIO()
    qr.make_image(fill_color="black", back_color="white").save(buffer, format="PNG")
    return buffer.getvalue()
